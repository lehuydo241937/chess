"""Land tiles (2x2x2 blocks with their top at z=2), the rock they float on, and landmarks."""
import aether
import dragon
import eldritch
import iron as iron_
from hero import *

THEMES = {"tile_plain": "normal", "tile_iron": "iron", "tile_eldritch": "eldritch", "tile_eldritch2": "eldritch", "tile_dragon": "dragon", "tile_aether": "aether",
          "mark_iron": "iron", "mark_eldritch": "eldritch", "mark_dragon": "dragon", "mark_aether": "aether", "island_full": "normal"}
TOP = 2.0
SQUARE = ((1, 1), (-1, 1), (-1, -1), (1, -1))


def block(k, engrave, side="TileSide", top=.98, z0=1.80):
    """The core of a tile and the slab that takes the light or dark colour of the square;
    engrave() draws the lines that are cut into it."""
    k.voxel, k.budget, k.pixels = .0100, 2600, 1024
    with k.kind("base", join=True):
        k.box((1.88, 1.88, z0 + .02), (0, 0, (z0 + .02) / 2), side, bevel=.03)
        k.box((top * 2, top * 2, TOP - z0 + .02), (0, 0, (TOP + z0 - .02) / 2), "TileTop", bevel=.028)
        with k.cut():
            engrave()


def ring_line(k, half, r, mat="TileTop", cut=.0, z=TOP):
    """A closed line parallel to the edge, its corners cut off by `cut`."""
    pts = []
    for sx, sy in SQUARE:
        a, b = (sx * half, sy * (half - cut), z), (sx * (half - cut), sy * half, z)
        pts += ([a, b] if sx * sy > 0 else [b, a]) if cut else [(sx * half, sy * half, z)]
    k.line(pts, r, mat, closed=True, seg=8)


def sides(k, fn):
    """fn(i) builds one side in a frame that looks along -y."""
    for i in range(4):
        with k.at(rz=90 * i):
            fn(i)


def courses(k, seed, rows=((.02, .56), (.60, .54), (1.18, .58)), mat="TileSide"):
    """Hewn blocks in rows, every one a little different."""
    dice = random.Random(seed)

    def wall(i):
        for r, (z, h) in enumerate(rows):
            x = -.95
            while x < .93:
                w = min(dice.uniform(.42, .78), .95 - x)
                if .95 - x - w < .25:
                    w = .95 - x
                k.box((w - .035, .10, h), (x + w / 2, -.920 - dice.uniform(0, .024), z + h / 2), mat, (dice.uniform(-.8, .8), 0, dice.uniform(-.8, .8)), .034)
                x += w
    with k.kind("base", join=True):
        sides(k, wall)


def plain(k):
    def engrave():
        ring_line(k, .84, .027, cut=.16)
        for sx, sy in SQUARE:
            k.line([(sx * .90, sy * .90, TOP), (sx * .77, sy * .77, TOP)], .026, "TileTop")
    block(k, engrave)
    courses(k, 2)


def iron(k):
    def engrave():
        k.line([(-.84, 0, TOP), (.84, 0, TOP)], .026, "TileTop")
        k.line([(0, -.84, TOP), (0, .84, TOP)], .026, "TileTop")
    block(k, engrave, "IronDeep", .86)
    with k.kind("base", join=True):  # riveted frame around the slab
        for i in range(4):
            with k.at(rz=90 * i):
                k.box((1.98, .150, .25), (0, -.915, 1.885), "IronMain", bevel=.026)
                for q in range(6):
                    k.cyl(.027, .021, .020, (-.70 + q * .28, -.915, TOP + .003), "Steel", seg=6)
        for sx, sy in SQUARE:
            with k.at((sx * .80, sy * .80, TOP - .006), rz={(1, 1): 0, (-1, 1): 90, (-1, -1): 180, (1, -1): 270}[sx, sy]):
                k.plate([(.19, -.26), (.19, .19), (-.26, .19), (-.19, .06), (.06, -.19)], .034, "IronAccent", (0, 0, 0), (-90, 0, 0), .009)
                k.cyl(.052, .042, .030, (.075, .075, .010), "Steel", seg=6)

    def wall(i):
        for x in (-.86, -.30, .30, .86):  # girders
            k.box((.115, .15, 1.68), (x, -.920, .86), "IronMain", bevel=.020)
            for q in range(5):
                k.cyl(.030, .024, .024, (x, -.992, .22 + q * .29), "Steel", (90, 0, 0), 6)
        for z in (.10, 1.60):
            k.box((1.92, .17, .13), (0, -.915, z), "IronAccent" if z > 1 else "IronMain", bevel=.022)
        for x in (-.58, .58):
            k.box((.40, .06, 1.2), (x, -.925, .84), "IronDeep", bevel=.016)
    with k.kind("base", join=True):
        sides(k, wall)
    for i in range(4):
        with k.at(rz=90 * i):
            iron_.vent(k, (0, -.945, 1.02), .36, .62, (0, 0, 0), 5, "Steel", "IronGlow")


def creep(k, level):
    block(k, lambda: ring_line(k, .84, .027, cut=.16))
    courses(k, 5 + level)
    dice = random.Random(level * 7 + 1)
    with k.kind("sac", (0, 0, 0), True), k.skin("creep"):
        for i in range(9 + level * 5):  # veins that come over the edge and look for the middle
            a = math.tau * (i + dice.uniform(-.25, .25)) / (9 + level * 5)
            c, s = math.cos(a), math.sin(a)
            f = .97 / max(abs(c), abs(s))
            down = dice.uniform(.35, 1.35)
            wind = dice.uniform(-.12, .12)
            deep = dice.uniform(.30, .55) if level == 1 else dice.uniform(.45, .80)
            edge = Vector((c * f, s * f, TOP - .02))
            out = Vector((c, s, 0)) * .02
            pts = [Vector((edge.x + wind * .5, edge.y - wind * .5, TOP - down)) + out, Vector((edge.x - wind * .4, edge.y + wind * .4, TOP - down * .45)) + out * 1.5, edge + out, edge * (1 - deep * .5) + Vector((-s * wind, c * wind, .012 + .02 * deep)), edge * (1 - deep) + Vector((s * wind, -c * wind, .010))]
            for p in pts[3:]:
                p.z = TOP + .004
            r = dice.uniform(.050, .078) * (1 + .15 * level)
            k.tube(pts, [r * .25, r * .80, r * 1.15, r * .62, .010], ("EldMain", "EldFlesh", "EldAccent", "Slime")[i % 4], 14)
        for sx, sy in SQUARE:  # corners grown over
            big = dice.uniform(.10, .15) * (1 + .22 * (level - 1))
            k.ball(big, (sx * .87, sy * .87, TOP - .05), "EldMain", s=(1.3, 1.3, .62))
            k.ball(big * .7, (sx * (.87 - big * 1.3), sy * .90, TOP - .030), "EldFlesh", s=(1.4, 1.1, .55))
    spots = [(.86, .84, .055), (-.88, .82, .045), (-.84, -.88, .060)] + ([(.88, -.52, .050), (-.52, .89, .055), (-.90, -.30, .045), (.30, -.90, .050)] if level > 1 else [])
    for x, y, r in spots:
        with k.kind("sac", (x, y, TOP), True):
            k.ball(r, (x, y, TOP + .012), "EldGlow", s=(1, 1, 1.1))
            k.torus(r * .95, r * .26, (x, y, TOP + .006), "EldFlesh")
    eldritch.eye(k, (.0, -1.0, 1.02), .15, (0, -1, .15))
    if level > 1:
        eldritch.eye(k, (.86, -.86, TOP + .005), .080, (-.4, .4, 1))
        for i in range(4):
            with k.at(rz=90 * i):
                for x in (-.62, .15, .55):
                    eldritch.spike(k, (x, -.97, TOP - .05), (dice.uniform(-.3, .3), -.8, 1), .17, .030)


def roost(k):
    def engrave():
        ring_line(k, .91, .026)
        k.torus(.800, .027, (0, 0, TOP), "TileTop", seg=80)
    block(k, engrave, "Stone")
    with k.kind("base", join=True), k.fine():
        k.torus(.800, .015, (0, 0, TOP - .004), "DragonAccent", seg=80)  # inlaid gold
        for sx, sy in SQUARE:  # a curl of cloud in every corner
            with k.at((sx * .80, sy * .80, TOP), rz=math.degrees(math.atan2(sy, sx)) - 45, s=1.0):
                for turn, r0 in ((0, .115), (1, .115)):
                    pts = []
                    for q in range(12):
                        a = q / 11 * 4.6
                        rr = .070 * (1 - q / 14)
                        x, y = -.010 + math.cos(a) * rr, -.150 + math.sin(a) * rr
                        pts.append((x, y, .0) if not turn else (y, x, .0))
                    k.line(pts, .0125, "DragonAccent", seg=8)
                k.line([(.055, -.13, 0), (.075, .02, 0), (.075, .075, 0), (.02, .075, 0), (-.13, .055, 0)], .0125, "DragonAccent", seg=8)

    def wall(i):
        for x in (-.89, .89):
            k.cyl(.095, .095, 1.78, (x, -.89, .0), "Lacquer", seg=30)
            for z in (.16, 1.52):
                k.torus(.100, .018, (x, -.89, z), "DragonAccent")
        for z, h in ((1.66, .20), (.10, .18)):
            k.box((1.86, .15, h), (0, -.915, z), "Lacquer", bevel=.022)
            k.line([(-.86, -.994, z), (.86, -.994, z)], .014, "DragonAccent")
        k.box((1.62, .06, .10), (0, -.955, 1.49), "DragonAccent", bevel=.018)
        for q in range(9):
            k.box((.080, .16, .11), (-.72 + q * .18, -.935, 1.40), "Lacquer", bevel=.014)
        # a gold dragon scale between two waves
        with k.at((0, -.945, .76)):
            k.torus(.285, .024, (0, 0, 0), "DragonAccent", (90, 0, 0))
            k.lathe([(.27, 0), (.24, .024), (.02, .034)], "Lacquer", (0, .006, 0), (90, 0, 0), 48)
            for r, n in ((.16, 6), (.0, 1)):
                for q in range(n):
                    a = math.tau * q / n
                    k.ball(.060 if n == 1 else .052, (math.cos(a) * r, -.036, math.sin(a) * r), "Jade" if n == 1 else "DragonAccent", s=(1, .45, 1))
        for sx in (1, -1):
            for q in range(3):
                k.torus(.105 - .030 * q, .013, (sx * .56, -.945, .56), "DragonAccent", (90, 0, 0), arc=180)
                k.torus(.105 - .030 * q, .013, (sx * .56, -.945, .92), "DragonAccent", (90, 0, 0), arc=180)
    with k.kind("base", join=True):
        sides(k, wall)


def scrapyard(k):
    def engrave():
        r = .36  # hexagons
        for i in range(-3, 4):
            for j in range(-3, 4):
                x, y = i * r * 1.5, (j + .5 * (i % 2)) * r * 1.732
                if abs(x) < .80 and abs(y) < .84:
                    pts = [(max(-.96, min(.96, x + math.cos(math.tau * q / 6) * r)), max(-.96, min(.96, y + math.sin(math.tau * q / 6) * r)), TOP) for q in range(6)]
                    k.line(pts, .025, "TileTop", closed=True, seg=6)
    block(k, engrave, "AetherDeep", .94)
    with k.kind("base", join=True):
        for sx, sy in SQUARE:
            with k.at((sx * .84, sy * .84, TOP - .006), rz={(1, 1): 0, (-1, 1): 90, (-1, -1): 180, (1, -1): 270}[sx, sy]):
                k.plate([(.13, -.20), (.13, .13), (-.20, .13), (-.20, .02), (-.02, -.20)], .034, "AetherMain", (0, 0, 0), (-90, 0, 0), .009)
                k.cyl(.040, .034, .026, (.035, .035, .010), "Steel", seg=6)
    with k.kind("base", join=True):
        for i in range(4):
            with k.at(rz=90 * i):
                k.box((1.98, .075, .20), (0, -.950, 1.90), "AetherMain", bevel=.018)

    def wall(i):
        for x in (-.88, .88):
            k.box((.16, .17, 1.76), (x, -.90, .90), "AetherMain", bevel=.026)
        k.box((1.62, .06, 1.10), (0, -.925, .82), "AetherAccent" if i % 2 else "AetherDeep", bevel=.022)
        for x, r in ((-.66, .058), (-.46, .042), (.62, .068)):  # pipes
            k.tube([(x, -.985, .06), (x, -.985, .80), (x + .02, -.985, 1.10), (x, -.985, 1.74)], r, "AetherMain" if r > .05 else "Steel", 20)
            for z in (.24, .70, 1.50):
                k.torus(r * 1.18, .015, (x, -.985, z), "Steel" if r > .05 else "AetherMain")
        k.box((1.66, .13, .10), (0, -.925, 1.42), "Steel", bevel=.018)
    with k.kind("base", join=True):
        sides(k, wall)
    for i in range(4):
        with k.at(rz=90 * i):
            with k.kind("sac", join=True):
                k.box((1.50, .03, .045), (0, -.945, 1.62), "AetherGlow", bevel=.010)
            if i % 2:
                with k.kind("base", join=True):
                    k.gear(.23, .07, (.06, -.965, .74), "AetherMain", teeth=12)
                    aether.lens(k, (.06, -1.0, .74), .075, ring="Steel")
            else:
                aether.grille(k, (.06, -.955, .74), .52, .46, (0, 0, 0), 5, "Steel")


def island(k):
    """Under every 8x8 squares: columns of basalt that hang into the void."""
    k.voxel, k.budget, k.pixels = .058, 16000, 2048
    dice = random.Random(5)
    with k.kind("base", join=True):
        k.box((15.9, 15.9, .55), (0, 0, -.29), "Rock", bevel=.10)
        r = .66
        for i in range(-9, 10):
            for j in range(-8, 9):
                x, y = i * r * 1.56, (j + .5 * (i % 2)) * r * 1.80
                far = max(abs(x), abs(y)) / 8
                if far > .99:
                    continue
                deep = .7 + (1 - far ** 2.0) * 6.4 * dice.uniform(.55, 1.12) + dice.uniform(0, .9)
                if far > .90:
                    deep *= dice.uniform(.5, 1.3)
                k.cyl(r * .52, r * .92, deep, (x, y, -.30 - deep), "Rock", (dice.uniform(-2.4, 2.4), dice.uniform(-2.4, 2.4), dice.uniform(-8, 8)), 6)


# --- Landmarks: three high, on a rock of their own. They move a little.

def footing(k, rad=1.28):
    k.voxel, k.budget, k.pixels = .0135, 22000, 1536
    k.acts["body"] = "rooted"
    k.acts["attack keys"] = k.acts["skill keys"] = [(.2, {})]
    dice = random.Random(round(rad * 100))
    with k.kind("base", join=True):
        for ring, n, deep in ((0, 1, 2.7), (.52, 6, 2.0), (1.0, 11, 1.1)):
            for i in range(n):
                a = math.tau * i / n + ring
                h = deep * dice.uniform(.72, 1.15)
                k.cyl(.16, .34, h, (math.cos(a) * ring * rad * .86, math.sin(a) * ring * rad * .86, -h - .02 - dice.uniform(0, .05)), "Rock", (dice.uniform(-4, 4), dice.uniform(-4, 4), dice.uniform(0, 60)), 6)
        k.lathe([(rad * .3, -.4), (rad * .92, -.30), (rad, -.12), (rad * .96, -.02), (rad * .8, 0), (rad * .3, .0)], "Rock", seg=9)


def mark_iron(k):
    """A forge that never goes out."""
    footing(k)
    with k.kind("body", join=True):
        k.box((1.44, 1.24, .20), (0, 0, .09), "Stone", bevel=.035)
        k.box((1.26, 1.06, .92), (0, 0, .62), "IronDeep", bevel=.05, taper=(.92, .92))
        for sx, sy in SQUARE:
            k.box((.20, .20, 1.02), (sx * .60, sy * .50, .66), "IronMain", bevel=.035, taper=(.86, .86))
            for q in range(4):
                k.cyl(.022, .017, .02, (sx * .60, sy * .50 - .105 + .004 * q, .36 + q * .20), "Steel", (90, 0, 0), 6)
        k.box((1.40, 1.20, .15), (0, 0, 1.14), "IronMain", bevel=.030)
        k.box((1.28, 1.08, .06), (0, 0, 1.23), "IronAccent", bevel=.016)
    with k.kind("torso", join=True):  # mouth of the furnace
        k.torus(.275, .055, (0, -.545, .60), "IronAccent", (90, 0, 0))
        k.lathe([(.25, 0), (.24, .02), (.02, .03)], "IronGlow", (0, -.51, .60), (90, 0, 0), 40)
        for i in range(5):
            k.box((.030, .05, .52), ((i - 2) * .095, -.565, .60), "Steel", bevel=.008)
    iron_.seal(k, (.44, -.545, .86), (0, 0, 0), 1.1)
    for i, (x, h) in enumerate(((-.36, 1.72), (.32, 1.18))):
        with k.kind("gear", join=True):
            k.lathe([(.30, 0), (.26, .10), (.20, .16), (.185, h * .55), (.175, h), (.205, h + .03), (.205, h + .10), (.13, h + .10), (.12, h)], "Steel" if i else "IronDeep", (x, .06, 1.22), seg=44)
            for q in (.30, .55, .80):
                k.torus(.198, .026, (x, .06, 1.22 + h * q), "IronAccent")
            for q in range(6):
                a = math.tau * q / 6
                k.box((.03, .05, h * .5), (x + math.cos(a) * .185, .06 + math.sin(a) * .185, 1.22 + h * .42), "IronMain", (0, 0, math.degrees(a)), .008)
        k.bone("ember%d" % i, (x, .06, 1.22 + h + .05))
        with k.on("ember%d" % i), k.kind("sac", join=True):
            k.lathe([(.125, .0), (.11, .05), (.02, .08)], "IronGlow", (x, .06, 1.22 + h + .02), seg=30)
        k.acts.setdefault("pulse", []).append("ember%d" % i)
    k.bone("cog", (.70, -.05, .70))
    k.acts["spin"] = [("cog", "x", 1)]
    with k.on("cog"), k.kind("wheel", join=True):
        k.gear(.34, .12, (.72, -.05, .70), "IronAccent", (0, 0, 90), 14)
        k.cyl(.09, .09, .20, (.62, -.05, .70), "Steel", (0, 90, 0), 28, .015)
    with k.kind("gear", join=True):
        k.tube([(-.62, .30, .50), (-.86, .30, .56), (-.88, .28, 1.00), (-.60, .18, 1.55)], .070, "IronAccent", 24)
        for x, y, r in ((.70, -.66, .13), (.92, -.44, .10), (-.80, -.52, .15)):
            k.ball(r, (x, y, r * .6), "Rock", s=(1.2, 1, .8))


def mark_eldritch(k):
    """A spire that has grown an eye."""
    footing(k)
    eldritch.creep(k, 0, 1.12, seed=4)
    pts = [Vector(p) for p in ((0, .10, -.05), (.10, .16, .85), (-.10, .08, 1.80), (.06, -.10, 2.55), (.16, -.40, 3.05))]
    k.chain("spire", pts[:4])
    k.acts["writhe"] = {"spire": 2.2}
    with k.on("spire"):
        with k.kind("body", join=True):
            k.tube(pts, [.52, .36, .27, .15, .012], "EldMain", 34)
            for i in range(5):  # cords that run up
                a = math.tau * i / 5
                k.tube([p + Vector((math.cos(a + q * .7), math.sin(a + q * .7), 0)) * r for q, (p, r) in enumerate(zip(pts, (.50, .35, .26, .15, .02)))], [.075, .060, .046, .030, .008], "EldFlesh" if i % 2 else "EldDeep", 14)
        line = curve(pts, [.52, .36, .27, .15, .012], 4)
        for i in range(3, 15):
            p, r = line[0][i], line[1][i]
            eldritch.spike(k, p + Vector((0, r * .86, 0)), (0, 1, .7), .16 + r * .5, .030 + r * .06, "Bone")
        eldritch.eye(k, (.02, -.26, 1.28), .235, (0, -1, .12))
        eldritch.eye(k, (.25, .02, 1.95), .085, (1, -.3, .2))
        eldritch.eye(k, (-.32, -.02, .92), .095, (-1, -.5, .1))
        for i in range(4):
            for sx in (1, -1):
                eldritch.rib(k, [(sx * .06, .30, .62 + i * .26), (sx * (.40 - .035 * i), .10, .60 + i * .26), (sx * (.36 - .03 * i), -.22, .52 + i * .26)], .046, tip=.25)
    eldritch.roots(k, 0, .42, 7, .50, .125)
    eldritch.eggs(k, [(.70, -.52, 0, .14), (.88, -.24, 0, .10), (-.74, -.50, 0, .12), (-.56, .74, 0, .13)])


def mark_dragon(k):
    """A gate, and a dragon that lives in it."""
    footing(k)
    dragon.scenery(k, 0, 1.05, 9)
    with k.kind("base", join=True):
        k.box((2.02, .80, .12), (0, 0, .05), "Stone", bevel=.03)
        k.box((1.80, .60, .10), (0, 0, .15), "Stone", bevel=.03)
    for sx in (1, -1):
        with k.kind("legs", join=True):
            k.cyl(.145, .125, 2.36, (sx * .72, 0, .16), "Lacquer", (0, sx * -1.2, 0), 40)
            k.lathe([(.22, .16), (.23, .22), (.19, .32), (.15, .36)], "Stone", (sx * .72, 0, 0), seg=40)
            for z in (.42, 1.90):
                k.torus(.148, .022, (sx * .715, 0, z), "DragonAccent")
    with k.kind("torso", join=True):
        k.box((1.94, .17, .20), (0, 0, 2.02), "Lacquer", bevel=.025)
        for sx in (1, -1):
            k.box((.06, .20, .23), (sx * .97, 0, 2.02), "DragonAccent", bevel=.015)
        k.box((.30, .14, .30), (0, 0, 2.24), "Lacquer", bevel=.02)
        k.box((.22, .17, .22), (0, 0, 2.24), "DragonAccent", bevel=.02)
        k.line([(q * 1.24, 0, 2.46 + .14 * abs(q) ** 2.6) for q in (i / 10 - 1 for i in range(21))], .095, "Lacquer", seg=20)
    with k.kind("head", join=True):  # curved beam with tiles
        rows = [[(q * 1.40, y, 2.60 + .17 * abs(q) ** 2.6 - 1.4 * y * y) for y in (-.24, -.16, -.08, 0, .08, .16, .24)] for q in (i / 14 - 1 for i in range(29))]
        k.drape(rows, "DragonDeep", .060)
        for i in range(0, 29, 2):
            k.tube([Vector(p) + Vector((0, 0, .030)) for p in rows[i]], .024, "DragonAccent" if i % 4 == 0 else "Lacquer", 10)
        k.line([Vector(r[3]) + Vector((0, 0, .075)) for r in rows], .042, "DragonAccent", seg=16)
        for sx in (1, -1):
            k.tube([(sx * 1.36, 0, 2.82), (sx * 1.50, 0, 2.92), (sx * 1.52, 0, 3.10)], [.050, .042, .004], "DragonAccent", 14)
    dragon.lantern(k, (0, 0, 1.58), 1.35)
    for sx in (1, -1):
        dragon.lantern(k, (sx * 1.12, 0, 2.18), .72, "Red")
    pts = [(.95, .28, .20), (.56, .24, .52), (.60, -.22, .86), (.90, -.10, 1.18), (.72, .24, 1.46), (.46, -.06, 1.72), (.62, -.36, 1.86)]
    dragon.wyrm(k, 0, pts, [.02, .075, .100, .105, .100, .088, .076], 14, -14, "JadeSkin", None, "root", .52)


def mark_aether(k):
    """A tower that catches lightning."""
    footing(k)
    with k.kind("body", join=True):
        k.lathe([(.66, 0), (.72, .05), (.70, .22), (.56, .30), (.50, .36)], "AetherDeep", seg=8)
        k.torus(.69, .032, (0, 0, .16), "AetherMain", seg=60)
        for i in range(4):  # struts
            a = math.tau * (i + .5) / 4
            c, s = math.cos(a), math.sin(a)
            aether.piston(k, (c * .62, s * .62, .20), (c * .20, s * .20, 1.12), .062)
    with k.kind("torso", join=True):
        k.lathe([(.34, .32), (.30, .50), (.20, .66), (.17, 1.0), (.15, 1.70), (.13, 1.98)], "Steel", seg=44)
        for i in range(6):
            k.torus(.36 - .034 * i, .062 - .005 * i, (0, 0, .62 + i * .235), "AetherMain" if i % 2 == 0 else "AetherAccent", seg=60)
    with k.kind("gear", join=True):
        for i in range(3):
            a = math.tau * i / 3 + .4
            aether.cable(k, [(math.cos(a) * .60, math.sin(a) * .60, .22), (math.cos(a) * .56, math.sin(a) * .56, .8), (math.cos(a) * .30, math.sin(a) * .30, 1.55), (0, 0, 1.9)], .030)
        aether.lens(k, (0, -.50, .34), .085, (68, 0, 0), "AetherMain")
    k.bone("cog", (0, 0, .42))
    with k.on("cog"), k.kind("wheel", join=True):
        k.gear(.56, .10, (0, 0, .42), "AetherAccent", (90, 0, 0), 18)
    c = Vector((0, 0, 2.38))
    k.bone("orb", c)
    k.acts["pulse"] = ["orb"]
    with k.on("orb"), k.kind("sac", c, True):
        k.ball(.27, c, "AetherGlow")
    for i, (r, turn_) in enumerate(((.42, (68, 14, 0)), (.52, (-52, 38, 0)))):
        k.bone("hoop%d" % i, c)
        with k.on("hoop%d" % i), k.kind("gear", c, True), k.at(c):
            k.torus(r, .030, (0, 0, 0), "AetherMain" if i else "Gold", turn_, seg=64)
            for q in range(4):
                p = rot(*turn_) @ Vector((math.cos(math.tau * q / 4) * r, math.sin(math.tau * q / 4) * r, 0))
                k.ball(.055, p, "Steel")
    k.acts["spin"] = [("cog", "z", 1), ("hoop0", "z", 1), ("hoop1", "y", 1)]
    for i in range(3):
        a = math.tau * i / 3 + .9
        aether.lightning(k, "bolt%d" % i, c + Vector((math.cos(a) * .22, math.sin(a) * .22, -.10)), (math.cos(a) * .82, math.sin(a) * .82, .30), "root", .12, .017, i + 2)


ALL = {"tile_plain": plain, "tile_iron": iron, "tile_eldritch": lambda k: creep(k, 1), "tile_eldritch2": lambda k: creep(k, 2), "tile_dragon": roost, "tile_aether": scrapyard,
       "mark_iron": mark_iron, "mark_eldritch": mark_eldritch, "mark_dragon": mark_dragon, "mark_aether": mark_aether, "island_full": island}
