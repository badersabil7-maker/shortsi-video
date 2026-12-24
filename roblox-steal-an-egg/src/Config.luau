-- Steal an Egg: every number you might want to change is in here.
local Config = {
	START_CASH = 100,
	WALK_SPEED = 18,
	CARRY_SPEED = 11, -- thieves are slower, so owners can catch them
	EGG_EVERY = 3, -- seconds between eggs on the conveyor
	EGG_TRAVEL = 28, -- seconds an egg takes to cross the conveyor
	LOCK_SECONDS = 40,
	LOCK_COOLDOWN = 20,
	SELL_SHARE = 0.5,
	REBIRTH_COST = 50000,
	REBIRTH_GROWTH = 4, -- each rebirth costs this many times more
	REBIRTH_BONUS = 0.5, -- +50% income per rebirth
	DRAGON_SLEEP = 8,
	DRAGON_AWAKE = 6,
	DRAGON_SPEED = 16,
	NEST_RADIUS = 34,
	NEST_REFILL = 25,
}

-- ROBUX SHOP. Create each item on create.roblox.com (see README), then paste
-- its number into id. While id is 0 the item is free in Studio, for testing,
-- and cannot be bought in the real game. The real price is set on the website.
Config.PASSES = { -- bought once, kept forever
	{ key = "double", id = 0, name = "2x Cash", text = "Every egg earns double, forever" },
	{ key = "vip", id = 0, name = "VIP", text = "Gold VIP tag, golden bat and +10% cash" },
	{ key = "lock", id = 0, name = "Super Lock", text = "Your base stays locked 30 seconds longer" },
	{ key = "speed", id = 0, name = "Fast Shoes", text = "Run faster (not while carrying an egg)" },
}
Config.PRODUCTS = { -- can be bought again and again
	{ key = "rain", id = 0, name = "Egg Rain", text = "60 seconds of only Rare or better eggs, for everyone" },
	{ key = "cash", id = 0, name = "Bag of Cash", text = "15 minutes of income", minutes = 15, least = 1000 },
	{ key = "bigcash", id = 0, name = "Vault of Cash", text = "2 hours of income", minutes = 120, least = 10000 },
}
Config.VIP_BONUS = 1.1
Config.SUPER_LOCK_EXTRA = 30
Config.FAST_SPEED = 22
Config.RAIN_SECONDS = 60
Config.RAIN_EGG_EVERY = 1.5
Config.DAILY_HOURS = 20
Config.DAILY_MINUTES = 5 -- the free gift is this many minutes of income
Config.DAILY_LEAST = 500

-- Used by the server to pay out and by the shop to show the exact amount.
function Config.cashAmount(income: number, minutes: number, least: number): number
	return math.floor(math.max(income * 60 * minutes, least))
end

-- chance: bigger means more common. Add an egg by copying a line.
-- Keep each id the same after you publish: saves use it.
Config.EGGS = {
	{ id = "speckled", name = "Speckled Egg", rarity = "Common", price = 50, income = 2, chance = 50, color = Color3.fromRGB(235, 220, 195) },
	{ id = "leaf", name = "Leaf Egg", rarity = "Common", price = 150, income = 5, chance = 32, color = Color3.fromRGB(90, 200, 90) },
	{ id = "ocean", name = "Ocean Egg", rarity = "Rare", price = 500, income = 14, chance = 18, color = Color3.fromRGB(50, 140, 240) },
	{ id = "lava", name = "Lava Egg", rarity = "Rare", price = 2000, income = 45, chance = 9, color = Color3.fromRGB(255, 90, 30) },
	{ id = "crystal", name = "Crystal Egg", rarity = "Epic", price = 8000, income = 150, chance = 4, color = Color3.fromRGB(120, 240, 240) },
	{ id = "galaxy", name = "Galaxy Egg", rarity = "Legendary", price = 40000, income = 600, chance = 1.5, color = Color3.fromRGB(130, 60, 230) },
	{ id = "dragon", name = "Golden Dragon Egg", rarity = "Mythic", price = 250000, income = 3000, chance = 0.4, color = Color3.fromRGB(255, 200, 40) },
}
Config.BY_ID = {}
for _, egg in Config.EGGS do
	Config.BY_ID[egg.id] = egg
end

function Config.money(amount: number): string
	for _, unit in { { 1e12, "T" }, { 1e9, "B" }, { 1e6, "M" }, { 1e3, "K" } } do
		if amount >= unit[1] then
			return string.format("$%.1f%s", math.floor(amount / unit[1] * 10) / 10, unit[2])
		end
	end
	return "$" .. math.floor(amount)
end

return Config
