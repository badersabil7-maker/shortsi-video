-- Steal an Egg: what each player sees (money, signs, doors, messages).
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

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

local function box(class: string, size: UDim2, position: UDim2, anchor: Vector2, color: Color3, parent: Instance?): any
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
	object.Parent = parent or gui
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

------------------------------------------------------------------- Shop
local shopButton = box("TextButton", UDim2.fromOffset(190, 46), UDim2.new(0, 12, 0.5, 82), Vector2.new(0, 0.5), Color3.fromRGB(225, 150, 20))
shopButton.Text = "Shop"
local panel = Instance.new("Frame")
panel.AnchorPoint = Vector2.new(0.5, 0.5)
panel.Position = UDim2.fromScale(0.5, 0.5)
panel.Size = UDim2.new(0.9, 0, 0.8, 0)
panel.BackgroundColor3 = Color3.fromRGB(30, 28, 48)
panel.Visible = false
panel.ZIndex = 5
panel.Parent = gui
local limit = Instance.new("UISizeConstraint")
limit.MaxSize = Vector2.new(520, 460)
limit.Parent = panel
local round = Instance.new("UICorner")
round.CornerRadius = UDim.new(0, 16)
round.Parent = panel
local title = box("TextLabel", UDim2.new(1, -70, 0, 40), UDim2.fromOffset(10, 8), Vector2.zero, Color3.fromRGB(30, 28, 48), panel)
title.Text = "Egg Shop"
local close = box("TextButton", UDim2.fromOffset(42, 40), UDim2.new(1, -10, 0, 8), Vector2.new(1, 0), Color3.fromRGB(200, 60, 60), panel)
close.Text = "X"
local list = Instance.new("ScrollingFrame")
list.Position = UDim2.fromOffset(10, 56)
list.Size = UDim2.new(1, -20, 1, -66)
list.BackgroundTransparency = 1
list.BorderSizePixel = 0
list.CanvasSize = UDim2.new()
list.AutomaticCanvasSize = Enum.AutomaticSize.Y
list.Parent = panel
local layout = Instance.new("UIListLayout")
layout.Padding = UDim.new(0, 8)
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = list

shopButton.Activated:Connect(function()
	panel.Visible = not panel.Visible
end)
close.Activated:Connect(function()
	panel.Visible = false
end)

local rowCount = 0
local function row(name: string, color: Color3, onPress: () -> ()): (any, any)
	rowCount += 1
	local frame = Instance.new("Frame")
	frame.Size = UDim2.new(1, -10, 0, 66)
	frame.BackgroundColor3 = Color3.fromRGB(52, 48, 78)
	frame.LayoutOrder = rowCount
	frame.Parent = list
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 12)
	corner.Parent = frame
	local heading = box("TextLabel", UDim2.new(1, -140, 0, 32), UDim2.fromOffset(4, 2), Vector2.zero, color, frame)
	heading.BackgroundTransparency = 1
	heading.TextXAlignment = Enum.TextXAlignment.Left
	heading.Text = name
	local detail = box("TextLabel", UDim2.new(1, -140, 0, 30), UDim2.fromOffset(4, 32), Vector2.zero, color, frame)
	detail.BackgroundTransparency = 1
	detail.TextXAlignment = Enum.TextXAlignment.Left
	detail.TextColor3 = Color3.fromRGB(205, 200, 225)
	local button = box("TextButton", UDim2.fromOffset(120, 46), UDim2.new(1, -10, 0.5, 0), Vector2.new(1, 0.5), color, frame)
	button.Activated:Connect(onPress)
	return detail, button
end

local dailyText, dailyButton = row("Free Daily Gift", Color3.fromRGB(40, 160, 90), function()
	actionEvent:FireServer("daily")
end)

local shopRows = {}
local function shopRow(entry: any, kind: Enum.InfoType)
	local detail, button = row(entry.name, Color3.fromRGB(40, 120, 220), function()
		actionEvent:FireServer("buy", entry.key)
	end)
	detail.Text = entry.text
	local made = { entry = entry, detail = detail, button = button, price = "..." }
	if entry.id == 0 then
		made.price = if RunService:IsStudio() then "Free test" else "Soon"
	else
		task.spawn(function() -- always show the real price from Roblox
			local ok, info = pcall(function()
				return MarketplaceService:GetProductInfoAsync(entry.id, kind)
			end)
			made.price = if ok and info.PriceInRobux then info.PriceInRobux .. " Robux" else "View"
		end)
	end
	table.insert(shopRows, made)
end
for _, pass in Config.PASSES do
	shopRow(pass, Enum.InfoType.GamePass)
end
for _, product in Config.PRODUCTS do
	shopRow(product, Enum.InfoType.Product)
end

local function updateShop()
	local earning = player:GetAttribute("Income") or 1
	local wait = (player:GetAttribute("NextDaily") or 0) - os.time()
	dailyText.Text = Config.money(Config.cashAmount(earning, Config.DAILY_MINUTES, Config.DAILY_LEAST)) .. ", once a day"
	dailyButton.Text = if wait > 0 then string.format("%dh %dm", wait // 3600, wait % 3600 // 60) else "Claim"
	shopButton.Text = if wait > 0 then "Shop" else "Shop (free gift!)"
	for _, each in shopRows do
		local entry = each.entry
		each.button.Text = if player:GetAttribute("Perk_" .. entry.key) then "Owned" else each.price
		if entry.minutes then
			each.detail.Text = Config.money(Config.cashAmount(earning, entry.minutes, entry.least)) .. " (" .. entry.text .. ")"
		end
	end
end

local rainBanner = box("TextLabel", UDim2.fromOffset(300, 40), UDim2.new(0.5, 0, 0, 22), Vector2.new(0.5, 0), Color3.fromRGB(125, 60, 220))
rainBanner.Visible = false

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
	updateShop()
	local rain = (map:GetAttribute("RainUntil") or 0) - now
	rainBanner.Visible = rain > 0
	rainBanner.Text = "EGG RAIN " .. math.ceil(math.max(rain, 0)) .. "s"
	local awake = map.Dragon:GetAttribute("Awake")
	dragonSign.Text = if awake then "AWAKE! RUN!" else "Zzz..."
	dragonSign.TextColor3 = if awake then Color3.fromRGB(255, 80, 60) else Color3.fromRGB(150, 220, 255)
	task.wait(0.1)
end
