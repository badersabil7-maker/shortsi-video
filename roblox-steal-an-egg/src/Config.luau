-- Steal an Egg: every number you might want to change is in here.
local Config = {
	START_CASH = 100,
	WALK_SPEED = 18,
	CARRY_SPEED = 11, -- thieves are slower, so owners can catch them
	EGG_EVERY = 2.5, -- seconds between eggs on each conveyor
	EGG_TRAVEL = 40, -- seconds an egg takes to cross the conveyor
	LOCK_SECONDS = 40,
	LOCK_COOLDOWN = 20,
	SELL_SHARE = 0.5,
	REBIRTH_COST = 50000,
	REBIRTH_GROWTH = 4, -- each rebirth costs this many times more
	REBIRTH_BONUS = 0.5, -- +50% income per rebirth
	DRAGON_SLEEP = 8,
	DRAGON_AWAKE = 6,
	DRAGON_SPEED = 21, -- faster than walking (18), slower than Fast Shoes (22)
	NEST_RADIUS = 42,
	NEST_REFILL = 20,
	FIRST_RARE = 3, -- EGGS from this line down count as rare
}

-- ROBUX SHOP. Create each item on create.roblox.com (see README) with the
-- same price, then paste its number into id. While id is 0 the item is free in
-- Studio, for testing, and cannot be bought in the real game. price is only a
-- reminder: players always pay the price that is set on the website.
Config.PASSES = { -- bought once, kept forever
	{ key = "trail", id = 2133254666, price = 50, name = "Rainbow Trail", text = "Leave a rainbow behind you" },
	{ key = "crown", id = 2132378238, price = 75, name = "Golden Crown", text = "Wear a shining crown" },
	{ key = "jump", id = 2133142533, price = 99, name = "Super Jump", text = "Jump twice as high" },
	{ key = "speed", id = 2133270537, price = 129, name = "Fast Shoes", text = "Run faster (not while carrying an egg)" },
	{ key = "lock", id = 2132933129, price = 149, name = "Super Lock", text = "Your base stays locked 30 seconds longer" },
	{ key = "wings", id = 2133396535, price = 199, name = "Dragon Wings", text = "Big red wings on your back" },
	{ key = "collect", id = 2133102717, price = 249, name = "Auto Collect", text = "Egg money goes straight to your cash" },
	{ key = "pet", id = 2133514418, price = 299, name = "Baby Dragon", text = "A pet that flies with you. +25% cash" },
	{ key = "vip", id = 2133212697, price = 349, name = "VIP", text = "Gold VIP tag, golden bat and +10% cash" },
	{ key = "double", id = 2132937178, price = 399, name = "2x Cash", text = "Every egg earns double, forever" },
	{ key = "autosteal", id = 2133320890, price = 10000, name = "AUTO STEALER", text = "Grabs a rare egg when someone picks one, once a minute. Locked bases are safe" },
}
-- LUCKY PETS are passes too. luck makes Epic or better eggs that many times more
-- common for the whole server; only the best one in the server counts. Roblox rules
-- for paid luck: the shop's Egg Odds page shows every chance, and players whose
-- country does not allow it cannot buy them (the server checks).
Config.LUCK_PETS = {
	{ key = "luckycat", id = 0, price = 149, luck = 2, name = "Lucky Cat", text = "2x luck for your whole server" },
	{ key = "icephoenix", id = 0, price = 399, luck = 3, name = "Ice Phoenix", text = "3x luck for your whole server" },
	{ key = "galaxydragon", id = 0, price = 999, luck = 5, name = "Galaxy Dragon", text = "5x luck for your whole server" },
}
for _, pet in Config.LUCK_PETS do
	table.insert(Config.PASSES, pet)
end
Config.LUCK_FROM = 6 -- EGGS from this line down (Epic or better) get the luck
-- CASH PETS are bought with game cash and kept after a rebirth. The best one counts.
Config.CASH_PETS = {
	{ key = "chick", name = "Chick", cost = 2500, multiplier = 1.1 },
	{ key = "bunny", name = "Bunny", cost = 20000, multiplier = 1.25 },
	{ key = "fox", name = "Fox", cost = 150000, multiplier = 1.5 },
	{ key = "unicorn", name = "Unicorn", cost = 1000000, multiplier = 2 },
}
Config.PRODUCTS = { -- can be bought again and again
	{ key = "cash", id = 3751596230, price = 50, name = "Bag of Cash", text = "15 minutes of income", minutes = 15, least = 1000 },
	{ key = "potion", id = 3751596299, price = 50, name = "Sleeping Potion", text = "The dragon sleeps for 60 seconds" },
	{ key = "friend", id = 0, price = 99, name = "Dragon Friend", text = "The dragon won't attack you until you leave the game" },
	{ key = "shield", id = 3751596371, price = 75, name = "Base Shield", text = "Lock your base for 3 minutes, right now" },
	{ key = "rain", id = 3751596425, price = 99, name = "Egg Rain", text = "60 seconds of only Rare or better eggs, for everyone", random = true },
	{ key = "bigcash", id = 3751596495, price = 149, name = "Vault of Cash", text = "2 hours of income", minutes = 120, least = 10000 },
	{ key = "eggdiamond", id = 3751596553, price = 299, name = "Diamond Egg", text = "Yours to keep: it can't be stolen", egg = "diamond" },
	{ key = "hugecash", id = 3751596599, price = 399, name = "Mountain of Cash", text = "8 hours of income", minutes = 480, least = 50000 },
	{ key = "eggscale", id = 3751596641, price = 799, name = "Dragon Scale Egg", text = "Yours to keep: it can't be stolen", egg = "scale" },
	{ key = "egggold", id = 3751596697, price = 1999, name = "Golden Dragon Egg", text = "Yours to keep: it can't be stolen", egg = "dragon" },
	{ key = "eggelite", id = 3751596760, price = 50000, name = "MYTHIC ELITE DRAGON EGG", text = "1 in 100,000 on the map. It can't be stolen", egg = "elite" },
}
-- MERGE: two eggs of the same kind and level become one of the next level.
Config.MAX_LEVEL = 5 -- the cosmic egg must earn more than any other egg at this level, and the elite egg more than the rest
Config.LEVEL_INCOME = 2.5 -- each level earns this many times more
Config.LEVEL_SIZE = 0.15 -- and is this much bigger
-- BATTLE: the stronger egg wins, never luck. The winner takes the loser's egg.
-- Eggs bought with Robux are never lost, and wild eggs take nothing.
Config.BATTLE_EVERY = 120 -- seconds between battles
Config.BATTLE_MINUTES = 1 -- the prize is this many minutes of income
Config.BATTLE_LEAST = 200
Config.BATTLE_SECONDS = 7 -- how long the battle screen shows

-- EVENTS: one starts by itself every few minutes, never the same one twice in a row.
Config.EVENT_FIRST = 120 -- seconds until a new server's first event
Config.EVENT_EVERY = 300 -- seconds from one event to the next
Config.EVENT_SECONDS = 60
-- Each event also drops ONE special egg (the one in EGGS with event = "its key").
-- The first player to reach it keeps it.
Config.SPECIAL_AFTER = 10 -- seconds into the event
Config.EVENTS = {
	{ key = "gold", name = "GOLD RUSH", text = "Every egg earns 2x cash!" },
	{ key = "rain", name = "EGG RAIN", text = "Only Rare or better eggs!" },
	{ key = "nap", name = "DRAGON NAP", text = "The dragon sleeps. Take its eggs!" },
	{ key = "mystery", name = "MYSTERY EGG DROP", text = "Free Mystery Eggs are falling! Find them!" },
	{ key = "gifts", name = "GIFT PARTY", text = "Mystery Gifts are everywhere! Open them!" },
}
-- CHRISTMAS: until this time it snows, there are Christmas trees, and every second
-- event (and the first one in every server) is this one. It turns itself off.
Config.CHRISTMAS_ENDS = 1799020800 -- January 4, 2027, 00:00 UTC
Config.CHRISTMAS_FIRST = 20 -- seconds until a new server's first Christmas event
Config.CHRISTMAS = { key = "christmas", name = "CHRISTMAS PARTY", text = "Presents are falling! Find the one Christmas Egg!", seconds = 120 }
-- MYSTERY GIFTS AND EGGS lie on the map and are always free. Do not sell them for
-- Robux or cash: Roblox has extra rules for random items that people pay for.
Config.GIFT_EVERY = 45 -- seconds between gifts outside of events
Config.SURPRISE_SECONDS = 90 -- unopened ones disappear after this long
Config.GIFTS = { -- chance: out of 100
	{ chance = 50, minutes = 3, least = 300 },
	{ chance = 25, minutes = 10, least = 1500 },
	{ chance = 15, shield = 60 },
	{ chance = 10, egg = true }, -- a Mystery Egg
}
Config.MYSTERY_EGG = { id = "mystery", name = "Mystery Egg", rarity = "???", style = "stars", color = Color3.fromRGB(110, 50, 210) }

Config.PET_BONUS = 1.25
Config.JUMP_HEIGHT = 14.4
Config.POTION_SECONDS = 60
Config.SHIELD_SECONDS = 180
Config.AUTO_STEAL_EVERY = 60 -- seconds between grabs, for each Auto Stealer
Config.VIP_BONUS = 1.1
Config.SUPER_LOCK_EXTRA = 30
Config.FAST_SPEED = 22
Config.RAIN_SECONDS = 60
Config.RAIN_EGG_EVERY = 1.25
Config.DAILY_HOURS = 20
Config.DAILY_MINUTES = 5 -- the free gift is this many minutes of income
Config.DAILY_LEAST = 500

-- Used by the server to pay out and by the shop to show the exact amount.
function Config.cashAmount(income: number, minutes: number, least: number): number
	return math.floor(math.max(income * 60 * minutes, least))
end

-- chance: bigger means more common. oneIn: exactly 1 in that many eggs.
-- event: never on a conveyor, one falls from the sky in that event.
-- style: the texture (see EggLook). Add an egg by copying a line, cheapest first.
-- Keep each id the same after you publish: saves use it.
Config.EGGS = {
	{ id = "speckled", name = "Speckled Egg", rarity = "Common", price = 50, income = 2, chance = 50, style = "spots", color = Color3.fromRGB(235, 220, 195) },
	{ id = "leaf", name = "Leaf Egg", rarity = "Common", price = 150, income = 5, chance = 32, style = "leaves", color = Color3.fromRGB(90, 200, 90) },
	{ id = "ocean", name = "Ocean Egg", rarity = "Rare", price = 500, income = 14, chance = 18, style = "waves", color = Color3.fromRGB(50, 140, 240) },
	{ id = "candy", name = "Candy Egg", rarity = "Rare", price = 1000, income = 25, chance = 12, style = "candy", color = Color3.fromRGB(255, 150, 200) },
	{ id = "lava", name = "Lava Egg", rarity = "Rare", price = 2000, income = 45, chance = 8, style = "lava", color = Color3.fromRGB(255, 90, 30) },
	{ id = "crystal", name = "Crystal Egg", rarity = "Epic", price = 8000, income = 150, chance = 4, style = "crystals", color = Color3.fromRGB(120, 240, 240) },
	{ id = "diamond", name = "Diamond Egg", rarity = "Epic", price = 20000, income = 330, chance = 2, style = "diamond", color = Color3.fromRGB(150, 215, 255) },
	{ id = "galaxy", name = "Galaxy Egg", rarity = "Legendary", price = 40000, income = 600, chance = 1.2, style = "stars", color = Color3.fromRGB(150, 80, 250) },
	{ id = "xmas", name = "Christmas Egg", rarity = "EVENT", price = 60000, income = 900, chance = 0, event = "christmas", style = "christmas", color = Color3.fromRGB(215, 35, 50) },
	{ id = "scale", name = "Dragon Scale Egg", rarity = "Legendary", price = 90000, income = 1250, chance = 0.6, style = "scales", color = Color3.fromRGB(45, 170, 80) },
	{ id = "moon", name = "Moon Egg", rarity = "EVENT", price = 110000, income = 1400, chance = 0, event = "nap", style = "moon", color = Color3.fromRGB(205, 215, 240) },
	{ id = "party", name = "Party Egg", rarity = "EVENT", price = 120000, income = 1500, chance = 0, event = "gifts", style = "party", color = Color3.fromRGB(255, 250, 245) },
	{ id = "rainbow", name = "Rainbow Egg", rarity = "EVENT", price = 130000, income = 1650, chance = 0, event = "rain", style = "rainbow", color = Color3.fromRGB(255, 255, 255) },
	{ id = "treasure", name = "Treasure Egg", rarity = "EVENT", price = 150000, income = 1900, chance = 0, event = "gold", style = "treasure", color = Color3.fromRGB(255, 190, 30) },
	{ id = "phantom", name = "Phantom Egg", rarity = "EVENT", price = 170000, income = 2100, chance = 0, event = "mystery", style = "phantom", color = Color3.fromRGB(70, 25, 130) },
	{ id = "dragon", name = "Golden Dragon Egg", rarity = "Mythic", price = 250000, income = 3000, chance = 0.2, style = "goldscales", color = Color3.fromRGB(255, 200, 40) },
	{ id = "elite", name = "Mythic Elite Dragon Egg", rarity = "MYTHIC ELITE", price = 5000000, income = 200000, chance = 0, oneIn = 100000, style = "elite", color = Color3.fromRGB(255, 50, 100) },
	{ id = "cosmic", name = "Cosmic Dragon Egg", rarity = "COSMIC", price = 50000000, income = 10000000, chance = 0, oneIn = 1000000, style = "cosmic", color = Color3.fromRGB(90, 230, 255) },
}
Config.RARITY_COLORS = {
	Common = Color3.fromRGB(120, 235, 110),
	Rare = Color3.fromRGB(70, 175, 255),
	Epic = Color3.fromRGB(200, 95, 255),
	Legendary = Color3.fromRGB(255, 205, 40),
	Mythic = Color3.fromRGB(255, 75, 75),
	EVENT = Color3.fromRGB(255, 145, 40),
	COSMIC = Color3.fromRGB(90, 230, 255),
	["MYTHIC ELITE"] = Color3.fromRGB(255, 80, 200),
}
Config.BY_ID = {}
for _, egg in Config.EGGS do
	Config.BY_ID[egg.id] = egg
end

function Config.earns(id: string, level: number): number
	return Config.BY_ID[id].income * Config.LEVEL_INCOME ^ (level - 1)
end

function Config.sells(id: string, level: number): number
	return Config.BY_ID[id].price * 2 ^ (level - 1) * Config.SELL_SHARE
end

function Config.title(id: string, level: number): string
	return Config.BY_ID[id].name .. (if level > 1 then " Lv " .. level else "")
end

-- The exact chance of every egg (0 to 1, together 1). first is where the list
-- starts: 1 on a conveyor, FIRST_RARE in an Egg Rain, the nest or a Mystery Egg.
function Config.chances(first: number, luck: number): { [string]: number }
	local result, special, total = {}, 0, 0
	local function weight(index: number): number
		return Config.EGGS[index].chance * (if index >= Config.LUCK_FROM then luck else 1)
	end
	for index, egg in Config.EGGS do
		if egg.oneIn then
			result[egg.id] = luck / egg.oneIn
			special += luck / egg.oneIn
		elseif index >= first then
			total += weight(index)
		end
	end
	for index = first, #Config.EGGS do
		local egg = Config.EGGS[index]
		if not egg.oneIn then
			result[egg.id] = (1 - special) * weight(index) / total
		end
	end
	return result
end

-- "1 in 640": how often an egg comes out of a conveyor.
function Config.odds(id: string, luck: number?): string
	local egg = Config.BY_ID[id]
	if egg.event then
		return "only one in each event"
	end
	local number = tostring(math.max(1, math.floor(1 / Config.chances(1, luck or 1)[id] + 0.5)))
	return "1 in " .. number:reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", "")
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
