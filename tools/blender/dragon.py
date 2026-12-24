"""Dragon Soul: lacquered armour laced with silk, jade, fire, and dragons of every size."""
import kit
from hero import *

kit.THEME = "dragon"
M, A, G, J, D, L, B, W = "DragonMain", "DragonAccent", "DragonGlow", "Jade", "DragonDeep", "Lacquer", "Bone", "Wood"
GREEN, FACE = "JadeSkin", "Ivory"
SUIT = "Leather"


# --- Ornaments

@part_of("sac")
def flame(k, loc, s=1.0, tongues=4, tall=1.0):
    """Fire: a bright heart and curling tongues, on a chain that flickers."""
    x, y, z = loc
    n = sum(c.startswith("fire") for c in k.chains)
    name = "fire%d" % n
    k.chain(name, [(x, y, z), (x, y, z + .26 * s * tall)], held(k))
    k.acts.setdefault("writhe", {})[name] = 9
    k.acts.setdefault("pulse", []).append(name + ".0")
    a0 = n * 1.7
    with k.on(name), k.whole():
        c, q = math.cos(a0) * s, math.sin(a0) * s
        k.tube([(x, y, z), (x + c * .03, y + q * .03, z + .14 * s), (x - c * .04, y - q * .04, z + .32 * s * tall), (x + c * .05, y + q * .05, z + .50 * s * tall), (x + c * .02, y + q * .02, z + .66 * s * tall)], [.075 * s, .135 * s, .095 * s, .045 * s, .004], G, 18)
        for i in range(tongues):
            a = math.tau * i / tongues + a0
            c, q = math.cos(a) * s, math.sin(a) * s
            h = (.30 + .10 * (i % 2)) * tall
            k.tube([(x + c * .05, y + q * .05, z + .02 * s), (x + c * .125, y + q * .125, z + .12 * s), (x + c * .105 - q * .03, y + q * .105 + c * .03, z + .24 * s), (x + c * .14 - q * .05, y + q * .14 + c * .05, z + (h + .06) * s)], [.050 * s, .060 * s, .040 * s, .004], "Fire", 12)


def silk(k, pts, w=.06, mat="Red", name="silk", side=(0, 0, 1), lazy=1.0):
    """A long ribbon that floats: it hangs on a chain."""
    pts = [Vector(p) for p in pts]
    n = sum(c.startswith("silk") for c in k.chains)
    name = "silk%d" % n
    k.chain(name, pts[:-1], held(k))
    k.acts.setdefault("lazy", {})[name] = lazy
    ps = curve(pts, [1] * len(pts), 5)[0]
    side = Vector(side).normalized()
    rows = []
    for i, p in enumerate(ps):
        t = i / (len(ps) - 1)
        half = w * (1 - .35 * t) * (1 if t < .9 else 1 - (t - .9) * 4)
        d = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized()
        up = (side - d * side.dot(d)).normalized()
        out = d.cross(up)
        up = up * math.cos(.7 * math.sin(t * 5)) + out * math.sin(.7 * math.sin(t * 5))
        rows.append([p + up * half * q + out * .15 * half * (1 - q * q) for q in (-1, -.5, 0, .5, 1)])
    with k.on(name), k.kind("cloth", pts[0], True):
        k.drape(rows, mat, .020)


@part_of("gear", True)
def knot(k, loc, s=1.0, mat="Red"):
    """A tied cord with two tassels."""
    x, y, z = loc
    for sx in (1, -1):
        k.torus(.042 * s, .012 * s, (x + sx * .045 * s, y, z + .008 * s), mat, (90, sx * 20, 0), s=(1.2, .8, 1))
        k.tube([(x, y - .008, z), (x + sx * .025 * s, y - .02, z - .06 * s), (x + sx * .030 * s, y - .02, z - .12 * s)], .009 * s, mat, 8)
        k.lathe([(.010 * s, 0), (.022 * s, -.02 * s), (.026 * s, -.08 * s), (.004, -.085 * s)], mat, (x + sx * .030 * s, y - .02, z - .12 * s), seg=14)
        k.torus(.018 * s, .006 * s, (x + sx * .030 * s, y - .02, z - .135 * s), A)
    k.ball(.026 * s, (x, y - .012, z), A)


def beads(k, centre, rx, ry, n, r, mat=W, big=J, drop=.0, tilt=0):
    """A string of prayer beads."""
    with k.at(centre, rx=tilt), k.kind("gear", join=True):
        for i in range(n):
            a = math.tau * i / n
            low = max(0, -math.sin(a)) ** 2
            k.ball(r * (1.45 if i % 6 == 0 else 1), (math.cos(a) * rx * (1 - .25 * low), math.sin(a) * ry, -low * drop), big if i % 6 == 0 else mat)


@part_of("weapon", True)
def lantern(k, p, s=1.0, mat=G, name=None):
    """A paper lantern that swings on its cord."""
    p = Vector(p)
    n = sum(c.startswith("lamp") for c in k.chains)
    name = "lamp%d" % n
    k.chain(name, [p + Vector((0, 0, .20 * s)), p], held(k))
    with k.on(name), k.whole():
        k.lathe([(.060 * s, -.13 * s), (.115 * s, -.10 * s), (.140 * s, -.03 * s), (.140 * s, .03 * s), (.115 * s, .10 * s), (.060 * s, .13 * s)], mat, p, seg=32)
        for i in range(5):
            q = (i - 2) * .046 * s
            k.torus(.146 * s * math.cos(q / s * 5.2), .0065 * s, p + Vector((0, 0, q)), W)
        for q in (-1, 1):
            k.cyl(.075 * s, .068 * s, .032 * s, p + Vector((0, 0, q * .135 * s - .016 * s)), W, seg=28, bevel=.006 * s)
            k.torus(.066 * s, .008 * s, p + Vector((0, 0, q * .150 * s)), A)
        k.tube([p + Vector((0, 0, .14 * s)), p + Vector((0, 0, .21 * s))], .010 * s, A, 8)
        k.tube([p - Vector((0, 0, .14 * s)), p - Vector((0, 0, .20 * s))], .008 * s, "Red", 8)
        k.lathe([(.010 * s, 0), (.024 * s, -.02 * s), (.030 * s, -.12 * s), (.004, -.125 * s)], "Red", p - Vector((0, 0, .20 * s)), seg=14)


def cloud(k, x, y, z, s, mat="Paper"):
    """A curl of mist close to the ground."""
    with k.kind("base", join=True):
        for dx, dy, r in ((0, 0, 1), (.8, .1, .72), (-.75, -.1, .66), (.2, .5, .6), (1.35, .0, .42)):
            k.ball(r * s * .5, (x + dx * s * .55, y + dy * s * .55, z + r * s * .22), mat, s=(1.15, 1.1, .72))
            k.torus(r * s * .24, s * .045, (x + dx * s * .55, y + dy * s * .55 - r * s * .46, z + r * s * .24), mat, (72, 0, 0), arc=300, start=40)


def scenery(k, z, rad, seed=1, wide=None, long=None):
    """Flagstones, leaves, a little moss."""
    dice = random.Random(seed)
    inside = lambda x, y: math.hypot(x, y) < rad if wide is None else abs(x) < wide and abs(y) < long and abs(x) + abs(y) < wide + long - .3
    area = rad * rad * 3 if wide is None else wide * long * 4
    spots = [(dice.uniform(-1, 1) * (wide or rad), dice.uniform(-1, 1) * (long or rad)) for _ in range(int(area * 9) + 6)]
    rocks(k, [(x, y, z, dice.uniform(.05, .11)) for x, y in spots[::4] if inside(x, y)], "Rock")
    with k.kind("base", join=True):
        for i, (x, y) in enumerate(spots):
            if inside(x, y) and i % 4:
                with k.at((x, y, z + .012), dice.uniform(-14, 14), dice.uniform(-14, 14), dice.uniform(0, 360)):
                    k.plate([(-.022, -.03), (0, -.05), (.022, -.03), (.026, .01), (0, .055), (-.026, .01)], .014, dice.choice(("Red", A, "Red", L)), r=(90, 0, 0), bevel=.003)


# --- Dragons

def dragon_head(k, s=1.0, mat=M, head="mhead", jaw=None, open_=16, horn=B, mane="Team", whiskers=False, eyes=G):
    """Head that looks along -Y; the origin is where it meets the neck. The jaw hangs on a bone
    if `jaw` names one."""
    soft = kit.sculpt.kind_of(mat, "")
    with k.on(head), k.kind("head", join=True), k.at(s=s), k.fine():
        k.ball(.172, (0, -.03, .070), mat, s=(.98, 1.15, .86))
        k.tube([(0, -.06, .07), (0, -.28, .078), (0, -.48, .040), (0, -.66, .010)], [.150, .122, .094, .074], mat, 24)
        k.ball(.082, (0, -.665, .018), mat, s=(1.10, .74, .74))
        for sx in (1, -1):
            k.tube([(sx * .075, .05, .165), (sx * .140, -.10, .185), (sx * .128, -.25, .150), (sx * .060, -.40, .105)], [.036, .046, .034, .012], mat, 14)  # brow
            k.tube([(sx * .130, .06, .03), (sx * .160, -.09, .010), (sx * .118, -.28, -.005), (sx * .080, -.48, -.030)], [.046, .054, .036, .022], mat, 14)  # cheek
            k.tube([(sx * .092, -.26, -.030), (sx * .086, -.48, -.052), (sx * .066, -.64, -.052), (0, -.735, -.034)], [.022, .023, .023, .024], A if mat != A else mat, 12)  # lip
            k.ball(.036, (sx * .046, -.705, .052), mat)
            for i in range(6):
                y = -.34 - i * .062
                big = 1.9 if i == 4 else 1.0
                spike_(k, (sx * (.086 - .004 * max(0, i - 2)), y, -.062), (sx * .10, -.08, -1), .056 * big, .0145 * (big ** .5))
        spike_(k, (0, -.63, .075), (0, -.25, 1), .10, .026, horn)
        with k.cut(soft):
            for sx in (1, -1):
                k.ball(.018, (sx * .052, -.738, .056), "Dark", s=(1, 1, .8))
                k.ball(.050, (sx * .138, -.205, .108), "Dark", s=(.7, 1.15, .72))
    with k.on(head), k.at(s=s):
        with k.kind("sac"):
            for sx in (1, -1):
                k.ball(.036, (sx * .118, -.205, .108), eyes)
        with k.kind("spike", (0, .05 * s, .15 * s), True):
            for sx in (1, -1):
                main = [(sx * .085, .04, .165), (sx * .150, .20, .285), (sx * .195, .42, .330), (sx * .165, .62, .440)]
                k.tube(main, [.054, .046, .031, .004], horn, 16)
                for i in range(6):
                    t = .10 + i * .11
                    p = Vector(main[0]).lerp(Vector(main[1]), t * 3) if t < 1 / 3 else Vector(main[1]).lerp(Vector(main[2]), t * 3 - 1)
                    with k.along(p, p + Vector((sx * .05, .21, .06))):
                        k.torus(.052 - .020 * t, .0085, (0, 0, 0), horn)
                k.tube([(sx * .135, .06, .10), (sx * .215, .20, .125), (sx * .250, .35, .200)], [.032, .024, .003], horn, 12)
                for i in range(3):  # fins behind the cheek
                    k.tube([(sx * .135, .05 - i * .01, .040 - i * .055), (sx * (.225 + .02 * i), .17, .035 - i * .075), (sx * (.27 + .02 * i), .30, .055 - i * .10)], [.030, .021, .003], A if mat != A else L, 10)
        if mane:  # hair behind the horns
            with k.kind("cloth", (0, .1 * s, .1 * s), True):
                for i in range(9):
                    a = math.radians(-20 + i * 27.5)
                    c, q = math.cos(a), math.sin(a)
                    k.tube([(c * .10, .08, .08 + q * .09), (c * .20, .22, .10 + q * .19), (c * .23, .40, .08 + q * .21 - .02), (c * .20, .56, .14 + q * .23)], [.044, .050, .034, .004], mane, 10)
    if whiskers:
        for i, sx in SIDES:
            with k.at(s=s):
                pts = [(sx * .070, -.66, -.005), (sx * .24, -.74, .03), (sx * .36, -.58, -.05), (sx * .42, -.36, -.02), (sx * .52, -.20, -.12)]
                name = "whisk%d" % sum(c.startswith("whisk") for c in k.chains)
                k.chain(name, pts[:3], head)
                k.acts.setdefault("writhe", {})[name] = 7
                with k.on(name), k.kind("spike", pts[0], True):
                    k.tube(pts, [.018, .015, .012, .008, .003], A if mat != A else L, 10)
    with k.on(jaw or head), k.kind("head", join=True), k.at(s=s), k.at((0, -.02, -.030), rx=open_), k.fine():
        k.tube([(0, .0, -.045), (0, -.22, -.075), (0, -.44, -.070), (0, -.62, -.050)], [.092, .078, .060, .040], mat, 20)
        for sx in (1, -1):
            k.tube([(sx * .122, .03, .010), (sx * .118, -.12, -.040), (sx * .080, -.38, -.045), (sx * .050, -.58, -.030), (0, -.645, -.026)], [.036, .034, .025, .022, .024], mat, 12)
            for i in range(5):
                spike_(k, (sx * (.082 - .007 * i), -.32 - i * .066, -.028), (sx * .1, -.1, 1), .048 * (1.7 if i == 4 else 1), .013)
            k.tube([(sx * .03, -.56, -.085), (sx * .06, -.60, -.16), (sx * .05, -.54, -.24)], [.022, .018, .003], A if mat != A else mat, 8)
        k.tube([(0, -.56, -.090), (0, -.62, -.18), (0, -.56, -.30)], [.028, .024, .003], A if mat != A else mat, 8)
        k.tube([(0, -.12, .000), (0, -.34, -.012), (0, -.50, -.002), (0, -.60, .040)], [.036, .036, .026, .006], "Red", 12)


@part_of("spike", True)
def spike_(k, p, way, ln, r, mat=B, bend=(0, 0, 0)):
    """A tooth, claw or thorn with a swollen root."""
    p, way = Vector(p), Vector(way).normalized()
    k.tube([p - way * r * .6, p + way * ln * .30 + Vector(bend) * .2, p + way * ln * .68 + Vector(bend) * .6, p + way * ln + Vector(bend)], [r * 1.12, r * .82, r * .42, .003], mat, 12)


def fins(k, pts, sizes, mats, lean=.7, wide=.75):
    """Plates that stand along a back: each a curved blade with a rib."""
    for i, (p, s) in enumerate(zip(pts, sizes)):
        p = Vector(p)
        with k.kind("spike"), k.at(p, rx=-18):
            k.plate([(-.30 * s * wide, -.08 * s), (.34 * s * wide, -.08 * s), (.52 * s * wide, .34 * s), (.86 * s * lean, .98 * s), (.30 * s * wide, .72 * s), (-.10 * s * wide, .38 * s)], .10 * s, mats[i % len(mats)], r=(0, 0, 90), bevel=.020 * s)
            k.tube([(0, .02 * s, -.04 * s), (0, .20 * s, .46 * s), (0, .74 * s * lean, .92 * s)], [.070 * s, .046 * s, .008], A, 8)


def belly(k, pts, rad, mat="Belly"):
    """Overlapping scutes along the underside: pts are on the skin, rad the half width there."""
    with k.kind("body", join=True):
        for (p, r), (q, _) in zip(zip(pts, rad), zip(pts[1:] + [pts[-1] * 2 - pts[-2]], rad)):
            with k.along(p, q, (0, 0, -1)):
                k.ball(r, (0, 0, 0), mat, s=(1, .42, .62))


def dragon_leg(k, i, hip, foot, bone, r, mat=M, pole=1, size=1.0, hang="barrel", toes=3, fur="Team"):
    """A heavy, clawed leg."""
    hip, j, heel, foot = quad_joints(k, i, hip, foot, bone, pole, size, hang)
    sx = 1 if hip.x > 0 else -1
    with k.on("q%d" % i), k.kind("legs", hip, True):
        k.ball(r * 1.42, hip, mat, s=(.86, 1.12, 1.15))
        k.tube([hip, hip.lerp(j, .4), j], [r * 1.36, r * 1.12, r * .72], mat, 22)
    with k.on("q%db" % i), k.kind("legs", j, True):
        k.ball(r * .78, j, mat)
        k.tube([j, j.lerp(heel, .35), heel], [r * .74, r * .72, r * .46], mat, 20)
        for q in (-1, 0, 1):  # hair at the elbow
            k.tube([j + Vector((q * r * .3, -pole * r * .3, .0)), j + Vector((q * r * .8, pole * r * 1.0, r * .5)), j + Vector((q * r * 1.0, pole * r * 2.1, r * .9))], [r * .40, r * .30, .003], fur, 10)
    with k.on("q%dc" % i), k.kind("legs", heel, True):
        k.tube([heel, foot + Vector((0, .04, .12)) * size, foot + Vector((0, -.05, .065)) * size], [r * .48, r * .48, r * .66], mat, 18)
        spike_(k, heel + Vector((0, r * .3, 0)), (0, 1, .1), .13 * size, .030 * size)
        for q in range(toes):
            t = q - (toes - 1) / 2
            a = foot + Vector((t * .07, -.05, .060)) * size
            e = foot + Vector((t * .13, -.20 + abs(t) * .03, .046)) * size
            k.tube([a, a.lerp(e, .5) + Vector((0, 0, .035)) * size, e], [r * .38, r * .36, r * .28], mat, 14)
            k.tube([e, e + Vector((t * .02, -.06, .020)) * size, e + Vector((t * .03, -.14, -.036)) * size], [r * .25, r * .17, .003], B, 12)


def pinion(k, i, root, elbow, wrist, tips, tail, mat="Team", bone_=M, thick=.030, parent=None, size=1.0):
    """A dragon's wing: arm, fingers and the skin between them. `tips` are the ends of the
    fingers, `tail` is where the skin meets the body."""
    root, elbow, wrist, tail = (Vector(v) for v in (root, elbow, wrist, tail))
    tips = [Vector(t) for t in tips]
    name = "wing%d" % i
    k.chain(name, [root, elbow, wrist], parent or held(k))
    k.acts.setdefault("lazy", {})[name] = .55
    sag = Vector((0, 1, 0))
    fingers = []
    for t in tips:
        mid = wrist.lerp(t, .5) + (wrist - elbow).normalized() * (t - wrist).length * .10
        fingers.append(curve([wrist, mid, t], [1, 1, 1], 6)[0])
    fingers.append(curve([wrist, elbow + (tail - elbow) * .22, tail], [1, 1, 1], 6)[0])
    with k.on(name):
        with k.kind("wing", root, True):
            for a, b in zip(fingers, fingers[1:]):
                rows = []
                for r, (p, q) in enumerate(zip(a, b)):
                    t = r / (len(a) - 1)
                    row = []
                    for c in range(9):
                        u = c / 8
                        v = p.lerp(q, u)
                        hang = math.sin(math.pi * u)
                        v = v + (wrist - v) * .24 * hang * t ** 3 + sag * .10 * size * hang * t
                        row.append(v)
                    rows.append(row)
                k.drape(rows[1:], mat, thick)
        with k.kind("wing", root, True):
            k.tube([root, root.lerp(elbow, .5) + Vector((0, -.03, .02)), elbow], [.105 * size, .082 * size, .062 * size], bone_, 16)
            k.tube([elbow, elbow.lerp(wrist, .5) + Vector((0, -.02, .02)), wrist], [.066 * size, .056 * size, .052 * size], bone_, 16)
            k.ball(.070 * size, elbow, bone_)
            k.ball(.062 * size, wrist, bone_)
            for f in fingers[:-1]:
                k.tube([f[0], f[len(f) // 2], f[-1]], [.046 * size, .034 * size, .012], L, 14)
            up = (wrist - tail).normalized()
            spike_(k, wrist, up + Vector((0, -.5, .4)), .22 * size, .036 * size)
            spike_(k, elbow, up + Vector((0, .6, .2)), .14 * size, .028 * size)


def drake(k, z, mat=M, slim=1.0, mane="Team", role=""):
    """Riding dragon, 3.3 long; the saddle is at z + 1.16."""
    k.acts["body"] = "rider"
    k.bone("barrel", (0, .20, z + .92))
    back = [(0, 1.10, z + .88), (0, .62, z + .98), (0, .06, z + .92), (0, -.44, z + .98), (0, -.66, z + 1.06)]
    with k.on("barrel"):
        with k.kind("body", join=True):
            k.tube(back, [q * slim for q in (.20, .325, .300, .345, .285)], mat, 32)
            for sx in (1, -1):
                k.ball(.21 * slim, (sx * .17, -.46, z + .98), mat, s=(.8, 1.05, 1.25))
                k.ball(.23 * slim, (sx * .16, .78, z + .94), mat, s=(.8, 1.15, 1.15))
        belly(k, [Vector((0, .84 - i * .125, z + .98 - .315 * slim + .06 * (i / 11 - .5) ** 2 + (.10 * max(0, i - 8) / 3))) for i in range(12)], [(.12 + .10 * math.sin(math.pi * (i + 1) / 14)) * slim for i in range(12)])
    neck = [Vector(p) for p in ((0, -.60, z + 1.06), (0, -.92, z + 1.18), (0, -1.05, z + 1.42), (0, -1.08, z + 1.62))]
    k.chain("neck", neck[:3], "barrel")
    with k.on("neck"):
        with k.kind("body", join=True):
            k.tube(neck, [q * slim for q in (.27, .205, .160, .140)], mat, 28)
            for i in range(9):
                t = i / 8
                p = neck[0].lerp(neck[1], t * 3) if t < 1 / 3 else neck[1].lerp(neck[2], t * 3 - 1) if t < 2 / 3 else neck[2].lerp(neck[3], t * 3 - 2)
                rr = (.25 - .13 * t) * slim
                k.ball(rr * .80, p + Vector((0, -rr * .74, -rr * .20)), "Belly", s=(1, .52, .42), r=(-22 + 20 * t, 0, 0))
    k.bone("mhead", neck[3], "neck.2")
    with k.at((0, -1.10, z + 1.65), rx=14, s=1.02):
        k.bone("mjaw", (0, -.02, -.03), "mhead")
        dragon_head(k, 1, mat, "mhead", "mjaw", 14, mane=mane, whiskers=True)
    tail = [(0, 1.06, z + .90), (.06, 1.36, z + .74), (.26, 1.58, z + .72), (.40, 1.58, z + 1.02), (.26, 1.50, z + 1.34)]
    k.chain("tail", tail[:4], "barrel")
    k.acts.setdefault("writhe", {})["tail"] = 5
    with k.on("tail"), k.kind("body", join=True):
        k.tube(tail, [q * slim for q in (.20, .145, .105, .075, .035)], mat, 24)
        for i in range(7):  # tuft
            a = math.tau * i / 7
            e = Vector(tail[-1])
            k.tube([e + Vector((0, 0, -.05)), e + Vector((math.cos(a) * .09, math.sin(a) * .09, .08)), e + Vector((math.cos(a) * .07 - .06, math.sin(a) * .07, .26 + .05 * (i % 2)))], [.034, .044, .003], mane, 10)
    for i, (sx, end) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        y = -.48 if end < 0 else .82
        off = -.12 if sx * end > 0 else .04
        dragon_leg(k, i, (sx * .25 * slim, y, z + .92), (sx * .40, y + (-.12 if end < 0 else .10) + off, z), .43, .135 * slim, mat, 1 if end < 0 else -1, 1.0, fur=mane)
    with k.on("neck"):
        fins(k, [(0, -.70, z + 1.34), (0, -.82, z + 1.50)], (.18, .18), (A, "Team"))
    with k.on("barrel"):
        fins(k, [(0, .74, z + 1.24), (0, .92, z + 1.14)], (.26, .22), ("Team", A))
    with k.on("tail"):
        fins(k, [(.02, 1.14, z + 1.02), (.08, 1.34, z + .86)], (.18, .15), (A, "Team"))
    return z + 1.23


# --- The warrior

@part_of("head", True)
def helm(k, base, role):
    """Head at the origin, about .34 high: a sage's ivory mask or a warrior's helmet."""
    sage = base in ("bishop", "queen")
    with k.fine():
        k.ball(.150, (0, .005, .130), FACE if sage else SUIT, s=(.90, 1.0, 1.12))
        if sage:
            k.tube([(0, -.118, .055), (0, -.128, .085)], [.052, .062], FACE, 16)  # chin
            k.tube([(0, -.140, .185), (0, -.158, .150), (0, -.168, .122)], [.012, .015, .020], FACE, 10)  # nose
            for sx in (1, -1):
                k.tube([(sx * .024, -.146, .200), (sx * .062, -.142, .209), (sx * .106, -.110, .194)], [.009, .010, .006], FACE, 10)
                k.ball(.040, (sx * .062, -.100, .122), FACE, s=(1, .9, 1.1))
            k.tube([(-.030, -.146, .086), (0, -.156, .080), (.030, -.146, .086)], [.008, .013, .008], "Red", 8)
            with k.cut(kit.sculpt.kind_of(FACE, "")):
                for sx in (1, -1):
                    k.ball(.026, (sx * .056, -.152, .166), "Dark", s=(1.25, 1, .52), r=(0, sx * -12, 0))
        else:  # a snarling iron face
            k.box((.215, .115, .120), (0, -.095, .060), L, (6, 0, 0), .030, (.94, .9))
            k.tube([(0, -.150, .165), (0, -.180, .140), (0, -.196, .108)], [.016, .021, .028], L, 12)
            for sx in (1, -1):
                k.tube([(sx * .022, -.172, .108), (sx * .075, -.158, .090), (sx * .100, -.120, .045)], [.016, .022, .012], L, 10)
                k.tube([(sx * .018, -.186, .078), (sx * .070, -.172, .072), (sx * .125, -.150, .090)], [.012, .016, .003], "Paper", 8)  # moustache
                spike_(k, (sx * .040, -.158, .030), (0, -.15, 1), .050, .011)
                spike_(k, (sx * .018, -.162, .052), (0, -.1, -1), .032, .009)
                k.ball(.018, (sx * .118, -.105, .060), A)
            with k.cut():
                k.box((.115, .06, .026), (0, -.170, .040), "Dark", bevel=.008)
    with k.kind("sac"):
        for sx in (1, -1):
            k.ball(.021, (sx * .057, -.128 if sage else -.134, .167), G, s=(1.35, .8, .6), r=(0, sx * -14, 0))
    if base == "bishop":  # a wide woven hat under the mitre
        k.lathe([(.360, .170), (.372, .182), (.300, .232), (.200, .285), (.110, .330), (.05, .345)], W, seg=48)
        for r_, zz in ((.330, .211), (.268, .252), (.205, .285), (.145, .315)):
            k.torus(r_, .0085, (0, 0, zz), W)
        k.torus(.366, .014, (0, 0, .178), A)
        for sx in (1, -1):
            k.tube([(sx * .150, -.03, .215), (sx * .135, -.10, .10), (sx * .04, -.150, .020)], .008, "Red", 8)
        if role in ("supporter", "tanker"):  # beard
            with k.kind("cloth", join=True):
                for q in (-2, -1, 0, 1, 2):
                    k.tube([(q * .024, -.135, .062), (q * .032, -.185, -.04), (q * .022, -.180, -.16 + abs(q) * .03), (q * .012 + .01, -.165, -.26 + abs(q) * .05)], [.022, .027, .020, .003], "Paper", 10)
        with k.at((0, 0, .350)):
            crest(k, base, "Team", .80, A)
        return
    if base == "queen":  # hair put up with golden pins
        k.ball(.165, (0, .040, .165), "Horse", s=(.98, .96, 1.0))
        k.ball(.090, (0, .115, .300), "Horse", s=(1.1, .9, .9))
        for sx in (1, -1):
            k.tube([(sx * .130, -.045, .250), (sx * .150, -.040, .130), (sx * .135, -.030, .000), (sx * .145, -.035, -.10)], [.030, .028, .024, .004], "Horse", 12)
            for i in range(3):
                a = math.radians(24 + i * 24)
                e = Vector((sx * math.cos(a) * .30, .10, .235 + math.sin(a) * .16))
                k.tube([(sx * .08, .11, .270), e], [.009, .007], A, 8)
                k.ball(.021, e, J if i % 2 else A)
            k.tube([(sx * .30, .10, .285), (sx * .305, .10, .20)], .005, A, 6)
            k.ball(.015, (sx * .305, .10, .19), "Red")
        with k.at((0, .0, .335)):
            crest(k, base, "Team", .92, A)
        return
    # Ridged bowl, peak, neck guard of laced plates
    k.lathe([(.176, .165), (.186, .200), (.170, .280), (.110, .335), (.03, .352)], L, seg=48)
    for i in range(12):
        a = math.tau * i / 12
        c, s = math.cos(a), math.sin(a)
        k.tube([(c * .186, s * .186, .195), (c * .172, s * .172, .280), (c * .110, s * .110, .338)], .0085, A if i % 3 == 0 else L, 8)
    k.torus(.184, .013, (0, 0, .176), A)
    k.drape([[(math.cos(a) * r, math.sin(a) * r - .01, .186 - (r - .17) * .55) for a in (math.radians(-90 + q * 13) for q in range(-5, 6))] for r in (.175, .210, .245)], L, .018)
    for row in range(3):
        r0, zz = .195 + row * .034, .150 - row * .058
        rows = [[(math.cos(a) * r, math.sin(a) * r, zz - .062 * t) for a in (math.radians(-28 + 236 * q / 20) for q in range(21))] for t, r in ((0, r0), (.5, r0 + .014), (1, r0 + .036))]
        k.drape(rows, "Team" if row % 2 == 0 else L, .017)
        k.line([(p[0] * 1.02, p[1] * 1.02, p[2] + .002) for p in rows[-1]], .0085, A)
        for q in range(9):
            a = math.radians(-20 + 220 * q / 8)
            k.tube([(math.cos(a) * (r0 + .030), math.sin(a) * (r0 + .030), zz - .020), (math.cos(a) * (r0 + .046), math.sin(a) * (r0 + .046), zz - .070)], .0065, "Red", 6)
    for sx in (1, -1):  # turned-back wings with a sign
        k.tube([(sx * .185, -.085, .150), (sx * .235, -.110, .175), (sx * .262, -.075, .215)], [.040, .046, .022], A, 12)
        horn = [(sx * .070, -.165, .225), (sx * .165, -.195, .300), (sx * .235, -.165, .425), (sx * .205, -.120, .545 if base != "king" else .60)]
        k.tube(horn, [.026, .030, .024, .004], A, 14)
    k.ball(.036, (0, -.196, .232), J)
    k.torus(.040, .010, (0, -.196, .232), A, (78, 0, 0))
    with k.at((0, 0, .345)):
        crest(k, base, "Team", .92, A)


def lamellar(k, bands, squash=(1, .82, 1), n=22, lace="Red", at=(0, 0, 0)):
    """Rings of narrow plates laced on top of each other: [(top radius, low radius, top z, low z, material)]."""
    with k.at(at, s=squash):
        for i, (r0, r1, z0, z1, mat) in enumerate(bands):
            k.lathe([(r0 - .030, z0), (r0, z0), (r1, z1 + .008), (r1, z1), (r1 - .030, z1)], mat, seg=48)
            with k.cut():
                for j in range(n):
                    a = math.tau * (j + .5 * (i % 2)) / n
                    k.box((.05, .0065, (z0 - z1) * .96), (math.cos(a) * r1 * 1.0, math.sin(a) * r1 * 1.0, (z0 + z1) / 2), "Dark", (0, 0, math.degrees(a)), 0)
            if i:
                for j in range(n // 2):
                    a = math.tau * (2 * j + .5 + .5 * (i % 2)) / n
                    for d in (-.028, .028):
                        c, s = math.cos(a + d), math.sin(a + d)
                        k.tube([(c * (r0 + .004), s * (r0 + .004), z0 + .022), (c * (r0 + .012), s * (r0 + .012), z0 + .002), (c * (r0 + .006), s * (r0 + .006), z0 - .020)], .0060, lace, 6)


@part_of("torso")
def cuirass(k, b):
    w, h = b.w, b.h
    with b.on_hips(), k.kind("body"):
        k.ball(.165 * w, (0, .01, 0), SUIT, s=(1.12, .88, .86))
    with k.on("chest"), k.kind("body", join=True):
        k.tube([b.hip, b.waist, b.chest], [.150 * w, .140 * w, .19 * w], SUIT, 26)
    with b.on_chest():
        with k.kind("torso", join=True):
            lamellar(k, [((.262 - .012 * i) * w if i < 2 else (.246 - .020 * (i - 1)) * w, (.270 - .014 * i) * w if i < 2 else (.258 - .020 * (i - 1)) * w, (.085 - i * .062) * h, (.018 - i * .062) * h, "Team" if i % 2 else L) for i in range(4)], (1.04, .80, 1))
            with k.at(s=(1.04, .80, 1)):
                k.lathe([(.262 * w, .080 * h), (.268 * w, .100 * h), (.225 * w, .155 * h), (.150 * w, .185 * h)], L, seg=48)
                k.torus(.267 * w, .012, (0, 0, .092 * h), A)
            for sx in (1, -1):  # straps
                k.tube([(sx * .135 * w, -.185 * w, .10 * h), (sx * .150 * w, -.10 * w, .190 * h), (sx * .150 * w, .08 * w, .190 * h), (sx * .135 * w, .185 * w, .10 * h)], [.026, .030, .030, .026], "Leather", 12)
                k.ball(.018, (sx * .138 * w, -.205 * w, .108 * h), A)
        with k.kind("gear", join=True), k.at((0, -.226 * w, .055 * h), rx=-8, s=w):  # dragon mirror
            k.lathe([(.094, 0), (.100, .010), (.094, .022), (.080, .018), (.03, .026)], A, (0, 0, 0), (90, 0, 0), 32)
            k.ball(.046, (0, -.022, 0), J, s=(1, .6, 1))
            pts = [(math.cos(a) * .070, -.028, math.sin(a) * .070) for a in (math.radians(q) for q in range(-40, 250, 29))]
            k.tube(pts, [.006, .010, .013, .014, .014, .014, .013, .012, .010, .015], A, 8)
        with k.kind("torso", join=True), k.at((0, .01, .165 * h), s=(1.05, .92, 1)):  # collar
            k.lathe([(.155 * w, -.02), (.172 * w, .02), (.150 * w, .070), (.130 * w, .070)], L, seg=36)
            k.torus(.150 * w, .010, (0, 0, .070), A)
    with k.on("head"), k.kind("body", join=True):
        k.tube([b.neck - b.up * .06, b.neck + b.up * .04 * h + Vector((0, -.01, .02))], [.088 * w, .078 * w], SUIT, 20)
    sash(k, b)


def sash(k, b, mat="Team"):
    """A wide belt of twisted silk, knotted in front."""
    w, h = b.w, b.h
    with k.on("hips"), k.kind("cloth", join=True), k.at(b.waist - b.up * .035 * h, rx=b.lean * .6, s=(1.06, .86, 1)):
        for i in range(3):
            k.torus(.176 * w, .024, (0, 0, (i - 1) * .030), mat if i != 1 else A, (3 * (i - 1), 4 * (i - 1), 0))
    with k.on("hips"):
        knot(k, b.waist - b.up * .035 * h + Vector((0, -.190 * w, 0)), 1.15 * w, "Red")


@part_of("shoulder")
def sode(k, b, rows=4, s=1.0, alt=("Team", L)):
    """Broad shoulder guards of laced rows. They hang on the arms."""
    w = b.w * s
    for i, sx in SIDES:
        p = b.sh[i]
        k.bone("pad%d" % i, p, "arm%d" % i if "arm%d" % i in k.bones else "chest")
        with k.on("pad%d" % i), k.kind("shoulder", join=True), k.at((p.x + sx * .030 * w, p.y, p.z + .055 * w), 0, sx * -10, b.twist):
            k.shell(.135 * w, 4, 90, thick=.026, mat=alt[1], loc=(sx * -.030 * w, 0, -.085 * w), s=(1.0, 1.14, .98))
            k.torus(.135 * w, .011, (sx * -.030 * w, 0, -.078 * w), A, s=(1, 1.14, 1))
            k.ball(.024, (sx * -.030 * w, 0, .050 * w), A, s=(1, 1, .7))
            for r in range(rows):
                lines = []
                for t in (0, .5, 1):
                    out = (.072 + .024 * r + .032 * t) * w
                    zz = -.030 * w - (r * .070 + .080 * t) * w
                    half = (.170 + .008 * r) * w
                    lines.append([(sx * (out + .055 * w * (1 - q * q)), half * q, zz) for q in (v / 5 - 1 for v in range(11))])
                k.drape(lines, alt[r % len(alt)], .022)
                k.line([(p_[0] + sx * .010, p_[1], p_[2] + .002) for p_ in lines[-1]], .0095, A)
                if r:
                    for q in range(5):
                        y = (q - 2) * .070 * w
                        for d in (-.010, .010):
                            u = (y + d) / (.17 * w)
                            x = (.072 + .024 * r) * w + .055 * w * (1 - u * u)
                            k.tube([(sx * (x + .010), y + d, .018 - (r * .070 + .03) * w), (sx * (x + .021), y + d, -.010 - (r * .070 + .03) * w), (sx * (x + .023), y + d, -.036 - (r * .070 + .03) * w)], .0060, "Red", 6)


def legs(k, b):
    """Wide trousers tied below the knee, splint greaves and turned-up boots."""
    w = b.w
    for (i, sx), (hip, knee, ankle) in zip(SIDES, leg_joints(k, b)):
        with k.on("leg%d" % i), k.kind("cloth", hip, True):
            k.tube([hip, hip.lerp(knee, .35), hip.lerp(knee, .8), knee], [.118 * w, .142 * w, .135 * w, .100 * w], D, 26)
            for q in range(6):  # folds
                a = math.tau * q / 6
                with k.along(hip, knee) as ln:
                    k.tube([(math.cos(a) * .115 * w, math.sin(a) * .115 * w, .05), (math.cos(a + .2) * .142 * w, math.sin(a + .2) * .142 * w, ln * .45), (math.cos(a) * .112 * w, math.sin(a) * .112 * w, ln * .95)], [.014, .022, .014], D, 8)
        with k.on("shin%d" % i), k.kind("legs", knee, True), k.along(knee, ankle) as ln:
            k.cyl(.066 * w, .056 * w, ln, (0, 0, 0), SUIT, seg=20)
            with k.at((0, -.052 * w, .0), rx=6):  # knee plate
                k.plate([(-.070, -.05), (0, -.085), (.070, -.05), (.078, .02), (0, .092), (-.078, .02)], .038, "Team", bevel=.012)
                k.lathe([(.034, 0), (.026, .014), (.004, .024)], A, (0, -.018, 0), (90, 0, 0), 18)
            k.lathe([(.078 * w, .22 * ln), (.098 * w, .30 * ln), (.104 * w, .52 * ln), (.090 * w, .86 * ln), (.096 * w, .92 * ln), (.080 * w, .93 * ln)], L, seg=34)
            for q in range(5):
                a = math.radians(-90 + (q - 2) * 32)
                k.tube([(math.cos(a) * .100 * w, math.sin(a) * .100 * w, .32 * ln), (math.cos(a) * .110 * w, math.sin(a) * .110 * w, .54 * ln), (math.cos(a) * .096 * w, math.sin(a) * .096 * w, .84 * ln)], [.010, .012, .008], A if q % 2 == 0 else L, 8)
            for t in (.42, .72):
                k.torus((.108 if t < .5 else .101) * w, .0085, (0, 0, t * ln), "Red")
        with k.on("foot%d" % i), k.kind("legs", ankle, True), k.at(b.feet[i], rz=-sx * 10, s=w):
            k.box((.165, .32, .036), (0, -.045, .020), SUIT, bevel=.012)
            k.ball(.092, (0, -.115, .056), L, s=(.94, 1.15, .70))
            k.box((.140, .20, .110), (0, .005, .080), L, bevel=.036, taper=(.80, .74))
            k.tube([(0, -.190, .050), (0, -.250, .066), (0, -.262, .115)], [.040, .026, .004], A, 14)
            k.torus(.090, .010, (0, -.130, .046), A, arc=180, start=180, s=(1, 1.20, 1))
            k.torus(.075, .010, (0, .015, .128), "Red")


def arm(k, b, i, hand, hint=None, rod=None, sleeve=False, claws=None, open_=False, s=1.0):
    """Silk sleeve, splinted forearm and a gloved hand; sages have wide sleeves."""
    sh, e, hand = arm_joints(k, b, i, hand, hint)
    w = b.w * s
    silk_ = "Team" if sleeve else D
    with k.on("arm%d" % i), k.kind("cloth", sh, True):
        k.ball(.098 * w, sh, silk_)
        k.tube([sh, sh.lerp(e, .5), e], [.090 * w, .100 * w, .080 * w], silk_, 22)
        with k.along(sh, e) as ln:
            for q in range(4):
                a = math.tau * q / 4 + .5
                k.tube([(math.cos(a) * .082 * w, math.sin(a) * .082 * w, .02), (math.cos(a + .4) * .098 * w, math.sin(a + .4) * .098 * w, ln * .5), (math.cos(a) * .076 * w, math.sin(a) * .076 * w, ln * .95)], [.010, .016, .010], silk_, 8)
    with k.on("fore%d" % i), k.along(e, hand, (0, -1, .2)) as ln:
        if sleeve:
            with k.kind("arm", join=True):
                k.cyl(.050 * w, .042 * w, ln, (0, 0, 0), SUIT, seg=18)
            with k.kind("cloth", join=True):
                low = k.stack[-1].to_3x3().inverted() @ Vector((0, 0, -1))  # the bag hangs down
                low = Vector((low.x, low.y, 0))
                low = low.normalized() if low.length > .2 else Vector((0, 1, 0))
                rows = []
                for q in range(9):
                    t = q / 8
                    r_ = (.078 + .075 * t ** 1.3) * w
                    row = []
                    for a in (math.tau * v / 40 for v in range(41)):
                        d = Vector((math.cos(a), math.sin(a), 0))
                        drop = max(0, d.dot(low)) ** 1.5 * .30 * w * t ** 1.4
                        row.append(d * r_ * (1 + .05 * t * math.sin(a * 7)) + low * drop + Vector((0, 0, ln * (.92 * t + .02))))
                    rows.append(row)
                k.drape(rows, silk_, .020)
                k.drape([[p + Vector((0, 0, d)) for p in rows[-1]] for d in (-.030, -.008, .012)], A, .030)
        else:
            with k.kind("arm", join=True):
                k.ball(.078 * w, (0, 0, 0), SUIT)
                k.lathe([(.060 * w, .06 * ln), (.084 * w, .18 * ln), (.088 * w, .42 * ln), (.070 * w, .86 * ln), (.076 * w, .92 * ln)], L, seg=30)
                for q in range(6):
                    a = math.tau * q / 6
                    k.tube([(math.cos(a) * .086 * w, math.sin(a) * .086 * w, .18 * ln), (math.cos(a) * .093 * w, math.sin(a) * .093 * w, .42 * ln), (math.cos(a) * .076 * w, math.sin(a) * .076 * w, .84 * ln)], .0085, A if q % 2 else "Team", 8)
                k.torus(.080 * w, .011, (0, 0, .90 * ln), A)
                k.torus(.090 * w, .0085, (0, 0, .30 * ln), "Red")
                k.lathe([(.046, 0), (.036, .022), (.006, .036)], A, (0, .062 * w, 0), (-90, 0, 0), 18)
    with k.on("hand%d" % i), k.kind("arm", e, True), k.fine():
        fist(k, hand, e, SUIT, rod, 1.20 * w, claws, open_)
        d = (Vector(e) - Vector(hand)).normalized()
        with k.along(Vector(hand) + d * .035 * w, Vector(hand) + d * .10 * w):
            k.torus(.050 * w, .012, (0, 0, 0), A)
    return e


def robe(k, b, z, base):
    """A sage's gown: under-robe, open silk coat with a golden hem, a panel in front."""
    w, h = b.w, b.h
    top = b.hip.z + .07 * h
    k.chain("robe", [(0, b.hip.y, top), (0, .05, z + (top - z) * .5)], "hips")
    k.acts["body"] = "gown"
    flare = .55 if base == "queen" else .49

    def sheet(r0, r1, lo, mat, a0, a1, folds, deep, thick, hem=None):
        n, m = 15, 96
        rows = []
        for i in range(n):
            t = i / (n - 1)
            row = []
            for j in range(m):
                a = math.radians(a0 + (a1 - a0) * j / (m - 1))
                f = 1 + (.012 + deep * t) * math.cos(a * folds + 1.1 * math.sin(a * 2)) + deep * .4 * t * math.sin(a * 5)
                r = (r0 + (r1 - r0) * t ** .85) * w * f
                row.append((math.cos(a) * r, b.hip.y * (1 - t) + .02 + math.sin(a) * r * .94, top + (lo - top) * t))
            rows.append(row)
        k.drape(rows, mat, thick)
        if hem:
            k.drape([[(p[0] * 1.012, p[1] * 1.012, p[2] + d) for p in rows[-1]] for d in (.060, .028, -.006)], hem, thick + .003)
            for side in (0, -1):
                k.drape([[Vector(row[side]) + (Vector(row[2 if side == 0 else -3]) - Vector(row[side])) * q for q in (0, .5, 1)] for row in rows], hem, thick + .003)
    with k.kind("cloth", b.hip, True), k.on("robe"):
        sheet(.17, flare * .86, z + .015, D, -270, 89, 9, .05, .022)
    with k.kind("cloth", b.hip, True), k.on("robe"):
        sheet(.195, flare, z + .055, "Team" if base == "queen" else M, -62, 242, 10, .08, .026, A)
    k.chain("panel", [(0, b.hip.y - .20 * w, top - .02), (0, -.34 * w, z + (top - z) * .5)], "hips")
    with k.kind("cloth", b.hip, True), k.on("panel"):
        rows = [[(u * (.085 + .045 * t) * w, b.hip.y * (1 - t) - (.205 + (flare - .225) * t ** .85) * w * .97 + .02 * math.cos(u * 3), top - .01 - (top - z - .16) * t) for u in (-1, -.5, 0, .5, 1)] for t in (i / 10 for i in range(11))]
        k.drape(rows, A if base == "queen" else "Team", .026)
        k.drape([[(p[0] * 1.03, p[1] - .004, p[2] + d) for p in rows[-1]] for d in (.05, .02, -.01)], "Red", .034)


def sage(k, b, base):
    """Chest of a robed figure: crossed lapels, mantle and two rows of lacquer on the shoulders."""
    w, h = b.w, b.h
    coat = "Team" if base == "queen" else M
    with b.on_hips(), k.kind("body"):
        k.ball(.160 * w, (0, .01, 0), D, s=(1.10, .88, .86))
    with k.on("chest"), k.kind("cloth", join=True):
        k.tube([b.hip, b.waist, b.chest - b.up * .02 * h, b.chest + b.up * .10 * h, b.neck], [.155 * w, .148 * w, .205 * w, .215 * w, .095 * w], coat, 30)
    with b.on_chest():
        with k.kind("cloth", join=True):
            for q, (mat, d) in enumerate((("Paper", 0), (A, .020))):  # lapels, right over left
                for sx in (-1, 1):
                    k.tube([(sx * .085 * w, .06 * w, .215 * h), (sx * .110 * w, -.09 * w, .175 * h), (sx * (.060 + d) * w, -.195 * w, .06 * h), (sx * -(.050 - d) * w, -.185 * w, -.085 * h)], [.022, .030, .030, .022], mat, 12)
        with k.kind("gear", join=True):
            k.lathe([(.052 * w, 0), (.056 * w, .010), (.036 * w, .020), (.004, .022)], A, (0, -.218 * w, -.010 * h), (84, 0, 0), 28)
            k.ball(.026 * w, (0, -.240 * w, -.010 * h), J)
    with k.on("head"), k.kind("body", join=True):
        k.tube([b.neck - b.up * .05, b.neck + b.up * .04 * h + Vector((0, -.01, .02))], [.072 * w, .064 * w], FACE if base == "queen" else SUIT, 18)
    sash(k, b, A if base == "queen" else "Team")


def warrior(k, z, base, role, **more):
    """Armour or gown, and head; arms and shoulder guards come later."""
    robed = base in ("bishop", "queen")
    if robed:
        more = {"step": .03, "crouch": 0, "lean": 7 if role == "fighter" else 2, **more}
    b = pose(k, z, base, role, **more)
    w, h = b.w, b.h
    if robed:
        robe(k, b, z, base)
        sage(k, b, base)
    else:
        legs(k, b)
        cuirass(k, b)
        skirt(k, z + .245 * h, b.hip.z + .045 * h, .385 * w, .225 * w, 9, "Team", L, .88, 0, .030, .018, b.hip.y, A)
        if base == "king":
            skirt(k, z + .150 * h, z + .300 * h, .450 * w, .365 * w, 11, L, "Team", .88, 0, .030, .018, b.hip.y, A)
    with b.on_head():
        helm(k, base, role)
    return b


def finish(k, b, base, role):
    """Shoulder guards last: they hang on the bones of the arms."""
    sode(k, b, 2 if base in ("bishop", "queen") else 4 if role == "tanker" else 3, 1.14 if role == "tanker" else 1.0)


# --- Weapons

@part_of("weapon", True)
def bow(k, b, l, r, s=1.0, burning=True):
    """A great bow in the left hand, its arrow on the string of the right."""
    l, r = Vector(l), Vector(r)
    aim = (l - r).normalized()
    up = Vector((0, 0, 1))
    up = (up - aim * up.dot(aim)).normalized()
    at = lambda f, u: l + aim * f * s + up * u * s
    limbs = [at(-.16, .74), at(-.02, .70), at(.12, .44), at(.05, .16), at(.03, 0), at(.05, -.16), at(.12, -.40), at(-.02, -.62), at(-.15, -.66)]
    with k.on("hand1"):
        k.tube(limbs, [.010, .022, .034, .036, .032, .036, .034, .022, .010], L, 16)
        for i in (2, 3, 5, 6):
            with k.along(limbs[i], limbs[i + 1]):
                for q in range(3):
                    k.torus(.037, .008, (0, 0, .02 + q * .018), A)
        for q in range(4):
            with k.along(at(.03, -.05 + q * .028), at(.03, .05 + q * .028)):
                k.torus(.034, .008, (0, 0, 0), "Leather")
        for u in (.74, -.66):
            k.ball(.022, at(-.16 if u > 0 else -.15, u), A)
        with k.kind("weapon"):
            for u in (.74, -.66):
                k.tube([at(-.16 if u > 0 else -.15, u), r + aim * .02], .0062, "Paper", 6)
    k.bone("arrow", r, "hand1")
    tip = l + aim * .46 * s
    with k.on("arrow"), k.kind("weapon", r, True):
        k.tube([r, tip], .0125, W, 10)
        for q in range(3):
            a = math.tau * q / 3
            side = up * math.cos(a) + aim.cross(up) * math.sin(a)
            k.drape([[r + aim * (.03 + .12 * v) + side * (.012 + t * .05 * (1 - .5 * v)) - aim * .03 * t for v in (0, .5, 1)] for t in (0, .5, 1)], "Team", .010)
        with k.along(tip, tip + aim * .2):
            k.lathe([(.013, -.03), (.036, .01), (.024, .07), (.003, .16)], "Steel", seg=16)
    if burning:
        with k.on("arrow"):
            flame(k, tip - Vector((0, 0, .05)), .62 * s, 3)


@part_of("gear", True)
def quiver(k, b, x=.06):
    with b.on_chest(), k.at((x, .24 * b.w, .02), 0, 24):
        k.lathe([(.06, -.32), (.085, -.28), (.094, .20), (.100, .24), (.080, .24)], "Leather", seg=28)
        for zz in (-.22, -.02, .20):
            k.torus(.094, .010, (0, 0, zz), A)
        for i in range(5):
            a = math.tau * i / 5
            px, py = math.cos(a) * .048, math.sin(a) * .048
            k.cyl(.010, .010, .30, (px, py, .16), W, seg=10)
            for q in range(3):
                c = math.tau * q / 3 + a
                k.plate([(0, 0), (.034, .03), (.034, .11), (0, .14)], .010, "Team" if i % 2 else "Red", (px, py, .34), (0, 0, math.degrees(c)), .002)


@part_of("weapon", True)
def sword(k, p, ln, rx=0, ry=0, rz=0, s=1.0, name=None):
    """Curved single-edged blade with a guard, along +z from the hand; the edge looks ahead."""
    with k.at(p, rx, ry, rz, s):
        k.tube([(0, .010, -.20), (0, 0, -.04), (0, 0, .09)], [.022, .026, .026], "Leather", 14)
        for i in range(5):
            k.torus(.027, .0055, (0, .003, -.15 + i * .045), "Red", (24 * (-1) ** i, 0, 0))
        k.ball(.030, (0, .012, -.215), A)
        k.lathe([(.030, .09), (.074, .095), (.078, .110), (.030, .115)], A, seg=28)
        n = 14
        rows = []
        for i in range(n + 1):
            t = i / n
            bend = .16 * ln * t * t
            wide = (.052 + .018 * math.sin(t * 2.6)) * (1 if t < .82 else max(.06, (1 - t) / .18))
            rows.append([(x, bend + y * wide, .10 + ln * t) for x, y in ((0, -1), (-.010, -.2), (-.012, .5), (0, .72), (.012, .5), (.010, -.2), (0, -1))])
        k.drape(rows, "Steel", .010)
        k.box((.030, .060, .050), (0, .006, .130), A, bevel=.008)


@part_of("weapon", True)
def talons(k, p, w, s=1.0, rx=0, rz=0, glow=True):
    """A gauntlet with a dragon's claws, reaching forward from the hand."""
    with k.at(p, rx, 0, rz, w * s):
        k.ball(.105, (0, .02, .03), L, s=(1.05, 1.15, .85))
        k.lathe([(.090, 0), (.104, .02), (.098, .05), (.080, .055)], A, (0, .13, .03), (90, 0, 0), 28)
        for t in (-1.5, -.5, .5, 1.5):
            root = Vector((t * .052, -.06, .055 - .012 * abs(t)))
            k.tube([root, root + Vector((t * .012, -.10, .050)), root + Vector((t * .016, -.18, .030))], [.036, .034, .028], L, 14)
            k.tube([root + Vector((t * .016, -.17, .032)), root + Vector((t * .020, -.29, .020)), root + Vector((t * .020, -.39, -.045)), root + Vector((t * .014, -.44, -.125))], [.029, .026, .017, .002], A if not glow else B, 14)
            k.torus(.030, .008, root + Vector((t * .016, -.175, .031)), A, (90, 0, 0))
        k.tube([(.10, .02, .0), (.165, -.06, -.02), (.170, -.16, -.03), (.140, -.23, -.07)], [.030, .028, .020, .002], B, 12)
        k.ball(.030, (0, .01, .118), G if glow else J, s=(1, 1, .6))


def staff(k, p, below, above, lean=(0, 0, 1), mat=W, r=.028):
    """A pole through the right hand. Returns its top."""
    p, d = Vector(p), Vector(lean).normalized()
    a, top = p - d * below, p + d * above
    with k.on("hand0"), k.kind("weapon", p, True):
        k.tube([a, p, top], r, mat, 16)
        with k.along(a, top) as ln:
            k.lathe([(.012, -.03), (r * 1.5, 0), (r * 1.5, .06), (r * 1.1, .07)], A, seg=20)
            for t in (.30, .62, .90):
                k.torus(r * 1.15, .009, (0, 0, ln * t), A)
            for q in range(6):
                k.torus(r * 1.08, .0065, (0, 0, below - .07 + q * .026), "Red", (10 * (-1) ** q, 0, 0))
    return top


@part_of("weapon", True)
def scale_shield(k, loc, r, rx=0, rz=0, mat="Team"):
    """Round shield covered with great scales, a dragon's face in the middle."""
    with k.at(loc, rx, 0, rz):
        k.lathe([(.01, .060), (r * .55, .050), (r * .96, -.015), (r * .96, -.045), (r * .5, .0), (.01, .010)], L, (0, 0, 0), (90, 0, 0), 48)
        k.torus(r * .97, .030, (0, .028, 0), A, (90, 0, 0))
        size = .235 * r
        for row in range(9):  # the lowest first, each row over the one below
            zz = (-.80 + row * .205) * r
            for i in range(-5, 6):
                x = (i + .5 * (row % 2)) * size * 1.02
                if math.hypot(x, zz - .02 * r) < .84 * r:
                    out = -.030 - .050 * (1 - (x * x + zz * zz) / (r * r))
                    with k.kind("weapon"), k.at((x, out, zz), rx=-13):
                        k.plate([(-.46 * size, .62 * size), (.46 * size, .62 * size), (.50 * size, -.10 * size), (.30 * size, -.52 * size), (0, -.72 * size), (-.30 * size, -.52 * size), (-.50 * size, -.10 * size)], .022, mat if row % 2 else L, bevel=.006)
        for i in range(10):
            a = math.tau * (i + .5) / 10
            k.ball(.018, (math.cos(a) * r * .97, -.004, math.sin(a) * r * .97), "Steel")
    with k.at(loc, rx, 0, rz), k.at((0, -.060, r * .06), rx=62, s=r * .88):
        dragon_head(k, 1, A, held(k), None, 26, A, None)


@part_of("shoulder", True)
def roof(k, z, rad, h, mat="Team", edge=A, eaves=True, tiles=9, top=.24):
    """Curved temple roof with rows of tiles, ridges and turned-up corners."""
    n = 9
    prof = lambda t: (rad * (1 - (1 - top) * t), z + h * (.30 * t + .70 * t ** 2.1))
    lift = lambda q, t: .20 * rad * abs(q) ** 3.2 * (1 - t) ** 1.5
    for r in range(4):
        with k.at(rz=90 * r):
            rows = []
            for i in range(n):
                t = i / (n - 1)
                out, zz = prof(t)
                rows.append([(out * q, -out, zz + lift(q, t)) for q in (v / 6 - 1 for v in range(13))])
            k.drape(rows, mat, .034 + .02 * rad)
            for c in range(tiles):  # rows of round tiles
                q = (c + .5) / tiles * 2 - 1
                pts = []
                for t in (0, .25, .5, .75, 1):
                    out, zz = prof(t)
                    pts.append((out * q, -out - .002, zz + lift(q, t) + .010))
                k.tube(pts, .018 + .014 * rad, mat, 10)
                k.ball(.026 + .018 * rad, pts[0], edge)
            if eaves:
                k.line([(rad * 1.0 * q, -rad * 1.0, z + lift(q, 0) - .030) for q in (v / 8 - 1 for v in range(17))], .014 + .010 * rad, edge)
    for r in range(4):  # ridges with a curled end
        a = math.radians(45 + 90 * r)
        c, s = math.cos(a) * 1.4142, math.sin(a) * 1.4142
        pts = []
        for t in (1, .75, .5, .25, 0):
            out, zz = prof(t)
            pts.append((c * out, s * out, zz + lift(1, t) + .025))
        tip = Vector(pts[-1])
        d = Vector((c, s, 0)).normalized()
        k.tube(pts + [tip + d * .10 * rad + Vector((0, 0, .06 * rad)), tip + d * .12 * rad + Vector((0, 0, .20 * rad))], [.030 + .012 * rad] * 5 + [.026 + .010 * rad, .004], edge, 12)


# --- One square

def foot_hero(k, base, role):
    rad = {"pawn": .70, "bishop": .72, "queen": .76, "king": .80}[base]
    z = plinth(k, rad)
    scenery(k, z, rad * .74, len(base) * 5 + len(role))
    b = warrior(k, z, base, role)
    if base == "king":
        cape(k, b, "Team", trim_mat=A, low=.05, clasp=A)
    {"supporter": supporter, "archer": archer, "fighter": fighter, "tanker": tanker}[role](k, b, base)
    finish(k, b, base, role)


def supporter(k, b, base):
    w = b.w
    k.acts.update(attack="thrust", skill="raise")
    if base == "bishop":  # Dragon Oracle: a small dragon circles the pearl
        k.acts.update(attack="shove")
        r, l = b.hand(0, -.10, -.42, -.24), b.hand(1, -.10, -.42, -.24)
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, None, None, True, None, True)
        c = (r + l) / 2 + Vector((0, -.10, .26))
        k.bone("pearl", c, "chest")
        k.acts.setdefault("spin", []).append(("pearl", "z", 1))
        with k.on("pearl"):
            with k.kind("sac"):
                k.ball(.120, c, G)
            pts = [c + Vector((math.cos(a) * .235, math.sin(a) * .235, .15 * math.sin(a * 1.1) + .02 * i - .10)) for i, a in enumerate(q * .62 for q in range(9))]
            with k.kind("weapon", c, True):
                k.tube(pts, [.006, .022, .034, .042, .046, .046, .044, .040, .036], J, 16)
                for i in range(1, 8):
                    out = (pts[i] - c).normalized()
                    spike_(k, pts[i] + out * .03, out + Vector((0, 0, .8)), .07, .016, A)
            d = (pts[-1] - pts[-2]).normalized()
            with k.at(pts[-1], rz=math.degrees(math.atan2(d.x, -d.y)), s=.34):
                dragon_head(k, 1, A, "pearl", None, 20, A, "Red")
        with b.on_chest(), k.kind("gear", join=True):  # scrolls on the back
            for i in range(4):
                zz = -.14 + i * .105
                k.cyl(.044, .044, .46, (-.23, .27 * w, zz), "Paper" if i % 2 else "Team", (0, 90, 0), 24, .006)
                k.torus(.046, .008, (0, .27 * w, zz), "Red", (0, 90, 0))
                for sx in (1, -1):
                    k.cyl(.020, .020, .05, (sx * .25 - (.05 if sx < 0 else 0), .27 * w, zz), W, (0, 90, 0), 14)
                    k.ball(.026, (sx * .30, .27 * w, zz), A)
        return
    r, l = b.hand(0, .16, -.34, -.18), b.hand(1, .02, -.42, -.16)
    if base == "queen":  # Jade Empress: halo and fan
        k.acts.update(attack="swing")
        r, l = b.hand(0, .16, -.36, -.04), b.hand(1, .10, -.40, -.16)
        arm(k, b, 0, r, None, None, True)
        arm(k, b, 1, l, None, None, True, None, True)
        with b.on_chest():
            c = Vector((0, .25 * w, .32))
            k.bone("halo", c, "chest")
            k.acts.setdefault("spin", []).append(("halo", "y", 1))
            with k.on("halo"), k.kind("gear", join=True):
                k.torus(.42 * w, .032, c, J, (90, 0, 0))
                k.torus(.35 * w, .012, c, A, (90, 0, 0))
                k.torus(.47 * w, .012, c, A, (90, 0, 0))
                for i in range(16):
                    a = math.tau * i / 16
                    d = Vector((math.cos(a), 0, math.sin(a)))
                    if i % 2:
                        spike_(k, c + d * .46 * w, d, .15, .030, A)
                    else:
                        k.ball(.030, c + d * .42 * w + Vector((0, -.018, 0)), G if i % 4 else A)
                        spike_(k, c + d * .46 * w, d, .24, .042, J)
        with k.on("hand0"), k.kind("weapon", r, True), k.at(r + Vector((.01, -.03, .02)), rx=14, rz=8):
            for i in range(11):  # fan of jade and paper
                a = (i - 5) * 13
                with k.at((0, -.004 * i, 0), 0, a):
                    k.plate([(-.010, .02), (.010, .02), (.045, .34), (.050, .42), (0, .455), (-.050, .42), (-.045, .34)], .013, "Team" if i % 2 else "Paper", bevel=.003)
                    k.box((.012, .018, .42), (0, -.008, .22), J, bevel=.004)
            k.ball(.030, (0, -.03, .025), A)
        with k.on("hand1"), k.kind("sac"):
            k.ball(.100, l + Vector((0, -.08, .20)), G)
        with k.on("hand1"), k.kind("weapon", l, True):
            for q in (0, 60, 120):
                k.torus(.150, .010, l + Vector((0, -.08, .20)), J if q else A, (70, q, 0))
        with k.on("chest"):
            for sx in (1, -1):
                silk(k, [b.chest + Vector((sx * .24, .16, .18)), b.chest + Vector((sx * .50, .30, .16)), b.chest + Vector((sx * .62, .22, -.14)), b.chest + Vector((sx * .56, .28, -.46)), b.chest + Vector((sx * .66, .20, -.74))], .060, J, side=(0, .4, 1))
        return
    if base == "king":  # Emperor of Bonds: rings that tie the army together
        arm(k, b, 0, r)
        arm(k, b, 1, l, None, None, False, None, True)
        top = staff(k, r, .82, 1.00)
        c = top + Vector((0, 0, .19))
        with k.on("hand0"), k.kind("weapon", r, True):
            k.torus(.185, .026, c, A, (90, 0, 0))
            for i in range(8):
                a = math.tau * i / 8
                spike_(k, c + Vector((math.cos(a) * .20, 0, math.sin(a) * .20)), (math.cos(a), 0, math.sin(a)), .09, .024, J if i % 2 else A)
            k.torus(.060, .016, c + Vector((.185, 0, -.13)), J, (90, 0, 60))
            k.torus(.060, .016, c + Vector((-.185, 0, -.13)), J, (90, 0, -60))
        with k.on("hand0"), k.kind("sac"):
            k.ball(.092, c, G)
        n = 11
        pts = [b.chest + Vector((math.cos(a) * .64 * w, .06 + math.sin(a) * .40 * w, -.10 + .16 * math.cos(a) ** 2)) for a in (math.radians(-8 + 196 * i / (n - 1)) for i in range(n))]
        k.bone("bond", b.chest, "chest")
        k.acts["idle also"] = lambda t, x: {"bond": (0, 0, 6 * math.sin(math.tau * x)), "bond@": (0, 0, .02 * math.sin(math.tau * x * 2))}
        with k.on("bond"), k.kind("gear", join=True):
            for i, p in enumerate(pts):
                d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
                with k.along(p, p + d, (0, 0, 1) if i % 2 else (d.y, -d.x, 0)):
                    k.torus(.075, .022, (0, 0, 0), J if i % 2 else A, (90, 0, 0))
        with k.on("hand1"), k.kind("sac"):
            k.ball(.080, l + Vector((0, -.08, .18)), G)
        with k.on("hand1"), k.kind("weapon", l, True):
            k.torus(.135, .016, l + Vector((0, -.08, .18)), J, (24, 0, 0))
            k.torus(.135, .010, l + Vector((0, -.08, .18)), A, (100, 20, 0))
        return
    # Shrine Acolyte: lantern staff, bell and a little shrine on the back
    arm(k, b, 0, r)
    arm(k, b, 1, l)
    top = staff(k, r, .66, .84)
    with k.on("hand0"):
        with k.kind("weapon", r, True):
            k.tube([top - Vector((0, 0, .04)), top + Vector((0, -.04, .10)), top + Vector((0, -.18, .15)), top + Vector((0, -.30, .10))], [.028, .028, .022, .014], W, 14)
            k.ball(.026, top + Vector((0, -.30, .10)), A)
        lantern(k, top + Vector((0, -.30, -.16)), 1.15)
    k.chain("bell", [l + Vector((0, -.04, -.03)), l + Vector((0, -.04, -.14))], "hand1")
    with k.on("bell"), k.kind("weapon", l, True):
        k.lathe([(.115, -.28), (.118, -.265), (.095, -.22), (.082, -.13), (.050, -.085), (.012, -.075)], A, l + Vector((0, -.04, .0)), seg=36)
        k.torus(.098, .008, l + Vector((0, -.04, -.215)), "Red")
        k.torus(.026, .008, l + Vector((0, -.04, -.055)), A, (90, 0, 0))
        k.ball(.030, l + Vector((0, -.04, -.285)), "Dark")
    with b.on_chest():
        with k.kind("gear", join=True):
            k.box((.36, .22, .06), (0, .29 * w, -.24), W, bevel=.012)
            k.box((.31, .19, .34), (0, .29 * w, -.05), W, bevel=.014)
            with k.cut():
                k.box((.17, .10, .20), (0, .40 * w, -.06), "Dark", bevel=.01)
            for sx in (1, -1):
                k.cyl(.018, .018, .36, (sx * .150, .40 * w, -.23), "Red", seg=14)
                k.box((.05, .30, .035), (sx * .13, .16 * w, .03), "Leather", bevel=.008)
        with k.kind("sac"):
            k.ball(.052, (0, .36 * w, -.07), G)
        with k.at((0, .30 * w, 0)):
            roof(k, .12, .26, .19, "Team", A, True, 5)
        with k.kind("cloth", join=True):
            for q in (-1, 0, 1):
                k.drape([[(q * .10 + u * .028, .425 * w + .008 * math.sin(t * 6 + q), .02 - .20 * t) for u in (-1, 0, 1)] for t in (0, .33, .66, 1)], "Paper", .012)


def archer(k, b, base):
    w = b.w
    if base == "bishop":  # Fire Sage: fire in both hands and behind him
        k.acts.update(attack="shove", skill="raise")
        r, l = b.hand(0, .20, -.34, .10), b.hand(1, .16, -.40, -.08)
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, None, None, True, None, True)
            with k.on("hand%d" % i):
                flame(k, p + Vector((0, -.08, .09)), .92 - .1 * i, 5)
        with b.on_chest():
            c = Vector((0, .27, .12))
            k.bone("halo", c, "chest")
            with k.on("halo"):
                with k.kind("gear", join=True):
                    k.torus(.52, .020, c, A, (90, 0, 0), arc=210, start=-15)
                    k.torus(.46, .010, c, L, (90, 0, 0), arc=210, start=-15)
                for i in range(5):
                    a = math.pi * (i + .5) / 5
                    p = c + Vector((math.cos(a) * .52, 0, math.sin(a) * .52))
                    with k.kind("gear", join=True):
                        k.lathe([(.02, -.05), (.060, -.02), (.070, .02), (.045, .02)], A, p, seg=20)
                    flame(k, p, .60, 3)
        return
    if base == "king":  # Emperor of Flame: a dragon cannon under the arm
        k.acts.update(attack="shoot", skill="barrage", grip=1)
        r, l = b.hand(0, .04, -.16, -.26), b.hand(1, -.10, -.42, -.24)
        arm(k, b, 0, r, None, (0, .2, 1))
        arm(k, b, 1, l, None, (1, 0, .2))
        c = r + Vector((-.02, .0, .03))
        with k.on("hand0"):
            with k.kind("weapon", r, True), k.at(c, rx=-4, rz=-6):
                k.lathe([(.05, .44), (.115, .40), (.130, .33), (.105, .27), (.115, .10), (.105, -.08), (.130, -.16), (.150, -.30), (.120, -.34)], A, (0, 0, 0), (90, 0, 0), 40)
                for y in (.28, .06, -.12):
                    k.torus(.120, .018, (0, y, 0), L, (90, 0, 0))
                    k.torus(.120, .008, (0, y + .025, 0), "Red", (90, 0, 0))
                k.box((.04, .06, .14), (0, .02, -.10), "Leather", bevel=.012)
                for q in range(6):
                    a = math.tau * q / 6
                    k.tube([(math.cos(a) * .118, .24, math.sin(a) * .118), (math.cos(a + .5) * .122, .0, math.sin(a + .5) * .122)], .010, A, 8)
            with k.at(c, rx=-4, rz=-6), k.at((0, -.30, .0), s=.70):
                dragon_head(k, 1, L, "hand0", None, 30, A, "Team")
            with k.at(c, rx=-4, rz=-6):
                flame(k, (0, -.74, -.10), .62, 3)
        with b.on_chest():
            for i in range(5):  # chimneys of fire on the back
                a = math.radians(30 + i * 30)
                p = Vector((math.cos(a) * .34, .30, .10 + math.sin(a) * .26))
                with k.kind("gear", join=True):
                    k.tube([(math.cos(a) * .16, .24, .06), p, p + Vector((math.cos(a) * .06, .02, .10))], [.050, .046, .058], A, 18)
                    k.torus(.058, .012, p + Vector((math.cos(a) * .06, .02, .10)), L)
                flame(k, p + Vector((math.cos(a) * .06, .02, .10)), .62, 3)
        return
    r, l = b.hand(0, -.30, -.14, .02), b.hand(1, -.04, -.50, .04)  # Ember Archer
    k.acts.update(attack="bow", skill="rain")
    arm(k, b, 0, r, (1, .3, .1), None, base == "queen")
    arm(k, b, 1, l, (-.3, .2, -.9), (0, 0, 1), base == "queen")
    bow(k, b, l, r, .96 * w)
    quiver(k, b)


def fighter(k, b, base):
    w = b.w
    k.acts.update(attack="claws", skill="whirl")
    if base == "queen":  # Crimson Empress: two blades and a storm of silk
        k.acts.update(attack="cross")
        r, l = b.hand(0, .26, -.26, .10), b.hand(1, .22, -.34, -.14)
        arm(k, b, 0, r, None, (.45, -.3, 1), True)
        arm(k, b, 1, l, None, (-.6, -.6, .7), True)
        with k.on("hand0"):
            sword(k, r, .92, 16, 24, 0, w)
            silk(k, [r + Vector((0, .02, -.20)), r + Vector((.10, .16, -.30)), r + Vector((.04, .30, -.22)), r + Vector((.16, .44, -.30))], .030)
        with k.on("hand1"):
            sword(k, l, .82, 48, -34, 0, w)
            silk(k, [l + Vector((0, .10, -.16)), l + Vector((-.10, .24, -.26)), l + Vector((-.04, .38, -.18)), l + Vector((-.16, .50, -.26))], .030)
        with k.on("chest"):
            for sx, up in ((1, .26), (-1, .06)):
                silk(k, [b.waist + Vector((sx * .10, .18, .06)), b.waist + Vector((sx * .36, .42, up)), b.waist + Vector((sx * .62, .40, up + .26)), b.waist + Vector((sx * .60, .24, up + .56)), b.waist + Vector((sx * .72, .34, up + .80))], .075, side=(0, 1, .4))
        return
    if base == "bishop":  # Monk of the Fang: the glaive is one long tooth
        k.acts.update(attack="reap", skill="whirl", grip=1)
        r, l = b.hand(0, .06, -.40, .04), b.hand(1, -.02, -.32, -.28)
        d = (r - l).normalized()
        arm(k, b, 0, r, None, d)
        arm(k, b, 1, l, None, d)
        tip = r + d * .36
        with k.on("hand0"), k.kind("weapon", r, True):
            k.tube([l - d * .50, l, r, tip], .027, W, 16)
            with k.along(l - d * .50, tip) as ln:
                for t in (.02, .30, .74, .94):
                    k.torus(.031, .010, (0, 0, ln * t), A)
                k.lathe([(.036, ln - .06), (.062, ln), (.070, ln + .05), (.040, ln + .07)], A, seg=28)
            up = Vector((0, -.35, 1))
            k.tube([tip, tip + d * .22 + up * .07, tip + d * .46 + up * .08, tip + d * .66 + up * -.02, tip + d * .78 + up * -.16], [.062, .078, .064, .036, .003], B, 20)
            k.tube([tip + d * .03, tip + d * .08 - up * .14, tip + d * .20 - up * .24], [.040, .030, .003], B, 14)
            for q in range(4):
                with k.along(tip + d * (.02 + q * .03), tip + d * (.05 + q * .03) + up * .01):
                    k.torus(.066, .009, (0, 0, 0), "Red", (8 * (-1) ** q, 0, 0))
        with k.on("hand0"):
            silk(k, [tip, tip + Vector((.10, .12, -.10)), tip + Vector((.04, .24, -.20)), tip + Vector((.14, .34, -.36))], .034)
        with b.on_chest():
            beads(k, (0, -.01, .165 * b.h), .185 * w, .205 * w, 22, .024, W, A, .14, 0)
        return
    r, l = b.hand(0, .18, -.32, .14), b.hand(1, .16, -.38, -.12)
    if base == "king":
        r, l = b.hand(0, .24, -.26, .18), b.hand(1, .22, -.32, -.10)
    for i, p, rx in ((0, r, -10), (1, l, 8)):
        arm(k, b, i, p)
        with k.on("hand%d" % i):
            talons(k, p, w, 1.0 if base == "pawn" else 1.18, rx, (-1, 1)[i] * 6)
    if base == "king":  # Emperor of Claws: a dragon's head on each shoulder
        for i, sx in SIDES:
            s = b.sh[i]
            name = "guard%d" % i
            pts = [b.chest + Vector((sx * .10, .22, .10)), b.chest + Vector((sx * .30, .34, .34)), s + Vector((sx * .10, .16, .36)), s + Vector((sx * .16, -.04, .34))]
            k.chain(name, pts[:3], "chest")
            k.acts.setdefault("writhe", {})[name] = 6
            with k.on(name), k.kind("wing", pts[0], True):
                k.tube(pts, [.090, .085, .070, .060], J, 20)
                for t in range(4):
                    p = pts[1].lerp(pts[2], t / 3) if t else pts[1]
                    spike_(k, p + Vector((0, .03, .06)), (0, .7, 1), .12, .024, A)
            with k.at(pts[-1] + Vector((0, -.01, .0)), rx=10, rz=sx * 12, s=.58):
                dragon_head(k, 1, J, name + ".2", None, 24, A, "Red")
    else:  # Claw Initiate: headband tails
        n = b.neck + Vector((0, .17 * w, .20))
        with k.on("head"):
            for sx in (1, -1):
                silk(k, [n + Vector((sx * .03, 0, 0)), n + Vector((sx * .08, .16, .06)), n + Vector((sx * .06, .32, -.04)), n + Vector((sx * .14, .46, .02))], .034)


def tanker(k, b, base):
    w = b.w
    k.acts.update(attack="smash", skill="shield")
    if base == "bishop":  # Monk of the Scale: a temple bell for a shield
        k.acts.update(attack="smash", skill="shield")
        r, l = b.hand(0, .12, -.34, -.10), b.hand(1, .02, -.36, -.12)
        arm(k, b, 0, r, None, None, True)
        arm(k, b, 1, l, None, (0, -1, 0), True)
        c = l + Vector((-.05, -.08, -.10))
        k.chain("bell", [c + Vector((0, 0, .10)), c - Vector((0, 0, .20))], "hand1")
        with k.on("bell"), k.kind("weapon", l, True), k.at(c, rx=-4):
            k.lathe([(.270, -.60), (.285, -.575), (.262, -.52), (.226, -.38), (.206, -.18), (.150, -.05), (.05, -.01), (.02, .0)], A, seg=52)
            k.torus(.272, .020, (0, 0, -.545), L)
            k.torus(.226, .013, (0, 0, -.36), L)
            k.torus(.214, .009, (0, 0, -.24), L)
            k.torus(.048, .017, (0, 0, .035), A, (90, 0, 0))
            for i in range(12):
                a = math.tau * i / 12
                for zz, rr in ((-.20, .212), (-.29, .218)):
                    k.ball(.020, (math.cos(a) * rr, math.sin(a) * rr, zz), A)
            for i in range(4):
                with k.at(rz=90 * i):
                    k.plate([(-.05, -.04), (.05, -.04), (.05, .04), (-.05, .04)], .020, "Team", (0, -.236, -.45), (8, 0, 0), .006)
        top = staff(k, r, .60, .66)
        with k.on("hand0"), k.kind("weapon", r, True):
            k.cyl(.080, .080, .34, top + Vector((0, .17, 0)), W, (90, 0, 0), 30, .018)
            for y in (.14, -.14):
                k.torus(.084, .014, top + Vector((0, y, 0)), A, (90, 0, 0))
        with b.on_chest():
            beads(k, (0, -.01, .165 * b.h), .200 * w, .215 * w, 24, .032, W, J, .18, 0)
        return
    if base == "queen":  # Golden Empress: five golden scales float around her
        k.acts.update(attack="shove", skill="shield")
        r, l = b.hand(0, .18, -.36, -.10), b.hand(1, .18, -.36, -.10)
        arm(k, b, 0, r, None, None, True, None, True)
        arm(k, b, 1, l, None, None, True, None, True)
        c0 = Vector((0, 0, b.waist.z - .06))
        k.bone("orbit", c0, "hips")
        k.acts.setdefault("spin", []).append(("orbit", "z", 1))
        with k.on("orbit"):
            for i in range(5):
                a = math.radians(-90 + i * 72)
                c = c0 + Vector((math.cos(a) * .66, math.sin(a) * .66, .05 if i % 2 else -.02))
                with k.kind("weapon", c, True), k.at(c, 0, 0, math.degrees(a) + 90), k.at(rx=-6):
                    rows = [[(u * .185 * math.sin(.5 + t * 2.35), -.075 * (1 - u * u), .30 - .62 * t) for u in (q / 5 - 1 for q in range(11))] for t in (v / 12 for v in range(13))]
                    k.drape(rows, A, .036)
                    k.drape([[(p[0] * .70, p[1] - .026, p[2] * .72) for p in row] for row in rows], "Team", .030)
                    k.line([row[0] for row in rows] + rows[-1][1:-1] + [row[-1] for row in rows[::-1]], .015, A)
                    k.ball(.042, (0, -.110, .02), J, s=(1, .7, 1.3))
        with b.on_chest(), k.kind("gear", join=True), k.at((0, .25 * w, .30)):
            k.torus(.30, .022, (0, 0, 0), A, (90, 0, 0))
            for i in range(17):
                a = math.radians(-20 + 220 * i / 16)
                d = Vector((math.cos(a), 0, math.sin(a)))
                spike_(k, d * .30, d, .30 if i % 2 == 0 else .18, .034 if i % 2 == 0 else .024, A)
        return
    r, l = b.hand(0, .14, -.34, -.14), b.hand(1, -.02, -.44, -.18)
    arm(k, b, 0, r)
    arm(k, b, 1, l, None, (1, 0, 0))
    with k.on("hand1"):
        scale_shield(k, l + Vector((-.05, -.10, .02)), (.38 if base == "pawn" else .42) * w, 4, -10)
    top = staff(k, r, .44, .60)
    with k.on("hand0"), k.kind("weapon", r, True):  # jade mace
        k.ball(.120 * w, top, J)
        for zz in (-.10, .10):
            k.torus(.075 * w, .018, top + Vector((0, 0, zz * w)), A)
        for i in range(8):
            a = math.tau * i / 8
            for e in (-20, 28):
                q = math.radians(e)
                d = Vector((math.cos(a + e * .01) * math.cos(q), math.sin(a + e * .01) * math.cos(q), math.sin(q)))
                spike_(k, top + d * .11 * w, d, .085, .026, A)
        spike_(k, top + Vector((0, 0, .11 * w)), (0, 0, 1), .14, .032, A)
    if base == "king":  # Emperor of Scales: scales down his whole back
        for i in range(6):
            t = i / 5
            p = b.neck + Vector((0, .30 + .30 * t, -.04 - .92 * t))
            with k.on("cape"), k.kind("gear"), k.at(p, rx=-26 + 10 * t):
                k.plate([(-.18, .10), (.18, .10), (.20, -.04), (0, -.22), (-.20, -.04)], .050, A if i % 2 else J, bevel=.016)
                k.ball(.030, (0, .03, .0), "Team")


# --- Two squares long

def rider(k, z, role):
    """Rider from the hips up, his legs around the saddle at z."""
    w, h = .92, 1.02
    b = Body(k, z - .53 * h + .08, w, h, lean={"supporter": 2, "archer": 8, "fighter": 15, "tanker": 7}[role], twist=POSE[role]["twist"] * .7, root="barrel", raised=Vector((0, .10, 0)))
    k.acts["body"] = "rider"
    with k.on("barrel"):
        with k.kind("legs", join=True):
            k.box((.44, .62, .08), (0, b.hip.y + .05, z - .010), "Leather", bevel=.032)
            k.tube([(-.17, b.hip.y + .33, z + .06), (0, b.hip.y + .36, z + .17), (.17, b.hip.y + .33, z + .06)], [.030, .042, .030], A, 14)
            k.tube([(-.11, b.hip.y - .25, z + .04), (0, b.hip.y - .29, z + .13), (.11, b.hip.y - .25, z + .04)], [.026, .036, .026], A, 14)
        with k.kind("cloth", join=True):  # saddle blanket
            rows = [[(x * .43, b.hip.y + .05 + (i / 6 - .5) * .84, z - .040 - .50 * abs(x) ** 1.8) for x in (j / 8 - 1 for j in range(17))] for i in range(7)]
            k.drape(rows, "Team", .028)
            for row in (rows[0], rows[-1], [r[0] for r in rows], [r[-1] for r in rows]):
                k.line([(p[0] * 1.01, p[1], p[2] + .010) for p in row], .017, A)
    for i, sx in SIDES:
        foot = Vector((sx * .47, b.hip.y - .24, z - .50))
        j = ik(b.hips[i], foot, .33, (sx * .6, -1, .2))
        k.bone("leg%d" % i, b.hips[i], "hips")
        k.bone("shin%d" % i, j, "leg%d" % i)
        k.bone("foot%d" % i, foot, "shin%d" % i)
        with k.on("leg%d" % i), k.kind("cloth", b.hips[i], True):
            k.tube([b.hips[i], b.hips[i].lerp(j, .5), j], [.105, .125, .090], D, 22)
        with k.on("shin%d" % i), k.kind("legs", j, True), k.along(j, foot) as ln:
            with k.at((0, -.050, 0), rx=6):
                k.plate([(-.066, -.05), (0, -.08), (.066, -.05), (.074, .02), (0, .088), (-.074, .02)], .038, "Team", bevel=.012)
            k.lathe([(.066, .02), (.090, .10), (.094, ln * .52), (.080, ln * .94)], L, seg=30)
            for q in range(3):
                a = math.radians(-90 + (q - 1) * 38)
                k.tube([(math.cos(a) * .092, math.sin(a) * .092, .10), (math.cos(a) * .100, math.sin(a) * .100, ln * .5), (math.cos(a) * .086, math.sin(a) * .086, ln * .9)], .010, A, 8)
        with k.on("foot%d" % i), k.kind("legs", foot, True), k.at(foot):
            k.box((.125, .24, .09), (0, -.045, -.010), L, bevel=.034, taper=(.86, .86))
            k.tube([(0, -.15, .0), (0, -.21, .02), (0, -.22, .07)], [.042, .026, .004], A, 12)
            k.torus(.092, .011, (0, -.03, .0), A, (90, 0, 0), arc=180, start=180)
    cuirass(k, b)
    with b.on_head():
        helm(k, "knight", role)
    return b


def knight(k, role):
    z = big_plinth(k, 1, 2)
    k.voxel, k.budget = .009, 38000
    scenery(k, z, 0, 4, .72, 1.70)
    mat, slim, mane = {"supporter": (GREEN, .84, "Paper"), "archer": (D, .92, "Team"), "fighter": (M, 1.0, "Team"), "tanker": (GREEN, 1.10, "Team")}[role]
    with k.called("mount"):
        seat = drake(k, z, mat, slim, mane, role)
    b = rider(k, seat - (.05 if role == "supporter" else 0), role)
    k.acts.update({"supporter": dict(attack="thrust", skill="raise"), "archer": dict(attack="joust", skill="raise"), "fighter": dict(attack="swing", skill="whirl"), "tanker": dict(attack="smash", skill="shield")}[role])
    if role == "supporter":  # Wind Rider: a cloud dragon with a mane of silk
        r, l = b.hand(0, .14, -.32, .0), b.hand(1, .04, -.40, -.18)
        arm(k, b, 0, r)
        arm(k, b, 1, l, None, None, False, None, True)
        top = staff(k, r, .56, .90)
        with k.on("hand0"):
            with k.kind("weapon", r, True):
                k.torus(.150, .024, top + Vector((0, 0, .14)), J, (90, 0, 0))
                k.torus(.105, .010, top + Vector((0, 0, .14)), A, (90, 0, 0))
                spike_(k, top + Vector((0, 0, .28)), (0, 0, 1), .16, .030, A)
            for i in range(3):
                silk(k, [top + Vector((0, .02, .06 + i * .09)), top + Vector((.08, .24, .12 + i * .10)), top + Vector((-.04, .48, .04 + i * .12)), top + Vector((.06, .72, .12 + i * .13)), top + Vector((.0, .94, .06 + i * .13))], .042, ("Team", J, "Paper")[i])
        with k.on("hand1"), k.kind("sac"):
            k.ball(.070, l + Vector((0, -.06, .16)), G)
        for x, y, s in ((.44, -.98, .30), (.52, -.60, .22), (-.48, .20, .28), (.50, .90, .26), (-.46, 1.30, .28), (-.50, -1.10, .20)):
            cloud(k, x, y, z, s)
        with k.on("neck"):
            for i in range(4):
                for sx in (1, -1):
                    y, zz = -.76 - i * .07, z + 1.26 + i * .11
                    silk(k, [(sx * .10, y, zz), (sx * .24, y + .20, zz + .08), (sx * .28, y + .42, zz - .04), (sx * .38, y + .60, zz + .04)], .036, "Paper" if i % 2 else "Team", side=(0, .3, 1))
    elif role == "archer":  # Comet Lancer: the lance is a falling star
        r, l = b.hand(0, .14, -.30, -.06), b.hand(1, .02, -.42, -.20)
        d = Vector((-.06, -1, .16)).normalized()
        arm(k, b, 0, r, None, d)
        arm(k, b, 1, l)
        with k.on("hand0"):
            with k.kind("weapon", r, True), k.along(r - d * .66, r + d * .5) as ln:
                k.lathe([(.012, 0), (.030, .02), (.028, .58), (.046, .72), (.120, .80), (.125, .83), (.05, .86), (.046, 1.10), (.036, 1.30)], W, seg=30)
                for zz in (.10, .30, .50, 1.10, 1.24):
                    k.torus(.034 if zz < .6 else .044, .011, (0, 0, zz), A)
                k.torus(.123, .014, (0, 0, .815), A)
                k.lathe([(.050, 1.30), (.085, 1.38), (.050, 1.56), (.004, 1.92)], "Steel", seg=24)
                for q in range(4):
                    a = math.tau * q / 4
                    k.tube([(math.cos(a) * .05, math.sin(a) * .05, 1.30), (math.cos(a) * .15, math.sin(a) * .15, 1.30), (math.cos(a) * .17, math.sin(a) * .17, 1.46)], [.024, .022, .003], A, 12)
            tip = r + d * .72
            back = -d
            for q in range(5):  # tail of the comet
                a = math.tau * q / 5
                side = Vector((math.cos(a), 0, math.sin(a)))
                name = "comet%d" % q
                pts = [tip + side * .07, tip + back * .20 + side * .15, tip + back * .46 + side * .12, tip + back * .74 + side * .20]
                k.chain(name, pts[:2], "hand0")
                k.acts.setdefault("writhe", {})[name] = 7
                with k.on(name), k.kind("sac", pts[0], True):
                    k.tube(pts, [.050, .052, .032, .003], G if q % 2 else "Fire", 14)
        with k.on("tail.3"):
            flame(k, (.27, 1.50, z + 1.30), .80)
        with k.on("barrel"):
            for sx in (1, -1):
                flame(k, (sx * .20, .92, z + 1.10), .52, 3)
        with b.on_chest(), k.kind("gear", join=True), k.at((0, .25, .08)):  # a star on the back
            k.torus(.20, .018, (0, 0, 0), A, (90, 0, 0))
            for i in range(10):
                a = math.tau * i / 10 + math.pi / 2
                dd = Vector((math.cos(a), 0, math.sin(a)))
                spike_(k, dd * (.03 if i % 2 == 0 else .20), dd, .36 if i % 2 == 0 else .10, .034 if i % 2 == 0 else .020, A)
    elif role == "fighter":  # Drake Rider: glaive, wings and a roaring mount
        r, l = b.hand(0, .20, -.26, .06), b.hand(1, .02, -.42, -.18)
        d = Vector((.26, -.52, .82)).normalized()
        arm(k, b, 0, r, None, d)
        arm(k, b, 1, l)
        with k.on("hand0"):
            with k.kind("weapon", r, True), k.along(r - d * .60, r + d, (0, -1, 0)):
                k.tube([(0, 0, 0), (0, 0, 1.24)], .027, W, 16)
                for zz in (.02, .40, .84, 1.16):
                    k.torus(.031, .010, (0, 0, zz), A)
                k.lathe([(.034, 1.18), (.060, 1.24), (.066, 1.29), (.036, 1.31)], A, seg=26)
                blade = []
                for i in range(13):
                    t = i / 12
                    wide = (.055 + .060 * math.sin(t * 2.7)) * (1 if t < .75 else max(.05, (1 - t) / .25))
                    bend = .20 * t * t
                    blade.append([(x, bend + y * wide, 1.28 + .66 * t) for x, y in ((0, -1), (-.013, -.2), (-.014, .5), (0, .72), (.014, .5), (.013, -.2), (0, -1))])
                k.drape(blade, "Steel", .011)
                k.tube([(0, .05, 1.34), (0, .15, 1.42), (0, .17, 1.54)], [.024, .020, .003], "Steel", 10)
            p = r + d * .66
            silk(k, [p, p + Vector((.08, .14, -.08)), p + Vector((.02, .28, -.16)), p + Vector((.12, .40, -.30))], .036)
        with k.on("barrel"):
            for i, sx in SIDES:
                with k.called("mount"):
                    pinion(k, i, (sx * .20, .34, z + 1.16), (sx * .46, .62, z + 1.62), (sx * .52, .44, z + 2.16),
                           [(sx * .66, .56, z + 2.78), (sx * .74, 1.02, z + 2.50), (sx * .70, 1.36, z + 2.02), (sx * .58, 1.46, z + 1.56)], (sx * .24, .98, z + 1.14))
        k.acts["wings"] = 1.6
    else:  # Jade Charger: a dragon in plate
        r, l = b.hand(0, .14, -.34, -.10), b.hand(1, .02, -.40, -.18)
        arm(k, b, 0, r)
        arm(k, b, 1, l, None, (1, 0, 0))
        top = staff(k, r, .42, .66)
        with k.on("hand0"), k.kind("weapon", r, True):
            k.ball(.125, top, A)
            for i in range(8):
                a = math.tau * i / 8
                for e in (-24, 24):
                    q = math.radians(e)
                    dd = Vector((math.cos(a + e * .008) * math.cos(q), math.sin(a + e * .008) * math.cos(q), math.sin(q)))
                    spike_(k, top + dd * .11, dd, .08, .026, "Steel")
        with k.on("hand1"):
            scale_shield(k, l + Vector((-.10, -.10, .0)), .38, 4, -22)
        with k.on("barrel"):
            for sx in (1, -1):  # rows of great plates on the flanks
                for row in range(3):
                    with k.kind("mount", join=True):
                        rows = [[(sx * (.385 + .035 * row + .034 * t + .02 * math.cos(c * 1.6)), .18 + (c / 8 - .5) * (1.20 + .12 * row), z + 1.12 - .17 * row - .21 * t - .025 * math.cos(c * 1.57) * t) for c in range(9)] for t in (0, .33, .66, 1)]
                        k.drape(rows, "Team" if row % 2 == 0 else L, .032)
                        k.line([(p[0] + sx * .012, p[1], p[2] + .008) for p in rows[-1]], .017, A)
            with k.kind("mount", join=True):
                k.shell(.42, -44, 28, -150, -30, .040, "Team", (0, -.46, z + 1.0))
                k.torus(.10, .020, (0, -.872, z + .98), A, (90, 0, 0))
                k.ball(.070, (0, -.885, z + .98), G, s=(1, .6, 1))
        with k.on("mhead"), k.kind("mount", join=True), k.at((0, -1.10, z + 1.65), rx=14, s=1.02):
            k.plate([(-.055, -.30), (.055, -.30), (.090, -.02), (.070, .16), (0, .22), (-.070, .16), (-.090, -.02)], .034, "Team", (0, -.25, .205), (76, 0, 0), .010)
            k.ball(.030, (0, -.18, .238), G)
    finish(k, b, "knight", role)


# --- Towers

def storey(k, z, half, h, wall="Team", windows=1):
    """One floor of a temple: plaster, red pillars, beams and lit lattice windows."""
    with k.kind("torso", join=True):
        k.box((half * 2, half * 2, h), (0, 0, z + h / 2), wall, bevel=.014)
        with k.cut():
            for r in range(4):
                with k.at(rz=90 * r):
                    for c in range(windows):
                        x = (c - (windows - 1) / 2) * half * 1.9 / windows
                        k.box((half * 1.24 / windows, .09, h * .56), (x, -half, z + h * .50), "Dark", bevel=.004)
        for r in range(4):
            with k.at(rz=90 * r):
                for q in (-1, 1) if windows == 1 else (-1, 0, 1):
                    k.cyl(.038 + .02 * half, .036 + .02 * half, h, (q * half, -half, z), L, seg=20)
                    k.torus(.040 + .02 * half, .010, (q * half, -half, z + .03), A)
                k.box((half * 2.08, .05, .046), (0, -half - .012, z + h - .035), L, bevel=.008)
                k.box((half * 2.08, .06, .030), (0, -half - .014, z + .018), W, bevel=.006)
                for c in range(windows):
                    x = (c - (windows - 1) / 2) * half * 1.9 / windows
                    ww = half * 1.24 / windows
                    for q in range(1, 4):
                        k.box((.014, .022, h * .58), (x + (q / 4 - .5) * ww, -half + .004, z + h * .50), W, bevel=.003)
                    for q in (.38, .62):
                        k.box((ww, .020, .014), (x, -half + .004, z + h * q), W, bevel=.003)
    with k.kind("sac"):
        for r in range(4):
            with k.at(rz=90 * r):
                k.box((half * 1.24, .012, h * .54), (0, -half + .034, z + h * .50), G, bevel=.002)


def stone_lantern(k, x, y, z, s=1.0):
    with k.at((x, y, z), s=s):
        with k.kind("gear", join=True):
            k.box((.42, .42, .12), (0, 0, .06), "Stone", bevel=.03)
            k.lathe([(.15, .12), (.10, .20), (.085, .36), (.10, .52), (.17, .62), (.18, .66)], "Stone", seg=24)
            k.box((.34, .34, .06), (0, 0, .68), "Stone", bevel=.014)
            for sx in (1, -1):
                for sy in (1, -1):
                    k.box((.06, .06, .24), (sx * .11, sy * .11, .81), "Stone", bevel=.01)
        with k.kind("sac"):
            k.ball(.095, (0, 0, .81), G)
        roof(k, .93, .27, .20, "Stone", "Stone", True, 3)
        with k.kind("gear"):
            k.ball(.05, (0, 0, 1.15), "Stone")


def wyrm(k, i, pts, rad, head, rz, mat=GREEN, reach=None, parent="root", s=.8):
    """A dragon without legs that rises from the ground: chain, fins, head."""
    pts = [Vector(p) for p in pts]
    name = "wyrm%d" % i
    k.chain(name, pts[:-1], parent)
    k.acts.setdefault("writhe", {})[name] = 7
    if reach is not None:
        k.acts.setdefault("reach", {})[name] = reach
    with k.on(name):
        with k.kind("wing", pts[0], True):
            k.tube(pts, rad, mat, 26)
        line = curve(pts, [1] * len(pts), 3)[0]
        n = len(line)
        for q in range(2, n - 1, 1):
            d = (line[min(q + 1, n - 1)] - line[q - 1]).normalized()
            back = Vector((0, 1, 0)) - d * d.y
            back = back.normalized() if back.length > .2 else Vector((0, 0, 1))
            r = curve(pts, rad, 3)[1][q]
            spike_(k, line[q] + back * r * .85, back + d * -.3 + Vector((0, 0, .3)), r * 1.0, r * .26, A if q % 2 else "Team")
    with k.at(pts[-1], rx=head, rz=rz, s=s):
        tip = name + ".%d" % (len(pts) - 2)
        k.bone("%sj" % name, (0, -.02, -.03), tip)
        dragon_head(k, 1, mat, tip, name + "j", 14, B, "Team", True)
    k.acts.setdefault("bites", []).append(name + "j")


def temple(k):
    """Temple Keeper: a shrine whose bell heals whoever hears it."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0125, 52000
    scenery(k, z, 0, 9, 1.70, 1.70)
    k.bone("hall", (0, .06, z + 1.30))
    k.bone("loft", (0, .06, z + 1.80), "hall")
    k.bone("bell", (0, -.04, z + 1.20), "hall")
    k.acts.update(body="rooted", attack="toll", skill="toll")
    ring_ = lambda much, n: lambda t, x: {"bell": (much * math.sin(math.tau * x * n) * math.sin(math.pi * x), 0, 0)}
    k.acts["idle also"] = lambda t, x: {"bell": (4 * math.sin(math.tau * x * 2), 0, 0)}
    k.acts["attack also"], k.acts["skill also"] = ring_(44, 2), ring_(58, 4)
    k.acts["attack keys"] = [(.2, {"loft@": (0, 0, .03)}, "out"), (.34, {"hall@": (0, 0, -.03), "loft@": (0, 0, -.02)}, "in"), (.5, {"hall@": (0, 0, .0)}, "out")]
    k.acts["skill keys"] = [(.25, {"hall@": (0, 0, -.03)}), (.45, {"hall@": (0, 0, .06), "loft@": (0, 0, .10), "loft": (0, 0, 8)}, "out"), (.95, {"hall@": (0, 0, .05), "loft@": (0, 0, .08), "loft": (0, 0, -8)})]
    with k.kind("base", join=True):
        k.box((2.46, 2.46, .20), (0, .06, z + .10), "Stone", bevel=.03)
        k.box((2.20, 2.20, .14), (0, .06, z + .27), "Stone", bevel=.025)
        for r in range(4):
            with k.at((0, .06, 0), rz=90 * r):
                for i in range(7):
                    k.box((.31, .05, .11), ((i - 3) * .345, -1.225, z + .10), "Stone", bevel=.014)
        for i in range(3):
            k.box((.86, .20, .10), (0, -1.36 + i * .15, z + .05 + i * .09), "Stone", bevel=.016)
    with k.kind("legs", join=True):
        for x in (-.84, .84):
            for y in (-.84, -.28, .28, .84):
                k.cyl(.080, .072, .92, (x, .06 + y, z + .34), L, seg=26)
                k.lathe([(.12, 0), (.125, .03), (.085, .07)], "Stone", (x, .06 + y, z + .33), seg=26)
                k.torus(.084, .014, (x, .06 + y, z + 1.12), A)
    with k.on("hall"):
        with k.kind("torso", join=True):
            k.box((1.98, 1.98, .10), (0, .06, z + 1.30), L, bevel=.02)
            for r in range(4):
                with k.at((0, .06, 0), rz=90 * r):
                    k.box((1.80, .06, .13), (0, -.84, z + 1.19), W, bevel=.012)
                    for i in range(5):  # brackets
                        k.box((.10, .20, .06), ((i - 2) * .42, -.98, z + 1.34), A, bevel=.012)
        with k.at((0, .06, 0)):
            roof(k, z + 1.38, 1.30, .46, tiles=13, top=.40)
        for x, y in ((-1.12, -1.02), (1.12, -1.02), (-1.12, 1.14), (1.12, 1.14)):
            lantern(k, (x, y, z + 1.10), 1.05, G)
    with k.on("loft"), k.at((0, .06, 0)):
        storey(k, z + 1.78, .46, .44, windows=2)
        roof(k, z + 2.24, .82, .38, tiles=9)
        with k.at((0, 0, z + 2.64)):
            crest(k, "rook", "Team", 1.35, A)
    with k.on("bell"), k.kind("weapon", join=True):
        c = (0, -.04, z + .46)
        k.lathe([(.40, .0), (.415, .03), (.375, .11), (.320, .32), (.285, .54), (.200, .66), (.06, .71)], A, c, seg=56)
        k.torus(.392, .024, (0, -.04, z + .53), J)
        k.torus(.310, .016, (0, -.04, z + .84), J)
        k.torus(.055, .020, (0, -.04, z + 1.18), A, (90, 0, 0))
        for i in range(16):
            a = math.tau * i / 16
            k.ball(.022, (math.cos(a) * .304, -.04 + math.sin(a) * .304, z + .93), A)
        for i in range(4):
            a = math.tau * (i + .5) / 4
            k.ball(.052, (math.cos(a) * .345, -.04 + math.sin(a) * .345, z + .70), J, s=(1, 1, 1.4))
        k.ball(.085, (0, -.04, z + .47), "Steel")
    for sx in (1, -1):
        stone_lantern(k, sx * 1.42, -1.42, z, .92)
    for i, sx in SIDES:  # jade dragons on the back corners
        wyrm(k, i, [(sx * 1.10, 1.52, z + .02), (sx * 1.50, 1.42, z + .30), (sx * 1.58, 1.00, z + .68), (sx * 1.46, 1.22, z + 1.12), (sx * 1.50, .94, z + 1.56)], [.17, .165, .155, .135, .110], 14, sx * 8, GREEN, -math.pi / 2, s=.88)


def flame_pagoda(k):
    """Flame Pagoda: four slim storeys around one fire."""
    z = plinth(k, .78)
    scenery(k, z, .56, 6)
    k.voxel, k.budget = .0082, 30000
    k.acts.update(body="rooted", attack="spit", skill="erupt")
    with k.kind("base", join=True):
        k.box((1.02, 1.02, .12), (0, 0, z + .06), "Stone", bevel=.02)
        k.box((.86, .86, .08), (0, 0, z + .15), "Stone", bevel=.014)
    zz = z + .19
    k.chain("body", [(0, 0, zz), (0, 0, zz + .52), (0, 0, zz + 1.0), (0, 0, zz + 1.44)], "root")
    for i in range(4):
        half, h = .35 - i * .055, .34 - i * .026
        with k.on("body.%d" % i):
            storey(k, zz, half, h)
            roof(k, zz + h - .01, half * 1.62, .19, tiles=7 - i, top=.40)
        zz += h + .13
    for sx in (1, -1):
        for sy in (1, -1):
            with k.kind("gear", join=True):
                k.lathe([(.05, 0), (.045, .05), (.095, .13), (.105, .17), (.080, .17)], A, (sx * .47, sy * .47, z + .11), seg=24)
                for q in range(3):
                    a = math.tau * q / 3
                    spike_(k, (sx * .47 + math.cos(a) * .05, sy * .47 + math.sin(a) * .05, z + .16), (math.cos(a), math.sin(a), -.9), .07, .016, A)
            flame(k, (sx * .47, sy * .47, z + .27), .50, 3)
    with k.on("body.3"), k.at((0, 0, zz + .02)):
        crest(k, "rook", "Team", .90, A)
        flame(k, (0, 0, .13), 1.05, 5, 1.15)
    with k.at((0, -.40, z + .92), rx=6, s=.60):
        dragon_head(k, 1, A, "body.1", None, 26, A, "Red")
    with k.on("body.2"):
        for r in range(4):
            a = math.radians(45 + 90 * r)
            lantern(k, (math.cos(a) * .52, math.sin(a) * .52, z + 1.16), .46, G)


def breaker(k):
    """Drake Breaker: a stone golem two squares wide, with drakes for fists."""
    z = big_plinth(k, 2, 1)
    k.voxel, k.budget = .0105, 44000
    scenery(k, z, 0, 3, 1.70, .70)
    k.acts.update(body="biped", attack="cross", skill="slam", scale=1.35)
    b = Body(k, z, 1.80, 1.55, lean=10, crouch=.2, spread=.30, step=.10)
    b.sh = [Vector((sx * .86, -.02, z + 1.66)) for _, sx in SIDES]
    dice = random.Random(5)

    def stone_limb(a, c, r0, r1):
        with k.along(a, c) as ln:
            k.tube([(0, 0, 0), (0, 0, ln)], [r0 * .72, r1 * .72], "Rock", 12)
            for q in range(3):  # boulders around it
                t = (q + .5) / 3
                rr = r0 + (r1 - r0) * t
                k.box((rr * 1.9, rr * 1.9, ln / 3 * .96), (0, 0, ln * t), "Stone", (dice.uniform(-5, 5), dice.uniform(-5, 5), dice.uniform(-16, 16)), rr * .24, (dice.uniform(.90, 1.05), 1))
    for i, sx in SIDES:
        ankle = b.feet[i] + Vector((0, .04, .24))
        knee = ik(b.hips[i] + Vector((sx * .10, 0, 0)), ankle, .33, (sx * .3, -1, 0))
        k.bone("leg%d" % i, b.hips[i], "hips")
        k.bone("shin%d" % i, knee, "leg%d" % i)
        k.bone("foot%d" % i, ankle, "shin%d" % i)
        with k.on("leg%d" % i), k.kind("legs", b.hips[i], True):
            stone_limb(b.hips[i] + Vector((sx * .10, 0, 0)), knee, .21, .19)
        with k.on("shin%d" % i), k.kind("legs", knee, True):
            stone_limb(knee, ankle, .20, .22)
            with k.along(knee, ankle):
                k.plate([(-.15, -.10), (0, -.18), (.15, -.10), (.17, .06), (0, .22), (-.17, .06)], .09, "Team", (0, -.20, .04), (6, 0, 0), .025)
                k.torus(.23, .024, (0, 0, .20), A)
        with k.on("foot%d" % i), k.kind("legs", ankle, True), k.at(b.feet[i]):
            k.box((.46, .62, .22), (0, -.08, .11), "Stone", bevel=.06, taper=(.86, .80))
            for q in (-1, 0, 1):
                k.box((.13, .16, .13), (q * .145, -.41, .07), "Stone", (0, 0, q * -8), .035)
            k.torus(.21, .024, (0, 0, .20), A, s=(1, 1.1, 1))
    with k.on("hips"), k.kind("body", join=True):
        k.box((.78, .54, .34), b.hip + Vector((0, 0, .02)), "Rock", bevel=.08)
    sash_z = b.hip + Vector((0, 0, .16))
    with k.on("hips"), k.kind("cloth", join=True), k.at(sash_z, s=(1.25, .92, 1)):
        for q in range(3):
            k.torus(.34, .046, (0, 0, (q - 1) * .058), "Team" if q != 1 else A, (2 * (q - 1), 0, 0))
    with k.on("hips"):
        knot(k, sash_z + Vector((0, -.36, .0)), 2.0)
        for sx in (1, -1):
            silk(k, [sash_z + Vector((sx * .10, -.36, -.02)), sash_z + Vector((sx * .16, -.44, -.22)), sash_z + Vector((sx * .13, -.42, -.44)), sash_z + Vector((sx * .18, -.44, -.60))], .070, "Red", side=(1, 0, 0))
    with k.on("chest"):
        c = b.chest + Vector((0, .0, .10))
        with k.kind("torso", join=True), k.at(c, rx=b.lean):
            for x, y, zz, sx_, sy_, sz_ in ((-.32, -.02, .08, .60, .64, .52), (.32, -.02, .08, .60, .64, .52), (-.24, .0, -.28, .50, .56, .30), (.24, .0, -.28, .50, .56, .30), (0, .10, .20, .70, .50, .42)):
                k.box((sx_, sy_, sz_), (x, y, zz), "Stone", (dice.uniform(-4, 4), dice.uniform(-4, 4), dice.uniform(-5, 5)), .085)
            for sx in (1, -1):  # slabs of armour
                with k.at((sx * .32, -.345, .10), rx=-6, rz=sx * 8):
                    k.plate([(-.26, -.16), (-.10, -.25), (.22, -.20), (.27, .10), (.16, .21), (-.24, .18)], .07, "Team", bevel=.022)
                    k.line([(-.22, -.045, .13), (0, -.045, .155), (.17, -.045, .14)], .013, A)
            k.lathe([(.20, 0), (.215, .03), (.190, .07), (.140, .06)], A, (0, -.34, .04), (90, 0, 0), 40)
        with k.kind("sac"), k.at(c, rx=b.lean):
            k.ball(.135, (0, -.35, .04), G, s=(1, .7, 1))
        with k.kind("sac"), k.at(c, rx=b.lean):  # molten joints
            for x, zz in ((-.02, -.14), (.30, -.10), (-.30, -.10)):
                k.box((.34, .50, .035), (x, -.03, zz), G, (0, 0, 0), .01)
    n = b.neck + Vector((0, -.02, .10))
    with k.on("head"), k.at(n, s=1.0):  # gatehouse for a head
        with k.kind("head", join=True):
            k.box((.62, .56, .16), (0, 0, -.02), "Stone", bevel=.04)
            k.box((.52, .48, .30), (0, 0, .18), "Team", bevel=.03)
            for sx in (1, -1):
                k.cyl(.050, .050, .30, (sx * .27, -.25, .03), L, seg=22)
                k.torus(.052, .012, (sx * .27, -.25, .07), A)
                k.box((.20, .07, .05), (sx * .13, -.255, .285), L, (0, sx * 14, 0), .012)
            with k.cut():
                for sx in (1, -1):
                    k.box((.135, .10, .072), (sx * .125, -.24, .205), "Dark", (0, sx * 14, 0), .01)
                k.box((.30, .10, .05), (0, -.24, .085), "Dark", bevel=.008)
            for q in range(5):
                k.box((.030, .03, .055), ((q - 2) * .062, -.236, .085), "Stone", bevel=.006)
        with k.kind("sac"):
            for sx in (1, -1):
                k.box((.115, .02, .050), (sx * .125, -.212, .205), G, (0, sx * 14, 0), .004)
        roof(k, .345, .48, .24, tiles=7)
        with k.at((0, 0, .60)):
            crest(k, "rook", "Team", 1.05, A)
    for i, sx in SIDES:
        sh, hand = b.sh[i], Vector((sx * 1.30, -.38, z + .86))
        el = ik(sh, hand, .50, (sx, .5, -.2))
        k.bone("arm%d" % i, sh, "chest")
        k.bone("fore%d" % i, el, "arm%d" % i)
        k.bone("hand%d" % i, hand, "fore%d" % i)
        with k.on("arm%d" % i):
            with k.kind("arm", sh, True):
                k.box((.52, .54, .50), sh, "Stone", (0, sx * 10, 6), .13)
                stone_limb(sh, el, .20, .18)
            with k.at(sh, 0, sx * 6):  # shoulder guard of three overlapping plates
                for r in (2, 1, 0):
                    with k.kind("shoulder", join=True):
                        rows = []
                        for t in (0, .25, .5, .75, 1):
                            a, R = math.radians(-34 + r * 38 + 50 * t), .445 - .030 * r + .035 * t
                            rows.append([(sx * R * math.sin(a), y, R * math.cos(a) - .05 * (y / .36) ** 2) for y in (v / 5 * .36 - .36 for v in range(11))])
                        k.drape(rows, "Team" if r % 2 == 0 else L, .050)
                        k.line([(p[0] + sx * .012, p[1], p[2] + .004) for p in rows[-1]], .024, A)
                        for y in (-.24, 0, .24):
                            k.ball(.026, (rows[2][0][0] * 1.06, y, rows[2][5][2] * 1.04 + .01), A)
        with k.on("fore%d" % i), k.kind("arm", el, True):
            k.ball(.20, el, "Rock")
            stone_limb(el, hand, .19, .22)
            with k.along(el, hand) as ln:
                k.torus(.235, .032, (0, 0, ln * .55), A)
                k.torus(.240, .032, (0, 0, ln * .82), A)
        with k.at(hand + Vector((0, .02, .02)), rx=16, rz=sx * 4, s=1.16):
            k.bone("bite%d" % i, (0, -.02, -.03), "hand%d" % i)
            dragon_head(k, 1, M, "hand%d" % i, "bite%d" % i, 18, B, "Team")
        k.acts.setdefault("bites", []).append("bite%d" % i)


def mountain(k):
    """Mountain Guardian: a dragon turtle that carries its own mountain."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0135, 52000
    scenery(k, z, 0, 12, 1.70, 1.70)
    k.acts.update(body="beast", skill="quake", scale=.8)
    k.acts["attack keys"] = [(.19, {"neck": (-34, 0, 0), "mjaw": (30, 0, 0), "barrel@": (0, .16, .02), "barrel": (-5, 0, 0)}, "out"), (.34, {"neck": (56, 0, 0), "mhead": (-34, 0, 0), "mjaw": (34, 0, 0), "barrel@": (0, -.22, -.04), "barrel": (6, 0, 0)}, "in"), (.42, {"mjaw": (-8, 0, 0)}, "in"), (.56, {"neck": (48, 0, 8), "mhead": (-28, 0, 0), "barrel@": (0, -.20, -.04)})]
    k.bone("barrel", (0, .3, z + .74))
    with k.on("barrel"):
        with k.kind("body", join=True):
            k.lathe([(.55, z + .36), (1.02, z + .44), (1.22, z + .62), (1.20, z + .80), (.8, z + 1.0)], GREEN, (0, .10, 0), seg=52)
        with k.kind("torso", join=True):  # the shell
            k.lathe([(1.26, z + .66), (1.42, z + .74), (1.38, z + .86), (1.22, z + 1.08), (.90, z + 1.32), (.5, z + 1.44)], D, (0, .10, 0), seg=52)
        with k.kind("torso", join=True):
            for i in range(20):
                a = math.tau * (i + .5) / 20
                with k.at((math.cos(a) * 1.405, .10 + math.sin(a) * 1.405, z + .80), 0, 0, math.degrees(a) + 90):
                    k.plate([(-.205, .10), (.205, .10), (.215, -.02), (0, -.19), (-.215, -.02)], .075, A if i % 2 else L, (0, 0, 0), (-14, 0, 0), .020)
        for row, (rr, zz, n, size, tilt) in enumerate(((1.24, 1.02, 13, .30, -50), (.98, 1.24, 10, .31, -34))):
            for i in range(n):
                a = math.tau * (i + .5 * row) / n
                with k.kind("torso"), k.at((math.cos(a) * rr, .10 + math.sin(a) * rr, z + zz), 0, 0, math.degrees(a) + 90), k.at(rx=tilt):
                    k.plate([(-.80 * size, .62 * size), (.80 * size, .62 * size), (.92 * size, -.10 * size), (.44 * size, -.74 * size), (-.44 * size, -.74 * size), (-.92 * size, -.10 * size)], .10, ("Team", L)[(i + row) % 2], bevel=.030)
                    k.plate([(-.44 * size, .34 * size), (.44 * size, .34 * size), (.50 * size, -.06 * size), (.24 * size, -.42 * size), (-.24 * size, -.42 * size), (-.50 * size, -.06 * size)], .15, ("Team", L)[(i + row) % 2], bevel=.030)
        dice = random.Random(4)
        with k.kind("shoulder", join=True):  # peaks
            for x, y, r, h in ((.0, .22, .64, 1.02), (.46, .46, .40, .70), (-.46, .42, .42, .78), (.34, -.20, .34, .52), (-.36, -.16, .34, .48)):
                prof = [(r, 0), (r * .80, h * .22), (r * .60, h * .46), (r * .42, h * .66), (r * .22, h * .88), (r * .12, h)]
                k.lathe(prof, "Rock", (x, y, z + 1.24), (0, 0, dice.uniform(0, 60)), 7)
                for q in range(9):  # ledges
                    a, t = dice.uniform(0, 6.28), dice.uniform(.05, .75)
                    rr = r * (1 - .92 * t) * .95
                    k.box((r * .42, r * .34, h * .16), (x + math.cos(a) * rr, y + math.sin(a) * rr, z + 1.24 + h * t), "Rock", (dice.uniform(-16, 16), dice.uniform(-16, 16), math.degrees(a)), .03)
                if h > .6:
                    k.lathe([(r * .33, h * .76), (r * .24, h * .88), (r * .14, h * 1.01), (.02, h * 1.03)], "Paper", (x, y, z + 1.24), seg=16)
        with k.kind("shoulder", join=True):  # pines
            for x, y, s in ((.66, .04, 1.0), (-.68, .02, 1.1), (.08, -.46, .9), (.80, .30, .8), (-.76, .40, .8), (-.12, -.50, .7)):
                zz = z + 1.30
                k.cyl(.022 * s, .018 * s, .16 * s, (x, y, zz), W, seg=12)
                for q in range(3):
                    k.lathe([(.02, 0), (.120 * s * (1 - .25 * q), .01), (.03 * s, .13 * s)], J, (x, y, zz + (.10 + q * .085) * s), seg=14)
        with k.at((0, .22, z + 2.20)):  # fort on the peak
            with k.kind("base", join=True):
                k.box((.62, .62, .10), (0, 0, -.01), "Stone", bevel=.02)
            storey(k, .03, .24, .26)
            roof(k, .28, .44, .20, tiles=7)
            with k.at((0, 0, .49)):
                crest(k, "rook", "Team", 1.0, A)
    neck = [Vector(p) for p in ((0, -1.00, z + .78), (0, -1.26, z + .92), (0, -1.36, z + 1.22), (0, -1.34, z + 1.44))]
    k.chain("neck", neck[:3], "barrel")
    with k.on("neck"), k.kind("body", join=True):
        k.tube(neck, [.36, .30, .245, .20], GREEN, 30)
        for i in range(7):
            t = i / 6
            p = neck[0].lerp(neck[1], t * 3) if t < 1 / 3 else neck[1].lerp(neck[2], t * 3 - 1) if t < 2 / 3 else neck[2].lerp(neck[3], t * 3 - 2)
            rr = .34 - .15 * t
            k.ball(rr * .8, p + Vector((0, -rr * .72, -rr * .30)), "Belly", s=(1, .5, .42), r=(-24 + 20 * t, 0, 0))
    k.bone("mhead", neck[3], "neck.2")
    with k.at((0, -1.28, z + 1.50), rx=20, s=.98):
        k.bone("mjaw", (0, -.02, -.03), "mhead")
        dragon_head(k, 1, GREEN, "mhead", "mjaw", 14, B, "Team", True)
    tail = [(0, 1.34, z + .66), (.12, 1.62, z + .46), (.42, 1.74, z + .30), (.70, 1.66, z + .22)]
    k.chain("tail", tail[:3], "barrel")
    with k.on("tail"), k.kind("body", join=True):
        k.tube(tail, [.24, .17, .11, .02], GREEN, 24)
        for i in range(4):
            spike_(k, Vector(tail[0]).lerp(Vector(tail[2]), i / 3.2) + Vector((0, .04, .16 - .03 * i)), (0, .5, 1), .15, .036, A)
    for i, (sx, end) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        hip = (sx * .86, .10 + end * .84, z + .62)
        dragon_leg(k, i, hip, (sx * 1.26, .10 + end * 1.10 - .06, z), .34, .235, GREEN, -.2 if end < 0 else -.4, 1.5, toes=4, fur=GREEN)


# --- The two-square empress

def feathers(k, i, root, wrist):
    """A wing of burning feathers from the shoulder over the wrist."""
    sx = (1, -1)[i]
    root, wrist = Vector(root), Vector(wrist)
    elbow = root.lerp(wrist, .5) + Vector((sx * -.02, .10, .16))
    end = wrist + Vector((sx * .34, .02, .10))
    name = "wing%d" % i
    k.chain(name, [root, elbow, wrist], "chest")
    k.acts.setdefault("lazy", {})[name] = .6
    bone_ = curve([root, elbow, wrist, end], [1] * 4, 6)[0]
    with k.on(name):
        with k.kind("wing", root, True):
            k.tube([root, elbow, wrist, end], [.075, .070, .055, .012], A, 18)
        n = 13
        for row, (count, ln0, ln1, wide, mats, off) in enumerate(((n, .50, .92, .085, ("Team", "Fire"), .03), (n - 2, .32, .52, .075, (M, "Team"), 0), (n - 4, .18, .28, .060, (A, A), -.03))):
            for q in range(count):
                t = (q + .4) / count
                p = bone_[min(len(bone_) - 1, round(t * (len(bone_) - 1)))]
                ang = math.radians(-96 + 84 * t ** 1.4)
                d = Vector((sx * math.cos(ang), .12, math.sin(ang))).normalized()
                ln = ln0 + (ln1 - ln0) * math.sin(.4 + t * 2.0)
                with k.kind("wing", root, True), k.along(p + Vector((0, off, 0)), p + Vector((0, off, 0)) + d, (0, -1, 0)):
                    rows = [[(u * wide * math.sin(.35 + 2.75 * v) * (1 if v < .98 else .4), .030 * u * u + .06 * v * v, ln * v) for u in (-1, -.5, 0, .5, 1)] for v in (g / 8 for g in range(9))]
                    k.drape(rows, mats[q % 2], .020)
                    k.tube([(0, -.012, 0), (0, .004, ln * .5), (0, .046, ln * .95)], [.012, .010, .004], A, 8)
        with k.kind("sac"):
            k.ball(.052, wrist + Vector((0, -.05, 0)), G)


def phoenix(k):
    """Phoenix Empress: wings of fire two squares wide."""
    z = big_plinth(k, 2, 1)
    k.voxel, k.budget = .0092, 44000
    scenery(k, z, 0, 8, 1.70, .70)
    b = warrior(k, z, "queen", "archer", twist=0)
    k.acts.update(attack="bow", skill="hover", wings=1.5)
    r, l = b.hand(0, -.30, -.14, .02), b.hand(1, -.04, -.50, .04)
    arm(k, b, 0, r, (1, .3, .1), None, True)
    arm(k, b, 1, l, (-.3, .2, -.9), (0, 0, 1), True)
    bow(k, b, l, r, 1.02)
    for i, sx in SIDES:
        root = b.chest + Vector((sx * .10, .22, .14))
        feathers(k, i, root, root + Vector((sx * .98, .10, .50)))
    for i in range(5):  # tail feathers
        x = (i - 2) * .20
        pts = [Vector((x * .4, .24, z + .76)), Vector((x * .8, .46, z + .60)), Vector((x * 1.25, .60, z + .34)), Vector((x * 1.5, .64, z + .13))]
        name = "plume%d" % i
        k.chain(name, pts[:3], "hips")
        with k.on(name), k.kind("wing", pts[0], True):
            k.tube(pts, [.016, .014, .012, .008], A, 10)
            ps = curve(pts, [1] * 4, 5)[0]
            k.drape([[p + Vector((u * .075 * math.sin(.3 + 2.6 * q / (len(ps) - 1)), .02 * u * u, 0)) for u in (-1, -.5, 0, .5, 1)] for q, p in enumerate(ps)], "Team" if i % 2 else "Fire", .018)
            k.ball(.062, pts[-1], G, s=(1, .6, 1.2))
            k.torus(.066, .012, pts[-1], A, (90, 0, 0), s=(1, 1, 1))
    for sx in (1, -1):
        for x, y, s in ((1.32, -.28, .80), (1.02, -.50, .55)):
            with k.kind("gear", join=True):
                k.lathe([(.07, 0), (.05, .04), (.10, .12), (.12, .16), (.09, .16)], A, (sx * x, y, z), seg=26)
            flame(k, (sx * x, y, z + .14), s, 4)
    finish(k, b, "queen", "archer")


SPECIAL = {("rook", "supporter"): temple, ("rook", "archer"): flame_pagoda, ("rook", "fighter"): breaker, ("rook", "tanker"): mountain, ("queen", "archer"): phoenix}


def hero(k, base, role):
    if (base, role) in SPECIAL:
        SPECIAL[base, role](k)
    elif base == "knight":
        knight(k, role)
    else:
        foot_hero(k, base, role)


ALL = make_all(hero)
