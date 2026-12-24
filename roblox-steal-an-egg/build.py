#!/usr/bin/env python3
"""Builds StealAnEgg.rbxlx (open it in Roblox Studio). Run: python3 build.py"""
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
NEON, SMOOTH, GRASS, WOOD, ROCK = 288, 272, 1280, 512, 896
RAINBOW = [(255, 107, 107), (255, 159, 67), (254, 211, 48), (38, 222, 129),
           (43, 203, 186), (69, 170, 242), (125, 95, 255), (240, 98, 180)]
refs = 0


def item(cls, name, props="", children=""):
    global refs
    refs += 1
    return (f'<Item class="{cls}" referent="R{refs}"><Properties><string name="Name">{escape(name)}'
            f'</string>{props}</Properties>{children}</Item>\n')


def v3(tag, name, v, extra=""):
    return f'<{tag} name="{name}"><X>{v[0]}</X><Y>{v[1]}</Y><Z>{v[2]}</Z>{extra}</{tag}>'


ROT = "".join(f"<R{r}{c}>{int(r == c)}</R{r}{c}>" for r in range(3) for c in range(3))


def part(name, size, pos, color, material=SMOOTH, collide=True, cls="Part", transparency=0, extra=""):
    rgb = 0xFF000000 | color[0] << 16 | color[1] << 8 | color[2]
    return item(cls, name, f'''<bool name="Anchored">true</bool>
<bool name="CanCollide">{str(collide).lower()}</bool>{v3("CoordinateFrame", "CFrame", pos, ROT)}
<Color3uint8 name="Color3uint8">{rgb}</Color3uint8><token name="Material">{material}</token>
<token name="TopSurface">0</token><token name="BottomSurface">0</token>
<float name="Transparency">{transparency}</float>{v3("Vector3", "size", size)}{extra}''')


def plot(number, cx, cz, color):
    f = -1 if cx > 0 else 1  # which way the front faces (towards the conveyor)
    pale = tuple((c + 255) // 2 for c in color)
    slots = "".join(
        part(str(row * 4 + i + 1), (4, 2, 4), (cx - f * (4 + 11 * row), 1.5, cz - 13.5 + 9 * i), (245, 245, 250))
        for row in range(2) for i in range(4))
    return item("Folder", str(number), "", "".join([
        part("Floor", (44, 1, 40), (cx, 0, cz), pale),
        part("Back", (1, 12, 41), (cx - f * 22, 6.5, cz), color),
        part("SideA", (44, 12, 1), (cx, 6.5, cz - 20), color),
        part("SideB", (44, 12, 1), (cx, 6.5, cz + 20), color),
        part("Barrier", (.6, 12, 39), (cx + f * 21.5, 6.5, cz), (255, 60, 60), NEON, False, transparency=1),
        part("CollectPad", (7, .3, 7), (cx + f * 12, .65, cz + 10), (80, 230, 120), NEON),
        part("LockButton", (6, .3, 6), (cx + f * 12, .65, cz - 10), (255, 90, 90), NEON),
        item("Folder", "Slots", "", slots),
    ]))


plots = "".join(plot(i + 1, (-70, 70)[i % 2], -78 + 52 * (i // 2), RAINBOW[i]) for i in range(8))
NZ = -175  # dragon's nest
red, dark = (200, 50, 45), (120, 25, 30)
DZ = NZ - 18
dragon = "".join([
    part("Body", (6, 5, 10), (0, 4, DZ), red, collide=False),
    part("Head", (4, 4, 5), (0, 7.5, DZ - 6.5), red, collide=False),
    part("Snout", (3, 1.8, 2.5), (0, 6.6, DZ - 10), dark, collide=False),
    part("Tail", (2, 2, 8), (0, 3.5, DZ + 9), dark, collide=False),
    *[part("Eye", (.4, 1, 1), (x, 8.4, DZ - 7.8), (255, 230, 60), NEON, False) for x in (-2.1, 2.1)],
    *[part("Wing", (8, .5, 6), (x, 6.6, DZ), dark, collide=False) for x in (-7, 7)],
    *[part("Leg", (1.6, 2, 1.6), (x, 1, DZ + z), dark, collide=False) for x in (-2.2, 2.2) for z in (-3.5, 3.5)],
])
rocks = "".join(part("Rock", (7, h, 7), (x, h / 2, NZ + z), (95, 90, 100), ROCK) for x, z, h in [
    (-36, 0, 9), (36, 0, 10), (-33, -18, 13), (33, -18, 12), (-20, -34, 10), (20, -34, 14), (0, -39, 16),
    (-33, 18, 7), (33, 18, 8)])
map_items = "".join([
    part("Ground", (300, 4, 400), (0, -2, -50), (95, 185, 85), GRASS),
    part("Conveyor", (9, .6, 220), (0, .3, 0), (50, 50, 60)),
    *[part("Rail", (.8, 1, 220), (x, .5, 0), (255, 205, 40), NEON) for x in (-5, 5)],
    *[part("Gate", (14, 12, 3), (0, 6, z), (75, 70, 110), collide=False) for z in (-111, 111)],
    part("NestGround", (66, .4, 66), (0, .2, NZ), (120, 95, 80), ROCK),
    part("Nest", (10, 1.6, 10), (0, 1, NZ), (150, 105, 60), WOOD),
    part("Spawn", (12, .4, 12), (0, .2, 125), (245, 245, 255), cls="SpawnLocation",
         extra='<bool name="Neutral">true</bool><int name="Duration">0</int>'),
    rocks, item("Folder", "Plots", "", plots), item("Folder", "Eggs"), item("Model", "Dragon", "", dragon),
])


def script(cls, name, file):
    source = (HERE / "src" / file).read_text()
    assert "]]>" not in source
    return item(cls, name, f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString>')


def color3(n, r, g, b):
    return f'<Color3 name="{n}"><R>{r}</R><G>{g}</G><B>{b}</B></Color3>'


place = '<roblox version="4">\n' + "".join([
    item("Workspace", "Workspace", '<bool name="StreamingEnabled">false</bool>', item("Folder", "Map", "", map_items)),
    item("Lighting", "Lighting", '<string name="TimeOfDay">14:00:00</string><float name="Brightness">2</float>'
         '<bool name="GlobalShadows">true</bool>' + color3("Ambient", .4, .4, .45) + color3("OutdoorAmbient", .5, .5, .55)),
    item("ReplicatedStorage", "ReplicatedStorage", "", script("ModuleScript", "Config", "Config.luau")
         + "".join(item("RemoteEvent", n) for n in ("Action", "Notice", "Knock"))),
    item("ServerScriptService", "ServerScriptService", "", script("Script", "EggServer", "EggServer.server.luau")),
    item("StarterPlayer", "StarterPlayer", "", item("StarterPlayerScripts", "StarterPlayerScripts", "",
         script("LocalScript", "EggClient", "EggClient.client.luau"))),
]) + "</roblox>\n"
(HERE / "StealAnEgg.rbxlx").write_text(place)
print(f"Built StealAnEgg.rbxlx: {refs} objects")
