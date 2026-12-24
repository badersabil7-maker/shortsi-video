# Steal an Egg (Roblox)

Buy eggs from the conveyor, earn cash in your base, and steal eggs from other players or the dragon.

**Play:** open `StealAnEgg.rbxlx` in Roblox Studio and press Play (F5).
**Test stealing between players:** Studio's Test tab > Clients and Servers, with 2 players.
**Publish:** File > Publish to Roblox, then set the server size to **8** players (there are 8 bases).
Saving progress only works after publishing.

**Change it:** prices, eggs, speeds and timers are all in `ReplicatedStorage > Config`.

`src/` and `build.py` regenerate the file (`python3 build.py`); this overwrites edits made in Studio.
