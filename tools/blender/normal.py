"""The plain chess set: turned wood with crisp collars."""
from kit import *


def foot(k, rad, body):
    """Plinth and the turned skirt every piece grows out of."""
    h = plinth(k, rad)
    k.lathe([(rad * .74, h), (rad * .78, h + .04), (rad * .70, h + .10), (rad * .60, h + .12), (rad * .62, h + .16), (body, h + .30)], seg=20)
    k.ring(rad * .64, .035, (0, 0, h + .135), "Gold", seg=20, h=.03)
    return h


def collar(k, z, r, trim=True):
    k.lathe([(r * .62, z - .06), (r, z), (r * 1.04, z + .035), (r * .96, z + .07), (r * .60, z + .12)], seg=20)
    if trim:
        k.ring(r * .80, .03, (0, 0, z + .085), "Gold", seg=20, h=.03)


def pawn(k):
    h = foot(k, .60, .27)
    k.lathe([(.27, h + .28), (.20, h + .48), (.165, h + .72), (.19, h + .84)], seg=18)
    collar(k, h + .86, .30)
    k.lathe([(.16, h + .94), (.20, h + 1.0)], seg=16)
    k.ball(.30, (0, 0, h + 1.22), sub=2)


def rook(k):
    h = foot(k, .70, .42)
    k.lathe([(.44, h + .26), (.38, h + .50), (.36, h + 1.02), (.40, h + 1.14)], seg=20)
    for i in range(3):  # courses of stone
        for j in range(8):
            a = math.tau * (j + .5 * (i % 2)) / 8
            k.box((.20, .05, .15), (math.cos(a) * (.392 - i * .008), math.sin(a) * (.392 - i * .008), h + .50 + i * .19), "Team", (0, 0, math.degrees(a) + 90), .015)
    collar(k, h + 1.16, .50)
    k.lathe([(.42, h + 1.26), (.52, h + 1.36), (.54, h + 1.52), (.46, h + 1.52), (.44, h + 1.44)], seg=20)
    with k.whole():
        for i in range(6):
            a = math.tau * (i + .5) / 6
            k.box((.17, .32, .24), (math.cos(a) * .455, math.sin(a) * .455, h + 1.62), "Team", (0, 0, math.degrees(a)), .03)
    k.cyl(.44, .44, .03, (0, 0, h + 1.44), "Dark", seg=20)


def knight_head(k, mat="Team", mane="Team"):
    """Horse head and arched neck, about 1.4 tall, standing on the origin and looking along -Y."""
    # Neck: a stack of ovals leaning back, then curling forward
    path = [((0, .06, .0), .36, .44), ((0, .12, .24), .30, .41), ((0, .17, .50), .255, .37), ((0, .15, .76), .22, .33), ((0, .04, 1.00), .20, .28), ((0, -.10, 1.12), .175, .22)]
    n = 14
    with k.whole():
        rings = []
        for (x, y, z), a, b in path:
            rings.append([k.bm.verts.new((x + math.cos(math.tau * i / n) * a, y + math.sin(math.tau * i / n) * b, z)) for i in range(n)])
        for u, v in zip(rings, rings[1:]):
            for i in range(n):
                k.bm.faces.new((u[i], u[(i + 1) % n], v[(i + 1) % n], v[i]))
        k.bm.faces.new(list(reversed(rings[0])))
        k.bm.faces.new(rings[-1])
        k._finish([v for r in rings for v in r], mat, (0, 0, 0), (0, 0, 0))
    k.ball(.215, (0, -.10, 1.08), mat, 2, (.88, 1.12, .92))
    k.tube([(0, -.14, 1.08), (0, -.36, .97), (0, -.58, .82), (0, -.66, .76)], [.185, .155, .125, .105], mat, 12)  # muzzle
    k.box((.17, .34, .07), (0, -.38, .80), mat, (34, 0, 0), .03)  # jaw
    k.ball(.13, (0, -.12, .94), mat, 1, (1.45, 1.2, 1.1))  # cheeks
    for sx in (1, -1):
        k.lathe([(.060, -.04), (.070, .05), (.045, .12), (.004, .19)], mat, (sx * .095, .02, 1.22), (-8, sx * 14, 0), 9)
        k.ball(.038, (sx * .165, -.22, 1.10), "Dark", 1)
        k.box((.05, .14, .03), (sx * .155, -.21, 1.16), mat, (26, 0, sx * -8), .012)
        k.ball(.024, (sx * .065, -.735, .79), "Dark", 1)
    for i in range(8):  # mane in overlapping locks
        t = i / 7
        a = math.radians(84 - 96 * t)
        y, z = .10 + math.sin(math.radians(20 + 118 * t)) * .42 - .10 * t, .16 + 1.10 * t
        k.box((.10, .20, .24), (0, y, z), mane, (16 + 52 * t * t, 0, 0), .035)


def knight(k):
    h = foot(k, .68, .40)
    collar(k, h + .30, .46)
    with k.at((0, .02, h + .38), s=1.08):
        knight_head(k)


def bishop(k):
    h = foot(k, .64, .30)
    k.lathe([(.30, h + .28), (.215, h + .52), (.165, h + .90), (.19, h + 1.10)], seg=18)
    collar(k, h + 1.12, .36)
    collar(k, h + 1.27, .26, False)
    k.lathe([(.15, h + 1.34), (.27, h + 1.46), (.315, h + 1.62), (.27, h + 1.84), (.15, h + 2.04), (.06, h + 2.14)], seg=20)
    k.ball(.085, (0, 0, h + 2.20), sub=2)
    k.box((.07, .46, .30), (.15, -.12, h + 1.82), "Dark", (0, 35, 0), 0)


def crown_body(k, h, tall, neck):
    k.lathe([(.36, h + .28), (.25, h + .62), (.195, h + tall * .72), (.225, h + tall)], seg=20)
    collar(k, h + tall + .02, .44)
    collar(k, h + tall + .18, neck)


def queen(k):
    h = foot(k, .70, .36)
    crown_body(k, h, 1.24, .30)
    z = h + 1.54
    k.lathe([(.19, z), (.27, z + .16), (.39, z + .44), (.41, z + .50), (.33, z + .50), (.28, z + .42)], seg=24)
    with k.whole():
        for i in range(9):
            a = math.tau * (i + .5) / 9
            k.lathe([(.075, 0), (.06, .10), (.004, .24)], "Team", (math.cos(a) * .365, math.sin(a) * .365, z + .46), (0, 14, math.degrees(a)), 7)
    k.ring(.36, .03, (0, 0, z + .36), "Gold", seg=24, h=.04)
    k.lathe([(.30, z + .42), (.20, z + .56), (.06, z + .62)], seg=18)
    k.ball(.12, (0, 0, z + .70), sub=2)


def king(k):
    h = foot(k, .74, .39)
    crown_body(k, h, 1.36, .33)
    z = h + 1.66
    k.lathe([(.21, z), (.29, z + .16), (.42, z + .46), (.43, z + .53), (.36, z + .58), (.20, z + .66), (.07, z + .70)], seg=24)
    k.ring(.385, .035, (0, 0, z + .36), "Gold", seg=24, h=.05)
    for i in range(8):
        a = math.tau * i / 8
        k.ball(.035, (math.cos(a) * .425, math.sin(a) * .425, z + .47), "Gold", 1)
    with k.whole():
        k.plate([(-.05, 0), (.05, 0), (.075, .20), (.20, .17), (.20, .33), (.075, .30), (.085, .50), (-.085, .50), (-.075, .30), (-.20, .33), (-.20, .17), (-.075, .20)], .11, "Team", (0, 0, z + .68), bevel=.02)


ALL = {"pawn": pawn, "rook": rook, "knight": knight, "bishop": bishop, "queen": queen, "king": king}
