#!/usr/bin/env python3
"""Builds LavaLeap.rbxlx (open it in Roblox Studio). Run: python3 build.py"""
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
NEON, SMOOTH, CRACKED_LAVA = 288, 272, 804
LAVA, COIN, GREY, GREEN = (255, 80, 20), (255, 205, 40), (150, 150, 165), (80, 230, 120)
RAINBOW = [(255, 107, 107), (255, 159, 67), (254, 211, 48), (38, 222, 129), (43, 203, 186),
           (69, 170, 242), (75, 123, 236), (165, 94, 234), (240, 98, 180), (245, 245, 255)]
MAX_GAP, MAX_RISE = 7, 3.5  # comfortable for a default 16-speed character

refs = 0
folders = defaultdict(list)


def item(cls, name, props="", children=""):
    global refs
    refs += 1
    return (f'<Item class="{cls}" referent="R{refs}"><Properties><string name="Name">{escape(name)}'
            f'</string>{props}</Properties>{children}</Item>\n')


def v3(tag, name, v, extra=""):
    return f'<{tag} name="{name}"><X>{v[0]}</X><Y>{v[1]}</Y><Z>{v[2]}</Z>{extra}</{tag}>'


ROT = "".join(f"<R{r}{c}>{int(r == c)}</R{r}{c}>" for r in range(3) for c in range(3))


def part(name, size, pos, color, material=SMOOTH, collide=True, cls="Part", shape=1, extra=""):
    rgb = 0xFF000000 | color[0] << 16 | color[1] << 8 | color[2]
    return item(cls, name, f'''<bool name="Anchored">true</bool>
<bool name="CanCollide">{str(collide).lower()}</bool>{v3("CoordinateFrame", "CFrame", pos, ROT)}
<Color3uint8 name="Color3uint8">{rgb}</Color3uint8><token name="Material">{material}</token>
<token name="TopSurface">0</token><token name="BottomSurface">0</token>
<token name="shape">{shape}</token>{v3("Vector3", "size", size)}{extra}''')


class Course:
    """Lays platforms one after another towards -Z and checks every jump."""
    x, z, top, width, stage = 0, 0, 0, 0, 0

    def plat(self, gap, w, d, x=0, rise=0, folder="Platforms", name="Platform", color=None, coin=False, **kw):
        side = max(0, abs(x - self.x) - (w + self.width) / 2)
        reach = (gap ** 2 + side ** 2) ** 0.5
        assert reach <= MAX_GAP and rise <= MAX_RISE, f"stage {self.stage + 1}: gap {reach}, rise {rise}"
        self.top += rise
        center = self.z - gap - d / 2
        folders[folder].append(part(name, (w, 1, d), (x, self.top - .5, center),
                                    color or RAINBOW[self.stage], **kw))
        self.x, self.z, self.width = x, self.z - gap - d, w
        if coin:
            self.coin(x, center)
        return center

    def coin(self, x, z):
        folders["Coins"].append(part("Coin", (.4, 2.4, 2.4), (x, self.top + 2.5, z), COIN, NEON, False, shape=2))

    def lava(self, w, d, x, z):
        folders["Lava"].append(part("Lava", (w, .6, d), (x, self.top + .3, z), LAVA, NEON))

    def checkpoint(self):
        self.stage += 1
        self.plat(5, 14, 12, folder="Checkpoints", name=str(self.stage), color=GREY, material=NEON)

    def spinner(self, gap, size):
        z = self.plat(gap, size, size)
        folders["Decor"].append(part("Post", (2, 4, 2), (0, self.top + 2, z), (60, 50, 80)))
        folders["Spinners"].append(part("Spinner", (size - 4, 1, 1), (0, self.top + 1.4, z), LAVA, NEON))
        self.coin(size / 2 - 3, z)
        self.coin(3 - size / 2, z)


c = Course()
c.plat(0, 24, 24, folder="Root", name="Start", color=GREEN, cls="SpawnLocation",
       extra='<bool name="Neutral">true</bool><int name="Duration">0</int>')
start_z = -12
# 1: easy jumps
for i in range(5):
    c.plat(4, 8, 8, coin=i % 2 == 1)
c.checkpoint()
# 2: hop over lava strips
z = c.plat(4, 12, 50)
for i in range(4):
    c.lava(12, 2, 0, z + 18 - i * 12)
c.coin(0, z)
c.coin(0, z - 12)
c.checkpoint()
# 3: zig-zag beams
for i in range(6):
    c.plat(3, 3, 12, x=(-3, 3)[i % 2], coin=i % 3 == 2)
c.checkpoint()
# 4: climb
for i in range(8):
    c.plat(3, 7, 6, x=(0, 5, 0, -5)[i % 4], rise=3, coin=i in (3, 7))
c.checkpoint()
# 5: moving platforms
for i in range(4):
    c.plat(4, 9, 9, folder="Moving", name="Mover", coin=False)
    if i == 1:
        c.plat(4, 8, 8, coin=True)
c.checkpoint()
# 6: vanishing tiles
for i in range(8):
    c.plat(3, 7, 7, x=(0, 4, 0, -4)[i % 4], folder="Vanishing", name="Tile", coin=i in (2, 5))
c.checkpoint()
# 7: spinner arena
c.spinner(4, 36)
c.checkpoint()
# 8: tiny pillars
for i in range(8):
    c.plat(4, 3.5, 3.5, x=(0, 3, 0, -3)[i % 4], rise=(1, -1)[i % 2], coin=i in (3, 6))
c.checkpoint()
# 9: movers, then dodge lava side to side
for i in range(2):
    c.plat(4, 8, 8, folder="Moving", name="Mover")
z = c.plat(4, 16, 50)
for i in range(4):
    c.lava(9, 6, (-3.5, 3.5)[i % 2], z + 18 - i * 12)
c.coin(5, z + 18)
c.coin(-5, z - 6)
c.checkpoint()
# 10: everything together
for i in range(4):
    c.plat(4, 6, 6, rise=2, folder="Vanishing", name="Tile", coin=i == 2)
c.spinner(4, 30)
c.plat(4, 8, 8, folder="Moving", name="Mover")
for i in range(3):
    c.plat(5, 4, 4, rise=2, coin=i == 1)
c.stage = 9
end = c.plat(5, 30, 30, folder="Root", name="Finish", color=COIN, material=NEON)
for x in (-14, 14):
    folders["Decor"].append(part("Pillar", (2, 16, 2), (x, c.top + 8, end - 14), RAINBOW[7]))
folders["Decor"].append(part("Arch", (30, 2, 2), (0, c.top + 17, end - 14), RAINBOW[8]))
# lava sea under the whole course (a part can be at most 2048 studs long)
assert -c.z < 1700
folders["Lava"].append(part("LavaSea", (600, 4, 2000), (0, -25, c.z / 2), LAVA, CRACKED_LAVA))


def script(cls, name, file):
    source = (HERE / "src" / file).read_text()
    assert "]]>" not in source
    return item(cls, name, f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString>')


root = "".join(folders.pop("Root"))
map_items = root + "".join(item("Folder", n, "", "".join(p)) for n, p in folders.items())
color3 = lambda n, r, g, b: f'<Color3 name="{n}"><R>{r}</R><G>{g}</G><B>{b}</B></Color3>'
place = '<roblox version="4">\n' + "".join([
    item("Workspace", "Workspace", '<bool name="StreamingEnabled">false</bool>', item("Folder", "Map", "", map_items)),
    item("Lighting", "Lighting", '<string name="TimeOfDay">17:20:00</string><float name="Brightness">2</float>'
         '<bool name="GlobalShadows">true</bool>' + color3("Ambient", .35, .28, .35) + color3("OutdoorAmbient", .55, .45, .5)),
    item("ReplicatedStorage", "ReplicatedStorage", "", item("RemoteEvent", "Action") + item("RemoteEvent", "CoinEvent")),
    item("ServerScriptService", "ServerScriptService", "", script("Script", "ObbyServer", "ObbyServer.server.luau")),
    item("StarterPlayer", "StarterPlayer", "", item("StarterPlayerScripts", "StarterPlayerScripts", "",
         script("LocalScript", "ObbyClient", "ObbyClient.client.luau"))),
]) + "</roblox>\n"
(HERE / "LavaLeap.rbxlx").write_text(place)
print(f"Built LavaLeap.rbxlx: {refs} objects, {-c.z:.0f} studs long, {len(folders['Coins'])} coins")
