# Steal an Egg (Roblox)

Buy eggs from the conveyors, earn cash in your base, steal eggs from other players or the dragon,
merge matching eggs, and battle with your strongest one.

**Play:** open `StealAnEgg.rbxlx` in Roblox Studio and press Play (F5).
**Test with other players:** in Studio, start a test server with 2 players.
**Publish:** File > Publish to Roblox, then set the server size to **24** players (there are 24 bases).
Saving progress only works after publishing.

**Change it:** prices, eggs, speeds and timers are in `ReplicatedStorage > Config`; egg textures are in `EggLook`.

## Turn on the Robux shop

In Studio every shop item is free, so you can test it. To sell them for real:

1. Publish the game, then open it on https://create.roblox.com (Creations).
2. In its monetization section create the items below. Players pay the price you set there.
3. Copy each item's ID into the matching `id = 0` in `ReplicatedStorage > Config`, then publish again.

| Item | Kind | Price (Robux) |
|---|---|---|
| Rainbow Trail | Pass | 50 |
| Golden Crown | Pass | 75 |
| Super Jump | Pass | 99 |
| Fast Shoes | Pass | 129 |
| Super Lock | Pass | 149 |
| Dragon Wings | Pass | 199 |
| Auto Collect | Pass | 249 |
| Baby Dragon | Pass | 299 |
| VIP | Pass | 349 |
| 2x Cash | Pass | 399 |
| AUTO STEALER | Pass | 10,000 |
| Lucky Cat | Pass | 149 |
| Ice Phoenix | Pass | 399 |
| Galaxy Dragon | Pass | 999 |
| Bag of Cash | Developer Product | 50 |
| Sleeping Potion | Developer Product | 50 |
| Dragon Friend | Developer Product | 99 |
| Base Shield | Developer Product | 75 |
| Egg Rain | Developer Product | 99 |
| Vault of Cash | Developer Product | 149 |
| Diamond Egg | Developer Product | 299 |
| Mountain of Cash | Developer Product | 399 |
| Dragon Scale Egg | Developer Product | 799 |
| Golden Dragon Egg | Developer Product | 1,999 |
| MYTHIC ELITE DRAGON EGG | Developer Product | 50,000 |

Eggs bought with Robux can't be stolen or lost in a battle, and are kept after a rebirth.
In a battle between players the stronger egg wins and the winner takes the loser's egg.

Cash pets multiply income and are bought with game cash. Lucky pets are passes that raise the chance of Epic or better eggs
for the whole server; the Egg Odds page in the shop must stay, because Roblox requires it for paid luck.

Every 5 minutes an event starts by itself: Gold Rush, Egg Rain, Dragon Nap, Mystery Egg Drop or Gift Party.
Each event drops one special egg that can only be won there; the first player to reach it keeps it.
Until January 4, 2027 it is Christmas: snow, trees, and presents, and the Christmas Egg.
Mystery Gifts and Mystery Eggs are free to find on the map. Keep them free: Roblox has extra rules for random items people pay for.

`src/` and `build.py` regenerate the file (`python3 build.py`); this overwrites edits made in Studio.
