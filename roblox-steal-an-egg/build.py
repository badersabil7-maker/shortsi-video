#!/usr/bin/env python3
"""Builds StealAnEgg.rbxlx (open it in Roblox Studio). Run: python3 build.py"""
import colorsys
import random
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
NEON, SMOOTH, GRASS, WOOD, ROCK, GLASS, COBBLE = 288, 272, 1280, 512, 896, 1568, 880
BASES = 24  # also set the server size to this many players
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


def ball(name, wide, pos, color, material=SMOOTH):
    return part(name, (wide, wide, wide), pos, color, material, False, extra='<token name="shape">0</token>')


def rainbow(i, n):
    return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(i / n, .62, 1))


# Two arms of bases, north and south, with the dragon in the middle. The first
# bases are the closest ones, so small servers feel close together.
plots = "".join(plot(i + 1, (-70, 70)[i % 2], (90 + 52 * (i // 4)) * (1, -1)[i // 2 % 2], rainbow(i * 7 % BASES, BASES))
                for i in range(BASES))
red, dark = (200, 50, 45), (120, 25, 30)


def big(name, size, pos, *rest):  # dragon parts, 1.5 times bigger
    return part(name, tuple(s * 1.5 for s in size), tuple(s * 1.5 for s in pos), *rest)


dragon = "".join([
    big("Body", (6, 5, 10), (0, 4, 0), red, SMOOTH, False),
    big("Head", (4, 4, 5), (0, 7.5, -6.5), red, SMOOTH, False),
    big("Snout", (3, 1.8, 2.5), (0, 6.6, -10), dark, SMOOTH, False),
    big("Tail", (2, 2, 8), (0, 3.5, 9), dark, SMOOTH, False),
    *[big("Eye", (.4, 1, 1), (x, 8.4, -7.8), (255, 230, 60), NEON, False) for x in (-2.1, 2.1)],
    *[big("Horn", (.7, 2.4, .7), (x, 10.2, -5.5), (255, 225, 150), SMOOTH, False) for x in (-1.3, 1.3)],
    *[big("Wing", (8, .5, 6), (x, 6.6, 0), dark, SMOOTH, False) for x in (-7, 7)],
    *[big("Leg", (1.6, 2, 1.6), (x, 1, z), dark, SMOOTH, False) for x in (-2.2, 2.2) for z in (-3.5, 3.5)],
])
rocks = "".join(part("Rock", (7, h, 7), (x, h / 2, z), (95, 90, 100), ROCK) for x, z, h in [
    (sx * x, sz * z, h) for sx in (-1, 1) for sz in (-1, 1) for x, z, h in ((41, 20, 9), (36, 32, 13), (22, 41, 10))])

W, L = 480, 920  # map size
rng = random.Random(7)


def tree(x, z):
    h, s = rng.uniform(9, 15), rng.uniform(9, 14)
    leaf = rng.choice([(70, 165, 75), (95, 190, 80), (255, 150, 190), (250, 180, 70)])
    return (part("Trunk", (2, h, 2), (x, h / 2, z), (120, 80, 50), WOOD)
            + ball("Leaves", s, (x, h + s * .25, z), leaf) + ball("Leaves", s * .7, (x + s * .4, h, z + s * .2), leaf))


scenery = []
for side in (-1, 1):
    for z in range(-430, 431, 24):  # woods behind the bases
        scenery.append(tree(side * rng.uniform(115, 150), z + rng.uniform(-8, 8)))
        scenery.append(tree(side * rng.uniform(170, 215), z + rng.uniform(-8, 8)))
    for z in range(-440, 441, 55):  # hills at the edge
        s = rng.uniform(70, 110)
        scenery.append(ball("Hill", s, (side * (W / 2 + 12), -s * .12, z), rng.choice([(80, 165, 80), (105, 180, 95)]), GRASS))
    scenery.append(part("Pond", (46, .3, 60), (side * 90, .15, 0), (80, 180, 255), GLASS, False))
    scenery.append(part("PondEdge", (52, .2, 66), (side * 90, .1, 0), (235, 215, 160)))
    for z in list(range(66, 390, 54)):
        for zz in (z, -z):  # lamps along the conveyors
            scenery.append(part("LampPost", (.8, 11, .8), (side * 14, 5.5, zz), (60, 60, 75)))
            scenery.append(ball("Lamp", 2.6, (side * 14, 12, zz), (255, 235, 160), NEON))
for _ in range(90):  # flowers
    scenery.append(ball("Flower", 1.2, (rng.choice((-1, 1)) * rng.uniform(98, 220), .5, rng.uniform(-440, 440)),
                        rainbow(rng.randrange(8), 8)))
for x in range(-160, 161, 80):  # hills at both ends
    scenery += [ball("Hill", 95, (x, -12, z), (90, 172, 86), GRASS) for z in (-L / 2 - 12, L / 2 + 12)]
walls = "".join(part("Edge", size, pos, (255, 255, 255), transparency=1) for size, pos in [
    ((2, 120, L), (-W / 2, 60, 0)), ((2, 120, L), (W / 2, 60, 0)), ((W, 120, 2), (0, 60, -L / 2)), ((W, 120, 2), (0, 60, L / 2))])
map_items = "".join([
    part("Ground", (W + 120, 4, L + 120), (0, -2, 0), (95, 185, 85), GRASS),
    item("Folder", "Conveyors", "", "".join(part("Belt", (9, .6, 326), (0, .3, z), (50, 50, 60)) for z in (225, -225))),
    *[part("Rail", (.8, 1, 326), (x, .5, z), (255, 205, 40), NEON) for x in (-5, 5) for z in (225, -225)],
    *[part("Path", (10, .2, 326), (x, .1, z), (205, 195, 180), COBBLE) for x in (-14, 14) for z in (225, -225)],
    *[part("Gate", (14, 12, 3), (0, 6, z), (75, 70, 110), collide=False) for z in (-389, -61, 61, 389)],
    part("NestGround", (90, .4, 90), (0, .2, 0), (120, 95, 80), ROCK),
    item("Folder", "Nests", "", "".join(part("Nest", (10, 1.6, 10), (x, 1, z), (150, 105, 60), WOOD)
                                          for x, z in ((-24, 0), (24, 0), (0, 26), (0, -26)))),
    part("Spawn", (12, .4, 12), (56, .2, 0), (245, 245, 255), cls="SpawnLocation",
         extra='<bool name="Neutral">true</bool><int name="Duration">0</int>'),
    rocks, item("Folder", "Scenery", "", "".join(scenery)), walls,
    item("Folder", "Plots", "", plots), item("Folder", "Eggs"), item("Model", "Dragon", "", dragon),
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
         + script("ModuleScript", "EggLook", "EggLook.luau")
         + "".join(item("RemoteEvent", n) for n in ("Action", "Notice", "Knock", "Battle"))),
    item("ServerScriptService", "ServerScriptService", "", script("Script", "EggServer", "EggServer.server.luau")),
    item("StarterPlayer", "StarterPlayer", "", item("StarterPlayerScripts", "StarterPlayerScripts", "",
         script("LocalScript", "EggClient", "EggClient.client.luau"))),
]) + "</roblox>\n"
(HERE / "StealAnEgg.rbxlx").write_text(place)
print(f"Built StealAnEgg.rbxlx: {refs} objects")
