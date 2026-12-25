-- Steal an Egg: how each egg looks. Every texture is built from small parts,
-- so no pictures have to be uploaded. Pick a look with style = "..." in Config.
local EggLook = {}

local RADIUS = Vector3.new(1.5, 2, 1.5) -- half the size of an egg
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new(0, 0, 0)

-- Adds one detail, held to the egg so that they always move together.
local function add(egg: any, size: Vector3, offset: CFrame, color: Color3, material: any, round: boolean?): any
	local piece = Instance.new("Part")
	piece.Name = "Detail"
	piece.Size = size
	piece.Color = color
	piece.Material = material or Enum.Material.SmoothPlastic
	piece.CanCollide = false
	piece.CanTouch = false
	piece.CanQuery = false
	piece.Massless = true
	piece.CastShadow = false
	if round then
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = piece
	end
	local weld = Instance.new("Weld")
	weld.Part0 = egg
	weld.Part1 = piece
	weld.C0 = offset
	weld.Parent = piece
	piece.CFrame = offset
	piece.Parent = egg
	return piece
end

-- A place on the shell. up is -90 (bottom) to 90 (top), around is 0 to 360.
-- The -Z side of the result points away from the egg.
local function onShell(up: number, around: number): CFrame
	local u, a = math.rad(up), math.rad(around)
	local spot = Vector3.new(RADIUS.X * math.cos(u) * math.cos(a), RADIUS.Y * math.sin(u), RADIUS.Z * math.cos(u) * math.sin(a))
	local out = Vector3.new(spot.X / RADIUS.X ^ 2, spot.Y / RADIUS.Y ^ 2, spot.Z / RADIUS.Z ^ 2)
	return CFrame.lookAt(spot, spot + out)
end

-- Calls back for places spread over the shell: rings = { { up, count }, ... }
local function rings(list: any, each: (CFrame, number) -> ())
	local number = 0
	for index, ring in list do
		for step = 1, ring[2] do
			number += 1
			each(onShell(ring[1], (step + index % 2 / 2) * 360 / ring[2]), number)
		end
	end
end

local function sparkle(egg: any, color: Color3, rate: number)
	local shine = Instance.new("ParticleEmitter")
	shine.Color = ColorSequence.new(color)
	shine.Rate = rate
	shine.Lifetime = NumberRange.new(0.8, 1.4)
	shine.Speed = NumberRange.new(1, 2)
	shine.SpreadAngle = Vector2.new(180, 180)
	shine.Size = NumberSequence.new(0.35, 0)
	shine.LightEmission = 0.8
	shine.Parent = egg
end

-- For the very best eggs: many sparkles and a light.
local function shine(egg: any, color: Color3)
	sparkle(egg, color, 14)
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = 16
	light.Brightness = 3
	light.Parent = egg
end

-- Overlapping scales, like a dragon's skin.
local function scales(egg: any, light: Color3, dark: Color3, material: any)
	rings({ { -48, 6 }, { -16, 8 }, { 16, 8 }, { 46, 6 }, { 72, 3 } }, function(place, number)
		add(egg, Vector3.new(1.25, 1.35, 0.42), place * CFrame.Angles(math.rad(14), 0, 0),
			if number % 2 == 0 then light else dark, material, true)
	end)
end

local function horns(egg: any, color: Color3, count: number)
	for step = 1, count do
		add(egg, Vector3.new(0.4, 1.3, 0.4), onShell(58, step * 360 / count) * CFrame.Angles(math.rad(-60), 0, 0), color, Enum.Material.Neon, true)
	end
end

local STYLES: { [string]: (any, any) -> () } = {
	spots = function(egg, info)
		rings({ { -35, 3 }, { 5, 4 }, { 45, 3 } }, function(place, number)
			local wide = 0.45 + number % 3 * 0.15
			add(egg, Vector3.new(wide, wide, 0.2), place, info.color:Lerp(BLACK, 0.45), nil, true)
		end)
	end,
	leaves = function(egg, info)
		rings({ { -30, 5 }, { 8, 6 }, { 48, 4 } }, function(place, number)
			add(egg, Vector3.new(0.6, 1.4, 0.25), place * CFrame.Angles(0, 0, math.rad(25)),
				info.color:Lerp(if number % 2 == 0 then BLACK else WHITE, 0.3), nil, true)
		end)
	end,
	waves = function(egg, info)
		for index, up in { -40, -10, 20, 50 } do
			for step = 1, 8 do
				add(egg, Vector3.new(0.75, 0.3, 0.25), onShell(up + (step % 2) * 9, step * 45),
					if index % 2 == 0 then WHITE else info.color:Lerp(BLACK, 0.35), nil, true)
			end
		end
	end,
	candy = function(egg, _)
		rings({ { -40, 6 }, { -8, 8 }, { 24, 8 }, { 55, 5 } }, function(place, number)
			add(egg, Vector3.new(0.4, 1.1, 0.25), place * CFrame.Angles(0, 0, math.rad(40)),
				if number % 2 == 0 then WHITE else Color3.fromRGB(255, 50, 110), nil, true)
		end)
	end,
	lava = function(egg, _)
		egg.Color = Color3.fromRGB(45, 30, 30) -- dark rock with glowing cracks
		rings({ { -40, 5 }, { -5, 7 }, { 30, 6 }, { 62, 3 } }, function(place, number)
			add(egg, Vector3.new(0.18, 1.1, 0.16), place * CFrame.Angles(0, 0, math.rad(number * 67)),
				if number % 2 == 0 then Color3.fromRGB(255, 90, 20) else Color3.fromRGB(255, 180, 40), Enum.Material.Neon)
		end)
	end,
	crystals = function(egg, info)
		rings({ { -30, 5 }, { 10, 6 }, { 50, 4 } }, function(place, number)
			add(egg, Vector3.new(0.45, 0.45, 1.3), place * CFrame.Angles(0, 0, math.rad(45)),
				info.color:Lerp(WHITE, number % 3 * 0.25), Enum.Material.Glass)
		end)
		sparkle(egg, info.color, 3)
	end,
	diamond = function(egg, info)
		egg.Transparency = 1 -- the turned blocks below make a cut gem
		for step = 0, 2 do
			local turn = CFrame.Angles(0, math.rad(step * 30), 0)
			local color = info.color:Lerp(WHITE, step * 0.3)
			for _, layer in { { 2.1, 1.7, 0 }, { 1.65, 2.9, 0 }, { 1.05, 3.8, 0 } } do
				local piece = add(egg, Vector3.new(layer[1], layer[2], layer[1]), CFrame.new(0, layer[3], 0) * turn, color, Enum.Material.Glass)
				piece.Reflectance = 0.35
				piece.Transparency = 0.1
			end
		end
		sparkle(egg, WHITE, 8)
	end,
	stars = function(egg, _)
		egg.Color = Color3.fromRGB(40, 20, 90)
		rings({ { -45, 5 }, { -12, 7 }, { 20, 7 }, { 55, 4 } }, function(place, number)
			local wide = 0.16 + number % 3 * 0.1
			add(egg, Vector3.new(wide, wide, 0.2), place * CFrame.Angles(0, 0, math.rad(45)),
				({ WHITE, Color3.fromRGB(255, 120, 240), Color3.fromRGB(110, 200, 255) })[number % 3 + 1], Enum.Material.Neon)
		end)
		sparkle(egg, Color3.fromRGB(200, 130, 255), 5)
	end,
	scales = function(egg, info)
		scales(egg, info.color, info.color:Lerp(BLACK, 0.4))
	end,
	christmas = function(egg, _) -- red and green with white snow on top and golden lights
		local green, gold = Color3.fromRGB(30, 150, 65), Color3.fromRGB(255, 215, 70)
		rings({ { -42, 6 }, { -10, 8 } }, function(place, number)
			add(egg, Vector3.new(0.45, 1.2, 0.25), place * CFrame.Angles(0, 0, math.rad(35)), if number % 2 == 0 then WHITE else green, nil, true)
		end)
		rings({ { 18, 8 } }, function(place)
			add(egg, Vector3.new(0.4, 0.4, 0.4), place, gold, Enum.Material.Neon, true)
		end)
		rings({ { 42, 7 }, { 68, 4 } }, function(place)
			add(egg, Vector3.new(1.2, 1, 0.4), place, WHITE, nil, true)
		end)
		add(egg, Vector3.new(0.8, 0.8, 0.8), CFrame.new(0, 2.2, 0), gold, Enum.Material.Neon, true)
		sparkle(egg, WHITE, 8)
	end,
	moon = function(egg, info) -- craters and a few stars
		rings({ { -38, 4 }, { 0, 5 }, { 38, 4 } }, function(place, number)
			local wide = 0.6 + number % 3 * 0.25
			add(egg, Vector3.new(wide + 0.25, wide + 0.25, 0.16), place, info.color:Lerp(WHITE, 0.6), nil, true)
			add(egg, Vector3.new(wide, wide, 0.24), place, info.color:Lerp(BLACK, 0.28), nil, true)
		end)
		rings({ { -18, 4 }, { 62, 3 } }, function(place)
			add(egg, Vector3.new(0.3, 0.3, 0.3), place * CFrame.Angles(0, 0, math.rad(45)), Color3.fromRGB(255, 235, 120), Enum.Material.Neon)
		end)
		shine(egg, Color3.fromRGB(170, 200, 255))
	end,
	party = function(egg, _) -- confetti and a big bow
		rings({ { -50, 6 }, { -22, 9 }, { 8, 10 }, { 38, 8 } }, function(place, number)
			add(egg, Vector3.new(0.42, 0.42, 0.2), place, Color3.fromHSV(number * 0.38 % 1, 0.8, 1), nil, number % 2 == 0)
		end)
		local pink = Color3.fromRGB(255, 45, 110)
		add(egg, Vector3.new(0.7, 0.7, 0.7), CFrame.new(0, 2.05, 0), pink, nil, true)
		for _, side in { -1, 1 } do
			add(egg, Vector3.new(1.4, 0.95, 0.6), CFrame.new(side * 0.8, 2.3, 0) * CFrame.Angles(0, 0, math.rad(side * 25)), pink, nil, true)
		end
		shine(egg, Color3.fromRGB(255, 120, 190))
	end,
	rainbow = function(egg, _) -- one color for each stripe, on clouds
		for stripe = 0, 6 do
			local up = 66 - stripe * 17
			rings({ { up, if stripe == 0 then 5 else 9 } }, function(place)
				add(egg, Vector3.new(1.25, 0.62, 0.3), place, Color3.fromHSV(stripe / 8, 0.78, 1), nil, true)
			end)
		end
		rings({ { -52, 6 } }, function(place)
			add(egg, Vector3.new(1.2, 0.9, 0.9), place, WHITE, nil, true)
		end)
		shine(egg, WHITE)
	end,
	treasure = function(egg, _) -- gold with colored gems
		egg.Material = Enum.Material.Metal
		egg.Reflectance = 0.2
		local dark = Color3.fromRGB(190, 120, 10)
		for _, up in { -24, 24 } do
			rings({ { up, 12 } }, function(place)
				add(egg, Vector3.new(0.85, 0.24, 0.24), place, dark, Enum.Material.Metal)
			end)
		end
		rings({ { -46, 5 }, { 0, 7 }, { 48, 5 } }, function(place, number)
			add(egg, Vector3.new(0.6, 0.6, 0.45), place * CFrame.Angles(0, 0, math.rad(45)),
				({ Color3.fromRGB(230, 30, 60), Color3.fromRGB(30, 200, 110), Color3.fromRGB(40, 120, 255) })[number % 3 + 1], Enum.Material.Neon)
		end)
		shine(egg, Color3.fromRGB(255, 210, 70))
	end,
	phantom = function(egg, _) -- dark, with two eyes on each side and a glowing ring
		local glow = Color3.fromRGB(190, 90, 255)
		rings({ { -46, 6 }, { 50, 6 } }, function(place)
			add(egg, Vector3.new(0.3, 1.1, 0.3), place * CFrame.Angles(math.rad(-25), 0, 0), glow, Enum.Material.Neon, true)
		end)
		for _, front in { 90, 270 } do
			for _, side in { -20, 20 } do
				add(egg, Vector3.new(0.6, 0.85, 0.3), onShell(12, front + side), Color3.fromRGB(120, 255, 240), Enum.Material.Neon, true)
			end
		end
		for step = 1, 16 do
			local turn = CFrame.Angles(math.rad(18), 0, 0) * CFrame.Angles(0, math.rad(step * 22.5), 0)
			add(egg, Vector3.new(0.95, 0.16, 0.3), turn * CFrame.new(0, 0, 2.3), glow, Enum.Material.Neon)
		end
		shine(egg, glow)
	end,
	goldscales = function(egg, info)
		scales(egg, info.color, info.color:Lerp(Color3.fromRGB(200, 90, 0), 0.5), Enum.Material.Metal)
		horns(egg, Color3.fromRGB(255, 240, 150), 3)
		sparkle(egg, info.color, 6)
	end,
	cosmic = function(egg, _) -- white-gold dragon scales, two rings, a crown and little planets
		local ice, violet, gold = Color3.fromRGB(90, 230, 255), Color3.fromRGB(150, 70, 255), Color3.fromRGB(255, 215, 80)
		egg.Color = Color3.fromRGB(15, 10, 45)
		scales(egg, Color3.fromRGB(30, 20, 90), Color3.fromRGB(85, 40, 190), Enum.Material.Metal)
		rings({ { -32, 6 }, { 0, 8 }, { 31, 7 } }, function(place, number)
			add(egg, Vector3.new(0.3, 0.3, 0.75), place * CFrame.Angles(0, 0, math.rad(45)), if number % 2 == 0 then WHITE else ice, Enum.Material.Neon)
		end)
		horns(egg, gold, 7)
		add(egg, Vector3.new(0.9, 0.9, 0.9), CFrame.new(0, 2.5, 0) * CFrame.Angles(math.rad(45), 0, math.rad(45)), ice, Enum.Material.Neon)
		for ring, tilted in { 24, -24 } do
			local flat = CFrame.Angles(math.rad(tilted), 0, math.rad(tilted / 2))
			local reach = 2.3 + ring * 0.25
			for step = 1, 16 do
				add(egg, Vector3.new(1.08, 0.14, 0.3), flat * CFrame.Angles(0, math.rad(step * 22.5), 0) * CFrame.new(0, 0, reach),
					if ring == 1 then ice else violet, Enum.Material.Neon)
			end
			for step = 0, 1 do
				add(egg, Vector3.new(0.6, 0.6, 0.6), flat * CFrame.Angles(0, math.rad(step * 180 + ring * 60), 0) * CFrame.new(0, 0, reach), gold, Enum.Material.Neon, true)
			end
		end
		shine(egg, ice)
	end,
	elite = function(egg, _)
		egg.Color = Color3.fromRGB(20, 10, 30)
		scales(egg, Color3.fromRGB(35, 20, 50), Color3.fromRGB(170, 20, 60), Enum.Material.Metal)
		horns(egg, Color3.fromRGB(255, 200, 40), 5)
		rings({ { 0, 8 } }, function(place)
			add(egg, Vector3.new(0.35, 0.35, 0.7), place * CFrame.Angles(0, 0, math.rad(45)), Color3.fromRGB(255, 40, 90), Enum.Material.Neon)
		end)
		shine(egg, Color3.fromRGB(255, 50, 110))
	end,
}

local finished: { [string]: any } = {} -- each look is built once, then copied

-- Puts an egg and all its details somewhere.
function EggLook.place(egg: any, where: CFrame)
	egg.CFrame = where
	for _, piece in egg:GetChildren() do
		if piece:IsA("BasePart") then
			piece.CFrame = where * piece:FindFirstChildOfClass("Weld").C0
		end
	end
end

-- size is 1 for a normal egg, more for merged ones.
function EggLook.make(info: any, size: number): any
	local key = info.id .. size
	if not finished[key] then
		local egg = Instance.new("Part")
		egg.Name = info.name
		egg.Size = RADIUS * 2
		egg.Color = info.color
		egg.Material = Enum.Material.SmoothPlastic
		egg.Reflectance = 0.06 -- a little polish
		egg.Anchored = true
		egg.CanCollide = false
		egg.CanTouch = false
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = egg
		STYLES[info.style](egg, info)
		egg.Size *= size
		for _, piece in egg:GetChildren() do
			if piece:IsA("BasePart") then
				local weld = piece:FindFirstChildOfClass("Weld")
				piece.Size *= size
				weld.C0 += weld.C0.Position * (size - 1)
				piece.CFrame = weld.C0
			end
		end
		finished[key] = egg
	end
	return finished[key]:Clone()
end

-- See-through while somebody is carrying the egg away.
function EggLook.ghost(egg: any, on: boolean)
	local parts = egg:GetDescendants()
	table.insert(parts, egg)
	for _, each in parts do
		if each:IsA("BasePart") then
			if each:GetAttribute("Solid") == nil then
				each:SetAttribute("Solid", each.Transparency)
			end
			each.Transparency = if on then math.max(0.85, each:GetAttribute("Solid")) else each:GetAttribute("Solid")
		elseif each:IsA("ParticleEmitter") or each:IsA("PointLight") then
			each.Enabled = not on
		end
	end
end

return EggLook
