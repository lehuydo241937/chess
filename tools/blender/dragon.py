"""Dragon Soul: lacquered armour, silk, horns and fire."""
from hero import *

M, A, G, J = "DragonMain", "DragonAccent", "DragonGlow", "Jade"


def horns(k, z, s=1.0, mat=A):
    for sx in (1, -1):
        k.tube([(sx * .13 * s, .02, z), (sx * .28 * s, .10 * s, z + .12 * s), (sx * .32 * s, .06 * s, z + .34 * s)], [.055 * s, .045 * s, .01], mat)


def lamellar(k, w, z0, z1, loc_y=0.0, rows=3):
    """Skirt of overlapping plates."""
    for r in range(rows):
        t = r / rows
        z = z1 + (z0 - z1) * (t + .5 / rows)
        rad = w * (.62 + .34 * t)
        for i in range(8):
            a = math.tau * (i + (r % 2) * .5) / 8
            k.box((rad * .80, .06, (z1 - z0) / rows * 1.25), (math.cos(a) * rad, math.sin(a) * rad * .9 + loc_y, z), "Team" if (i + r) % 2 else M, (-10, 0, math.degrees(a) + 90), .02)


def roof(k, z, rad, h, mat=M):
    """Pagoda roof with turned-up corners."""
    k.cyl(rad * 1.30, rad * .45, h, (0, 0, z), mat, seg=4)
    k.box((rad * 1.92, rad * 1.92, .06), (0, 0, z + .01), A, bevel=.01)
    for sx in (1, -1):
        for sy in (1, -1):
            k.tube([(sx * rad * .86, sy * rad * .86, z + .04), (sx * rad * 1.04, sy * rad * 1.04, z + .10), (sx * rad * 1.10, sy * rad * 1.10, z + .26)], [.05, .04, .01], A)


def face(k, loc, s, mask=False):
    x, y, z = loc
    k.ball(.19 * s, loc, "Paper" if not mask else A, 1, (1, 1, 1.12))
    for sx in (1, -1):
        k.box((.07 * s, .04, .03 * s), (sx * .075 * s, y - .18 * s, z + .03 * s), G, (0, sx * -14, 0), 0)


def body(k, base, z, w, h):
    hip = z + .50 * h
    robe = base in ("bishop", "queen")
    if robe:
        k.lathe([(.46 * w, z + .02), (.38 * w, z + .30 * h), (.23 * w, hip + .10)], "Team" if base == "queen" else M, seg=9)
        k.ring(.45 * w, .06, (0, 0, z + .06), A, seg=9, h=.08)
        k.box((.17 * w, .05, .52 * h), (0, -.35 * w, z + .30 * h), A if base == "queen" else "Team", (-13, 0, 0), .01)
    else:
        for sx in (1, -1):
            leg(k, sx, (.14 * w, 0, hip), (.19 * w, 0, z), M, .11 * w, A)
        lamellar(k, .42 * w, hip - .24 * h, hip + .12, rows=2 if base != "king" else 3)
    k.ring(.24 * w, .10, (0, 0, hip + .13), A, seg=8, h=.09)
    k.box((.44 * w, .32 * w, .46 * h), (0, 0, hip + .36 * h), "Team", taper=1.16, bevel=.06)
    k.plate([(-.14 * w, .13), (.14 * w, .13), (.10 * w, -.10), (0, -.18), (-.10 * w, -.10)], .06, A, (0, -.21 * w, hip + .40 * h), (4, 0, 0), .01)
    sh = hip + .55 * h
    for sx in (1, -1):
        for i in range(3):
            k.box((.30 * w, .34 * w, .07), (sx * (.36 + i * .045) * w, 0, sh + .05 - i * .10 * w), M if i % 2 == 0 else A, (0, sx * (20 + i * 12), 0), .02)
    if base in ("queen", "king"):  # flowing cape
        k.plate([(-.26 * w, 0), (.26 * w, 0), (.50 * w, -.95 * h), (0, -1.02 * h), (-.50 * w, -.95 * h)], .05, M, (0, .24 * w, sh + .04), (12, 0, 0))
    hz = hip + .78 * h
    face(k, (0, -.01, hz), w)
    if base == "bishop":  # sage hat, split like a mitre
        k.cyl(.40 * w, .06, .24, (0, 0, hz + .10 * w), "Wood", seg=9)
        with k.at((0, 0, hz + .22 * w)):
            crest(k, base, "Team", .72 * w)
        k.tube([(0, -.16 * w, hz - .12), (.02, -.24 * w, hz - .32), (0, -.22 * w, hz - .50)], [.07, .05, .01], "Paper")
    else:
        k.lathe([(.23 * w, hz + .02), (.24 * w, hz + .10), (.13 * w, hz + .24 * w)], M, seg=8)
        horns(k, hz + .14 * w, w)
        with k.at((0, 0, hz + .20 * w)):
            crest(k, base, "Team", .86 * w)
    return sh, (.46 * w, -.34, hip + .26 * h)


def flame(k, loc, s=1.0):
    x, y, z = loc
    k.lathe([(.05 * s, 0), (.13 * s, .10 * s), (.09 * s, .24 * s), (.01, .44 * s)], G, loc, seg=6)


def bow(k, loc, s):
    with k.at(loc, s=s):
        k.tube([(0, .12, .62), (0, -.08, .46), (0, -.17, .16), (0, -.13, 0), (0, -.17, -.16), (0, -.08, -.46), (0, .12, -.62)], [.015, .035, .045, .04, .045, .035, .015], A)
        k.tube([(0, .12, .62), (0, .26, 0), (0, .12, -.62)], .010, "Paper", 4)
        k.tube([(0, .26, 0), (0, -.36, 0)], .018, "Wood", 4)
    flame(k, (loc[0], loc[1] - .42 * s, loc[2] - .10 * s), .8 * s)


def scale_shield(k, loc, r, rz=0):
    with k.at(loc, 0, 0, rz):
        k.cyl(r, r * .82, .12, (0, .02, 0), A, (90, 0, 0), 10)
        k.cyl(r * .86, r * .60, .12, (0, -.05, 0), J, (90, 0, 0), 10)
        for i in range(6):
            a = math.tau * i / 6
            k.cyl(.07, 0, .10, (math.cos(a) * r * .62, -.11, math.sin(a) * r * .62), A, (90, 0, 0), 4)
        k.ball(r * .24, (0, -.16, 0), G, 0)


def gear_up(k, role, sh, hand, s):
    hx, hy, hz = hand
    if role == "supporter":  # lantern staff and floating jade
        arm(k, 1, (hx - .06, 0, sh), (hx + .06, hy, hz + .16), M, .09 * s)
        arm(k, -1, (hx - .06, 0, sh), (hx * .6, hy - .10, hz + .12), M, .09 * s)
        x, y = hx + .06, hy
        k.tube([(x, y, hz - .62 * s), (x, y, hz + .92 * s), (x, y - .10, hz + 1.10 * s), (x, y - .30, hz + 1.10 * s)], .035, "Wood")
        k.cyl(.13 * s, .09 * s, .06, (x, y - .30, hz + .98 * s), A, seg=6)
        k.ball(.13 * s, (x, y - .30, hz + .86 * s), G, 1, (1, 1, 1.1))
        k.ball(.13 * s, (-hx * .6, hy - .22, hz + .34), J, 1)
        k.ring(.20 * s, .025, (-hx * .6, hy - .22, hz + .34), A, (24, 0, 0), 10)
    elif role == "archer":
        arm(k, -1, (hx - .06, 0, sh), (hx * .42, hy - .24, sh - .06), M, .09 * s, elbow=(-hx * .9, -.24, sh - .16))
        arm(k, 1, (hx - .06, 0, sh), (.05, hy + .04, sh - .06), M, .09 * s, elbow=(hx * 1.15, -.06, sh - .06))
        bow(k, (-hx * .40, hy - .16, sh - .04), .92 * s)
        k.box((.18, .16, .50), (.12, .30, sh - .06), "Wood", (0, 24, 0), .03)
        for i in range(3):
            k.box((.03, .03, .20), (.20 + i * .05, .30, sh + .28), G, (0, 24, 0), 0)
    elif role == "fighter":  # dragon-claw gauntlets
        for sx in (1, -1):
            arm(k, sx, (hx - .06, 0, sh), (hx + .02, hy - .06, hz + (.26 if sx > 0 else .02)), M, .11 * s)
            hh = hz + (.26 if sx > 0 else .02)
            k.box((.24 * s, .24 * s, .20 * s), (sx * (hx + .02), hy - .10, hh), A, bevel=.05)
            for t in (-1, 0, 1):
                k.tube([(sx * (hx + .02) + t * .08 * s, hy - .20, hh + .05), (sx * (hx + .02) + t * .09 * s, hy - .42, hh + .16 * s), (sx * (hx + .02) + t * .09 * s, hy - .58, hh + .06 * s)], [.045 * s, .035 * s, .005], G, 5)
    else:
        arm(k, 1, (hx - .06, 0, sh), (hx, hy, hz + .06), M, .11 * s)
        arm(k, -1, (hx - .06, 0, sh), (hx, hy, hz + .06), M, .11 * s)
        scale_shield(k, (-hx + .02, hy - .16, hz + .08), .46 * s, 8)
        k.cyl(.035, .035, 1.1 * s, (hx, hy, hz - .5 * s), "Wood", seg=6)
        k.ball(.15 * s, (hx, hy, hz + .66 * s), J, 1)


def drake(k, z):
    """The knight's mount: a small wingless dragon."""
    k.tube([(0, .86, z + .34), (0, .60, z + .52), (0, .22, z + .70), (0, -.20, z + .72), (0, -.44, z + 1.02), (0, -.52, z + 1.34)], [.03, .14, .27, .27, .19, .15], M, 8)
    k.box((.28, .50, .22), (0, -.72, z + 1.38), M, (14, 0, 0), .06, .8)
    k.box((.20, .34, .08), (0, -.70, z + 1.22), A, (24, 0, 0), .02)
    with k.at((0, -.56, z + 1.44)):
        horns(k, 0, .8)
    for sx in (1, -1):
        k.ball(.045, (sx * .13, -.76, z + 1.46), G, 0)
        for y in (-.24, .42):
            k.tube([(sx * .20, y, z + .62), (sx * .34, y + .06, z + .38), (sx * .28, y - .04, z + .08)], [.12, .09, .07], M)
            k.box((.16, .24, .09), (sx * .28, y - .08, z + .05), A, bevel=.02)
    for i in range(5):
        k.cyl(.06, 0, .20, (0, .66 - i * .15 if i < 3 else -.36 - (i - 3) * .06, z + (.62 + i * .10 if i < 3 else 1.0 + (i - 3) * .26)), A, (-28, 0, 0), 4)


def hero(k, base, role):
    if base == "knight":
        z = big_plinth(k, 1, 2)
        with grown(k, z, 1.25, 1.55, 1.25, .02):
            drake(k, z)
        # A long tail with a burning tip, and barding over the haunches
        k.tube([(0, 1.02, z + .66), (.12, 1.34, z + .46), (.34, 1.56, z + .54), (.36, 1.62, z + .92)], [.19, .14, .09, .04], M, 7)
        flame(k, (.36, 1.60, z + .92), .9)
        for sx in (1, -1):
            for i in range(3):
                k.box((.10, .34, .44), (sx * (.36 - i * .02), .30 + i * .30, z + .92 - i * .05), "Team" if i % 2 == 0 else A, (0, sx * -12, 0), .03)
            k.box((.10, .40, .34), (sx * .33, -.50, z + 1.04), "Team", (22, sx * -10, 0), .03)
        with k.at((0, .16, z + .525), s=.98):
            for sx in (1, -1):
                k.tube([(sx * .16, 0, .62), (sx * .40, -.10, .46), (sx * .38, -.04, .10)], [.12, .10, .08], "Team")
            k.ring(.24, .10, (0, 0, .66), A, seg=8, h=.09)
            k.box((.42, .30, .46), (0, 0, .92), "Team", taper=1.16, bevel=.06)
            for sx in (1, -1):
                for i in range(2):
                    k.box((.30, .32, .07), (sx * (.34 + i * .05), 0, 1.13 - i * .10), M if i == 0 else A, (0, sx * (20 + i * 12), 0), .02)
            face(k, (0, 0, 1.34), .95)
            k.lathe([(.22, 1.36), (.23, 1.44), (.12, 1.58)], M, seg=8)
            horns(k, 1.46, .9)
            k.plate([(-.24, 0), (.16, 0), (.06, .28), (-.22, .22)], .06, "Team", (0, .04, 1.52), (0, 0, 90))
            gear_up(k, role, 1.08, (.44, -.32, .78), .9)
        return
    if base == "rook":  # walking pagoda-golem
        z = big_plinth(k, 2, 2)

        def lantern(x, y, sx, sy):  # stone lanterns around the shrine
            k.box((.44, .44, .16), (x, y, z + .08), "Stone", bevel=.04)
            k.cyl(.11, .09, .52, (x, y, z + .14), "Stone", seg=6)
            k.box((.36, .36, .30), (x, y, z + .80), A, bevel=.04)
            k.box((.24, .40, .20), (x, y, z + .80), G, bevel=.02)
            k.box((.40, .24, .20), (x, y, z + .80), G, bevel=.02)
            with k.at((x, y, 0)):
                roof(k, z + .95, .30, .20)
        corners(lantern, 1.36, 1.36)
        for i in range(3):
            k.box((1.0 - i * .14, .24, .12), (0, -1.62 + i * .22, z + .05 + i * .11), "Stone", bevel=.02)
        for sx in (1, -1):  # dragons coiled around the pillars
            k.tube([(sx * 1.30, .62, z + .10), (sx * 1.46, .10, z + .34), (sx * 1.28, -.42, z + .66), (sx * 1.36, -.10, z + 1.10), (sx * 1.30, -.58, z + 1.42)], [.05, .14, .16, .14, .11], J, 7)
            k.box((.22, .38, .20), (sx * 1.30, -.76, z + 1.46), J, (12, 0, 0), .05, .8)
            with k.at((sx * 1.30, -.60, z + 1.54)):
                horns(k, 0, .7)
        with grown(k, z, 1.62, 1.62, 1.46, .10):
            pagoda(k, base, role, z)
        return
    z = plinth(k, {"pawn": .62, "bishop": .68, "queen": .74, "king": .78}[base])
    w, h = {"pawn": (.88, .90), "bishop": (.98, 1.10), "queen": (1.0, 1.24), "king": (1.16, 1.26)}[base]
    sh, hand = body(k, base, z, w, h)
    gear_up(k, role, sh, hand, w)


def pagoda(k, base, role, z):
    """The walking shrine itself."""
    for sx in (1, -1):
        k.box((.32, .46, .36), (sx * .30, 0, z + .18), A, bevel=.06)
    k.box((.96, .84, .74), (0, 0, z + .70), "Team", bevel=.07)
    for sx in (1, -1):
        k.box((.09, .90, .78), (sx * .40, 0, z + .70), M, bevel=.02)
    k.box((.34, .08, .42), (0, -.42, z + .66), G, bevel=.02)
    k.box((.44, .06, .08), (0, -.44, z + .92), A, bevel=.01)
    roof(k, z + 1.08, .62, .30)
    k.box((.62, .58, .36), (0, 0, z + 1.50), "Team", bevel=.05)
    for sx in (1, -1):
        k.box((.12, .05, .07), (sx * .14, -.30, z + 1.54), G, (0, sx * -14, 0), 0)
    roof(k, z + 1.68, .44, .22)
    with k.at((0, 0, z + 1.92)):
        crest(k, base, "Team", .82)
    gear_up(k, role, z + 1.0, (.64, -.40, z + .62), 1.12)


ALL = make_all(hero)
