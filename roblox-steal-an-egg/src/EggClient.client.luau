-- Steal an Egg: what each player sees (money, signs, doors, messages).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local player = Players.LocalPlayer
local Config = require(ReplicatedStorage:WaitForChild("Config")) :: any
local actionEvent = ReplicatedStorage:WaitForChild("Action") :: RemoteEvent
local noticeEvent = ReplicatedStorage:WaitForChild("Notice") :: RemoteEvent
local knockEvent = ReplicatedStorage:WaitForChild("Knock") :: RemoteEvent
local map = workspace:WaitForChild("Map") :: any
local playerGui = player:WaitForChild("PlayerGui")

local gui = Instance.new("ScreenGui")
gui.Name = "EggGui"
gui.ResetOnSpawn = false
gui.Parent = playerGui

local function box(class: string, size: UDim2, position: UDim2, anchor: Vector2, color: Color3): any
	local object = Instance.new(class) :: any
	object.Size = size
	object.Position = position
	object.AnchorPoint = anchor
	object.BackgroundColor3 = color
	object.BackgroundTransparency = 0.1
	object.TextColor3 = Color3.new(1, 1, 1)
	object.Font = Enum.Font.FredokaOne
	object.TextScaled = true
	object.Text = ""
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 12)
	corner.Parent = object
	local padding = Instance.new("UIPadding")
	padding.PaddingTop = UDim.new(0, 5)
	padding.PaddingBottom = UDim.new(0, 5)
	padding.PaddingLeft = UDim.new(0, 10)
	padding.PaddingRight = UDim.new(0, 10)
	padding.Parent = object
	object.Parent = gui
	return object
end

local cash = box("TextLabel", UDim2.fromOffset(190, 50), UDim2.new(0, 12, 0.5, -30), Vector2.new(0, 0.5), Color3.fromRGB(35, 140, 70))
local rebirth = box("TextButton", UDim2.fromOffset(190, 46), UDim2.new(0, 12, 0.5, 28), Vector2.new(0, 0.5), Color3.fromRGB(130, 60, 210))
local toast = box("TextLabel", UDim2.fromOffset(400, 46), UDim2.new(0.5, 0, 0, 70), Vector2.new(0.5, 0), Color3.fromRGB(35, 35, 50))
toast.Visible = false

local toastId = 0
local function show(text: string)
	toastId += 1
	local id = toastId
	toast.Text = text
	toast.Visible = true
	task.delay(3.5, function()
		if toastId == id then
			toast.Visible = false
		end
	end)
end
noticeEvent.OnClientEvent:Connect(show)

-- Rebirth clears cash and eggs, so it needs a second press.
local confirmUntil = 0
rebirth.Activated:Connect(function()
	local cost = player:GetAttribute("RebirthCost") or math.huge
	if (player:GetAttribute("Cash") or 0) < cost then
		show("Rebirth costs " .. Config.money(cost))
	elseif os.clock() < confirmUntil then
		confirmUntil = 0
		actionEvent:FireServer("rebirth")
	else
		confirmUntil = os.clock() + 4
		show("This resets cash and eggs. Press again to rebirth!")
	end
end)

knockEvent.OnClientEvent:Connect(function(direction: Vector3)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: any
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if root and humanoid then
		humanoid:ChangeState(Enum.HumanoidStateType.FallingDown)
		root.AssemblyLinearVelocity = direction * 45 + Vector3.new(0, 30, 0)
	end
end)

local function sign(part: BasePart, height: number, width: number): TextLabel
	local board = Instance.new("BillboardGui")
	board.Size = UDim2.fromScale(width, width / 4)
	board.StudsOffsetWorldSpace = Vector3.new(0, height, 0)
	board.MaxDistance = 250
	board.Adornee = part
	board.ResetOnSpawn = false
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.Parent = board
	board.Parent = playerGui
	return label
end

-- Your own eggs say "Sell"; everyone else's say "Steal".
local function labelEgg(egg: any)
	local plot = egg:GetAttribute("Plot")
	local prompt = plot and egg:WaitForChild("Prompt", 5)
	if prompt then
		local mine = plot == player:GetAttribute("Plot")
		prompt.ActionText = if mine then "Sell " .. Config.money(egg:GetAttribute("SellPrice") or 0) else "Steal"
	end
end
map.Eggs.ChildAdded:Connect(labelEgg)
local function labelAll()
	for _, egg in map.Eggs:GetChildren() do
		task.spawn(labelEgg, egg)
	end
end
player:GetAttributeChangedSignal("Plot"):Connect(labelAll)
labelAll()

local signs = {}
for _, plot in map.Plots:GetChildren() do
	signs[plot] = {
		owner = sign(plot.Barrier, 9, 22),
		collect = sign(plot.CollectPad, 4, 9),
		lock = sign(plot.LockButton, 4, 9),
	}
end
local dragonSign = sign(map.Dragon.Body, 8, 18)

while true do
	cash.Text = Config.money(player:GetAttribute("Cash") or 0) .. "  +" .. Config.money(player:GetAttribute("Income") or 0) .. "/s"
	rebirth.Text = "Rebirth " .. Config.money(player:GetAttribute("RebirthCost") or 0)
	local now = workspace:GetServerTimeNow()
	for _, plot in map.Plots:GetChildren() do
		local mine = tonumber(plot.Name) == player:GetAttribute("Plot")
		local owner = plot:GetAttribute("Owner")
		local left = (plot:GetAttribute("LockedUntil") or 0) - now
		local text = signs[plot]
		text.owner.Text = if mine then "YOUR BASE" elseif owner then owner .. "'s Base" else "Empty Base"
		text.owner.TextColor3 = if mine then Color3.fromRGB(110, 255, 140) else Color3.new(1, 1, 1)
		text.collect.Text = if mine then "Collect " .. Config.money(plot:GetAttribute("Pending") or 0) else ""
		if left > 0 then
			text.lock.Text = "Locked " .. math.ceil(left) .. "s"
		elseif mine and left > -Config.LOCK_COOLDOWN then
			text.lock.Text = "Ready in " .. math.ceil(left + Config.LOCK_COOLDOWN) .. "s"
		else
			text.lock.Text = if mine then "Step to lock" else ""
		end
		-- The door only blocks other players. The server also refuses steals.
		plot.Barrier.Transparency = if left > 0 then 0.45 else 1
		plot.Barrier.CanCollide = left > 0 and not mine
	end
	local awake = map.Dragon:GetAttribute("Awake")
	dragonSign.Text = if awake then "AWAKE! RUN!" else "Zzz..."
	dragonSign.TextColor3 = if awake then Color3.fromRGB(255, 80, 60) else Color3.fromRGB(150, 220, 255)
	task.wait(0.1)
end
