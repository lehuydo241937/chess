"""Eldritch Pact: a brood that grows over everything, and what it has made of its hosts.
Half swarm, half cult: carapace, sinew and egg sacs, and idols that look back."""
import kit
from hero import *

kit.THEME = "eldritch"
M, A, G, B, S, F, E = "EldMain", "EldAccent", "EldGlow", "Bone", "EldDeep", "EldFlesh", "Eye"
SOFT = "bony"


# --- Growths

def grow(k, name, pts, radii, mat=M, parent="root", tip=B, cups=F, bones=4, much=9, seg=16, out=None):
    """A tentacle along a line: ringed skin, suckers underneath, a hooked tip. It is a chain of
    bones that writhes `much` degrees."""
    pts, radii = curve([Vector(p) for p in pts], radii, 6)
    n = len(pts)
    k.chain(name, [pts[round(i * (n - 1) / bones)] for i in range(bones)], parent)
    k.acts.setdefault("writhe", {})[name] = much
    if out is not None:
        k.acts.setdefault("reach", {})[name] = out
    with k.on(name), k.kind("spike", pts[0], True):
        ringed = [r * (1 + .07 * math.sin(i * 1.9)) for i, r in enumerate(radii)]
        k.tube(pts, ringed, mat, seg)
        for i in range(3, n - 2, 2):  # ridges on the back, suckers below
            d = (pts[i + 1] - pts[i - 1]).normalized()
            side = d.cross(Vector((0, 0, 1)))
            side = side.normalized() if side.length > .1 else Vector((1, 0, 0))
            down = d.cross(side)
            down = down if down.z < 0 else -down
            if cups and radii[i] > .022:
                for s in (1, -1):
                    k.ball(radii[i] * .40, pts[i] + down * radii[i] * .72 + side * s * radii[i] * .45, cups, s=(1, 1, .8))
            if radii[i] > .03:
                k.ball(radii[i] * .42, pts[i] - down * radii[i] * .82, S if mat != S else M, s=(1, 1, .8))
        if tip:
            d = (pts[-1] - pts[-3]).normalized()
            k.tube([pts[-2], pts[-1] + d * .03, pts[-1] + d * .09 + Vector((0, 0, .02))], [radii[-1] * 1.3, radii[-1], .003], tip, 10)


def tentacle(k, name, a, out, z, ln, r=.09, mat=M, curl=1.0, parent="root", much=9):
    """A tentacle that lies on the ground, leaving a point at angle a, and curls up."""
    c, s = math.cos(a), math.sin(a)
    pts, rad = [], []
    for i in range(7):
        t = i / 6
        d = out + ln * (t if t < .75 else .75 + (t - .75) * .35)
        wind = .13 * ln / .45 * math.sin(t * 5 + a * 3)
        pts.append((c * d - s * wind, s * d + c * wind, z + r * .7 - r * .35 * t + .34 * curl * max(0, t - .35) ** 1.6 * 1.6 + r * 1.2 * (1 - t) ** 3))
        rad.append(r * (1 - t * .84))
    grow(k, name, pts, rad, mat, parent, much=much, out=a)


def roots(k, z, rad, n, ln=.42, r=.10, start=.3, parent="root", tag="t"):
    for i in range(n):
        tentacle(k, "%s%d" % (tag, i), math.tau * i / n + start, rad, z, ln * (1 + .25 * (i % 3 - 1)), r * (1 - .15 * (i % 2)), (M, S, A)[i % 3], 1.0 + .3 * (i % 2), parent)


def creep(k, z, rad, wide=None, long=None, seed=1):
    """Living matter over the ground: veins, blisters, small spines."""
    dice = random.Random(seed)
    inside = lambda x, y, m: (math.hypot(x, y) < rad - m) if wide is None else (abs(x) < wide - m and abs(y) < long - m and abs(x) + abs(y) < wide + long - .3 - m)
    n = 11 if wide is None else round(9 * (wide + long))
    with k.kind("base", join=True):
        for i in range(n):
            a = math.tau * i / n + dice.uniform(-.2, .2)
            x, y = (0, 0) if wide is None else (dice.uniform(-.7, .7) * wide, dice.uniform(-.7, .7) * long)
            pts = [(x, y, z)]
            for _ in range(5):
                a += dice.uniform(-.6, .6)
                x, y = x + math.cos(a) * .15, y + math.sin(a) * .15
                if not inside(x, y, .04):
                    break
                pts.append((x, y, z))
            if len(pts) > 2:
                k.tube(pts, [.034 * (1 - .13 * j) for j in range(len(pts))], F if i % 2 else M, 10)
        for _ in range(n * 2):
            x, y = (dice.uniform(-1, 1) * (rad if wide is None else wide), dice.uniform(-1, 1) * (rad if wide is None else long))
            if inside(x, y, .07):
                r = dice.uniform(.018, .055)
                k.ball(r, (x, y, z), dice.choice((F, M, A)), s=(1, 1, .7))
                if r > .042:
                    k.ball(r * .5, (x, y, z + r * .55), G)


@part_of("sac")
def eye(k, loc, r, face=(0, -1, 0), lid=M):
    """An eyeball with a slit pupil between two swollen lids."""
    with k.facing(loc, face), k.whole():
        k.ball(r, (0, 0, 0), E)
        with k.fine():
            k.ball(r * .60, (0, -r * .52, 0), G, s=(1, .92, 1))
            k.ball(r * .60, (0, -r * .66, 0), "Dark", s=(.20, .84, .72))
        if lid:
            for up in (1, -1):
                k.tube([(math.cos(a) * r * 1.10, -r * .52 * math.sin(a) - .05 * r, up * math.sin(a) * r * .72) for a in (math.pi * i / 8 for i in range(9))], [r * q for q in (.18, .28, .34, .38, .40, .38, .34, .28, .18)], lid, 14)
            k.ball(r * 1.12, (0, r * .30, 0), lid)


def sac(k, loc, r, wrap=F, parent=None, s=(1, 1, 1.22), veins=5):
    """A glowing egg in a cup of flesh, with veins over it. It has a bone of its own to throb."""
    x, y, z = loc
    name = "sac%d" % sum(b.startswith("sac") for b in k.bones)
    k.bone(name, (x, y, z - r * .8), parent or k.held_by[-1] if (parent or k.held_by[-1]) in k.bones else k.chains[parent or k.held_by[-1]][-1])
    k.acts.setdefault("pulse", []).append(name)
    with k.on(name), k.kind("sac", (x, y, z - r), True):
        k.ball(r, (x, y, z), G, s=s)
        for i in range(veins):
            a = math.tau * i / veins + x * 9
            k.tube([(x + math.cos(a + q * .5) * r * 1.0 * math.cos(q * 1.25 - .9) * s[0], y + math.sin(a + q * .5) * r * 1.0 * math.cos(q * 1.25 - .9) * s[1], z + r * s[2] * math.sin(q * 1.25 - .9)) for q in (0, .5, 1, 1.5, 1.85)], [r * .20, r * .15, r * .11, r * .08, r * .02], wrap, 10)
        k.lathe([(r * .5, -r * 1.25), (r * 1.02, -r * .95), (r * 1.12, -r * .55), (r * 1.02, -r * .32), (r * .8, -r * .4)], wrap, (x, y, z), seg=20)


def eggs(k, places, wrap=F):
    """[(x, y, z of the ground, radius)]"""
    for x, y, z, r in places:
        sac(k, (x, y, z + r * 1.0), r, wrap, "root")


@part_of("spike")
def rib(k, pts, r=.10, mat=B, tip=.12):
    """A curved bone, knobbly at its root."""
    n = len(pts) - 1
    k.tube(pts, [r * (1.15 if i == 0 else 1 - (1 - tip) * (i / n) ** 1.3) for i in range(n + 1)], mat, 16)


@part_of("spike")
def spike(k, p, way, ln, r, mat=B, bend=(0, 0, 0)):
    """A thorn with a swollen root."""
    p, way = Vector(p), Vector(way).normalized()
    k.tube([p - way * r * .6, p + way * ln * .30 + Vector(bend) * .2, p + way * ln * .68 + Vector(bend) * .6, p + way * ln + Vector(bend)], [r * 1.12, r * .82, r * .42, .003], mat, 12)


@part_of("spike")
def carapace(k, rows, mat=S, edge=B, thick=.06, ridge=True, around=False):
    """A chitin plate through a grid of points, with a swollen edge and a keel."""
    with k.whole():
        k.drape(rows, mat, thick)
        if edge:
            path = [row[0] for row in rows] + rows[-1][1:-1] + [row[-1] for row in rows[::-1]] if around else rows[-1]
            k.tube([Vector(p) for p in path], thick * .50, edge, 10)
        if ridge:
            m = len(rows[0]) // 2
            k.tube([row[m] for row in rows], [thick * (.95 - .10 * i) for i in range(len(rows))], mat, 10)


def shell(k, a, dist, z, w, h, tilt=14, mat=S, edge=B):
    """Curved plate standing in a circle at angle a."""
    c, s = math.cos(a), math.sin(a)
    rows = []
    for i in range(8):
        t = i / 7
        out = dist + math.sin(math.radians(tilt)) * h * t - .22 * h * t * t
        half = w * (1 - .15 * t - .60 * t ** 3)
        rows.append([(c * (out - .10 * q * q) - s * half * q, s * (out - .10 * q * q) + c * half * q, z + h * t) for q in (j / 4 - 1 for j in range(9))])
    carapace(k, rows, mat, edge, around=True)


@part_of("head", True)
def maw(k, r, rows=2, teeth=12, lips=F):
    """A round mouth that opens towards +z, full of teeth that point inwards."""
    k.torus(r * 1.02, r * .20, (0, 0, 0), lips, s=(1, 1, .9))
    k.torus(r * .90, r * .12, (0, 0, -r * .20), A)
    k.lathe([(r * .92, -r * .55), (r * .98, -r * .20), (r * .80, -r * .10), (r * .55, -r * .42), (r * .2, -r * .5)], lips, seg=30)
    k.lathe([(r * .62, -r * .46), (r * .60, -r * .30), (r * .3, -r * .34), (.01, -r * .36)], G, seg=24)
    for row in range(rows):
        for i in range(teeth):
            a = math.tau * (i + .5 * row) / teeth
            c, s = math.cos(a), math.sin(a)
            q = r * (1.0 - .16 * row)
            hh = r * (.62 - .18 * row)
            k.tube([(c * q, s * q, -r * .1), (c * q * 1.02, s * q * 1.02, hh * .5), (c * q * .72, s * q * .72, hh)], [r * .115, r * .080, .003], B, 10)


def horse_skull(k, s=1.0, mat=B, bone="head", eyes=True):
    """Skull of a horse looking along -Y, origin where it meets the neck. Needs the bones
    mhead and mjaw."""
    with k.on("mhead"), k.kind("head", join=True), k.at(s=s), k.fine():
        k.ball(.155, (0, .02, .06), mat, s=(.92, 1.08, .90))
        k.tube([(0, .0, .08), (0, -.18, .08), (0, -.38, .02), (0, -.60, -.075), (0, -.70, -.125)], [.120, .108, .082, .066, .046], mat, 20)
        for sx in (1, -1):
            k.tube([(sx * .10, .04, .10), (sx * .135, -.10, .115), (sx * .105, -.22, .095), (sx * .062, -.42, .01)], [.034, .038, .030, .018], mat, 12)  # brow
            k.tube([(sx * .11, .06, -.01), (sx * .150, -.10, .0), (sx * .105, -.28, -.02), (sx * .060, -.50, -.10)], [.030, .032, .034, .020], mat, 12)  # cheekbone
            k.tube([(sx * .085, .08, .15), (sx * .15, .20, .30), (sx * .13, .22, .46), (sx * .05, .12, .60)], [.045, .036, .024, .003], mat, 14)  # horns
            for i in range(5):
                k.torus(.040 - i * .0045, .008, (sx * (.105 + .012 * i), .115 + i * .026, .19 + i * .040), mat, (-32, sx * 18, 0))
            k.tube([(sx * .042, -.40, -.065), (sx * .036, -.68, -.155)], [.030, .024], mat, 10)
            for i in range(6):  # molars, then the long front teeth
                k.box((.020, .034, .045), (sx * (.046 - .001 * i), -.36 - i * .045, -.098 - i * .013), "Paper", (16, 0, 0), .006)
            k.tube([(sx * .014, -.70, -.16), (sx * .013, -.735, -.235)], [.013, .006], "Paper", 8)
        with k.cut(SOFT):
            for sx in (1, -1):
                k.ball(.052, (sx * .135, -.115, .055), "Dark", s=(1, 1.1, .85))
                k.tube([(sx * .075, -.26, .05), (sx * .058, -.42, -.035)], [.018, .008], "Dark", 10)
                k.ball(.030, (sx * .024, -.70, -.095), "Dark", s=(.8, 1.4, 1))
    if eyes:
        with k.on("mhead"), k.kind("sac"), k.at(s=s):
            for sx in (1, -1):
                k.ball(.030, (sx * .112, -.115, .055), G)
    with k.on("mjaw"), k.kind("head", join=True), k.at(s=s), k.fine():
        for sx in (1, -1):
            k.tube([(sx * .105, .03, .0), (sx * .108, .0, -.12), (sx * .085, -.16, -.185), (sx * .046, -.42, -.225), (sx * .020, -.64, -.245)], [.030, .048, .036, .026, .022], mat, 12)
            for i in range(6):
                k.box((.018, .032, .040), (sx * (.056 - .004 * i), -.30 - i * .046, -.180 - i * .010), "Paper", (6, 0, 0), .006)
            k.tube([(sx * .013, -.63, -.24), (sx * .012, -.70, -.20)], [.013, .006], "Paper", 8)


def skull(k, s=1.0, mat=B, eyes=True, head="head", jaw="jaw", horns=0):
    """Human-like skull looking along -Y, origin under the chin line. Its jaw hangs on a bone."""
    if jaw and jaw not in k.bones:
        with k.at(s=s):
            k.bone(jaw, (0, -.02, .055), head)
    with k.on(head), k.kind("head", join=True), k.at(s=s):
        with k.fine():
            k.ball(.180, (0, .010, .195), mat, s=(.86, 1.04, .90))
            k.ball(.115, (0, -.085, .175), mat, s=(1.06, .80, .90))
            for sx in (1, -1):
                k.tube([(sx * .016, -.182, .190), (sx * .060, -.192, .218), (sx * .122, -.142, .210), (sx * .146, -.075, .185)], [.020, .026, .024, .018], mat, 12)  # brow
                k.tube([(sx * .060, -.165, .085), (sx * .100, -.150, .100), (sx * .142, -.075, .110), (sx * .150, .01, .120)], [.024, .028, .020, .018], mat, 12)  # cheek
                k.tube([(sx * .025, -.180, .100), (sx * .040, -.172, .055)], [.022, .026], mat, 10)
                if horns:
                    k.tube([(sx * .11, -.03, .29), (sx * .20, .02, .38), (sx * .25, -.02, .50), (sx * .20, -.10, .60)], [v * horns for v in (.045, .038, .026, .003)], mat, 12)
            k.tube([(-.055, -.150, .050), (0, -.188, .048), (.055, -.150, .050)], [.026, .030, .026], mat, 12)
            for i in range(8):
                a = math.radians(-154 + i * 18.4)
                k.box((.0175, .020, .036), (math.cos(a) * .064, -.128 + math.sin(a) * .066, .018), "Paper", (0, 0, math.degrees(a) + 90), .005)
            with k.cut(SOFT):
                for sx in (1, -1):
                    k.ball(.044, (sx * .066, -.196, .158), "Dark", s=(1.05, 1.15, .92))
                    k.ball(.050, (sx * .155, -.05, .160), "Dark", s=(.5, 1, 1))
                k.lathe([(.026, -.02), (.018, .02), (.003, .050)], "Dark", (0, -.196, .100), seg=12)
        if eyes:
            for sx in (1, -1):
                k.ball(.024, (sx * .066, -.166, .158), G)
    if jaw:
        with k.on(jaw), k.kind("head", join=True), k.at(s=s), k.fine():
            for sx in (1, -1):
                k.tube([(sx * .116, -.010, .090), (sx * .114, -.030, .010), (sx * .092, -.095, -.034), (sx * .045, -.158, -.048), (0, -.176, -.050)], [.020, .030, .034, .036, .038], mat, 14)
                k.tube([(sx * .100, -.060, .000), (sx * .066, -.125, -.030), (0, -.172, -.034)], [.016, .024, .024], mat, 12)
            k.ball(.036, (0, -.186, -.062), mat, s=(1.3, .8, .9))
            for i in range(7):
                a = math.radians(-148 + i * 19.4)
                k.box((.016, .018, .032), (math.cos(a) * .058, -.118 + math.sin(a) * .062, -.022), "Paper", (0, 0, math.degrees(a) + 90), .005)


def hide(k, p, w=.34, h=.56, tilt=-8, parent="root", name="hide", pole=True, mat="Team"):
    """A torn skin in the side's colour hangs from a bone; keeps ownership obvious."""
    x, y, z = p
    t = math.tan(math.radians(tilt))
    n = sum(c.startswith(name) for c in k.chains)
    name = "%s%d" % (name, n)
    k.chain(name, [(x, y, z), (x, y + t * h * .5, z - h * .5)], parent)
    rows = []
    for i in range(12):
        q = i / 11
        half = w / 2 * (1 - .18 * q)
        row = []
        for j in range(19):
            u = j / 9 - 1
            torn = (.10 * math.sin(u * 9 + 1) + .07 * math.sin(u * 21) - .12 * abs(u)) * h * q ** 3
            row.append((x + half * u, y + t * h * q + .035 * math.cos(u * 6 + q * 2) * (.3 + q) - .02, z - h * q + torn))
        rows.append(row)
    with k.kind("cloth", p, True), k.on(name):
        k.drape(rows, mat, .024)
    if pole:
        with k.on(parent), k.kind("spike"):
            k.tube([(x - w * .66, y - .01, z + .02), (x - w * .3, y - .012, z + .008), (x + w * .3, y - .012, z + .014), (x + w * .66, y - .01, z + .03)], [.030, .020, .020, .030], B, 12)
            for u in (-.7, 0, .7):
                k.torus(.026, .008, (x + w * .5 * u, y - .012, z + .010), "Leather", (0, 90, 0))


# --- Hosts: hunched, long-armed, skin split over bone

HUNCH = {"archer": dict(lean=20, step=.12, spread=.23, crouch=.35, twist=0), "fighter": dict(lean=30, step=.20, spread=.27, crouch=.55, twist=8), "supporter": dict(lean=12, step=.05, spread=.22, crouch=.2, twist=0), "tanker": dict(lean=14, step=.05, spread=.22, crouch=.2, twist=0)}
GIRTH = {"pawn": (.94, 1.02), "bishop": (.98, 1.16), "queen": (1.0, 1.22), "king": (1.12, 1.24)}


def limb(k, a, b, r0, r1, mat=M, sinew=F):
    """Upper or lower half of a limb: swollen muscle under tight skin, with cords showing."""
    a, b = Vector(a), Vector(b)
    k.tube([a, a.lerp(b, .28), a.lerp(b, .66), b], [r0, r0 * 1.14, r1 * 1.02, r1], mat, 20)
    with k.along(a, b) as ln:
        for q in (40, 160, 280):
            c, s = math.cos(math.radians(q)), math.sin(math.radians(q))
            k.tube([(c * r0 * .8, s * r0 * .8, ln * .05), (c * r0 * 1.12, s * r0 * 1.12, ln * .34), (c * r1 * .9, s * r1 * .9, ln * .85)], [r0 * .20, r0 * .24, r0 * .10], sinew, 10)


def arm(k, b, i, hand, hint=None, rod=None, mat=M, s=1.0, claws=B, open_=True, spur=True):
    """A long arm down to clawed fingers."""
    w = b.w * s
    sh, el, ha = arm_joints(k, b, i, hand, hint)
    with k.on("arm%d" % i), k.kind("arm", sh, True):
        k.ball(.125 * w, sh, F)
        limb(k, sh, el, .092 * w, .062 * w, mat)
    with k.on("fore%d" % i), k.kind("arm", el, True):
        k.ball(.070 * w, el, B)
        limb(k, el, ha, .074 * w, .046 * w, mat)
        if spur:
            d = (el - ha).normalized()
            spike(k, el, d + Vector((0, .4, .2)), .24 * w, .048 * w)
            spike(k, el.lerp(ha, .4) + Vector((0, .03, .03)), d + Vector((0, .5, .8)), .13 * w, .030 * w)
    with k.on("hand%d" % i), k.kind("arm", ha, True):
        with k.fine():
            fist(k, ha, el, mat, rod, 1.42 * w, claws, open_)
            d = (el - ha).normalized()
            k.tube([ha + d * .02 * w, ha + d * .075 * w, ha + d * .12 * w], [.052 * w, .060 * w, .046 * w], F, 16)


def crouched(k, b):
    """Legs that bend the wrong way: thigh forward, a high heel, long toes with claws."""
    w = b.w
    for i, sx in SIDES:
        foot, hip = b.feet[i], b.hips[i]
        heel = foot + Vector((sx * .02, .15, .24)) * w
        knee = ik(hip, heel, .30 * b.h * .92, (sx * .55, -1, .1))
        k.bone("leg%d" % i, hip, "hips")
        k.bone("shin%d" % i, knee, "leg%d" % i)
        k.bone("foot%d" % i, heel, "shin%d" % i)
        with k.on("leg%d" % i), k.kind("legs", hip, True):
            limb(k, hip, knee, .125 * w, .085 * w)
        with k.on("shin%d" % i), k.kind("legs", knee, True):
            k.ball(.092 * w, knee + Vector((0, -.02, 0)), S)
            spike(k, knee + Vector((0, -.05, .02)), (sx * .2, -1, .5), .17 * w, .045 * w)
            limb(k, knee, heel, .084 * w, .052 * w)
        with k.on("foot%d" % i), k.kind("legs", heel, True):
            spike(k, heel, (0, 1, .5), .15 * w, .036 * w)
            k.tube([heel, foot + Vector((0, .05, .13)) * w, foot + Vector((0, -.04, .06)) * w], [.054 * w, .050 * w, .070 * w], S, 16)
            for q in (-1, 0, 1):
                root = foot + Vector((q * .05, -.06, .055)) * w
                toe = foot + Vector((q * .105, -.19 + abs(q) * .03, .040)) * w
                k.tube([root, root.lerp(toe, .5) + Vector((0, 0, .028)) * w, toe], [.040 * w, .036 * w, .028 * w], S, 12)
                k.tube([toe, toe + Vector((q * .02, -.05, .012)) * w, toe + Vector((q * .03, -.105, -.030)) * w], [.026 * w, .018 * w, .003], B, 10)


def robe(k, b, z, mat=S, r0=.50, tails=7, trim_=None):
    """A torn robe with things moving under its hem."""
    w = b.w
    top = b.hip.z + .07 * b.h
    k.chain("robe", [(0, b.hip.y, top), (0, .05, z + (top - z) * .5)], "hips")
    k.acts["body"] = "gown"
    n, m = 16, 96
    rows = []
    for i in range(n):
        t = i / (n - 1)
        row = []
        for j in range(m):
            a = math.radians(-268 + 356 * j / (m - 1))
            fold = 1 + (.02 + .10 * t) * math.cos(a * 11 + 1.2 * math.sin(a * 2)) + .04 * t * math.sin(a * 5)
            r = (.19 + (r0 - .19) * t ** .85) * w * fold
            torn = (.055 * math.sin(a * 13) + .045 * math.sin(a * 29 + 1)) * t ** 4
            row.append((math.cos(a) * r, b.hip.y * (1 - t) + .03 + math.sin(a) * r * .94, top + (z + .07 - top) * t + torn))
        rows.append(row)
    with k.kind("cloth", b.hip, True), k.on("robe"):
        k.drape(rows, mat, .026)
    for i in range(tails):
        a = math.tau * i / tails + .4
        tentacle(k, "t%d" % i, a, r0 * .74 * w, z, .26 * w, .060, (M, A)[i % 2], .7, much=14)


def cage(k, b, n=4, glow=True):
    """Ribs through the skin of the chest, and light between them."""
    w, h = b.w, b.h
    with k.on("chest"):
        for i in range(n):
            c = b.chest + b.up * (i - n * .42) * .088 * h
            wide = 1 + .10 * math.sin(i * 1.3)
            for sx in (1, -1):
                rib(k, [c + Vector((sx * .015, -.225 * w, -.01)), c + Vector((sx * .14 * wide * w, -.235 * w, .0)), c + Vector((sx * .262 * wide * w, -.10 * w, .035)), c + Vector((sx * .235 * w, .10 * w, .075))], .034 * w, tip=.5)
        with k.kind("spike"):
            k.tube([b.chest + b.up * q * h + Vector((0, -.232 * w, 0)) for q in (-.14, -.02, .10, .17)], [.022 * w, .032 * w, .036 * w, .028 * w], B, 14)
        if glow:
            with k.kind("sac"):
                k.ball(.165 * w, b.chest + Vector((0, -.065 * w, .0)), G, s=(1.18, .92, 1.35))


def spines(k, b, n=7, s=1.0, mat=B):
    """Vertebrae that have grown into thorns."""
    for i in range(n):
        t = i / (n - 1)
        p = b.hip.lerp(b.neck, .05 + t * .95)
        back = (.12 + .12 * math.sin(t * 2.9)) * b.w
        p = p + Vector((0, back, .02))
        with k.on("chest" if t > .22 else "hips"):
            spike(k, p, (0, 1, .55 + .4 * t), (.15 + .17 * math.sin(t * 2.7)) * b.w * s, .050 * b.w, "Team" if i % 2 and mat == B else mat, (0, .02, .05))
            with k.kind("spike"):
                k.ball(.055 * b.w, p - Vector((0, .02, 0)), B, s=(1.4, 1, .8))


def ghoul(k, z, base, role, robed=None, **more):
    """Hunched body, spine and head. The arms come later."""
    w, h = GIRTH[base]
    b = Body(k, z, w, h, **{**HUNCH[role], **more})
    robed = (base in ("bishop", "queen") or (base == "king" and role == "archer")) if robed is None else robed
    if robed:
        robe(k, b, z)
    else:
        crouched(k, b)
    with k.on("hips"), k.kind("body", join=True):
        k.ball(.165 * w, b.hip, M, s=(1.12, .95, .9))
    with k.on("chest"), k.kind("body", b.waist, True):
        k.tube([b.hip, b.waist, b.chest - b.up * .06 * h, b.chest + b.up * .06 * h, b.neck], [.15 * w, .128 * w, .205 * w, .235 * w, .125 * w], M, 24)
        for sx in (1, -1):  # shoulder blades and cords of the neck
            k.ball(.13 * w, b.chest + Vector((sx * .15 * w, .10 * w, .06 * h)), M, s=(1, .8, 1.2))
            k.tube([b.chest + Vector((sx * .15 * w, -.05 * w, .10 * h)), b.neck + Vector((sx * .06, -.03, .02))], [.045 * w, .034 * w], F, 12)
            k.tube([b.waist + Vector((sx * .05, -.115 * w, -.06)), b.waist + Vector((sx * .06, -.13 * w, .05)), b.chest + Vector((sx * .05, -.19 * w, -.13 * h))], [.030 * w, .038 * w, .030 * w], F, 12)
    if role != "tanker":
        cage(k, b)
    spines(k, b)
    n = b.neck + b.up * .03 * h
    s = w * (1.22 if base != "pawn" else 1.16)
    with k.on("head"), k.kind("body"):
        k.tube([b.neck, n + Vector((0, -.05 * w, .04)), n + Vector((0, -.07 * w, .10))], [.10 * w, .085 * w, .075 * w], M, 18)
    with k.at((n.x, n.y - .10 * w, n.z + .03), rx=8, s=s):
        skull(k, horns=.8 if base in ("pawn", "king") else 0)
        with k.on("head"), k.at((0, .015, .345)):
            crest(k, base, "Team", .86, B)
    return b


def back_sacs(k, b, s=1.0):
    with k.on("chest"):
        for x, y, zz, r in ((.17, .27, .10, .125), (-.18, .25, .02, .145), (.03, .33, -.12, .135), (.01, .29, .24, .10)):
            p = b.chest + Vector((x, y, zz)) * b.w
            sac(k, p, r * s * b.w, A, "chest")


def edge_of(back, drop):
    """The thin side of a blade: it hangs from the back and runs out towards both ends."""
    pts = curve([Vector(p) for p in back], [1] * len(back), 4)[0]
    n = len(pts) - 1
    return [[p + drop(i / n) * t * min(1, 6 * i / n, 2.2 * (1 - i / n)) for i, p in enumerate(pts)] for t in (0, .3, .6, 1)]


@part_of("spike")
def scythe(k, p, s=1.0, rx=0, rz=0, joint=None):
    """A blade of bone as long as the arm that carries it: thick back, thin edge."""
    with k.kind("weapon", joint or p, True), k.at(p, rx, 0, rz, s):
        spine_ = [Vector(q) for q in ((0, .08, .06), (0, -.10, .20), (0, -.34, .17), (0, -.52, -.04), (0, -.60, -.34), (0, -.58, -.70))]
        k.tube(spine_, [.070, .066, .056, .046, .034, .004], B, 14)
        k.drape(edge_of(spine_, lambda t: Vector((0, .05 - .02 * t, -.17 + .10 * t))), B, .030)
        for i in range(4):
            spike(k, spine_[1].lerp(spine_[3], i / 3.2) + Vector((0, 0, .04)), (0, -.2, 1), .10, .022)
        k.ball(.085, (0, .04, .08), F)


def host(k, base, role):
    rad = {"pawn": .70, "bishop": .72, "queen": .76, "king": .80}[base]
    z = plinth(k, rad)
    creep(k, z, rad * .80, seed=len(base) * 3 + len(role))
    b = ghoul(k, z, base, role)
    w = b.w
    {("pawn", "archer"): spitter, ("bishop", "archer"): prophet, ("queen", "archer"): mistress, ("king", "archer"): weeping,
     ("pawn", "fighter"): plague, ("bishop", "fighter"): reaper, ("king", "fighter"): hollow}[base, role](k, b, z, w)


def spitter(k, b, z, w):
    """Spore Spitter: a tail that arches over the head and spits."""
    k.acts.update(attack="claws", skill="scream")
    k.acts["attack keys"] = [(.18, {"chest": (16, 0, 0), "hips@": (0, .04, -.07), "tail": (28, 0, 0), "head": (-16, 0, 0)}, "out"), (.34, {"chest": (22, 0, 0), "hips@": (0, -.04, -.10), "tail": (-34, 0, 0), "head": (-22, 0, 0)}, "in"), (.46, {"tail": (-6, 0, 0), "chest": (10, 0, 0)}, "out")]
    back_sacs(k, b, .85)
    for i, sx in SIDES:
        arm(k, b, i, b.hand(i, .05, -.34, -.26))
    t = b.hip + Vector((0, .08, .05))
    pts = [t, t + Vector((0, .36, .06)), t + Vector((0, .58, .44)), t + Vector((0, .44, .98)), t + Vector((0, .10, 1.24)), t + Vector((0, -.14, 1.20))]
    grow(k, "tail", pts, [.125, .125, .105, .085, .070, .066], A, "hips", None, much=5, bones=5)
    e = pts[-1]
    with k.on("tail"):
        with k.at(e, rx=100):
            maw(k, .125, 1, 9)
        for q in range(6):
            a = math.tau * q / 6
            spike(k, e + Vector((math.cos(a) * .10, .08, math.sin(a) * .10)), (math.cos(a), .5, math.sin(a)), .16, .026)


def plague(k, b, z, w):
    """Plague Ghoul: both arms end in blades."""
    k.acts.update(attack="claws", skill="scream")
    for i, sx in SIDES:
        e = b.hand(i, .26, -.20, .12 if i == 0 else -.04)
        sh, el, ha = arm_joints(k, b, i, e, (sx, .5, .4))
        with k.on("arm%d" % i), k.kind("arm", sh, True):
            k.ball(.13 * w, sh, F)
            limb(k, sh, el, .095 * w, .070 * w)
        with k.on("fore%d" % i), k.kind("arm", el, True):
            k.ball(.085 * w, el, S)
            limb(k, el, ha, .080 * w, .065 * w)
        with k.on("hand%d" % i):
            scythe(k, ha, 1.02 * w, -8, sx * -10)
    with k.on("chest"):
        for x, y, zz, r in ((.19, .22, .12, .10), (-.20, .20, .06, .12)):
            sac(k, b.chest + Vector((x, y, zz)) * w, r * w, A, "chest")


def prophet(k, b, z, w):
    """Blight Prophet: a staff of bone with a censer of spores."""
    k.acts.update(attack="thrust", skill="raise")
    r, l = b.hand(0, .18, -.36, -.06), b.hand(1, .04, -.46, .04)
    arm(k, b, 0, r, None, (0, 0, 1), open_=False)
    arm(k, b, 1, l)
    k.chain("censer", [r + Vector((-.14, -.36, .94)), r + Vector((-.14, -.36, .74))], "hand0")
    with k.on("hand0"), k.kind("weapon", r, True):
        k.tube([r - Vector((.01, 0, .82)), r - Vector((-.02, 0, .40)), r, r + Vector((.02, 0, .60)), r + Vector((-.02, -.06, .94)), r + Vector((-.14, -.36, 1.0))], [.026, .034, .036, .034, .030, .012], B, 14)
        for q in (-.55, -.25, .22, .45, .66):
            k.ball(.046, r + Vector((.01, 0, q)), B, s=(1, 1, .6))
        k.tube([r + Vector((.02, .02, .60)), r + Vector((.12, .10, .82)), r + Vector((.05, .16, 1.06))], [.034, .026, .003], B, 12)
        for q in range(4):
            k.torus(.043, .009, r + Vector((0, 0, .08 + q * .02)), "Leather", (10 * (q % 2), 0, 0))
    c = r + Vector((-.14, -.36, .62))
    with k.on("censer"), k.kind("weapon", r, True):
        for q in range(6):
            k.torus(.022, .007, c + Vector((0, 0, .36 - q * .032)), "Steel", (90, 90 * (q % 2), 0))
        k.ball(.115, c, G)
        for q in range(6):
            a = math.tau * q / 6
            k.tube([c + Vector((0, 0, .175)), c + Vector((math.cos(a) * .125, math.sin(a) * .125, .06)), c + Vector((math.cos(a) * .115, math.sin(a) * .115, -.07)), c + Vector((0, 0, -.19))], [.020, .018, .016, .010], B, 10)
        k.torus(.128, .014, c, B)
    with k.on("hand1"), k.kind("sac"):
        k.ball(.085, l + Vector((0, -.13, .15)), G)
    hide(k, b.waist + Vector((0, -.25 * w, .0)), .26, .50, -10, "hips")


def reaper(k, b, z, w):
    """Cult Reaper: a scythe taller than himself."""
    k.acts.update(attack="reap", skill="whirl", grip=1)
    r, l = b.hand(0, .08, -.42, -.06), b.hand(1, .0, -.32, -.34)
    d = (r - l).normalized()
    arm(k, b, 0, r, None, d, open_=False)
    arm(k, b, 1, l, None, d, open_=False)
    tip = r + d * .72
    with k.on("hand0"), k.kind("weapon", r, True):
        k.tube([l - d * .52, l - d * .2, l, r, r + d * .4, tip + d * .06], [.024, .034, .032, .034, .032, .036], "Wood", 14)
        for q in (.18, .5, .82):
            for j in range(4):
                k.torus(.040, .009, l.lerp(r, q) + d * j * .020, "Leather")
        k.ball(.050, l - d * .54, B, s=(1, 1, 1.3))
        blade = [tip + Vector(v) for v in ((.14, .05, .0), (-.10, -.08, .17), (-.38, -.22, .20), (-.68, -.34, .04), (-.88, -.42, -.24), (-.94, -.44, -.44))]
        k.tube(blade, [.060, .058, .050, .040, .026, .003], B, 14)
        k.drape(edge_of(blade, lambda t: Vector((.05 * (1 - t), .02, -.18 + .09 * t))), B, .024)
        for i in range(4):
            spike(k, blade[1].lerp(blade[3], i / 3), (0, 0, 1), .10, .024)
        k.ball(.070, tip, F)
        with k.kind("sac"):
            k.ball(.046, tip + Vector((0, -.065, .02)), G)
    cape(k, b, S, wide=.22, flare=.38, low=.10, back=.34, folds=4)
    hide(k, b.waist + Vector((0, -.25 * w, .0)), .26, .50, -10, "hips")


def mushroom(k, name, x, y, z, hh, r, cap=A):
    k.chain(name, [(x * .82, y * .82, z), (x * .92, y * .92, z + hh * .5)], "root")
    k.acts.setdefault("writhe", {})[name] = 4
    with k.on(name), k.kind("spike", (x * .8, y * .8, z), True):
        k.tube([(x * .82, y * .82, z - .02), (x * .86, y * .86, z + hh * .4), (x, y, z + hh)], [r * .36, r * .22, r * .26], B, 18)
        k.lathe([(r * .30, -.01), (r * .86, -.030), (r * 1.02, r * .02), (r * .98, r * .30), (r * .70, r * .58), (r * .34, r * .74), (.01, r * .78)], cap, (x, y, z + hh), seg=36)
        for i in range(16):  # gills
            a = math.tau * i / 16
            k.box((r * .60, .014, r * .11), (x + math.cos(a) * r * .60, y + math.sin(a) * r * .60, z + hh - r * .03), F, (0, 0, math.degrees(a)), .003)
        k.torus(r * .34, r * .06, (x * .97, y * .97, z + hh * .72), B)
        dice = random.Random(name)
        for i in range(9):
            a, q = dice.uniform(0, 6.28), dice.uniform(.15, .85)
            k.ball(r * dice.uniform(.07, .13), (x + math.cos(a) * r * q * .95, y + math.sin(a) * r * q * .95, z + hh + r * (.76 - .62 * q * q)), G, s=(1, 1, .6))


def mistress(k, b, z, w):
    """Mistress of Spores: mushrooms for a train."""
    k.acts.update(attack="shove", skill="scream")
    for i, sx in SIDES:
        p = b.hand(i, .28, -.30, .16)
        arm(k, b, i, p, (sx * .6, .2, -1))
        with k.on("hand%d" % i), k.kind("sac"):
            k.ball(.085, p + Vector((0, -.08, .20)), G)
            for q in range(5):
                a = math.tau * q / 5
                k.ball(.020, p + Vector((math.cos(a) * .14, -.08 + math.sin(a) * .14, .20 + .05 * math.sin(a * 2))), G)
    for i, (x, y, hh, r, cap) in enumerate(((.46, .38, .60, .24, A), (-.46, .34, .78, .28, F), (.06, .60, .50, .22, A), (.56, -.08, .30, .16, F), (-.57, -.12, .26, .15, A), (-.18, .62, .28, .13, F))):
        mushroom(k, "cap%d" % i, x, y, z, hh, r, cap)
    back_sacs(k, b, .70)
    hide(k, b.waist + Vector((0, -.25 * w, .0)), .30, .56, -10, "hips")


def weeping(k, b, z, w):
    """The Weeping King: light runs from his eyes, and what he wept hangs behind him."""
    k.acts.update(attack="claws", skill="scream")
    for i, sx in SIDES:
        arm(k, b, i, b.hand(i, .22, -.36, -.10))
        with k.on("head"), k.kind("sac"):
            n = b.neck
            k.tube([n + Vector((sx * .088, -.36, .235)) * 1.0, n + Vector((sx * .095, -.375, .12)), n + Vector((sx * .090, -.37, .02))], [.018, .022, .006], G, 10)
    for i in range(5):
        a = math.pi * (i + .5) / 5
        c = b.neck + Vector((math.cos(a) * .70, .34, .06 + math.sin(a) * .56))
        root = b.chest + Vector((math.cos(a) * .10, .20, .04))
        name = "t%d" % (20 + i)
        grow(k, name, [root, root.lerp(c, .4) + Vector((0, .16, .04)), root.lerp(c, .8) + Vector((0, .10, .02)), c - Vector((0, 0, .08))], [.060, .046, .034, .030], A, "chest", None, None, 3, 7)
        with k.on(name):
            sac(k, c, .115, F, k.chains[name][-1])
    cape(k, b, "Team", back=.30, low=.05, wide=.24)


def hollow(k, b, z, w):
    """The Hollow King: nothing inside but light, and hands to tear it out of others."""
    k.acts.update(attack="claws", skill="scream")
    for i, sx in SIDES:
        arm(k, b, i, b.hand(i, .34, -.42, -.08), (sx, .2, .1), None, S, 1.42)
        with k.on("arm%d" % i):
            p = b.sh[i]
            for q in range(3):
                spike(k, p + Vector((sx * (.02 + .05 * q), .08 - .08 * q, .08)), (sx * (.3 + .3 * q), .1, 1), .30 - .05 * q, .050)
    cape(k, b, "Team", back=.36, low=.05)


# --- Rooted structures

def core(k, pts):
    """The stem that sways."""
    k.chain("body", pts, "root")
    k.acts.update(body="rooted")
    k.acts.setdefault("writhe", {})["body"] = 2.2


def pod(k):
    """Spawning Pod: a flower of flesh with a throat full of teeth."""
    z = plinth(k, .74)
    creep(k, z, .60)
    core(k, [(0, 0, z), (0, 0, z + .42), (0, 0, z + .86)])
    k.acts.update(attack="lash", skill="erupt")
    roots(k, z, .30, 7, .36, .085)
    with k.on("body"):
        with k.kind("body", join=True):
            k.lathe([(.42, z), (.46, z + .14), (.36, z + .36), (.41, z + .62), (.42, z + .82), (.30, z + 1.02)], M, seg=36)
            for i in range(9):  # cords up the stem
                a = math.tau * i / 9
                c, s = math.cos(a), math.sin(a)
                k.tube([(c * .47, s * .47, z + .02), (c * .40, s * .40, z + .34), (c * .43, s * .43, z + .70), (c * .33, s * .33, z + 1.0)], [.062, .040, .046, .030], F if i % 3 == 0 else S, 12)
        for i in range(6):
            a = math.tau * i / 6 + .26
            c, s = math.cos(a), math.sin(a)
            name = "petal%d" % i
            k.chain(name, [(c * .32, s * .32, z + .86), (c * .52, s * .52, z + 1.12)], "body.2")
            k.acts["writhe"][name] = 7
            k.acts.setdefault("reach", {})[name] = a
            with k.on(name), k.kind("spike", (c * .3, s * .3, z + .8), True):
                rows = []
                for q in range(9):
                    t = q / 8
                    out = .30 + .34 * math.sin(t * 1.9)
                    half = .19 * math.sin(.35 + t * 2.75) + .01
                    rows.append([(c * (out - .05 * u * u) - s * half * u, s * (out - .05 * u * u) + c * half * u, z + .80 + .78 * t) for u in (v / 3 - 1 for v in range(7))])
                k.drape(rows, A if i % 2 else M, .055)
                k.tube([row[3] for row in rows], [.050, .048, .044, .040, .036, .030, .024, .018, .010], F, 12)
                spike(k, rows[-1][3], (c * -.5, s * -.5, 1), .15, .026)
                for u in (1, 5):
                    for q in (3, 5):
                        spike(k, rows[q][u], (-c, -s, .2), .08, .018)
        with k.at((0, 0, z + 1.03)):
            maw(k, .25, 2, 11)
        sac(k, (0, 0, z + 1.16), .125, F, "body.2")
    eggs(k, [(math.cos(a) * .55, math.sin(a) * .55, z, r) for a, r in ((.62, .115), (2.1, .135), (3.3, .11), (5.35, .12))])
    hide(k, (0, -.46, z + .84), .30, .50, 6, "body.1")
    with k.on("body"), k.at((0, 0, z + 1.36)):
        crest(k, "pawn", "Team", .95, B)


def flesh_mound(k):
    """Flesh Mound: layers of shell over something that will not stay down."""
    z = plinth(k, .76)
    creep(k, z, .62, seed=2)
    core(k, [(0, 0, z), (0, 0, z + .36), (0, 0, z + .72)])
    k.acts.update(attack="lash", skill="erupt")
    roots(k, z, .38, 6, .32, .095)
    with k.on("body"):
        with k.kind("body", join=True):
            k.lathe([(.46, z), (.50, z + .20), (.43, z + .56), (.29, z + .86), (.12, z + 1.0)], F, seg=36)
            for x, y, h, r in ((.24, -.20, .46, .17), (-.26, .02, .60, .19), (.10, .24, .74, .18), (-.13, -.30, .26, .16), (.28, .13, .34, .18)):
                k.ball(r, (x, y, z + h), A)
                k.torus(r * .7, r * .13, (x * 1.02, y * 1.02, z + h + r * .1), F, (dice_turn(x), dice_turn(y), 0))
        for ring_, (dist, z0, w, h, n, tilt) in enumerate(((.58, .02, .27, .66, 7, 10), (.47, .42, .23, .58, 5, 0))):
            for i in range(n):
                a = math.tau * (i + .5 * ring_) / n + math.pi / 2
                if abs(math.sin(a) + 1) < .05:
                    continue
                shell(k, a, dist, z + z0, w, h, tilt, S if (i + ring_) % 3 else "Team")
        for i in range(5):
            a = math.tau * i / 5 + .4
            spike(k, (math.cos(a) * .22, math.sin(a) * .22, z + .88), (math.cos(a) * .7, math.sin(a) * .7, 1), .40, .070)
        eye(k, (0, -.42, z + .70), .155, (0, -1, .15), F)
        eye(k, (.16, -.46, z + .42), .07, (.4, -1, .1), F)
        eye(k, (-.17, -.45, z + .46), .08, (-.5, -1, .1), F)
        with k.at((0, 0, z + 1.0)):
            crest(k, "pawn", "Team", .95, B)
    hide(k, (0, .56, z + .80), .34, .50, 6, "body.1")


def dice_turn(v):
    return (v * 1000) % 60 - 30


def shrine(k):
    """Whisper Shrine: a split spire with an eye between the halves."""
    z = plinth(k, .72)
    creep(k, z, .58, seed=3)
    core(k, [(0, 0, z), (0, 0, z + .55), (0, 0, z + 1.05)])
    k.acts.update(attack="spit", skill="erupt")
    roots(k, z, .28, 8, .34, .080)
    with k.on("body"):
        with k.kind("body", join=True):
            k.lathe([(.36, z), (.29, z + .32), (.215, z + .66), (.25, z + .94)], M, seg=36)
            for i in range(7):
                a = math.tau * i / 7
                k.tube([(math.cos(a + t * 1.4) * r, math.sin(a + t * 1.4) * r, z + t) for t, r in ((0, .40), (.3, .29), (.6, .225), (.92, .25))], [.060, .042, .034, .028], S if i % 2 else F, 12)
        for i, sx in SIDES:  # the halves of the mitre
            name = "half%d" % i
            k.chain(name, [(sx * .10, 0, z + .90), (sx * .30, .02, z + 1.40)], "body.2")
            k.acts["writhe"][name] = 3
            with k.on(name):
                with k.kind("head", join=True):
                    k.tube([(sx * .10, .02, z + .84), (sx * .30, .03, z + 1.10), (sx * .335, .03, z + 1.42), (sx * .25, .02, z + 1.76), (sx * .08, .0, z + 2.08)], [.14, .165, .155, .110, .010], S, 24)
                    k.tube([(sx * .26, .15, z + .96), (sx * .43, .13, z + 1.30), (sx * .37, .11, z + 1.66), (sx * .16, .05, z + 1.98)], [.040, .046, .038, .010], B, 14)
                for j in range(7):
                    t = j / 6
                    spike(k, (sx * (.19 + .02 * math.sin(t * 3)), -.075, z + 1.06 + t * .74), (-sx, -.55, .0), .15 - .06 * t, .024)
            grow(k, "t%d" % (30 + i), [(sx * .18, .08, z + .62), (sx * .46, .16, z + .86), (sx * .60, .06, z + 1.26), (sx * .50, -.12, z + 1.52)], [.075, .062, .044, .026], A, "body.1", None, bones=3, much=10)
            with k.on("t%d" % (30 + i)):
                eye(k, (sx * .47, -.18, z + 1.60), .085, (sx * .2, -1, .05), A)
        eye(k, (0, -.05, z + 1.38), .165, (0, -1, 0), F)
        with k.kind("sac"):
            k.ball(.10, (0, .04, z + 1.10), G, s=(1, .8, 1.4))
        with k.kind("head"):
            k.ball(.060, (0, 0, z + 2.10), "Team")
            k.torus(.05, .012, (0, 0, z + 2.05), B)
    hide(k, (0, -.27, z + .84), .30, .52, -14, "body.1")
    eggs(k, [(math.cos(a) * .54, math.sin(a) * .54, z, r) for a, r in ((.5, .095), (2.4, .11), (3.9, .09), (5.5, .10))])


def idol(k):
    """Idol of Rot: it squats on its stone and lets others do the praying."""
    z = plinth(k, .74)
    creep(k, z, .60, seed=4)
    core(k, [(0, 0, z + .2), (0, 0, z + .60), (0, -.02, z + 1.0)])
    k.acts.update(attack="lash", skill="erupt")
    roots(k, z, .46, 5, .24, .070)
    with k.kind("base", join=True):
        k.box((.98, .86, .20), (0, .02, z + .08), "Stone", bevel=.05)
        k.box((.86, .74, .10), (0, .02, z + .20), "Stone", bevel=.03)
        for sx in (1, -1):
            k.tube([(sx * .30, -.42, z + .10), (sx * .10, -.44, z + .15), (0, -.44, z + .06)], .016, G, 8)
    with k.on("body"):
        with k.kind("body", join=True):
            k.lathe([(.36, z + .22), (.43, z + .38), (.38, z + .66), (.30, z + .90), (.20, z + 1.04)], M, seg=36)
            k.ball(.30, (0, -.13, z + .52), F, s=(1.05, .95, .95))  # belly
            for sx in (1, -1):
                limb(k, (sx * .24, .06, z + .36), (sx * .52, -.24, z + .50), .155, .115)
                limb(k, (sx * .52, -.24, z + .50), (sx * .24, -.50, z + .27), .115, .080)
                k.ball(.105, (sx * .54, -.25, z + .52), S)
                for q in range(3):
                    spike(k, (sx * (.24 - .07 * q), -.52, z + .28), (sx * -.3, -1, -.1), .10, .026)
        for sx in (1, -1):
            limb(k, (sx * .27, .04, z + .92), (sx * .55, -.10, z + .72), .105, .080)
            limb(k, (sx * .55, -.10, z + .72), (sx * .16, -.44, z + .66), .080, .055)
            for q in range(4):
                spike(k, (sx * (.14 - .02 * q), -.46, z + .70 - .028 * q), (-sx, -.35, 0), .11, .020)
            shell(k, (.25 if sx > 0 else math.pi - .25), .22, z + .80, .20, .44, 34)
        eye(k, (0, -.46, z + .60), .125, (0, -1, 0), F)
        k.bone("head", (0, -.02, z + 1.05), "body.2")
        with k.at((0, -.08, z + 1.05), rx=6, s=1.42):
            skull(k, horns=1.0)
            with k.on("head"), k.at((0, .02, .345)):
                crest(k, "bishop", "Team", .78, B)
        for i in range(7):
            a = math.pi * (i + .5) / 7
            spike(k, (math.cos(a) * .24, .20 + math.sin(a) * .06, z + .96), (math.cos(a) * 1.1, .5, .9), .46, .055)
    hide(k, (0, .36, z + .90), .40, .60, 8, "body.1")


def throne_king(k, role):
    """The two rooted Kings."""
    z = plinth(k, .80)
    creep(k, z, .66, seed=5)
    k.acts.update(attack="claws", skill="scream")
    b = Body(k, z + .16, 1.10, 1.22, lean=8, crouch=0, spread=.2)
    k.acts["body"] = "gown"
    w = b.w
    roots(k, z, .42, 8, .32, .095)
    with k.on("hips"), k.kind("body", join=True):
        k.ball(.20 * w, b.hip, M, s=(1.1, .95, 1))
    with k.on("chest"), k.kind("body", b.waist, True):
        k.tube([b.hip, b.waist, b.chest, b.chest + b.up * .08, b.neck], [.17 * w, .14 * w, .22 * w, .245 * w, .13 * w], M, 24)
        for sx in (1, -1):
            k.tube([b.chest + Vector((sx * .17 * w, -.05 * w, .12)), b.neck + Vector((sx * .06, -.03, .02))], [.05 * w, .036 * w], F, 12)
    cage(k, b)
    spines(k, b, 6, 1.2)
    n = b.neck + b.up * .04
    with k.on("head"), k.kind("body"):
        k.tube([b.neck, n + Vector((0, -.05, .05)), n + Vector((0, -.07, .10))], [.11 * w, .09 * w, .08 * w], M, 18)
    with k.at((n.x, n.y - .11 * w, n.z + .02), rx=6, s=1.36):
        skull(k, horns=.9)
        with k.on("head"), k.at((0, .015, .345)):
            crest(k, "king", "Team", .84, B)
    if role == "supporter":  # The Nesting King sits in his brood
        with k.on("root"), k.kind("legs", join=True):
            k.lathe([(.58, z), (.66, z + .14), (.60, z + .34), (.47, z + .43), (.30, z + .36), (.2, z + .5), (.17, z + .62)], F, seg=36)
            for i in range(12):
                a = math.tau * i / 12
                c, s = math.cos(a), math.sin(a)
                k.tube([(c * .70, s * .70, z), (c * .69, s * .69, z + .18), (c * .54, s * .54, z + .42), (c * .36, s * .36, z + .38)], [.060, .052, .046, .020], M if i % 2 else A, 12)
        eggs(k, [(math.cos(a) * .53, math.sin(a) * .53, z + .30, r) for a, r in ((.35, .125), (1.3, .145), (2.3, .125), (3.35, .135), (4.15, .10), (5.2, .115))])
        for i, sx in SIDES:
            arm(k, b, i, b.hand(i, -.02, -.46, -.26))
            c = b.sh[i] + Vector((sx * .40, .16, .50))
            grow(k, "t%d" % (20 + i), [b.sh[i] + Vector((-sx * .06, .14, -.04)), b.sh[i] + Vector((sx * .26, .30, .08)), b.sh[i] + Vector((sx * .44, .26, .30)), c], [.080, .062, .046, .034], A, "chest", None, bones=3, much=9)
            with k.on("t%d" % (20 + i)):
                sac(k, c + Vector((0, -.01, .08)), .115, F, k.chains["t%d" % (20 + i)][-1])
        sac(k, (0, b.chest.y - .50, b.chest.z - .18), .135, F, "chest")
    else:  # The Buried King claws his way out of the slabs
        for i in range(6):
            a = math.tau * i / 6 + .52
            if i % 2:
                shell(k, a, .56, z, .29, .86, 12)
            else:
                with k.kind("shoulder"), k.at((math.cos(a) * .60, math.sin(a) * .60, z + .38), 0, 14, math.degrees(a)):
                    k.box((.12, .46, .92), (0, 0, 0), "Stone", (0, 0, 6), .03, (1, .8))
                    k.torus(.10, .012, (.066, 0, .16), G, (0, 90, 0))
                    k.box((.012, .014, .34), (.064, 0, .0), G, bevel=.003)
        with k.on("root"), k.kind("legs", join=True):
            k.lathe([(.54, z), (.48, z + .30), (.34, z + .52), (.18, z + .60)], "Stone", seg=9)
            dice = random.Random(8)
            for i in range(14):
                a = math.tau * i / 14
                k.box((.20, .16, .14), (math.cos(a) * .46, math.sin(a) * .46, z + dice.uniform(.05, .36)), "Stone", (dice.uniform(-30, 30), dice.uniform(-30, 30), dice.uniform(0, 90)), .03)
        for i, sx in SIDES:
            arm(k, b, i, b.hand(i, .30, -.42, -.20), (sx, .2, .3), None, S, 1.35)
        eye(k, (0, b.waist.y - .20, b.waist.z + .02), .10, (0, -1, -.05), F)
    cape(k, b, "Team", wide=.24, flare=.42, back=.34, low=.10 if role == "supporter" else .30)


# --- Beasts and lairs

def quad_leg(k, i, hip, foot, bone, r, mat=M, pole=1, toes=3, size=1.0, hang="barrel"):
    """One leg with a high heel, on the bones q<i>, q<i>b, q<i>c."""
    hip, foot = Vector(hip), Vector(foot)
    heel = foot + Vector((0, .10, .24)) * size
    j = ik(hip, heel, bone, (.0, pole, .1))
    for n, p, q in (("q%d" % i, hip, hang), ("q%db" % i, j, "q%d" % i), ("q%dc" % i, heel, "q%db" % i)):
        k.bone(n, p, q)
    sx = 1 if hip.x > 0 else -1
    with k.on("q%d" % i), k.kind("legs", hip, True):
        k.ball(r * 1.25, hip, F)
        limb(k, hip, j, r * 1.12, r * .66, mat)
    with k.on("q%db" % i), k.kind("legs", j, True):
        k.ball(r * .74, j, S)
        spike(k, j, (sx * .2, pole, .5), .20 * size, .045 * size)
        limb(k, j, heel, r * .66, r * .40, mat)
    with k.on("q%dc" % i), k.kind("legs", heel, True):
        k.tube([heel, foot + Vector((0, .04, .12)) * size, foot + Vector((0, -.05, .06)) * size], [r * .42, r * .42, r * .58], S, 16)
        for q in range(toes):
            t = q - (toes - 1) / 2
            a = foot + Vector((t * .06, -.05, .055)) * size
            e = foot + Vector((t * .11, -.18 + abs(t) * .03, .040)) * size
            k.tube([a, a.lerp(e, .5) + Vector((0, 0, .03)) * size, e], [r * .32, r * .30, r * .24], S, 12)
            k.tube([e, e + Vector((t * .02, -.055, .014)) * size, e + Vector((t * .03, -.12, -.032)) * size], [r * .22, r * .15, .003], B, 10)


def beast(k, z, role):
    """Four-legged hunter with a horse's skull, 3.3 long."""
    fast = role == "fighter"
    k.acts["body"] = "beast"
    k.bone("barrel", (0, .30, z + .95))
    if fast:
        spine_ = [(0, 1.20, z + .92), (0, .66, z + 1.00), (0, .06, z + .95), (0, -.50, z + 1.14)]
        girth = [.15, .27, .23, .345]
        neck = [(0, -.50, z + 1.18), (0, -.80, z + 1.44), (0, -1.00, z + 1.72)]
    else:
        spine_ = [(0, 1.16, z + .82), (0, .70, z + .96), (0, .10, z + 1.05), (0, -.46, z + 1.06)]
        girth = [.19, .34, .31, .365]
        neck = [(0, -.46, z + 1.10), (0, -.80, z + 1.30), (0, -1.02, z + 1.54)]
    with k.on("barrel"), k.kind("body", join=True):
        k.tube(spine_, girth, M, 28)
        for sx in (1, -1):  # flanks: muscle and torn cords
            k.ball(.21, (sx * .17, -.42, z + 1.04), M, s=(.8, 1.1, 1.25))
            k.ball(.20, (sx * .17, .80, z + .94), M, s=(.8, 1.2, 1.15))
            for q in range(4):
                k.tube([(sx * .27, .72 - q * .06, z + .86 + q * .08), (sx * .25, .30 - q * .03, z + .82 + q * .08), (sx * .30, -.20, z + .86 + q * .08)], [.020, .034, .018], F, 10)
    k.chain("neck", neck[:2], "barrel")
    with k.on("neck"), k.kind("body", join=True):
        k.tube(neck, [.25, .185, .135], M, 24)
        for sx in (1, -1):
            k.tube([Vector(p) + Vector((sx * q, -.03, -.05)) for p, q in zip(neck, (.21, .16, .10))], [.045, .040, .030], F, 12)
    k.bone("mhead", neck[-1], "neck.1")
    with k.at((0, -1.04, z + (1.74 if fast else 1.56)), rx=-12 if fast else 6):
        with k.at(s=1.18):
            k.bone("mjaw", (0, .02, .0), "mhead")
        horse_skull(k, 1.18)
    with k.on("barrel"):
        for i in range(5):  # ribs through the hide
            y = -.60 + i * .19
            g = .345 - .012 * i
            for sx in (1, -1):
                rib(k, [(sx * .05, y - .05, z + 1.02 - g * 1.02), (sx * (g * .72), y - .02, z + 1.02 - g * .80), (sx * (g + .03), y + .02, z + 1.05), (sx * g * .66, y + .08, z + 1.04 + g * .86)], .040, tip=.4)
    for i in range(12):  # mane and spines
        t = i / 11
        if t < .28:
            p = Vector(neck[2]).lerp(Vector(neck[0]), t / .28) + Vector((0, .12, .10))
            on = "neck"
        else:
            u = (t - .28) / .72
            p = Vector((0, -.45 + u * 1.5, z + (1.42 if fast else 1.38) - .24 * u - (.20 * math.sin(u * 3.1) if fast else 0)))
            on = "barrel"
        long = (.26 if fast else .46) * (1 - .45 * t) * (1.15 if i % 2 else .85)
        with k.on(on):
            spike(k, p, (0, .55 + t * .5, 1), long, .056, "Team" if i % 3 != 1 else B, (0, .06, -.02))
    for i, (sx, end) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        if end < 0 and fast:
            hip, foot = (sx * .20, -.34, z + .98), (sx * .33, -.60 - sx * .10, z)
            quad_leg(k, i, hip, foot, .44, .135, pole=1)
        elif end < 0:
            quad_leg(k, i, (sx * .25, -.50, z + 1.0), (sx * .38, -.74 - sx * .10, z), .46, .155, pole=1)
        else:
            quad_leg(k, i, (sx * .25, .84, z + .94), (sx * .40, 1.04 - sx * .10, z), .46, .160, pole=-1)
    if fast:  # blades for a second pair of arms
        for i, sx in SIDES:
            sh = Vector((sx * .27, -.58, z + 1.18))
            el = sh + Vector((sx * .32, -.18, .20))
            ha = el + Vector((-sx * .02, -.40, .02))
            k.bone("arm%d" % i, sh, "barrel")
            with k.on("arm%d" % i):
                with k.kind("arm", sh, True):
                    k.ball(.15, sh, F)
                    limb(k, sh, el, .115, .085)
                    k.ball(.095, el, S)
                    limb(k, el, ha, .090, .075)
                scythe(k, ha, 1.18, 4, sx * -6)


def knight_host(k, role):
    z = big_plinth(k, 1, 2)
    k.voxel, k.budget = .0095, 36000
    creep(k, z, 0, .72, 1.72)
    beast(k, z, role)
    if role == "fighter":  # Rabid Hunter
        k.acts.update(attack="slash", skill="howl")
        grow(k, "tail", [(0, 1.14, z + .92), (.05, 1.42, z + 1.00), (.16, 1.60, z + 1.32), (.08, 1.56, z + 1.72)], [.12, .09, .06, .024], A, "barrel", much=8)
        with k.on("barrel"):
            for x, y, zz, r in ((.21, .40, 1.10, .10), (-.20, .56, 1.12, .115), (.05, .80, 1.20, .10)):
                sac(k, (x, y, z + zz), r, F, "barrel")
    else:  # Spine Stalker: the tail throws its own spines
        k.acts.update(attack="sting", skill="volley")
        pts = [(0, 1.08, z + .86), (0, 1.46, z + 1.00), (0, 1.62, z + 1.56), (0, 1.26, z + 2.10), (0, .68, z + 2.32), (0, .22, z + 2.24)]
        grow(k, "tail", pts, [.185, .165, .135, .115, .095, .085], A, "barrel", None, much=5, bones=5)
        with k.on("tail"):
            sac(k, (0, .10, z + 2.22), .175, F, k.chains["tail"][-1], (1, 1.2, 1))
            for ring_, (n, rr, ln) in enumerate(((8, .16, .46), (5, .09, .34))):
                for q in range(n):
                    a = math.tau * (q + .5 * ring_) / n
                    spike(k, (math.cos(a) * rr, .02 - .10 * ring_, z + 2.22 + math.sin(a) * rr), (math.cos(a) * .35, -1, math.sin(a) * .35), ln, .034)
            for i in range(5):
                p = Vector(pts[1]).lerp(Vector(pts[3]), i / 4) + Vector((0, .10 + .06 * math.sin(i * .8), 0))
                spike(k, p, (0, 1, .4), .24, .040)
        with k.on("barrel"):
            for x, y, zz, r in ((.27, .34, 1.18, .115), (-.27, .52, 1.16, .13), (.08, .86, 1.20, .11)):
                sac(k, (x, y, z + zz), r, F, "barrel")
    zz = 1.30 if role == "archer" else 1.24
    k.chain("hide", [(0, .1, z + zz + .05), (0, .1, z + zz - .35)], "barrel")  # a hide over the back in the side's colour
    with k.on("hide"), k.kind("cloth", (0, .1, z + zz), True):
        k.drape([[(x * .46, -.20 + i * .10 + .03 * math.sin(x * 9), z + zz + .02 - .035 * i - .56 * abs(x) ** 1.8 + .05 * math.sin(i * 2.2 + x * 7) * abs(x)) for x in (j / 7 - 1 for j in range(15))] for i in range(8)], "Team", .030)


def burrow(k):
    """Brood Burrow: a tunnel that breathes, with a horse's skull for a door."""
    z = big_plinth(k, 1, 2)
    k.voxel, k.budget = .0095, 34000
    creep(k, z, 0, .72, 1.72)
    k.acts.update(body="rooted", attack="snap", skill="gape")
    k.chain("body", [(0, .9, z + .3), (0, .2, z + .5), (0, -.5, z + .6)], "root")
    k.acts["writhe"] = {"body": 1.6}
    with k.on("body"):
        with k.kind("body", join=True):
            for i in range(9):  # rings getting lower towards the back
                y = -.92 + i * .29
                r = .50 - i * .030
                k.torus(r * .80, r * .34, (0, y, z + r * .62), M if i % 2 else F, (90, 0, 0), s=(1, 1, 1))
            k.tube([(0, -.70, z + .30), (0, .3, z + .28), (0, 1.5, z + .12)], [.40, .34, .16], S, 24)
        for i in range(6):
            y = -.80 + i * .40
            r = (.50 - i * .042) * 1.20
            for sx in (1, -1):
                rib(k, [(sx * r * 1.0, y, z + .02), (sx * r * 1.12, y + .02, z + r * .70), (sx * r * .74, y + .05, z + r * 1.24), (sx * r * .08, y + .08, z + r * 1.40)], .062, tip=.35)
        for i in range(7):
            spike(k, (0, -.62 + i * .27, z + .92 - i * .055), (0, .7, 1), .36 - .02 * i, .056, "Team" if i % 2 == 0 else B)
        with k.kind("head", join=True):  # the throat
            k.lathe([(.50, .24), (.44, .10), (.30, -.10), (.02, -.24)], "Dark", (0, -.80, z + .32), (90, 0, 0), 24)
            k.ball(.17, (0, -.74, z + .32), G)
        for i in range(13):
            a = math.pi * (i + .5) / 13
            c, s = math.cos(a), math.sin(a)
            k.tube([(c * .52, -1.02, z + .20 + s * .50), (c * .50, -1.20, z + .20 + s * .48), (c * .34, -1.32, z + .20 + s * .34)], [.058, .042, .003], B, 12)
    k.bone("mhead", (0, -.86, z + .98), "body.2")
    with k.at((0, -.98, z + .98), rx=14, s=1.12):
        k.bone("mjaw", (0, .02, 0), "mhead")
    with k.at((0, -.98, z + .98), rx=14):
        horse_skull(k, 1.12)
    with k.on("mhead"), k.kind("body"):
        k.tube([(0, -.70, z + .80), (0, -.86, z + .96), (0, -.98, z + 1.02)], [.20, .17, .13], M, 20)
    eggs(k, [(.55, .72, z, .115), (-.54, 1.06, z, .135), (.46, 1.30, z, .11), (-.58, .30, z, .10), (.60, .20, z, .09)])
    for i, (a, x, y) in enumerate(((.2, .40, -.15), (2.9, -.40, -.45), (.35, .36, 1.0), (3.3, -.36, .75))):
        with k.at((x, y, 0)):
            tentacle(k, "t%d" % i, a, .02, z, .26, .075, S)
    k.chain("hide", [(0, .25, z + .92), (0, .25, z + .50)], "body.1")
    with k.on("hide"), k.kind("cloth", (0, .25, z + .9), True):
        k.drape([[(x * .56, .04 + i * .09, z + .915 - i * .020 - .52 * abs(x) ** 1.9 + .04 * math.sin(x * 9 + i)) for x in (j / 7 - 1 for j in range(15))] for i in range(8)], "Team", .028)


def den(k):
    """Chitin Den: a crab shell on four squares, claws and all."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0145, 48000
    creep(k, z, 0, 1.72, 1.72)
    k.acts.update(body="rooted", attack="snap", skill="gape")
    k.chain("body", [(0, .2, z + .1), (0, .1, z + .6), (0, 0, z + 1.1)], "root")
    k.acts["writhe"] = {"body": 1.0}
    with k.on("body"):
        with k.kind("body", join=True):
            k.lathe([(1.14, z), (1.16, z + .24), (.96, z + .74), (.58, z + 1.12), (.20, z + 1.26)], M, seg=48)
            for i in range(14):
                a = math.tau * i / 14
                k.tube([(math.cos(a) * r, math.sin(a) * r, z + h) for r, h in ((1.30, .0), (1.20, .26), (.98, .76), (.62, 1.12))], [.085, .070, .060, .030], F, 12)
        for ring_, (dist, z0, w, h, n, tilt) in enumerate(((1.38, .02, .47, .92, 9, -8), (1.12, .60, .42, .84, 7, -24), (.66, 1.02, .32, .62, 5, -32))):
            for i in range(n):
                a = math.tau * (i + .5 * (ring_ % 2)) / n + math.pi / 2
                if ring_ == 0 and abs(math.sin(a) + 1) < .16:
                    continue
                shell(k, a, dist, z + z0, w, h, tilt, S if (i + ring_) % 3 else "Team")
        with k.kind("head", join=True):  # entrance
            k.torus(.50, .15, (0, -1.24, z + .46), F, (82, 0, 0))
            k.lathe([(.50, .22), (.46, .10), (.32, -.12), (.02, -.30)], "Dark", (0, -1.12, z + .46), (90, 0, 0), 30)
            k.ball(.20, (0, -1.02, z + .46), G)
        for i in range(14):
            a = math.tau * (i + .5) / 14
            c, s = math.cos(a), math.sin(a)
            k.tube([(c * .50, -1.32, z + .46 + s * .50), (c * .48, -1.50, z + .46 + s * .48), (c * .28, -1.60, z + .46 + s * .28)], [.066, .048, .004], B, 12)
        for i in range(7):
            spike(k, (0, -.34 + i * .24, z + 1.40 - abs(i - 1.5) * .07), (0, .5 + i * .12, 1), .46 - .03 * i, .080, "Team" if i % 2 == 0 else B)
        for x, y, r in ((.74, -.86, .135), (-.80, -.80, .15), (1.02, .64, .12), (-.96, .74, .12)):
            eye(k, (x, y, z + .98), r, (x, y, .5), F)
    k.bone("mhead", (0, -.98, z + 1.22), "body.1")
    with k.at((0, -1.08, z + 1.24), rx=12, s=1.62):
        k.bone("mjaw", (0, .02, 0), "mhead")
    with k.at((0, -1.08, z + 1.24), rx=12):
        horse_skull(k, 1.62)
    with k.on("mhead"), k.kind("body"):
        k.tube([(0, -.78, z + 1.02), (0, -.96, z + 1.20), (0, -1.10, z + 1.32)], [.28, .24, .18], M, 20)
    for i, sx in SIDES:  # the claws in front, each a pair of shears
        sh = Vector((sx * 1.14, -.52, z + .52))
        k.bone("arm%d" % i, sh, "root")
        with k.on("arm%d" % i):
            with k.kind("arm", sh, True):
                k.ball(.24, sh, F)
                limb(k, sh, (sx * 1.56, -.90, z + .66), .21, .16)
                limb(k, (sx * 1.56, -.90, z + .66), (sx * 1.34, -1.34, z + .40), .18, .20, S)
                spike(k, (sx * 1.58, -.90, z + .74), (sx, .2, .8), .32, .070)
            for up, bend in ((1, .10), (-1, -.05)):
                with k.kind("weapon", sh, True):
                    k.tube([(sx * (1.34 + up * .06), -1.34, z + .40), (sx * (1.30 + up * .20), -1.52, z + .40), (sx * (1.16 + up * .20), -1.74, z + .34), (sx * (1.02 + up * .10), -1.84, z + .28)], [.150, .125, .085, .005], B if up > 0 else S, 18)
                    for q in range(4):
                        spike(k, (sx * (1.27 + up * (.14 - .015 * q)), -1.50 - q * .07, z + .38), (-sx * up, -.2, 0), .075, .024)
    for i, sx in enumerate((1, -1, 1, -1)):  # legs folded along the sides
        y = (.20, .20, .90, .90)[i]
        a = Vector((sx * 1.12, y, z + .52))
        rib(k, [a, (sx * 1.58, y + .08, z + .86), (sx * 1.72, y + .14, z + .40), (sx * 1.64, y + .16, z)], .125, S, .2)


def hive(k):
    """Hive Tower: brood cells to the top, and a mouth for a roof."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0145, 48000
    creep(k, z, 0, 1.72, 1.72)
    core(k, [(0, 0, z + .1), (0, 0, z + .9), (0, 0, z + 1.8)])
    k.acts.update(attack="lash", skill="erupt")
    roots(k, z, .80, 10, .60, .155)
    with k.on("body"):
        with k.kind("body", join=True):
            k.lathe([(1.06, z), (.96, z + .30), (.76, z + .86), (.70, z + 1.50), (.82, z + 2.00), (.96, z + 2.32), (.84, z + 2.40), (.5, z + 2.3)], M, seg=48)
            for i in range(11):
                a = math.tau * i / 11
                k.tube([(math.cos(a + h * .35) * r, math.sin(a + h * .35) * r, z + h) for r, h in ((1.18, .0), (.94, .40), (.77, .95), (.72, 1.50), (.85, 2.02), (.97, 2.34))], [.115, .085, .062, .055, .066, .080], F if i % 3 == 0 else S, 14)
        for row, (zz, r, n) in enumerate(((.62, .83, 7), (1.14, .72, 6), (1.66, .73, 7))):
            for i in range(n):
                a = math.tau * (i + .5 * (row % 2)) / n + .3
                with k.kind("sac", join=True), k.at((math.cos(a) * r, math.sin(a) * r, z + zz), 0, 90, math.degrees(a)):
                    k.torus(.205, .062, (0, 0, .055), F)
                    k.ball(.190, (0, 0, .035), G, s=(1, 1, .70))
        for i in range(10):  # battlements of bone
            a = math.tau * i / 10
            c, s = math.cos(a), math.sin(a)
            with k.kind("head", join=True):
                k.tube([(c * .88, s * .88, z + 2.26), (c * 1.00, s * 1.00, z + 2.50), (c * .97, s * .97, z + 2.74), (c * .80, s * .80, z + 2.92)], [.135, .130, .100, .020], "Team" if i % 2 else B, 16)
        with k.at((0, 0, z + 2.42)):
            maw(k, .56, 3, 16)
        for i in range(4):  # flying buttresses
            a = math.tau * (i + .5) / 4
            c, s = math.cos(a), math.sin(a)
            rib(k, [(c * 1.90, s * 1.90, z), (c * 1.86, s * 1.86, z + .70), (c * 1.42, s * 1.42, z + 1.38), (c * .78, s * .78, z + 1.80)], .20, B, .4)
            spike(k, (c * 1.84, s * 1.84, z + .86), (c, s, .9), .42, .085)
    for i, sx in SIDES:  # two that watch
        pts = [(sx * .70, -.10, z + 1.90), (sx * 1.20, -.30, z + 2.02), (sx * 1.46, -.48, z + 2.48), (sx * 1.26, -.62, z + 2.92)]
        grow(k, "t%d" % (30 + i), pts, [.150, .120, .090, .060], A, "body.2", None, much=9)
        with k.on("t%d" % (30 + i)):
            eye(k, (sx * 1.24, -.68, z + 3.04), .165, (0, -1, .0), A)
    eggs(k, [(1.24, -1.20, z, .19), (-1.32, -1.06, z, .17), (.22, -1.46, z, .155), (1.46, .30, z, .15), (-1.20, 1.28, z, .19), (.70, 1.44, z, .14), (-1.54, .20, z, .13)])
    hide(k, (0, -.98, z + 2.16), .60, 1.10, 10, "body.2")


def bastion(k):
    """Bone Bastion: a wall of ribs and tombstones, two squares wide."""
    z = big_plinth(k, 2, 1)
    k.voxel, k.budget = .0105, 36000
    creep(k, z, 0, 1.72, .72)
    k.acts.update(attack="lash", skill="erupt")
    core(k, [(0, .06, z + .05), (0, .08, z + .7), (0, .08, z + 1.3)])
    k.acts["attack keys"] = [(.18, {"body": (-10, 0, 0)}, "out"), (.34, {"body": (17, 0, 0), "body.0@": (0, -.10, 0)}, "in"), (.5, {"body": (14, 0, 0), "body.0@": (0, -.08, 0)})]
    with k.on("body"):
        with k.kind("body", join=True):
            k.box((3.0, .50, .60), (0, .06, z + .26), F, bevel=.16)
            k.box((2.84, .38, 1.30), (0, .10, z + .78), M, taper=(.94, .8), bevel=.12)
            for i in range(10):
                x = -1.35 + i * .30
                k.tube([(x, -.22, z), (x + .05, -.20, z + .5), (x - .02, -.12, z + 1.0), (x + .04, -.05, z + 1.42)], [.075, .055, .060, .035], S if i % 2 else F, 12)
        for i in range(7):  # overlapping plates, every other one in the side's colour
            x = -1.30 + i * .433
            h = 1.40 if i % 2 else 1.22
            y = -.30 - (.08 if i % 2 else 0)
            rows = []
            for j in range(9):
                t = j / 8
                half = .235 * (1 - .75 * max(0, t - .55) ** 2 * 4.2)
                rows.append([(x + half * u, y - .055 * (1 - u * u) + .10 * t, z + .04 + h * t) for u in (q / 3 - 1 for q in range(7))])
            carapace(k, rows, B if i % 2 else "Team", B, .06)
        for i in range(9):  # battlement of teeth
            k.tube([(-1.36 + i * .34, .10, z + 1.34), (-1.37 + i * .3425, .08, z + 1.60), (-1.38 + i * .345, .05, z + 1.86)], [.135, .115, .040], B, 16)
        for sx in (1, -1):
            for y in (-.44, .50):
                rib(k, [(sx * 1.54, y, z), (sx * 1.72, y * .9, z + .76), (sx * 1.50, y * .6, z + 1.46), (sx * 1.10, y * .3, z + 1.88)], .125, B, .2)
        eye(k, (0, -.42, z + 1.06), .235, (0, -1, 0), F)
        for i in range(8):
            spike(k, (-1.22 + i * .35, .28, z + .72 + (i % 2) * .34), (0, 1, .45), .50, .075)
    for i, sx in SIDES:
        k.bone("skull%d" % i, (sx * .66, -.30, z + .98), "body.1")
        with k.at((sx * .66, -.44, z + .92), s=1.5):
            skull(k, 1, head="skull%d" % i, jaw="jaw%d" % i, horns=.8)
        pts = [(sx * 1.22, .20, z + 1.24), (sx * 1.44, .18, z + 1.62), (sx * 1.36, .02, z + 2.02), (sx * 1.16, -.08, z + 2.22)]
        grow(k, "t%d" % (30 + i), pts, [.115, .090, .066, .045], A, "body.2", None, much=10, bones=3)
        with k.on("t%d" % (30 + i)):
            sac(k, (sx * 1.14, -.09, z + 2.34), .115, F, k.chains["t%d" % (30 + i)][-1])
    for i in range(5):
        with k.at((-1.2 + i * .6, .28, 0)):
            tentacle(k, "t%d" % i, math.pi / 2 + (i - 2) * .2, .08, z, .30, .085, M)


def obelisk(k):
    """Bile Obelisk: walks slowly, sees far."""
    z = plinth(k, .74)
    creep(k, z, .60, seed=6)
    core(k, [(0, 0, z + .3), (0, 0, z + 1.0), (0, 0, z + 1.8)])
    k.acts.update(attack="spit", skill="erupt")
    for i in range(9):
        tentacle(k, "t%d" % i, math.tau * i / 9, .20, z, .44 if i % 2 else .36, .105, M if i % 2 else A, 1.2)
    with k.on("body"):
        with k.kind("body", join=True):
            k.lathe([(.30, z + .06), (.40, z + .24), (.32, z + .44)], M, seg=36)
        with k.kind("torso", join=True):
            k.box((.62, .62, .30), (0, 0, z + .52), "Stone", bevel=.05)
            k.box((.54, .54, .10), (0, 0, z + .70), "Stone", bevel=.03)
            k.box((.50, .50, 1.30), (0, 0, z + 1.38), "Stone", taper=.74, bevel=.035)
            with k.cut():
                for q in range(4):
                    with k.at(rz=90 * q):
                        k.box((.27, .10, .92), (0, -.245, z + 1.36), "Stone", (-3.0, 0, 0), .02, .8)
            for q in range(4):  # signs that glow, and bile running from them
                with k.at(rz=90 * q):
                    with k.kind("sac"), k.at((0, -.196, z + 1.36), rx=-3):
                        k.torus(.068, .017, (0, 0, .24), G, (90, 0, 0))
                        k.ball(.026, (0, 0, .24), G)
                        k.tube([(0, 0, .17), (.03, 0, .02), (-.03, 0, -.14), (.0, 0, -.36)], [.014, .021, .018, .012], G, 10)
                        k.tube([(-.075, 0, .05), (.0, 0, -.02), (.075, 0, .05)], .014, G, 10)
        for i in range(4):
            a = math.tau * (i + .5) / 4
            c, s = math.cos(a), math.sin(a)
            grow(k, "g%d" % i, [(c * .40, s * .40, z + .40), (c * .50, s * .50, z + .90), (c * .40, s * .40, z + 1.36), (c * .33, s * .33, z + 1.84)], [.085, .070, .052, .026], F, "body.0", B, None, much=1.5, bones=3)
        with k.kind("body", join=True):
            k.lathe([(.22, z + 1.98), (.32, z + 2.04), (.30, z + 2.14), (.2, z + 2.18)], M, seg=30)
        with k.at((0, 0, z + 2.18)):
            crest(k, "rook", "Team", 1.15, B)
        eye(k, (0, -.02, z + 2.50), .165, (0, -1, .1), F)
        hide(k, (0, -.34, z + 2.02), .32, .60, -4, "body.2")


def abomination(k):
    """Siege Abomination: a keep that learned to crawl."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0145, 48000
    creep(k, z, 0, 1.72, 1.72)
    k.acts.update(body="beast", attack="pound", skill="quake")
    k.bone("barrel", (0, .6, z + 1.1))
    with k.on("barrel"):
        with k.kind("body", join=True):
            k.tube([(0, 1.16, z + .90), (0, .56, z + 1.16), (0, -.10, z + 1.54), (0, -.52, z + 1.74)], [.46, .68, .82, .50], M, 36)
            for sx in (1, -1):
                k.ball(.40, (sx * .46, -.30, z + 1.66), M, s=(1, 1.1, .9))
                for q in range(4):
                    k.tube([(sx * (.70 - .05 * q), .60, z + .86 + q * .16), (sx * .78, .10, z + 1.06 + q * .18), (sx * .66, -.44, z + 1.28 + q * .18)], [.050, .085, .045], F, 14)
        for x, y, zz, r in ((.38, 1.36, 1.12, .17), (-.32, 1.32, 1.36, .20), (.06, 1.58, .94, .155), (-.54, 1.32, .84, .14), (.60, 1.04, 1.40, .13)):
            sac(k, (x, y, z + zz), r, A, "barrel")
        for i in range(4):
            for sx in (1, -1):
                rib(k, [(sx * .06, -.98 + i * .11, z + 1.00 + i * .19), (sx * .50, -.86 + i * .05, z + 1.02 + i * .20), (sx * .84, -.34, z + 1.16 + i * .21), (sx * .80, .10, z + 1.34 + i * .2)], .070, tip=.4)
        with k.kind("sac"):
            k.ball(.40, (0, -.62, z + 1.34), G, s=(1, .7, 1.05))
        # The keep grows out of its back
        with k.kind("head", join=True), k.at((0, .24, z + 2.24), rx=-10):
            k.box((1.02, .96, .56), (0, 0, 0), "Team", bevel=.08, taper=1.06)
            k.box((1.16, 1.10, .14), (0, 0, .30), "Team", bevel=.04)
            for i in range(3):
                for j in range(3):
                    if i != 1 or j != 1:
                        k.box((.27, .26, .30), ((i - 1) * .42, (j - 1) * .40, .48), "Team", (0, (i - 1) * 5, 0), .05, .86)
            with k.cut():
                k.box((.76, .70, .30), (0, 0, .46), "Dark", bevel=.03)
                for x in (-.26, .26):
                    k.box((.10, .3, .24), (x, -.50, .0), "Dark", bevel=.03)
            for i in range(8):
                a = math.tau * i / 8
                k.tube([(math.cos(a) * .72, math.sin(a) * .68, -.42), (math.cos(a) * .64, math.sin(a) * .60, -.10), (math.cos(a) * .56, math.sin(a) * .54, .16)], [.12, .080, .020], F, 14)
        k.bone("mhead", (0, -.70, z + 1.86), "barrel")
        with k.at((0, -.96, z + 1.72), rx=12, s=2.05):
            skull(k, 1, head="mhead", jaw="mjaw", horns=1.2)
        with k.on("mhead"), k.kind("body"):
            k.tube([(0, -.44, z + 1.74), (0, -.70, z + 1.92), (0, -.90, z + 2.02)], [.36, .28, .22], M, 24)
    for i, sx in SIDES:  # arms like battering rams
        sh, el, ha = Vector((sx * .78, -.24, z + 1.74)), Vector((sx * 1.44, -.36, z + 1.24)), Vector((sx * 1.22, -1.12, z + .52))
        for n, p, q in (("q%d" % i, sh, "barrel"), ("q%db" % i, el, "q%d" % i), ("q%dc" % i, ha, "q%db" % i)):
            k.bone(n, p, q)
        with k.on("q%d" % i):
            with k.kind("shoulder", sh, True):
                k.ball(.40, sh, S, s=(1.05, 1.1, .9))
                carapace(k, [[sh + Vector((sx * (.10 + .30 * t + .04 * (1 - u * u)), u * .40, .40 - .34 * t * t + .06 * (1 - u * u))) for u in (v / 3 - 1 for v in range(7))] for t in (0, .25, .5, .75, 1.0)], S, B, .08)
            for q in range(4):
                spike(k, sh + Vector((sx * (.08 + q * .11), .16 - q * .14, .34 - .05 * q)), (sx * (.25 + .3 * q), .1, 1), .44 - .04 * q, .085)
            with k.kind("arm", sh, True):
                limb(k, sh, el, .28, .215)
        with k.on("q%db" % i):
            with k.kind("arm", el, True):
                k.ball(.24, el, S)
                limb(k, el, ha, .24, .23)
                spike(k, el, (sx, .6, .5), .50, .11)
            scythe(k, el.lerp(ha, .3) + Vector((sx * .16, .05, .10)), 1.30, 20, sx * -24)
        with k.on("q%dc" % i), k.kind("weapon", ha, True):
            k.box((.50, .46, .42), ha + Vector((0, -.05, -.10)), B, (0, 0, sx * -10), .12)
            k.ball(.27, ha + Vector((0, .02, 0)), M)
            for q in range(4):
                x = (q - 1.5) * .125
                k.tube([ha + Vector((x, -.24, .02)), ha + Vector((x * 1.1, -.42, -.10)), ha + Vector((x * 1.15, -.46, -.34)), ha + Vector((x * 1.15, -.40, -.48))], [.085, .080, .060, .010], B, 14)
    for i, sx in SIDES:
        quad_leg(k, i + 2, (sx * .50, 1.0, z + .92), (sx * 1.12, 1.14, z), .52, .24, pole=-.6, size=1.7)


def egg_queen(k, b, s, z):
    """Torso, skull and crown of something royal, on the bones of b."""
    w = b.w
    with k.on("hips"), k.kind("body", join=True):
        k.ball(.20 * w, b.hip, M, s=(1.05, 1, 1))
    with k.on("chest"), k.kind("body", b.waist, True):
        k.tube([b.hip, b.waist, b.chest, b.chest + b.up * .08, b.neck], [.17 * w, .125 * w, .20 * w, .225 * w, .105 * w], M, 24)
        for sx in (1, -1):
            k.tube([b.chest + Vector((sx * .16 * w, -.04 * w, .10)), b.neck + Vector((sx * .05, -.03, .02))], [.045 * w, .032 * w], F, 12)
    cage(k, b)
    spines(k, b, 6, 1.1)
    n = b.neck + b.up * .04
    with k.on("head"), k.kind("body"):
        k.tube([b.neck, n + Vector((0, -.05, .06)), n + Vector((0, -.06, .12))], [.095 * w, .078 * w, .070 * w], M, 18)
    with k.at((n.x, n.y - .10 * w, n.z + .04), rx=8, s=s):
        skull(k, horns=0)
        with k.on("head"), k.at((0, .015, .345)):
            crest(k, "queen", "Team", .92, B)
        with k.on("head"):  # a crest of chitin sweeps back
            for q in (-1, 0, 1):
                k_ = [(q * .10, .06, .30), (q * .20, .24, .42), (q * .26, .44, .44), (q * .24, .62, .36)]
                with k.kind("spike"):
                    k.tube(k_, [.070, .064, .046, .004], S, 14)


def brood_mother(k):
    """Brood Mother: too heavy to walk, never alone."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0145, 48000
    creep(k, z, 0, 1.72, 1.72)
    k.chain("body", [(0, .10, z + .70), (0, .60, z + .84), (0, 1.15, z + .80)], "root")
    k.acts.update(attack="claws", skill="scream", scale=1.5)
    k.acts["writhe"] = {"body": 2.4}
    with k.on("body"):
        with k.kind("body", join=True):  # the abdomen
            k.tube([(0, 1.56, z + .48), (0, 1.12, z + .74), (0, .48, z + .80), (0, -.08, z + .68)], [.30, .80, .90, .54], F, 40)
            for i in range(5):
                k.torus((.66, .86, .90, .84, .66)[i], .085, (0, 1.32 - i * .33, z + (.66, .74, .79, .78, .72)[i]), M, (90, 0, 0))
        for i in range(4):  # plates along the back
            y = 1.22 - i * .34
            r = (.78, .93, .97, .88)[i]
            carapace(k, [[(math.sin(u) * r, y - .30 * t + .05, z + .78 + math.cos(u) * (r + .02 + .07 * t)) for u in (math.radians(q) for q in range(-42, 43, 12))] for t in (0, .33, .66, 1)], S if i % 2 else "Team", B, .065)
        for x, y, zz, r in ((.70, .72, 1.18, .19), (-.68, .86, 1.20, .21), (.78, .24, .96, .16), (-.84, .36, 1.0, .175), (.52, 1.30, 1.06, .16), (-.46, 1.38, 1.0, .15)):
            sac(k, (x, y, z + zz), r, A, "body.1")
    for i, sx in SIDES:
        for j, (y0, y1, r) in enumerate(((-.06, -.96, .125), (.40, .14, .125), (.86, 1.20, .115))):
            n = "leg_%d%d" % (i, j)
            k.bone(n, (sx * .62, y0, z + .72), "root")
            with k.on(n):
                rib(k, [(sx * .56, y0, z + .74), (sx * 1.24, (y0 + y1) / 2, z + 1.42), (sx * 1.62, y1 * .96, z + .76), (sx * 1.58, y1, z)], r, S, .16)
                spike(k, (sx * 1.26, (y0 + y1) / 2, z + 1.44), (sx * .4, 0, 1), .26, .055)
    b = Body(k, z + .62, 1.34, 1.34, lean=16, crouch=0, root="root", raised=Vector((0, -.42, -.30)))
    k.acts["body"] = "gown"
    with k.on("hips"), k.kind("body"):
        k.tube([(0, .05, z + .72), (0, -.30, z + .80), b.hip], [.50, .36, .27], M, 28)
    egg_queen(k, b, 1.62, z)
    for i, sx in SIDES:
        arm(k, b, i, b.hand(i, -.02, -.52, -.24), None, None, M, .92)
        sh = b.sh[i]
        grow(k, "t%d" % (20 + i), [sh + Vector((-sx * .04, .16, .0)), sh + Vector((sx * .34, .34, .34)), sh + Vector((sx * .56, .20, .72)), sh + Vector((sx * .44, -.06, 1.0))], [.090, .070, .050, .024], A, "chest", much=9)
    sac(k, (0, b.chest.y - .72, b.chest.z - .20), .19, F, "chest")
    eggs(k, [(1.34, -1.36, z, .16), (-1.40, -1.30, z, .185), (.72, -1.54, z, .13), (-.68, -1.52, z, .115), (1.42, 1.46, z, .17), (-1.44, 1.44, z, .15)])
    cape(k, b, "Team", wide=.20, flare=.36, back=.62, z=z + 1.60)


def womb(k):
    """Womb of Stone: something royal petrified around its young."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0145, 48000
    creep(k, z, 0, 1.72, 1.72)
    core(k, [(0, .1, z + .1), (0, .1, z + .9), (0, 0, z + 1.7)])
    k.acts["writhe"]["body"] = .8
    k.acts.update(attack="lash", skill="erupt")
    k.acts["attack keys"] = [(.18, {"body": (-7, 0, 0), "arm0": (-10, 0, 14), "arm1": (-10, 0, -14)}, "out"), (.34, {"body": (15, 0, 0), "arm0": (24, 0, -10), "arm1": (24, 0, 10)}, "in"), (.5, {"body": (12, 0, 0), "arm0": (20, 0, -8), "arm1": (20, 0, 8)})]
    roots(k, z, .92, 8, .46, .135)
    with k.on("body"):
        with k.kind("torso", join=True):
            k.lathe([(.98, z), (1.12, z + .36), (1.14, z + .90), (.96, z + 1.48), (.62, z + 1.92), (.34, z + 2.14), (.26, z + 2.32)], "Stone", seg=14)
            dice = random.Random(3)
            for i in range(26):  # rough blocks in its skin
                a, h = math.tau * i / 26 * 3.0, .10 + 1.5 * (i / 26)
                r = 1.10 - max(0, h - .9) * .34
                if math.sin(a) < -.80 and .3 < h < 1.7:
                    continue
                k.box((.40, .24, .32), (math.cos(a) * r, math.sin(a) * r, z + h), "Stone", (dice.uniform(-12, 12), dice.uniform(-12, 12), math.degrees(a) + 90), .06)
            with k.cut():
                k.plate([(-.20, -.76), (.20, -.68), (.34, -.14), (.46, .28), (.20, .84), (.02, .66), (-.26, .88), (-.44, .32), (-.30, .04), (-.42, -.30)], .90, "Dark", (0, -1.06, z + 1.00), (-6, 0, 0), .03)
        with k.kind("sac", join=True):
            k.ball(.52, (0, -.42, z + .98), G, s=(1, .80, 1.45))
            for i in range(6):
                x = -.34 + i * .135
                k.tube([(x * 1.2, -.86, z + .36), (x + .07 * math.sin(i * 2), -.90, z + .80), (x * .9 - .05, -.88, z + 1.24), (x * .6, -.76, z + 1.62)], [.034, .026, .022, .014], F, 10)
        for i in range(5):  # ribs hugging it
            a = math.tau * (i + .5) / 5 + math.pi / 2
            c, s = math.cos(a), math.sin(a)
            rib(k, [(c * 1.64, s * 1.64, z), (c * 1.58, s * 1.58, z + .90), (c * 1.18, s * 1.18, z + 1.68), (c * .50, s * .50, z + 2.14)], .165, B, .25)
        for i in range(4):
            a = math.tau * (i + .5) / 4 + math.pi / 4
            if math.sin(a) > -.9:
                shell(k, a, 1.22, z, .42, 1.04, 5, S)
        for sx in (1, -1):
            eye(k, (sx * .66, -.80, z + 1.66), .115, (sx * .6, -1, .3), F)
    for i, sx in SIDES:  # stone arms folded over it
        sh = Vector((sx * .42, -.06, z + 2.0))
        k.bone("arm%d" % i, sh, "body.2")
        with k.on("arm%d" % i), k.kind("arm", sh, True):
            k.tube([sh, (sx * 1.02, -.52, z + 1.80), (sx * .86, -1.12, z + 1.36), (sx * .46, -1.26, z + 1.26)], [.17, .155, .125, .095], "Stone", 14)
            k.torus(.155, .040, (sx * .98, -.80, z + 1.60), "Stone", (50, 0, sx * -20))
            for t in range(4):
                k.tube([(sx * .46, -1.26, z + 1.36 - t * .075), (sx * .30, -1.34, z + 1.36 - t * .085), (sx * .16, -1.28, z + 1.31 - t * .085)], [.046, .040, .022], "Stone", 10)
    k.bone("head", (0, -.04, z + 2.24), "body.2")
    with k.at((0, -.16, z + 2.24), rx=12, s=1.62):
        skull(k, horns=0)
        with k.on("head"), k.at((0, .015, .345)):
            crest(k, "queen", "Team", .92, B)
    k.chain("cape", [(0, .20, z + 2.24), (0, .75, z + 1.6), (0, 1.18, z + .9)], "body.2")
    with k.on("cape"), k.kind("cloth", (0, .2, z + 2.2), True):
        k.drape([[(x * (.26 + .055 * i), .20 + 1.10 * (i / 13) ** .75 + .055 * math.cos(x * 11) * (.4 + i / 13), z + 2.26 - 1.62 * i / 13 + .03 * math.sin(x * 9) * i / 13) for x in (j / 12 - 1 for j in range(25))] for i in range(14)], "Team", .040)
    eggs(k, [(.64, -1.52, z, .11), (-.72, -1.50, z, .13), (1.50, -.60, z, .11), (-1.54, -.50, z, .12)])


def maggot_queen(k):
    """Queen of Maggots: two squares of appetite."""
    z = big_plinth(k, 1, 2)
    k.voxel, k.budget = .0095, 36000
    creep(k, z, 0, .72, 1.72)
    k.acts.update(attack="claws", skill="scream")
    path = [Vector(p) + Vector((0, 0, z)) for p in ((.10, 1.46, .20), (-.10, 1.12, .31), (.06, .70, .39), (0, .26, .43), (0, -.16, .52), (0, -.42, .80), (0, -.50, 1.12))]
    size = [.17, .29, .37, .41, .39, .32, .24]
    k.chain("body", [path[4], path[3], path[2], path[1]], "root")
    k.acts["writhe"] = {"body": 5}
    pts, rad = curve(path, size, 3)
    with k.on("body"), k.kind("body", join=True):
        for i, (p, r) in enumerate(zip(pts, rad)):  # segments like beads
            q = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            with k.along(p, p + q):
                k.torus(r * .74, r * .28, (0, 0, 0), "Belly" if i % 2 else F)
                k.ball(r * .92, (0, 0, 0), F, s=(1, 1, .6))
    with k.on("body"):
        for i in range(1, len(pts) - 5):
            p, r = pts[i], rad[i]
            for sx in (1, -1):
                k.tube([p + Vector((sx * r * .70, 0, -r * .55)), p + Vector((sx * r * 1.05, -.03, -r * .72)), p + Vector((sx * r * 1.12, -.05, z + .01 - p.z))], [.048, .036, .006], S, 12)
        for i in (3, 6, 9, 12):
            p, r = pts[i], rad[i]
            sac(k, p + Vector((r * .5 * (1 if i % 2 else -1), 0, r * .80)), .095, A, "body.%d" % min(3, max(0, 3 - i // 4)))
        for i in range(2, 13, 2):
            spike(k, pts[i] + Vector((0, 0, rad[i] * .92)), (0, .6, 1), .22, .046, "Team" if i % 4 else B)
    b = Body(k, z + .54, 1.04, 1.18, lean=20, root="root", raised=Vector((0, -.56, .10)))
    k.acts["body"] = "gown"
    egg_queen(k, b, 1.32, z)
    for i, sx in SIDES:
        e = b.hand(i, .34, -.22, .10)
        sh, el, ha = arm_joints(k, b, i, e, (sx, .5, .4))
        with k.on("arm%d" % i), k.kind("arm", sh, True):
            k.ball(.14, sh, F)
            limb(k, sh, el, .100, .074)
        with k.on("fore%d" % i), k.kind("arm", el, True):
            k.ball(.088, el, S)
            limb(k, el, ha, .084, .068)
        with k.on("hand%d" % i):
            scythe(k, ha, 1.18, -4, sx * -8)
        lo = sh + Vector((0, .02, -.20))  # a second pair of small arms
        grow(k, "t%d" % (20 + i), [lo, lo + Vector((sx * .26, -.08, -.16)), lo + Vector((sx * .18, -.36, -.14)), lo + Vector((sx * .04, -.44, .0))], [.060, .050, .038, .024], A, "chest", bones=3, much=7)
    cape(k, b, "Team", wide=.20, flare=.36, back=.52, z=z + .86)
    eggs(k, [(.54, -1.16, z, .095), (-.56, -.96, z, .11), (-.54, 1.36, z, .10), (.58, 1.10, z, .09)])


SPECIAL = {
    ("pawn", "supporter"): pod, ("pawn", "tanker"): flesh_mound,
    ("bishop", "supporter"): shrine, ("bishop", "tanker"): idol,
    ("knight", "supporter"): burrow, ("knight", "tanker"): den,
    ("rook", "supporter"): hive, ("rook", "tanker"): bastion, ("rook", "archer"): obelisk, ("rook", "fighter"): abomination,
    ("queen", "supporter"): brood_mother, ("queen", "tanker"): womb, ("queen", "fighter"): maggot_queen,
}


def hero(k, base, role):
    if (base, role) in SPECIAL:
        SPECIAL[base, role](k)
    elif base == "king" and role in ("supporter", "tanker"):
        throne_king(k, role)
    elif base == "knight":
        knight_host(k, role)
    else:
        host(k, base, role)


ALL = make_all(hero)
