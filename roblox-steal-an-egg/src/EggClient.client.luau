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
local battleEvent = ReplicatedStorage:WaitForChild("Battle") :: RemoteEvent
local EggLook = require(ReplicatedStorage:WaitForChild("EggLook")) :: any
local map = workspace:WaitForChild("Map") :: any
local playerGui = player:WaitForChild("PlayerGui")

local gui = Instance.new("ScreenGui")
gui.Name = "EggGui"
gui.ResetOnSpawn = false
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling -- windows show what is inside them
gui.Parent = playerGui

local function box(class: string, size: UDim2, position: UDim2, anchor: Vector2, color: Color3, parent: Instance?): any
	local object = Instance.new(class) :: any
	object.Size = size
	object.Position = position
	object.AnchorPoint = anchor
	object.BackgroundColor3 = color
	object.BorderSizePixel = 0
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
	-- Cartoon look: black outlines, and darker towards the bottom.
	local words = Instance.new("UIStroke")
	words.Thickness = 2
	words.Parent = object
	if class == "TextButton" then
		object.AutoButtonColor = true
		local edge = Instance.new("UIStroke")
		edge.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		edge.Thickness = 3
		edge.Parent = object
		local shade = Instance.new("UIGradient")
		shade.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(190, 190, 190))
		shade.Rotation = 90
		shade.Parent = object
	end
	object.Parent = parent or gui
	return object
end

-- A big square button with a picture and a word under it. Returns both.
local function iconButton(icon: string, word: string, position: UDim2, anchor: Vector2, color: Color3): (any, any)
	local button = box("TextButton", UDim2.fromOffset(76, 76), position, anchor, color)
	local picture = box("TextLabel", UDim2.new(1, 0, 0.62, 0), UDim2.new(), Vector2.zero, color, button)
	picture.BackgroundTransparency = 1
	picture.Text = icon
	local caption = box("TextLabel", UDim2.new(1, 16, 0.42, 0), UDim2.new(0.5, 0, 1, 2), Vector2.new(0.5, 1), color, button)
	caption.BackgroundTransparency = 1
	caption.Text = word
	for _, each in { picture, caption } do
		local padding = each:FindFirstChildOfClass("UIPadding")
		if padding then
			padding:Destroy()
		end
	end
	local scale = Instance.new("UIScale")
	scale.Parent = button
	button.MouseButton1Down:Connect(function()
		scale.Scale = 0.9
	end)
	for _, done in { button.MouseButton1Up, button.MouseLeave, button.Activated } do
		done:Connect(function()
			scale.Scale = 1
		end)
	end
	return button, caption
end

local cash = box("TextLabel", UDim2.fromOffset(230, 52), UDim2.new(0, 8, 0.5, -34), Vector2.new(0, 0.5), Color3.new())
cash.BackgroundTransparency = 1
cash.TextColor3 = Color3.fromRGB(80, 255, 110)
cash.TextXAlignment = Enum.TextXAlignment.Left
local rebirth, rebirthText = iconButton("🔄", "Rebirth", UDim2.new(0, 104, 0.5, 38), Vector2.new(0, 0.5), Color3.fromRGB(170, 80, 255))
local toast = box("TextLabel", UDim2.fromOffset(520, 46), UDim2.new(0.5, 0, 0, 70), Vector2.new(0.5, 0), Color3.new())
toast.BackgroundTransparency = 1
toast.Visible = false

local toastId = 0
local function show(text: string)
	toastId += 1
	local id = toastId
	toast.Text = text
	toast.Visible = true
	task.delay(4.5, function()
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
local shopButton, shopText = iconButton("🛒", "Shop", UDim2.new(0, 14, 0.5, 38), Vector2.new(0, 0.5), Color3.fromRGB(255, 175, 30))
local panel = Instance.new("Frame")
panel.AnchorPoint = Vector2.new(0.5, 0.5)
panel.Position = UDim2.fromScale(0.5, 0.5)
panel.Size = UDim2.new(0.9, 0, 0.8, 0)
panel.BackgroundColor3 = Color3.fromRGB(60, 120, 235)
panel.Visible = false
panel.ZIndex = 5
panel.Parent = gui
local limit = Instance.new("UISizeConstraint")
limit.MaxSize = Vector2.new(620, 520)
limit.Parent = panel
local round = Instance.new("UICorner")
round.CornerRadius = UDim.new(0, 16)
round.Parent = panel
local rim = Instance.new("UIStroke")
rim.Thickness = 4
rim.Parent = panel
local title = box("TextLabel", UDim2.new(1, -70, 0, 40), UDim2.fromOffset(10, 8), Vector2.zero, Color3.fromRGB(60, 120, 235), panel)
title.Text = "Egg Shop"
local close = box("TextButton", UDim2.fromOffset(42, 40), UDim2.new(1, -10, 0, 8), Vector2.new(1, 0), Color3.fromRGB(200, 60, 60), panel)
close.Text = "X"
local list = Instance.new("ScrollingFrame")
list.Position = UDim2.fromOffset(10, 108)
list.Size = UDim2.new(1, -20, 1, -118)
list.BackgroundTransparency = 1
list.BorderSizePixel = 0
list.ScrollingDirection = Enum.ScrollingDirection.Y
list.ScrollBarThickness = 10
list.Parent = panel
local layout = Instance.new("UIListLayout")
layout.Padding = UDim.new(0, 8) -- ROW_GAP below
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = list

-- Two pages, so nothing hides at the bottom of one long list.
local ROW_HEIGHT, ROW_GAP = 66, 8
local pageRows: { [string]: { any } } = { products = {}, passes = {}, pets = {}, odds = {} }
local pageButtons: { [string]: any } = {}
local function showPage(chosen: string)
	for page, rows in pageRows do
		for _, frame in rows do
			frame.Visible = page == chosen
		end
		pageButtons[page].BackgroundColor3 = if page == chosen then Color3.fromRGB(255, 175, 30) else Color3.fromRGB(35, 80, 185)
	end
	list.CanvasSize = UDim2.fromOffset(0, #pageRows[chosen] * (ROW_HEIGHT + ROW_GAP))
	list.CanvasPosition = Vector2.zero
end
for index, page in { "products", "passes", "pets", "odds" } do
	local button = box("TextButton", UDim2.new(0.25, -10, 0, 42), UDim2.new((index - 1) / 4, 5, 0, 56), Vector2.zero, Color3.fromRGB(35, 80, 185), panel)
	button.Text = ({ "Eggs & Cash", "Passes", "Pets", "Egg Odds" })[index]
	button.Activated:Connect(function()
		showPage(page)
	end)
	pageButtons[page] = button
end

shopButton.Activated:Connect(function()
	panel.Visible = not panel.Visible
end)
close.Activated:Connect(function()
	panel.Visible = false
end)

local rowCount = 0
local function row(page: string, name: string, color: Color3, onPress: () -> ()): (any, any)
	rowCount += 1
	local frame = Instance.new("Frame")
	frame.Size = UDim2.new(1, -14, 0, ROW_HEIGHT)
	frame.BackgroundColor3 = Color3.fromRGB(35, 80, 185)
	frame.LayoutOrder = rowCount
	frame.Parent = list
	table.insert(pageRows[page], frame)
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
	detail.TextColor3 = Color3.fromRGB(215, 230, 255)
	local button = box("TextButton", UDim2.fromOffset(120, 46), UDim2.new(1, -10, 0.5, 0), Vector2.new(1, 0.5), color, frame)
	button.Activated:Connect(onPress)
	return detail, button
end

local dailyText, dailyButton = row("products", "Free Daily Gift", Color3.fromRGB(40, 160, 90), function()
	actionEvent:FireServer("daily")
end)

local shopRows = {}
local function shopRow(entry: any, kind: Enum.InfoType)
	local detail, button = row(if kind == Enum.InfoType.Product then "products" elseif entry.luck then "pets" else "passes", entry.name, if entry.price >= 10000 then Color3.fromRGB(200, 30, 80) elseif entry.egg then Color3.fromRGB(125, 70, 220) else Color3.fromRGB(40, 120, 220), function()
		actionEvent:FireServer("buy", entry.key)
	end)
	detail.Text = entry.text
	local made = { entry = entry, detail = detail, button = button, price = "..." }
	if entry.id == 0 then
		made.price = if RunService:IsStudio() then "Test: " .. entry.price .. " R$" else "Soon"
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
local petRows = {}
for _, pet in Config.CASH_PETS do
	local detail, button = row("pets", pet.name, Color3.fromRGB(40, 160, 90), function()
		actionEvent:FireServer("pet", pet.key)
	end)
	detail.Text = "Earn " .. pet.multiplier .. "x cash. Your best pet counts"
	petRows[pet] = button
end
-- The exact chances, as Roblox asks for anything that sells luck.
local function percent(chance: number?): string
	return if chance then string.format("%.4g%%", chance * 100) else "0%"
end
local oddsRows = {}
do
	local detail, button = row("odds", "Chance of each egg", Color3.fromRGB(35, 80, 185), function() end)
	detail.Text = "Conveyors, with luck now, 2x, 3x, 5x. Rounded numbers"
	button.Visible = false
end
for _, egg in Config.EGGS do
	if not egg.event then
		local detail, button = row("odds", egg.name, egg.color, function() end)
		button.Visible = false
		detail.Size = UDim2.new(1, -8, 0, 30)
		oddsRows[egg.id] = detail
	end
end
do
	local detail, button = row("odds", "Special event eggs", Config.RARITY_COLORS.EVENT, function() end)
	detail.Text = "0% on conveyors. One falls in each event"
	button.Visible = false
end
local oddsLuck = 0
local function updateOdds()
	local luck = map:GetAttribute("Luck") or 1
	if luck == oddsLuck then
		return
	end
	oddsLuck = luck
	local now, rain = Config.chances(1, luck), Config.chances(Config.FIRST_RARE, luck)
	local two, three, five = Config.chances(1, 2), Config.chances(1, 3), Config.chances(1, 5)
	for id, detail in oddsRows do
		detail.Text = string.format("Now %s | 2x %s | 3x %s | 5x %s | Rain, nest, mystery now %s",
			percent(now[id]), percent(two[id]), percent(three[id]), percent(five[id]), percent(rain[id]))
	end
end

-- "6.25% to 11.76%": Epic or better eggs without and with this luck.
local function epicShare(luck: number): string
	local total = 0
	local chances = Config.chances(1, luck)
	for index = Config.LUCK_FROM, #Config.EGGS do
		total += chances[Config.EGGS[index].id]
	end
	return percent(total)
end

for _, pass in Config.PASSES do
	shopRow(pass, Enum.InfoType.GamePass)
end
for _, product in Config.PRODUCTS do
	shopRow(product, Enum.InfoType.Product)
end
showPage("products")

local function updateShop()
	local earning = player:GetAttribute("Income") or 1
	local wait = (player:GetAttribute("NextDaily") or 0) - os.time()
	dailyText.Text = Config.money(Config.cashAmount(earning, Config.DAILY_MINUTES, Config.DAILY_LEAST)) .. ", once a day"
	dailyButton.Text = if wait > 0 then string.format("%dh %dm", wait // 3600, wait % 3600 // 60) else "Claim"
	updateOdds()
	for pet, button in petRows do
		button.Text = if player:GetAttribute("Pet_" .. pet.key) then "Owned" else Config.money(pet.cost)
	end
	shopText.Text = if wait > 0 then "Shop" else "Free gift!"
	for _, each in shopRows do
		local entry = each.entry
		local blocked = (entry.luck or entry.random) and not player:GetAttribute("LuckAllowed")
		each.button.Text = if player:GetAttribute("Perk_" .. entry.key) then "Owned" elseif blocked then "Unavailable" else each.price
		if entry.luck then
			each.detail.Text = entry.text .. ". Epic+ eggs: " .. epicShare(1) .. " to " .. epicShare(entry.luck)
		end
		if entry.minutes then
			each.detail.Text = Config.money(Config.cashAmount(earning, entry.minutes, entry.least)) .. " (" .. entry.text .. ")"
		end
	end
end

------------------------------------------------------------ Merge, battle
local mergeButton = iconButton("✨", "Merge", UDim2.new(1, -14, 0.5, -54), Vector2.new(1, 0.5), Color3.fromRGB(30, 190, 235))
mergeButton.Activated:Connect(function()
	actionEvent:FireServer("merge")
end)
local battleButton = iconButton("⚔️", "Battle", UDim2.new(1, -14, 0.5, 34), Vector2.new(1, 0.5), Color3.fromRGB(255, 70, 80))

local rivals = Instance.new("ScrollingFrame")
rivals.AnchorPoint = Vector2.new(1, 0.5)
rivals.Position = UDim2.new(1, -108, 0.5, 0)
rivals.Size = UDim2.new(0, 230, 0.6, 0)
rivals.BackgroundColor3 = Color3.fromRGB(60, 120, 235)
rivals.BorderSizePixel = 0
rivals.CanvasSize = UDim2.new()
rivals.AutomaticCanvasSize = Enum.AutomaticSize.Y
rivals.Visible = false
rivals.Parent = gui
local rivalLayout = Instance.new("UIListLayout")
rivalLayout.Padding = UDim.new(0, 6)
rivalLayout.Parent = rivals

battleButton.Activated:Connect(function()
	rivals.Visible = not rivals.Visible
	for _, old in rivals:GetChildren() do
		if old:IsA("GuiObject") then
			old:Destroy()
		end
	end
	local function choice(text: string, target: any)
		local button = box("TextButton", UDim2.new(1, -14, 0, 42), UDim2.new(), Vector2.zero, Color3.fromRGB(90, 70, 160), rivals)
		button.Text = text
		button.Activated:Connect(function()
			rivals.Visible = false
			actionEvent:FireServer("battle", target)
		end)
	end
	local warning = box("TextLabel", UDim2.new(1, -14, 0, 48), UDim2.new(), Vector2.zero, Color3.fromRGB(150, 40, 60), rivals)
	warning.Text = "Against players, the loser loses the egg! Your power: " .. Config.money(player:GetAttribute("Power") or 0):sub(2)
	choice("Wild Egg (safe)", "wild")
	for _, other in Players:GetPlayers() do
		if other ~= player then
			choice(other.DisplayName .. " (power " .. Config.money(other:GetAttribute("Power") or 0):sub(2) .. ")", other.UserId)
		end
	end
end)

local ask = box("TextLabel", UDim2.fromOffset(520, 84), UDim2.new(0.5, 0, 0, 130), Vector2.new(0.5, 0), Color3.fromRGB(150, 40, 60))
ask.Visible = false
local askId = 0
for index, text in { "Fight!", "No" } do
	local button = box("TextButton", UDim2.fromOffset(120, 44), UDim2.new(0.5, if index == 1 then -70 else 70, 1, 12), Vector2.new(0.5, 0),
		if index == 1 then Color3.fromRGB(40, 160, 90) else Color3.fromRGB(90, 90, 105), ask)
	button.Text = text
	button.Activated:Connect(function()
		ask.Visible = false
		actionEvent:FireServer("answer", index == 1)
	end)
end

-- The battle screen: two eggs take turns until the weaker one is out.
local function showBattle(sides: any, winner: number)
	local screen = Instance.new("Frame")
	screen.AnchorPoint = Vector2.new(0.5, 0.5)
	screen.Position = UDim2.fromScale(0.5, 0.5)
	screen.Size = UDim2.fromScale(0.8, 0.7)
	screen.BackgroundColor3 = Color3.fromRGB(70, 40, 110)
	screen.ZIndex = 5
	screen.Parent = gui
	local most = Instance.new("UISizeConstraint")
	most.MaxSize = Vector2.new(700, 420)
	most.Parent = screen
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 18)
	corner.Parent = screen
	local middle = box("TextLabel", UDim2.fromScale(0.5, 0.13), UDim2.fromScale(0.5, 0.97), Vector2.new(0.5, 1), Color3.fromRGB(35, 25, 60), screen)
	middle.Text = "VS"
	local views, bars = {}, {}
	for index, side in sides do
		local x = if index == 1 then 0.25 else 0.75
		local info = Config.BY_ID[side.id]
		local name = box("TextLabel", UDim2.fromScale(0.44, 0.12), UDim2.fromScale(x, 0.03), Vector2.new(0.5, 0), Color3.fromRGB(35, 25, 60), screen)
		name.Text = side.name .. ": " .. Config.title(side.id, side.level)
		name.TextColor3 = info.color
		local power = box("TextLabel", UDim2.fromScale(0.44, 0.09), UDim2.fromScale(x, 0.23), Vector2.new(0.5, 0), Color3.fromRGB(35, 25, 60), screen)
		power.BackgroundTransparency = 1
		power.Text = "Power " .. Config.money(side.power):sub(2)
		local back = Instance.new("Frame")
		back.AnchorPoint = Vector2.new(0.5, 0)
		back.Position = UDim2.fromScale(x, 0.17)
		back.Size = UDim2.fromScale(0.4, 0.045)
		back.BackgroundColor3 = Color3.fromRGB(25, 20, 35)
		back.Parent = screen
		local bar = Instance.new("Frame")
		bar.Size = UDim2.fromScale(1, 1)
		bar.BackgroundColor3 = Color3.fromRGB(70, 220, 100)
		bar.BorderSizePixel = 0
		bar.Parent = back
		bars[index] = bar
		local view = Instance.new("ViewportFrame") :: any
		view.AnchorPoint = Vector2.new(0.5, 0.5)
		view.Position = UDim2.fromScale(x, 0.58)
		view.Size = UDim2.fromScale(0.4, 0.5)
		view.BackgroundTransparency = 1
		view.Ambient = Color3.fromRGB(190, 190, 200)
		view.LightColor = Color3.new(1, 1, 1)
		view.Parent = screen
		local egg = EggLook.make(info, 1 + (side.level - 1) * Config.LEVEL_SIZE)
		EggLook.place(egg, CFrame.new())
		egg.Parent = view
		local camera = Instance.new("Camera")
		camera.CFrame = CFrame.lookAt(Vector3.new(0, 1, 7), Vector3.zero)
		camera.Parent = view
		view.CurrentCamera = camera
		views[index] = view
	end
	local loser = 3 - winner
	-- The closer the two powers are, the more the winner gets hurt.
	local hurt = { [loser] = 1 / 3, [winner] = 0.27 * sides[loser].power / math.max(sides[winner].power, 1) }
	local left = { 1, 1 }
	task.wait(1)
	for turn = 0, 5 do
		local attacker = if turn % 2 == 0 then loser else winner
		local target = 3 - attacker
		local home = views[attacker].Position
		views[attacker]:TweenPosition(UDim2.fromScale(0.5, 0.58), Enum.EasingDirection.In, Enum.EasingStyle.Back, 0.35, true)
		task.wait(0.35)
		left[target] = math.max(left[target] - hurt[target], if target == winner then 0.1 else 0)
		if turn == 5 then
			left[loser] = 0
		end
		bars[target]:TweenSize(UDim2.fromScale(left[target], 1), Enum.EasingDirection.Out, Enum.EasingStyle.Quad, 0.25, true)
		if left[target] < 0.4 then
			bars[target].BackgroundColor3 = Color3.fromRGB(240, 80, 60)
		end
		views[attacker]:TweenPosition(home, Enum.EasingDirection.Out, Enum.EasingStyle.Quad, 0.25, true)
		task.wait(0.35)
	end
	views[loser].Visible = false
	middle.Text = sides[winner].name .. " wins!"
	task.wait(1.8)
	screen:Destroy()
end

battleEvent.OnClientEvent:Connect(function(kind: string, detail: any, winner: any)
	if kind == "show" then
		ask.Visible = false
		showBattle(detail, winner)
	elseif kind == "ask" then
		askId += 1
		local id = askId
		ask.Text = detail
		ask.Visible = true
		task.wait(15)
		if askId == id then
			ask.Visible = false
		end
	end
end)

local rainBanner = box("TextLabel", UDim2.fromOffset(300, 40), UDim2.new(0.5, 0, 0, 22), Vector2.new(0.5, 0), Color3.fromRGB(125, 60, 220))
local luckLabel = box("TextLabel", UDim2.fromOffset(120, 34), UDim2.new(0.5, 158, 0, 25), Vector2.zero, Color3.fromRGB(30, 150, 75))
luckLabel.Visible = false
rainBanner.Visible = false -- also shows events, and the time until the next one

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
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	local outline = Instance.new("UIStroke")
	outline.Thickness = 2
	outline.Parent = label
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
		prompt.ActionText = if mine then "Sell " .. Config.money(egg:GetAttribute("SellPrice") or 0)
			elseif egg:GetAttribute("Safe") then "Protected"
			else "Steal"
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
		owner = sign(plot.Barrier, 14.5, 26),
		collect = sign(plot.CollectPad, 4, 9),
		lock = sign(plot.LockButton, 4, 9),
	}
end
local dragonSign = sign(map.Dragon.Body, 24, 18)

-- The dragon: only this screen moves its joints, so it costs the server nothing.
if not game:IsLoaded() then
	game.Loaded:Wait()
end
local dragonJoints: { [string]: { motor: Motor6D, rest: CFrame } } = {}
local dragonLids = {}
for _, each in map.Dragon:GetDescendants() do
	if each:IsA("Motor6D") then
		dragonJoints[each.Name] = { motor = each, rest = each.C0 }
	elseif each.Name == "Lid" then
		table.insert(dragonLids, each)
	end
end
local mouth = map.Dragon:FindFirstChild("Mouth", true)
local fire = Instance.new("ParticleEmitter")
fire.Texture = "rbxasset://textures/particles/fire_main.dds"
fire.Color = ColorSequence.new(Color3.fromRGB(255, 220, 90), Color3.fromRGB(255, 60, 20))
fire.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.2), NumberSequenceKeypoint.new(1, 6) })
fire.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
fire.LightEmission = 0.8
fire.EmissionDirection = Enum.NormalId.Front
fire.SpreadAngle = Vector2.new(12, 12)
fire.Speed = NumberRange.new(24, 32)
fire.Lifetime = NumberRange.new(0.4, 0.7)
fire.Rate = 60
fire.Enabled = false
fire.Parent = mouth
local glow = Instance.new("PointLight")
glow.Color = Color3.fromRGB(255, 130, 40)
glow.Range = 24
glow.Brightness = 3
glow.Enabled = false
glow.Parent = mouth

local function bend(name: string, x: number, y: number, z: number, lift: number?)
	local joint = dragonJoints[name]
	if joint then
		joint.motor.C0 = joint.rest * CFrame.new(0, lift or 0, 0) * CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
	end
end
-- Snow falls around the camera while it is Christmas.
local cloud = Instance.new("Part")
cloud.Size = Vector3.new(90, 1, 90)
cloud.Transparency = 1
cloud.Anchored = true
cloud.CanCollide = false
cloud.CanTouch = false
cloud.CanQuery = false
cloud.Parent = workspace
local snow = Instance.new("ParticleEmitter")
snow.EmissionDirection = Enum.NormalId.Bottom
snow.Rate = 110
snow.Lifetime = NumberRange.new(5)
snow.Speed = NumberRange.new(8, 12)
snow.SpreadAngle = Vector2.new(12, 12)
snow.Size = NumberSequence.new(0.45)
snow.Color = ColorSequence.new(Color3.new(1, 1, 1))
snow.LightEmission = 0.5
snow.Enabled = false
snow.Parent = cloud
RunService.RenderStepped:Connect(function()
	snow.Enabled = map:GetAttribute("Christmas") == true
	cloud.CFrame = CFrame.new(workspace.CurrentCamera.CFrame.Position + Vector3.new(0, 28, 0))
end)

local up, walk = 0, 0 -- 0 asleep to 1 awake, 0 still to 1 walking
local lastSpot = map.Dragon.Body.Position
RunService.RenderStepped:Connect(function(dt)
	local spot = map.Dragon.Body.Position
	local moving = (spot - lastSpot).Magnitude > dt * 3
	lastSpot = spot
	local awake = map.Dragon:GetAttribute("Awake") == true
	up += ((if awake then 1 else 0) - up) * math.min(dt * 9, 1)
	walk += ((if moving then 1 else 0) - walk) * math.min(dt * 12, 1)
	if (workspace.CurrentCamera.CFrame.Position - spot).Magnitude > 320 then
		return -- too far away to see
	end
	fire.Enabled, glow.Enabled = up > 0.7, up > 0.7
	for _, lid in dragonLids do
		lid.Transparency = if up > 0.5 then 1 else 0
	end
	local t, down, sin = os.clock(), 1 - up, math.sin
	bend("Torso", 0, 0, 0, -3.3 * down + sin(t * 1.6) * 0.25)
	bend("Neck", -48 * down + sin(t * 1.5) * 3 * up, sin(t * 0.9) * 7 * up + 14 * down, 0)
	bend("Neck2", -36 * down, sin(t * 0.9 - 0.5) * 7 * up + 16 * down, 0)
	bend("Head", 78 * down + sin(t * 1.5 - 1) * 4 * up, sin(t * 0.9 - 1) * 6 * up + 10 * down, 0)
	bend("Jaw", -(20 + 8 * sin(t * 5)) * up, 0, 0)
	for side, flip in { L = -1, R = 1 } do
		bend("Wing" .. side, 0, flip * -28 * down, flip * (sin(t * 3) * 17 * up - 44 * down))
		bend("Tip" .. side, 0, flip * -62 * down, flip * (sin(t * 3 - 0.9) * 20 * up - 34 * down))
	end
	for each = 1, 5 do
		local rise = if each == 1 then -13 elseif each == 2 then -4 else 2
		bend("Tail" .. each, rise * down, sin(t * 2 - each * 0.7) * 9 * up + 27 * down, 0)
	end
	local step = sin(t * 11) * 28 * walk
	bend("FrontL", step, 0, 0)
	bend("BackR", step, 0, 0)
	bend("FrontR", -step, 0, 0)
	bend("BackL", -step, 0, 0)
end)

while true do
	local gold = (map:GetAttribute("GoldUntil") or 0) > workspace:GetServerTimeNow()
	cash.Text = Config.money(player:GetAttribute("Cash") or 0) .. "  +" .. Config.money((player:GetAttribute("Income") or 0) * (if gold then 2 else 1)) .. "/s"
	rebirthText.Text = Config.money(player:GetAttribute("RebirthCost") or 0)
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
		plot.Barrier.Transparency = if left > 0 then 0.8 else 1
		for _, laser in plot.Lasers:GetChildren() do
			laser.Transparency = if left > 0 then 0 else 1
		end
		plot.Barrier.CanCollide = left > 0 and not mine
	end
	updateShop()
	local rain = (map:GetAttribute("RainUntil") or 0) - now
	local luck = map:GetAttribute("Luck") or 1
	luckLabel.Visible = luck > 1
	luckLabel.Text = "🍀 " .. luck .. "x luck"
	local event = (map:GetAttribute("EventEnds") or 0) - now
	local nextEvent = math.ceil(math.max((map:GetAttribute("NextEvent") or 0) - now, 0))
	rainBanner.Visible = event > 0 or rain > 0 or nextEvent > 0
	rainBanner.BackgroundColor3 = if event > 0 or rain > 0 then (if map:GetAttribute("Christmas") then Color3.fromRGB(200, 35, 50) else Color3.fromRGB(125, 60, 220)) else Color3.fromRGB(35, 80, 185)
	if event > 0 then
		rainBanner.Text = map:GetAttribute("EventName") .. " " .. math.ceil(event) .. "s"
	elseif rain > 0 then
		rainBanner.Text = "EGG RAIN " .. math.ceil(rain) .. "s"
	else
		rainBanner.Text = string.format("Next event in %d:%02d", nextEvent // 60, nextEvent % 60)
	end
	local awake = map.Dragon:GetAttribute("Awake")
	dragonSign.Text = if awake then "AWAKE! RUN!" else "Zzz..."
	dragonSign.TextColor3 = if awake then Color3.fromRGB(255, 80, 60) else Color3.fromRGB(150, 220, 255)
	task.wait(0.1)
end
