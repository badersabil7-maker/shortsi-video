-- Lava Leap: server rules (checkpoints, lava, coins, moving parts, saving).
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

-- Easy settings to change ---------------------------------------------------
local NORMAL_SPEED = 16
local BOOST_SPEED = 22
local BOOST_SECONDS = 20
local BOOST_COST = 10
local WIN_COINS = 25
------------------------------------------------------------------------------

local map = workspace:WaitForChild("Map")
local actionEvent = ReplicatedStorage:WaitForChild("Action") :: RemoteEvent
local coinEvent = ReplicatedStorage:WaitForChild("CoinEvent") :: RemoteEvent
local startPad = map:WaitForChild("Start") :: BasePart
local finishPad = map:WaitForChild("Finish") :: BasePart

local checkpoints: { [number]: BasePart } = {}
for _, part in map.Checkpoints:GetChildren() do
	checkpoints[tonumber(part.Name) :: number] = part
end
local STAGES = #checkpoints + 1

type Data = {
	stage: number, -- checkpoints passed in this run
	coins: number,
	wins: number,
	best: number?,
	runStart: number,
	fullRun: boolean, -- only runs from the very start can set a best time
	finished: boolean,
	found: { [Instance]: boolean },
	boostId: number,
	canSave: boolean,
	stats: { [string]: IntValue },
}
local playerData: { [Player]: Data } = {}

-- DataStores only work once the game is published; the game still plays without.
local storeOk, store = pcall(function()
	return DataStoreService:GetDataStore("LavaLeap_v1")
end)

local function save(player: Player)
	local data = playerData[player]
	if not data or not data.canSave then
		return
	end
	local ok, err = pcall(function()
		store:SetAsync("player_" .. player.UserId, {
			stage = if data.finished then 0 else data.stage,
			coins = data.coins,
			wins = data.wins,
			best = data.best,
		})
	end)
	if not ok then
		warn("Could not save " .. player.Name .. ": " .. tostring(err))
	end
end

local function refresh(player: Player)
	local data = playerData[player]
	data.stats.Stage.Value = math.min(data.stage + 1, STAGES)
	data.stats.Coins.Value = data.coins
	data.stats.Wins.Value = data.wins
	player:SetAttribute("BestTime", data.best)
end

local function moveToCheckpoint(player: Player)
	local data = playerData[player]
	local character = player.Character
	if data and character then
		local pad = checkpoints[data.stage] or startPad
		character:PivotTo(pad.CFrame + Vector3.new(0, 5, 0))
	end
end

local function newRun(player: Player, stage: number)
	local data = playerData[player]
	data.stage = stage
	data.fullRun = stage == 0
	data.finished = false
	data.found = {}
	data.runStart = workspace:GetServerTimeNow()
	player:SetAttribute("FinishTime", nil)
	player:SetAttribute("RunStart", data.runStart)
	coinEvent:FireClient(player, "reset")
	refresh(player)
end

local function onCharacter(player: Player, character: Model)
	character:WaitForChild("HumanoidRootPart", 10)
	task.wait(0.1) -- let Roblox finish its own spawn placement first
	if player.Character == character then
		moveToCheckpoint(player)
	end
end

local function onPlayer(player: Player)
	if playerData[player] then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "leaderstats"
	local stats: { [string]: IntValue } = {}
	for _, name in { "Stage", "Coins", "Wins" } do
		local value = Instance.new("IntValue")
		value.Name = name
		value.Parent = folder
		stats[name] = value
	end

	local data: Data = {
		stage = 0, coins = 0, wins = 0, best = nil, runStart = 0, fullRun = true,
		finished = false, found = {}, boostId = 0, canSave = false, stats = stats,
	}
	playerData[player] = data
	folder.Parent = player
	newRun(player, 0)

	player.CharacterAdded:Connect(function(character)
		onCharacter(player, character)
	end)
	if player.Character then
		task.spawn(onCharacter, player, player.Character)
	end

	if storeOk then
		local ok, saved = pcall(function()
			return store:GetAsync("player_" .. player.UserId)
		end)
		if playerData[player] ~= data then
			return -- left while loading
		end
		-- Never save after a failed load: that would erase real progress.
		data.canSave = ok
		if ok and type(saved) == "table" then
			data.coins += saved.coins or 0
			data.wins += saved.wins or 0
			data.best = saved.best
			local stage = math.clamp(saved.stage or 0, 0, #checkpoints)
			if stage > data.stage then
				newRun(player, stage)
				moveToCheckpoint(player)
			end
		end
		refresh(player)
	end
end

-- Calls back with the living player whose character touched the part.
local function onTouch(part: BasePart, callback: (Player, Data, Humanoid) -> ())
	part.Touched:Connect(function(hit)
		local character = hit:FindFirstAncestorOfClass("Model")
		local player = character and Players:GetPlayerFromCharacter(character)
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local data = player and playerData[player]
		if player and data and humanoid and humanoid.Health > 0 then
			callback(player, data, humanoid)
		end
	end)
end

local function kill(_player: Player, _data: Data, humanoid: Humanoid)
	humanoid.Health = 0
end

for _, folder in { map.Lava, map.Spinners } do
	for _, part in folder:GetChildren() do
		onTouch(part, kill)
	end
end

for index, pad in checkpoints do
	onTouch(pad, function(player, data)
		if index == data.stage + 1 then
			data.stage = index
			refresh(player)
		end
	end)
end

onTouch(finishPad, function(player, data)
	if data.finished or data.stage < #checkpoints then
		return
	end
	data.finished = true
	data.wins += 1
	data.coins += WIN_COINS
	local elapsed = workspace:GetServerTimeNow() - data.runStart
	if data.fullRun and (data.best == nil or elapsed < data.best) then
		data.best = elapsed
	end
	player:SetAttribute("FinishTime", elapsed)
	refresh(player)
	save(player)
end)

for _, coin in map.Coins:GetChildren() do
	onTouch(coin, function(player, data)
		if not data.found[coin] then
			data.found[coin] = true
			data.coins += 1
			refresh(player)
			coinEvent:FireClient(player, "collected", coin)
		end
	end)
end

for _, tile in map.Vanishing:GetChildren() do
	local busy = false
	onTouch(tile, function()
		if busy then
			return
		end
		busy = true
		for step = 1, 4 do
			tile.Transparency = step * 0.18
			task.wait(0.2)
		end
		tile.Transparency = 1
		tile.CanCollide = false
		task.wait(2)
		tile.Transparency = 0
		tile.CanCollide = true
		busy = false
	end)
end

-- Movers are real physics parts, so they carry the players standing on them.
local movers = {}
for index, part in map.Moving:GetChildren() do
	local attachment = Instance.new("Attachment")
	attachment.Parent = part
	local position = Instance.new("AlignPosition")
	position.Mode = Enum.PositionAlignmentMode.OneAttachment
	position.Attachment0 = attachment
	position.MaxForce = math.huge
	position.MaxVelocity = math.huge
	position.Responsiveness = 200
	position.Position = part.Position
	position.Parent = part
	local orientation = Instance.new("AlignOrientation")
	orientation.Mode = Enum.OrientationAlignmentMode.OneAttachment
	orientation.Attachment0 = attachment
	orientation.MaxTorque = math.huge
	orientation.Responsiveness = 200
	orientation.CFrame = CFrame.identity
	orientation.Parent = part
	part.Anchored = false
	part:SetNetworkOwner(nil)
	table.insert(movers, { align = position, home = part.Position, phase = index * 1.3 })
end

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	clock += dt
	for _, mover in movers do
		mover.align.Position = mover.home + Vector3.new(math.sin(clock * 0.9 + mover.phase) * 8, 0, 0)
	end
	for _, bar in map.Spinners:GetChildren() do
		bar.CFrame = CFrame.new(bar.Position) * CFrame.Angles(0, clock * 0.9, 0)
	end
end)

actionEvent.OnServerEvent:Connect(function(player, action)
	local data = playerData[player]
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not data or not humanoid or humanoid.Health <= 0 then
		return
	end
	if action == "restart" then
		newRun(player, 0)
		moveToCheckpoint(player)
	elseif action == "boost" and data.coins >= BOOST_COST and humanoid.WalkSpeed < BOOST_SPEED then
		data.coins -= BOOST_COST
		data.boostId += 1
		local id = data.boostId
		humanoid.WalkSpeed = BOOST_SPEED
		refresh(player)
		task.delay(BOOST_SECONDS, function()
			if data.boostId == id and humanoid.Parent then
				humanoid.WalkSpeed = NORMAL_SPEED
			end
		end)
	end
end)

Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayer, player)
end
Players.PlayerRemoving:Connect(function(player)
	save(player)
	playerData[player] = nil
end)

task.spawn(function()
	while task.wait(120) do
		for _, player in Players:GetPlayers() do
			save(player)
		end
	end
end)

game:BindToClose(function()
	local pending = 0
	for player in playerData do
		pending += 1
		task.spawn(function()
			save(player)
			pending -= 1
		end)
	end
	local deadline = os.clock() + 20
	while pending > 0 and os.clock() < deadline do
		task.wait()
	end
end)
