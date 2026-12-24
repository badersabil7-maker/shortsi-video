-- Lava Leap: what each player sees (timer, buttons, spinning coins, signs).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local map = workspace:WaitForChild("Map")
local actionEvent = ReplicatedStorage:WaitForChild("Action") :: RemoteEvent
local coinEvent = ReplicatedStorage:WaitForChild("CoinEvent") :: RemoteEvent

local gui = Instance.new("ScreenGui")
gui.Name = "ObbyGui"
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")

local function style(object: TextLabel | TextButton, color: Color3)
	object.BackgroundColor3 = color
	object.BackgroundTransparency = 0.15
	object.TextColor3 = Color3.new(1, 1, 1)
	object.Font = Enum.Font.FredokaOne
	object.TextScaled = true
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 12)
	corner.Parent = object
	local padding = Instance.new("UIPadding")
	padding.PaddingTop = UDim.new(0, 6)
	padding.PaddingBottom = UDim.new(0, 6)
	padding.PaddingLeft = UDim.new(0, 10)
	padding.PaddingRight = UDim.new(0, 10)
	padding.Parent = object
	object.Parent = gui
end

local timer = Instance.new("TextLabel")
timer.AnchorPoint = Vector2.new(0.5, 0)
timer.Position = UDim2.new(0.5, 0, 0, 8)
timer.Size = UDim2.fromOffset(260, 44)
style(timer, Color3.fromRGB(40, 30, 60))

local message = Instance.new("TextLabel")
message.AnchorPoint = Vector2.new(0.5, 0)
message.Position = UDim2.new(0.5, 0, 0, 62)
message.Size = UDim2.fromOffset(340, 50)
message.Visible = false
style(message, Color3.fromRGB(40, 160, 90))

local function button(text: string, y: number, color: Color3, action: string)
	local object = Instance.new("TextButton")
	object.Text = text
	object.AnchorPoint = Vector2.new(0, 0.5)
	object.Position = UDim2.new(0, 12, 0.5, y)
	object.Size = UDim2.fromOffset(150, 44)
	style(object, color)
	object.Activated:Connect(function()
		actionEvent:FireServer(action)
	end)
end
button("Speed (10 coins)", -26, Color3.fromRGB(30, 130, 220), "boost")
button("Restart", 26, Color3.fromRGB(210, 70, 60), "restart")

local function sign(part: BasePart, text: string)
	local board = Instance.new("BillboardGui")
	board.Size = UDim2.fromScale(10, 3)
	board.StudsOffsetWorldSpace = Vector3.new(0, 10, 0)
	board.MaxDistance = 180
	board.Adornee = part
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.Text = text
	label.Parent = board
	board.ResetOnSpawn = false
	board.Parent = gui.Parent
end
sign(map:WaitForChild("Start") :: BasePart, "LAVA LEAP")
sign(map:WaitForChild("Finish") :: BasePart, "FINISH!")

local reached: { [BasePart]: number } = {}
for _, pad in map:WaitForChild("Checkpoints"):GetChildren() do
	local index = tonumber(pad.Name) :: number
	reached[pad] = index
	sign(pad, "Stage " .. (index + 1))
end

coinEvent.OnClientEvent:Connect(function(kind, coin)
	if kind == "collected" and coin then
		coin.Transparency = 1
	elseif kind == "reset" then
		for _, each in map.Coins:GetChildren() do
			each.Transparency = 0
		end
	end
end)

local function format(seconds: number): string
	return string.format("%d:%05.2f", seconds // 60, seconds % 60)
end

local GREEN, GREY = Color3.fromRGB(80, 230, 120), Color3.fromRGB(150, 150, 165)
RunService.RenderStepped:Connect(function()
	local now = workspace:GetServerTimeNow()
	local start = player:GetAttribute("RunStart") or now
	local finish = player:GetAttribute("FinishTime")
	local best = player:GetAttribute("BestTime")
	timer.Text = format(finish or math.max(now - start, 0)) .. (if best then "  Best " .. format(best) else "")
	message.Visible = finish ~= nil
	if finish then
		message.Text = "You won! Press Restart to go again"
	end

	for _, coin in map.Coins:GetChildren() do
		coin.CFrame = CFrame.new(coin.Position) * CFrame.Angles(0, now % (2 * math.pi) * 2, 0)
	end
	local stats = player:FindFirstChild("leaderstats")
	local stage = stats and stats:FindFirstChild("Stage")
	if stage then
		for pad, index in reached do
			pad.Color = if index < stage.Value then GREEN else GREY
		end
	end
end)
