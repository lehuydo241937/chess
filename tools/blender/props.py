"""Things that only appear in the transformation scenes. The dragon and the tentacle are
built straight; the game bends them along a path."""
import dragon
import kit
from hero import *

LONG = 7.0  # the serpent, from its neck to the tip of its tail


def girth(t):
    """Radius of the serpent at t: 0 is the neck, 1 the tip of the tail."""
    return .30 * (.50 + .50 * min(1, t * 6)) * (1 - max(0, t - .35) / .65 * .92)


def serpent(k):
    """Long dragon of the east. Its head looks along -Y, its body follows along +Y."""
    n = 64
    k.lathe([(girth(i / n), i / n * LONG) for i in range(n + 1)], "DragonMain", (0, 0, 0), (-90, 0, 0), 8)
    for i in range(46):  # belly
        t = .01 + i / 46 * .93
        r = girth(t)
        k.box((r * 1.25, LONG / 46 * 1.12, r * .5), (0, t * LONG, -r * .74), "Paper", (4, 0, 0), .02)
    for i in range(52):  # crest along the back
        t = .005 + i / 52 * .96
        r = girth(t)
        k.cyl(.075 + r * .10, 0, .20 + r * .75, (0, t * LONG, r * .80), "DragonAccent" if i % 2 else "Fire", (-52, 0, 0), 4)
    for row in range(40):  # scales on the flanks
        t = .02 + row / 40 * .80
        r = girth(t)
        for sx in (1, -1):
            for a in (12, 52):
                q = math.radians(a + (20 if row % 2 else 0))
                k.plate([(-r * .30, 0), (0, r * .44), (r * .30, 0), (0, -r * .34)], .03, "DragonAccent" if (row + a // 40) % 3 == 0 else "DragonDeep", (sx * math.cos(q) * r, t * LONG, math.sin(q) * r), (0, 90 - a if sx > 0 else a - 90, sx * 90), .0)
    with k.at((0, .02, .02), s=1.45):
        dragon.dragon_head(k, 1, "DragonMain", True, 34)
    for i in range(9):  # mane
        a = math.pi * i / 8
        k.tube([(math.cos(a) * .20, .06, math.sin(a) * .20 + .04), (math.cos(a) * .40, .30, math.sin(a) * .40 + .08), (math.cos(a) * .44, .66, math.sin(a) * .48 + .02), (math.cos(a) * .34, .98, math.sin(a) * .40)], [.075, .07, .045, .004], ("Fire", "DragonGlow", "DragonAccent")[i % 3], 5)
    for y, front in ((.95, True), (3.0, False)):
        r = girth(y / LONG)
        for sx in (1, -1):
            k.tube([(sx * r * .7, y, -.04), (sx * (r + .28), y + .10, -.14), (sx * (r + .30), y - .20, -.40)], [.12, .10, .065], "DragonMain", 7)
            for t in (-1, 0, 1):
                k.tube([(sx * (r + .30) + t * .05, y - .20, -.38), (sx * (r + .30) + t * .10, y - .38, -.44), (sx * (r + .30) + t * .11, y - .46, -.58)], [.045, .035, .003], "DragonAccent", 5)
            k.cyl(.07, 0, .34, (sx * (r + .26), y + .12, -.12), "Fire", (-70, 0, sx * 14), 4)
    for i in range(7):  # burning tail
        a = math.tau * i / 7
        k.tube([(0, LONG * .95, 0), (math.cos(a) * .22, LONG * 1.0, math.sin(a) * .22), (math.cos(a) * .16, LONG * 1.08, math.sin(a) * .16)], [.05, .06, .003], "Fire" if i % 2 else "DragonGlow", 5)


def tentacle(k):
    """Stands on the origin, 3 tall; the suckers look along -Y."""
    n, tall = 40, 3.0
    k.lathe([(.20 * (1 - (i / n) ** 1.25) + .012, i / n * tall) for i in range(n + 1)], "EldMain", seg=8)
    for i in range(20):
        t = .05 + i / 20 * .86
        r = .20 * (1 - t ** 1.25) + .012
        for sx in (1, -1):
            k.lathe([(r * .36, 0), (r * .42, r * .12), (r * .22, r * .10), (r * .16, .0)], "EldFlesh", (sx * r * .42, -r * .84, t * tall), (90, 0, sx * -26), 8)
    for i in range(7):
        t = .10 + i / 7 * .72
        r = .20 * (1 - t ** 1.25)
        k.ball(r * .42, ((1 if i % 2 else -1) * r * .55, r * .66, t * tall), "EldGlow", 0)


def stones(k):
    """Five standing stones with glowing signs, around a space 1 wide."""
    for i in range(5):
        a = math.tau * (i + .5) / 5
        with k.kind("body", join=True), k.at((math.cos(a) * 1.0, math.sin(a) * 1.0, 0), rz=math.degrees(a) - 90):
            h = .52 + .12 * (i * 2 % 3)
            k.box((.24, .15, h), (0, 0, h / 2), "Stone", (-9, (i % 3 - 1) * 5, 0), .035, .62)
            for j, (x, z, q) in enumerate(((0, .30, 0), (.03, .42, 55), (-.03, .42, -55), (0, .56, 90))):
                k.box((.020, .17, .12 if j < 3 else .09), (x, -h * .02, h * z + .05), "EldGlow", (0, q, 0), 0)


ALL = {"serpent": serpent, "tentacle": tentacle, "stones": stones}
