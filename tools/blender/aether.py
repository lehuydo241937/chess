"""Aether-Mech Assemblies: brass robots with visible joints and cyan cores."""
from hero import *

M, A, G, D = "AetherMain", "AetherAccent", "AetherGlow", "Dark"


def joint(k, loc, r):
    k.ball(r, loc, D, 0)


def limb(k, pts, r, mat=M):
    k.tube(pts, [r] * len(pts), mat, 6)
    for p in pts:
        joint(k, p, r * 1.35)


def optic(k, loc, r):
    """One round eye in a brass housing."""
    x, y, z = loc
    k.cyl(r * 1.35, r * 1.2, .10, (x, y, z), M, (90, 0, 0), 10)
    k.cyl(r, r * .9, .06, (x, y - .09, z), G, (90, 0, 0), 10)


def head(k, base, z, s):
    k.cyl(.07 * s, .07 * s, .12, (0, 0, z - .06), D, seg=6)
    k.lathe([(.18 * s, z), (.25 * s, z + .10 * s), (.24 * s, z + .28 * s), (.12 * s, z + .38 * s)], M, seg=8)
    optic(k, (0, -.19 * s, z + .18 * s), .095 * s)
    for sx in (1, -1):
        k.cyl(.07 * s, .07 * s, .06, (sx * .23 * s, 0, z + .18 * s), A, (0, 90 * sx, 0), 8)
        k.cyl(.015, .015, .30 * s, (sx * .28 * s, 0, z + .20 * s), D, seg=4)
    with k.at((0, 0, z + .36 * s)):
        crest(k, base, "Team", .88 * s)


def torso(k, z, w, h, base):
    """Barrel body standing on z; returns shoulder height."""
    k.lathe([(.16 * w, z), (.30 * w, z + .12 * h), (.36 * w, z + .38 * h), (.30 * w, z + .58 * h), (.14 * w, z + .66 * h)], "Team", seg=8)
    k.ring(.335 * w, .07, (0, 0, z + .20 * h), M, seg=8, h=.08)
    k.ring(.345 * w, .06, (0, 0, z + .50 * h), M, seg=8, h=.06)
    k.gear(.17 * w, .06, (0, -.36 * w, z + .36 * h), A)
    k.cyl(.09 * w, .09 * w, .06, (0, -.37 * w, z + .36 * h), G, (90, 0, 0), 8)
    for sx in (1, -1):
        k.ball(.17 * w, (sx * .42 * w, 0, z + .50 * h), M, 1)
        k.ring(.17 * w, .05, (sx * .43 * w, 0, z + .50 * h), A, (0, 90, 0), 8)
    k.box((.30 * w, .16, .34 * h), (0, .34 * w, z + .36 * h), A, bevel=.04)
    for sx in (1, -1):
        k.cyl(.05, .04, .22, (sx * .10 * w, .40 * w, z + .54 * h), D, (-18, 0, 0), 6)
    return z + .50 * h


def lower(k, base, z, w, h):
    """Whatever carries the torso, different per chess piece. Returns its top."""
    if base == "pawn":  # one gyro wheel
        k.cyl(.26, .26, .16, (.08, 0, z + .28), D, (0, -90, 0), 12)
        k.cyl(.17, .17, .20, (.10, 0, z + .28), G, (0, -90, 0), 10)
        for sx in (1, -1):
            k.box((.06, .14, .40), (sx * .15, 0, z + .42), M, bevel=.02)
        return z + .60
    if base == "bishop":  # hovering cone
        k.lathe([(.10, z + .12), (.40 * w, z + .30), (.30 * w, z + .60 * h), (.15 * w, z + .72 * h)], M, seg=8)
        k.ring(.40 * w, .06, (0, 0, z + .30), A, seg=8, h=.07)
        k.cyl(.10, .24, .12, (0, 0, z + .01), G, seg=8)
        return z + .70 * h
    if base == "queen":  # segmented gown
        for i in range(4):
            k.cyl((.52 - i * .09) * w, (.46 - i * .09) * w, .16 * h, (0, 0, z + .02 + i * .17 * h), M if i % 2 == 0 else "Team", seg=9)
            k.ring((.52 - i * .09) * w, .03, (0, 0, z + .04 + i * .17 * h), G if i % 2 else A, seg=9, h=.04)
        return z + .70 * h
    for sx in (1, -1):
        limb(k, [(sx * .16 * w, 0, z + .60 * h), (sx * .28 * w, -.14, z + .36 * h), (sx * .26 * w, .02, z + .12)], .075 * w)
        k.box((.24 * w, .38 * w, .12), (sx * .26 * w, -.04, z + .06), A, bevel=.03)
    k.box((.40 * w, .26 * w, .16), (0, 0, z + .62 * h), D, bevel=.04)
    return z + .66 * h


def saw(k, loc, r, rz=0):
    with k.at(loc, 0, 0, rz):
        k.gear(r, .05, (0, 0, 0), "Glass", (0, 0, 90), 10)
        k.cyl(r * .42, r * .42, .10, (.05, 0, 0), A, (0, -90, 0), 8)


def horseshoe(k, loc, s, r=(0, 0, 0)):
    with k.at(loc, *r, s=s):
        k.ring(.26, .16, (0, 0, .02), "Red", (90, 0, 0), 8, 180, .16)
        for sx in (1, -1):
            k.box((.16, .16, .18), (sx * .26, 0, -.06), "Red", bevel=.0)
            k.box((.17, .17, .10), (sx * .26, 0, -.19), "Paper", bevel=.0)


def gear_up(k, role, sh, w, s):
    x = .42 * w
    if role == "supporter":  # crane arm, claw and scrap basket
        limb(k, [(x, 0, sh), (x + .16, -.10, sh - .20 * s), (x + .02, -.40, sh - .22 * s)], .055 * s)
        limb(k, [(-x, 0, sh), (-x - .12, -.06, sh + .40 * s), (-x + .04, -.42, sh + .66 * s)], .06 * s)
        k.tube([(-x + .04, -.42, sh + .66 * s), (-x + .04, -.42, sh + .40 * s)], .015, D, 4)
        for i in range(3):
            a = math.tau * i / 3
            k.tube([(-x + .04, -.42, sh + .42 * s), (-x + .04 + math.cos(a) * .13, -.42 + math.sin(a) * .13, sh + .32 * s), (-x + .04 + math.cos(a) * .05, -.42 + math.sin(a) * .05, sh + .18 * s)], [.03, .03, .01], A, 4)
        with k.at((0, .48 * w, sh - .02), s=s):
            k.box((.52, .30, .30), (0, 0, 0), D, bevel=.03)
            k.gear(.15, .06, (-.12, 0, .22), "Gold", (20, 20, 0))
            k.gear(.12, .06, (.12, .02, .20), M, (-20, 40, 0))
            k.box((.12, .12, .12), (.02, .04, .22), A, (20, 30, 40), .02)
    elif role == "archer":  # shoulder missile pods
        for sx in (1, -1):
            limb(k, [(sx * x, 0, sh), (sx * (x + .10), -.12, sh - .24 * s), (sx * (x - .06), -.36, sh - .26 * s)], .055 * s)
            with k.at((sx * (x + .04), -.02, sh + .36 * s), rx=-10, s=s):
                k.box((.36, .46, .34), (0, 0, 0), A, bevel=.04)
                k.box((.38, .10, .36), (0, .14, 0), "Team", bevel=.02)
                for i in (-1, 1):
                    for j in (-1, 1):
                        k.cyl(.06, .06, .06, (i * .09, -.20, j * .085), D, (90, 0, 0), 6)
                        k.cyl(.045, .0, .12, (i * .09, -.24, j * .085), G, (90, 0, 0), 6)
    elif role == "fighter":  # saw arm and rocket fist
        limb(k, [(x, 0, sh), (x + .20, -.06, sh - .16 * s), (x + .10, -.42, sh - .06 * s)], .08 * s)
        saw(k, (x + .10, -.56, sh - .04 * s), .27 * s)
        limb(k, [(-x, 0, sh), (-x - .20, -.02, sh - .20 * s), (-x - .06, -.34, sh - .22 * s)], .08 * s)
        k.cyl(.15 * s, .19 * s, .28 * s, (-x - .06, -.26, sh - .22 * s), "Team", (90, 0, 0), 8)
        k.cyl(.10 * s, .16 * s, .08, (-x - .06, -.20, sh - .22 * s), G, (-90, 0, 0), 8)
        for sx in (1, -1):
            k.cyl(.10 * s, .07 * s, .36 * s, (sx * .16, .50 * w, sh - .22 * s), A, seg=8)
            k.cyl(.04, .10 * s, .14, (sx * .16, .50 * w, sh - .35 * s), G, seg=8)
    else:  # magnet and slab shield
        limb(k, [(x, 0, sh), (x + .16, -.08, sh - .20 * s), (x + .04, -.40, sh - .10 * s)], .08 * s)
        horseshoe(k, (x + .04, -.50, sh - .10 * s), .92 * s, (90, 0, 0))
        limb(k, [(-x, 0, sh), (-x - .12, -.10, sh - .20 * s), (-x + .02, -.38, sh - .20 * s)], .08 * s)
        with k.at((-x + .02, -.50, sh - .20 * s), rz=8, s=s):
            k.box((.60, .10, .96), (0, 0, 0), M, bevel=.04)
            k.box((.44, .13, .74), (0, 0, 0), "Team", bevel=.03)
            k.box((.62, .15, .08), (0, 0, .24), A, bevel=.01)
            k.box((.62, .15, .08), (0, 0, -.24), A, bevel=.01)
            k.cyl(.09, .09, .05, (0, -.05, 0), G, (90, 0, 0), 8)


def hero(k, base, role):
    if base == "knight":  # four-legged strider with a horse-like prow
        z = big_plinth(k, 1, 2)
        with grown(k, z, 1.25, 1.6, 1.25, .06):
            strider(k, z)
        for sx in (1, -1):  # a third pair of legs and a drive unit behind the rider
            limb(k, [(sx * .30, 1.02, z + 1.00), (sx * .50, 1.42, z + .62), (sx * .44, 1.50, z + .10)], .075)
            k.cyl(.13, .10, .08, (sx * .44, 1.50, z), A, seg=6)
            k.gear(.26, .08, (sx * .34, .92, z + 1.08), A, (0, 0, 90))
            k.cyl(.15, .11, .34, (sx * .20, 1.42, z + 1.18), D, (-100, 0, 0), 8)
            k.cyl(.11, .07, .06, (sx * .20, 1.74, z + 1.12), G, (-100, 0, 0), 8)
        k.box((.62, .78, .50), (0, 1.04, z + 1.18), "Team", bevel=.08)
        k.box((.66, .16, .54), (0, 1.04, z + 1.18), M, bevel=.03)
        with grown(k, z, 1.25, 1.25, 1.25, .02):
            strider_rider(k, base, role, z)
        return
    if base == "rook":  # walking tower on four outriggers
        z = big_plinth(k, 2, 2)

        def outrigger(x, y, sx, sy):
            limb(k, [(sx * .62, sy * .62, z + 1.30), (x * .98, y * .98, z + 1.06), (x, y, z + .14)], .15)
            k.cyl(.32, .22, .16, (x, y, z), A, seg=8)
            k.cyl(.12, .12, .60, (x * .80, y * .80, z + .62), D, (sy * 24, sx * -24, 0), 6)
            k.ball(.22, (x * .98, y * .98, z + 1.08), "Team", 1)
        corners(outrigger, 1.34, 1.34)
        for sx in (1, -1):
            k.gear(.50, .14, (sx * .98, .10, z + 1.52), A, (0, 0, 90), 10)
            k.cyl(.18, .18, .12, (sx * 1.02, .10, z + 1.52), G, (0, 90 * sx, 0), 8)
            k.cyl(.14, .11, 1.1, (sx * .44, 1.02, z + 1.2), D, (-10, 0, 0), 8)
            k.cyl(.11, .11, .06, (sx * .44, 1.21, z + 2.27), G, (-10, 0, 0), 8)
        with grown(k, z, 1.75, 1.75, 1.46, 0):
            tower(k, base, role, z)
        return
    z = plinth(k, {"pawn": .60, "bishop": .68, "queen": .74, "king": .78}[base])
    w, h = {"pawn": (.86, .86), "bishop": (.98, 1.04), "queen": (1.0, 1.10), "king": (1.20, 1.18)}[base]
    top = lower(k, base, z, w, h)
    sh = torso(k, top - .04, w, h * .92, base)
    head(k, base, top + .60 * h, w)
    gear_up(k, role, sh, w, .92 * w)
    if base == "king":
        k.ring(.40 * w, .06, (0, .10, top + .72 * h), "Gold", (70, 0, 0), 12, 360, .05)


def strider(k, z):
    """Legs, hull and horse-like prow."""
    k.box((.44, .98, .36), (0, .12, z + .78), M, bevel=.08)
    for sx in (1, -1):
        for y, b in ((-.26, .12), (.48, -.10)):
            limb(k, [(sx * .24, y, z + .74), (sx * .34, y + b, z + .42), (sx * .32, y, z + .08)], .055)
            k.cyl(.10, .08, .06, (sx * .32, y, z), A, seg=6)
    limb(k, [(0, -.36, z + .86), (0, -.54, z + 1.20)], .10)
    k.plate([(-.34, .10), (-.30, -.04), (.16, -.10), (.22, .22), (-.02, .26)], .26, "Team", (0, -.66, z + 1.24), (0, 0, 90), .04)
    optic(k, (0, -1.00, z + 1.27), .07)
    for sx in (1, -1):
        k.cyl(.05, 0, .22, (sx * .08, -.50, z + 1.46), A, seg=4)


def strider_rider(k, base, role, z):
    with k.at((0, .16, z + .92), s=.80):
        sh = torso(k, 0, .92, .92, base)
        k.cyl(.07, .07, .10, (0, 0, .56), D, seg=6)
        k.lathe([(.16, .64), (.23, .74), (.21, .90), (.10, .98)], M, seg=8)
        optic(k, (0, -.17, .82), .085)
        k.plate([(-.24, 0), (.14, 0), (.04, .26), (-.20, .20)], .06, "Team", (0, .04, .95), (0, 0, 90))
        gear_up(k, role, sh, .92, .84)


def tower(k, base, role, z):
    """The rook tower on its tripod."""
    for i in range(3):
        a = math.tau * i / 3 + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        limb(k, [(c * .26, s * .26, z + .62), (c * .62, s * .62, z + .52), (c * .60, s * .60, z + .08)], .085)
        k.cyl(.15, .11, .08, (c * .60, s * .60, z), A, seg=6)
    k.cyl(.40, .46, .24, (0, 0, z + .50), M, seg=8)
    k.box((.80, .74, .80), (0, 0, z + 1.12), "Team", taper=1.06, bevel=.08)
    k.gear(.24, .07, (0, -.40, z + 1.02), A)
    k.cyl(.13, .13, .08, (0, -.40, z + 1.02), G, (90, 0, 0), 8)
    optic(k, (0, -.38, z + 1.36), .09)
    k.box((.94, .88, .16), (0, 0, z + 1.58), M, bevel=.04)
    for x in (-.34, .34):
        for y in (-.32, .32):
            k.box((.24, .24, .26), (x, y, z + 1.76), "Team", bevel=.03)
    k.cyl(.20, .16, .20, (0, 0, z + 1.64), D, seg=8)
    k.ball(.14, (0, 0, z + 1.90), G, 1)
    for sx in (1, -1):
        k.ball(.18, (sx * .48, 0, z + 1.20), M, 1)
    gear_up(k, role, z + 1.20, 1.16, 1.12)


ALL = make_all(hero)
