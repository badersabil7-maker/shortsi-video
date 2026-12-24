"""The big dragon in the middle of the map. It faces -Z.

Groups of parts hang on joints (Motor6D). Only the invisible Body is anchored
and moved by the server; EggClient turns the joints to flap, walk and sleep.
"""
import math

SMOOTH, NEON = 272, 288
RED, DARK, BELLY = (220, 38, 50), (140, 18, 42), (255, 208, 125)
GOLD, ORANGE, SAIL = (255, 200, 60), (255, 125, 35), (255, 165, 50)
WHITE, BLACK, GLOW = (255, 248, 230), (25, 10, 20), (255, 235, 70)
EYE3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))

add = lambda a, b: tuple(x + y for x, y in zip(a, b))
sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
mul = lambda a, k: tuple(x * k for x in a)
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
length = lambda a: math.sqrt(dot(a, a))
unit = lambda a: mul(a, 1 / length(a))
mid = lambda a, b: mul(add(a, b), .5)


def along(d):
    """Axes (right, up, back) with the part's Z pointing along d."""
    back = unit(d)
    right = unit(cross((0, 1, 0) if abs(back[1]) < .99 else (0, 0, 1), back))
    return right, cross(back, right), back


class Group:
    def __init__(self, name, pivot, parent=None):
        self.name, self.pivot, self.parts, self.groups = name, pivot, [], []
        if parent:
            parent.groups.append(self)

    def add(self, name, shape, size, pos, color, axes=EYE3, material=SMOOTH):
        self.parts.append((name, shape, tuple(max(s, .05) for s in size), pos, axes, color, material))

    def egg(self, size, pos, color, axes=EYE3, material=SMOOTH, name="Skin"):  # stretched ball
        self.add(name, "ball", size, pos, color, axes, material)

    def limb(self, a, b, thick, color, name="Skin"):  # rounded, thin at both ends
        self.egg((thick, thick, length(sub(b, a)) * 1.2), mid(a, b), color, along(sub(b, a)), name=name)

    def spike(self, base, tip, wide, color, material=SMOOTH):
        """A four-sided point made of two wedges back to back."""
        up = unit(sub(tip, base))
        side = unit(cross(up, (1, 0, 0) if abs(up[0]) < .9 else (0, 0, 1)))
        for k in (-1, 1):
            foot = add(base, mul(side, k * wide / 2))
            self.triangle(tip, base, foot, wide * .28, color, material, "Spike")

    def triangle(self, a, b, c, thick, color, material=SMOOTH, name="Sail"):
        ab, ac, bc = length(sub(b, a)), length(sub(c, a)), length(sub(c, b))
        if ab >= ac and ab >= bc:
            a, c = c, a
        elif ac >= bc and ac >= ab:
            a, b = b, a
        back = unit(sub(c, b))
        right = unit(cross(sub(c, a), sub(b, a)))
        up = unit(cross(back, right))
        if dot(sub(a, b), up) < 0:
            right, up = mul(right, -1), mul(up, -1)
        high = abs(dot(sub(a, b), up))
        for p, s in ((b, 1), (c, -1)):
            deep = abs(dot(sub(a, p), back))
            if deep > .06:
                self.add(name, "wedge", (thick, high, deep), mid(a, p), color, (mul(right, s), up, mul(back, s)), material)


def model():
    body = Group("Body", (0, 8, 0))
    torso = Group("Torso", (0, 8, 0), body)
    torso.egg((10.5, 9.6, 18), (0, 8.2, 0), RED)
    torso.egg((10.8, 10.6, 10), (0, 9, -4.6), RED)
    for i, (y, z, w) in enumerate([(10.4, -9.2, 5.6), (8.2, -9.2, 7), (6.1, -8, 7.6), (4.7, -5.6, 7.6), (4.0, -2.6, 7.4), (3.9, .6, 6.8), (4.2, 3.8, 5.6)]):
        torso.egg((w, 2.6 if i < 3 else 1.7, 2 if i < 3 else 3.8), (0, y, z), BELLY)
    for z, y, h in ((-5.5, 13.7, 3), (-1.8, 13.2, 3.4), (1.9, 12.6, 3), (5.2, 11.4, 2.5)):
        torso.spike((0, y - .4, z), (0, y + h, z + 1.8), 2.8, GOLD)
    for s in (-1, 1):  # darker scales on the sides
        for x, y, z in ((4.7, 10.6, -5.6), (4.9, 9.4, -2.4), (4.7, 10.6, .4), (4.5, 8.7, 2.6)):
            torso.egg((.9, 1.9, 2.3), (s * x, y, z), DARK)

    for s, side in ((-1, "L"), (1, "R")):
        leg = Group("Front" + side, (s * 4.4, 7.4, -5), body)
        leg.limb((s * 4.5, 8.4, -4.4), (s * 5.4, 3.6, -5.4), 4.2, RED)
        leg.limb((s * 5.4, 4.6, -5.6), (s * 5.5, .9, -6.2), 3, RED)
        back = Group("Back" + side, (s * 4.4, 7, 5), body)
        back.egg((4.8, 8, 7), (s * 4.9, 5.8, 5), RED)
        back.limb((s * 5.6, 3.8, 6.6), (s * 5.6, .9, 4.8), 3, RED)
        for limb, z in ((leg, -6.8), (back, 4)):
            limb.egg((4, 2, 5), (s * 5.5, 1, z), DARK)
            for x in (-1.2, 0, 1.2):
                limb.spike((s * 5.5 + x, .9, z - 1.8), (s * 5.5 + x, .3, z - 3.7), .95, WHITE)

    neck = Group("Neck", (0, 11, -7), torso)
    neck.limb((0, 9.4, -5.6), (0, 14.8, -10.6), 6.6, RED)
    neck.limb((0, 9.8, -8), (0, 14, -11.9), 4.6, BELLY)
    neck.spike((0, 14.2, -7.4), (0, 16.4, -4.4), 2.4, GOLD)
    neck2 = Group("Neck2", (0, 14.4, -10.2), neck)
    neck2.limb((0, 13, -9.4), (0, 19.6, -12.4), 5.6, RED)
    neck2.limb((0, 13.2, -11), (0, 18, -13.6), 3.8, BELLY)
    neck2.spike((0, 17.4, -9.1), (0, 19.2, -6.2), 2.2, GOLD)

    head = Group("Head", (0, 19, -12.4), neck2)
    head.egg((7.6, 6.4, 7.6), (0, 20.6, -13.6), RED)
    head.egg((5.6, 3.7, 8), (0, 20, -18), RED)
    head.egg((3.4, 1.2, 5), (0, 21.6, -18), DARK)
    head.egg((4.4, 1.3, 6.4), (0, 18.6, -17.8), BLACK)
    head.spike((0, 21.8, -20.4), (0, 23.4, -19.6), 1.3, GOLD)
    head.spike((0, 23.2, -12.6), (0, 26, -10.2), 2.2, GOLD)
    for s in (-1, 1):
        head.egg((1.5, 1.3, 1.5), (s * 1.3, 21.1, -21.1), DARK)
        head.egg((.6, .6, .5), (s * 1.4, 21.2, -21.8), BLACK)
        head.egg((1.6, 2.6, 2.6), (s * 2.9, 21.6, -15.8), GLOW, material=NEON, name="Eye")
        head.egg((.6, 2, .8), (s * 3.45, 21.6, -16.5), BLACK, name="Pupil")
        head.egg((2.1, 3, 3), (s * 2.95, 21.6, -15.8), DARK, name="Lid")
        head.limb((s * 1.4, 22.2, -18.2), (s * 4, 23.7, -14), 1.5, DARK)  # angry brow
        horn = [(s * 2.2, 22.8, -12.4), (s * 3.6, 25.2, -10), (s * 4.6, 26.6, -6.8), (s * 4.7, 28.6, -4)]
        for k, (a, b) in enumerate(zip(horn, horn[1:])):  # each piece starts inside the last one
            head.limb(sub(a, mul(sub(b, a), .35)), b, 2.1 - k * .55, (GOLD, GOLD, WHITE)[k])
        for y, z, l in ((20.6, -12, 4.2), (18.8, -12.2, 3.4)):  # cheek fins
            head.spike((s * 3.2, y, z), (s * (3 + l * .75), y + .7, z + l), 1.8, ORANGE)
        for z, l in ((-20.6, 1.5), (-19.3, 1), (-17.9, 1.2), (-16.4, .9)):
            x = 1.3 if z < -20.5 else 2
            head.spike((s * x, 18.9, z), (s * x, 18.9 - l, z), .75, WHITE)
    jaw = Group("Jaw", (0, 18.4, -14.2), head)
    jaw.egg((4.8, 1.9, 7.6), (0, 17.6, -17.2), RED)
    jaw.egg((3.8, 1.2, 6.4), (0, 17, -17), BELLY)
    jaw.egg((2, .6, 5.4), (0, 18.4, -17.2), (255, 90, 110))
    jaw.egg((.5, .5, .5), (0, 18.8, -20), ORANGE, name="Mouth")
    for s in (-1, 1):
        for z in (-20, -18.6):
            jaw.spike((s * 1.5, 18, z), (s * 1.5, 19, z), .65, WHITE)

    parent, at = torso, (0, 7.8, 7)
    for i, (end, thick) in enumerate([((0, 6.2, 12), 6.6), ((0, 4.6, 17), 5), ((0, 3.4, 22), 3.8), ((0, 3, 27), 2.7), ((0, 3.4, 31), 1.8)], 1):
        tail = Group(f"Tail{i}", at, parent)
        start = sub(at, mul(unit(sub(end, at)), 1.4))
        tail.limb(start, end, thick, RED)
        top = add(mid(at, end), (0, thick * .42, 0))
        if i < 5:
            tail.spike(top, add(top, (0, 2.6 - i * .3, 1.6)), 2.3 - i * .25, GOLD)
        else:  # glowing arrow tip
            tail.triangle((0, 4.4, 37), (-2.9, 3.5, 31.6), (0, 3.4, 30.2), .7, ORANGE, NEON)
            tail.triangle((0, 4.4, 37), (2.9, 3.5, 31.6), (0, 3.4, 30.2), .7, ORANGE, NEON)
        parent, at = tail, end

    for s, side in ((-1, "L"), (1, "R")):
        p = lambda x, y, z: (s * x, y, z)
        shoulder, wrist = p(3.4, 12.4, -3), p(12.5, 18.6, -4)
        third, hip, dip = p(13, 15.6, 11), p(3.2, 11, 8), p(8.4, 13.4, 7.4)
        wing = Group("Wing" + side, shoulder, torso)
        wing.limb(shoulder, wrist, 2.2, RED)
        wing.triangle(shoulder, wrist, dip, .3, ORANGE)
        wing.triangle(wrist, third, dip, .3, ORANGE)
        wing.triangle(shoulder, dip, hip, .3, ORANGE)
        wing.limb(wrist, third, .9, DARK)
        tip = Group("Tip" + side, wrist, wing)
        first, second = p(33, 22, 1), p(27, 17.6, 12)
        dip1, dip2 = p(26, 18.8, 5.6), p(19.4, 16.6, 8.4)
        for a, b, color in ((first, dip1, SAIL), (dip1, second, SAIL), (second, dip2, SAIL), (dip2, third, ORANGE)):
            tip.triangle(wrist, a, b, .3, color)
        tip.limb(wrist, first, 1.5, RED)
        tip.limb(wrist, second, 1, DARK)
        tip.egg((2.4, 2.4, 2.4), wrist, RED)
        tip.spike(wrist, p(13.6, 21.6, -6.4), 1.3, WHITE)
    return body


def build():
    count = [0]

    def xml(cls, name, props, children=""):
        count[0] += 1
        return (f'<Item class="{cls}" referent="D{count[0]}"><Properties><string name="Name">{name}</string>'
                f'{props}</Properties>{children}</Item>\n')

    def frame(tag, pos, axes=EYE3):
        turn = "".join(f"<R{r}{c}>{axes[c][r]:.5f}</R{r}{c}>" for r in range(3) for c in range(3))
        return (f'<CoordinateFrame name="{tag}"><X>{pos[0]:.4f}</X><Y>{pos[1]:.4f}</Y><Z>{pos[2]:.4f}</Z>{turn}</CoordinateFrame>')

    def block(cls, name, size, pos, axes, color, material, ghost, anchored, children=""):
        rgb = 0xFF000000 | color[0] << 16 | color[1] << 8 | color[2]
        flags = "".join(f'<bool name="{k}">{str(v).lower()}</bool>' for k, v in (
            ("Anchored", anchored), ("CanCollide", False), ("CanTouch", False), ("CanQuery", False),
            ("Massless", not anchored), ("CastShadow", not ghost)))
        out = xml(cls, name, f'{flags}{frame("CFrame", pos, axes)}<Color3uint8 name="Color3uint8">{rgb}</Color3uint8>'
                  f'<token name="Material">{material}</token><token name="TopSurface">0</token><token name="BottomSurface">0</token>'
                  f'<float name="Transparency">{int(ghost)}</float>'
                  f'<Vector3 name="size"><X>{size[0]:.4f}</X><Y>{size[1]:.4f}</Y><Z>{size[2]:.4f}</Z></Vector3>', children)
        return out, f"D{count[0]}"

    def joint(cls, name, a, b, offset, axes=EYE3):
        return xml(cls, name, f'{frame("C0", offset, axes)}{frame("C1", (0, 0, 0))}<Ref name="Part0">{a}</Ref><Ref name="Part1">{b}</Ref>')

    def group(g, parent=None, parent_at=None):
        root = parent is None
        out, me = block("Part", "Body" if root else "Joint", (9, 8, 16) if root else (.4, .4, .4), g.pivot, EYE3, RED, SMOOTH, True, root)
        if not root:
            out += joint("Motor6D", g.name, parent, me, sub(g.pivot, parent_at))
        for name, shape, size, pos, axes, color, material in g.parts:
            ball = xml("SpecialMesh", "Mesh", '<token name="MeshType">3</token>') if shape == "ball" else ""
            made, ref = block("WedgePart" if shape == "wedge" else "Part", name, size, pos, axes, color, material, name == "Lid", False, ball)
            out += made + joint("Weld", "Weld", me, ref, sub(pos, g.pivot), axes)
        for each in g.groups:
            out += group(each, me, g.pivot)
        return out

    out = group(model())
    return xml("Model", "Dragon", "", out)
