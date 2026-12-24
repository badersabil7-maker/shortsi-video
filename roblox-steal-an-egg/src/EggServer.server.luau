-- Steal an Egg: server rules. The server decides all money, eggs and stealing.
local DataStoreService = game:GetService("DataStoreService")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage:WaitForChild("Config")) :: any
local actionEvent = ReplicatedStorage:WaitForChild("Action") :: RemoteEvent
local noticeEvent = ReplicatedStorage:WaitForChild("Notice") :: RemoteEvent
local knockEvent = ReplicatedStorage:WaitForChild("Knock") :: RemoteEvent

local map = workspace:WaitForChild("Map") :: any
local eggFolder = map.Eggs
local plots = map.Plots:GetChildren()
local SLOTS = #plots[1].Slots:GetChildren()

type Slot = { id: string, part: any, thief: any }
-- One table per player. An egg being stolen stays in the victim's slot
-- until it is delivered, so an egg can never be lost or doubled.
local profiles: { [Player]: any } = {}

local function notice(player: Player, text: string)
	noticeEvent:FireClient(player, text)
end

---------------------------------------------------------------- Making eggs
local function makeEgg(id: string, caption: string, action: string?, hold: number?): any
	local info = Config.BY_ID[id]
	local egg = Instance.new("Part")
	egg.Name = info.name
	egg.Size = Vector3.new(3, 4, 3)
	egg.Color = info.color
	egg.Material = if info.price >= 8000 then Enum.Material.Neon else Enum.Material.SmoothPlastic
	egg.Anchored = true
	egg.CanCollide = false
	egg.CanTouch = false
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.Sphere
	mesh.Parent = egg

	local board = Instance.new("BillboardGui")
	board.Name = "Label"
	board.Size = UDim2.fromScale(7, 2.4)
	board.StudsOffset = Vector3.new(0, 3.6, 0)
	board.MaxDistance = 70
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.TextColor3 = info.color
	label.TextStrokeTransparency = 0
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.Text = info.name .. "\n" .. info.rarity .. "\n" .. caption
	label.Parent = board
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

local function pickEgg(firstIndex: number): string
	local total = 0
	for index = firstIndex, #Config.EGGS do
		total += Config.EGGS[index].chance
	end
	local roll = math.random() * total
	for index = firstIndex, #Config.EGGS do
		roll -= Config.EGGS[index].chance
		if roll <= 0 then
			return Config.EGGS[index].id
		end
	end
	return Config.EGGS[firstIndex].id
end

------------------------------------------------------------- Player numbers
local function income(profile: any): number
	local total = 0
	for _, slot in profile.slots do
		total += Config.BY_ID[slot.id].income
	end
	-- Always at least $1 a second, so nobody gets stuck with nothing.
	total = math.max(total, 1) * (1 + profile.rebirths * Config.REBIRTH_BONUS)
	if profile.perks.double then
		total *= 2
	end
	if profile.perks.vip then
		total *= Config.VIP_BONUS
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
	local count = 0
	for _ in profile.slots do
		count += 1
	end
	local player = profile.player
	profile.stats.Cash.Value = math.floor(profile.cash)
	profile.stats.Eggs.Value = count
	profile.stats.Rebirths.Value = profile.rebirths
	player:SetAttribute("Cash", profile.cash)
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
local nest: any = { id = nil, part = nil, thief = nil }

-- Shows whether an egg is at home (solid) or being carried off (ghostly).
local function setTaken(source: any, thief: any)
	source.thief = thief
	if source.part then
		source.part.Transparency = if thief then 0.75 else 0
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
	local visual = makeEgg(source.id, "STOLEN!")
	visual.CFrame = root.CFrame + Vector3.new(0, 5, 0)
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

local function addEgg(profile: any, id: string)
	local index = freeSlot(profile) :: number
	local info = Config.BY_ID[id]
	local egg = makeEgg(id, Config.money(info.income) .. "/s", "Steal", 1.2)
	local pedestal = profile.plot.Slots[tostring(index)]
	egg.CFrame = pedestal.CFrame + Vector3.new(0, 3, 0)
	egg:SetAttribute("Plot", tonumber(profile.plot.Name))
	egg:SetAttribute("SellPrice", info.price * Config.SELL_SHARE)
	local slot: Slot = { id = id, part = egg, thief = nil }
	profile.slots[index] = slot

	egg.Prompt.Triggered:Connect(function(player: Player)
		local other = profiles[player]
		if not other or profile.slots[index] ~= slot or slot.thief then
			return
		end
		if other == profile then
			removeEgg(profile, index)
			profile.cash += info.price * Config.SELL_SHARE
			refresh(profile)
			notice(player, "Sold for " .. Config.money(info.price * Config.SELL_SHARE))
		elseif isLocked(profile) then
			notice(player, "This base is locked!")
		else
			startCarrying(other, slot, profile)
		end
	end)
	egg.Parent = eggFolder
	refresh(profile)
end

local function deliver(profile: any)
	local carry = profile.carry
	local id, source, victim = carry.source.id, carry.source, carry.victim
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
		nest.part:Destroy()
		nest.part = nil
		nest.id = nil
		nest.refillAt = os.clock() + Config.NEST_REFILL
	end
	addEgg(profile, id)
	notice(profile.player, "You stole the " .. Config.BY_ID[id].name .. "!")
end

------------------------------------------------------------------- Conveyor
local rainUntil = 0
local function raining(): boolean
	return workspace:GetServerTimeNow() < rainUntil
end

local function conveyorEgg()
	local id = pickEgg(if raining() then 3 else 1)
	local info = Config.BY_ID[id]
	local egg = makeEgg(id, Config.money(info.price) .. "  (" .. Config.money(info.income) .. "/s)", "Buy " .. Config.money(info.price), 0.3)
	local belt = map.Conveyor
	local half = Vector3.new(0, 0, belt.Size.Z / 2)
	local from = belt.Position + Vector3.new(0, 2.5, 0) - half
	egg.CFrame = CFrame.new(from)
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
			addEgg(profile, id)
			notice(player, info.name .. " is now in your base!")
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
		conveyorEgg()
		task.wait(if raining() then Config.RAIN_EGG_EVERY else Config.EGG_EVERY)
	end
end)

--------------------------------------------------------------- Dragon's nest
local dragon = map.Dragon
dragon.PrimaryPart = dragon.Body
local nestCenter: Vector3 = map.Nest.Position
local dragonHome: Vector3 = dragon.Body.Position

local function fillNest()
	local id = pickEgg(3) -- the dragon only keeps rare eggs or better
	local egg = makeEgg(id, "Steal it while the dragon sleeps!", "Steal", 1)
	egg.CFrame = CFrame.new(nestCenter + Vector3.new(0, 3.5, 0))
	nest.id, nest.part, nest.thief, nest.refillAt = id, egg, nil, nil
	egg.Prompt.Triggered:Connect(function(player: Player)
		local profile = profiles[player]
		if profile and nest.part == egg then
			startCarrying(profile, nest, nil)
		end
	end)
	egg.Parent = eggFolder
end
fillNest()

local CYCLE = Config.DRAGON_SLEEP + Config.DRAGON_AWAKE
RunService.Heartbeat:Connect(function(dt)
	local awake = os.clock() % CYCLE > Config.DRAGON_SLEEP
	if dragon:GetAttribute("Awake") ~= awake then
		dragon:SetAttribute("Awake", awake)
	end
	if not awake then
		return
	end
	local here = dragon.Body.Position
	local target, targetDistance, prey = dragonHome, math.huge, nil
	for player in profiles do
		local root, humanoid = rootOf(player)
		if root then
			local flat = Vector3.new(root.Position.X, here.Y, root.Position.Z)
			local fromNest = (flat - Vector3.new(nestCenter.X, here.Y, nestCenter.Z)).Magnitude
			local distance = (flat - here).Magnitude
			if fromNest < Config.NEST_RADIUS and distance < targetDistance then
				target, targetDistance, prey = flat, distance, humanoid
			end
		end
	end
	if prey and targetDistance < 6 then
		prey.Health = 0
		return
	end
	local offset = target - here
	if offset.Magnitude > 0.5 then
		local step = math.min(offset.Magnitude, Config.DRAGON_SPEED * dt)
		local position = here + offset.Unit * step
		dragon:PivotTo(CFrame.lookAt(position, position + offset.Unit))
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
	local eggs = {}
	for _, slot in profile.slots do
		table.insert(eggs, slot.id)
	end
	local ok, err = pcall(function()
		store:SetAsync("player_" .. profile.player.UserId, {
			cash = profile.cash + profile.pending,
			rebirths = profile.rebirths,
			eggs = eggs,
			receipts = profile.receipts,
			lastDaily = profile.lastDaily,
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
	if profile.perks.vip then
		vipTag(character)
	end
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
	if key == "speed" and not profile.carry then
		humanoid.WalkSpeed = walkSpeed(profile)
	elseif key == "vip" then
		vipTag(profile.player.Character)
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
			if product.id == 0 then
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
	for _, name in { "Cash", "Eggs", "Rebirths" } do
		local value = Instance.new("IntValue")
		value.Name = name
		value.Parent = folder
		stats[name] = value
	end
	local profile = {
		player = player, plot = plot, stats = stats, slots = {}, carry = nil, pending = 0,
		cash = Config.START_CASH, rebirths = 0, lockedUntil = 0,
		perks = {}, receipts = {}, lastDaily = 0,
		canSave = loaded, -- never save after a failed load: it would erase progress
	}
	profiles[player] = profile
	player:SetAttribute("Plot", tonumber(plot.Name))
	if type(saved) == "table" then
		profile.cash = saved.cash or Config.START_CASH
		profile.rebirths = saved.rebirths or 0
		profile.receipts = saved.receipts or {}
		profile.lastDaily = saved.lastDaily or 0
		for _, id in saved.eggs or {} do
			if Config.BY_ID[id] and freeSlot(profile) then
				addEgg(profile, id)
			end
		end
	end
	player:SetAttribute("NextDaily", profile.lastDaily + Config.DAILY_HOURS * 3600)
	lock(profile)
	refresh(profile)
	folder.Parent = player
	loadPasses(profile)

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
	stopCarrying(profile)
	for _, slot in profile.slots do
		if slot.thief and profiles[slot.thief] then
			notice(slot.thief, "The owner left, so the egg is gone.")
			stopCarrying(profiles[slot.thief])
		end
		slot.part:Destroy()
	end
	profiles[player] = nil
	profile.plot:SetAttribute("Owner", nil)
	profile.plot:SetAttribute("LockedUntil", nil)
	profile.plot:SetAttribute("Pending", nil)
	save(profile)
end

local function rebirth(profile: any)
	local player = profile.player
	local cost = rebirthCost(profile)
	if profile.cash < cost then
		notice(player, "Rebirth costs " .. Config.money(cost))
		return
	end
	for index = 1, SLOTS do
		removeEgg(profile, index)
	end
	profile.rebirths += 1
	profile.cash = Config.START_CASH
	profile.pending = 0
	refresh(profile)
	notice(player, "Rebirth! You now earn more from every egg.")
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
	end
end)

---------------------------------------------------------------- Main loops
local function near(root: any, part: any, distance: number): boolean
	local offset = root.Position - part.Position
	return Vector3.new(offset.X, 0, offset.Z).Magnitude < distance and math.abs(offset.Y) < 10
end

task.spawn(function() -- stepping on pads, and bringing eggs home
	while task.wait(0.15) do
		if nest.refillAt and os.clock() > nest.refillAt then
			fillNest()
		end
		for player, profile in profiles do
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
		for _, profile in profiles do
			profile.pending += income(profile)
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
