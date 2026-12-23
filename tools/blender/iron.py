"""Iron Sovereignty: riveted power armour, exhausts and guns."""
from hero import *

M, A, G, D = "IronMain", "IronAccent", "IronGlow", "Dark"


def helmet(k, z, s=1.0):
    with k.at((0, 0, z), s=s):
        k.box((.40, .42, .38), (0, 0, .19), M, bevel=.07)
        k.box((.32, .08, .10), (0, -.20, .20), G, bevel=.01)
        k.box((.20, .10, .12), (0, -.21, .07), D, bevel=.02)


def exhaust(k, z, s=1.0):
    with k.at((0, .26, z), s=s):
        k.box((.42, .22, .46), (0, .04, 0), D, bevel=.04)
        for sx in (1, -1):
            k.cyl(.07, .07, .40, (sx * .14, .10, .12), M, seg=6)
            k.cyl(.05, .05, .04, (sx * .14, .10, .51), G, seg=6)


def soldier(k, base, z, w, h):
    """Legs, torso, pauldrons, head. Returns hand and shoulder positions."""
    hip = z + .42 * h
    for sx in (1, -1):
        leg(k, sx, (.15 * w, 0, hip + .05), (.20 * w, 0, z), M, .13 * w)
    if base == "queen":
        for i in range(8):
            a = math.tau * (i + .5) / 8
            k.box((.24, .06, .52 * h), (math.cos(a) * .40, math.sin(a) * .36, z + .30 * h), "Team" if i % 2 else M, (0, 0, math.degrees(a) + 90), .02)
    if base in ("bishop", "king"):
        k.box((.62 * w, .07, .85 * h), (0, .26 * w, z + .48 * h), "Team", (-6, 0, 0), .02)
        k.box((.20 * w, .06, .46 * h), (0, -.20 * w, z + .28 * h), "Team", bevel=.02)
    k.box((.42 * w, .32 * w, .14), (0, 0, hip + .08), D, bevel=.03)
    k.box((.50 * w, .40 * w, .50 * h), (0, 0, hip + .38 * h), "Team", taper=1.18, bevel=.06)
    k.box((.36 * w, .10, .24 * h), (0, -.24 * w, hip + .44 * h), M, bevel=.03)
    k.cyl(.06, .06, .05, (0, -.29 * w, hip + .44 * h), G, (90, 0, 0), seg=8)
    sh = hip + .60 * h
    for sx in (1, -1):
        k.box((.30 * w, .36 * w, .24 * w), (sx * .40 * w, 0, sh), M, (0, sx * 14, 0), .06)
        k.box((.31 * w, .37 * w, .05), (sx * .41 * w, 0, sh - .08 * w), A, (0, sx * 14, 0), .01)
    top = hip + .66 * h
    helmet(k, top, .95 * w)
    with k.at((0, 0, top + .36 * w)):
        crest(k, base, "Team", .9 * w)
    return sh, (.46 * w, -.36, hip + .28 * h)


def rifle(k, p, ln, s=1.0):
    """Gun pointing forward from p."""
    with k.at(p, s=s):
        k.box((.12, .50, .18), (0, 0, 0), D, bevel=.02)
        k.cyl(.045, .045, ln, (0, -.2, .03), M, (90, 0, 0), seg=6)
        k.cyl(.07, .07, .12, (0, -.2 - ln, .03), A, (90, 0, 0), seg=6)
        k.box((.05, .22, .08), (0, -.05, .14), G, bevel=.01)


def cross(k, loc, s, r=(0, 0, 0)):
    k.box((s, .05, s * .34), loc, "Red", r, 0)
    k.box((s * .34, .05, s), loc, "Red", r, 0)


def tower_shield(k, loc, w, h, r=(0, 0, 0)):
    with k.at(loc, *r):
        k.plate([(-w, -h), (w, -h), (w * 1.08, h * .72), (w * .6, h), (-w * .6, h), (-w * 1.08, h * .72)], .12, M, bevel=.03)
        k.plate([(-w * .72, -h * .78), (w * .72, -h * .78), (w * .78, h * .60), (-w * .78, h * .60)], .16, "Team")
        k.box((w * 1.3, .20, .07), (0, 0, h * .12), A, bevel=.01)
        k.ball(.08, (0, -.10, h * .12), G, 0)


def gear_up(k, role, base, sh, hand, s=1.0):
    hx, hy, hz = hand
    if role == "supporter":
        arm(k, 1, (hx, 0, sh), (hx + .10, hy + .05, hz + .10), D)
        arm(k, -1, (hx, 0, sh), (hx, hy, hz), D)
        with k.at((0, .34, sh - .12), s=s):
            k.box((.62, .34, .62), (0, .08, 0), "Paper", bevel=.05)
            cross(k, (0, .27, .02), .36)
            for sx in (1, -1):
                cross(k, (sx * .32, .08, .02), .26, (0, 0, 90))
        # Flag with the medic cross
        k.cyl(.03, .03, 1.5 * s + .4, (hx + .12, hy + .05, hz - .45), D, seg=6)
        k.plate([(0, 0), (.50, .04), (.50, .36), (0, .40)], .04, "Paper", (hx + .13, hy + .05, hz + .62 + .4 * s))
        cross(k, (hx + .38, hy + .05, hz + .82 + .4 * s), .22)
    elif role == "archer":
        arm(k, 1, (hx, 0, sh), (hx * .55, hy, hz + .16), D)
        arm(k, -1, (hx, 0, sh), (-.02, hy - .22, hz + .18), D, elbow=(-hx * .8, -.25, hz + .1))
        rifle(k, (hx * .45, hy + .06, hz + .22), .44 * s, 1.1)
        exhaust(k, sh - .18, .8)
        k.box((.10, .10, .34), (-.24, .30, sh + .26), A, bevel=.02)
    elif role == "fighter":
        exhaust(k, sh - .12, 1.0)
        arm(k, 1, (hx, 0, sh), (hx + .08, hy, hz + .12), M, .12)
        arm(k, -1, (hx, 0, sh), (hx + .04, hy, hz), M, .12)
        with k.at((hx + .10, hy - .02, hz + .12), rx=16, ry=20):  # chainsword
            k.box((.11, .12, .26), (0, 0, 0), D, bevel=.02)
            k.box((.26, .14, .10), (0, 0, .16), A, bevel=.02)
            k.box((.09, .22, .82 * s), (0, 0, .20 + .41 * s), M, bevel=.02)
            for i in range(6):
                k.cyl(.05, 0, .09, (0, -.11, .30 + i * .125 * s), G, (90, 0, 0), 4)
        for sx in (1, -1):  # stim canisters
            k.cyl(.06, .06, .22, (sx * .13, -.26, sh - .32), G, seg=6)
    else:
        arm(k, 1, (hx, 0, sh), (hx, hy, hz + .05), M, .12)
        arm(k, -1, (hx, 0, sh), (hx, hy, hz + .05), M, .12)
        tower_shield(k, (-hx - .02, hy - .16, hz + .02), .30 * s, .58 * s, (0, 0, 10))
        k.cyl(.035, .035, .5, (hx, hy, hz - .15), D, seg=6)
        k.box((.26, .22, .24), (hx, hy, hz + .42), A, bevel=.05)


def walker_rook(k, role):
    """A tracked fortress on 2x2 squares."""
    z = big_plinth(k, 2, 2)
    with grown(k, z, 2.0, 2.0, 1.48, .22 if role == "archer" else .06):
        walker_body(k, role, z)

    def post(x, y, sx, sy):  # armoured corner posts with lamps
        k.cyl(.34, .28, .95, (x, y, z), M, seg=8)
        k.cyl(.36, .36, .14, (x, y, z + .62), A, seg=8)
        k.box((.52, .52, .16), (x, y, z + 1.02), "Team", bevel=.04)
        for a, b in ((.17, .17), (-.17, .17), (.17, -.17), (-.17, -.17)):
            k.box((.16, .16, .16), (x + a, y + b, z + 1.16), "Team", bevel=.02)
        k.cyl(.10, .10, .06, (x + sx * .28, y, z + .36), G, (0, 90 * sx, 0), 8)
    corners(post, 1.34, 1.34, ((1, 1), (-1, 1)) if role in ("archer", "fighter") else ((1, 1), (-1, 1), (1, -1), (-1, -1)))
    for sx in (1, -1):  # engine deck at the back
        k.cyl(.13, .11, 1.25, (sx * .42, 1.36, z + .35), D, seg=8)
        k.cyl(.15, .15, .10, (sx * .42, 1.36, z + 1.50), A, seg=8)
    k.box((1.5, .55, .62), (0, 1.32, z + .34), M, bevel=.07)
    for i in range(4):
        k.box((1.1, .05, .06), (0, 1.61, z + .18 + i * .11), D, bevel=0)


def walker_body(k, role, z):
    for sx in (1, -1):
        k.box((.28, 1.24, .40), (sx * .50, 0, z + .20), D, bevel=.10)
        for y in (-.4, 0, .4):
            k.cyl(.12, .12, .06, (sx * .66, y, z + .20), A, (0, 90 * sx, 0), 8)
    k.box((.78, .98, .46), (0, 0, z + .50), M, bevel=.07)
    k.box((.80, .80, .72), (0, 0, z + 1.06), "Team", taper=.88, bevel=.06)
    k.box((.40, .10, .12), (0, -.39, z + 1.10), G, bevel=.02)
    k.box((.90, .90, .20), (0, 0, z + 1.50), M, bevel=.04)
    for x in (-.34, 0, .34):
        for y in (-.34, 0, .34):
            if x or y:
                k.box((.20, .20, .22), (x, y, z + 1.70), "Team", bevel=.03)
    if role == "supporter":
        for sx in (1, -1):
            k.box((.30, .52, .40), (sx * .56, .10, z + 1.02), "Paper", bevel=.04)
            cross(k, (sx * .72, .10, z + 1.02), .28, (0, 0, 90))
        k.tube([(0, .2, z + 1.6), (.1, .1, z + 2.2), (.1, -.5, z + 2.45)], [.08, .06, .05], A)
        k.tube([(.1, -.5, z + 2.45), (.1, -.52, z + 2.1)], .015, D)
        k.box((.22, .22, .20), (.1, -.52, z + 2.02), "Wood", bevel=.02)
    elif role == "archer":
        k.cyl(.24, .20, .30, (0, 0, z + 1.60), D, seg=8)
        k.cyl(.16, .13, 1.15, (0, .10, z + 1.96), M, (74, 0, 0), 8)
        k.cyl(.20, .20, .18, (0, -.92, z + 2.24), A, (74, 0, 0), 8)
        k.cyl(.12, .12, .02, (0, -1.10, z + 2.29), G, (74, 0, 0), 8)
    elif role == "fighter":
        k.plate([(-.62, 0), (.62, 0), (.50, .44), (-.50, .44)], .16, A, (0, -.64, z + .06), (-16, 0, 0), .03)
        for i in range(5):
            k.cyl(.08, 0, .24, (-.44 + i * .22, -.70, z + .22), M, (90, 0, 0), 4)
        for sx in (1, -1):
            k.cyl(.12, .12, .5, (sx * .48, -.30, z + 1.05), D, (90, 0, 0), 8)
            k.cyl(.17, 0, .44, (sx * .48, -.62, z + 1.05), M, (90, 0, 0), 6)
        exhaust(k, z + 1.1, 1.2)
    else:
        tower_shield(k, (0, -.62, z + .78), .56, .66)
        for sx in (1, -1):
            tower_shield(k, (sx * .68, 0, z + .92), .42, .50, (0, 0, sx * 90))


def hero(k, base, role):
    if base == "rook":
        return walker_rook(k, role)
    if base == "knight":
        z = big_plinth(k, 1, 2)
        with grown(k, z, 1.25, 1.6, 1.25, .14):
            horse(k, M, A, D, G, z)
            k.box((.52, .50, .16), (0, .14, z + 1.00), "Team", bevel=.04)
        for sx in (1, -1):  # barding and saddle bags
            k.box((.08, 1.05, .52), (sx * .36, .72, z + 1.02), "Team", (0, sx * -8, 0), .03)
            k.box((.09, 1.08, .09), (sx * .39, .72, z + .78), A, (0, sx * -8, 0), .02)
            k.box((.10, .62, .40), (sx * .36, -.62, z + 1.10), M, (16, sx * -8, 0), .04)
            k.box((.20, .42, .34), (sx * .44, 1.02, z + 1.22), D, bevel=.05)
        k.box((.60, .52, .20), (0, 1.02, z + 1.36), M, bevel=.05)
        k.cyl(.13, .13, .66, (-.33, 1.02, z + 1.56), "Paper", (0, 90, 0), 8)
        with k.at((0, .24, z + .925), s=1.0):
            k.box((.42, .32, .52), (0, 0, .66), "Team", taper=1.2, bevel=.06)
            for sx in (1, -1):
                k.tube([(sx * .16, 0, .42), (sx * .40, -.14, .30), (sx * .40, -.10, 0)], [.13, .11, .09], M)
                k.box((.28, .34, .22), (sx * .38, 0, .86), M, (0, sx * 14, 0), .05)
            helmet(k, .94, .95)
            with k.at((0, .04, 1.30)):
                k.plate([(-.26, 0), (.20, 0), (.10, .26), (-.20, .20)], .07, "Team", r=(0, 0, 90))
            gear_up(k, role, base, .86, (.46, -.34, .56), .9)
        return
    z = plinth(k, {"pawn": .62, "bishop": .68, "queen": .74, "king": .78}[base])
    w, h = {"pawn": (.88, .92), "bishop": (.96, 1.16), "queen": (1.0, 1.28), "king": (1.16, 1.32)}[base]
    sh, hand = soldier(k, base, z, w, h)
    gear_up(k, role, base, sh, hand, w)
    if base == "king":
        for sx in (1, -1):
            k.box((.34, .40, .10), (sx * .48, 0, sh + .17), "Gold", (0, sx * 14, 0), .03)
    if base == "bishop":  # scholar's data slate
        k.box((.30, .05, .22), (0, -.30, z + .98), G, (20, 0, 0), .01)


ALL = make_all(hero)
