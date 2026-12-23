"""Everything on the board that is not a chess piece or a standard hero."""
import kit
import aether
import dragon
import eldritch
from hero import *

AM, AA, AG = "AetherMain", "AetherAccent", "AetherGlow"
DM, DA, DG = "DragonMain", "DragonAccent", "DragonGlow"


def themed(theme):
    """The faction scripts share one plinth theme: choose it per model."""
    def wrap(fn):
        def run(k):
            kit.THEME = theme
            fn(k)
        return run
    return wrap


def token(k, r, h):
    """Low disc under spawns, so they never pass for a chess piece."""
    k.lathe([(r * .94, 0), (r, h * .3), (r * .97, h)], "Team", seg=20)
    k.ring(r * .95, .06, (0, 0, h * .62), "Ring", seg=20, h=.05)
    return h


def helling(k):
    z = token(k, .50, .11)
    for sx in (1, -1):
        for y, back in ((-.18, 0), (.22, 1)):
            k.tube([(sx * .12, y, z + .34), (sx * .38, y - .02 + back * .06, z + .46), (sx * .38, y - .12 + back * .22, z + .02)], [.085, .06, .02], "EldMain", 8)
            eldritch.claw(k, (sx * .38, y - .12 + back * .22, z + .03), 92, .55)
    k.tube([(0, .34, z + .40), (0, .10, z + .44), (0, -.14, z + .52)], [.16, .27, .20], "EldMain", 12)
    for i in range(3):
        for sx in (1, -1):
            eldritch.rib(k, [(sx * .02, -.08 + i * .13, z + .70), (sx * .24, -.08 + i * .13, z + .58), (sx * .26, -.06 + i * .13, z + .36)], .035)
    with k.at((0, -.24, z + .52), rx=8, s=1.05):
        eldritch.skull(k, 1, .06)
    for sx in (1, -1):
        k.tube([(sx * .11, -.18, z + .84), (sx * .22, -.10, z + .98), (sx * .20, -.18, z + 1.14)], [.05, .04, .004], "Bone", 7)
    k.tube([(0, .34, z + .40), (0, .56, z + .48), (.06, .60, z + .72), (0, .50, z + .86)], [.09, .06, .035, .004], "EldAccent", 8)
    for i in range(4):
        k.cyl(.035, 0, .16, (0, .26 - i * .12, z + .60 + i * .03), "Bone", (-36, 0, 0), 5)


def husk(k):
    z = token(k, .66, .13)
    for sx in (1, -1):
        k.tube([(sx * .22, .10, z + .50), (sx * .44, .0, z + .34), (sx * .38, -.02, z + .04)], [.19, .16, .13], "EldMain", 10)
        k.box((.24, .32, .10), (sx * .38, -.08, z + .05), "Bone", bevel=.04)
        k.tube([(sx * .36, 0, z + .92), (sx * .66, -.12, z + .70), (sx * .56, -.46, z + .40)], [.17, .15, .13], "EldMain", 10)
        k.box((.32, .30, .28), (sx * .54, -.50, z + .36), "Bone", (0, 0, sx * -8), .09)
        for t in (-1, 0, 1):
            k.cyl(.035, 0, .16, (sx * .54 + t * .09, -.62, z + .32), "Bone", (100, 0, 0), 5)
        k.ball(.17, (sx * .40, .0, z + .98), "Bone", 1, (1.1, 1.1, .85))
    k.tube([(0, .12, z + .44), (0, .08, z + .72), (0, -.02, z + 1.00)], [.34, .47, .32], "EldMain", 14)
    for i in range(4):  # carapace
        eldritch.shell(k, math.pi / 2, .40 - i * .09, z + .34 + i * .19, .42 - i * .05, .42, -18 - i * 10, "Bone")
    for i in range(3):
        for sx in (1, -1):
            eldritch.rib(k, [(sx * .04, -.40, z + .54 + i * .14), (sx * .26, -.36, z + .58 + i * .14), (sx * .42, -.10, z + .64 + i * .14)], .045)
    k.ball(.10, (0, -.40, z + .66), "EldGlow", 1)
    with k.at((0, -.24, z + .96), rx=10, s=1.15):
        eldritch.skull(k, 1, .03)


@themed("dragon")
@part_of("torso")
def egg(k):
    z = plinth(k, .78)
    for i in range(18):  # nest
        a = math.tau * i / 18
        k.tube([(math.cos(a) * .58, math.sin(a) * .58, z + .06 + (i % 3) * .06), (math.cos(a + .5) * .66, math.sin(a + .5) * .66, z + .16 + (i % 2) * .08), (math.cos(a + 1.0) * .56, math.sin(a + 1.0) * .56, z + .10 + (i % 4) * .05)], [.05, .06, .03], DA if i % 5 == 0 else "Wood", 7)
    k.lathe([(.20, z), (.46, z + .24), (.55, z + .62), (.49, z + 1.02), (.32, z + 1.36), (.08, z + 1.54)], "DragonDeep", seg=20)
    prof = [(.45, .26), (.535, .46), (.565, .66), (.545, .86), (.475, 1.06), (.365, 1.25), (.22, 1.42)]
    for row, (rad, zz) in enumerate(prof):  # overlapping scales
        n = (10, 11, 11, 11, 10, 8, 6)[row]
        size = math.tau * rad / n * 1.16
        lean = (22, 8, 0, -8, -20, -32, -46)[row]
        for i in range(n):
            a = math.tau * (i + row * .5) / n
            mat = DA if (i * 3 + row) % 8 == 0 else "Team" if row % 2 else DM
            k.plate([(-size * .5, size * .30), (0, size * .62), (size * .5, size * .30), (size * .40, -size * .30), (0, -size * .52), (-size * .40, -size * .30)], .06, mat, (math.cos(a) * rad, math.sin(a) * rad, z + zz), (lean, 0, math.degrees(a) + 90), .015)
    for a, zz, h in ((-1.75, .74, .56), (-1.30, .92, .40), (-1.05, .62, .30), (.6, .80, .46), (2.4, .84, .40)):  # light through the cracks
        rad = .585 - .30 * max(0, zz - .70)
        spots = [(a + q * .13 * (1 if j % 2 else -1), zz + (j / 3 - .5) * h) for j, q in enumerate((0, .6, .8, 0))]
        k.tube([(math.cos(b) * rad, math.sin(b) * rad, z + y) for b, y in spots], [.012, .030, .030, .010], DG, 5)
    with k.at((0, 0, z + 1.50)):
        crest(k, "king", "Team", .72)


def wing(k, sx, base, span, mat, bone, s=1.0):
    """Bat wing spread to the side and back, folded at its shoulder."""
    with k.kind("wing", base, True):
        bat_wing(k, sx, base, span, mat, bone, s)


def bat_wing(k, sx, base, span, mat, bone, s):
    """An arm, four fingers and skin with folds."""
    b = Vector(base)
    x0, y0, z0 = b
    elbow = b + Vector((sx * span * .24, .16 * s, .52 * s))
    wrist = Vector((sx * span * .48 + x0 * .4, y0 + .22 * s, z0 + .98 * s))
    tips = [Vector((sx * span * .98, y0 + .55 * s, z0 + 1.04 * s)), Vector((sx * span * 1.04, y0 + .74 * s, z0 + .34 * s)),
            Vector((sx * span * .78, y0 + .72 * s, z0 - .20 * s)), Vector((sx * span * .42, y0 + .52 * s, z0 - .46 * s))]
    k.tube([b, elbow, wrist], [.11 * s, .085 * s, .075 * s], bone, 9)
    k.cyl(.05 * s, 0, .24 * s, wrist, bone, (-20, sx * -10, 0), 6)
    bows = []
    for i, t in enumerate(tips):
        mid = (wrist + t) / 2 + Vector((sx * .05, .05, .10 - .03 * i)) * s
        bows.append((wrist, mid, t))
        k.tube([wrist, mid, t], [.055 * s, .042 * s, .008], bone, 7)

    def on(bow, t):
        a, m, c = bow
        return a * (1 - t) ** 2 + (m * 2 - (a + c) / 2) * 2 * t * (1 - t) + c * t * t

    bows.append((elbow, (elbow + b) / 2 + Vector((0, .10, -.16)) * s, b + Vector((sx * .06, .16, -.40)) * s))
    for p, q in zip(bows, bows[1:]):  # skin hangs between the fingers, scalloped at the edge
        rows = []
        for i in range(6):
            t = .05 + .95 * i / 5
            row = []
            for j in range(6):
                u = j / 5
                sag = math.sin(math.pi * u)
                tt = t * (1 - .20 * sag)
                row.append(on(p, tt).lerp(on(q, tt), u) + Vector((0, .07 * s * sag * t, 0)))
            rows.append(row)
        k.drape(rows, mat, .018)


@themed("dragon")
def dragon_wings(k):
    """Worn by heroes once the Dragon-Eyed has hatched. Origin at the shoulder blades."""
    for sx in (1, -1):
        wing(k, sx, (sx * .10, .16, 0), 1.0, DG, DA, .85)


@themed("dragon")
@part_of("body")
def elder_dragon(k):
    """Stands on 2x2 squares."""
    z = big_plinth(k, 2, 2)
    spine = [(1.30, .40, z + .16), (1.42, 1.02, z + .15), (.92, 1.46, z + .22), (.24, 1.36, z + .52), (0, .92, z + .98), (0, .30, z + 1.20), (0, -.32, z + 1.30), (0, -.74, z + 1.70), (0, -.62, z + 2.22), (0, -.80, z + 2.58)]
    girth = [.02, .12, .20, .33, .54, .62, .56, .40, .30, .26]
    k.tube(spine, girth, DM, 16)
    k.cyl(.16, 0, .40, (1.30, .46, z + .16), DA, (96, 0, 0), 4)
    pts, rad = curve([Vector(p) for p in spine], girth, 3)
    for i in range(4, len(pts) - 1):  # crest of spines and overlapping scales along the back
        d = (pts[i + 1] - pts[i - 1]).normalized()
        back = Vector((0, -d.z, d.y)) if abs(d.x) < .8 else Vector((0, 0, 1))
        if back.z < 0 and back.y < 0:
            back = -back
        p = pts[i] + back * rad[i] * .92
        q = Vector((0, 0, 1)).rotation_difference((back - d * .5).normalized()).to_euler()
        k.lathe([(.10, -.06), (.075, .10), (.004, .20 + rad[i] * .42)], DA, p, tuple(math.degrees(v) for v in q), 6)
    for i, (y, zz, r, tilt) in enumerate(((-.42, .74, .74, 60), (-.72, .94, .70, 40), (-.95, 1.22, .62, 22), (-1.08, 1.54, .52, 6), (-1.02, 1.88, .44, -10), (-.94, 2.18, .38, -8))):
        k.box((r, .12, .34), (0, y + .05, z + zz), "Team", (tilt, 0, 0), .05)  # belly plates in the side's colour
    for sx in (1, -1):
        for front, y in ((True, -.42), (False, .74)):
            hip = Vector((sx * .44, y, z + (1.14 if front else .96)))
            foot = Vector((sx * (.96 if front else 1.02), y - (.42 if front else .10), z))
            j = ik(hip, foot + Vector((0, .10, .26)), .60, (sx * .6, 1 if front else -1, .2))
            k.ball(.36 if not front else .30, hip, DM, 2, (.9, 1.15, 1.05))
            k.tube([hip, j], [.30, .19], DM, 12)
            k.tube([j, foot + Vector((0, .10, .26))], [.19, .13], DM, 12)
            k.tube([foot + Vector((0, .10, .26)), foot + Vector((0, -.06, .10))], [.13, .16], DA, 12)
            k.lathe([(.08, 0), (.06, .10), (.004, .28)], DA, j, (-70 if front else 60, 0, 0), 6)
            for t in (-1, 0, 1):
                k.tube([foot + Vector((t * .10, -.12, .12)), foot + Vector((t * .15, -.32, .12)), foot + Vector((t * .16, -.46, .01))], [.065, .05, .004], "Bone", 7)
            for r in range(3):  # shoulder scales
                k.plate([(-.17, .12), (.17, .12), (.13, -.10), (0, -.22), (-.13, -.10)], .06, "Team" if r % 2 else DA, hip + Vector((sx * (.30 + r * .02), .02, .20 - r * .18)), (0, sx * -10, 90), .015)
        wing(k, sx, (sx * .34, .20, z + 1.66), 1.90, "Team", DA, 1.42)
    with k.at((0, -.90, z + 2.66), rx=10, s=1.72):
        dragon.dragon_head(k, 1, DM, True, 34)
    dragon.flame(k, (0, -1.52, z + 2.34), .9)
    with k.at((0, -.86, z + 3.02)):
        crest(k, "king", "Team", 1.0)
    for i in range(9):  # the broken shell it climbed out of
        a = math.tau * i / 9 + .2
        w = .24 + .05 * (i % 2)
        h = .34 + .12 * (i % 3)
        rows = [[(math.cos(a + q * w * .7) * (1.46 + .10 * t), math.sin(a + q * w * .7) * (1.46 + .10 * t), z + h * t * (1.25 if q in (0, 1) and t == 1 else 1)) for q in (-1, -.4, 0, .4, 1)] for t in (0, .5, 1)]
        k.drape(rows, "Bone" if i % 3 else DA, .06)


@themed("dragon")
@part_of("weapon")
def dragon_eyed(k):
    z = plinth(k, .80)
    b = dragon.warrior(k, z, "king", "fighter")
    w = b.w
    cape(k, b, "Team", trim_mat=DA, low=.03)
    r, l = b.hand(0, .24, -.30, .24), b.hand(1, .22, -.36, -.04)
    dragon.arms(k, b, r, l, False, .10)
    for p, aim in ((r, -14), (l, 6)):
        dragon.talons(k, p, w, 1.25, 0, aim)
        dragon.flame(k, p + Vector((0, -.02, .16)), 1.0)
    with k.kind("gear", join=True), k.at((0, b.neck.y + .40, b.neck.z + .06)):  # the eye behind him
        k.ring(.64, .07, (0, 0, 0), DA, (90, 0, 0), 26, h=.06)
        lid = [(math.cos(t) * .58, math.sin(t) * .34 * (1 - .25 * abs(math.cos(t)))) for t in [math.tau * i / 16 for i in range(16)]]
        k.plate(lid, .04, DG)
        k.plate([(x * .42, y * .92) for x, y in lid], .06, "Fire")
        k.plate([(-.06, 0), (-.03, .22), (0, .30), (.03, .22), (.06, 0), (.03, -.22), (0, -.30), (-.03, -.22)], .09, "Dark")
        for i in range(12):
            a = math.tau * i / 12
            k.cyl(.055, 0, .24 if i % 3 else .36, (math.cos(a) * .66, 0, math.sin(a) * .66), DA if i % 3 else "Team", (0, 90 - math.degrees(a), 0), 5)


# --- MegaMech. The core stands over the middle of 2x2 squares. Each part stands on its
# own square, faces outwards (-Y) and reaches back to the core at (0, 1.41).
@part_of("torso")
def mech_core(k):
    k.lathe([(.50, 1.66), (.84, 1.80), (.88, 1.98), (.70, 2.06)], "Dark", seg=20)
    k.lathe([(.88, 1.98), (1.10, 2.22), (1.14, 2.46), (1.00, 2.76), (.62, 3.00)], "Team", seg=22)
    for zz, r in ((2.20, 1.10), (2.62, 1.09)):
        k.ring(r, .08, (0, 0, zz), AM, seg=22, h=.09)
    for i in range(12):
        a = math.tau * (i + .5) / 12
        k.ball(.045, (math.cos(a) * 1.13, math.sin(a) * 1.13, 2.28), "Gold", 1)
    k.lathe([(.12, 1.20), (.32, 1.34), (.36, 1.62), (.44, 1.70)], AG, seg=18)
    k.ring(.42, .06, (0, 0, 1.44), AA, seg=18, h=.07)
    with k.whole():
        k.gear(.48, .12, (0, -1.04, 2.42), AA, teeth=14)
        k.lathe([(.32, .04), (.26, .14), (.01, .20)], AG, (0, -1.04, 2.42), (90, 0, 0), 20)
    for sx in (1, -1):
        for i in range(3):
            k.box((.05, .34, .07), (sx * 1.08, .10, 2.30 + i * .13), "Dark", bevel=.01)
        k.lathe([(.16, 0), (.12, .50), (.17, .58), (.17, .70)], "AetherDeep", (sx * .40, .70, 2.70), (-12, sx * 5, 0), 14)
        k.cyl(.125, .125, .03, (sx * .46, .852, 3.38), AG, (-12, sx * 5, 0), 12)
        k.lathe([(.30, -.10), (.34, 0), (.28, .16), (.04, .24)], AM, (sx * .92, 0, 2.86), (0, sx * 30, 0), 16)
    k.lathe([(.40, 2.96), (.55, 3.08), (.58, 3.30), (.46, 3.54), (.24, 3.66)], AM, seg=20)
    k.ring(.57, .05, (0, 0, 3.40), "Team", seg=20, h=.08)
    aether.optic(k, (0, -.50, 3.24), .20)
    for sx in (1, -1):
        aether.optic(k, (sx * .30, -.42, 3.36), .075, sx * 28)
        k.lathe([(.17, 0), (.18, .08), (.08, .16)], AA, (sx * .52, 0, 3.26), (0, 90 * sx, 0), 14)
        k.cyl(.020, .014, .62, (sx * .60, .04, 3.30), "Dark", (-10, sx * 10, 0), 6)
        k.ball(.045, (sx * .70, .14, 3.92), AG, 1)
    with k.at((0, 0, 3.62)):
        crest(k, "king", "Team", 1.5)


@part_of("legs")
def mech_leg(k, trim):
    """Shared leg: foot, piston, knee and the shoulder that meets the core."""
    k.lathe([(.58, 0), (.62, .06), (.60, .18), (.50, .22)], "Team", seg=22)
    k.ring(.585, .06, (0, 0, .13), "Ring", seg=22, h=.05)
    k.box((.54, .64, .20), (0, -.04, .30), trim, bevel=.07)
    for t in (-1, 1):
        k.box((.20, .24, .14), (t * .15, -.40, .28), AM, bevel=.05)
    ankle, knee, hip, top = Vector((0, .02, .40)), Vector((0, -.22, 1.02)), Vector((0, .22, 1.72)), Vector((0, .74, 2.16))
    aether.limb(k, [ankle, knee, hip], .19)
    k.tube([hip, top], [.24, .30], AM, 14)
    k.ring(.29, .06, (hip + top) / 2, trim, (-50, 0, 0), 16, h=.10)
    k.box((.40, .14, .44), knee + Vector((0, -.27, .02)), "Team", (-6, 0, 0), .06)
    k.lathe([(.36, -.08), (.38, 0), (.32, .18), (.06, .30)], "Team", hip + Vector((0, 0, .06)), seg=18)
    for sx in (1, -1):
        k.tube([(sx * .24, .10, .42), (sx * .28, .10, .92)], .055, "AetherDeep", 9)
        k.tube([(sx * .28, .10, .90), (sx * .28, .18, 1.46)], .032, "Steel", 8)


@part_of("weapon")
def mech_tanker(k):
    mech_leg(k, AA)
    aether.slab(k, (0, -.46, 1.30), .76, .84, 0, -6)
    for sx in (1, -1):
        aether.limb(k, [(sx * .30, .18, 1.72), (sx * .62, -.04, 1.52), (sx * .56, -.38, 1.42)], .075)


@part_of("weapon")
def mech_fighter(k):
    mech_leg(k, "Red")
    aether.limb(k, [(.10, .22, 1.80), (.52, .02, 1.86), (.40, -.44, 1.66)], .13)
    aether.saw(k, (.40, -.70, 1.60), .50, 0, -14)
    k.box((.16, .52, .14), (.53, -.60, 1.66), "Red", (0, 0, -14), .04)
    aether.jet(k, (-.42, .16, 1.62), 2.0, 156, "Red")


@part_of("weapon")
def mech_archer(k):
    mech_leg(k, AA)
    aether.pod(k, (0, -.06, 2.26), 4, 3, 1.42, -12)
    k.lathe([(.16, 0), (.14, .20)], "AetherDeep", (0, .06, 1.86), seg=14)
    aether.optic(k, (.0, -.46, 1.78), .09)


@part_of("weapon")
def mech_supporter(k):
    mech_leg(k, "Gold")
    aether.limb(k, [(0, .22, 1.80), (.14, .10, 2.62), (.04, -.58, 2.74)], .11, "Gold")
    k.tube([(.04, -.58, 2.72), (.04, -.60, 2.28)], .025, "Dark", 6)
    aether.grab(k, (.04, -.60, 2.24), 1.60, (0, 0, -1), 4)
    k.box((.66, .42, .38), (-.02, .36, 2.08), "AetherDeep", bevel=.05)
    k.box((.70, .46, .06), (-.02, .36, 2.24), "Team", bevel=.02)
    k.gear(.21, .07, (-.18, .30, 2.38), "Gold", (20, 30, 0), 10)
    k.gear(.17, .07, (.18, .38, 2.36), AM, (-30, 20, 0), 9)
    k.box((.15, .15, .15), (.02, .44, 2.40), "Steel", (20, 30, 40), .03)


def scrap(k):
    k.gear(.34, .09, (-.18, -.10, .16), AM, (74, 14, 0), 12)
    k.gear(.24, .08, (.28, .16, .14), "Gold", (62, -24, 40), 10)
    k.gear(.15, .06, (.30, -.24, .20), "Steel", (30, 50, 10), 9)
    k.box((.46, .30, .06), (.16, -.28, .09), AA, (12, -14, 30), .015)
    k.box((.16, .16, .30), (-.12, .30, .14), "Dark", (30, 50, 0), .03)
    k.lathe([(.10, -.16), (.12, -.10), (.12, .14), (.08, .18)], "Team", (-.34, .24, .14), (70, 0, 40), 12)
    k.tube([(-.42, .10, .05), (-.26, .30, .24), (.02, .22, .32), (.16, .02, .22)], .032, "Red", 7)
    k.tube([(.40, -.02, .05), (.20, -.10, .30), (-.04, -.24, .26)], .026, "Dark", 7)
    k.ball(.10, (.04, .02, .32), AG, 1)


def infection(k):
    """Growth wrapped around a Thrall."""
    for i in range(7):
        a = math.tau * i / 7
        k.tube([(math.cos(a) * .72, math.sin(a) * .72, .02), (math.cos(a + .5) * .63, math.sin(a + .5) * .63, .40), (math.cos(a + 1.1) * .47, math.sin(a + 1.1) * .47, .80), (math.cos(a + 1.6) * .52, math.sin(a + 1.6) * .52, 1.12), (math.cos(a + 1.8) * .60, math.sin(a + 1.8) * .60, 1.22)], [.11, .09, .065, .04, .006], "Slime" if i % 2 else "EldAccent", 8)
    for a, z, r in ((.3, .24, .13), (2.0, .50, .11), (3.6, .22, .14), (5.0, .56, .10), (1.2, .78, .08)):
        with k.whole():
            k.ball(r, (math.cos(a) * .60, math.sin(a) * .60, z + r * .5), "EldGlow", 1, (1, 1, 1.2))
            k.ball(r * 1.12, (math.cos(a) * .58, math.sin(a) * .58, z - r * .05), "EldFlesh", 1, (1, 1, .8))


ALL = {"helling": helling, "husk": husk, "egg": egg, "dragon": elder_dragon, "dragoneye": dragon_eyed, "dragon_wings": dragon_wings,
       "mech_core": mech_core, "mech_tanker": mech_tanker, "mech_fighter": mech_fighter, "mech_archer": mech_archer, "mech_supporter": mech_supporter,
       "scrap": scrap, "infection": infection}
