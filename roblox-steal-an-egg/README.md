# Steal an Egg (Roblox)

Buy eggs from the conveyor, earn cash in your base, and steal eggs from other players or the dragon.

**Play:** open `StealAnEgg.rbxlx` in Roblox Studio and press Play (F5).
**Test stealing between players:** Studio's Test tab > Clients and Servers, with 2 players.
**Publish:** File > Publish to Roblox, then set the server size to **8** players (there are 8 bases).
Saving progress only works after publishing.

**Change it:** prices, eggs, speeds and timers are all in `ReplicatedStorage > Config`.

## Turn on the Robux shop

In Studio every shop item is free, so you can test it. To sell them for real:

1. Publish the game, then open it on https://create.roblox.com (Creations).
2. In its monetization section create 4 **Passes** and 3 **Developer Products**, and set each price.
3. Copy each item's ID into the matching `id = 0` in `ReplicatedStorage > Config`, then publish again.

| Item | Kind | Suggested price (Robux) |
|---|---|---|
| 2x Cash | Pass | 199 |
| VIP | Pass | 149 |
| Super Lock | Pass | 99 |
| Fast Shoes | Pass | 129 |
| Egg Rain | Developer Product | 75 |
| Bag of Cash | Developer Product | 25 |
| Vault of Cash | Developer Product | 99 |

`src/` and `build.py` regenerate the file (`python3 build.py`); this overwrites edits made in Studio.
