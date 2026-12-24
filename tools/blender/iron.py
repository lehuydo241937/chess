"""Iron Sovereignty: riveted power armour, reactors, guns and tracked fortresses."""
import kit
from hero import *

kit.THEME = "iron"
M, A, G, D, S, T = "IronMain", "IronAccent", "IronGlow", "Dark", "IronDeep", "Steel"


# --- Ornaments

def seal(k, loc, r=(0, 0, 0), s=1.0):
    """Red wax with two strips of an oath."""
    with k.at(loc, *r, s):
        for x, ln, turn in ((-.012, .15, 7), (.014, .115, -8)):
            with k.at((x, 0, 0), 0, turn, 0):
                k.drape([[(u * .018, -.010 - .012 * math.sin(t * 5 + x * 50), -t * ln) for u in (-1, 0, 1)] for t in (0, .25, .5, .75, 1)], "Paper", .022)
        k.cyl(.034, .030, .020, (0, -.004, 0), "Red", (90, 0, 0), 16, .006)
        k.cyl(.018, .016, .012, (0, -.020, 0), "Red", (90, 0, 0), 12, .003)


def wings(k, loc, wide, mat=A, r=(0, 0, 0)):
    """The sign of the Sovereignty: a winged skull above a sword, in relief, facing -Y."""
    with k.fine(), k.at(loc, *r, wide):
        for sx in (1, -1):
            arm = [Vector(p) for p in ((sx * .05, .0, .06), (sx * .18, -.01, .155), (sx * .33, -.01, .165), (sx * .47, .0, .10))]
            k.tube(arm, [.045, .040, .034, .018], mat, 12)
            for i in range(7):
                t = i / 6
                p = arm[0].lerp(arm[1], t * 3) if t < 1 / 3 else arm[1].lerp(arm[2], t * 3 - 1) if t < 2 / 3 else arm[2].lerp(arm[3], t * 3 - 2)
                a = math.radians(-84 + 70 * t)
                ln = .17 + .13 * math.sin(t * 2.3)
                d = Vector((sx * math.cos(a), 0, math.sin(a)))
                k.tube([p + Vector((0, .012, 0)), p + d * ln * .55 + Vector((0, -.012, 0)), p + d * ln + Vector((0, .010, 0))], [.022, .029, .007], mat, 10)
        k.plate([(-.026, .02), (-.030, -.30), (0, -.42), (.030, -.30), (.026, .02)], .05, mat, bevel=.012)
        k.box((.17, .06, .034), (0, -.004, -.055), mat, bevel=.012)
        skull(k, (0, -.045, .10), .21, mat)


def skull(k, loc, s, mat="Bone", r=(0, 0, 0)):
    with k.fine(), k.at(loc, *r, s):
        k.ball(.5, (0, .06, .10), mat, s=(.86, 1.0, .86))
        k.box((.46, .34, .34), (0, -.20, -.22), mat, bevel=.09, taper=(1.35, 1.1))
        with k.cut(sculpt.kind_of(mat, "")):
            for sx in (1, -1):
                k.ball(.15, (sx * .19, -.42, .02), "Dark", s=(1, 1, .9))
            k.box((.10, .3, .14), (0, -.44, -.15), "Dark", (0, 45, 0), .01)
            for i in range(4):
                k.box((.022, .2, .15), ((i - 1.5) * .09, -.40, -.33), "Dark", bevel=0)


def vent(k, loc, w, h, r=(0, 0, 0), n=4, mat=S, glow=None):
    """A grille: a dark opening with slats, facing -Y."""
    with k.at(loc, *r):
        with k.cut():
            k.box((w, .07, h), (0, 0, 0), D, bevel=.008)
        with k.fine():  # a group of their own, or the opening would swallow them
            for i in range(n):
                k.box((w * 1.04, .030, h / n * .42), (0, .012, (i - (n - 1) / 2) * h / n), mat, (28, 0, 0), .004)
        if glow:
            k.box((w * .9, .012, h * .9), (0, .046, 0), glow, bevel=0)


def pouch(k, loc, s=1.0, rz=0, mat="Leather"):
    with k.at(loc, 0, 0, rz, s):
        k.box((.085, .055, .10), (0, 0, 0), mat, bevel=.016)
        k.box((.092, .064, .045), (0, -.003, .030), mat, bevel=.012)
        k.cyl(.009, .009, .012, (0, -.034, .016), A, (90, 0, 0), 10)


def cross(k, loc, s, r=(0, 0, 0), mat="Red"):
    with k.at(loc, *r):
        k.box((s, .03, s * .32), (0, 0, 0), mat, bevel=.006)
        k.box((s * .32, .03, s), (0, 0, 0), mat, bevel=.006)


# --- Parts of the soldier

@part_of("head", True)
def helmet(k, base, role="", plume=True):
    """Built at the origin of the head, about .33 high: a closed helm with a respirator."""
    with k.at((0, 0, .15), s=(.90, 1.08, 1)):
        k.ball(.160, (0, .012, .010), M, s=(1, 1, 1.02))
        k.lathe([(.120, -.15), (.146, -.11), (.158, -.02)], M, (0, .012, 0), seg=36)
    # Face plate: brow, cheeks and a long snout
    k.box((.250, .075, .040), (0, -.140, .212), M, (24, 0, 0), .014, (.86, 1))
    for sx in (1, -1):
        k.box((.085, .10, .115), (sx * .082, -.108, .080), M, (0, sx * -6, sx * 24), .022, (1, .9))
        k.box((.095, .030, .016), (sx * .064, -.186, .196), A, (24, sx * 12, sx * -10), .005)
    k.box((.105, .125, .125), (0, -.150, .070), S, (-10, 0, 0), .026, (.62, .80))
    k.box((.028, .06, .10), (0, -.182, .155), S, (-18, 0, 0), .010)
    k.box((.034, .26, .030), (0, .005, .312), A, (0, 0, 0), .010)  # ridge
    k.torus(.162, .012, (0, .018, .118), A, s=(.93, 1.08, 1), arc=250, start=-35)
    with k.cut():
        for sx in (1, -1):  # deep eyes
            k.box((.080, .09, .036), (sx * .066, -.190, .168), D, (0, sx * 16, sx * -18), .006)
        for i in range(4):
            k.box((.012, .06, .075), ((i - 1.5) * .022, -.222, .048), D, (-10, 0, 0), .003)
    for sx in (1, -1):
        k.box((.074, .020, .030), (sx * .064, -.158, .168), G, (0, sx * 16, sx * -20), .006)
        k.lathe([(.030, 0), (.034, .010), (.034, .050), (.026, .060)], S, (sx * .066, -.168, .030), (76, 0, sx * -30), 18)
        k.cyl(.022, .022, .008, (sx * .095, -.222, .046), A, (76, 0, sx * -30), 14)
        k.lathe([(.056, 0), (.056, .016), (.042, .028), (.036, .028)], S, (sx * .138, .020, .150), (0, 90 * sx, 0), 24)
        k.ball(.022, (sx * .166, .020, .150), A, s=(.6, 1, 1))
        k.tube([(sx * .098, -.150, .012), (sx * .150, -.05, -.012), (sx * .125, .10, .0)], .014, D, 10)
    if role == "archer":  # rangefinder over one eye
        k.cyl(.034, .042, .12, (.072, -.150, .165), S, (90, 0, 0), 16, .006)
        k.cyl(.046, .046, .018, (.072, -.262, .165), A, (90, 0, 0), 16, .004)
        k.cyl(.034, .034, .010, (.072, -.278, .165), G, (90, 0, 0), 16)
        k.box((.018, .17, .018), (.135, -.10, .225), A, (0, 0, 14), .004)
    with k.at((0, .01, .318)):
        crest(k, base, "Team", .92, A)


@part_of("torso")
def torso(k, b, cloth=True, seals=True):
    w, h = b.w, b.h
    with b.on_hips():
        with k.kind("body"):
            k.ball(.165 * w, (0, .01, .0), D, s=(1.12, .86, .86))
        with k.kind("legs", join=True):  # belt
            with k.at(s=(1.06, .84, 1)):
                k.lathe([(.180 * w, .0), (.196 * w, .018), (.196 * w, .062), (.180 * w, .080)], S, (0, 0, .015), seg=32)
            k.box((.115 * w, .05, .085), (0, -.170 * w, .055), A, bevel=.014)
            skull(k, (0, -.200 * w, .058), .070 * w, A)
            for x, y, rz in ((-.155, -.115, -38), (.165, -.105, 42), (-.205, .02, -90), (.205, .03, 90)):
                pouch(k, (x * w, y * w, -.005), .95, rz)
            for i in range(5):  # chain
                t = i / 4
                k.torus(.017, .0055, ((-.13 + .10 * t) * w, -.178 * w - .01, -.005 - .045 * math.sin(t * math.pi)), T, (90, 90 * (i % 2), 0), s=(1, .8, 1))
    with k.on("chest"), k.kind("body", join=True):  # ribbed waist
        for i in range(5):
            p = b.waist + b.up * (i * .030 - .02) * h
            with k.at(p, rx=b.lean, s=(1.08, .84, 1)):
                k.torus(.148 * w, .021, (0, 0, 0), D)
        with k.at(b.waist, rx=b.lean, s=(1.05, .82, 1)):
            k.cyl(.145 * w, .155 * w, .15 * h, (0, 0, -.04), D, seg=24)
    with b.on_chest():
        with k.kind("torso", join=True):  # breastplate
            with k.at((0, .0, 0), s=(1.06, .80, 1)):
                k.lathe([(.165 * w, -.150 * h), (.205 * w, -.120 * h), (.250 * w, .0), (.262 * w, .075 * h), (.225 * w, .145 * h), (.140 * w, .185 * h)], M, seg=36)
            for sx in (1, -1):
                k.ball(.135 * w, (sx * .108 * w, -.112 * w, .060 * h), M, s=(1.0, .74, .80), r=(-6, 0, sx * -14))
            k.box((.045, .10, .20 * h), (0, -.178 * w, -.030 * h), S, (6, 0, 0), .012)
            wings(k, (0, -.228 * w, .070 * h), .29 * w)
            for sx in (1, -1):
                k.cyl(.014, .011, .014, (sx * .20 * w, -.128 * w, -.055 * h), T, (80, 0, sx * 40), 6)
            with k.cut():
                for sx in (1, -1):
                    k.box((.060 * w, .05, .010), (sx * .125 * w, -.185 * w, -.062 * h), D, (0, 0, sx * 28), 0)
                    k.box((.050 * w, .05, .010), (sx * .125 * w, -.180 * w, -.088 * h), D, (0, 0, sx * 28), 0)
        with k.kind("torso", join=True):  # gorget
            with k.at((0, .01, .150 * h), s=(1.08, .94, 1)):
                k.lathe([(.165 * w, -.03), (.180 * w, .02), (.165 * w, .075), (.148 * w, .078), (.142 * w, .0)], S, seg=32)
                k.torus(.160 * w, .014, (0, 0, .075), A)
            k.tube([(-.10 * w, -.17 * w, -.105 * h), (-.16 * w, -.19 * w, -.05 * h), (-.215 * w, -.10 * w, -.02 * h), (-.22 * w, .10 * w, .02 * h)], .017, D, 8)
            k.tube([(.10 * w, -.17 * w, -.105 * h), (.16 * w, -.19 * w, -.05 * h), (.215 * w, -.10 * w, -.02 * h), (.22 * w, .10 * w, .02 * h)], .017, D, 8)
        if seals:
            with k.kind("torso", join=True):
                seal(k, (.165 * w, -.208 * w, .010 * h), (0, 0, 24), .95)
    with k.on("head"), k.kind("body", join=True), k.at(b.neck, rx=b.lean * .5):
        for i in range(4):
            k.torus(.092 * w, .020, (0, .005, -.045 + i * .030), D)
        k.cyl(.090 * w, .086 * w, .14, (0, .005, -.07), D, seg=24)
    if cloth:
        tabard(k, b, "Team", A)


@part_of("shoulder")
def pauldrons(k, b, s=1.0, mat="Team", rim=A, spikes=False):
    """Great domed shoulder plates with a thick rim."""
    w = b.w * s
    for i, sx in SIDES:
        p = b.sh[i]
        k.bone("pad%d" % i, p, "arm%d" % i if "arm%d" % i in k.bones else "chest")
        with k.on("pad%d" % i), k.kind("shoulder", join=True), k.at((p.x + sx * .055 * w, p.y, p.z - .010), 0, sx * 24, b.twist):
            low = lambda a: -10 * math.cos(math.radians(a if sx > 0 else 180 - a))
            k.shell(.188 * w, -8, 90, thick=.034, mat=mat, s=(1.0, 1.10, 1.0), wave=low)
            rimline = []
            for j in range(48):
                a = math.tau * j / 48
                e = math.radians(-8 + low(math.degrees(a)))
                rimline.append((math.cos(a) * math.cos(e) * .184 * w, math.sin(a) * math.cos(e) * .184 * w * 1.10, math.sin(e) * .184 * w))
            k.line(rimline + rimline[:1], .021, rim, closed=True)
            k.line([(math.cos(a) * .191 * w * math.cos(.42), math.sin(a) * .191 * w * 1.10 * math.cos(.42), math.sin(.42) * .191 * w) for a in (math.tau * j / 40 for j in range(41))], .0085, rim, closed=True)
            q = math.radians(8)  # sign on the outside
            out = Vector((sx * math.cos(q), 0, math.sin(q)))
            with k.facing(out * .200 * w, out):
                wings(k, (0, .0, .0), .20 * w, rim)
            for a in (-70, -35, 35, 70):
                q = math.radians(a if sx > 0 else 180 - a)
                k.ball(.0135, (math.cos(q) * .192 * w * math.cos(.12), math.sin(q) * .192 * w * 1.1 * math.cos(.12), .045 * w), T)
            if spikes:
                for a in (-40, 0, 40):
                    q = math.radians(a if sx > 0 else 180 - a)
                    with k.along((math.cos(q) * .14 * w, math.sin(q) * .15 * w, .13 * w), (math.cos(q) * .30 * w, math.sin(q) * .30 * w, .30 * w)):
                        k.lathe([(.034, 0), (.028, .03), (.018, .08), (.003, .15)], T, seg=14)


def legs(k, b):
    """Armoured legs: cuisse, knee cap, flared greave and a heavy boot."""
    w = b.w
    for (i, sx), (hip, knee, ankle) in zip(SIDES, leg_joints(k, b)):
        with k.on("leg%d" % i):
            with k.kind("body", hip):
                k.tube([hip, knee], [.088 * w, .070 * w], D, 16)
            with k.kind("legs", join=True), k.along(hip, knee) as ln:
                with k.at((0, -.012 * w, 0), s=(1, 1.08, 1)):
                    k.lathe([(.088 * w, .10 * ln), (.112 * w, .22 * ln), (.118 * w, .50 * ln), (.104 * w, .78 * ln), (.090 * w, .84 * ln)], M, seg=28)
                k.box((.120 * w, .06, .52 * ln), (0, -.124 * w, .48 * ln), "Team", bevel=.018, taper=.86)
                k.torus(.094 * w, .010, (0, -.012 * w, .83 * ln), A, s=(1, 1.08, 1))
        with k.on("shin%d" % i), k.kind("legs", knee, True), k.along(knee, ankle) as ln:
            k.cyl(.060 * w, .060 * w, ln, (0, 0, 0), D, seg=16)
            k.ball(.088 * w, (0, -.030 * w, .0), "Team", s=(1, .92, 1.10))
            k.torus(.080 * w, .012, (0, -.056 * w, .004), A, (78, 0, 0), s=(1, 1.10, 1))
            k.lathe([(.016, 0), (.014, .012), (.004, .035)], A, (0, -.108 * w, .004), (90, 0, 0), 12)
            with k.at((0, .006, 0), s=(1, 1.12, 1)):
                k.lathe([(.076 * w, .16 * ln), (.100 * w, .28 * ln), (.110 * w, .50 * ln), (.114 * w, .78 * ln), (.132 * w, .97 * ln), (.126 * w, 1.03 * ln)], M, seg=30)
                k.torus(.131 * w, .013, (0, 0, .97 * ln), A)
            k.box((.060 * w, .05, .66 * ln), (0, -.118 * w, .60 * ln), S, (-3, 0, 0), .014, .8)
            for s in (1, -1):
                k.cyl(.013, .010, .016, (s * .098 * w, -.052 * w, .52 * ln), T, (74, 0, s * 56), 6)
        foot = b.feet[i]
        with k.on("foot%d" % i), k.kind("legs", ankle, True), k.at(foot, rz=-sx * 9, s=w):
            k.box((.180, .345, .042), (0, -.045, .022), D, bevel=.014)
            k.ball(.098, (0, -.135, .050), M, s=(.96, 1.05, .74))
            k.box((.155, .20, .105), (0, -.010, .080), M, bevel=.034, taper=(.84, .72))
            k.ball(.080, (0, .070, .058), S, s=(.98, .9, .86))
            k.torus(.092, .012, (0, -.150, .048), A, (0, 0, 0), arc=180, start=180, s=(1, 1.02, 1))
            k.box((.170, .030, .030), (0, -.058, .118), A, (-24, 0, 0), .008)


def arm(k, b, i, hand, hint=None, rod=None, heavy=False):
    """Suit arm with vambrace and gauntlet."""
    s, e, hand = arm_joints(k, b, i, hand, hint)
    w = b.w * (1.12 if heavy else 1)
    with k.on("arm%d" % i):
        with k.kind("arm", s):
            k.ball(.078 * w, s, D)
            k.tube([s, e], [.072 * w, .058 * w], D, 16)
        with k.kind("arm", s, True), k.along(s, e) as ln:
            k.lathe([(.074 * w, .42 * ln), (.090 * w, .52 * ln), (.090 * w, .80 * ln), (.074 * w, .90 * ln)], M, seg=24)
    with k.on("fore%d" % i), k.kind("arm", e, True):
        out = e - (Vector(s) + hand) / 2
        with k.along(e, hand, out if out.length > .01 else (0, 1, 0)) as ln:
            k.ball(.076 * w, (0, 0, 0), S)
            k.lathe([(.040 * w, 0), (.032 * w, .03), (.012 * w, .045)], A, (0, -.055 * w, 0), (90, 0, 0), 16)
            k.lathe([(.060 * w, .06 * ln), (.090 * w, .22 * ln), (.098 * w, .44 * ln), (.088 * w, .70 * ln), (.096 * w, .80 * ln), (.090 * w, .84 * ln)], M, seg=28)
            k.torus(.095 * w, .012, (0, 0, .80 * ln), A)
            k.box((.075 * w, .045, .46 * ln), (0, -.085 * w, .46 * ln), "Team" if heavy else S, bevel=.014, taper=.8)
    with k.on("hand%d" % i), k.kind("arm", e, True):
        fist(k, hand, e, S, rod, 1.18 * w)
    return e


def soldier(k, z, base, role, legged=True, cloth=True, **more):
    """Armour, legs and head, ready for weapons."""
    b = pose(k, z, base, role, **more)
    if legged:
        legs(k, b)
    torso(k, b, cloth)
    with b.on_head():
        helmet(k, base, role)
    return b


# --- Weapons. Each is built around the hand that holds it.

@part_of("weapon", True)
def rifle(k, p, ln, s=1.0, rx=0, rz=0, drum=False):
    """Heavy bolt gun pointing forward from p, the grip at the origin."""
    with k.at(p, rx, 0, rz, s):
        k.box((.022, .07, .12), (0, .03, -.05), "Leather", (-14, 0, 0), .010)
        k.torus(.036, .0075, (0, -.045, -.030), S, (0, 90, 0), arc=200, start=80)
        k.box((.085, .40, .115), (0, -.07, .060), S, bevel=.018)  # receiver
        k.box((.094, .22, .060), (0, -.13, .095), M, bevel=.014)
        k.box((.070, .20, .125), (0, .235, .040), M, (6, 0, 0), .024, (1, .86))  # stock
        k.box((.078, .035, .150), (0, .335, .028), D, (6, 0, 0), .012)
        with k.cut():
            k.box((.03, .11, .036), (.046, -.12, .088), D, bevel=.004)
            for i in range(4):
                k.box((.12, .012, .035), (0, -.215 - i * .022, .062), D, bevel=0)
        k.cyl(.042, .042, ln * .62, (0, -.25, .062), M, (90, 0, 0), 20, .006)  # shroud
        with k.cut():
            for i in range(3):
                k.cyl(.013, .013, .16, (-.08, -.32 - i * ln * .17, .062), D, (0, 90, 0), 10)
        k.cyl(.026, .026, ln, (0, -.25, .062), D, (90, 0, 0), 16)
        k.lathe([(.040, 0), (.052, .015), (.052, .075), (.040, .095)], A, (0, -.23 - ln, .062), (90, 0, 0), 20)  # muzzle
        with k.cut():
            k.cyl(.024, .024, .20, (0, -.18 - ln, .062), D, (90, 0, 0), 14)
            k.box((.16, .018, .022), (0, -.28 - ln, .062), D, bevel=0)
        for i in range(2):  # sights
            k.box((.014, .020, .040), (0, -.03 - i * (ln * .6 + .15), .135), T, bevel=.004)
        k.cyl(.024, .024, .150, (0, .04, .150), S, (90, 0, 0), 16, .004)  # scope
        k.cyl(.030, .030, .020, (0, -.10, .150), A, (90, 0, 0), 16, .004)
        k.cyl(.021, .021, .008, (0, -.117, .150), G, (90, 0, 0), 14)
        k.box((.018, .05, .04), (0, -.03, .122), S, bevel=.004)
        if drum:
            k.cyl(.085, .085, .070, (-.035, -.14, -.045), S, (0, 90, 0), 24, .012)
            k.torus(.060, .009, (.040, -.14, -.045), A, (0, 90, 0))
        else:
            for i in range(5):  # curved magazine
                k.box((.046, .085, .042), (0, -.135 - .006 * i * i, -.015 - i * .034), T if i % 2 else S, (i * 5, 0, 0), .008)
        wings(k, (.048, -.02, .062), .11, A, (0, 0, 90))


@part_of("weapon", True)
def tower_shield(k, loc, w, h, r=(0, 0, 0), sign=True):
    """A curved wall of layered plates."""
    with k.at(loc, *r):
        bend = lambda u: .28 * w * u * u
        edge = lambda q, z: q * (1.08 - .30 * max(0, (z - .62) / .38) ** 1.5 - .10 * max(0, (-z - .70) / .30))
        def sheet(sx, z0, z1, thick, mat, y):
            rows = [[(edge(u, z / h if h else 0) * w * sx, y + bend(u * sx), z) for u in (q / 8 - 1 for q in range(17))] for z in (z1 + (z0 - z1) * i / 14 for i in range(15))]
            k.drape(rows, mat, thick)
            return rows
        outer = sheet(1.0, -h, h, .045, M, 0)
        sheet(.80, -h * .84, h * .84, .05, "Team", -.028)
        rim = [r2[0] for r2 in outer] + outer[-1][1:-1] + [r2[-1] for r2 in reversed(outer)] + list(reversed(outer[0][1:-1]))
        k.line([(x, y + .015, z) for x, y, z in rim] + [(rim[0][0], rim[0][1] + .015, rim[0][2])], .024, A, closed=True)
        for z in (-.52, .60):
            k.drape([[(edge(u, z) * w * .98, bend(u) - .040, z * h + d) for u in (q / 6 - 1 for q in range(13))] for d in (.028, -.028)], S, .05)
            for u in (-.86, -.43, .43, .86):
                k.ball(.020, (u * w * 1.02, bend(u) - .042, z * h), T, s=(1, .7, 1))
        if sign:
            wings(k, (0, -.072, .02), 1.05 * w)
            skull(k, (0, -.105, .02 + .05 * w), .22 * w, A)
        with k.cut():
            k.box((w * .72, .30, .042), (0, -.02, h * .60), D, bevel=.008)
        k.box((w * .70, .014, .030), (0, .004, h * .60), G, bevel=0)
        k.box((.05, .06, .30), (0, .060, 0), S, bevel=.014)


@part_of("weapon", True)
def chainsword(k, p, ln, rx=0, ry=0, rz=0, s=1.0):
    with k.at(p, rx, ry, rz, s):
        for i in range(6):
            k.torus(.026, .0125, (0, 0, -.085 + i * .024), "Leather", s=(.9, 1.15, 1))
        k.cyl(.022, .022, .20, (0, 0, -.10), "Leather", seg=14)
        k.lathe([(.020, -.05), (.036, -.03), (.036, .0), (.022, .012)], A, (0, 0, -.105), seg=16)
        k.box((.075, .24, .042), (0, 0, .075), A, bevel=.012)
        for sy in (1, -1):
            k.ball(.030, (0, sy * .125, .075), A)
        k.box((.094, .165, .165), (0, .010, .165), S, bevel=.024)  # motor
        with k.cut():
            for i in range(3):
                k.box((.12, .016, .080), (0, -.025 + i * .036, .165), D, bevel=0)
        k.cyl(.018, .018, .10, (.035, .085, .19), T, (-40, 0, 0), 12)
        out = [(-.062, 0), (.062, 0), (.066, ln * .55), (.052, ln * .86), (.012, ln), (-.040, ln * .94), (-.062, ln * .6)]
        k.plate(out, .052, M, (0, 0, .24), (0, 0, 90), .012)
        k.plate([(x * .55, z * .80 + ln * .08) for x, z in out], .066, "Team", (0, 0, .24), (0, 0, 90), .008)
        n = 9
        for a, c in zip(out[1:], out[2:] + out[:1]):  # teeth all around
            if c == out[0]:
                break
            a, c = Vector(a), Vector(c)
            d = c - a
            many = max(1, round(d.length / .058))
            for i in range(many):
                q = a + d * ((i + .5) / many)
                nrm = Vector((d.y, -d.x)).normalized()
                k.box((.030, .046, .042), (0, q.x + nrm.x * .018, .24 + q.y + nrm.y * .018), T, (math.degrees(math.atan2(nrm.y, nrm.x)) + 24, 0, 0), .006, (.5, .45))


@part_of("weapon", True)
def hammer(k, p, ln, rx=0, ry=0, s=1.0):
    with k.at(p, rx, ry, 0, s):
        k.cyl(.024, .024, ln + .16, (0, 0, -.22), S, seg=16)
        for i in range(9):
            k.torus(.026, .010, (0, 0, -.12 + i * .026), "Leather", (6, 0, 0))
        k.lathe([(.010, -.06), (.036, -.03), (.040, .0), (.026, .02)], A, (0, 0, -.22), seg=18)
        for z in (.30, .52):
            k.lathe([(.026, -.02), (.038, 0), (.026, .02)], A, (0, 0, ln * z), seg=18)
        with k.at((0, 0, ln - .02)):
            k.box((.175, .30, .185), (0, 0, 0), S, bevel=.030)
            for sy in (1, -1):
                k.box((.215, .085, .225), (0, sy * .165, 0), M, bevel=.026)
                k.box((.150, .045, .160), (0, sy * .222, 0), A, bevel=.018, taper=.9)
            with k.cut():
                for sx in (1, -1):
                    for i in range(3):
                        k.box((.05, .022, .105), (sx * .092, (i - 1) * .062, 0), D, bevel=.004)
                    for i in range(2):
                        k.box((.05, .012, .27), (sx * .110, .142 + (i * -.284), 0), D, bevel=0)
            for sx in (1, -1):
                for i in range(3):
                    k.box((.010, .018, .098), (sx * .074, (i - 1) * .062, 0), G, bevel=0)
            k.lathe([(.055, 0), (.045, .03), (.018, .10), (.003, .15)], A, (0, 0, .088), seg=16)
            k.tube([(.09, -.10, -.09), (.12, -.05, -.17), (.05, 0, -.24)], .010, D, 8)


@part_of("weapon", True)
def flag(k, p, tall, wide=.52, drop=.62):
    """A banner on a pole with a crossbar, the pole through p."""
    x, y, z = p
    k.cyl(.020, .020, tall, (x, y, z), S, seg=14)
    for q in (.25, .5, .78):
        k.lathe([(.020, -.02), (.030, 0), (.020, .02)], A, (x, y, z + tall * q), seg=16)
    top = z + tall
    k.lathe([(.022, 0), (.038, .02), (.018, .05), (.030, .09), (.002, .20)], A, (x, y, top), seg=16)
    k.tube([(x - wide * .5, y - .01, top - .06), (x, y - .03, top - .05), (x + wide * .5, y - .01, top - .06)], .014, A, 10)
    for sx in (1, -1):
        k.ball(.024, (x + sx * wide * .52, y - .01, top - .06), A)


def banner_cloth(k, p, tall, wide=.52, drop=.62, bone="hand0", mat="Team", name="flag"):
    x, y, z = p
    top = z + tall - .07
    k.chain(name, [(x, y - .03, top - drop * t) for t in (0, .35, .7)], bone)
    rows = [[(x + u * wide * .46, y - .035 + .028 * math.sin(u * 5 + t * 3) * (.3 + t), top - drop * t * (1 - .16 * abs(u) ** .7 * (t > .9))) for u in (q / 10 - 1 for q in range(21))] for t in (i / 11 for i in range(12))]
    with k.kind("cloth", (x, y, top), True), k.on(name):
        k.drape(rows, mat, .024)
        for sx in (0, -1):
            k.drape([[(row[sx][0] + (d if sx == 0 else -d), row[sx][1] - .008, row[sx][2]) for d in (0, .022, .045)] for row in rows], A, .034)
        with k.at((x, y - .050, top - drop * .42)):
            cross(k, (0, 0, 0), .20) if mat == "Paper" else wings(k, (0, 0, 0), .34)


# --- What is carried on the back

@part_of("gear", True)
def reactor(k, b, s=1.0, pipes=2, vents=True):
    """The power plant of the suit: casing, two round exhausts, cooling fins."""
    with b.on_chest(), k.at((0, .245 * b.w, .02), s=s * b.w):
        k.box((.30, .17, .34), (0, 0, .02), S, bevel=.035, taper=(.9, .85))
        k.box((.20, .10, .24), (0, .080, .02), M, bevel=.026)
        vent(k, (0, .128, .02), .13, .15, (0, 0, 180), 5, S, G)
        for sx in (1, -1):
            k.tube([(sx * .10, .02, .13), (sx * .20, .05, .19), (sx * .255, .06, .20)], [.055, .055, .06], S, 18)
            with k.at((sx * .285, .065, .205), 0, 0, 0):
                k.ball(.098, (0, 0, 0), M)
                k.torus(.074, .014, (0, .066, .012), A, (80, 0, 0))
                with k.cut():
                    k.cyl(.058, .058, .10, (0, .14, .026), D, (80, 0, 0), 20)
                for i in range(3):
                    k.box((.110, .018, .012), (0, .068, -.018 + i * .028), S, (-10, 0, 0), .003)
                k.cyl(.050, .050, .010, (0, .052, .010), G, (80, 0, 0), 18)
            if pipes > (0 if sx > 0 else 1):
                k.tube([(sx * .095, .03, .16), (sx * .11, .07, .32), (sx * .13, .12, .46)], [.036, .036, .044], T, 16)
                k.cyl(.030, .030, .012, (sx * .131, .121, .462), D, (-20, 0, 0), 14)
            k.tube([(sx * .12, -.03, -.11), (sx * .19, -.05, -.17), (sx * .20, -.16, -.16)], .018, D, 10)
        for i in range(3):
            k.box((.24, .05, .012), (0, .075, -.135 - i * .024), T, bevel=.003)


@part_of("gear", True)
def medic_pack(k, b, s=1.0):
    with b.on_chest(), k.at((0, .29 * b.w, .02), s=s * b.w):
        k.box((.42, .22, .38), (0, 0, 0), "Paper", bevel=.050)
        k.box((.435, .235, .045), (0, 0, .09), "Leather", bevel=.012)
        for sx in (1, -1):
            k.box((.035, .245, .40), (sx * .13, 0, 0), "Leather", bevel=.010)
            k.box((.055, .02, .050), (sx * .13, .120, .02), A, bevel=.008)
            pouch(k, (sx * .235, .0, -.09), 1.5, 90 * sx)
        cross(k, (0, .122, -.045), .16)
        k.cyl(.070, .070, .46, (-.23, .01, .245), "Team", (0, 90, 0), 22, .012)
        for x in (-.13, .13):
            k.torus(.072, .012, (x, .01, .245), "Leather", (0, 90, 0))
        for i in range(3):
            k.cyl(.026, .026, .10, (.10 - i * .066, -.02, .19), "Glass" if i % 2 else G, seg=14)


@part_of("legs")
def coat(k, b, mat="Team", edge=A):
    """A scholar's long coat of heavy leather, open at the front."""
    w = b.w
    k.chain("coat", [b.hip + Vector((0, .05, .02)), b.hip - Vector((0, -.08, .26 * b.h))], "hips")
    n, m = 12, 72
    rows = []
    top, low = b.hip.z + .055 * b.h, b.z + .10
    for i in range(n):
        t = i / (n - 1)
        r = (.215 + .22 * t ** .9) * w
        row = []
        for j in range(m):
            a = math.radians(-24 + 228 * j / (m - 1))
            fold = 1 + (.015 + .085 * t) * math.cos(a * 9 + .7 * math.sin(a * 2)) + .03 * t * math.sin(a * 4)
            row.append((b.hip.x + math.cos(a) * r * fold * 1.02, b.hip.y + math.sin(a) * r * fold * .92, top + (low - top) * t + .02 * math.sin(a * 5) * t))
        rows.append(row)
    with k.kind("cloth", b.hip, True), k.on("coat"):
        k.drape(rows, mat, .026)
        k.drape([[(x * 1.012, b.hip.y + (y - b.hip.y) * 1.012, z + d) for x, y, z in rows[-1]] for d in (.075, .035, -.010)], edge, .036)
        for q in (0, -1):
            k.line([(row[q][0], row[q][1] - .008, row[q][2]) for row in rows], .016, edge)


@part_of("legs")
def gown(k, b, bright=False):
    """The queens' armoured gown: rings of plates over a skirt of mail."""
    z, w, y = b.z, b.w, b.hip.y
    top = b.hip.z + .05 * b.h
    k.bone("gown", (0, y, b.hip.z), "hips")
    k.acts["body"] = "gown"
    with k.on("gown"):
        with k.kind("legs", join=True), k.at((0, y, 0), s=(1, .94, 1)):
            k.lathe([(.425 * w, z + .015), (.40 * w, z + .10), (.355 * w, z + .30 * b.h), (.26 * w, z + .44 * b.h), (.17 * w, top)], S, seg=40)
            for i in range(20):
                a = math.tau * i / 20
                k.line([(math.cos(a) * r * w, math.sin(a) * r * w, z + q * b.h) for r, q in ((.432, .02), (.407, .09), (.362, .29), (.268, .43))], .009, T)
    tall = top - z
    skirt(k, z + .035, z + .42 * tall, .56 * w, .425 * w, 9, "Team", M, .90, 0, .034, -.014, y, A, "gown")
    skirt(k, z + .33 * tall, z + .72 * tall, .495 * w, .32 * w, 9, M, "Team", .92, 0, .034, -.014, y, A, "gown")
    skirt(k, z + .62 * tall, top + .01, .405 * w, .19 * w, 9, "Team", M, .94, 0, .034, -.012, y, A, "gown")
    if bright:
        with k.on("gown"):
            for i in range(9):
                a = math.tau * i / 9 - math.pi / 2
                k.box((.05, .03, .10), (math.cos(a) * .50 * w, y + math.sin(a) * .47 * w, z + .16), G, (0, 0, math.degrees(a) + 90), .01)


# --- One square

def deck(k, z, rad):
    """Tread plates and rubble on the ground of the plinth."""
    with k.kind("base", join=True):
        for i in range(-3, 4):
            for j in range(-3, 4):
                x, y = i * rad * .20 + (j % 2) * .02, j * rad * .20
                if math.hypot(x, y) < rad * .70:
                    k.box((rad * .13, .022, .016), (x, y, z), M, (0, 0, 45 if (i + j) % 2 else -45), .006)
        for i in range(8):
            a = math.tau * (i + .5) / 8
            k.cyl(.020, .016, .016, (math.cos(a) * rad * .745, math.sin(a) * rad * .745, z - .012), T, seg=6)
    rocks(k, [(rad * .60, rad * .30, z - .015, .11), (rad * .48, rad * .48, z - .015, .07), (-rad * .66, -rad * .05, z - .015, .08), (-rad * .46, rad * .52, z - .015, .12), (rad * .34, -rad * .60, z - .015, .055), (-rad * .24, -rad * .66, z - .015, .045)], "Stone")
    with k.kind("base", join=True):
        skull(k, (-rad * .56, -rad * .42, z + .040), .125, "Bone", (-16, 10, -24))


def foot_hero(k, base, role):
    rad = {"pawn": .64, "bishop": .68, "queen": .74, "king": .78}[base]
    z = plinth(k, rad)
    deck(k, z, rad)
    b = soldier(k, z, base, role, base != "queen", base not in ("queen", "bishop"), **({"step": .03, "crouch": .0, "lean": 6 if role == "fighter" else 3} if base == "queen" else {}))
    w = b.w
    if base == "queen":
        gown(k, b, role == "tanker")
        tabard(k, b, "Team", A, .10, .46)
    if base == "bishop":
        coat(k, b)
        with k.on("hips"), k.kind("gear", join=True):
            for i in range(3):  # rolled plans on the belt
                k.cyl(.034, .034, .30, b.hip + Vector((-.24 * w, .06 + i * .075, -.17 + (i % 2) * .04)), "Paper", (8, 10, 0), 16, .006)
                k.torus(.036, .007, b.hip + Vector((-.215 * w, .055 + i * .075, -.05 + (i % 2) * .04)), "Red", (8, 10, 0))
    if base == "king":
        cape(k, b, "Team", trim_mat=A, low=.03, clasp=A)
    {"supporter": supporter, "archer": archer, "fighter": fighter, "tanker": tanker}[role](k, b, base)
    pauldrons(k, b, (1.20 if role == "tanker" else 1.06) * (1.04 if base == "king" else 1), spikes=role == "fighter" and base in ("king", "pawn"))


@part_of("weapon")
def supporter(k, b, base):
    w = b.w
    r, l = b.hand(0, .16, -.36, -.22), b.hand(1, .06, -.42, -.24)
    k.acts.update(attack="thrust", skill="raise")
    arm(k, b, 0, r)
    if base == "bishop":  # Scholar of Medicine: a syringe as long as a spear
        arm(k, b, 1, l)
        with k.on("hand0"), k.kind("weapon", join=True), k.at(r):
            k.cyl(.022, .022, .70, (0, 0, -.66), T, seg=16)
            k.lathe([(.05, 0), (.062, .012), (.05, .03)], S, (0, 0, -.67), seg=18)
            for zz in (.02, .42):
                k.lathe([(.060, -.025), (.092, -.02), (.092, .02), (.060, .028)], A, (0, 0, zz), seg=28)
            for i in range(4):
                a = math.tau * (i + .5) / 4
                k.cyl(.009, .009, .42, (math.cos(a) * .082, math.sin(a) * .082, .02), T, seg=10)
            k.lathe([(.05, .44), (.034, .50), (.014, .54), (.009, .66), (.004, .86)], T, seg=16)
            k.cyl(.030, .030, .09, (.0, 0, .20), D, seg=16)
        with k.on("hand0"), k.kind("weapon", join=True), k.at(r):
            k.cyl(.066, .066, .36, (0, 0, .04), G, seg=26, bevel=.01)
        medic_pack(k, b, .86)
    elif base == "queen":  # Quartermaster General: a loading crane and crates
        arm2(k, b, 1, l)
        with b.on_chest(), k.at((0, .31 * w, -.02)):
            with k.kind("gear", join=True):
                crate(k, (0, .02, -.13), (.50, .24, .22), "Wood")
                crate(k, (-.11, .02, .095), (.26, .22, .20), "Paper")
                crate(k, (.145, .02, .080), (.18, .20, .16), "Wood", 8)
            with k.kind("gear", join=True):
                for t in range(6):
                    k.box((.06, .05, .13), (.10 + .012 * t, .10, .16 + t * .115), A, (0, 5, 0), .012)
                k.tube([(.17, .10, .80), (.18, -.02, .93), (.19, -.22, .98), (.20, -.46, .97)], [.045, .042, .036, .030], A, 16)
                k.cyl(.055, .055, .05, (.145, .10, .80), S, (0, 90, 0), 18, .008)
        tip = b.chest + Vector((.235, -.135, .945))
        k.bone("hook", tip, "chest")
        with k.on("hook"), k.kind("weapon", join=True):
            for i in range(6):
                k.torus(.016, .0055, tip - Vector((0, 0, .02 + i * .026)), T, (90, 90 * (i % 2), 0))
            crate(k, tip - Vector((0, 0, .25)), (.16, .16, .14), "Wood", 14)
        with k.on("hand1"), k.kind("weapon", join=True), k.at(l + Vector((.05, -.05, .08)), -28, 0, 8):  # the lists
            k.box((.24, .022, .30), (0, 0, 0), "Leather", bevel=.008)
            k.box((.21, .014, .27), (0, -.014, -.005), "Paper", bevel=.004)
            k.box((.08, .03, .03), (0, -.015, .14), A, bevel=.006)
            for i in range(6):
                k.box((.15 - .03 * (i % 3), .005, .007), (-.01, -.022, .08 - i * .034), D, bevel=0)
        k.acts.update(attack="shove")
    elif base == "king":  # Logistics Sovereign: a clockwork halo
        arm2(k, b, 1, l)
        with b.on_chest():
            k.bone("halo", (0, .27 * w, .34), "chest")
            k.acts.setdefault("spin", []).append(("halo", "y", 1))
            with k.on("halo"), k.kind("gear", join=True):
                k.gear(.42 * w, .045, (0, .27 * w, .34), A, teeth=16)
                with k.cut():
                    for i in range(8):
                        a = math.tau * i / 8
                        k.cyl(.070 * w, .070 * w, .2, (math.cos(a) * .235 * w, .27 * w + .1, .34 + math.sin(a) * .235 * w), D, (90, 0, 0), 18)
                k.torus(.33 * w, .014, (0, .235 * w, .34), G, (90, 0, 0))
                k.torus(.135 * w, .020, (0, .24 * w, .34), T, (90, 0, 0))
        with k.on("hand0"):
            flag(k, r - Vector((0, 0, .72)), 1.66)
        banner_cloth(k, r - Vector((0, 0, .72)), 1.66, mat="Paper")
        with k.on("hand1"), k.kind("weapon", join=True):
            crate(k, l + Vector((0, -.07, .13)), (.22, .18, .17), "Wood", -12)
    else:
        arm(k, b, 1, l)
        medic_pack(k, b)
        with k.on("hand0"):
            flag(k, r - Vector((0, 0, .62)), 1.46)
        banner_cloth(k, r - Vector((0, 0, .62)), 1.46, mat="Paper")


def crate(k, loc, size, mat="Wood", rz=0):
    """A box of planks with iron corners."""
    x, y, z = size
    with k.at(loc, 0, 0, rz):
        k.box((x, y, z), (0, 0, 0), mat, bevel=.010)
        for sz in (1, -1):
            k.box((x + .018, y + .018, z * .16), (0, 0, sz * z * .40), "Wood" if mat == "Wood" else "Leather", bevel=.006)
        for sx in (1, -1):
            for sy in (1, -1):
                k.box((.030, .030, z + .012), (sx * x * .48, sy * y * .48, 0), S, bevel=.006)
        if mat == "Paper":
            cross(k, (0, -y / 2 - .004, 0), min(x, z) * .52)
        with k.cut():
            for i in range(1, 4):
                k.box((x * .92, .012, .006), (0, -y / 2, (i / 4 - .5) * z * .66), D, bevel=0)


def arm2(k, b, i, hand):
    """The second arm, holding something flat from below."""
    return arm(k, b, i, hand, None, (1, 0, 0))


@part_of("weapon")
def archer(k, b, base):
    w = b.w
    k.acts.update(attack="shoot", skill="barrage")
    if base == "queen":  # Sky Marshal: jet wings and two pistols
        r, l = b.hand(0, .06, -.50, -.10), b.hand(1, .06, -.50, -.04)
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, None, (0, .2, 1))
            with k.on("hand%d" % i):
                rifle(k, p, .16, .82)
        for sx in (1, -1):
            with b.on_chest():
                root = (sx * .16 * w, .25 * w, .04)
                k.bone("wing%d" % (sx < 0), root, "chest")
                with k.on("wing%d" % (sx < 0)):
                    with k.kind("gear", join=True), k.at(root):
                        k.lathe([(.050, -.24), (.085, -.18), (.090, .05), (.074, .16), (.03, .22)], S, seg=26)
                        k.torus(.088, .012, (0, 0, -.06), A)
                        k.torus(.086, .012, (0, 0, .08), A)
                        with k.cut():
                            k.cyl(.056, .040, .10, (0, 0, -.28), D, seg=20)
                        k.cyl(.044, .044, .02, (0, 0, -.215), G, seg=18)
                    with k.kind("wing", root, True), k.at(root, 0, 0, sx * 16):
                        k.tube([(sx * .04, .03, .02), (sx * .28, .05, .20), (sx * .56, .08, .30)], [.034, .028, .016], A, 14)
                        for j in range(6):
                            t = j / 5
                            a, ln = math.radians(-58 + 60 * t), .30 + .17 * math.sin(t * 2.6)
                            at = Vector((sx * (.07 + .46 * t), .055 + .02 * t, .03 + .27 * t))
                            tip = at + Vector((sx * math.cos(a) * ln, .03, math.sin(a) * ln))
                            with k.along(at, tip) as q:
                                k.plate([(-.030, 0), (.030, 0), (.046, q * .5), (.036, q * .85), (0, q), (-.036, q * .85), (-.046, q * .5)], .026, "Team" if j % 2 else M, bevel=.006)
                                k.box((.012, .036, q * .8), (0, 0, q * .42), A, bevel=.004)
        k.acts.update(attack="dual", skill="hover", wings=2)
        return
    r, l = b.hand(0, -.13, -.30, -.17), b.hand(1, -.22, -.62, -.15)
    aim = l - r
    arm(k, b, 0, r, (.8, .5, -.5), (0, .25, 1))
    k.acts["grip"] = 1
    with k.on("hand0"):
        rifle(k, r, {"pawn": .42, "bishop": .40, "king": .38}[base], 1.05, -math.degrees(math.atan2(-aim.z, -aim.y)) * .6, math.degrees(math.atan2(aim.x, -aim.y)), base == "king")
    arm(k, b, 1, l + Vector((0, .01, .015)), (-.5, .2, -.9), (1, 0, .2))
    if base == "bishop":  # Scholar of Ballistics: a survey cannon on the shoulder
        with b.on_chest():
            k.bone("turret", (.24 * w, .10, .32), "chest")
            with k.on("turret"), k.kind("gear", join=True), k.at((.25 * w, .06, .36), rx=-4):
                k.lathe([(.055, -.16), (.075, -.10), (.055, -.05)], S, seg=20)
                k.box((.15, .22, .13), (0, .04, .03), M, bevel=.026)
                k.cyl(.052, .046, .40, (0, -.05, .03), T, (90, 0, 0), 24)
                for i in range(4):
                    k.torus(.052, .009, (0, -.14 - i * .05, .03), S, (90, 0, 0))
                k.lathe([(.05, 0), (.082, .02), (.086, .09), (.070, .10)], A, (0, -.38, .03), (90, 0, 0), 28)
                k.cyl(.062, .062, .012, (0, -.474, .03), G, (90, 0, 0), 24)
                k.cyl(.020, .020, .12, (.085, .06, .10), S, (90, 0, 0), 14)
                k.tube([(0, .14, .02), (-.03, .22, -.06), (-.10, .20, -.20)], .018, D, 10)
    elif base == "king":  # Artillery Sovereign: two mortars
        with b.on_chest():
            for sx in (1, -1):
                n = "tube%d" % (sx < 0)
                k.bone(n, (sx * .20 * w, .28 * w, .02), "chest")
                with k.on(n), k.kind("gear", join=True), k.at((sx * .20 * w, .28 * w, .0), 13, sx * 8, 0):
                    k.ball(.105, (0, 0, 0), S)
                    k.lathe([(.078, 0), (.088, .10), (.076, .14), (.072, .56), (.094, .58), (.098, .70), (.082, .72)], T, seg=30)
                    for q in (.20, .34, .48):
                        k.torus(.078, .013, (0, 0, q), A)
                    with k.cut():
                        k.cyl(.060, .060, .3, (0, 0, .56), D, seg=24)
                    k.cyl(.056, .056, .02, (0, 0, .60), G, seg=22)
                    wings(k, (0, -.085, .40), .15)
    else:
        reactor(k, b, .88, 1)
        with b.on_chest(), k.kind("gear", join=True):  # spare shells
            for i in range(5):
                with k.at((-.16 + i * .08, .355 * w, .20), -8):
                    k.lathe([(.024, 0), (.026, .02), (.026, .10), (.018, .135), (.004, .16)], A, seg=16)


@part_of("weapon")
def fighter(k, b, base):
    w = b.w
    r, l = b.hand(0, .20, -.26, .16), b.hand(1, .14, -.44, -.14)
    k.acts.update(attack="swing", skill="whirl")
    if base == "queen":  # War Marshal: two blades
        r, l = b.hand(0, .27, -.24, .08), b.hand(1, .27, -.24, .08)
        for i, sx in SIDES:
            p = (r, l)[i]
            arm(k, b, i, p, (sx, .3, -.6), (sx * .5, -.35, 1), True)
            with k.on("hand%d" % i):
                chainsword(k, p, .70, 24, sx * 30, 0, .95)
        cape(k, b, M, low=.10, flare=.44, trim_mat=A, clasp=A)
        k.acts.update(attack="cross")
        return
    arm(k, b, 0, r, (.9, .5, -.3), (.2, -.5, 1), True)
    arm(k, b, 1, l, None, None, True)
    if base == "bishop":  # Scholar of Warfare: sabre and battle orders
        with k.on("hand0"), k.kind("weapon", join=True), k.at(r, rx=26, ry=14):
            for i in range(6):
                k.torus(.024, .011, (0, 0, -.06 + i * .022), "Leather")
            k.cyl(.020, .020, .17, (0, 0, -.08), "Leather", seg=14)
            k.ball(.034, (0, 0, -.095), A)
            k.shell(.085, -80, 40, 200, 340, .014, A, (0, 0, .015), s=(.8, 1, 1.05))
            k.box((.075, .15, .022), (0, 0, .075), A, bevel=.008)
            k.drape([[(d, -.035 - .20 * t * t, .08 + .94 * t), (d * .3, .030 * (1 - t) ** .5 - .20 * t * t, .08 + .94 * t)] for t in (i / 14 for i in range(15)) for d in (.010,)], T, .020)
            k.drape([[(d * .7, -.048 - .20 * t * t, .08 + .94 * t), (d * .2, -.020 - .20 * t * t, .08 + .94 * t)] for t in (i / 14 for i in range(15)) for d in (.004,)], T, .010)
        with b.on_chest():
            with k.kind("gear", join=True):
                for sx in (1, -1):
                    k.tube([(sx * .13 * w, .24 * w, -.10), (sx * .17 * w, .27 * w, .40), (sx * .20 * w, .27 * w, .92)], .016, S, 10)
                    k.lathe([(.018, 0), (.030, .02), (.002, .10)], A, (sx * .20 * w, .27 * w, .92), seg=14)
                k.tube([(-.24 * w, .27 * w, .86), (0, .30 * w, .88), (.24 * w, .27 * w, .86)], .015, A, 10)
            k.chain("map", [(0, .28 * w, .85), (0, .28 * w, .55)], "chest")
            with k.on("map"), k.kind("cloth", (0, .28 * w, .85), True):
                k.drape([[(u * .21 * w, .275 * w + .018 * math.cos(u * 4 + t * 2), .86 - t * .60) for u in (q / 6 - 1 for q in range(13))] for t in (i / 9 for i in range(10))], "Paper", .022)
                for i in range(3):
                    k.box((.24 * w - i * .04, .02, .020), (0, .262 * w, .74 - i * .09), "Red", bevel=.004)
    elif base == "king":  # Conquering Sovereign: a hammer that levels gates
        with k.on("hand0"):
            hammer(k, r, 1.02, 30, 16, 1.18)
        k.acts.update(attack="smash", skill="slam")
    else:
        with k.on("hand0"):
            chainsword(k, r, .66, 30, 14)
        with b.on_chest(), k.kind("gear", join=True):  # stim canisters
            for sx in (1, -1):
                k.cyl(.034, .034, .13, (sx * .165 * w, -.175 * w, -.135), G, (4, sx * 6, 0), 16, .008)
                for q in (0, 1):
                    k.torus(.035, .009, (sx * (.165 * w + q * .013), -.175 * w, -.12 + q * .10), T, (4, sx * 6, 0))
    reactor(k, b, 1.06 if base != "king" else .92)


@part_of("weapon")
def tanker(k, b, base):
    w = b.w
    r, l = b.hand(0, .14, -.36, -.18), b.hand(1, -.02, -.44, -.22)
    k.acts.update(attack="smash", skill="shield")
    if base == "queen":  # Iron Matron: a gate of two shields
        for i, sx in SIDES:
            p = b.hand(i, .06, -.42, -.24)
            arm(k, b, i, p, None, None, True)
            with k.on("hand%d" % i):
                tower_shield(k, p + Vector((sx * .055, -.10, -.10)), .225 * w, .58 * w, (0, 0, sx * 17))
        k.acts.update(attack="bash")
        return
    arm(k, b, 0, r, None, (.1, -.2, 1), True)
    arm(k, b, 1, l, None, None, True)
    with k.on("hand1"):
        tower_shield(k, l + Vector((-.045, -.115, -.03)), .29 * w, .58 * w, (0, 0, -10))
    with k.on("hand0"):
        hammer(k, r, {"bishop": .52, "king": .66}.get(base, .54), 13, 8, .86 if base == "bishop" else 1)
    if base == "bishop":  # Scholar of Armour: test plates of every thickness
        with b.on_chest():
            for i in range(4):
                with k.kind("gear", join=True), k.at((0, (.25 + i * .070) * w, .02 + i * .025), -7):
                    sx, sz = .42 - i * .05, .48 - i * .07
                    k.box((sx, .026 + i * .006, sz), (0, 0, 0), (T, "Team", M, A)[i], bevel=.012)
                    for x in (-1, 1):
                        for q in (-1, 1):
                            k.cyl(.016, .013, .02, (x * sx * .40, .012 + i * .003, q * sz * .40), T, (-90, 0, 0), 6)
                    if i:
                        with k.cut():
                            k.ball(.030, (.05 * (-1) ** i, .02 + i * .003, .06), D, s=(1, .6, 1))
            k.tube([(0, .22 * w, -.04), (0, .56 * w, .04)], .030, S, 14)
    elif base == "king":  # Fortress Sovereign: battlements for shoulders
        for i, sx in SIDES:
            p = b.sh[i]
            with k.on("chest"), k.kind("shoulder", join=True), k.at((p.x + sx * .12, p.y, p.z + .175)):
                k.box((.30, .36, .10), (0, 0, 0), "Team", bevel=.018)
                k.box((.33, .39, .032), (0, 0, -.045), A, bevel=.010)
                for x in (-.115, .0, .115):
                    for y in (-.145, 0, .145):
                        if x or y:
                            k.box((.068, .072, .090), (x, y, .080), "Team", bevel=.012)
                with k.cut():
                    k.box((.17, .22, .10), (0, 0, .060), D, bevel=.01)
                    for y in (-.07, .07):
                        k.box((.40, .022, .055), (0, y, -.0), D, bevel=0)
        reactor(k, b, .86)
    else:
        reactor(k, b, .94, 0)


# --- Two squares long

LEGS4 = ((1, -1), (-1, -1), (1, 1), (-1, 1))  # (side, end): front pair first


@part_of("mount")
def steed(k, z, role):
    """Mechanical war horse, 3.3 long. Its back is at z + 1.12."""
    heavy = role == "tanker"
    k.bone("barrel", (0, .20, z + .92))
    k.acts["body"] = "rider"
    with k.on("barrel"), k.kind("mount", join=True):
        # Chest, belly and croup as overlapping plates
        k.tube([(0, 1.22, z + .98), (0, .86, z + 1.02), (0, .30, z + .93), (0, -.30, z + .96), (0, -.66, z + 1.02)], [.16, .30, .27, .31, .24], D, 30)
        for i in range(6):
            y = -.44 + i * .185
            with k.at((0, y, z + .95), rx=90, s=(1, 1.06, 1)):
                k.torus(.300 - .010 * (i % 2), .026, (0, 0, 0), S)
        with k.at((0, -.56, z + 1.0), rx=0):
            k.ball(.33, (0, 0, 0), M, s=(.96, .92, 1.02))
            k.box((.10, .10, .44), (0, -.27, -.02), "Team", (8, 0, 0), .03, .8)
        k.ball(.37, (0, .92, z + 1.00), M, s=(.94, 1.0, .92))
        for sx in (1, -1):
            k.shell(.36, -30, 40, -40 if sx > 0 else 140, 40 if sx > 0 else 220, .035, "Team", (0, .92, z + 1.0), s=(1.0, 1.02, .95))
            k.torus(.10, .014, (sx * .345, .94, z + 1.02), A, (0, 90, 0))
        k.box((.13, 1.30, .07), (0, .28, z + 1.24), S, bevel=.02)
        k.tube([(0, .9, z + .70), (0, .2, z + .63), (0, -.5, z + .68)], [.09, .10, .09], S, 20)
        for sx in (1, -1):
            k.tube([(sx * .16, .86, z + .72), (sx * .20, .2, z + .68), (sx * .17, -.46, z + .72)], .028, T, 12)
            for i in range(3):
                k.box((.02, .18, .11), (sx * .302, -.10 + i * .22, z + .94), D, bevel=.006)
    # Neck of overlapping rings, head with a chanfron
    pts = [(0, -.70, z + 1.10), (0, -.86, z + 1.32), (0, -.98, z + 1.54), (0, -1.10, z + 1.74)]
    k.chain("neck", pts[:3], "barrel")
    with k.on("neck"), k.kind("mount", join=True):
        k.tube(pts, [.20, .165, .135, .12], D, 24)
        for i in range(7):
            t = i / 6
            p = Vector(pts[0]).lerp(Vector(pts[3]), t) + Vector((0, .035 * math.sin(t * 3.14), 0))
            with k.along(p, p + Vector((0, -.45, .72))):
                k.lathe([(.232 - .095 * t, 0), (.242 - .098 * t, .045), (.205 - .090 * t, .105)], M if i % 2 else "Team", (0, 0, -.04), seg=30)
        for i in range(7):  # cooling blades for a mane
            t = i / 6
            p = Vector(pts[0]).lerp(Vector(pts[3]), t)
            with k.at(p + Vector((0, .185 - .06 * t, .10)), rx=-32 - 10 * t):
                k.plate([(-.09, -.02), (.05, -.04), (.13, .19), (.02, .14)], .022, A, r=(0, 0, 90), bevel=.004)
    k.bone("mhead", (0, -1.10, z + 1.74), "neck.2")
    with k.on("mhead"), k.kind("mount", join=True), k.at((0, -1.12, z + 1.76), rx=30):
        k.box((.21, .34, .25), (0, -.08, .0), M, bevel=.055, taper=(.9, .95))
        k.box((.165, .30, .165), (0, -.36, -.030), S, bevel=.045, taper=(.86, 1))
        k.plate([(-.085, -.34), (.085, -.34), (.115, -.05), (.10, .16), (0, .22), (-.10, .16), (-.115, -.05)], .040, "Team", (0, -.22, .125), (90, 0, 0), .010)
        k.box((.022, .46, .030), (0, -.24, .155), A, bevel=.006)
        k.lathe([(.040, 0), (.026, .06), (.003, .20)], A, (0, -.13, .14), (30, 0, 0), 14)
        for sx in (1, -1):
            k.lathe([(.034, 0), (.040, .04), (.022, .12), (.003, .19)], "Team", (sx * .070, .06, .115), (-14, sx * 14, 0), 14)
            k.box((.05, .10, .016), (sx * .100, -.115, .075), A, (10, 0, sx * -6), .004)
            k.cyl(.036, .036, .018, (sx * .100, -.050, -.03), A, (0, 90 * sx, 0), 18, .004)
            k.cyl(.016, .016, .03, (sx * .055, -.50, .020), D, (90, 0, 0), 12)
        with k.cut():
            for sx in (1, -1):
                k.box((.06, .085, .036), (sx * .115, -.115, .040), D, (8, 0, 0), .006)
        for sx in (1, -1):
            k.box((.012, .075, .028), (sx * .092, -.115, .040), G, (8, 0, 0), .004)
    k.bone("mjaw", (0, -1.20, z + 1.62), "mhead")
    with k.on("mjaw"), k.kind("mount", join=True), k.at((0, -1.12, z + 1.76), rx=30):
        k.box((.12, .34, .055), (0, -.30, -.150), M, (-5, 0, 0), .018)
        k.box((.09, .05, .04), (0, -.46, -.135), S, bevel=.010)
    # Legs: shoulder, piston, shin and iron hoof
    for i, (sx, end) in enumerate(LEGS4):
        y = -.56 if end < 0 else .96
        hip = Vector((sx * .25, y, z + .98))
        foot = Vector((sx * .30, y - .06 * end - (.17 if sx * end > 0 else -.10), z + .15))
        j = ik(hip, foot, .47, (0, end, 0))
        for n, p, q in (("q%d" % i, hip, "barrel"), ("q%db" % i, j, "q%d" % i), ("q%dc" % i, foot, "q%db" % i)):
            k.bone(n, p, q)
        with k.on("q%d" % i), k.kind("mount", join=True), k.along(hip, j) as ln:
            k.tube([(0, 0, 0), (0, 0, ln)], [.10, .062], D, 18)
            k.lathe([(.10, -.09), (.155, -.04), (.170, .06), (.145, .20), (.100, .32), (.088, .34)], M, seg=30)
            k.torus(.090, .013, (0, 0, .335), A)
            k.ball(.058, (sx * .10, 0, .02), A, s=(.6, 1, 1))
        with k.on("q%db" % i), k.kind("mount", join=True), k.along(j, foot) as ln:
            k.ball(.088, (0, 0, 0), S)
            k.cyl(.050, .050, .19, (-.095, 0, 0), A, (0, 90, 0), 20, .008)
            k.lathe([(.060, .05), (.074, .12), (.070, .26), (.052, ln - .07), (.066, ln - .02), (.060, ln)], M, seg=26)
            k.box((.055, .045, .24), (0, -.066, .20), "Team", bevel=.012, taper=.8)
            for s in (1, -1):
                k.cyl(.017, .017, ln * .82, (s * .062, .050, .03), T, seg=12)
                k.cyl(.027, .027, ln * .34, (s * .062, .050, .05), S, seg=14, bevel=.004)
        with k.on("q%dc" % i), k.kind("mount", join=True), k.at(foot):
            k.ball(.068, (0, 0, 0), S)
            k.lathe([(.125, -.15), (.128, -.11), (.090, -.03), (.066, .0)], D, (0, -.018, 0), seg=26)
            k.torus(.118, .013, (0, -.018, -.095), A)
    tail = [(0, 1.24, z + 1.04), (0, 1.44, z + 1.02), (.02, 1.56, z + .80), (.0, 1.58, z + .50)]
    k.chain("tail", tail, "barrel")
    with k.on("tail"), k.kind("mount", join=True):
        for dx, dy in ((0, 0), (.035, .02), (-.035, .02), (0, .05)):
            k.tube([Vector(p) + Vector((dx * (1 + i * .5), dy * (1 + i * .4), 0)) for i, p in enumerate(tail)] + [Vector((dx * 3, 1.56 + dy * 3, z + .30 + abs(dx)))], [.030, .028, .026, .024, .006], S if dx else A, 10)
        k.lathe([(.05, -.03), (.064, 0), (.05, .03)], A, tail[0], (80, 0, 0), 20)
    with k.on("barrel"):
        for sx in (1, -1):  # exhausts beside the croup
            with k.kind("mount", join=True):
                k.tube([(sx * .16, 1.02, z + 1.22), (sx * .21, 1.26, z + 1.40), (sx * .23, 1.44, z + 1.48)], [.045, .047, .058], T, 18)
                k.lathe([(.060, -.02), (.066, 0), (.060, .02)], A, (sx * .225, 1.40, z + 1.462), (-66, 0, 0), 20)
                k.cyl(.036, .036, .014, (sx * .232, 1.448, z + 1.484), G, (-66, 0, 0), 16)
    if heavy:
        with k.on("barrel"):
            for sx in (1, -1):  # bard of plates on the flanks
                for r2, (zz, wide) in enumerate(((1.06, .92), (.86, 1.02), (.66, 1.10))):
                    with k.kind("mount", join=True):
                        rows = [[(sx * (.335 + .045 * r2 + .03 * t + .02 * math.cos(c * 1.4)), .20 + (c / 6 - .5) * wide * 1.35, z + zz - .25 * t - .02 * abs(c - 3) * t) for c in range(7)] for t in (0, .33, .66, 1)]
                        k.drape(rows, "Team" if r2 % 2 == 0 else M, .035)
                        k.line([(p[0] + sx * .012, p[1], p[2] + .010) for p in rows[-1]], .019, A)
            with k.kind("mount", join=True):
                k.shell(.36, -48, 34, -150, -30, .04, "Team", (0, -.56, z + 1.0))
                wings(k, (0, -.945, z + 1.02), .34)
    return z + 1.24


def rider(k, z, role):
    """Rider from the hips up, legs around the saddle at z."""
    w, h = .92, 1.02
    b = Body(k, z - .53 * h + .08, w, h, lean={"supporter": 2, "archer": 8, "fighter": 15, "tanker": 7}[role], twist=POSE[role]["twist"] * .7, root="barrel", raised=Vector((0, .10, 0)))
    k.acts["body"] = "rider"
    with k.on("barrel"), k.kind("legs", join=True):
        k.box((.44, .66, .09), (0, b.hip.y + .06, z - .015), "Leather", bevel=.035)
        k.box((.36, .09, .22), (0, b.hip.y + .34, z + .10), "Leather", (-14, 0, 0), .035)
        k.box((.24, .08, .13), (0, b.hip.y - .24, z + .07), "Leather", (16, 0, 0), .030)
        for sx in (1, -1):
            k.box((.05, .10, .30), (sx * .30, b.hip.y - .04, z - .20), "Leather", bevel=.010)
    for i, sx in SIDES:
        foot = Vector((sx * .43, b.hip.y - .24, z - .50))
        j = ik(b.hips[i], foot, .32, (sx * .6, -1, .2))
        k.bone("leg%d" % i, b.hips[i], "hips")
        k.bone("shin%d" % i, j, "leg%d" % i)
        k.bone("foot%d" % i, foot, "shin%d" % i)
        with k.on("leg%d" % i), k.kind("legs", join=True):
            k.tube([b.hips[i], j], [.092, .070], D, 18)
            with k.along(b.hips[i], j) as ln:
                k.lathe([(.088, .10), (.110, .15), (.108, ln * .72), (.092, ln * .84)], M, seg=26)
                k.torus(.096, .010, (0, 0, ln * .83), A)
        with k.on("shin%d" % i), k.kind("legs", join=True), k.along(j, foot) as ln:
            k.ball(.088, (0, -.02, 0), "Team", s=(1, .95, 1.1))
            k.lathe([(.06, .03), (.094, .10), (.098, ln * .62), (.112, ln * .92), (.104, ln * .98)], M, seg=28)
            k.torus(.110, .011, (0, 0, ln * .92), A)
        with k.on("foot%d" % i), k.kind("legs", join=True), k.at(foot):
            k.box((.135, .27, .085), (0, -.055, -.015), S, bevel=.030, taper=(.86, .86))
            k.box((.145, .28, .025), (0, -.055, -.065), D, bevel=.008)
            k.torus(.10, .012, (0, -.03, .0), T, (90, 0, 0), arc=180, start=180)
    torso(k, b, False)
    with b.on_head():
        helmet(k, "knight", role)
    return b


@part_of("weapon")
def knight(k, role):
    z = big_plinth(k, 1, 2)
    k.voxel, k.budget = .009, 36000
    ground(k, z, .72, 1.72)
    b = rider(k, steed(k, z, role), role)
    k.acts.update({"supporter": dict(attack="thrust", skill="raise"), "archer": dict(attack="shoot", skill="barrage", grip=1), "fighter": dict(attack="joust", skill="whirl"), "tanker": dict(attack="smash", skill="shield")}[role])
    top = z + 1.24
    if role == "supporter":  # Scout Engineer: dish, tool bags, survey flag
        r, l = b.hand(0, .14, -.32, -.18), b.hand(1, .02, -.42, -.22)
        arm(k, b, 0, r)
        arm(k, b, 1, l)
        with k.on("hand0"):
            flag(k, r - Vector((0, 0, .46)), 1.34)
        banner_cloth(k, r - Vector((0, 0, .46)), 1.34, mat="Paper")
        with k.on("barrel"):
            for sx in (1, -1):
                with k.kind("gear", join=True), k.at((sx * .43, .86, z + 1.00), 0, sx * -6, 0):
                    k.box((.20, .48, .36), (0, 0, 0), "Paper", bevel=.045)
                    k.box((.225, .50, .10), (0, 0, .145), "Leather", bevel=.022)
                    for y in (-.13, .13):
                        k.box((.23, .040, .37), (0, y, 0), "Leather", bevel=.010)
                        k.box((.024, .055, .050), (sx * .112, y, .07), A, bevel=.008)
                    cross(k, (sx * .108, 0, -.03), .17, (0, 0, 90))
                    k.cyl(.045, .045, .46, (0, -.23, .235), "Team", (-90, 0, 0), 18, .008)
            k.bone("halo", (0, 1.02, z + 1.62), "barrel")
            k.acts.setdefault("spin", []).append(("halo", "z", .5))
            with k.kind("gear", join=True):
                k.cyl(.030, .036, .50, (0, 1.02, z + 1.18), S, seg=16)
                k.lathe([(.05, 0), (.062, .02), (.04, .05)], A, (0, 1.02, z + 1.26), seg=18)
            with k.on("halo"), k.kind("gear", join=True), k.at((0, 1.02, z + 1.66), 58, 0, 0):
                k.lathe([(.035, -.02), (.16, .035), (.265, .120), (.275, .135), (.245, .128), (.13, .066), (.03, .040)], T, seg=36)
                k.torus(.268, .013, (0, 0, .128), A)
                for q in range(3):
                    a = math.tau * q / 3
                    k.tube([(math.cos(a) * .20, math.sin(a) * .20, .10), (0, 0, .24)], .0095, S, 8)
                k.ball(.032, (0, 0, .24), G)
                k.box((.10, .10, .08), (0, 0, -.05), S, bevel=.016)
    elif role == "archer":  # Outrider Gunner: rifle in hand, gatling at the saddle
        r, l = b.hand(0, -.12, -.32, -.14), b.hand(1, -.22, -.60, -.12)
        aim = l - r
        arm(k, b, 0, r, (.8, .5, -.5), (0, .25, 1))
        arm(k, b, 1, l + Vector((0, .01, .015)), (-.5, .2, -.9), (1, 0, .2))
        with k.on("hand0"):
            rifle(k, r, .52, 1.05, -math.degrees(math.atan2(-aim.z, -aim.y)) * .6, math.degrees(math.atan2(aim.x, -aim.y)))
        k.bone("gat", (.50, -.10, z + 1.04), "barrel")
        k.acts.setdefault("spin", []).append(("gat", "y", 2))
        with k.on("barrel"), k.kind("gear", join=True), k.at((.50, -.10, z + 1.04)):
            k.lathe([(.10, -.40), (.125, -.36), (.125, -.10), (.105, -.06)], S, (0, 0, 0), (90, 0, 0), 28)
            k.box((.12, .20, .10), (-.10, .24, 0), M, bevel=.02)
            k.tube([(0, .30, .10), (-.02, .42, .20), (-.12, .58, .18), (-.3, .62, .12)], .042, A, 12)
        with k.on("gat"), k.kind("gear", join=True), k.at((.50, -.10, z + 1.04)):
            for i in range(6):
                a = math.tau * i / 6
                k.cyl(.023, .023, .62, (math.cos(a) * .062, .10, math.sin(a) * .062), T, (90, 0, 0), 14)
            for y in (-.20, -.46):
                k.lathe([(.05, -.02), (.094, -.018), (.094, .018), (.05, .02)], A, (0, y, 0), (90, 0, 0), 26)
            k.cyl(.020, .020, .60, (0, .10, 0), D, (90, 0, 0), 12)
        with k.on("barrel"), k.kind("gear", join=True):
            k.box((.25, .34, .28), (-.42, .34, z + .98), S, (0, 6, 0), .030)
            k.box((.27, .36, .05), (-.42, .34, z + 1.12), A, (0, 6, 0), .014)
            wings(k, (-.555, .34, z + .98), .26, A, (0, 0, -90))
            k.cyl(.10, .10, .52, (-.26, 1.00, z + 1.40), "Leather", (0, 90, 0), 26, .018)
            for x in (-.14, .14):
                k.torus(.102, .013, (x, 1.0, z + 1.40), A, (0, 90, 0))
    elif role == "fighter":  # Hussar Walker: the winged hussar
        r, l = b.hand(0, .16, -.30, .02), b.hand(1, .08, -.42, -.20)
        aim = (.0, -.93, .36)
        arm(k, b, 0, r, None, aim, True)
        arm(k, b, 1, l)
        with k.on("hand0"), k.kind("weapon", join=True), k.along(r, r + Vector(aim)):
            k.lathe([(.028, -.70), (.044, -.66), (.040, -.30), (.030, -.10), (.030, .06)], "Leather", seg=20)
            k.lathe([(.030, .06), (.070, .09), (.155, .17), (.165, .19), (.150, .20), (.050, .16)], S, seg=36)
            k.torus(.160, .013, (0, 0, .188), A)
            k.lathe([(.046, .12), (.052, .30), (.040, .90), (.024, 1.30)], "Team", seg=20)
            for i in range(10):
                k.torus(.053 - i * .0022, .009, (0, 0, .28 + i * .10), A, (18, 0, 0))
            k.lathe([(.024, 1.28), (.046, 1.32), (.030, 1.37), (.016, 1.52), (.002, 1.68)], T, seg=16)
        k.chain("flag", [r + Vector(aim) * 1.18, r + Vector(aim) * 1.10 + Vector((0, .15, .0)), r + Vector(aim) * 1.0 + Vector((0, .32, -.02))], "hand0")
        tip = r + Vector(aim) * 1.18
        with k.on("flag"), k.kind("cloth", tip, True):  # pennant
            k.drape([[(tip.x + .02 * math.sin(t * 7), tip.y + .02 + .46 * t, tip.z + .04 + u * (.10 - .075 * t) - .06 * t) for u in (-1, -.5, 0, .5, 1)] for t in (i / 10 for i in range(11))], "Red", .024)
        for sx in (1, -1):  # the wings of the hussars
            i = int(sx < 0)
            with b.on_chest():
                root = (sx * .15, .21, -.08)
                k.bone("wing%d" % i, root, "chest")
                path = [Vector(p) for p in ((sx * .15, .21, -.10), (sx * .26, .36, .30), (sx * .31, .40, .74), (sx * .27, .24, 1.10), (sx * .20, -.02, 1.26))]
                with k.on("wing%d" % i), k.kind("wing", root, True):
                    k.tube(path, [.032, .030, .027, .023, .014], A, 14)
                    pts, _ = curve(path, [1] * 5, 5)
                    for q in range(3, len(pts) - 1, 2):
                        d = (pts[q + 1] - pts[q - 1]).normalized()
                        out = Vector((0, d.z, -d.y)) * 1.0 + Vector((sx * .10, 0, 0)) + d * .55
                        ln = .24 + .07 * math.sin(q / len(pts) * 3.14)
                        with k.along(pts[q], pts[q] + out.normalized(), (sx, 0, 0)):
                            k.plate([(-.012, 0), (.012, 0), (.040, ln * .35), (.044, ln * .72), (.008, ln), (-.030, ln * .86), (-.040, ln * .35)], .024, "Team" if q % 4 == 1 else "Paper", bevel=.005)
                            k.box((.010, .032, ln * .9), (0, 0, ln * .46), A, bevel=.003)
        k.acts["wings"] = 1
        reactor(k, b, .62, 0)
    else:  # Iron Cavalier: barded from head to tail
        r, l = b.hand(0, .14, -.34, -.10), b.hand(1, .04, -.38, -.20)
        arm(k, b, 0, r, None, (.2, -.3, 1), True)
        arm(k, b, 1, l, None, None, True)
        with k.on("hand0"):
            hammer(k, r, .74, 18, 14)
        with k.on("hand1"):
            tower_shield(k, l + Vector((-.13, -.06, -.06)), .26, .48, (0, 0, -30))
        reactor(k, b, .84, 1)
    pauldrons(k, b, 1.18 if role == "tanker" else 1.04)


def ground(k, z, x, y):
    """Tread plate and rubble for the long and the big plinths."""
    dice = random.Random(int(x * 100 + y * 10))
    with k.kind("base", join=True):
        for i in range(-5, 6):
            for j in range(-9, 10):
                px, py = i * .17, j * .17
                if abs(px) < x - .10 and abs(py) < y - .10 and (abs(px) < x - .3 or abs(py) < y - .3):
                    k.box((.10, .020, .016), (px, py, z), M, (0, 0, 45 if (i + j) % 2 else -45), .006)
    rocks(k, [(sx * (x - .14) * dice.uniform(.8, 1), y * dice.uniform(-.85, .85), z - .02, dice.uniform(.05, .15)) for sx in (1, -1) for _ in range(6)], "Stone")


# --- The fortresses

@part_of("head", True)
def battlement(k, x, y, z, hx, hy, n=(3, 3), s=.20, mat="Team"):
    """Crenellated rim around a rectangle: the sign of the rook. z is the walkway."""
    k.box((hx * 2 + s * 1.25, hy * 2 + s * 1.25, s * .42), (x, y, z - s * .55), mat, bevel=s * .10)
    k.box((hx * 2 + s * 1.45, hy * 2 + s * 1.45, s * .18), (x, y, z - s * .74), A, bevel=s * .05)
    for i in range(n[0]):
        for j in range(n[1]):
            if i in (0, n[0] - 1) or j in (0, n[1] - 1):
                px, py = x + hx * (2 * i / (n[0] - 1) - 1), y + hy * (2 * j / (n[1] - 1) - 1)
                k.box((s * .82, s * .82, s * 1.0), (px, py, z + s * .08), mat, bevel=s * .12)
                k.box((s * .60, s * .60, s * .14), (px, py, z + s * .62), S, bevel=s * .04)
    with k.cut():
        k.box((hx * 2 - s * .5, hy * 2 - s * .5, s * .5), (x, y, z - s * .22), D, bevel=.01)


@part_of("torso")
def hauler(k):
    """Supply Hauler: a six-wheeled truck with a keep for a cabin."""
    z = big_plinth(k, 1, 2)
    k.voxel, k.budget = .010, 32000
    ground(k, z, .72, 1.72)
    k.welds = True
    k.acts.update(body="vehicle", attack="ram", skill="unload")
    k.bone("hull", (0, 0, z + .46))
    for y in (-1.10, .28, 1.06):
        for sx in (1, -1):
            wheel(k, (sx * .55, y, z + .30), .30, .20, D, M, A)
    with k.on("hull"):
        with k.kind("torso", join=True):
            k.box((.34, 3.0, .16), (0, .02, z + .42), S, bevel=.03)
            for y in (-1.10, .28, 1.06):
                k.cyl(.055, .055, .96, (-.48, y, z + .30), T, (0, 90, 0), 18)
                k.box((.20, .24, .16), (0, y, z + .33), S, bevel=.03)
            k.box((.86, 1.02, .86), (0, -1.04, z + .92), "Team", taper=(.90, .86), bevel=.055)  # cabin
            k.box((.88, .46, .34), (0, -1.40, z + .62), M, bevel=.045)
            for sx in (1, -1):  # mudguards
                k.tube([(sx * .55, -1.46, z + .46), (sx * .55, -1.34, z + .66), (sx * .55, -1.10, z + .70), (sx * .55, -.86, z + .66), (sx * .55, -.74, z + .46)], .045, M, 14)
                k.box((.20, .62, .040), (sx * .55, -1.10, z + .70), M, bevel=.012)
                k.box((.20, 1.24, .035), (sx * .55, .67, z + .68), M, bevel=.012)
                k.lathe([(.085, 0), (.10, .02), (.10, .07), (.080, .08)], A, (sx * .29, -1.62, z + .68), (90, 0, 0), 26)
                k.cyl(.075, .075, .015, (sx * .29, -1.692, z + .68), G, (90, 0, 0), 22)
                k.box((.028, .30, .40), (sx * .425, -1.02, z + .74), M, bevel=.010)
                k.torus(.05, .010, (sx * .445, -.96, z + .80), T, (0, 90, 0), arc=180)
                wings(k, (sx * .425, -1.02, z + .78), .26, A, (0, 0, sx * 90))
            with k.cut():
                k.box((.60, .20, .20), (0, -1.52, z + 1.10), D, (5, 0, 0), .02)
                for sx in (1, -1):
                    k.box((.20, .32, .20), (sx * .44, -1.06, z + 1.12), D, bevel=.02)
            k.box((.57, .02, .17), (0, -1.452, z + 1.10), G, (5, 0, 0), .006)
            for sx in (1, -1):
                k.box((.02, .29, .17), (sx * .366, -1.06, z + 1.12), G, bevel=.006)
            vent(k, (0, -1.635, z + .64), .30, .22, n=5, mat=T)
            k.box((.98, .10, .14), (0, -1.66, z + .40), S, bevel=.025)  # bumper
            for x in (-.36, -.12, .12, .36):
                k.lathe([(.045, 0), (.036, .06), (.004, .15)], T, (x, -1.70, z + .40), (90, 0, 0), 14)
            k.box((.94, 1.06, .07), (0, -1.04, z + 1.36), M, bevel=.022)
        battlement(k, 0, -1.04, z + 1.54, .36, .40, (3, 3), .19)
        for sx in (1, -1):
            with k.kind("gear", join=True):
                k.lathe([(.050, 0), (.056, .03), (.050, .06), (.050, .74), (.062, .76), (.066, .90), (.052, .92)], T, (sx * .40, -.44, z + .62), seg=24)
                for q in (.2, .4, .6):
                    k.torus(.053, .010, (sx * .40, -.44, z + .62 + q), A)
                k.cyl(.040, .040, .012, (sx * .40, -.44, z + 1.535), D, seg=20)
        with k.kind("body", join=True):  # flat bed
            for i in range(9):
                k.box((.98, .185, .055), (0, -.24 + i * .205, z + .66), "Wood", bevel=.010)
            for sx in (1, -1):
                for i in range(2):
                    k.box((.040, 1.84, .085), (sx * .49, .58, z + .77 + i * .14), "Wood", bevel=.010)
                for i in range(4):
                    k.box((.055, .055, .36), (sx * .515, -.26 + i * .56, z + .80), S, bevel=.010)
        for x, y, zz, size, mat in ((-.22, -.04, .90, (.44, .42, .42), "Paper"), (.24, .0, .86, (.36, .38, .34), "Wood"), (-.20, .46, .90, (.44, .44, .42), "Wood"), (.24, .44, .88, (.40, .40, .38), "Paper"), (-.02, .20, 1.24, (.36, .36, .30), "Wood")):
            with k.kind("gear", join=True):
                crate(k, (x, y, z + zz), size, mat, x * 24)
        with k.kind("gear", join=True):
            for i, (x, y) in enumerate(((-.26, 1.04), (.02, 1.10), (.28, 1.02))):
                k.lathe([(.115, 0), (.125, .02), (.125, .16), (.132, .18), (.125, .20), (.125, .34), (.115, .36)], ("Red", M, "Team")[i], (x, y, z + .69), seg=26)
                k.cyl(.028, .028, .02, (x + .05, y, z + 1.045), A, seg=12)
        k.bone("crane", (.30, 1.42, z + .80), "hull")
        with k.on("crane"), k.kind("weapon", join=True):
            k.lathe([(.12, -.10), (.13, -.06), (.10, .02)], S, (.30, 1.42, z + .80), seg=24)
            for i in range(6):
                k.box((.10, .10, .15), (.30 - .006 * i, 1.42 + .008 * i, z + .90 + i * .135), A if i % 2 else S, bevel=.018)
            k.tube([(.27, 1.46, z + 1.66), (.18, 1.18, z + 1.92), (.02, .62, z + 2.02)], [.070, .062, .040], A, 18)
            k.tube([(.28, 1.40, z + 1.40), (.17, 1.06, z + 1.80)], .030, T, 12)
        k.bone("hook", (.02, .62, z + 1.98), "crane")
        with k.on("hook"), k.kind("weapon", join=True):
            k.cyl(.050, .050, .05, (-.005, .62, z + 1.98), S, (0, 90, 0), 18)
            for i in range(4):
                k.torus(.024, .008, (.02, .62, z + 1.93 - i * .036), T, (90, 90 * (i % 2), 0))
            k.box((.05, .05, .06), (.02, .62, z + 1.78), A, bevel=.012)
            k.torus(.045, .014, (.02, .62, z + 1.71), T, (90, 0, 0), arc=270, start=-160)


@part_of("torso")
def cannon(k):
    """Siege Cannon: a great barrel on a fortified carriage."""
    z = big_plinth(k, 1, 2)
    k.voxel, k.budget = .010, 32000
    ground(k, z, .72, 1.72)
    k.welds = True
    k.acts.update(body="vehicle", attack="cannon", skill="salvo")
    k.bone("hull", (0, 0, z + .50))
    for sx in (1, -1):
        wheel(k, (sx * .62, -.30, z + .53), .52, .15, S, M, G, lugs=20)
    with k.on("hull"):
        with k.kind("torso", join=True):
            for sx in (1, -1):
                k.tube([(sx * .28, -.34, z + .66), (sx * .32, .50, z + .48), (sx * .40, 1.54, z + .12)], [.115, .105, .085], M, 8)
                for q in (.2, .5, .8):
                    p = Vector((sx * .29, -.2, z + .62)).lerp(Vector((sx * .39, 1.5, z + .14)), q)
                    k.box((.25, .10, .24), p, A, (-14, 0, sx * -3), .02)
                k.box((.26, .10, .32), (sx * .42, 1.60, z + .15), T, (20, 0, 0), .02, (.8, .7))
            k.cyl(.085, .085, 1.20, (-.60, -.30, z + .53), T, (0, 90, 0), 26)
            k.box((.62, .86, .40), (0, -.12, z + .62), M, bevel=.055)
            for sx in (1, -1):  # trunnion cheeks
                k.plate([(-.36, 0), (.36, 0), (.18, .42), (-.12, .42)], .10, M, (sx * .30, -.04, z + .78), (0, 0, 90), .02)
                k.cyl(.10, .10, .05, (sx * .335, .0, z + 1.08), A, (0, 90 * sx, 0), 24, .010)
                for i in range(4):
                    a = math.tau * (i + .5) / 4
                    k.cyl(.018, .015, .03, (sx * .37, math.cos(a) * .065, z + 1.08 + math.sin(a) * .065), T, (0, 90 * sx, 0), 6)
        with k.kind("torso", join=True):  # gun shield
            for sx in (1, -1):
                k.box((.40, .055, .74), (sx * .36, -.66, z + .98), "Team", (-14, 0, sx * -10), .016, (.84, 1))
                k.box((.42, .070, .05), (sx * .36, -.565, z + 1.33), A, (-14, 0, sx * -10), .012)
                wings(k, (sx * .37, -.705, z + 1.0), .26, A, (-14, 0, sx * -10))
        with k.kind("body", join=True):  # the gunner's keep
            k.box((.66, .60, .66), (0, 1.08, z + .68), "Team", taper=.92, bevel=.040)
            with k.cut():
                k.box((.40, .20, .085), (0, .80, z + .84), D, bevel=.012)
                k.box((.20, .10, .34), (0, 1.38, z + .58), D, bevel=.02)
            k.box((.38, .015, .065), (0, .865, z + .84), G, bevel=0)
            for sx in (1, -1):
                k.box((.10, .64, .52), (sx * .34, 1.08, z + .60), M, bevel=.024)
        battlement(k, 0, 1.08, z + 1.16, .27, .24, (3, 3), .155)
        for i in range(4):  # shells ready
            with k.kind("gear", join=True), k.at((-.52, .36 + i * .16, z + .02)):
                k.lathe([(.062, 0), (.066, .02), (.066, .22), (.058, .25), (.040, .33), (.006, .39)], A, seg=22)
                k.torus(.067, .008, (0, 0, .20), "Red")
        k.bone("gun", (0, 0, z + 1.08), "hull")
        k.bone("bore", (0, -.2, z + 1.10), "gun")
        with k.on("gun"), k.kind("weapon", join=True), k.at((0, .0, z + 1.08), rx=-18):
            k.box((.30, .92, .16), (0, .10, -.21), S, bevel=.03)
            for sx in (1, -1):
                k.cyl(.052, .052, .74, (sx * .185, .34, -.13), S, (90, 0, 0), 20, .008)
                k.cyl(.034, .034, .34, (sx * .185, -.38, -.13), T, (90, 0, 0), 16)
        with k.on("bore"), k.kind("weapon", join=True), k.at((0, .0, z + 1.08), rx=-18):
            k.lathe([(.16, -.70), (.235, -.66), (.255, -.52), (.255, -.12), (.215, .02), (.200, .34), (.168, .40), (.152, 1.30), (.190, 1.34), (.200, 1.42), (.200, 1.62), (.165, 1.66)], T, (0, 0, 0), (90, 0, 0), 44)
            for y, r in ((.40, .265), (.16, .262), (-.10, .225), (-.32, .208), (-.72, .170), (-1.06, .164)):
                k.torus(r, .026, (0, y, 0), A, (90, 0, 0))
            with k.cut():
                k.cyl(.115, .115, .5, (0, -1.30, 0), D, (90, 0, 0), 30)
                for sx in (1, -1):
                    k.box((.12, .13, .10), (sx * .20, -1.52, 0), D, bevel=.02)
            k.cyl(.108, .108, .02, (0, -1.36, 0), G, (90, 0, 0), 26)
            k.box((.24, .20, .26), (0, .66, 0), S, bevel=.035)
            k.tube([(.10, .72, .0), (.20, .80, .02), (.28, .80, .08)], .026, A, 12)
            k.ball(.040, (.29, .80, .09), A)
            wings(k, (0, -.10, .235), .36, A, (-90, 0, 0))


# --- Four squares

@part_of("torso")
def breacher(k):
    """Breacher Tank: drills, dozer blade and a fighting tower."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0135, 48000
    ground(k, z, 1.72, 1.72)
    k.welds = True
    k.acts.update(body="vehicle", attack="drill", skill="slamdown")
    k.bone("hull", (0, 0, z + .60))
    tracks(k, "hull", z, 1.16, 1.50, .37, .52)
    with k.on("hull"):
        with k.kind("torso", join=True):
            k.box((1.76, 2.56, .54), (0, .06, z + .72), M, taper=(.92, .90), bevel=.07)
            k.box((1.34, .50, .34), (0, -1.20, z + .82), M, (34, 0, 0), .04)
            for sx in (1, -1):
                k.lathe([(.10, 0), (.125, .03), (.125, .09), (.10, .11)], A, (sx * .50, -1.36, z + .98), (68, 0, 0), 26)
                k.cyl(.095, .095, .02, (sx * .50, -1.455, z + 1.016), G, (68, 0, 0), 24)
            k.lathe([(.86, z + .96), (.90, z + 1.02), (.86, z + 1.09), (.70, z + 1.16)], S, seg=48)
            for i in range(16):
                a = math.tau * i / 16
                k.cyl(.028, .024, .03, (math.cos(a) * .80, math.sin(a) * .80, z + 1.09), T, seg=6)
        with k.kind("gear", join=True):
            k.box((1.24, .54, .34), (0, 1.16, z + 1.04), S, bevel=.05)
            vent(k, (0, 1.445, z + 1.04), .90, .22, (0, 0, 180), 5, M, G)
            for sx in (1, -1):
                k.tube([(sx * .42, 1.02, z + 1.10), (sx * .47, 1.22, z + 1.56), (sx * .50, 1.34, z + 1.96)], [.095, .092, .11], T, 26)
                for q in (.3, .6, .9):
                    k.torus(.108, .020, (sx * (.43 + .07 * q), 1.05 + .26 * q, z + 1.16 + .74 * q), A, (-22, 0, 0))
                k.cyl(.080, .080, .02, (sx * .502, 1.348, z + 1.97), D, (-16, 0, 0), 22)
    k.bone("blade", (0, -1.10, z + .55), "hull")
    with k.on("blade"), k.kind("shoulder", join=True):
        rows = [[(x * 1.44, -1.66 + .16 * (t - .45) ** 2 * 4 + .06 * x * x, z + .05 + .66 * t) for x in (i / 8 - 1 for i in range(17))] for t in (1, .8, .6, .4, .2, 0)]
        k.drape(rows, "Team", .075)
        k.line(rows[0], .042, A)
        k.box((2.86, .10, .11), (0, -1.56, z + .10), T, (18, 0, 0), .02)
        for i in range(9):
            k.box((.13, .24, .09), (-1.28 + i * .32, -1.68, z + .08), T, (14, 0, 0), .025, (.6, .5))
        wings(k, (0, -1.72, z + .42), .80)
        for sx in (1, -1):
            for x in (.45, 1.0):
                k.box((.09, .09, .60), (sx * x, -1.70 + .03 * x, z + .40), M, bevel=.02)
            k.tube([(sx * .72, -1.52, z + .36), (sx * .72, -1.10, z + .56)], .075, S, 18)
            k.tube([(sx * .56, -1.52, z + .52), (sx * .56, -1.05, z + .70)], .042, T, 16)
    k.bone("tower", (0, .16, z + 1.14), "hull")
    with k.on("tower"):
        with k.kind("head", join=True):
            k.box((1.20, 1.22, .92), (0, .16, z + 1.62), "Team", taper=.90, bevel=.085)
            for sx in (1, -1):
                for sy in (1, -1):
                    k.box((.17, .17, .96), (sx * .55, .16 + sy * .56, z + 1.62), M, (sy * 2.6, sx * -2.6, 0), .03)
            with k.cut():
                k.box((.56, .3, .13), (0, -.46, z + 1.80), D, bevel=.02)
                for sx in (1, -1):
                    k.box((.3, .50, .11), (sx * .60, .16, z + 1.80), D, bevel=.02)
            k.box((.54, .02, .11), (0, -.345, z + 1.80), G, bevel=0)
            for sx in (1, -1):
                k.box((.02, .48, .09), (sx * .47, .16, z + 1.80), G, bevel=0)
            k.box((.70, .12, .05), (0, -.46, z + 1.92), S, (16, 0, 0), .012)
            wings(k, (0, -.462, z + 1.50), .62)
        battlement(k, 0, .16, z + 2.23, .50, .50, (4, 4), .21)
        with k.kind("head", join=True):
            k.lathe([(.25, 0), (.27, .03), (.25, .07), (.17, .09)], S, (0, .16, z + 2.11), seg=30)
            k.torus(.13, .018, (0, .16, z + 2.21), A)
        for i, sx in SIDES:  # drill arms
            a, e = (sx * .74, -.02, z + 1.58), (sx * 1.00, -.62, z + 1.42)
            k.bone("arm%d" % i, a, "tower")
            k.bone("drill%d" % i, e, "arm%d" % i)
            k.acts.setdefault("drills", []).append("drill%d" % i)
            with k.on("arm%d" % i), k.kind("arm", a, True):
                k.ball(.25, a, M)
                k.torus(.23, .028, a, A, (0, 90, 0))
                k.tube([a, e], [.17, .15], S, 22)
                for q in (.35, .6, .85):
                    k.torus(.178, .022, Vector(a).lerp(Vector(e), q), M, (105, 0, sx * 24))
                k.tube([(sx * .74, -.10, z + 1.82), (sx * .96, -.52, z + 1.62)], .036, T, 14)
            with k.on("drill%d" % i), k.kind("weapon", e, True), k.at((sx * 1.00, -.62, z + 1.42), rx=90):
                k.lathe([(.14, 0), (.215, .02), (.225, .10), (.215, .20), (.18, .22)], A, seg=36)
                k.lathe([(.18, .20), (.19, .26), (.13, .52), (.065, .80), (.004, 1.02)], T, seg=36)
                spiral = []
                for q in range(61):
                    t = q / 60
                    rr = .198 * (1 - t) ** .92 + .010
                    ang = t * 6.5 * math.tau * .5
                    spiral.append((math.cos(ang) * rr, math.sin(ang) * rr, .24 + .74 * t))
                for turn in (0, 180):
                    with k.at(rz=turn):
                        k.tube(spiral[::3], [.030 * (1 - .75 * q / 20) for q in range(21)], S, 8)


@part_of("torso")
def bunker(k):
    """Bunker Crawler: an eight-sided bunker behind walls of steel."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0135, 48000
    ground(k, z, 1.72, 1.72)
    k.welds = True
    k.acts.update(body="vehicle", attack="turret", skill="lockdown")
    k.bone("hull", (0, 0, z + .60))
    tracks(k, "hull", z, .86, 1.38, .29, .42)
    with k.on("hull"):
        with k.kind("torso", join=True), k.at(rz=22.5):
            for i in range(8):  # sloping walls with buttresses
                a = 45 * i + 22.5
                with k.at(rz=a):
                    k.box((.16, .86, .86), (1.04, 0, z + 1.02), "Team", (0, -13, 0), .03, (1, .84))
                    k.box((.12, .92, .13), (1.17, 0, z + .66), M, (0, -13, 0), .025)
                with k.at(rz=a + 22.5):
                    k.box((.22, .15, .94), (1.13, 0, z + 1.02), M, (0, -13, 0), .03)
                    k.ball(.045, (1.08, 0, z + 1.50), A)
            k.lathe([(1.05, z + .60), (1.0, z + 1.0), (.90, z + 1.46), (.5, z + 1.5)], S, seg=8)
            k.lathe([(.96, z + 1.42), (.99, z + 1.47), (.99, z + 1.55), (.93, z + 1.60), (.56, z + 1.70), (.40, z + 1.70)], M, seg=48)
            for i in range(16):
                a = math.tau * (i + .5) / 16
                k.cyl(.030, .025, .035, (math.cos(a) * .88, math.sin(a) * .88, z + 1.60), T, seg=6)
        with k.kind("torso", join=True):
            for i in range(8):
                with k.at(rz=45 * i):
                    if i % 2 == 0:
                        k.box((.06, .46, .10), (1.075, 0, z + 1.20), S, (0, -13, 0), .015)
                        k.box((.03, .40, .055), (1.110, 0, z + 1.20), G, (0, -13, 0), .008)
                        k.box((.12, .54, .035), (1.10, 0, z + 1.285), A, (0, 10, 0), .010)
                    else:
                        with k.facing((1.115, 0, z + 1.06), (1, 0, .2)):
                            wings(k, (0, 0, 0), .42)
        for y, r in ((-1.44, 0), (1.44, 180)):
            k.bone("wall%s" % ("f" if y < 0 else "b"), (0, y * .9, z + .60), "hull")
            with k.on("wall%s" % ("f" if y < 0 else "b")):
                tower_shield(k, (0, y, z + .80), .62, .74, (0, 0, r))
        for sx in (1, -1):
            k.bone("wall%d" % (sx < 0), (sx * 1.3, 0, z + .60), "hull")
            with k.on("wall%d" % (sx < 0)):
                tower_shield(k, (sx * 1.46, 0, z + .80), .62, .70, (0, 0, sx * 90))
        for sx in (1, -1):
            for sy in (1, -1):  # pillboxes on the corners
                x, y = sx * 1.30, sy * 1.30
                with k.kind("gear", join=True), k.at((x, y, z)):
                    k.lathe([(.33, 0), (.34, .05), (.29, .10), (.275, .54), (.32, .58), (.34, .62), (.34, .70), (.30, .72)], M, seg=40)
                    k.torus(.285, .020, (0, 0, .16), A)
                    for q in range(7):
                        a = math.tau * q / 7
                        k.box((.10, .13, .13), (math.cos(a) * .285, math.sin(a) * .285, .77), "Team", (0, 0, math.degrees(a)), .018)
                    with k.cut():
                        k.cyl(.23, .23, .2, (0, 0, .67), D, seg=30)
                    ang = math.degrees(math.atan2(sy, sx))
                    with k.at(rz=ang):
                        k.lathe([(.05, 0), (.085, .02), (.085, .06), (.060, .08)], S, (.26, 0, .36), (0, 90, 0), 24)
                        k.cyl(.045, .045, .30, (.28, 0, .36), T, (0, 90, 0), 18)
                        k.cyl(.058, .058, .05, (.54, 0, .36), A, (0, 90, 0), 18, .008)
                        k.cyl(.034, .034, .012, (.585, 0, .36), G, (0, 90, 0), 14)
    k.bone("tower", (0, 0, z + 1.66), "hull")
    k.bone("bore", (0, -.45, z + 1.96), "tower")
    with k.on("tower"):
        with k.kind("head", join=True):
            k.lathe([(.50, z + 1.62), (.60, z + 1.68), (.60, z + 1.76), (.52, z + 1.82), (.49, z + 2.12), (.58, z + 2.18), (.60, z + 2.26), (.60, z + 2.34), (.50, z + 2.35)], "Team", seg=48)
            k.torus(.604, .030, (0, 0, z + 1.72), A)
            k.torus(.592, .026, (0, 0, z + 2.21), A)
            for i in range(10):
                a = math.tau * i / 10
                k.box((.17, .20, .19), (math.cos(a) * .51, math.sin(a) * .51, z + 2.42), "Team", (0, 0, math.degrees(a)), .025)
                k.box((.12, .14, .03), (math.cos(a) * .51, math.sin(a) * .51, z + 2.525), S, (0, 0, math.degrees(a)), .008)
            with k.cut():
                k.cyl(.41, .41, .3, (0, 0, z + 2.29), D, seg=40)
            k.box((.34, .20, .28), (0, -.46, z + 1.96), M, bevel=.045)
            for sx in (1, -1):
                k.cyl(.040, .040, .05, (sx * .28, -.46, z + 2.0), G, (90, 0, sx * 30), 16)
    with k.on("bore"), k.kind("weapon", join=True):
        k.lathe([(.075, 0), (.105, .04), (.100, .16), (.080, .20), (.074, .54), (.105, .56), (.112, .66), (.090, .68)], T, (0, -.50, z + 1.96), (90, 0, 0), 32)
        for y in (-.62, -.80, -.92):
            k.torus(.090, .013, (0, y, z + 1.96), A, (90, 0, 0))
        with k.cut():
            k.cyl(.056, .056, .3, (0, -1.0, z + 1.96), D, (90, 0, 0), 22)
        k.cyl(.052, .052, .012, (0, -1.06, z + 1.96), G, (90, 0, 0), 18)


def hero(k, base, role):
    if base == "rook":
        return {"supporter": hauler, "archer": cannon, "fighter": breacher, "tanker": bunker}[role](k)
    if base == "knight":
        return knight(k, role)
    foot_hero(k, base, role)


ALL = make_all(hero)
