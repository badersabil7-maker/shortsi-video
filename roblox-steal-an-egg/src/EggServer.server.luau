-- Steal an Egg: server rules. The server decides all money, eggs and stealing.
local DataStoreService = game:GetService("DataStoreService")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local PolicyService = game:GetService("PolicyService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage:WaitForChild("Config")) :: any
local EggLook = require(ReplicatedStorage:WaitForChild("EggLook")) :: any
local actionEvent = ReplicatedStorage:WaitForChild("Action") :: RemoteEvent
local noticeEvent = ReplicatedStorage:WaitForChild("Notice") :: RemoteEvent
local knockEvent = ReplicatedStorage:WaitForChild("Knock") :: RemoteEvent
local battleEvent = ReplicatedStorage:WaitForChild("Battle") :: RemoteEvent

local map = workspace:WaitForChild("Map") :: any
local eggFolder = map.Eggs
local plots = map.Plots:GetChildren()
local SLOTS = #plots[1].Slots:GetChildren()

-- safe eggs were bought with Robux: nobody can steal them, and rebirth keeps them.
type Slot = { id: string, level: number, part: any, thief: any, safe: boolean }
-- One table per player. An egg being stolen stays in the victim's slot
-- until it is delivered, so an egg can never be lost or doubled.
local profiles: { [Player]: any } = {}
local challenges: { [Player]: any } = {} -- battles: who was asked, by whom, until when

local function notice(player: Player, text: string)
	noticeEvent:FireClient(player, text)
end

---------------------------------------------------------------- Making eggs
local function makeEgg(id: string, level: number, caption: string, action: string?, hold: number?): any
	local info = Config.BY_ID[id]
	local size = 1 + (level - 1) * Config.LEVEL_SIZE
	local egg = EggLook.make(info, size)
	local board = Instance.new("BillboardGui")
	board.Name = "Label"
	board.Size = UDim2.fromScale(8, 3.6)
	board.StudsOffset = Vector3.new(0, 2.2 + 2 * size, 0)
	board.MaxDistance = 80
	-- One line each, in the bright outlined style: name, rarity, money.
	local lines = {
		{ Config.title(id, level), Color3.new(1, 1, 1) },
		{ info.rarity, Config.RARITY_COLORS[info.rarity] or info.color },
	}
	for index, text in string.split(caption, "\n") do
		table.insert(lines, { text, if index == 1 then Color3.fromRGB(255, 225, 60) else Color3.fromRGB(80, 255, 110) })
	end
	for index, line in lines do
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(1, 1 / #lines)
		label.Position = UDim2.fromScale(0, (index - 1) / #lines)
		label.BackgroundTransparency = 1
		label.Text = line[1]
		label.TextColor3 = line[2]
		label.Font = Enum.Font.FredokaOne
		label.TextScaled = true
		local outline = Instance.new("UIStroke")
		outline.Thickness = 2
		outline.Parent = label
		label.Parent = board
	end
	board.Parent = egg

	if action then
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "Prompt"
		prompt.ObjectText = info.name
		prompt.ActionText = action
		prompt.HoldDuration = hold or 0
		prompt.MaxActivationDistance = 9
		prompt.RequiresLineOfSight = false
		prompt.Parent = egg
	end
	return egg
end

-- The best lucky pet in the server helps everyone.
local function serverLuck(): number
	local luck = 1
	for _, profile in profiles do
		for _, pet in Config.LUCK_PETS do
			if profile.perks[pet.key] then
				luck = math.max(luck, pet.luck)
			end
		end
	end
	return luck
end

local function pickEgg(firstIndex: number): string
	local chances = Config.chances(firstIndex, serverLuck())
	local roll = math.random()
	for index = #Config.EGGS, firstIndex, -1 do
		local id = Config.EGGS[index].id
		roll -= chances[id]
		if roll < 0 then
			return id
		end
	end
	return Config.EGGS[firstIndex].id
end

local function cashPet(profile: any): any
	local best
	for _, pet in Config.CASH_PETS do
		if profile.pets[pet.key] and (not best or pet.multiplier > best.multiplier) then
			best = pet
		end
	end
	return best
end

------------------------------------------------------------- Player numbers
local function income(profile: any): number
	local total = 0
	for _, slot in profile.slots do
		total += Config.earns(slot.id, slot.level)
	end
	-- Always at least $1 a second, so nobody gets stuck with nothing.
	total = math.max(total, 1) * (1 + profile.rebirths * Config.REBIRTH_BONUS)
	if profile.perks.double then
		total *= 2
	end
	if profile.perks.vip then
		total *= Config.VIP_BONUS
	end
	if profile.perks.pet then
		total *= Config.PET_BONUS
	end
	local pet = cashPet(profile)
	if pet then
		total *= pet.multiplier
	end
	return total
end

local function walkSpeed(profile: any): number
	return if profile.perks.speed then Config.FAST_SPEED else Config.WALK_SPEED
end

local function rebirthCost(profile: any): number
	return Config.REBIRTH_COST * Config.REBIRTH_GROWTH ^ profile.rebirths
end

local function refresh(profile: any)
	local count, power = 0, 0
	for _, slot in profile.slots do
		count += 1
		power = math.max(power, Config.earns(slot.id, slot.level))
	end
	local player = profile.player
	profile.stats.Cash.Value = math.floor(profile.cash)
	profile.stats.Eggs.Value = count
	profile.stats.Wins.Value = profile.wins
	profile.stats.Rebirths.Value = profile.rebirths
	player:SetAttribute("Cash", profile.cash)
	player:SetAttribute("Power", power) -- of the strongest egg
	player:SetAttribute("Income", income(profile))
	player:SetAttribute("RebirthCost", rebirthCost(profile))
	profile.plot:SetAttribute("Pending", profile.pending)
end

local function freeSlot(profile: any): number?
	for index = 1, SLOTS do
		if not profile.slots[index] then
			return index
		end
	end
	return nil
end

local function rootOf(player: Player): any
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 then
		return (character :: any):FindFirstChild("HumanoidRootPart"), humanoid
	end
	return nil, nil
end

local function isLocked(profile: any): boolean
	return workspace:GetServerTimeNow() < profile.lockedUntil
end

local function lock(profile: any)
	local extra = if profile.perks.lock then Config.SUPER_LOCK_EXTRA else 0
	profile.lockedUntil = workspace:GetServerTimeNow() + Config.LOCK_SECONDS + extra
	profile.plot:SetAttribute("LockedUntil", profile.lockedUntil)
end

------------------------------------------------------------------- Carrying

-- Shows whether an egg is at home (solid) or being carried off (ghostly).
local function setTaken(source: any, thief: any)
	source.thief = thief
	if source.part then
		EggLook.ghost(source.part, thief ~= nil)
		source.part.Prompt.Enabled = thief == nil
	end
end

local function stopCarrying(profile: any)
	local carry = profile.carry
	if not carry then
		return
	end
	profile.carry = nil
	setTaken(carry.source, nil)
	carry.visual:Destroy()
	profile.player:SetAttribute("Carrying", nil)
	local _, humanoid = rootOf(profile.player)
	if humanoid then
		humanoid.WalkSpeed = walkSpeed(profile)
	end
end

local function startCarrying(profile: any, source: any, victim: any)
	local root, humanoid = rootOf(profile.player)
	if not root or source.thief or profile.carry then
		return
	end
	if not freeSlot(profile) then
		notice(profile.player, "Your base is full! Sell an egg first.")
		return
	end
	local visual = makeEgg(source.id, source.level, "STOLEN!")
	EggLook.place(visual, root.CFrame + Vector3.new(0, 5, 0))
	visual.Anchored = false
	visual.Massless = true
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = root
	weld.Part1 = visual
	weld.Parent = visual
	visual.Parent = profile.player.Character
	profile.carry = { source = source, victim = victim, visual = visual }
	setTaken(source, profile.player)
	humanoid.WalkSpeed = Config.CARRY_SPEED
	profile.player:SetAttribute("Carrying", true)
	notice(profile.player, "Run back to your base!")
	if victim then
		notice(victim.player, profile.player.DisplayName .. " is stealing your " .. Config.BY_ID[source.id].name .. "!")
	end
end

---------------------------------------------------------------- Base eggs
local function removeEgg(profile: any, index: number)
	local slot = profile.slots[index]
	if slot then
		if slot.thief and profiles[slot.thief] then
			stopCarrying(profiles[slot.thief])
		end
		profile.slots[index] = nil
		slot.part:Destroy()
	end
end

local function addEgg(profile: any, id: string, level: number, safe: boolean?): (Slot, number)
	local index = freeSlot(profile) :: number
	local price = Config.sells(id, level)
	local egg = makeEgg(id, level, Config.money(Config.earns(id, level)) .. "/s" .. (if safe then " (safe)" else ""), "Steal", 1.2)
	local pedestal = profile.plot.Slots[tostring(index)]
	EggLook.place(egg, pedestal.CFrame + Vector3.new(0, 1 + egg.Size.Y / 2, 0))
	egg:SetAttribute("Plot", tonumber(profile.plot.Name))
	egg:SetAttribute("SellPrice", price)
	egg:SetAttribute("Safe", safe == true)
	local slot: Slot = { id = id, level = level, part = egg, thief = nil, safe = safe == true }
	profile.slots[index] = slot

	egg.Prompt.Triggered:Connect(function(player: Player)
		local other = profiles[player]
		if not other or profile.slots[index] ~= slot or slot.thief then
			return
		end
		if other == profile then
			removeEgg(profile, index)
			profile.cash += price
			refresh(profile)
			notice(player, "Sold for " .. Config.money(price))
		elseif slot.safe then
			notice(player, "This egg is protected!")
		elseif isLocked(profile) then
			notice(player, "This base is locked!")
		else
			startCarrying(other, slot, profile)
		end
	end)
	egg.Parent = eggFolder
	refresh(profile)
	return slot, index
end

-- Tells a player how rare their new egg is. Everyone hears about an elite one.
local function announce(profile: any, id: string)
	local info = Config.BY_ID[id]
	notice(profile.player, string.upper(info.rarity) .. "! " .. info.name .. " (" .. Config.odds(id, serverLuck()) .. (if info.event then ")" else " eggs)"))
	if info.oneIn or info.event then
		for player in profiles do
			if player ~= profile.player then
				notice(player, profile.player.DisplayName .. " got a " .. info.name .. "! (" .. Config.odds(id, serverLuck()) .. ")")
			end
		end
	end
end

-- Auto Stealer: when somebody picks a rare egg, one owner of the pass who is
-- ready grabs it. The loser gets the egg's sell price, and a locked base is safe.
local function autoSteal(victim: any, slot: Slot, index: number)
	if table.find(Config.EGGS, Config.BY_ID[slot.id]) < Config.FIRST_RARE or slot.safe then
		return
	end
	task.wait(1.5)
	if profiles[victim.player] ~= victim or victim.slots[index] ~= slot or slot.thief or isLocked(victim) then
		return
	end
	local ready = {}
	for _, profile in profiles do
		if profile ~= victim and profile.perks.autosteal and os.clock() >= profile.nextAutoSteal and freeSlot(profile) then
			table.insert(ready, profile)
		end
	end
	if #ready == 0 then
		return
	end
	local winner = ready[math.random(#ready)]
	local info = Config.BY_ID[slot.id]
	winner.nextAutoSteal = os.clock() + Config.AUTO_STEAL_EVERY
	removeEgg(victim, index)
	local price = Config.sells(slot.id, slot.level)
	victim.cash += price
	refresh(victim)
	addEgg(winner, slot.id, slot.level)
	notice(winner.player, "Your Auto Stealer grabbed a " .. info.name .. "!")
	notice(victim.player, winner.player.DisplayName .. "'s Auto Stealer took your " .. info.name .. ". You got "
		.. Config.money(price) .. ". Lock your base!")
end

-- Gives an egg bought with Robux, or keeps it waiting until there is room.
local function giveSafeEgg(profile: any, id: string)
	if freeSlot(profile) then
		addEgg(profile, id, 1, true)
	else
		table.insert(profile.owed, id)
		notice(profile.player, "Your base is full. Sell an egg to get your new one!")
	end
end

local function deliver(profile: any)
	local carry = profile.carry
	local id, source, victim = carry.source.id, carry.source, carry.victim
	local level = source.level
	stopCarrying(profile)
	if not freeSlot(profile) then
		notice(profile.player, "No room! The egg went back.")
		return
	end
	if victim then
		for index, slot in victim.slots do
			if slot == source then
				removeEgg(victim, index)
				break
			end
		end
		refresh(victim)
		notice(victim.player, profile.player.DisplayName .. " stole your " .. Config.BY_ID[id].name .. "!")
	else
		source.part:Destroy()
		source.part = nil
		source.id = nil
		source.refillAt = os.clock() + Config.NEST_REFILL
	end
	local slot, index = addEgg(profile, id, level)
	announce(profile, id)
	task.spawn(autoSteal, profile, slot, index)
end

------------------------------------------------------------------- Conveyor
local rainUntil = 0
local function raining(): boolean
	return workspace:GetServerTimeNow() < rainUntil
end

local function conveyorEgg(belt: any)
	local id = pickEgg(if raining() then Config.FIRST_RARE else 1)
	local info = Config.BY_ID[id]
	local egg = makeEgg(id, 1, Config.money(info.income) .. "/s\n" .. Config.money(info.price), "Buy " .. Config.money(info.price), 0.3)
	-- Eggs travel from the dragon in the middle to the end of the map.
	local half = Vector3.new(0, 0, belt.Size.Z / 2 * math.sign(belt.Position.Z))
	local from = belt.Position + Vector3.new(0, 2.5, 0) - half
	EggLook.place(egg, CFrame.new(from))
	local sold = false
	egg.Prompt.Triggered:Connect(function(player: Player)
		local profile = profiles[player]
		if sold or not profile then
			return
		end
		if profile.cash < info.price then
			notice(player, "You need " .. Config.money(info.price))
		elseif not freeSlot(profile) then
			notice(player, "Your base is full! Sell an egg first.")
		else
			sold = true
			profile.cash -= info.price
			egg:Destroy()
			local slot, index = addEgg(profile, id, 1)
			announce(profile, id)
			task.spawn(autoSteal, profile, slot, index)
		end
	end)
	egg.Parent = eggFolder
	local tween = TweenService:Create(egg, TweenInfo.new(Config.EGG_TRAVEL, Enum.EasingStyle.Linear), {
		CFrame = CFrame.new(from + half * 2),
	})
	tween:Play()
	task.delay(Config.EGG_TRAVEL, function()
		sold = true
		egg:Destroy()
	end)
end

task.spawn(function()
	while true do
		for _, belt in map.Conveyors:GetChildren() do
			conveyorEgg(belt)
		end
		task.wait(if raining() then Config.RAIN_EGG_EVERY else Config.EGG_EVERY)
	end
end)

--------------------------------------------------------------- Dragon's nest
local dragon = map.Dragon
dragon.PrimaryPart = dragon.Body -- invisible; the rest hangs on it and EggClient animates it
local nestCenter: Vector3 = map.NestGround.Position
local dragonHome: Vector3 = dragon.Body.Position
local sleepUntil = 0 -- set by a Sleeping Potion
local nests: { any } = {}

local function fillNest(nest: any)
	local id = pickEgg(Config.FIRST_RARE) -- the dragon only keeps rare eggs or better
	local egg = makeEgg(id, 1, "Steal it while the dragon sleeps!", "Steal", 1)
	EggLook.place(egg, CFrame.new(nest.spot + Vector3.new(0, 3.5, 0)))
	nest.id, nest.part, nest.thief, nest.refillAt = id, egg, nil, nil
	egg.Prompt.Triggered:Connect(function(player: Player)
		local profile = profiles[player]
		if profile and nest.part == egg then
			startCarrying(profile, nest, nil)
		end
	end)
	egg.Parent = eggFolder
end
for _, each in map.Nests:GetChildren() do
	local nest = { spot = each.Position, level = 1 }
	table.insert(nests, nest)
	fillNest(nest)
end

local CYCLE = Config.DRAGON_SLEEP + Config.DRAGON_AWAKE
RunService.Heartbeat:Connect(function(dt)
	local awake = os.clock() % CYCLE > Config.DRAGON_SLEEP and os.clock() > sleepUntil
	if dragon:GetAttribute("Awake") ~= awake then
		dragon:SetAttribute("Awake", awake)
	end
	if not awake then
		return
	end
	local here = dragon.Body.Position
	local target, targetDistance, prey = dragonHome, math.huge, nil
	for player, profile in profiles do
		local root, humanoid = rootOf(player)
		if root and not profile.perks.friend then
			local flat = Vector3.new(root.Position.X, here.Y, root.Position.Z)
			local fromNest = (flat - Vector3.new(nestCenter.X, here.Y, nestCenter.Z)).Magnitude
			local distance = (flat - here).Magnitude
			if fromNest < Config.NEST_RADIUS and distance < targetDistance then
				target, targetDistance, prey = flat, distance, humanoid
			end
		end
	end
	if prey and targetDistance < 8 then
		prey.Health = 0
		return
	end
	local offset = target - here
	if offset.Magnitude > 0.5 then
		local step = math.min(offset.Magnitude, Config.DRAGON_SPEED * dt)
		local position = here + offset.Unit * step
		-- Turn smoothly instead of snapping round.
		local facing = CFrame.lookAt(position, position + offset.Unit)
		dragon.Body.CFrame = CFrame.new(position) * dragon.Body.CFrame.Rotation:Lerp(facing.Rotation, math.min(dt * 12, 1))
	end
end)

------------------------------------------------------------------ The bat
local function giveBat(player: Player, golden: boolean?)
	local tool = Instance.new("Tool")
	tool.Name = "Bat"
	tool.ToolTip = "Hit thieves to make them drop your egg"
	tool.CanBeDropped = false
	tool.Grip = CFrame.new(0, -1.4, 0)
	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Size = Vector3.new(0.6, 4, 0.6)
	handle.Color = if golden then Color3.fromRGB(255, 200, 40) else Color3.fromRGB(165, 110, 60)
	handle.Material = if golden then Enum.Material.Neon else Enum.Material.Wood
	handle.CanCollide = false
	handle.Massless = true
	handle.Parent = tool

	local ready = true
	tool.Activated:Connect(function()
		local root = rootOf(player)
		if not ready or not root then
			return
		end
		ready = false
		local swing = Instance.new("StringValue") -- plays Roblox's sword swing
		swing.Name = "toolanim"
		swing.Value = "Slash"
		swing.Parent = tool
		for other, profile in profiles do
			local otherRoot = rootOf(other)
			if other ~= player and otherRoot then
				local offset = otherRoot.Position - root.Position
				local near = offset.Magnitude < 9
				if near and (offset.Magnitude < 2 or offset.Unit:Dot(root.CFrame.LookVector) > 0.2) then
					if profile.carry then
						notice(player, "Got them! The egg went back.")
						notice(other, "You dropped the egg!")
						stopCarrying(profile)
					end
					knockEvent:FireClient(other, root.CFrame.LookVector)
				end
			end
		end
		task.wait(0.8)
		ready = true
	end)
	tool.Parent = player:FindFirstChildOfClass("Backpack")
end

------------------------------------------------------------ Saving, joining
local storeOk, store = pcall(function()
	return DataStoreService:GetDataStore("StealAnEgg_v1")
end)

local function save(profile: any): boolean
	if not profile.canSave then
		return false
	end
	local eggs, safeEggs = {}, {}
	for _, id in profile.owed do
		table.insert(safeEggs, { id = id, level = 1 })
	end
	for _, slot in profile.slots do
		table.insert(if slot.safe then safeEggs else eggs, { id = slot.id, level = slot.level })
	end
	local ok, err = pcall(function()
		store:SetAsync("player_" .. profile.player.UserId, {
			cash = profile.cash + profile.pending,
			rebirths = profile.rebirths,
			wins = profile.wins,
			eggs = eggs,
			safeEggs = safeEggs,
			receipts = profile.receipts,
			lastDaily = profile.lastDaily,
			pets = profile.pets,
		})
	end)
	if not ok then
		warn("Could not save " .. profile.player.Name .. ": " .. tostring(err))
	end
	return ok
end

local function vipTag(character: any)
	local head = character:FindFirstChild("Head")
	if not head or head:FindFirstChild("VipTag") then
		return
	end
	local board = Instance.new("BillboardGui")
	board.Name = "VipTag"
	board.Size = UDim2.fromScale(3, 1)
	board.StudsOffset = Vector3.new(0, 3, 0)
	board.MaxDistance = 80
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = "VIP"
	label.TextColor3 = Color3.fromRGB(255, 205, 50)
	label.TextStrokeTransparency = 0
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.Parent = board
	board.Parent = head
end

-- Things you can wear. Each is a folder of small parts held to the body.
local function wear(character: any, name: string, build: (any, any) -> ())
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or character:FindFirstChild(name) then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = name
	build(folder, root)
	folder.Parent = character
end

local function attach(folder: any, body: any, size: Vector3, offset: CFrame, color: Color3, material: any, round: boolean?): any
	local piece = Instance.new("Part")
	piece.Size = size
	piece.Color = color
	piece.Material = material
	piece.CanCollide = false
	piece.CanTouch = false
	piece.CanQuery = false
	piece.Massless = true
	if round then
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = piece
	end
	local weld = Instance.new("Weld")
	weld.Part0 = body
	weld.Part1 = piece
	weld.C0 = offset
	weld.Parent = piece
	piece.Parent = folder
	return piece
end

-- Pets, built from small parts around a point. They look towards -Z like players do.
local function buildPet(folder: any, root: any, key: string, at: CFrame, size: number)
	local rgb, plain, neon = Color3.fromRGB, Enum.Material.SmoothPlastic, Enum.Material.Neon
	local white, black = Color3.new(1, 1, 1), rgb(25, 20, 30)
	local function add(wide: number, high: number, long: number, x: number, y: number, z: number, color: Color3, material: any?, block: boolean?, turnX: number?, turnZ: number?): any
		return attach(folder, root, Vector3.new(wide, high, long) * size,
			at * CFrame.new(x * size, y * size, z * size) * CFrame.Angles(math.rad(turnX or 0), 0, math.rad(turnZ or 0)), color, material or plain, not block)
	end
	-- Everything that has a left and a right side.
	local function both(wide: number, high: number, long: number, x: number, y: number, z: number, color: Color3, material: any?, block: boolean?, turnX: number?, turnZ: number?)
		for _, side in { -1, 1 } do
			add(wide, high, long, x * side, y, z, color, material, block, turnX, (turnZ or 0) * side)
		end
	end
	local function eyes(x: number, y: number, z: number)
		both(0.3, 0.38, 0.16, x, y, z, black)
		both(0.12, 0.14, 0.1, x - 0.04, y + 0.08, z - 0.06, white, neon)
	end
	local function feet(x: number, front: number, back: number, high: number, color: Color3)
		both(0.42, high, 0.42, x, high / 2, front, color)
		both(0.42, high, 0.42, x, high / 2, back, color)
	end
	if key == "chick" then
		local yellow, orange = rgb(255, 220, 60), rgb(255, 145, 40)
		add(1.5, 1.4, 1.5, 0, 0.95, 0.1, yellow)
		add(1.15, 1.1, 1.1, 0, 1.9, -0.25, yellow)
		add(0.4, 0.24, 0.5, 0, 1.8, -0.85, orange)
		both(0.3, 0.8, 1, 0.75, 1, 0.15, rgb(245, 195, 35), nil, nil, 0, 14)
		both(0.4, 0.16, 0.6, 0.35, 0.12, -0.1, orange)
		add(0.2, 0.5, 0.2, 0, 2.5, -0.2, orange, nil, nil, 20)
		eyes(0.3, 2, -0.72)
	elseif key == "bunny" then
		local pink = rgb(255, 160, 195)
		add(1.4, 1.35, 1.8, 0, 0.95, 0.2, white)
		add(1.25, 1.2, 1.15, 0, 1.85, -0.6, white)
		both(0.38, 1.5, 0.28, 0.32, 2.95, -0.5, white, nil, nil, 6, -10)
		both(0.2, 1.1, 0.14, 0.32, 2.95, -0.63, pink, nil, nil, 6, -10)
		add(0.7, 0.7, 0.7, 0, 1.1, 1.2, white)
		add(0.24, 0.18, 0.18, 0, 1.75, -1.18, pink)
		feet(0.4, -0.4, 0.7, 0.45, white)
		eyes(0.33, 1.98, -1.1)
	elseif key == "fox" then
		local orange, dark = rgb(255, 125, 40), rgb(60, 35, 35)
		add(1.25, 1.2, 2, 0, 1.15, 0.2, orange)
		add(0.95, 0.8, 1, 0, 0.95, -0.45, white)
		add(1.35, 1.15, 1.15, 0, 1.95, -0.85, orange)
		add(0.6, 0.45, 0.8, 0, 1.7, -1.4, white)
		add(0.24, 0.2, 0.2, 0, 1.82, -1.8, black)
		both(0.5, 0.85, 0.3, 0.42, 2.65, -0.75, orange, nil, nil, 0, -14)
		both(0.24, 0.45, 0.2, 0.45, 2.65, -0.88, dark, nil, nil, 0, -14)
		add(0.85, 0.85, 1.7, 0, 1.6, 1.6, orange, nil, nil, 35)
		add(0.65, 0.65, 0.8, 0, 2.15, 2.25, white, nil, nil, 35)
		feet(0.38, -0.4, 0.8, 0.7, dark)
		eyes(0.36, 2.08, -1.36)
	elseif key == "unicorn" then
		add(1.3, 1.3, 2.1, 0, 1.6, 0.3, white)
		add(0.8, 1.5, 0.85, 0, 2.4, -0.6, white, nil, nil, -20)
		add(0.95, 0.95, 1.4, 0, 3.05, -1.1, white)
		add(0.7, 0.6, 0.5, 0, 2.9, -1.65, rgb(255, 200, 220))
		for step = 0, 2 do -- the horn gets thinner
			add(0.34 - step * 0.1, 0.5, 0.34 - step * 0.1, 0, 3.7 + step * 0.4, -1.35 - step * 0.12, rgb(255, 215, 70), neon, nil, -17)
		end
		for step = 0, 4 do -- rainbow mane and tail
			local color = Color3.fromHSV(step / 5.5, 0.55, 1)
			add(0.5, 0.65, 0.6, 0, 3.55 - step * 0.35, -0.75 + step * 0.22, color)
			add(0.45, 0.5, 0.5, 0, 2 - step * 0.22, 1.35 + step * 0.16, color)
		end
		feet(0.4, -0.35, 0.95, 1.1, rgb(240, 235, 250))
		both(0.24, 0.45, 0.2, 0.3, 3.6, -0.85, white)
		eyes(0.4, 3.12, -1.45)
	elseif key == "luckycat" then
		local gold, red, green = rgb(255, 200, 50), rgb(225, 35, 55), rgb(70, 235, 110)
		add(1.5, 1.6, 1.4, 0, 0.95, 0.1, gold)
		add(0.95, 1, 0.5, 0, 0.9, -0.5, rgb(255, 240, 190))
		add(1.5, 1.25, 1.25, 0, 2.15, -0.05, gold)
		both(0.45, 0.65, 0.3, 0.48, 2.85, 0, gold, nil, nil, 0, -18)
		both(0.22, 0.35, 0.2, 0.48, 2.85, -0.12, rgb(255, 150, 170), nil, nil, 0, -18)
		add(1.15, 0.3, 1.15, 0, 1.6, 0, red)
		add(0.36, 0.36, 0.36, 0, 1.45, -0.62, rgb(255, 240, 120), neon)
		add(0.45, 1.2, 0.45, 0.85, 2.15, -0.35, gold) -- the waving paw
		add(0.45, 0.8, 0.45, -0.7, 0.9, -0.45, gold, nil, nil, 35)
		both(0.5, 0.35, 0.7, 0.45, 0.2, -0.45, gold)
		add(0.2, 0.15, 0.15, 0, 2.1, -0.68, rgb(255, 120, 140))
		for step = 0, 3 do -- a four-leaf clover over its head
			add(0.42, 0.42, 0.18, math.cos(step * math.pi / 2) * 0.28, 3.75 + math.sin(step * math.pi / 2) * 0.28, 0, green, neon)
		end
		eyes(0.36, 2.28, -0.6)
	elseif key == "icephoenix" then
		local ice, blue, pale = rgb(110, 225, 255), rgb(40, 130, 255), rgb(220, 250, 255)
		add(1.2, 1.4, 1.7, 0, 1.4, 0, ice)
		add(0.85, 0.95, 0.6, 0, 1.3, -0.65, pale)
		add(0.95, 0.95, 0.95, 0, 2.35, -0.75, ice)
		add(0.3, 0.3, 0.6, 0, 2.25, -1.35, rgb(255, 205, 70))
		for step = 0, 2 do
			add(0.16, 0.8 - step * 0.12, 0.2, 0, 3 - step * 0.1, -0.7 + step * 0.28, pale, neon, nil, 15 + step * 22)
			both(2.1 - step * 0.35, 0.14, 0.7, 1.35 - step * 0.12, 2.1 - step * 0.42, 0.1 + step * 0.4, if step == 1 then blue else ice, neon, nil, 0, 32 - step * 20)
			add(0.35, 0.16, 2.2 - step * 0.2, (step - 1) * 0.5, 1.05 - step * 0.02, 1.7, if step == 1 then pale else blue, neon, nil, 14)
		end
		eyes(0.3, 2.48, -1.12)
	elseif key == "galaxydragon" then
		local night, violet, pink, star = rgb(50, 25, 110), rgb(160, 80, 255), rgb(255, 90, 210), rgb(255, 235, 130)
		add(1.4, 1.35, 2, 0, 1.35, 0.1, night)
		add(0.95, 0.95, 1.5, 0, 1.15, -0.2, violet)
		add(1.35, 1.2, 1.25, 0, 2.45, -0.85, night)
		add(0.85, 0.6, 0.75, 0, 2.2, -1.5, violet)
		both(0.24, 0.85, 0.24, 0.4, 3.25, -0.6, star, neon, nil, 25, -12)
		for step = 0, 2 do
			both(2 - step * 0.35, 0.14, 0.75, 1.45 - step * 0.15, 2.35 - step * 0.45, 0.15 + step * 0.4, if step == 1 then pink else violet, neon, nil, 0, 34 - step * 20)
			add(0.75 - step * 0.18, 0.7 - step * 0.18, 0.95, 0, 1.15 + step * 0.12, 1.35 + step * 0.7, night)
			add(0.2, 0.4, 0.4, 0, 2.15 - step * 0.2, 0.05 + step * 0.6, pink, neon)
		end
		add(0.6, 0.6, 0.6, 0, 1.6, 3.3, star, neon)
		for step = 1, 7 do
			add(0.16, 0.16, 0.16, math.cos(step * 2.4) * 0.72, 1.4 + math.sin(step * 1.7) * 0.5, math.sin(step * 2.4) * 0.9, white, neon)
		end
		feet(0.42, -0.45, 0.75, 0.75, night)
		both(0.34, 0.42, 0.18, 0.38, 2.6, -1.36, rgb(120, 255, 240), neon)
	end
end

local RED, DARK_RED, GOLD = Color3.fromRGB(210, 45, 45), Color3.fromRGB(120, 25, 30), Color3.fromRGB(255, 200, 40)
local function dress(profile: any)
	local character = profile.player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return
	end
	if profile.perks.jump then
		humanoid.UseJumpPower = false
		humanoid.JumpHeight = Config.JUMP_HEIGHT
	end
	if profile.perks.vip then
		vipTag(character)
	end
	if profile.perks.trail then
		wear(character, "RainbowTrail", function(folder, root)
			local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
			top.Position, bottom.Position = Vector3.new(0, 1, 0.5), Vector3.new(0, -2, 0.5)
			top.Parent, bottom.Parent = root, root
			local colors = {}
			for step = 0, 6 do
				table.insert(colors, ColorSequenceKeypoint.new(step / 6, Color3.fromHSV(step / 7, 0.8, 1)))
			end
			local trail = Instance.new("Trail")
			trail.Attachment0, trail.Attachment1 = top, bottom
			trail.Color = ColorSequence.new(colors)
			trail.Transparency = NumberSequence.new(0.1, 1)
			trail.Lifetime = 1.2
			trail.LightEmission = 0.5
			trail.Parent = folder
		end)
	end
	if profile.perks.wings then
		wear(character, "DragonWings", function(folder, root)
			for _, side in { -1, 1 } do
				local base = CFrame.new(side * 0.4, 0.8, 0.7) * CFrame.Angles(0, math.rad(side * -20), 0)
				for step, length in { 4.2, 3.6, 2.8 } do
					attach(folder, root, Vector3.new(length, 0.9, 0.15),
						base * CFrame.Angles(0, 0, math.rad(side * (50 - step * 28))) * CFrame.new(side * length / 2, 0, 0),
						if step == 2 then DARK_RED else RED, Enum.Material.SmoothPlastic, true)
				end
			end
		end)
	end
	local head = character:FindFirstChild("Head")
	if profile.perks.crown and head then
		wear(character, "GoldenCrown", function(folder)
			for step = 1, 8 do
				attach(folder, head, Vector3.new(0.5, if step % 2 == 0 then 0.8 else 0.45, 0.12),
					CFrame.new(0, 0.9, 0) * CFrame.Angles(0, math.rad(step * 45), 0) * CFrame.new(0, 0, 0.62), GOLD, Enum.Material.Neon)
			end
		end)
	end
	if profile.perks.pet then
		wear(character, "BabyDragon", function(folder, root)
			local at = CFrame.new(3.2, 2.2, 1)
			local plain = Enum.Material.SmoothPlastic
			attach(folder, root, Vector3.new(1.3, 1.2, 1.8), at, RED, plain, true)
			attach(folder, root, Vector3.new(1.1, 1.1, 1.1), at * CFrame.new(0, 0.7, -1), RED, plain, true)
			attach(folder, root, Vector3.new(0.7, 0.45, 0.6), at * CFrame.new(0, 0.55, -1.6), DARK_RED, plain, true)
			attach(folder, root, Vector3.new(0.4, 0.4, 1.4), at * CFrame.new(0, 0, 1.3), DARK_RED, plain, true)
			for _, side in { -1, 1 } do
				attach(folder, root, Vector3.new(1.6, 0.12, 1), at * CFrame.new(side * 1.1, 0.5, 0.1) * CFrame.Angles(0, 0, math.rad(side * 25)), DARK_RED, plain, true)
				attach(folder, root, Vector3.new(0.22, 0.3, 0.22), at * CFrame.new(side * 0.3, 0.9, -1.45), Color3.fromRGB(255, 230, 60), Enum.Material.Neon, true)
			end
		end)
	end
end

-- The best cash pet walks on the left, and the best lucky pet flies above it.
local function dressPets(profile: any)
	local character = profile.player.Character
	if not character then
		return
	end
	local lucky
	for _, pet in Config.LUCK_PETS do
		if profile.perks[pet.key] and (not lucky or pet.luck > lucky.luck) then
			lucky = pet
		end
	end
	for name, pet in { CashPet = cashPet(profile) or false, LuckyPet = lucky or false } do
		local old = character:FindFirstChild(name)
		if old and pet and old:GetAttribute("Pet") ~= pet.key then
			old:Destroy()
		end
		if pet then
			wear(character, name, function(folder, root)
				folder:SetAttribute("Pet", pet.key)
				buildPet(folder, root, pet.key, if pet.luck then CFrame.new(-4, 1.2, 1.5) else CFrame.new(-3.6, -3, 0.5), if pet.luck then 1 else 0.85)
			end)
		end
	end
end

local function onCharacter(profile: any, character: any)
	local player = profile.player
	stopCarrying(profile)
	local humanoid = character:WaitForChild("Humanoid", 10)
	character:WaitForChild("HumanoidRootPart", 10)
	task.wait(0.1) -- let Roblox finish its own spawn placement first
	if player.Character ~= character or not humanoid then
		return
	end
	humanoid.WalkSpeed = walkSpeed(profile)
	humanoid.Died:Connect(function()
		stopCarrying(profile)
	end)
	character:PivotTo(profile.plot.Floor.CFrame + Vector3.new(0, 4, 0))
	giveBat(player, profile.perks.vip)
	dress(profile)
	dressPets(profile)
end

---------------------------------------------------------------- Robux shop
local function givePerk(profile: any, key: string)
	if profile.perks[key] then
		return
	end
	profile.perks[key] = true
	profile.player:SetAttribute("Perk_" .. key, true)
	refresh(profile)
	local root, humanoid = rootOf(profile.player)
	if not root then
		return -- perks are applied on the next spawn
	end
	dress(profile)
	dressPets(profile)
	if key == "speed" and not profile.carry then
		humanoid.WalkSpeed = walkSpeed(profile)
	elseif key == "vip" then
		for _, holder in { profile.player.Character, profile.player:FindFirstChildOfClass("Backpack") } do
			local bat = holder:FindFirstChild("Bat")
			if bat then
				bat:Destroy()
				giveBat(profile.player, true)
			end
		end
	end
end

local function giveProduct(profile: any, product: any)
	if product.key == "rain" then
		rainUntil = math.max(rainUntil, workspace:GetServerTimeNow()) + Config.RAIN_SECONDS
		map:SetAttribute("RainUntil", rainUntil)
		for player in profiles do
			notice(player, profile.player.DisplayName .. " started an EGG RAIN!")
		end
	elseif product.key == "potion" then
		sleepUntil = math.max(sleepUntil, os.clock()) + Config.POTION_SECONDS
		for player in profiles do
			notice(player, profile.player.DisplayName .. " put the dragon to sleep! Grab the eggs!")
		end
	elseif product.key == "friend" then
		givePerk(profile, "friend") -- not saved, so it ends when the player leaves
		notice(profile.player, "The dragon is your friend until you leave the game!")
	elseif product.key == "shield" then
		profile.lockedUntil = math.max(profile.lockedUntil, workspace:GetServerTimeNow()) + Config.SHIELD_SECONDS
		profile.plot:SetAttribute("LockedUntil", profile.lockedUntil)
		notice(profile.player, "Your base is shielded!")
	elseif product.egg then
		giveSafeEgg(profile, product.egg)
		announce(profile, product.egg)
	else
		local amount = Config.cashAmount(income(profile), product.minutes, product.least)
		profile.cash += amount
		refresh(profile)
		notice(profile.player, "You got " .. Config.money(amount) .. "!")
	end
end

-- Roblox calls this for every paid product, and repeats it until we answer
-- PurchaseGranted. We only answer that once the purchase is safely saved, and
-- remember each receipt so that nobody is paid twice or loses their Robux.
MarketplaceService.ProcessReceipt = function(receipt: any): any
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	local profile = player and profiles[player]
	if not profile or not profile.canSave then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	if not table.find(profile.receipts, receipt.PurchaseId) then
		local product
		for _, each in Config.PRODUCTS do
			if each.id ~= 0 and each.id == receipt.ProductId then
				product = each
			end
		end
		if not product then
			warn("Unknown product " .. tostring(receipt.ProductId) .. ": check the ids in Config")
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		table.insert(profile.receipts, receipt.PurchaseId)
		if #profile.receipts > 50 then
			table.remove(profile.receipts, 1)
		end
		giveProduct(profile, product)
	end
	return if save(profile)
		then Enum.ProductPurchaseDecision.PurchaseGranted
		else Enum.ProductPurchaseDecision.NotProcessedYet
end

MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player: Player, passId: number, bought: boolean)
	local profile = profiles[player]
	for _, pass in Config.PASSES do
		if profile and bought and pass.id ~= 0 and pass.id == passId then
			givePerk(profile, pass.key)
			notice(player, "Thank you! " .. pass.name .. " is yours.")
		end
	end
end)

local function loadPasses(profile: any)
	for _, pass in Config.PASSES do
		if pass.id ~= 0 then
			task.spawn(function()
				for _ = 1, 3 do
					local ok, owns = pcall(function()
						return MarketplaceService:UserOwnsGamePassAsync(profile.player.UserId, pass.id)
					end)
					if ok then
						if owns and profiles[profile.player] == profile then
							givePerk(profile, pass.key)
						end
						return
					end
					task.wait(3)
				end
			end)
		end
	end
end

local function buy(profile: any, key: any)
	local player = profile.player
	local free = RunService:IsStudio()
	for _, list in { Config.PASSES, Config.PRODUCTS } do
		for _, each in list do
			if each.key == key and (each.luck or each.random) and not profile.luckAllowed then
				notice(player, "Sorry, luck items are not available in your country.")
				return
			end
		end
	end
	for _, pass in Config.PASSES do
		if pass.key == key and not profile.perks[key] then
			if pass.id ~= 0 then
				MarketplaceService:PromptGamePassPurchase(player, pass.id)
			elseif free then
				givePerk(profile, key)
				notice(player, "Studio test: " .. pass.name .. " is on")
			end
		end
	end
	for _, product in Config.PRODUCTS do
		if product.key == key then
			if product.egg and not freeSlot(profile) then
				notice(player, "Your base is full! Sell an egg first.")
			elseif profile.perks[key] then -- never sell it twice in one visit
				notice(player, "You already have " .. product.name .. "!")
			elseif product.id == 0 then
				if free then
					giveProduct(profile, product)
				end
			elseif profile.canSave then
				MarketplaceService:PromptProductPurchase(player, product.id)
			else -- never take Robux for something we could not save
				notice(player, "The shop is resting. Please rejoin and try again.")
			end
		end
	end
end

local function buyPet(profile: any, key: any)
	for _, pet in Config.CASH_PETS do
		if pet.key == key and not profile.pets[key] then
			local best = cashPet(profile)
			if best and best.multiplier >= pet.multiplier then
				notice(profile.player, "You already have a better pet!")
			elseif profile.cash < pet.cost then
				notice(profile.player, "You need " .. Config.money(pet.cost))
			else
				profile.cash -= pet.cost
				profile.pets[key] = true
				profile.player:SetAttribute("Pet_" .. key, true)
				refresh(profile)
				dressPets(profile)
				notice(profile.player, pet.name .. " is yours! You now earn " .. pet.multiplier .. "x cash.")
			end
		end
	end
end

-- Some countries do not allow paid luck. Until Roblox says yes, nothing with luck is sold.
local function loadPolicy(profile: any)
	for _ = 1, 3 do
		local ok, policy = pcall(function()
			return PolicyService:GetPolicyInfoForPlayerAsync(profile.player)
		end)
		if ok then
			profile.luckAllowed = not policy.ArePaidRandomItemsRestricted
			profile.player:SetAttribute("LuckAllowed", profile.luckAllowed)
			return
		end
		task.wait(3)
	end
end

local function claimDaily(profile: any)
	if not profile.canSave and not RunService:IsStudio() then
		notice(profile.player, "The gift is resting. Please rejoin and try again.")
		return
	end
	if os.time() < profile.lastDaily + Config.DAILY_HOURS * 3600 then
		return
	end
	profile.lastDaily = os.time()
	profile.player:SetAttribute("NextDaily", profile.lastDaily + Config.DAILY_HOURS * 3600)
	local amount = Config.cashAmount(income(profile), Config.DAILY_MINUTES, Config.DAILY_LEAST)
	profile.cash += amount
	refresh(profile)
	notice(profile.player, "Daily gift: " .. Config.money(amount) .. "! Come back tomorrow.")
	save(profile)
end

local joining: { [Player]: boolean } = {}
local function onPlayer(player: Player)
	if joining[player] or profiles[player] then
		return
	end
	joining[player] = true
	local loaded, saved = false, nil
	if storeOk then
		loaded, saved = pcall(function()
			return store:GetAsync("player_" .. player.UserId)
		end)
	end
	joining[player] = nil
	if player.Parent ~= Players then
		return -- left while loading
	end
	local plot
	for _, each in plots do
		if not each:GetAttribute("Owner") then
			plot = each
			break
		end
	end
	if not plot then
		player:Kick("This server is full. Please try another one!")
		return
	end
	plot:SetAttribute("Owner", player.DisplayName)

	local folder = Instance.new("Folder")
	folder.Name = "leaderstats"
	local stats = {}
	for _, name in { "Cash", "Eggs", "Wins", "Rebirths" } do
		local value = Instance.new("IntValue")
		value.Name = name
		value.Parent = folder
		stats[name] = value
	end
	local profile = {
		player = player, plot = plot, stats = stats, slots = {}, carry = nil, pending = 0,
		cash = Config.START_CASH, rebirths = 0, lockedUntil = 0,
		perks = {}, receipts = {}, lastDaily = 0, owed = {}, nextAutoSteal = 0,
		wins = 0, nextBattle = 0, pets = {}, luckAllowed = false,
		canSave = loaded, -- never save after a failed load: it would erase progress
	}
	profiles[player] = profile
	player:SetAttribute("Plot", tonumber(plot.Name))
	if type(saved) == "table" then
		profile.cash = saved.cash or Config.START_CASH
		profile.rebirths = saved.rebirths or 0
		profile.receipts = saved.receipts or {}
		profile.lastDaily = saved.lastDaily or 0
		profile.wins = saved.wins or 0
		for _, pet in Config.CASH_PETS do
			if saved.pets and saved.pets[pet.key] then
				profile.pets[pet.key] = true
				player:SetAttribute("Pet_" .. pet.key, true)
			end
		end
		for _, egg in saved.safeEggs or {} do -- first, so they always get a place
			if not Config.BY_ID[egg.id] then
				continue
			elseif freeSlot(profile) then
				addEgg(profile, egg.id, egg.level, true)
			else
				table.insert(profile.owed, egg.id)
			end
		end
		for _, egg in saved.eggs or {} do
			if Config.BY_ID[egg.id] and freeSlot(profile) then
				addEgg(profile, egg.id, egg.level)
			end
		end
	end
	player:SetAttribute("NextDaily", profile.lastDaily + Config.DAILY_HOURS * 3600)
	lock(profile)
	refresh(profile)
	folder.Parent = player
	loadPasses(profile)
	task.spawn(loadPolicy, profile)

	player.CharacterAdded:Connect(function(character)
		onCharacter(profile, character)
	end)
	if player.Character then
		task.spawn(onCharacter, profile, player.Character)
	end
	notice(player, if loaded then "Buy eggs from the conveyor!" else "Saving is off right now. Have fun!")
end

local function onLeave(player: Player)
	local profile = profiles[player]
	if not profile then
		return
	end
	if profile.settle then
		profile.settle()
	end
	stopCarrying(profile)
	for _, slot in profile.slots do
		if slot.thief and profiles[slot.thief] then
			notice(slot.thief, "The owner left, so the egg is gone.")
			stopCarrying(profiles[slot.thief])
		end
		slot.part:Destroy()
	end
	profiles[player] = nil
	challenges[player] = nil
	profile.plot:SetAttribute("Owner", nil)
	profile.plot:SetAttribute("LockedUntil", nil)
	profile.plot:SetAttribute("Pending", nil)
	save(profile)
end

local function rebirth(profile: any)
	local player = profile.player
	local cost = rebirthCost(profile)
	if profile.settle then
		notice(player, "Finish your battle first!")
		return
	end
	if profile.cash < cost then
		notice(player, "Rebirth costs " .. Config.money(cost))
		return
	end
	for index = 1, SLOTS do
		if profile.slots[index] and not profile.slots[index].safe then
			removeEgg(profile, index)
		end
	end
	profile.rebirths += 1
	profile.cash = Config.START_CASH
	profile.pending = 0
	refresh(profile)
	notice(player, "Rebirth! You now earn more from every egg.")
end

---------------------------------------------------------- Merging, battles
local function merge(profile: any)
	local best, bestValue = nil, -1
	for a = 1, SLOTS do
		for b = a + 1, SLOTS do
			local one, two = profile.slots[a], profile.slots[b]
			if one and two and one.id == two.id and one.level == two.level and one.level < Config.MAX_LEVEL
				and not one.thief and not two.thief then
				-- Best eggs first, and keep Robux eggs together when possible.
				local value = Config.earns(one.id, one.level) * 2 + (if one.safe == two.safe then 1 else 0)
				if value > bestValue then
					best, bestValue = { a, b }, value
				end
			end
		end
	end
	if not best then
		notice(profile.player, "Get 2 of the same egg and level to merge!")
		return
	end
	local one, two = profile.slots[best[1]], profile.slots[best[2]]
	removeEgg(profile, best[1])
	removeEgg(profile, best[2])
	addEgg(profile, one.id, one.level + 1, one.safe or two.safe)
	notice(profile.player, "Merged! You made a " .. Config.title(one.id, one.level + 1) .. "!")
end

local function champion(profile: any): Slot?
	local best
	for _, slot in profile.slots do
		if slot.thief then
			continue -- being stolen or already in a battle
		elseif not best or Config.earns(slot.id, slot.level) > Config.earns(best.id, best.level) then
			best = slot
		end
	end
	return best
end

local function canBattle(profile: any, tell: Player): boolean
	local wait = math.ceil(profile.nextBattle - os.clock())
	if wait > 0 then
		notice(tell, profile.player.DisplayName .. "'s egg is resting for " .. wait .. "s")
	elseif not champion(profile) then
		notice(tell, profile.player.DisplayName .. " needs an egg to battle!")
	else
		return true
	end
	return false
end

-- rival is another player's profile, or nil for a wild egg.
local function battle(profile: any, rival: any)
	local mine = champion(profile) :: Slot
	local other: any = rival and champion(rival)
	if not rival then
		local near = table.find(Config.EGGS, Config.BY_ID[mine.id]) + math.random(-1, 1)
		local wild = Config.EGGS[math.clamp(near, 1, #Config.EGGS - 2)] -- never the elite or cosmic
		other = { id = wild.id, level = math.random(1, mine.level) }
	end
	local power, otherPower = Config.earns(mine.id, mine.level), Config.earns(other.id, other.level)
	if rival and power == otherPower then
		for _, each in { profile, rival } do
			notice(each.player, "Both eggs have the same power. It's a draw!")
		end
		return
	end
	local won = power >= otherPower
	local show = {
		{ name = profile.player.DisplayName, id = mine.id, level = mine.level, power = power },
		{ name = if rival then rival.player.DisplayName else "Wild egg", id = other.id, level = other.level, power = otherPower },
	}
	local winner, loser = if won then profile else rival, if won then rival else profile
	local lost: any = if won then other else mine

	-- Runs once: when the show ends, or as soon as a fighter leaves, so nobody
	-- can keep an egg by quitting.
	local settled = false
	local function settle()
		if settled then
			return
		end
		settled = true
		for fighter, slot in { [profile] = mine, [rival or false] = other } do
			if fighter then
				fighter.settle = nil
				setTaken(slot, nil)
			end
		end
		if not winner then
			notice(profile.player, "The wild egg won. You keep your egg. Try again soon!")
			return
		end
		local prize = Config.cashAmount(income(winner), Config.BATTLE_MINUTES, Config.BATTLE_LEAST)
		winner.cash += prize
		winner.wins += 1
		local text = "You won! +" .. Config.money(prize)
		if loser then
			local title = Config.title(lost.id, lost.level)
			local index
			for each, slot in loser.slots do
				if slot == lost then
					index = each
				end
			end
			if lost.safe or not index then
				notice(loser.player, "You lost, but your " .. title .. " is protected.")
			else
				removeEgg(loser, index)
				refresh(loser)
				notice(loser.player, "You lost the battle and your " .. title .. "!")
				if freeSlot(winner) then
					addEgg(winner, lost.id, lost.level)
					text ..= " and their " .. title .. "!"
				else
					winner.cash += Config.sells(lost.id, lost.level)
					text ..= ". Base full, so their egg was sold for " .. Config.money(Config.sells(lost.id, lost.level))
				end
			end
		end
		refresh(winner)
		notice(winner.player, text)
	end

	for fighter, slot in { [profile] = mine, [rival or false] = other } do
		if fighter then
			fighter.nextBattle = os.clock() + Config.BATTLE_EVERY
			fighter.settle = settle
			setTaken(slot, true) -- cannot be sold, merged or stolen meanwhile
			battleEvent:FireClient(fighter.player, "show", show, if won then 1 else 2)
		end
	end
	task.wait(Config.BATTLE_SECONDS)
	settle()
end

local function challenge(profile: any, target: any)
	if target == "wild" then
		if canBattle(profile, profile.player) then
			battle(profile, nil)
		end
		return
	end
	local rivalPlayer = type(target) == "number" and Players:GetPlayerByUserId(target)
	local rival = rivalPlayer and profiles[rivalPlayer]
	if not rival or rival == profile or not canBattle(profile, profile.player) or not canBattle(rival, profile.player) then
		return
	end
	local asked = challenges[rivalPlayer]
	if asked and os.clock() < asked.ends then
		notice(profile.player, rivalPlayer.DisplayName .. " is busy. Try again soon!")
		return
	end
	challenges[rivalPlayer] = { from = profile, ends = os.clock() + 15 }
	local theirs, yours = champion(profile) :: Slot, champion(rival) :: Slot
	battleEvent:FireClient(rivalPlayer, "ask", string.format("%s: %s (power %s) VS your %s (power %s)\nThe loser loses the egg!",
		profile.player.DisplayName, Config.title(theirs.id, theirs.level), Config.money(Config.earns(theirs.id, theirs.level)):sub(2),
		Config.title(yours.id, yours.level), Config.money(Config.earns(yours.id, yours.level)):sub(2)))
	notice(profile.player, "Waiting for " .. rivalPlayer.DisplayName .. "...")
end

local function answer(profile: any, yes: any)
	local asked = challenges[profile.player]
	challenges[profile.player] = nil
	if not asked or os.clock() > asked.ends or profiles[asked.from.player] ~= asked.from then
		return
	elseif yes ~= true then
		notice(asked.from.player, profile.player.DisplayName .. " said no thanks.")
	elseif canBattle(profile, profile.player) and canBattle(asked.from, profile.player) then
		battle(asked.from, profile)
	end
end

actionEvent.OnServerEvent:Connect(function(player, action, key)
	local profile = profiles[player]
	if not profile then
		return
	elseif action == "rebirth" then
		rebirth(profile)
	elseif action == "daily" then
		claimDaily(profile)
	elseif action == "buy" then
		buy(profile, key)
	elseif action == "merge" then
		merge(profile)
	elseif action == "pet" then
		buyPet(profile, key)
	elseif action == "battle" then
		challenge(profile, key)
	elseif action == "answer" then
		answer(profile, key)
	end
end)

------------------------------------------- Events, mystery gifts and eggs
local clouds = Instance.new("Clouds")
clouds.Cover = 0.55
clouds.Density = 0.6
clouds.Color = Color3.new(1, 1, 1)
clouds.Parent = workspace:FindFirstChildOfClass("Terrain")

local surprises = Instance.new("Folder")
surprises.Name = "Surprises"
surprises.Parent = map
local goldUntil = 0
local function isChristmas(): boolean
	return os.time() < Config.CHRISTMAS_ENDS
end

local function hatch(profile: any, id: string)
	if freeSlot(profile) then
		local slot, index = addEgg(profile, id, 1)
		announce(profile, id)
		task.spawn(autoSteal, profile, slot, index)
	else
		profile.cash += Config.sells(id, 1)
		refresh(profile)
		notice(profile.player, "Base full! Your " .. Config.BY_ID[id].name .. " was sold for " .. Config.money(Config.sells(id, 1)))
	end
end

local function openMysteryEgg(profile: any)
	hatch(profile, pickEgg(Config.FIRST_RARE))
end

local function openGift(profile: any)
	local roll, prize = math.random() * 100, Config.GIFTS[1]
	for _, each in Config.GIFTS do
		roll -= each.chance
		if roll <= 0 then
			prize = each
			break
		end
	end
	if prize.egg then
		notice(profile.player, "Mystery Gift: a Mystery Egg!")
		openMysteryEgg(profile)
	elseif prize.shield then
		profile.lockedUntil = math.max(profile.lockedUntil, workspace:GetServerTimeNow()) + prize.shield
		profile.plot:SetAttribute("LockedUntil", profile.lockedUntil)
		notice(profile.player, "Mystery Gift: your base is locked " .. prize.shield .. "s longer!")
	else
		local amount = Config.cashAmount(income(profile), prize.minutes, prize.least)
		profile.cash += amount
		refresh(profile)
		notice(profile.player, "Mystery Gift: " .. Config.money(amount) .. "!")
	end
end

local function giftBox(christmas: boolean): any
	local gift = Instance.new("Part")
	gift.Size = Vector3.new(3.4, 3, 3.4)
	gift.Color = if not christmas then Color3.fromHSV(math.random(), 0.75, 1)
		elseif math.random(2) == 1 then Color3.fromRGB(215, 35, 50) else Color3.fromRGB(30, 150, 65)
	gift.Material = Enum.Material.SmoothPlastic
	local plain = Enum.Material.SmoothPlastic
	attach(gift, gift, Vector3.new(3.8, 0.8, 3.8), CFrame.new(0, 1.6, 0), gift.Color, plain)
	attach(gift, gift, Vector3.new(0.7, 3.9, 3.9), CFrame.new(0, 0.1, 0), Color3.new(1, 1, 1), plain)
	attach(gift, gift, Vector3.new(3.9, 3.9, 0.7), CFrame.new(0, 0.1, 0), Color3.new(1, 1, 1), plain)
	for _, side in { -1, 1 } do -- the bow
		attach(gift, gift, Vector3.new(1.8, 1, 0.8), CFrame.new(side * 0.8, 2.5, 0) * CFrame.Angles(0, 0, math.rad(side * 25)), GOLD, plain, true)
	end
	return gift
end

-- Drops something from the sky, and the first player to open it wins. kind is
-- "gift", "present" (Christmas), "mystery", or the id of an event's special egg.
local function dropSurprise(kind: string)
	local special = Config.BY_ID[kind]
	local isEgg = special ~= nil or kind == "mystery"
	local thing = if special then EggLook.make(special, 1.8) elseif isEgg then EggLook.make(Config.MYSTERY_EGG, 1.2) else giftBox(kind == "present")
	thing.Name = if special then special.name elseif isEgg then "Mystery Egg" elseif kind == "present" then "Christmas Present" else "Mystery Gift"
	thing.Anchored = true
	thing.CanCollide = false
	local board = Instance.new("BillboardGui")
	board.Size = UDim2.fromScale(8, 2)
	board.StudsOffset = Vector3.new(0, 4.5, 0)
	board.MaxDistance = 160
	if special then -- a sign and a beam of light that everyone can see from far away
		board.Size = UDim2.new(10, 80, 2.5, 20)
		board.StudsOffset = Vector3.new(0, 7, 0)
		board.MaxDistance = 2000
		board.AlwaysOnTop = true
		attach(thing, thing, Vector3.new(2.5, 200, 2.5), CFrame.new(0, 100, 0), Config.RARITY_COLORS.EVENT, Enum.Material.Neon).Transparency = 0.6
	end
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = if special then "ONLY ONE: " .. thing.Name else "? " .. thing.Name .. " ?"
	label.TextColor3 = if special then Config.RARITY_COLORS.EVENT elseif isEgg then Color3.fromRGB(215, 150, 255) else Color3.fromRGB(255, 225, 60)
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	local outline = Instance.new("UIStroke")
	outline.Thickness = 2
	outline.Parent = label
	label.Parent = board
	board.Parent = thing
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "Prompt"
	prompt.ObjectText = thing.Name
	prompt.ActionText = "Open (free)"
	prompt.HoldDuration = 0.3
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Parent = thing
	if special then
		prompt.ActionText = "Take it (free)"
	end

	-- On the grass between the conveyors and the bases, near the bases in use.
	local count = 0
	for _ in profiles do
		count += 1
	end
	local reach = math.min(150 + count * 10, 380)
	local x = math.random(24, 36) * (if math.random(2) == 1 then 1 else -1)
	local z = math.random(70, reach) * (if math.random(2) == 1 then 1 else -1)
	local ground = CFrame.new(x, if special then 3.8 elseif isEgg then 2.6 else 1.6, z)
	EggLook.place(thing, ground + Vector3.new(0, 70, 0))
	local opened = false
	prompt.Triggered:Connect(function(player: Player)
		local profile = profiles[player]
		if opened or not profile then
			return
		end
		if special and not freeSlot(profile) then
			notice(player, "Your base is full! Sell an egg, quick!")
			return
		end
		opened = true
		thing:Destroy()
		if special then
			hatch(profile, kind)
		elseif isEgg then
			openMysteryEgg(profile)
		else
			openGift(profile)
		end
	end)
	thing.Parent = surprises
	TweenService:Create(thing, TweenInfo.new(1.6, Enum.EasingStyle.Bounce, Enum.EasingDirection.Out), { CFrame = ground }):Play()
	task.delay(Config.SURPRISE_SECONDS, function()
		if not opened then
			opened = true
			thing:Destroy()
		end
	end)
end

local function startEvent(event: any)
	local seconds = event.seconds or Config.EVENT_SECONDS
	local ends = workspace:GetServerTimeNow() + seconds
	map:SetAttribute("EventName", event.name)
	map:SetAttribute("EventEnds", ends)
	for player in profiles do
		notice(player, event.name .. "! " .. event.text)
	end
	task.delay(Config.SPECIAL_AFTER, function()
		for _, egg in Config.EGGS do
			if egg.event == event.key then
				dropSurprise(egg.id)
				for player in profiles do
					notice(player, "The only " .. egg.name .. " is falling! Follow the light!")
				end
			end
		end
	end)
	if event.key == "gold" then
		goldUntil = ends
		map:SetAttribute("GoldUntil", ends)
	elseif event.key == "rain" then
		rainUntil = math.max(rainUntil, ends) -- never shortens a rain somebody bought
		map:SetAttribute("RainUntil", rainUntil)
	elseif event.key == "nap" then
		sleepUntil = math.max(sleepUntil, os.clock() + seconds)
	else
		local count = 0
		for _ in profiles do
			count += 1
		end
		local drops = math.clamp(4 + count, 5, 20) * (if event.key == "christmas" then 2 else 1)
		for _ = 1, drops do
			dropSurprise(if event.key == "mystery" then "mystery" elseif event.key == "christmas" then "present" else "gift")
			task.wait(seconds * 0.7 / drops)
		end
	end
end

task.spawn(function()
	local last: any, wait = nil, if isChristmas() then Config.CHRISTMAS_FIRST else Config.EVENT_FIRST
	while true do
		map:SetAttribute("NextEvent", workspace:GetServerTimeNow() + wait)
		task.wait(wait)
		local event: any = Config.CHRISTMAS
		if not isChristmas() or last == event then
			repeat
				event = Config.EVENTS[math.random(#Config.EVENTS)]
			until event ~= last or #Config.EVENTS == 1
		end
		last, wait = event, Config.EVENT_EVERY
		task.spawn(startEvent, event)
	end
end)

task.spawn(function()
	while true do
		task.wait(Config.GIFT_EVERY)
		if next(profiles) then
			dropSurprise(if isChristmas() then "present" else "gift")
		end
	end
end)

-- Christmas trees beside the dragon. EggClient makes the snow.
local function christmasTree(parent: any, x: number, z: number)
	local function block(size: Vector3, y: number, turn: number, color: Color3, material: any)
		local part = Instance.new("Part")
		part.Anchored = true
		part.CanCollide = false
		part.Size = size
		part.CFrame = CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(turn), 0)
		part.Color = color
		part.Material = material
		part.Parent = parent
	end
	block(Vector3.new(2.5, 5, 2.5), 2.5, 0, Color3.fromRGB(120, 75, 45), Enum.Material.Wood)
	for layer = 0, 5 do
		local wide = 12 - layer * 1.9
		local y = 5.5 + layer * 2.6
		for turn = 0, 45, 45 do
			block(Vector3.new(wide, 2.6, wide), y, turn, Color3.fromRGB(25, 130, 60), Enum.Material.SmoothPlastic)
			block(Vector3.new(wide * 0.8, 0.4, wide * 0.8), y + 1.4, turn, Color3.new(1, 1, 1), Enum.Material.SmoothPlastic)
		end
		for step = 1, 6 do -- lights
			local angle = math.rad(step * 60 + layer * 30)
			local light = Instance.new("Part")
			light.Shape = Enum.PartType.Ball
			light.Anchored = true
			light.CanCollide = false
			light.Size = Vector3.new(1, 1, 1)
			light.Position = Vector3.new(x + math.cos(angle) * wide * 0.56, y - 0.6, z + math.sin(angle) * wide * 0.56)
			light.Color = Color3.fromHSV((step + layer) % 6 / 6, 0.8, 1)
			light.Material = Enum.Material.Neon
			light.Parent = parent
		end
	end
	for turn = 0, 45, 45 do -- the star
		block(Vector3.new(2.4, 2.4, 2.4), 22, turn, Color3.fromRGB(255, 215, 70), Enum.Material.Neon)
	end
end

if isChristmas() then
	map:SetAttribute("Christmas", true)
	local trees = Instance.new("Folder")
	trees.Name = "ChristmasTrees"
	for _, side in { -1, 1 } do
		christmasTree(trees, 30, side * 58)
		christmasTree(trees, -30, side * 58)
	end
	trees.Parent = map
	task.spawn(function()
		while isChristmas() do
			task.wait(60)
		end
		map:SetAttribute("Christmas", nil)
		trees:Destroy()
	end)
end

---------------------------------------------------------------- Main loops
local function near(root: any, part: any, distance: number): boolean
	local offset = root.Position - part.Position
	return Vector3.new(offset.X, 0, offset.Z).Magnitude < distance and math.abs(offset.Y) < 10
end

task.spawn(function() -- stepping on pads, and bringing eggs home
	while task.wait(0.15) do
		for _, nest in nests do
			if nest.refillAt and os.clock() > nest.refillAt then
				fillNest(nest)
			end
		end
		for player, profile in profiles do
			if #profile.owed > 0 and freeSlot(profile) then
				addEgg(profile, table.remove(profile.owed, 1), 1, true)
			end
			local root = rootOf(player)
			if root then
				local plot = profile.plot
				if profile.pending >= 1 and near(root, plot.CollectPad, 4.5) then
					profile.cash += profile.pending
					profile.pending = 0
					refresh(profile)
				end
				local unlockedFor = workspace:GetServerTimeNow() - profile.lockedUntil
				if unlockedFor > Config.LOCK_COOLDOWN and near(root, plot.LockButton, 4) then
					lock(profile)
					notice(player, "Base locked!")
				end
				if profile.carry then
					local offset = root.Position - plot.Floor.Position
					local size = plot.Floor.Size
					if math.abs(offset.X) < size.X / 2 and math.abs(offset.Z) < size.Z / 2 then
						deliver(profile)
					end
				end
			end
		end
	end
end)

task.spawn(function() -- eggs earn money
	while task.wait(1) do
		map:SetAttribute("Luck", serverLuck())
		for _, profile in profiles do
			profile.pending += income(profile) * (if workspace:GetServerTimeNow() < goldUntil then 2 else 1)
			if profile.perks.collect then
				profile.cash += profile.pending
				profile.pending = 0
				refresh(profile)
			end
			profile.plot:SetAttribute("Pending", profile.pending)
		end
	end
end)

task.spawn(function()
	while task.wait(120) do
		for _, player in Players:GetPlayers() do
			if profiles[player] then
				save(profiles[player])
			end
		end
	end
end)

Players.PlayerAdded:Connect(onPlayer)
Players.PlayerRemoving:Connect(onLeave)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayer, player)
end

game:BindToClose(function()
	local waiting = 0
	for _, profile in profiles do
		waiting += 1
		task.spawn(function()
			save(profile)
			waiting -= 1
		end)
	end
	local deadline = os.clock() + 20
	while waiting > 0 and os.clock() < deadline do
		task.wait()
	end
end)
