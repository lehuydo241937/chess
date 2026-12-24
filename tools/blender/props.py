"""Things that only appear in the transformation scenes. The dragon and the tentacle are
built straight and without bones; the game bends them along a path."""
import dragon
import eldritch
from hero import *

LONG = 7.0  # the serpent, from its neck to the tip of its tail
THEMES = {"serpent": "dragon", "tentacle": "eldritch", "stones": "eldritch"}


def girth(t):
    """Radius of the serpent at t: 0 is the neck, 1 the tip of the tail."""
    return .30 * (.62 + .38 * min(1, t * 6)) * (1 - max(0, t - .35) / .65 * .90)


def serpent(k):
    """Long dragon of the east. Its head looks along -Y, its body follows along +Y."""
    k.voxel, k.budget, k.pixels = .0105, 42000, 2048
    n = 40
    line = [(0, i / n * LONG, 0) for i in range(n + 1)]
    with k.kind("body", join=True):
        k.tube(line, [girth(i / n) for i in range(n + 1)], "DragonMain", 34)
        for i, y in enumerate((.95, 3.0)):  # shoulders and haunches
            for sx in (1, -1):
                k.ball(.20, (sx * .15, y, -.03), "DragonMain", s=(.8, 1.5, 1.0))
    dragon.belly(k, [Vector((0, .10 + i * .122, -girth((.10 + i * .122) / LONG) * .78)) for i in range(50)], [girth((.10 + i * .122) / LONG) * .72 for i in range(50)])
    for i in range(44):  # a crest from the neck to the tail
        t = .012 + i / 44 * .93
        r = girth(t)
        big = (.17 + r * .85) * (1 if i % 2 else .78)
        with k.kind("spike"):
            k.tube([(0, t * LONG - r * .20, r * .78), (0, t * LONG + big * .30, r * .90 + big * .45), (0, t * LONG + big * .95, r * .92 + big * .80)], [.030 + r * .16, .026 + r * .10, .004], "DragonAccent" if i % 2 else "Fire", 12)
    k.bone("mhead", (0, 0, .02))
    k.bone("mjaw", (0, -.02, 0), "mhead")
    with k.at((0, .10, .05), s=1.45):
        dragon.dragon_head(k, 1, "DragonMain", "mhead", "mjaw", 26, "Bone", "Fire", True)
    for i in range(13):  # mane
        a = math.pi * (-.12 + 1.24 * i / 12)
        c, s = math.cos(a), math.sin(a)
        ln = .80 + .30 * (i % 3) / 2
        with k.kind("cloth", (0, 0, 0), True):
            k.tube([(c * .17, .04, s * .17 + .04), (c * .36, ln * .30, s * .36 + .06), (c * .42, ln * .66, s * .44 + .03), (c * .33, ln, s * .37 + .05)], [.070, .078, .050, .004], ("Fire", "DragonGlow", "DragonAccent")[i % 3], 12)
    for i, (sx, y) in enumerate(((1, .95), (-1, .95), (1, 3.0), (-1, 3.0))):
        r = girth(y / LONG)
        dragon.dragon_leg(k, i, (sx * r * .72, y, -.06), (sx * (r + .30), y - .16, -.60), .235, .105, "DragonMain", 1, .92, "root", 3, "Fire")
    for i in range(9):  # burning tail
        a = math.tau * i / 9
        c, s = math.cos(a), math.sin(a)
        with k.kind("cloth", (0, LONG * .95, 0), True):
            k.tube([(0, LONG * .95, 0), (c * .17, LONG * .985, s * .17), (c * .20, LONG * 1.03, s * .20), (c * .10, LONG * (1.08 + .02 * (i % 2)), s * .10)], [.040, .066, .044, .003], "Fire" if i % 2 else "DragonGlow", 12)


def tentacle(k):
    """Stands on the origin, 3 tall; the suckers look along -Y."""
    k.voxel, k.budget = .0085, 9000
    n, tall = 44, 3.0
    thick = lambda t: .205 * (1 - t ** 1.25) + .014
    with k.kind("spike", (0, 0, 0), True):
        k.tube([(0, 0, i / n * (tall - .10)) for i in range(n + 1)], [thick(i / n) * (1 + .045 * math.sin(i * 1.7)) for i in range(n + 1)], "EldMain", 26)
        for i in range(24):  # a soft sole with two rows of suckers
            t = .02 + i / 24 * .90
            r = thick(t)
            k.ball(r * .62, (0, -r * .56, t * tall), "EldFlesh", s=(1.05, .62, 1.6))
            for sx in (1, -1):
                k.torus(r * .25, r * .105, (sx * r * .40, -r * .97, (t + .010 * sx) * tall), "EldFlesh", (90, 0, sx * -22))
        for i in range(17):  # ridges behind
            t = .03 + i / 17 * .85
            r = thick(t)
            eldritch.spike(k, (0, r * .82, t * tall), (0, 1, .75), r * .62, r * .26, "Bone" if i % 2 else "EldDeep")
    for i in range(6):
        t = .09 + i / 6 * .66
        r = thick(t)
        with k.kind("sac", (0, 0, 0), True):
            p = Vector(((1 if i % 2 else -1) * r * .80, r * .50, t * tall))
            k.ball(r * .40, p, "EldGlow", s=(1, 1, 1.3))
            k.torus(r * .37, r * .10, p - Vector((p.x, p.y, 0)) * .07, "EldAccent", (0, 90 if i % 2 else -90, 0), s=(1.3, 1, 1))
    k.tube([(0, 0, tall - .16), (0, -.012, tall - .07), (0, -.045, tall)], [.022, .015, .003], "Bone", 12)


def stones(k):
    """Five standing stones with glowing signs, around a space 1 wide."""
    k.voxel, k.budget = .0085, 14000
    dice = random.Random(3)
    signs = ([(0, .10), (0, .34)], [(-.05, .30), (.05, .20)], [(.05, .30), (-.05, .20)], [(-.045, .14), (0, .10), (.045, .14)])
    for i in range(5):
        a = math.tau * (i + .5) / 5
        with k.at((math.cos(a), math.sin(a), 0), rz=math.degrees(a) - 90):
            h = .56 + .12 * (i * 2 % 3)
            with k.at(rx=-9, ry=(i % 3 - 1) * 5):
                with k.kind("body", join=True):
                    k.box((.25, .15, h), (0, 0, h / 2 - .02), "Stone", bevel=.030, taper=(.66, .80))
                    for _ in range(5):  # broken edges
                        q = dice.uniform(.1, .9)
                        k.box((.07, .07, .12), (dice.choice((-1, 1)) * .115 * (1 - .3 * q), dice.uniform(-.05, .05), h * q), "Stone", (dice.uniform(-30, 30), dice.uniform(-30, 30), dice.uniform(0, 90)), .016)
                    for f in (1, -1):
                        with k.cut():
                            for line in signs:
                                k.line([(x, f * -.075 * (1 - .18 * zz), h * (.22 + zz * 1.5)) for x, zz in line], .017, "Stone", seg=10)
                for f in (1, -1):
                    with k.kind("sac", join=True), k.fine():
                        for line in signs:
                            k.line([(x, f * -.070 * (1 - .18 * zz), h * (.22 + zz * 1.5)) for x, zz in line], .0095, "EldGlow", seg=10)
            with k.kind("spike", (0, 0, 0), True):  # what holds them
                for sx in (1, -1):
                    k.tube([(sx * .20, -.03, -.02), (sx * .165, -.085, .09), (sx * .02, -.112, h * .36), (sx * -.09, -.085, h * .50)], [.052, .044, .028, .006], "EldMain", 14)
                k.ball(.09, (.02, .06, .01), "EldFlesh", s=(1.5, 1.1, .7))


ALL = {"serpent": serpent, "tentacle": tentacle, "stones": stones}
