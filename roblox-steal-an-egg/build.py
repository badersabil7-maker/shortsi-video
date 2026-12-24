#!/usr/bin/env python3
"""Builds StealAnEgg.rbxlx (open it in Roblox Studio). Run: python3 build.py"""
import colorsys
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

import dragon

HERE = Path(__file__).parent
NEON, SMOOTH, FABRIC, GLASS = 288, 272, 1312, 1568
WHITE, GOLD, INK = (250, 250, 255), (255, 200, 40), (45, 40, 70)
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


def part(name, size, pos, color, material=SMOOTH, collide=True, cls="Part", transparency=0, extra="", rot=ROT):
    rgb = 0xFF000000 | color[0] << 16 | color[1] << 8 | color[2]
    return item(cls, name, f'''<bool name="Anchored">true</bool>
<bool name="CanCollide">{str(collide).lower()}</bool>{v3("CoordinateFrame", "CFrame", pos, rot)}
<Color3uint8 name="Color3uint8">{rgb}</Color3uint8><token name="Material">{material}</token>
<token name="TopSurface">0</token><token name="BottomSurface">0</token>
<float name="Transparency">{transparency}</float>{v3("Vector3", "size", size)}{extra}''')


def tilt(degrees):  # turned around Z
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    turn = ((c, -s, 0), (s, c, 0), (0, 0, 1))
    return "".join(f"<R{r}{k}>{turn[r][k]:.5f}</R{r}{k}>" for r in range(3) for k in range(3))


def plot(number, cx, cz, color):
    f = -1 if cx > 0 else 1  # which way the front faces (towards the red carpet)
    pale = tuple((c + 2 * 255) // 3 for c in color)
    deep = tuple(c * 3 // 4 for c in color)
    spots = [(cx - f * (4 + 11 * row), cz - 13.5 + 9 * i) for row in range(2) for i in range(4)]
    slots = "".join(part(str(n), (4, 2, 4), (x, 1.5, z), WHITE) for n, (x, z) in enumerate(spots, 1))
    front = cx + f * 21.5
    decor = [part("Tile", (11, .1, 10), (cx - 16.5 + 11 * i, .5, cz - 15 + 10 * k), pale, collide=False)
             for i in range(4) for k in range(4) if (i + k) % 2]
    decor += [part("Ring", (5.2, 1, 5.2), (x, .9, z), color) for x, z in spots]
    decor += [
        part("Trim", (2.4, 1.2, 42), (cx - f * 22, 13.6, cz), WHITE),
        *[part("Trim", (44, 1.2, 2.4), (cx, 13.6, cz + z), WHITE) for z in (-20, 20)],
        *[part("Skirt", (44, 1.6, 2.1), (cx, 1.2, cz + z), deep) for z in (-20, 20)],
        part("Beam", (2.6, 4, 42), (front, 15, cz), color),
        part("Trim", (3, .9, 43), (front, 17.3, cz), WHITE), part("Trim", (3, .7, 43), (front, 12.8, cz), WHITE),
        part("PadFrame", (8.6, .3, 8.6), (cx + f * 12, .5, cz + 10), INK),
        part("PadFrame", (7.6, .3, 7.6), (cx + f * 12, .5, cz - 10), INK),
    ]
    for x in (cx - f * 21.8, front):  # corner towers with golden tops
        for z in (-20, 20):
            decor.append(part("Tower", (3.6, 18, 3.6), (x, 9, cz + z), WHITE))
            decor.append(ball("TowerTop", 3.8, (x, 19.4, cz + z), GOLD))
    for i in range(8):  # striped shop roof over the door
        decor.append(part("Awning", (6, .5, 4.6), (front + f * 3.6, 11.6, cz - 16.1 + 4.6 * i), (color, WHITE)[i % 2],
                          collide=False, rot=tilt(-f * 24)))
    lasers = "".join(part("Laser", (.5, .5, 37), (front, y, cz), (255, 40, 60), NEON, False, transparency=1) for y in range(2, 13, 2))
    return item("Folder", str(number), "", "".join([
        part("Floor", (44, 1, 40), (cx, 0, cz), WHITE),
        part("Back", (1.6, 13, 41), (cx - f * 22, 6.5, cz), color),
        part("SideA", (44, 13, 1.6), (cx, 6.5, cz - 20), color),
        part("SideB", (44, 13, 1.6), (cx, 6.5, cz + 20), color),
        part("Barrier", (.6, 12, 39), (front, 6.5, cz), (255, 60, 80), NEON, False, transparency=1),
        part("CollectPad", (7, .3, 7), (cx + f * 12, .65, cz + 10), (60, 240, 100), NEON),
        part("LockButton", (6, .3, 6), (cx + f * 12, .65, cz - 10), (255, 60, 80), NEON),
        item("Folder", "Slots", "", slots), item("Folder", "Lasers", "", lasers), item("Folder", "Decor", "", "".join(decor)),
    ]))


def ball(name, wide, pos, color, material=SMOOTH):
    return part(name, (wide, wide, wide), pos, color, material, False, extra='<token name="shape">0</token>')


def rainbow(i, n):
    return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(i / n, .78, 1))


# Two arms of bases, north and south, with the dragon in the middle. The first
# bases are the closest ones, so small servers feel close together.
plots = "".join(plot(i + 1, (-70, 70)[i % 2], (90 + 52 * (i // 4)) * (1, -1)[i // 2 % 2], rainbow(i * 7 % BASES, BASES))
                for i in range(BASES))
rocks = "".join(part("Rock", (7, h, 7), (x, h / 2, z), (105, 85, 150)) for x, z, h in [
    (sx * x, sz * z, h) for sx in (-1, 1) for sz in (-1, 1) for x, z, h in ((41, 20, 9), (36, 32, 13), (22, 41, 10))])

W, L = 480, 920  # map size
rng = random.Random(7)


def tree(x, z):
    h, s = rng.uniform(9, 15), rng.uniform(9, 14)
    leaf = rng.choice([(60, 200, 80), (110, 225, 70), (255, 130, 190), (255, 185, 50)])
    return (part("Trunk", (2, h, 2), (x, h / 2, z), (150, 90, 55))
            + ball("Leaves", s, (x, h + s * .25, z), leaf) + ball("Leaves", s * .7, (x + s * .4, h, z + s * .2), leaf))


scenery = []
for side in (-1, 1):
    for z in range(-430, 431, 24):  # woods behind the bases
        scenery.append(tree(side * rng.uniform(115, 150), z + rng.uniform(-8, 8)))
        scenery.append(tree(side * rng.uniform(170, 215), z + rng.uniform(-8, 8)))
    for z in range(-440, 441, 55):  # hills at the edge
        s = rng.uniform(70, 110)
        scenery.append(ball("Hill", s, (side * (W / 2 + 12), -s * .12, z), rng.choice([(70, 200, 85), (110, 220, 80)])))
    scenery.append(part("Pond", (46, .3, 60), (side * 90, .15, 0), (80, 180, 255), GLASS, False))
    scenery.append(part("PondEdge", (52, .2, 66), (side * 90, .1, 0), (235, 215, 160)))
    for z in list(range(66, 390, 54)):
        for zz in (z, -z):  # lamps along the conveyors
            scenery.append(part("LampPost", (.8, 11, .8), (side * 14, 5.5, zz), INK))
            scenery.append(ball("Lamp", 2.6, (side * 14, 12, zz), (255, 235, 160), NEON))
for _ in range(90):  # flowers
    scenery.append(ball("Flower", 1.2, (rng.choice((-1, 1)) * rng.uniform(98, 220), .5, rng.uniform(-440, 440)),
                        rainbow(rng.randrange(8), 8)))
for x in range(-160, 161, 80):  # hills at both ends
    scenery += [ball("Hill", 95, (x, -12, z), (85, 208, 82)) for z in (-L / 2 - 12, L / 2 + 12)]
walls = "".join(part("Edge", size, pos, (255, 255, 255), transparency=1) for size, pos in [
    ((2, 120, L), (-W / 2, 60, 0)), ((2, 120, L), (W / 2, 60, 0)), ((W, 120, 2), (0, 60, -L / 2)), ((W, 120, 2), (0, 60, L / 2))])
map_items = "".join([
    part("Ground", (W + 120, 4, L + 120), (0, -2, 0), (92, 210, 78)),
    item("Folder", "Grass", "", "".join(  # light and dark squares, like a cartoon lawn
        part("Square", (40, .1, 40), (x, 0, z), (112, 226, 90), collide=False)
        for i, x in enumerate(range(-220, 221, 40)) for k, z in enumerate(range(-440, 441, 40)) if (i + k) % 2)),
    item("Folder", "Conveyors", "", "".join(part("Belt", (9, .6, 326), (0, .3, z), (225, 25, 45), FABRIC) for z in (225, -225))),
    *[part("Rail", (1, 1, 326), (x, .5, z), GOLD) for x in (-5, 5) for z in (225, -225)],
    *[part("Path", (12, .2, 326), (x, .1, z), (225, 222, 240)) for x in (-12, 12) for z in (225, -225)],
    *[part("Curb", (1, .6, 326), (x, .3, z), WHITE) for x in (-18.5, 18.5) for z in (225, -225)],
    *[part("Gate", (4, 16, 4), (x, 8, z), (120, 70, 230)) for x in (-8, 8) for z in (-389, -61, 61, 389)],
    *[part("Gate", (22, 4, 5), (0, 17, z), (150, 95, 255), collide=False) for z in (-389, -61, 61, 389)],
    *[ball("GateTop", 4.6, (x, 20.5, z), GOLD) for x in (-9, 9) for z in (-389, -61, 61, 389)],
    part("NestEdge", (96, .3, 96), (0, .15, 0), GOLD),
    part("NestGround", (90, .4, 90), (0, .25, 0), (88, 70, 130)),
    item("Folder", "Nests", "", "".join(part("Nest", (10, 1.6, 10), (x, 1, z), (185, 120, 60))
                                          for x, z in ((-24, 0), (24, 0), (0, 26), (0, -26)))),
    part("Spawn", (12, .4, 12), (56, .2, 0), (245, 245, 255), cls="SpawnLocation",
         extra='<bool name="Neutral">true</bool><int name="Duration">0</int>'),
    rocks, item("Folder", "Scenery", "", "".join(scenery)), walls,
    item("Folder", "Plots", "", plots), item("Folder", "Eggs"), dragon.build(),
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
         '<bool name="GlobalShadows">true</bool>' + color3("Ambient", .5, .5, .55) + color3("OutdoorAmbient", .6, .6, .66),
         # stronger colors and a soft shine
         item("ColorCorrectionEffect", "Colors", '<bool name="Enabled">true</bool><float name="Saturation">0.2</float><float name="Contrast">0.08</float>')
         + item("BloomEffect", "Shine", '<bool name="Enabled">true</bool><float name="Intensity">0.35</float><float name="Size">18</float><float name="Threshold">1.6</float>')),
    item("ReplicatedStorage", "ReplicatedStorage", "", script("ModuleScript", "Config", "Config.luau")
         + script("ModuleScript", "EggLook", "EggLook.luau")
         + "".join(item("RemoteEvent", n) for n in ("Action", "Notice", "Knock", "Battle"))),
    item("ServerScriptService", "ServerScriptService", "", script("Script", "EggServer", "EggServer.server.luau")),
    item("StarterPlayer", "StarterPlayer", "", item("StarterPlayerScripts", "StarterPlayerScripts", "",
         script("LocalScript", "EggClient", "EggClient.client.luau"))),
]) + "</roblox>\n"
(HERE / "StealAnEgg.rbxlx").write_text(place)
print(f"Built StealAnEgg.rbxlx: {refs} objects")
