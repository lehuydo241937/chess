"""Shared pieces of hero anatomy. The crest keeps the chess piece readable."""
from kit import *

BASES = ["pawn", "rook", "knight", "bishop", "queen", "king"]
ROLES = ["supporter", "archer", "fighter", "tanker"]


def crest(k, base, mat="Team", s=1.0):
    """Chess emblem worn on top of the head; origin is the top of the head."""
    with k.at(s=s):
        if base == "pawn":
            k.ball(.13, (0, 0, .10), mat, 0)
        elif base == "rook":
            k.box((.50, .50, .14), (0, 0, .05), mat, bevel=.02)
            for x in (-.18, .18):
                for y in (-.18, .18):
                    k.box((.14, .14, .16), (x, y, .19), mat, bevel=.02)
        elif base == "bishop":
            k.lathe([(.14, -.02), (.24, .14), (.20, .32), (.02, .56)], mat, seg=6)
            k.box((.06, .30, .24), (.10, -.10, .32), "Dark", (0, 32, 0), 0)
        elif base == "queen":
            k.ring(.24, .06, (0, 0, .05), mat, seg=8, h=.10)
            for i in range(8):
                a = math.tau * (i + .5) / 8
                k.cyl(.06, 0, .26, (math.cos(a) * .24, math.sin(a) * .24, .08), mat, seg=4)
            k.ball(.09, (0, 0, .16), mat, 0)
        elif base == "king":
            k.ring(.26, .07, (0, 0, .05), mat, seg=8, h=.14)
            k.lathe([(.22, .08), (.25, .20), (.05, .32)], mat, seg=8)
            k.box((.08, .08, .36), (0, 0, .46), mat, bevel=.02)
            k.box((.26, .08, .08), (0, 0, .50), mat, bevel=.02)


def arm(k, sx, shoulder, hand, mat, r=.10, elbow=None, hand_mat=None):
    """Two-segment arm; coordinates are given for the right side and mirrored by sx."""
    a = (shoulder[0] * sx, shoulder[1], shoulder[2])
    b = (hand[0] * sx, hand[1], hand[2])
    e = elbow or ((a[0] + b[0]) / 2 + sx * .10, (a[1] + b[1]) / 2 + .10, (a[2] + b[2]) / 2 - .08)
    k.tube([a, e, b], [r, r * .95, r * .8], mat)
    k.ball(r * 1.15, b, hand_mat or mat, 0)


def leg(k, sx, hip, foot, mat, r=.13, boot="Dark"):
    a = (hip[0] * sx, hip[1], hip[2])
    f = (foot[0] * sx, foot[1], foot[2])
    k.tube([a, ((a[0] + f[0]) / 2, (a[1] + f[1]) / 2 - .07, (a[2] + f[2]) / 2), (f[0], f[1], f[2] + .1)], [r, r * .9, r * .8], mat)
    k.box((r * 2, r * 3, .14), (f[0], f[1] - .05, f[2] + .07), boot, bevel=.03)


def horse(k, body, trim, legs, eye="Dark", z=.24):
    """Mount standing on z. Back height is about z + 1.0."""
    k.box((.46, 1.05, .46), (0, .10, z + .74), body, bevel=.10)
    for sx in (1, -1):
        for y in (-.30, .48):
            k.tube([(sx * .16, y, z + .62), (sx * .18, y + .05, z + .34), (sx * .18, y, z + .04)], [.12, .08, .08], legs)
            k.box((.17, .20, .10), (sx * .18, y - .02, z + .05), "Dark", bevel=.02)
    k.tube([(0, -.32, z + .85), (0, -.50, z + 1.15), (0, -.56, z + 1.38)], [.23, .18, .15], body)
    k.box((.24, .50, .25), (0, -.72, z + 1.36), body, (18, 0, 0), .05)
    for sx in (1, -1):
        k.cyl(.06, 0, .20, (sx * .09, -.52, z + 1.46), body, seg=4)
        k.ball(.045, (sx * .13, -.72, z + 1.42), eye, 0)
    for i in range(3):
        k.box((.09, .16, .22), (0, -.34 + i * .06, z + 1.38 - i * .16), trim, (-28, 0, 0), .02)
    k.tube([(0, .62, z + .85), (0, .80, z + .70), (0, .82, z + .35)], [.09, .09, .02], trim)


def make_all(faction):
    """{"pawn_supporter": fn, ...} from faction.body(k, base, role)."""
    return {"%s_%s" % (b, r): (lambda k, b=b, r=r: faction(k, b, r)) for b in BASES for r in ROLES}
