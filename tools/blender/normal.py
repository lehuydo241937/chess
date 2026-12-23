"""The plain chess set."""
from kit import *


def pawn(k):
    h = plinth(k, .60)
    k.lathe([(.40, h), (.26, h + .25), (.20, h + .75), (.32, h + .85), (.32, h + .93), (.18, h + 1.0)], seg=8)
    k.ball(.31, (0, 0, h + 1.2))


def rook(k):
    h = plinth(k, .70)
    k.box((.92, .92, 1.25), (0, 0, h + .62), taper=.82, bevel=.06)
    k.box((1.06, 1.06, .36), (0, 0, h + 1.38), bevel=.05)
    for x in (-.4, 0, .4):
        for y in (-.4, 0, .4):
            if x or y:
                k.box((.24, .24, .24), (x, y, h + 1.66), bevel=.03)


def knight_head(k, mat="Team", mane="Team"):
    """Horse head and neck, about 1.3 tall, standing on the origin."""
    k.plate([(-.44, 0), (.40, 0), (.42, .45), (.30, .95), (.12, 1.30), (-.10, 1.36), (-.62, 1.02), (-.70, .82), (-.60, .68), (-.38, .70), (-.18, .78), (-.30, .45)], .40, mat, r=(0, 0, 90), bevel=.05)
    for sx in (1, -1):
        k.cyl(.09, .0, .26, (sx * .11, .02, 1.28), mat, seg=4)
        k.ball(.05, (sx * .21, -.22, 1.05), "Dark", 0)
    for i in range(4):
        k.box((.12, .20, .28), (0, .40 - i * .055, .28 + i * .29), mane, (18 + i * 6, 0, 0), .03)


def knight(k):
    h = plinth(k, .68)
    k.cyl(.50, .40, .16, (0, 0, h), seg=10)
    with k.at((0, .02, h + .12), s=1.12):
        knight_head(k)


def bishop(k):
    h = plinth(k, .64)
    k.lathe([(.44, h), (.28, h + .30), (.20, h + 1.05), (.36, h + 1.15), (.36, h + 1.24), (.20, h + 1.32)], seg=8)
    k.lathe([(.18, h + 1.30), (.33, h + 1.52), (.29, h + 1.80), (.10, h + 2.10), (.02, h + 2.16)], seg=8)
    k.ball(.09, (0, 0, h + 2.20), sub=0)
    k.box((.09, .5, .34), (.17, -.12, h + 1.82), "Dark", (0, 35, 0), 0)


def queen(k):
    h = plinth(k, .70)
    k.lathe([(.50, h), (.32, h + .35), (.22, h + 1.25), (.42, h + 1.36), (.42, h + 1.46), (.24, h + 1.54), (.42, h + 2.0), (.30, h + 2.02)], seg=8)
    for i in range(8):
        a = math.tau * (i + .5) / 8
        k.cyl(.09, .0, .28, (math.cos(a) * .36, math.sin(a) * .36, h + 1.96), seg=4)
    k.ball(.17, (0, 0, h + 2.14))


def king(k):
    h = plinth(k, .74)
    k.lathe([(.54, h), (.36, h + .35), (.26, h + 1.35), (.46, h + 1.47), (.46, h + 1.58), (.28, h + 1.66), (.44, h + 2.12), (.40, h + 2.2), (.12, h + 2.32)], seg=8)
    k.box((.13, .13, .52), (0, 0, h + 2.55), bevel=.03)
    k.box((.38, .13, .13), (0, 0, h + 2.60), bevel=.03)


ALL = {"pawn": pawn, "rook": rook, "knight": knight, "bishop": bishop, "queen": queen, "king": king}
