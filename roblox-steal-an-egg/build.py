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
GRASS, WOOD, PLANKS, MARBLE, ROCK, METAL, COBBLE = 1280, 512, 528, 784, 896, 1088, 880
LYING = "<token name=\"shape\">2</token>"  # a cylinder; stand it up with tilt(90)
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


def shine(amount):
    return f'<float name="Reflectance">{amount}</float>'


NO_SHADOW = '<bool name="CastShadow">false</bool>'


def tilt(degrees):  # turned around Z
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    turn = ((c, -s, 0), (s, c, 0), (0, 0, 1))
    return "".join(f"<R{r}{k}>{turn[r][k]:.5f}</R{r}{k}>" for r in range(3) for k in range(3))


def color3(n, r, g, b):
    return f'<Color3 name="{n}"><R>{r}</R><G>{g}</G><B>{b}</B></Color3>'


def disc(name, wide, high, pos, color, material=SMOOTH, collide=False, extra=""):  # a round, flat piece
    return part(name, (high, wide, wide), pos, color, material, collide, extra=LYING + extra, rot=tilt(90))


def spin(degrees):  # turned around Y
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    turn = ((c, 0, s), (0, 1, 0), (-s, 0, c))
    return "".join(f"<R{r}{k}>{turn[r][k]:.5f}</R{r}{k}>" for r in range(3) for k in range(3))


def lamp(name, wide, pos, color, reach=18):  # a glowing ball that really lights things up
    light = item("PointLight", "Light", f'<float name="Range">{reach}</float><float name="Brightness">1.2</float>'
                 + color3("Color", *(c / 255 for c in color)))
    return ball(name, wide, pos, color, NEON).replace("</Item>", light + "</Item>")


def plot(number, cx, cz, color):
    f = -1 if cx > 0 else 1  # which way the front faces (towards the red carpet)
    pale = tuple((c + 2 * 255) // 3 for c in color)
    deep = tuple(c * 3 // 4 for c in color)
    spots = [(cx - f * (4 + 11 * row), cz - 13.5 + 9 * i) for row in range(2) for i in range(4)]
    slots = "".join(part(str(n), (4, 2, 4), (x, 1.5, z), WHITE) for n, (x, z) in enumerate(spots, 1))
    front = cx + f * 21.5
    decor = [part("Tile", (11, .1, 10), (cx - 16.5 + 11 * i, .5, cz - 15 + 10 * k), pale, collide=False)
             for i in range(4) for k in range(4) if (i + k) % 2]
    decor += [disc("Ring", 6.8, 1, (x, .9, z), GOLD, METAL, extra=shine(.1)) for x, z in spots]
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
            decor.append(disc("Tower", 4.4, 18, (x, 9, cz + z), (246, 240, 232), MARBLE, True))
            decor.append(disc("TowerFoot", 5.6, 1.6, (x, .8, cz + z), deep))
            for y in (6, 12.4):
                decor.append(disc("TowerBand", 4.8, .8, (x, y, cz + z), GOLD, METAL, extra=shine(.15)))
            for step, wide in enumerate((6, 5, 3.8, 2.4, 1.1)):  # a pointed roof
                decor.append(disc("TowerRoof", wide, 1.1, (x, 18.5 + step * 1.05, cz + z), (color, deep)[step % 2]))
            decor.append(ball("TowerTop", 1.3, (x, 24.2, cz + z), GOLD, METAL))
    for z in range(-16, 17, 8):  # battlements
        decor.append(part("Block", (2.4, 1.6, 3.4), (cx - f * 22, 15, cz + z), WHITE, collide=False))
    for x in range(-16, 17, 8):
        for z in (-20, 20):
            decor.append(part("Block", (3.4, 1.6, 2.4), (cx + x, 15, cz + z), WHITE, collide=False))
    for z in (-12, 0, 12):  # shields inside, on the back wall
        decor.append(part("Banner", (.3, 7, 4.6), (cx - f * 21, 8, cz + z), deep, FABRIC, False))
        decor.append(part("BannerEdge", (.36, .7, 4.6), (cx - f * 20.96, 4.8, cz + z), GOLD, FABRIC, False))
        decor.append(ball("BannerEgg", 2.4, (cx - f * 21.6, 8.6, cz + z), WHITE))
    decor.append(ball("Crest", 3, (front + f * .8, 15, cz), GOLD, METAL))
    for z in (-20, 20):  # lanterns and flowers beside the door
        decor.append(lamp("Lantern", 1.7, (front + f * 3, 9, cz + z), (255, 225, 140)))
        decor.append(part("FlowerBox", (2.4, 1.6, 4.4), (front + f * 4.2, .8, cz + z), (150, 95, 60), PLANKS))
        for i in range(3):
            decor.append(ball("Flower", 1.5, (front + f * 4.2, 2.1, cz + z - 1.4 + 1.4 * i), (color, WHITE, GOLD)[i]))
    decor.append(part("Step", (4, .5, 30), (front + f * 3, .25, cz), (236, 226, 214), MARBLE))
    for i in range(8):  # striped shop roof over the door
        decor.append(part("Awning", (6, .5, 4.6), (front + f * 3.6, 11.6, cz - 16.1 + 4.6 * i), (color, WHITE)[i % 2],
                          collide=False, rot=tilt(-f * 24)))
    lasers = "".join(part("Laser", (.5, .5, 37), (front, y, cz), (255, 40, 60), NEON, False, transparency=1) for y in range(2, 13, 2))
    return item("Folder", str(number), "", "".join([
        part("Floor", (44, 1, 40), (cx, 0, cz), WHITE, extra=shine(.04)),
        part("Back", (1.6, 13, 41), (cx - f * 22, 6.5, cz), color),
        part("SideA", (44, 13, 1.6), (cx, 6.5, cz - 20), color),
        part("SideB", (44, 13, 1.6), (cx, 6.5, cz + 20), color),
        part("Barrier", (.6, 12, 39), (front, 6.5, cz), (255, 60, 80), NEON, False, transparency=1),
        part("CollectPad", (7, .3, 7), (cx + f * 12, .65, cz + 10), (60, 240, 100), NEON),
        part("LockButton", (6, .3, 6), (cx + f * 12, .65, cz - 10), (255, 60, 80), NEON),
        item("Folder", "Slots", "", slots), item("Folder", "Lasers", "", lasers), item("Folder", "Decor", "", "".join(decor)),
    ]))


def ball(name, wide, pos, color, material=SMOOTH, extra=""):
    return part(name, (wide, wide, wide), pos, color, material, False, extra='<token name="shape">0</token>' + extra)


def rainbow(i, n):
    return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(i / n, .78, 1))


# Two arms of bases, north and south, with the dragon in the middle. The first
# bases are the closest ones, so small servers feel close together.
plots = "".join(plot(i + 1, (-70, 70)[i % 2], (90 + 52 * (i // 4)) * (1, -1)[i // 2 % 2], rainbow(i * 7 % BASES, BASES))
                for i in range(BASES))
rocks = []
for sx in (-1, 1):
    for sz in (-1, 1):
        for n, (x, z, h) in enumerate(((41, 20, 9), (36, 32, 13), (22, 41, 10))):
            x, z = sx * x, sz * z
            rocks += [part("Rock", (7, h, 7), (x, h / 2, z), (92, 76, 128), ROCK, rot=spin(20 * n + 15 * sx)),
                      part("Rock", (5, h * .6, 5), (x + 3.4 * sx, h * .3, z - 2.6 * sz), (78, 64, 112), ROCK, rot=spin(50)),
                      part("Rock", (4, h * .45, 4), (x - 3 * sx, h * .22, z + 2.4 * sz), (108, 90, 146), ROCK, rot=spin(-25))]
            for k, (dx, high, lean) in enumerate(((0, 6, 0), (1.7, 4, -22), (-1.7, 4.4, 20))):  # glowing crystals
                rocks.append(part("Crystal", (1.3, high, 1.3), (x + dx, h + high * .35, z), ((190, 90, 255), (110, 220, 255), (255, 110, 210))[(n + k) % 3],
                                  NEON, False, transparency=.12, rot=tilt(lean), extra=NO_SHADOW))
rocks = "".join(rocks)

W, L = 480, 920  # map size
rng = random.Random(7)


LEAVES = [((60, 190, 75), (105, 225, 95)), ((95, 205, 60), (155, 240, 95)), ((255, 120, 185), (255, 175, 215)), ((250, 165, 45), (255, 210, 95))]


def tree(x, z):
    h, s = rng.uniform(9, 15), rng.uniform(9, 13)
    if rng.random() < .35:  # a pine
        green = rng.choice([(28, 135, 85), (40, 155, 80)])
        parts = disc("Trunk", 2.2, h * .6, (x, h * .3, z), (125, 78, 50), WOOD, True)
        for i in range(5):
            wide = s * (1.15 - i * .22)
            parts += disc("Pine", wide, 2.4, (x, h * .45 + i * 2.7, z), tuple(min(255, c + 16 * i) for c in green), GRASS)
            parts += disc("Pine", wide * .72, 1.2, (x, h * .45 + i * 2.7 + 1.6, z), tuple(min(255, c + 16 * i + 12) for c in green), GRASS)
        return parts
    dark, light = rng.choice(LEAVES)
    turn = rng.uniform(0, 6.28)
    parts = disc("Trunk", 2.2, h, (x, h / 2, z), (140, 88, 55), WOOD, True) + disc("Root", 3.6, 1, (x, .5, z), (120, 75, 48), WOOD)
    parts += ball("Leaves", s, (x, h + s * .2, z), dark, GRASS)
    for i in range(4):  # puffy sides, lighter on top
        a = turn + i * 1.57
        parts += ball("Leaves", s * .62, (x + math.cos(a) * s * .42, h + s * (.05 + .1 * (i % 2)), z + math.sin(a) * s * .42), dark, GRASS)
    return parts + ball("Leaves", s * .7, (x + s * .08, h + s * .5, z), light, GRASS)


scenery = []
for side in (-1, 1):
    for z in range(-430, 431, 24):  # woods behind the bases
        scenery.append(tree(side * rng.uniform(115, 150), z + rng.uniform(-8, 8)))
        scenery.append(tree(side * rng.uniform(170, 215), z + rng.uniform(-8, 8)))
    for z in range(-440, 441, 55):  # hills at the edge
        s = rng.uniform(70, 110)
        scenery.append(ball("Hill", s, (side * (W / 2 + 12), -s * .12, z), rng.choice([(70, 200, 85), (110, 220, 80)]), GRASS))
    for z in range(-430, 431, 86):  # snowy mountains far away
        s = rng.uniform(170, 260)
        x, y = side * (W / 2 + 130), -s * .2
        scenery.append(ball("Mountain", s, (x, y, z), rng.choice([(120, 135, 190), (105, 120, 180)]), ROCK))
        scenery.append(ball("Snow", s * .62, (x, y + s * .215, z), (245, 250, 255)))
    x = side * 90  # a round pond with stones, lilies and a fountain
    scenery += [disc("PondEdge", 58, .5, (x, .15, 0), (240, 218, 165), 1296), disc("Pond", 51, .5, (x, .3, 0), (45, 165, 255), GLASS, extra=shine(.25)),
                disc("Fountain", 13, 2, (x, 1, 0), (240, 236, 230), MARBLE, True), disc("FountainWater", 11, .4, (x, 2, 0), (120, 215, 255), NEON),
                disc("Fountain", 2.6, 7, (x, 3.5, 0), (240, 236, 230), MARBLE, True), disc("Fountain", 7, .9, (x, 7, 0), (240, 236, 230), MARBLE),
                disc("FountainWater", 6, .3, (x, 7.5, 0), (120, 215, 255), NEON), ball("FountainTop", 2.4, (x, 8.6, 0), GOLD, METAL)]
    for i in range(14):
        a = i * 2 * math.pi / 14
        scenery.append(ball("Stone", rng.uniform(3, 5), (x + 28 * math.cos(a), .4, 28 * math.sin(a)), rng.choice([(150, 155, 170), (175, 178, 190)]), ROCK))
    for i in range(6):
        a, r = i * 1.1, rng.uniform(12, 20)
        scenery.append(disc("Lily", 4, .2, (x + r * math.cos(a), .65, r * math.sin(a)), (50, 175, 80)))
        scenery.append(ball("LilyFlower", 1.3, (x + r * math.cos(a), 1.1, r * math.sin(a)), (255, 150, 205)))
    for z in list(range(66, 390, 54)):
        for zz in (z, -z):  # lamps along the conveyors
            x = side * 14
            scenery += [disc("LampFoot", 2.4, 1, (x, .5, zz), INK, METAL), disc("LampPost", .8, 11, (x, 5.5, zz), INK, METAL, True),
                        disc("LampRing", 2, .5, (x, 10.6, zz), GOLD, METAL), lamp("Lamp", 2.6, (x, 12, zz), (255, 232, 150), 26),
                        disc("LampHat", 2.6, .5, (x, 13.4, zz), INK, METAL)]
    for z in range(80, 385, 27):  # hedges with flowers between the path and the bases
        for zz in (z, -z):
            scenery.append(part("Hedge", (2.4, 2.2, 9), (side * 20.6, 1.1, zz), (50, 165, 75), GRASS))
            for i in (-3, 0, 3):
                scenery.append(ball("Flower", 1, (side * 20.6, 2.4, zz + i), rainbow(rng.randrange(8), 8), extra=NO_SHADOW))
for _ in range(80):  # flowers and grass tufts
    x, z = rng.choice((-1, 1)) * rng.uniform(98, 220), rng.uniform(-440, 440)
    scenery.append(part("Stem", (.3, 1.8, .3), (x, .9, z), (60, 170, 70), collide=False, extra=NO_SHADOW))
    scenery.append(ball("Flower", 1.5, (x, 2, z), rainbow(rng.randrange(8), 8), extra=NO_SHADOW) + ball("FlowerHeart", .8, (x, 2.6, z), GOLD, extra=NO_SHADOW))
for x in range(-160, 161, 80):  # hills and mountains at both ends
    for end in (-1, 1):
        scenery += [ball("Hill", 95, (x, -12, end * (L / 2 + 12)), (85, 208, 82), GRASS),
                    ball("Mountain", 210, (x * 1.3, -45, end * (L / 2 + 140)), (112, 128, 186), ROCK),
                    ball("Snow", 130, (x * 1.3, 0, end * (L / 2 + 140)), (245, 250, 255))]
walls = "".join(part("Edge", size, pos, (255, 255, 255), transparency=1) for size, pos in [
    ((2, 120, L), (-W / 2, 60, 0)), ((2, 120, L), (W / 2, 60, 0)), ((W, 120, 2), (0, 60, -L / 2)), ((W, 120, 2), (0, 60, L / 2))])
NESTS = (-24, 0), (24, 0), (0, 26), (0, -26)
nest_decor = []
for x, z in NESTS:  # a ring of twigs, and glowing cracks in the ground around it
    for i in range(12):
        a = i * 30
        for level, reach in ((.9, 4.8), (1.9, 5.1)):
            r = math.radians(a + level * 12)
            nest_decor.append(part("Twig", (.8, .8, 4.2), (x + reach * math.cos(r), level, z + reach * math.sin(r)),
                                   ((170, 110, 55), (205, 145, 80), (140, 88, 45))[i % 3], WOOD, False, rot=spin(-a - 12 + 14 * (i % 3 - 1))))
    for i in range(6):
        r = math.radians(i * 60 + 20)
        nest_decor.append(part("Crack", (rng.uniform(4, 7), .1, .6), (x + 10 * math.cos(r), .5, z + 10 * math.sin(r)), (255, 110, 40), NEON, False,
                               rot=spin(-i * 60 - 20 + rng.uniform(-25, 25)), extra=NO_SHADOW))
nest_decor = "".join(nest_decor)
map_items = "".join([
    part("Ground", (W + 120, 4, L + 120), (0, -2, 0), (88, 200, 72), GRASS),
    item("Folder", "Grass", "", "".join(  # light and dark squares, like a cartoon lawn
        part("Square", (40, .1, 40), (x, 0, z), (112, 222, 88), GRASS, collide=False)
        for i, x in enumerate(range(-220, 221, 40)) for k, z in enumerate(range(-440, 441, 40)) if (i + k) % 2)),
    item("Folder", "Conveyors", "", "".join(part("Belt", (9, .6, 326), (0, .3, z), (225, 25, 45), FABRIC) for z in (225, -225))),
    *[part("Rail", (1, 1, 326), (x, .5, z), GOLD, METAL, extra=shine(.15)) for x in (-5, 5) for z in (225, -225)],
    *[part("Path", (12, .2, 326), (x, .1, z), (222, 214, 226), COBBLE) for x in (-12, 12) for z in (225, -225)],
    *[part("Curb", (1, .6, 326), (x, .3, z), WHITE) for x in (-18.5, 18.5) for z in (225, -225)],
    *[disc("Gate", 5, 16, (x, 8, z), (120, 70, 230), collide=True) for x in (-8, 8) for z in (-389, -61, 61, 389)],
    *[disc("GateBand", 5.8, 1.2, (x, y, z), GOLD, METAL, extra=shine(.15)) for x in (-8, 8) for y in (.6, 5, 14.6) for z in (-389, -61, 61, 389)],
    *[part("GateSign", (12, 3, 5.6), (0, 17, z), (255, 215, 70), NEON, False) for z in (-389, -61, 61, 389)],
    *[part("Gate", (22, 4, 5), (0, 17, z), (150, 95, 255), collide=False) for z in (-389, -61, 61, 389)],
    *[ball("GateTop", 4.6, (x, 20.5, z), GOLD, METAL) for x in (-9, 9) for z in (-389, -61, 61, 389)],
    part("NestEdge", (96, .3, 96), (0, .15, 0), GOLD, METAL),
    part("NestGround", (90, .4, 90), (0, .25, 0), (80, 64, 118), COBBLE),
    nest_decor,
    item("Folder", "Nests", "", "".join(part("Nest", (7, 1.6, 7), (x, 1, z), (185, 120, 60), WOOD)
                                          for x, z in NESTS)),
    part("Spawn", (12, .4, 12), (56, .2, 0), (245, 245, 255), cls="SpawnLocation",
         extra='<bool name="Neutral">true</bool><int name="Duration">0</int>'),
    rocks, item("Folder", "Scenery", "", "".join(scenery)), walls,
    item("Folder", "Plots", "", plots), item("Folder", "Eggs"), dragon.build(),
])


def script(cls, name, file):
    source = (HERE / "src" / file).read_text()
    assert "]]>" not in source
    return item(cls, name, f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString>')


place = '<roblox version="4">\n' + "".join([
    item("Workspace", "Workspace", '<bool name="StreamingEnabled">false</bool>', item("Folder", "Map", "", map_items)),
    item("Lighting", "Lighting", '<string name="TimeOfDay">14:40:00</string><float name="Brightness">2.6</float><token name="Technology">4</token>'
         '<float name="GeographicLatitude">28</float><float name="ShadowSoftness">0.35</float><bool name="GlobalShadows">true</bool>'
         '<float name="EnvironmentDiffuseScale">0.6</float><float name="EnvironmentSpecularScale">0.8</float><float name="ExposureCompensation">0.1</float>'
         + color3("Ambient", .42, .4, .5) + color3("OutdoorAmbient", .5, .5, .6) + color3("ColorShift_Top", .12, .08, 0),
         # stronger colors, soft glow, sun rays and a light haze far away
         item("ColorCorrectionEffect", "Colors", '<bool name="Enabled">true</bool><float name="Saturation">0.22</float><float name="Contrast">0.12</float>'
              + color3("TintColor", 1, .985, .96))
         + item("BloomEffect", "Shine", '<bool name="Enabled">true</bool><float name="Intensity">0.45</float><float name="Size">24</float><float name="Threshold">1.5</float>')
         + item("SunRaysEffect", "SunRays", '<bool name="Enabled">true</bool><float name="Intensity">0.08</float><float name="Spread">0.7</float>')
         + item("Atmosphere", "Air", '<float name="Density">0.26</float><float name="Offset">0.1</float><float name="Glare">0.2</float><float name="Haze">1.2</float>'
                + color3("Color", .78, .87, 1) + color3("Decay", .55, .68, .95))),
    item("ReplicatedStorage", "ReplicatedStorage", "", script("ModuleScript", "Config", "Config.luau")
         + script("ModuleScript", "EggLook", "EggLook.luau")
         + "".join(item("RemoteEvent", n) for n in ("Action", "Notice", "Knock", "Battle"))),
    item("ServerScriptService", "ServerScriptService", "", script("Script", "EggServer", "EggServer.server.luau")),
    item("StarterPlayer", "StarterPlayer", "", item("StarterPlayerScripts", "StarterPlayerScripts", "",
         script("LocalScript", "EggClient", "EggClient.client.luau"))),
]) + "</roblox>\n"
(HERE / "StealAnEgg.rbxlx").write_text(place)
print(f"Built StealAnEgg.rbxlx: {refs} objects")
