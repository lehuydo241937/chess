"""Eldritch Pact: rooted brood structures and hunched plague hosts."""
import kit
from hero import *

kit.THEME = "eldritch"
M, A, G, B, S, F = "EldMain", "EldAccent", "EldGlow", "Bone", "EldDeep", "EldFlesh"


# --- Growths

@part_of("spike")
def tentacle(k, a, out, up, ln, r=.09, mat=M, curl=1.0):
    """Tentacle leaving a point at angle a (radians), curling up at the tip."""
    c, s = math.cos(a), math.sin(a)
    pts, rad = [], []
    for i in range(6):
        t = i / 5
        d = out + ln * t
        pts.append((c * d - s * .10 * math.sin(t * 5), s * d + c * .10 * math.sin(t * 5), up + .32 * curl * (t ** 2) - .12 * math.sin(t * 3.1)))
        rad.append(r * (1 - t * .85))
    k.tube(pts, rad, mat)


@part_of("sac")
def eye(k, loc, r, face=(0, -1, 0), lid=True):
    f = Vector(face).normalized()
    with k.whole():
        k.ball(r, loc, "Paper", 1)
        k.ball(r * .55, Vector(loc) + f * r * .62, G, 1)
        k.ball(r * .26, Vector(loc) + f * r * 1.02, "Dark", 1)
        if lid:
            k.ball(r * 1.12, Vector(loc) - f * r * .22 + Vector((0, 0, r * .10)), S, 1)


@part_of("sac")
def eggs(k, places, wrap=A):
    """[(x, y, z, radius), ...]: glowing eggs in fleshy cups."""
    for x, y, z, r in places:
        with k.whole():
            k.ball(r, (x, y, z + r * .9), G, 1, (1, 1, 1.25))
            k.lathe([(r * .7, 0), (r * 1.12, r * .35), (r * 1.10, r * .8), (r * .98, r * .95)], wrap, (x, y, z), seg=8)


def roots(k, z, rad, n, ln=.42, r=.10, start=.3):
    for i in range(n):
        tentacle(k, math.tau * i / n + start, rad, z + .10, ln * (1 + .25 * (i % 3 - 1)), r, S if i % 2 else M)


@part_of("cloth")
def banner(k, p, w=.34, h=.56, tilt=-8):
    """Skin in the side's colour keeps ownership obvious."""
    x, y, z = p
    t = math.tan(math.radians(tilt))
    rows = []
    for i in range(4):
        q = i / 3
        half = w / 2 * (1 - .25 * q)
        rows.append([(x + half * (j - 1), y + t * h * q - (.03 if j == 1 else 0), z - h * q - (.10 * h if j == 1 and i == 3 else 0)) for j in range(3)])
    k.drape(rows, "Team", .035)


@part_of("head", True)
def maw(k, p, r, up=70, teeth=9):
    """Round mouth full of teeth."""
    with k.whole(), k.at(p, rx=up - 90):
        k.lathe([(r * 1.05, -.10), (r * 1.18, .02), (r * 1.02, .10), (r * .78, .05)], F, seg=12)
        k.lathe([(r * .80, -.02), (r * .80, .02)], G, seg=12)
        for i in range(teeth):
            a = math.tau * i / teeth
            k.cyl(r * .16, 0, r * .62, (math.cos(a) * r * .95, math.sin(a) * r * .95, .05), B, (0, -30, math.degrees(a)), 5)


@part_of("spike")
def rib(k, pts, r=.10, mat=B):
    k.tube(pts, [r * (1 - .8 * i / (len(pts) - 1)) for i in range(len(pts))], mat, 7)


@part_of("spike")
def shell(k, a, dist, z, w, h, tilt=14, mat=B):
    """Curved plate standing in a circle at angle a."""
    c, s = math.cos(a), math.sin(a)
    rows = []
    for t in (0, .35, .7, 1):
        out = dist + math.sin(math.radians(tilt)) * h * t - .22 * h * t * t
        half = w * (1 - .15 * t - .55 * t ** 3)
        rows.append([(c * (out - .10 * q * q) - s * half * q, s * (out - .10 * q * q) + c * half * q, z + h * t) for q in (-1, -.5, 0, .5, 1)])
    k.drape(rows, mat, .07)


@part_of("head", True)
def horse_skull(k, s=1.0, mat=B):
    """Skull of a horse looking along -Y, origin where it meets the neck."""
    with k.whole(), k.at(s=s):
        k.ball(.20, (0, 0, .06), mat, 1, (.85, 1.0, .85))
        k.box((.23, .44, .19), (0, -.30, .02), mat, (16, 0, 0), .05, (.85, .8))
        k.box((.17, .22, .13), (0, -.56, -.08), mat, (20, 0, 0), .04)
        k.box((.15, .42, .07), (0, -.32, -.16), mat, (24, 0, 0), .02)
        for sx in (1, -1):
            k.ball(.055, (sx * .115, -.13, .08), G, 1)
            k.ball(.030, (sx * .055, -.665, -.07), "Dark", 0)
            k.cyl(.05, 0, .22, (sx * .10, .06, .17), mat, (-22, sx * 16, 0), 5)
            for i in range(3):
                k.cyl(.022, 0, .09, (sx * .06, -.36 - i * .10, -.08 - i * .035), "Paper", (180, 0, 0), 4)


@part_of("head", True)
def skull(k, s=1.0, jaw=.0):
    """Human-like skull looking along -Y, origin under the chin line."""
    with k.whole(), k.at(s=s):
        k.ball(.20, (0, 0, .16), B, 1, (.92, 1.02, .95))
        k.box((.22, .16, .12), (0, -.12, .06), B, bevel=.03)
        k.box((.17, .15, .06), (0, -.11, -.03 - jaw), B, (jaw * 80, 0, 0), .02)
        for sx in (1, -1):
            k.ball(.058, (sx * .075, -.165, .155), "Dark", 1)
            k.ball(.034, (sx * .075, -.20, .155), G, 1)
        for i in range(4):
            k.cyl(.018, 0, .06, (-.054 + i * .036, -.195, .02), "Paper", (180, 0, 0), 4)


# --- Rooted structures

def pod(k):
    """Spawning Pod."""
    z = plinth(k, .74)
    roots(k, z, .34, 8)
    k.lathe([(.46, z), (.50, z + .16), (.36, z + .40), (.44, z + .70), (.40, z + .94), (.28, z + 1.06)], M, seg=12)
    for i in range(6):  # petals opening around the mouth
        a = math.tau * i / 6 + .26
        c, s = math.cos(a), math.sin(a)
        k.tube([(c * .36, s * .36, z + .62), (c * .56, s * .56, z + .92), (c * .58, s * .58, z + 1.24), (c * .44, s * .44, z + 1.46)], [.12, .13, .09, .02], A if i % 2 else F, 8)
    maw(k, (0, 0, z + 1.02), .28, 90, 10)
    k.ball(.15, (0, 0, z + 1.24), G, 1)
    eggs(k, [(math.cos(a) * .54, math.sin(a) * .54, z + .02, r) for a, r in ((.3, .15), (1.7, .18), (2.9, .14), (4.1, .16), (5.5, .13))])
    banner(k, (0, -.45, z + .84), .30, .52, 6)
    with k.at((0, 0, z + 1.34)):
        crest(k, "pawn", "Team", .95)


def flesh_mound(k):
    """Flesh Mound."""
    z = plinth(k, .76)
    roots(k, z, .40, 7, .34)
    k.lathe([(.60, z), (.64, z + .24), (.54, z + .62), (.34, z + .92), (.10, z + 1.04)], F, seg=12)
    for x, y, h, r in ((.30, -.20, .52, .20), (-.32, .10, .66, .22), (.12, .34, .80, .20), (-.10, -.38, .30, .18)):
        k.ball(r, (x, y, z + h), A, 1)
    for i in range(6):
        shell(k, math.tau * i / 6 + .52, .56, z + .02, .28, .86, 8)
    for i in range(4):
        a = math.tau * i / 4 + .4
        k.cyl(.08, 0, .44, (math.cos(a) * .24, math.sin(a) * .24, z + .86), B, (0, 34, math.degrees(a)), 6)
    eye(k, (0, -.44, z + .72), .20)
    banner(k, (0, .50, z + .88), .34, .50, -14)
    with k.at((0, 0, z + 1.02)):
        crest(k, "pawn", "Team", .95)


def shrine(k):
    """Whisper Shrine: a split spire that never stops talking."""
    z = plinth(k, .72)
    roots(k, z, .30, 8, .36)
    k.lathe([(.40, z), (.30, z + .34), (.22, z + .72), (.24, z + .96)], M, seg=12)
    for sx in (1, -1):  # the two halves of the mitre
        k.tube([(sx * .10, 0, z + .84), (sx * .34, .02, z + 1.18), (sx * .30, .02, z + 1.62), (sx * .07, 0, z + 2.06)], [.16, .19, .15, .02], M, 9)
        for i in range(4):
            k.cyl(.035, 0, .17, (sx * .20, -.13 + .01 * i, z + 1.14 + i * .17), "Paper", (0, sx * -90, 0), 5)
        k.tube([(sx * .22, .10, z + .70), (sx * .52, .16, z + .98), (sx * .60, .02, z + 1.40), (sx * .48, -.14, z + 1.62)], [.08, .07, .05, .02], A, 7)
        k.ball(.10, (sx * .47, -.15, z + 1.66), G, 1)
    k.ball(.17, (0, -.02, z + 1.34), G, 1, (.7, .8, 1.7))
    eggs(k, [(math.cos(a) * .50, math.sin(a) * .50, z + .02, r) for a, r in ((.5, .13), (2.4, .15), (3.9, .12), (5.4, .14))])
    banner(k, (0, -.24, z + .92), .30, .54, -16)
    with k.at((0, 0, z + 1.98)):
        k.ball(.06, (0, 0, .10), "Team", 1)


def idol(k):
    """Idol of Rot: a squatting bone idol."""
    z = plinth(k, .74)
    roots(k, z, .42, 6, .28)
    k.box((.94, .84, .22), (0, .02, z + .10), "Stone", bevel=.05)
    k.lathe([(.44, z + .20), (.46, z + .44), (.34, z + .86), (.24, z + 1.02)], M, seg=12)
    for sx in (1, -1):
        k.tube([(sx * .26, .06, z + .36), (sx * .52, -.22, z + .54), (sx * .30, -.44, z + .28)], [.17, .15, .11], F, 9)  # folded legs
        k.tube([(sx * .28, .04, z + .92), (sx * .54, -.08, z + .74), (sx * .20, -.40, z + .66)], [.12, .11, .08], M, 9)
        shell(k, (0 if sx > 0 else math.pi), .30, z + .82, .24, .50, 26)
    eye(k, (0, -.44, z + .70), .13)
    with k.at((0, -.06, z + 1.06), s=1.35):
        skull(k, 1, .02)
    with k.at((0, -.04, z + 1.44)):
        crest(k, "bishop", "Team", 1.0)
    for i in range(5):
        a = math.pi * (i + .5) / 5
        k.cyl(.07, 0, .56, (math.cos(a) * .28, .20 + math.sin(a) * .10, z + 1.04), B, (-28, math.cos(a) * 60, 0), 6)
    banner(k, (0, .42, z + 1.0), .40, .62, -10)


def burrow(k):
    """Brood Burrow: a tunnel that breathes, with a horse's skull for a door."""
    z = big_plinth(k, 1, 2)
    for i in range(6):  # arched segments getting lower towards the back
        y = -.86 + i * .44
        r = .52 - i * .045
        k.lathe([(r * .94, -.20), (r * 1.04, -.06), (r * 1.0, .12), (r * .86, .24)], M if i % 2 else F, (0, y, z + r * .62), (-90, 0, 0), 14)
        r *= 1.16
        for sx in (1, -1):
            rib(k, [(sx * r * 1.0, y, z + .04), (sx * r * 1.10, y, z + r * .70), (sx * r * .72, y + .02, z + r * 1.22), (sx * r * .10, y + .04, z + r * 1.36)], .07)
    for i in range(9):  # teeth around the entrance
        a = math.pi * i / 8
        k.cyl(.075, 0, .32, (math.cos(a) * .52, -1.10, z + .12 + math.sin(a) * .56), B, (90, 0, 0), 5)
    k.lathe([(.45, 0), (.45, .03)], G, (0, -1.06, z + .32), (90, 0, 0), 14)
    with k.at((0, -.98, z + .96), rx=12):
        horse_skull(k, 1.10)
    for i in range(4):
        k.cyl(.07, 0, .40, (0, -.66 + i * .34, z + .84 - i * .05), "Team", (-34, 0, 0), 5)
    eggs(k, [(.50, .70, z, .16), (-.48, 1.06, z, .19), (.40, 1.30, z, .15), (-.56, .26, z, .14), (.02, 1.50, z, .13)])
    for a, y in ((.2, .1), (2.9, -.3), (.1, -.7), (3.0, .7)):
        with k.at((math.cos(a) * .36, y, z)):
            tentacle(k, a, .10, .10, .26, .08, S)
    k.drape([[(x * .30, .12 + i * .20, z + .83 - i * .035 - abs(x) * .10) for x in (-1, 0, 1)] for i in range(4)], "Team", .03)


def den(k):
    """Chitin Den: a crab-shell dome on four squares."""
    z = big_plinth(k, 2, 2)
    k.lathe([(1.30, z), (1.34, z + .30), (1.12, z + .84), (.70, z + 1.22), (.20, z + 1.36)], S, seg=14)
    for ring_, (dist, z0, w, h, n, tilt) in enumerate(((1.26, .04, .42, .92, 9, -8), (.96, .62, .36, .80, 7, -26), (.52, 1.06, .28, .58, 5, -34))):
        for i in range(n):
            a = math.tau * (i + .5 * (ring_ % 2)) / n + math.pi / 2
            if ring_ == 0 and abs(math.sin(a) + 1) < .16:
                continue
            shell(k, a, dist, z + z0, w, h, tilt, (B, M, B)[ring_] if i % 3 else "Team")
    k.lathe([(.50, 0), (.60, .10), (.52, .30)], F, (0, -1.10, z + .42), (90, 0, 0), 12)  # entrance
    k.lathe([(.46, 0), (.46, .32)], G, (0, -1.10, z + .42), (90, 0, 0), 12)
    for i in range(10):
        a = math.tau * i / 10
        k.cyl(.07, 0, .28, (math.cos(a) * .50, -1.40, z + .42 + math.sin(a) * .50), B, (90, 0, 0), 5)
    with k.at((0, -1.02, z + 1.28), rx=10):
        horse_skull(k, 1.65)
    for sx in (1, -1):  # claws resting in front
        k.tube([(sx * 1.16, -.60, z + .50), (sx * 1.52, -1.00, z + .72), (sx * 1.30, -1.46, z + .30)], [.22, .20, .15], M, 9)
        with k.whole(), k.at((sx * 1.18, -1.52, z + .20), rz=sx * 24):
            k.cyl(.15, .02, .46, (sx * .08, 0, 0), B, (90, 0, sx * 14), 6)
            k.cyl(.12, .02, .38, (-sx * .10, 0, 0), B, (90, 0, sx * -14), 6)
        for y in (.30, .95):
            rib(k, [(sx * 1.14, y, z + .52), (sx * 1.58, y + .06, z + .74), (sx * 1.62, y + .12, z + .02)], .13)
    for i in range(6):
        k.cyl(.10, 0, .50, (0, -.30 + i * .26, z + 1.42 - abs(i - 1.5) * .10), "Team", (-20 - i * 8, 0, 0), 6)
    for x, y, r in ((.72, -.70, .16), (-.80, -.62, .18), (.94, .60, .15)):
        eye(k, (x, y, z + 1.02), r, (x, y, .4))


def hive(k):
    """Hive Tower."""
    z = big_plinth(k, 2, 2)
    roots(k, z, .84, 12, .66, .17)
    k.lathe([(1.12, z), (1.00, z + .30), (.78, z + .90), (.74, z + 1.60), (.92, z + 2.14), (1.02, z + 2.36), (.88, z + 2.44)], M, seg=14)
    for i in range(4):  # flying buttresses
        a = math.tau * (i + .5) / 4
        c, s = math.cos(a), math.sin(a)
        k.tube([(c * 1.86, s * 1.86, z), (c * 1.80, s * 1.80, z + .70), (c * 1.40, s * 1.40, z + 1.36), (c * .78, s * .78, z + 1.76)], [.26, .20, .17, .14], F, 9)
        k.cyl(.13, 0, .50, (c * 1.80, s * 1.80, z + .72), B, (0, 22, math.degrees(a)), 6)
    for row, (zz, r, n) in enumerate(((.62, .90, 7), (1.10, .78, 6), (1.58, .77, 7))):  # brood cells
        for i in range(n):
            a = math.tau * (i + .5 * (row % 2)) / n + .3
            with k.whole(), k.at((math.cos(a) * r, math.sin(a) * r, z + zz), 0, 90, math.degrees(a)):
                k.cyl(.21, .19, .09, (0, 0, -.02), S, (0, 0, 30), 6)
                k.cyl(.15, .15, .10, (0, 0, 0), G, (0, 0, 30), 6)
    for i in range(8):  # battlements of bone
        a = math.tau * i / 8
        k.box((.24, .30, .52), (math.cos(a) * .92, math.sin(a) * .92, z + 2.58), "Team" if i % 2 else B, (0, 0, math.degrees(a)), .05, .72)
    maw(k, (0, 0, z + 2.40), .54, 90, 12)
    eggs(k, [(1.26, -1.20, z, .28), (-1.34, -1.02, z, .24), (.20, -1.48, z, .22), (1.44, .30, z, .22), (-1.20, 1.28, z, .27), (.70, 1.44, z, .20), (-1.54, .20, z, .18)])
    for sx in (1, -1):
        k.tube([(sx * .74, -.10, z + 1.90), (sx * 1.26, -.30, z + 2.10), (sx * 1.52, -.46, z + 2.62), (sx * 1.26, -.62, z + 3.02)], [.14, .12, .09, .03], A, 8)
        k.ball(.21, (sx * 1.24, -.64, z + 3.08), G, 1)
    banner(k, (0, -.96, z + 2.20), .60, 1.10, 14)


def bastion(k):
    """Bone Bastion: a wall of ribs, two squares wide."""
    z = big_plinth(k, 2, 1)
    k.box((3.10, .52, .60), (0, .06, z + .28), F, bevel=.12)
    k.box((2.90, .40, 1.30), (0, .10, z + .80), S, taper=(.94, .8), bevel=.10)
    for i in range(7):  # overlapping tombstone plates
        x = -1.32 + i * .44
        h = 1.42 if i % 2 else 1.24
        k.plate([(-.25, 0), (.25, 0), (.27, h * .70), (.15, h * .94), (0, h), (-.15, h * .94), (-.27, h * .70)], .12, B if i % 2 else "Team", (x, -.24 - (.07 if i % 2 else 0), z + .06), (-4, 0, 0), .03)
    for i in range(8):  # battlement of teeth
        k.box((.24, .34, .42), (-1.36 + i * .388, .10, z + 1.60), B, (0, (i - 3.5) * 1.4, 0), .06, .70)
    for sx in (1, -1):
        for y in (-.46, .50):
            rib(k, [(sx * 1.52, y, z), (sx * 1.70, y * .9, z + .76), (sx * 1.48, y * .6, z + 1.44), (sx * 1.10, y * .3, z + 1.86)], .15)
        with k.at((sx * .66, -.44, z + .98), s=1.5):
            skull(k)
        k.tube([(sx * 1.24, .20, z + 1.30), (sx * 1.40, .16, z + 1.86), (sx * 1.18, -.06, z + 2.20)], [.12, .09, .02], A, 8)
        k.ball(.13, (sx * 1.16, -.08, z + 2.24), G, 1)
    eye(k, (0, -.42, z + 1.06), .27)
    for i in range(7):  # spines behind
        k.cyl(.09, 0, .56, (-1.20 + i * .40, .30, z + .70 + (i % 2) * .30), B, (-68, 0, 0), 6)
    for i in range(5):
        with k.at((-1.2 + i * .6, .30, z)):
            tentacle(k, math.pi / 2 + (i - 2) * .2, .1, .10, .32, .10, M)


def brood_mother(k):
    """Brood Mother: too heavy to walk, never alone."""
    z = big_plinth(k, 2, 2)
    # The abdomen, swollen with eggs
    k.tube([(0, 1.52, z + .52), (0, 1.10, z + .78), (0, .46, z + .84), (0, -.10, z + .70)], [.34, .86, .98, .62], M, 14)
    for i in range(4):
        k.ring((.80, .985, .97, .80)[i], .09, (0, 1.22 - i * .38, z + (.74, .82, .83, .78)[i]), F, (90, 0, 0), 14, h=.14)
    for x, y, zz, r in ((.62, .70, 1.34, .24), (-.58, .86, 1.36, .27), (.10, .98, 1.62, .26), (-.16, .42, 1.70, .20), (.86, .30, 1.00, .20), (-.90, .36, 1.02, .22), (.40, 1.36, 1.24, .20)):
        k.ball(r, (x, y, z + zz), G, 1)
        k.ring(r * .96, .06, (x, y, z + zz - .02), A, (math.degrees(math.atan2(-(y - .6), 1.2)), math.degrees(math.atan2(x, 1.2)), 0), 10)
    for sx in (1, -1):
        for y0, y1, r in ((-.10, -.96, .15), (.36, .10, .15), (.84, 1.18, .14)):
            rib(k, [(sx * .62, y0, z + .72), (sx * 1.28, (y0 + y1) / 2, z + 1.38), (sx * 1.62, y1 * .96, z + .70), (sx * 1.58, y1, z + .02)], r)
    # The queen herself
    k.tube([(0, -.16, z + .72), (0, -.52, z + 1.04), (0, -.66, z + 1.54), (0, -.72, z + 1.98)], [.52, .36, .28, .22], M, 12)
    for i in range(3):
        for sx in (1, -1):
            rib(k, [(0, -.86 + i * .03, z + 1.20 + i * .20), (sx * .30, -.84, z + 1.26 + i * .20), (sx * .36, -.50, z + 1.36 + i * .20)], .05)
    k.tube([(0, -.74, z + 1.94), (0, -.86, z + 2.22)], [.17, .15], M, 9)
    with k.at((0, -.90, z + 2.18), rx=10, s=1.45):
        skull(k, 1, .05)
        with k.at((0, .02, .33)):
            crest(k, "queen", "Team", 1.05)
    for sx in (1, -1):
        k.tube([(sx * .20, -.68, z + 1.88), (sx * .74, -.66, z + 1.66), (sx * .62, -1.22, z + 1.50), (sx * .34, -1.40, z + 1.62)], [.15, .12, .10, .07], A, 8)
        for t in (-1, 0, 1):
            k.cyl(.035, 0, .26, (sx * .34 + t * .06, -1.44, z + 1.62), B, (96, 0, t * 12), 5)
        k.tube([(sx * .24, -.50, z + 1.96), (sx * .60, -.10, z + 2.40), (sx * .84, -.20, z + 2.86)], [.09, .06, .01], B, 7)
    k.ball(.24, (0, -1.44, z + 1.66), G, 1, (1, 1, 1.2))
    eggs(k, [(1.34, -1.36, z, .22), (-1.40, -1.30, z, .26), (.70, -1.54, z, .18), (-.66, -1.50, z, .16), (1.40, 1.46, z, .24), (-1.42, 1.44, z, .20)])
    k.drape([[(x * (.26 + .10 * i), -.36 + .22 * i, z + 1.96 - .16 * i - .10 * abs(x)) for x in (-1, -.5, 0, .5, 1)] for i in range(5)], "Team", .04, (0, 0, .02))


def womb(k):
    """Womb of Stone: something royal petrified around its young."""
    z = big_plinth(k, 2, 2)
    roots(k, z, .90, 9, .52, .15)
    k.lathe([(.96, z), (1.12, z + .36), (1.16, z + .90), (.98, z + 1.50), (.62, z + 1.98), (.34, z + 2.22), (.30, z + 2.40)], "Stone", seg=14)
    # The crack with the light inside
    k.plate([(-.10, -.62), (.12, -.50), (.22, -.10), (.34, .26), (.14, .70), (.02, .54), (-.20, .74), (-.32, .30), (-.18, .04), (-.30, -.26)], .34, G, (0, -1.00, z + 1.00), (-8, 0, 0))
    k.plate([(-.20, -.78), (.20, -.70), (.36, -.14), (.50, .28), (.22, .90), (.02, .70), (-.28, .94), (-.48, .32), (-.32, .04), (-.46, -.30)], .24, S, (0, -.98, z + 1.00), (-8, 0, 0))
    for i in range(5):  # ribs hugging it
        a = math.tau * (i + .5) / 5 + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        rib(k, [(c * 1.62, s * 1.62, z), (c * 1.56, s * 1.56, z + .90), (c * 1.16, s * 1.16, z + 1.70), (c * .50, s * .50, z + 2.24)], .20)
    for i in range(5):
        a = math.tau * i / 5 + math.pi / 2 + .35
        shell(k, a, 1.20, z + .02, .40, 1.02, 6, "Stone" if i % 2 else B)
    for sx in (1, -1):  # stone hands folded over it
        k.tube([(sx * .36, -.10, z + 2.10), (sx * 1.04, -.50, z + 1.86), (sx * .84, -1.18, z + 1.42), (sx * .40, -1.30, z + 1.34)], [.18, .17, .14, .11], "Stone", 9)
        for t in range(4):
            k.tube([(sx * .42, -1.28, z + 1.42 - t * .09), (sx * .20, -1.36, z + 1.38 - t * .10)], [.05, .03], "Stone", 6)
        eye(k, (sx * .70, -.84, z + 1.70), .13, (sx * .6, -1, .4))
    with k.at((0, -.16, z + 2.30), rx=12, s=1.5):
        skull(k)
        with k.at((0, .02, .32)):
            crest(k, "queen", "Team", 1.05)
    k.drape([[(x * (.30 + .12 * i), .18 + .22 * i, z + 2.34 - .30 * i) for x in (-1, -.5, 0, .5, 1)] for i in range(6)], "Team", .05, (0, .03, 0))
    eggs(k, [(.62, -1.52, z, .15), (-.70, -1.50, z, .18), (1.50, .10, z, .15), (-1.54, .30, z, .16)])


def throne_king(k, role):
    """The two rooted Kings."""
    z = plinth(k, .80)
    roots(k, z, .44, 8, .34)
    if role == "supporter":  # The Nesting King sits in his brood
        k.lathe([(.60, z), (.68, z + .20), (.58, z + .42), (.46, z + .44)], F, seg=12)
        eggs(k, [(math.cos(a) * .56, math.sin(a) * .56, z + .26, r) for a, r in ((.2, .16), (1.2, .19), (2.3, .16), (3.3, .18), (4.2, .13), (5.2, .15))])
        k.tube([(0, .06, z + .30), (0, .08, z + .76), (0, .02, z + 1.20), (0, -.04, z + 1.46)], [.34, .30, .26, .18], M, 12)
        for sx in (1, -1):
            k.tube([(sx * .22, .02, z + 1.22), (sx * .56, .02, z + .98), (sx * .44, -.44, z + .92)], [.10, .09, .06], A, 8)
            k.tube([(sx * .20, .18, z + 1.20), (sx * .58, .34, z + 1.46), (sx * .66, .16, z + 1.86)], [.09, .07, .02], A, 8)
            k.ball(.12, (sx * .66, .14, z + 1.90), G, 1)
        k.ball(.17, (0, -.46, z + .96), G, 1, (1, 1, 1.2))
    else:  # The Buried King claws his way out of the slabs
        for i in range(6):
            shell(k, math.tau * i / 6 + .52, .58, z + .02, .30, .90, 10, "Stone" if i % 2 else B)
        k.lathe([(.60, z), (.52, z + .36), (.36, z + .60)], "Stone", seg=12)
        k.tube([(0, .06, z + .40), (0, .04, z + .90), (0, -.04, z + 1.36)], [.36, .32, .20], M, 12)
        for sx in (1, -1):
            k.tube([(sx * .26, 0, z + 1.10), (sx * .66, -.06, z + 1.22), (sx * .62, -.46, z + .86)], [.14, .13, .10], B, 8)
            for t in (-1, 0, 1):
                k.cyl(.035, 0, .22, (sx * .62 + t * .07, -.50, z + .84), B, (120, 0, 0), 5)
        eye(k, (0, -.36, z + .98), .13)
    k.drape([[(x * (.24 + .08 * i), .20 + .10 * i, z + 1.36 - .24 * i) for x in (-1, -.5, 0, .5, 1)] for i in range(5)], "Team", .04, (0, .03, 0))
    with k.at((0, -.10, z + 1.42), rx=8, s=1.25):
        skull(k, 1, .03)
        with k.at((0, .02, .33)):
            crest(k, "king", "Team", .92)


# --- Hosts of the Virus

HUNCH = {"archer": dict(lean=20, step=.10, spread=.22, crouch=.35, twist=0), "fighter": dict(lean=32, step=.18, spread=.26, crouch=.55, twist=8)}
GIRTH = {"pawn": (.92, 1.02), "bishop": (.96, 1.16), "queen": (.98, 1.22), "king": (1.12, 1.24)}


@part_of("spike")
def claw(k, p, aim=100, s=1.0, n=3):
    for t in range(n):
        q = t - (n - 1) / 2
        k.cyl(.030 * s, 0, .20 * s, Vector(p) + Vector((q * .055 * s, -.03, 0)), B, (aim, 0, q * 14), 5)


@part_of("spike")
def scythe(k, p, s=1.0, rx=0, rz=0):
    """Blade of bone growing out of an arm."""
    with k.whole(), k.at(p, rx, 0, rz, s):
        k.tube([(0, .06, .10), (0, -.20, .18), (0, -.48, .02), (0, -.62, -.34), (0, -.60, -.66)], [.07, .085, .075, .05, .004], B, 4)
        k.ball(.09, (0, .02, .08), M, 1)


def ghoul(k, z, base, role):
    """Hunched torso, spine and head; returns its joints."""
    w, h = GIRTH[base]
    b = Body(z, w, h, **HUNCH[role])
    robe = base in ("bishop", "queen") or (base == "king" and role == "archer")
    if robe:
        b.hip.y = .06
        k.lathe([(.46 * w, z + .02), (.40 * w, z + .20 * h), (.26 * w, z + .44 * h), (.20 * w, b.hip.z + .10)], S, seg=12)
        skirt(k, z + .05, b.hip.z + .06, .50 * w, .24 * w, 9, "Team", None, .84, 0, .04, .02)
        for i in range(8):
            tentacle(k, math.tau * i / 8 + .2, .36 * w, z + .08, .26 * w, .07, M if i % 2 else A)
    else:
        for i, sx in SIDES:  # legs that bend the wrong way
            foot = b.feet[i]
            hip = b.hips[i]
            j = hip + Vector((sx * .16, -.20, -.12)) * w
            heel = foot + Vector((0, .16, .22)) * w
            k.tube([hip, j], [.13 * w, .10 * w], M, 9)
            k.tube([j, heel], [.095 * w, .065 * w], M, 9)
            k.tube([heel, foot + Vector((0, -.02, .05))], [.065 * w, .075 * w], S, 9)
            k.ball(.10 * w, j, B, 1)
            claw(k, foot + Vector((0, -.02, .04)), 92, .8 * w)
    k.tube([b.hip, b.waist, b.chest, b.neck], [.17 * w, .15 * w, .27 * w, .20 * w], M, 10)
    for i in range(3):  # ribs
        c = b.chest + b.up * (i - 1.2) * .10 * h
        for sx in (1, -1):
            rib(k, [c + Vector((sx * .02, -.22 * w, 0)), c + Vector((sx * .22 * w, -.17 * w, .02)), c + Vector((sx * .28 * w, .06 * w, .06))], .042 * w)
    for i in range(5):  # spines
        t = i / 4
        p = b.hip.lerp(b.neck, .15 + t * .8) + Vector((0, (.16 + .10 * math.sin(t * 3)) * w, 0))
        k.cyl(.060 * w, 0, (.20 + .14 * math.sin(t * 3)) * w, p, B, (-58 + b.lean * .2, 0, 0), 6)
    for i, sx in SIDES:
        k.ball(.145 * w, b.sh[i], F, 1)
    n = b.neck
    with k.at((n.x, n.y - .08 * w, n.z + .02), rx=6, s=w * (1.18 if base != "pawn" else 1.1)):
        skull(k, 1, .05 if role == "fighter" else .02)
        with k.at((0, .02, .32)):
            crest(k, base, "Team", .92)
    return b


@part_of("sac")
def back_sacs(k, b, s=1.0):
    for x, y, zz, r in ((.16, .26, .06, .15), (-.17, .24, .0, .17), (.02, .34, -.14, .16), (.02, .26, .20, .12)):
        k.ball(r * s * b.w, b.chest + Vector((x, y, zz)) * b.w, G, 1)


def host(k, base, role):
    z = plinth(k, {"pawn": .66, "bishop": .70, "queen": .74, "king": .78}[base])
    b = ghoul(k, z, base, role)
    w = b.w
    if role == "archer":
        if base == "pawn":  # Spore Spitter: a tail that spits
            back_sacs(k, b)
            for i, sx in SIDES:
                p = b.hand(i, .02, -.34, -.24)
                reach(k, b, i, p, M, A, .075, None, M)
                claw(k, p)
            t = b.hip + Vector((0, .10, .06))
            k.tube([t, t + Vector((0, .42, .10)), t + Vector((0, .56, .62)), t + Vector((0, .26, 1.06)), t + Vector((0, -.16, 1.10))], [.12, .13, .11, .09, .07], A, 9)
            k.ball(.17, t + Vector((0, -.18, 1.10)), G, 1, (1, 1.15, 1))
            for q in range(5):
                a = math.tau * q / 5
                k.cyl(.035, 0, .26, t + Vector((math.cos(a) * .11, -.24, 1.10 + math.sin(a) * .11)), B, (90, 0, 0), 5)
        elif base == "bishop":  # Blight Prophet: staff with a censer of spores
            r, l = b.hand(0, .16, -.34, -.06), b.hand(1, .02, -.44, .02)
            reach(k, b, 0, r, M, A, .075, None, M)
            reach(k, b, 1, l, M, A, .075, None, M)
            claw(k, l, 60)
            k.tube([r - Vector((0, 0, .74)), r, r + Vector((.02, 0, .70)), r + Vector((-.06, -.10, 1.02)), r + Vector((-.16, -.34, .98))], [.035, .04, .04, .035, .02], B, 7)
            c = r + Vector((-.16, -.36, .68))
            k.tube([c + Vector((0, 0, .28)), c + Vector((0, 0, .14))], .014, "Dark", 5)
            k.ball(.15, c, G, 1)
            for q in range(4):
                a = math.tau * q / 4
                rib(k, [c + Vector((0, 0, .19)), c + Vector((math.cos(a) * .19, math.sin(a) * .19, 0)), c + Vector((0, 0, -.20))], .03)
            k.ball(.10, l + Vector((0, -.12, .14)), G, 1)
        elif base == "queen":  # Mistress of Spores: mushrooms for a train
            for i, sx in SIDES:
                p = b.hand(i, .26, -.30, .14)
                reach(k, b, i, p, M, A, .07, (sx * .6, .2, -1), M)
                claw(k, p, 40, .8, 4)
                k.ball(.12, p + Vector((0, -.06, .24)), G, 1)
            for x, y, hh, r in ((.40, .34, .62, .28), (-.42, .30, .78, .32), (.02, .56, .52, .26), (.52, -.10, .34, .20), (-.54, -.12, .30, .19)):
                k.tube([(x * .8, y * .8, z), (x, y, z + hh)], [.08, .06], "Paper", 8)
                k.lathe([(r, 0), (r * .94, r * .30), (r * .55, r * .66), (.02, r * .78)], A if r > .25 else F, (x, y, z + hh - .02), seg=12)
                k.lathe([(r * .86, -.02), (r * .86, .01)], G, (x, y, z + hh - .02), seg=12)
            back_sacs(k, b, .8)
        else:  # The Weeping King
            for i, sx in SIDES:
                p = b.hand(i, .20, -.34, -.10)
                reach(k, b, i, p, M, A, .08, None, M)
                claw(k, p, 80, 1.0)
                for t in range(4):  # tears run down from the crown
                    q = b.neck + Vector((sx * (.10 + .05 * t), -.30 - .04 * t, .10 - .15 * t)) * w
                    k.ball(.055 - .004 * t, q, G, 1, (1, 1, 1.5))
            for i in range(5):  # floating sacs behind him
                a = math.pi * (i + .5) / 5
                c = b.neck + Vector((math.cos(a) * .72, .30, .10 + math.sin(a) * .56))
                k.ball(.15, c, G, 1)
                k.tube([b.chest + Vector((0, .20, 0)), (b.chest + c) / 2 + Vector((0, .20, 0)), c], [.05, .035, .03], A, 7)
            cape(k, b, "Team", back=.30, low=.05)
        return
    if base == "bishop":  # Cult Reaper
        r, l = b.hand(0, .06, -.40, -.06), b.hand(1, -.02, -.30, -.34)
        reach(k, b, 0, r, M, A, .08, None, M)
        reach(k, b, 1, l, M, A, .08, None, M)
        d = (r - l).normalized()
        k.tube([l - d * .50, l, r, r + d * .72], [.035, .04, .04, .035], "Wood", 7)
        tip = r + d * .70
        with k.whole():
            k.tube([tip + Vector((.10, .04, .02)), tip + Vector((-.16, -.12, .16)), tip + Vector((-.56, -.30, .10)), tip + Vector((-.90, -.42, -.26))], [.07, .09, .065, .004], B, 4)
            k.ball(.08, tip, G, 1)
        cape(k, b, S, back=.34, low=.08, flare=.40)
    elif base == "king":  # The Hollow King: nothing inside but light
        k.ball(.20 * w, b.chest + Vector((0, -.12, 0)), G, 1, (1, 1, 1.2))
        for i, sx in SIDES:
            p = b.hand(i, .30, -.40, -.10)
            reach(k, b, i, p, B, M, .11, (sx, .2, .1), M)
            claw(k, p, 104, 2.0, 4)
        cape(k, b, "Team", back=.36, low=.05)
    else:  # Plague Ghoul
        for i, sx in SIDES:
            e = b.hand(i, .24, -.18, .10 if i == 0 else -.06)
            reach(k, b, i, e, M, M, .09, (sx, .5, .4), M)
            scythe(k, e, 1.0 * w, -8, sx * -10)
        k.ball(.13 * w, b.waist + Vector((0, -.14, .02)), G, 1)


def beast(k, z, role):
    """Four-legged hunter with a horse's skull, 3.3 long."""
    lean = role == "fighter"
    if lean:
        spine = [(0, 1.20, z + .92), (0, .66, z + .98), (0, .06, z + .92), (0, -.52, z + 1.16), (0, -.84, z + 1.48), (0, -1.02, z + 1.72)]
        girth = [.16, .28, .24, .36, .22, .17]
    else:
        spine = [(0, 1.16, z + .78), (0, .70, z + .92), (0, .10, z + 1.02), (0, -.46, z + 1.02), (0, -.80, z + 1.26), (0, -1.02, z + 1.50)]
        girth = [.20, .36, .33, .38, .24, .17]
    k.tube(spine, girth, M, 12)
    for i in range(4):
        y = -.52 + i * .20
        for sx in (1, -1):
            rib(k, [(sx * .04, y - .04, z + .66), (sx * .34, y, z + .82), (sx * .36, y + .06, z + 1.10), (sx * .16, y + .10, z + 1.34)], .055)
    with k.at((0, -1.08, z + (1.76 if lean else 1.54)), rx=-14 if lean else 4):
        horse_skull(k, 1.25)
    for i in range(9):  # mane and spines
        t = i / 8
        y = -.92 + t * 1.86
        zz = z + (1.62 - .30 * t if lean else 1.50 - .32 * t) - (.24 * math.sin(t * 3.1) if lean else .0)
        long = (.30 if lean else .52) * (1 - .4 * t)
        k.cyl(.075, 0, long, (0, y, zz - .06), "Team" if i % 2 == 0 else B, (-24 - t * 22, 0, 0), 6)
    for sx in (1, -1):
        for front, y in ((True, -.52), (False, .84)):
            hip = Vector((sx * .26, y, z + (1.0 if front else .94)))
            if front and lean:  # forelegs are blades
                e = hip + Vector((sx * .34, -.26, .14))
                k.tube([hip, e], [.16, .11], M, 9)
                k.tube([e, e + Vector((-sx * .02, -.40, -.02))], [.11, .09], M, 9)
                scythe(k, e + Vector((-sx * .02, -.42, -.02)), 1.30, 4, sx * -6)
                continue
            foot = Vector((sx * .40, y + (-.18 if front else .10) - (.10 if sx > 0 else -.10), z))
            j = ik(hip, foot + Vector((0, .10, .26)), .42, (sx * .3, -1 if not front else 1, 0))
            k.ball(.18, hip, F, 1)
            k.tube([hip, j], [.16, .10], M, 9)
            k.tube([j, foot + Vector((0, .10, .26))], [.095, .06], M, 9)
            k.tube([foot + Vector((0, .10, .26)), foot + Vector((0, 0, .06))], [.06, .08], S, 9)
            k.ball(.10, j, B, 1)
            claw(k, foot + Vector((0, -.03, .05)), 92, 1.0)
        if lean:  # it also needs front legs to stand on
            hip, foot = Vector((sx * .18, -.30, z + .96)), Vector((sx * .34, -.62 - sx * .10, z))
            j = ik(hip, foot + Vector((0, .08, .22)), .42, (sx * .3, 1, 0))
            k.tube([hip, j], [.13, .09], M, 9)
            k.tube([j, foot + Vector((0, .08, .22))], [.085, .055], M, 9)
            k.tube([foot + Vector((0, .08, .22)), foot + Vector((0, 0, .06))], [.055, .07], S, 9)
            claw(k, foot + Vector((0, -.03, .05)), 92, .9)


def knight_host(k, role):
    z = big_plinth(k, 1, 2)
    beast(k, z, role)
    if role == "fighter":  # Rabid Hunter
        k.tube([(0, 1.16, z + .92), (.05, 1.46, z + 1.04), (.16, 1.62, z + 1.40), (.08, 1.56, z + 1.74)], [.12, .09, .06, .01], A, 8)
        for x, y, zz, r in ((.20, .44, 1.14, .13), (-.18, .62, 1.16, .15), (.02, .84, 1.20, .13)):
            k.ball(r, (x, y, z + zz), G, 1)
    else:  # Spine Stalker: the tail throws its own spines
        k.tube([(0, 1.10, z + .84), (0, 1.52, z + 1.04), (0, 1.60, z + 1.66), (0, 1.18, z + 2.20), (0, .56, z + 2.36), (0, .14, z + 2.24)], [.19, .17, .14, .12, .10, .09], A, 10)
        k.ball(.24, (0, .06, z + 2.22), G, 1, (1, 1.2, 1))
        for q in range(7):
            a = math.tau * q / 7
            k.cyl(.05, 0, .50, (math.cos(a) * .17, -.04, z + 2.22 + math.sin(a) * .17), B, (92 + math.sin(a) * 14, 0, math.cos(a) * 14), 6)
        for i in range(4):
            k.cyl(.06, 0, .30, (0, 1.68 - i * .06, z + 1.20 + i * .26), B, (-70 + i * 22, 0, 0), 6)
        for x, y, zz, r in ((.26, .36, 1.18, .15), (-.26, .54, 1.16, .17), (.10, .84, 1.14, .14)):
            k.ball(r, (x, y, z + zz), G, 1)
    k.drape([[(x * .44, -.16 + i * .22, z + (1.36 if role == "archer" else 1.22) - .06 * i - .52 * abs(x) ** 1.6) for x in (-1, -.6, 0, .6, 1)] for i in range(4)], "Team", .035)


def obelisk(k):
    """Bile Obelisk: walks slowly, sees far."""
    z = plinth(k, .74)
    for i in range(9):
        tentacle(k, math.tau * i / 9, .22, z + .16, .50 if i % 2 else .40, .12, M if i % 2 else A)
    k.lathe([(.34, z + .10), (.42, z + .28), (.30, z + .44)], M, seg=12)
    k.box((.62, .62, .34), (0, 0, z + .52), "Stone", bevel=.06)
    k.box((.52, .52, 1.36), (0, 0, z + 1.34), "Stone", taper=.72, bevel=.05)
    for r in range(4):  # veins of bile
        with k.at((0, 0, 0), rz=90 * r):
            k.plate([(-.03, -.52), (.05, -.30), (-.02, -.06), (.06, .16), (0, .50), (-.05, .14), (.02, -.08), (-.07, -.30)], .05, G, (0, -.235, z + 1.34), (4.2, 0, 0))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        rib(k, [(math.cos(a) * .44, math.sin(a) * .44, z + .40), (math.cos(a) * .54, math.sin(a) * .54, z + 1.10), (math.cos(a) * .42, math.sin(a) * .42, z + 1.78)], .08)
    k.box((.58, .58, .16), (0, 0, z + 2.06), M, bevel=.04)
    with k.at((0, 0, z + 2.12)):
        crest(k, "rook", "Team", 1.05)
    eye(k, (0, -.04, z + 2.46), .21)
    banner(k, (0, -.30, z + 1.98), .32, .60, -9)


def abomination(k):
    """Siege Abomination: a keep that learned to crawl."""
    z = big_plinth(k, 2, 2)
    k.tube([(0, 1.12, z + .92), (0, .54, z + 1.20), (0, -.10, z + 1.62), (0, -.56, z + 1.86)], [.50, .72, .86, .50], M, 14)
    k.ball(.62, (0, .98, z + .92), F, 1, (1.1, 1, .9))
    for x, y, zz, r in ((.36, 1.36, 1.10, .22), (-.32, 1.30, 1.34, .26), (.06, 1.56, .86, .20), (-.50, 1.34, .74, .18)):
        k.ball(r, (x, y, z + zz), G, 1)
    for sx in (1, -1):
        # Arms like battering rams with scythes
        sh, el, ha = Vector((sx * .76, -.24, z + 1.84)), Vector((sx * 1.46, -.40, z + 1.36)), Vector((sx * 1.22, -1.14, z + .56))
        k.ball(.42, sh, B, 1, (1.05, 1.1, .9))
        for i in range(3):
            k.cyl(.12, 0, .42, sh + Vector((sx * (.10 + i * .10), .10 - i * .16, .28)), B, (0, sx * (14 + i * 16), 0), 6)
        k.tube([sh, el], [.30, .24], M, 11)
        k.tube([el, ha], [.25, .30], M, 11)
        k.ball(.24, el, F, 1)
        k.box((.50, .46, .44), ha + Vector((0, -.06, -.08)), B, (0, 0, sx * -10), .12)
        claw(k, ha + Vector((0, -.26, -.16)), 104, 2.2, 4)
        scythe(k, el + Vector((sx * .06, .10, .10)), 1.5, 24, sx * -20)
        # Hind legs
        hip, foot = Vector((sx * .54, 1.00, z + .84)), Vector((sx * 1.16, 1.18, z))
        j = hip + Vector((sx * .46, -.34, .10))
        k.tube([hip, j], [.30, .20], M, 10)
        k.tube([j, foot + Vector((0, 0, .10))], [.20, .16], M, 10)
        k.ball(.20, j, B, 1)
        claw(k, foot + Vector((0, -.06, .08)), 92, 1.7)
    for i in range(3):
        for sx in (1, -1):
            rib(k, [(sx * .06, -.92 + i * .10, z + 1.14 + i * .22), (sx * .56, -.70, z + 1.18 + i * .22), (sx * .84, -.10, z + 1.30 + i * .24)], .09)
    k.ball(.32, (0, -.72, z + 1.40), G, 1, (1, .8, 1.2))
    # The keep grows out of its back
    k.box((1.02, .96, .52), (0, .26, z + 2.24), "Team", (-10, 0, 0), .10, 1.08)
    with k.at((0, .18, z + 2.60), rx=-10):
        for i in range(3):
            for j in range(3):
                if i != 1 or j != 1:
                    k.box((.26, .26, .28), ((i - 1) * .40, (j - 1) * .38, 0), "Team", (0, (i - 1) * 6, 0), .05)
    with k.at((0, -.92, z + 1.86), rx=14, s=2.0):
        skull(k, 1, .07)
    for sx in (1, -1):
        k.tube([(sx * .26, -.80, z + 2.24), (sx * .56, -.86, z + 2.44), (sx * .60, -1.16, z + 2.62)], [.12, .09, .01], B, 7)


def maggot_queen(k):
    """Queen of Maggots: two squares of appetite."""
    z = big_plinth(k, 1, 2)
    path = [(.10, 1.42, .26), (-.10, 1.10, .34), (.06, .70, .40), (0, .26, .46), (0, -.18, .56), (0, -.46, .84), (0, -.54, 1.20)]
    size = [.22, .34, .42, .46, .44, .36, .28]
    pts, rad = curve([Vector((x, y, z + h)) for x, y, h in path], size, 2)
    for i, (p, r) in enumerate(zip(pts, rad)):  # segments like beads
        k.ball(r, p, "Paper" if i % 2 else F, 1, (1, .80, .92))
    for i in range(1, len(pts) - 3):
        p, r = pts[i], rad[i]
        for sx in (1, -1):
            k.cyl(.06, .01, .24, p + Vector((sx * r * .74, 0, -r * .50)), S, (0, sx * 130, 0), 6)
    for x, y, h, r in ((.24, .92, .72, .13), (-.24, .50, .82, .14), (.22, .12, .88, .12), (-.10, 1.24, .62, .12)):
        k.ball(r, (x, y, z + h), G, 1)
    b = Body(z + .66, .98, 1.10, lean=20)
    d = Vector((0, -.58, z + 1.18)) - b.hip
    for v in [b.hip, b.waist, b.chest, b.neck] + b.sh:
        v += d
    k.tube([b.hip, b.waist, b.chest, b.neck], [.24, .17, .25, .17], M, 11)
    for i in range(3):
        c = b.chest + b.up * (i - 1.2) * .10
        for sx in (1, -1):
            rib(k, [c + Vector((sx * .02, -.22, 0)), c + Vector((sx * .22, -.17, .02)), c + Vector((sx * .26, .06, .06))], .042)
    for i, sx in SIDES:
        e = b.hand(i, .34, -.20, .08)
        reach(k, b, i, e, M, M, .095, (sx, .5, .4), M)
        scythe(k, e, 1.25, -4, sx * -8)
        k.ball(.15, b.sh[i], B, 1)
        k.tube([b.sh[i] + Vector((0, .10, -.06)), b.sh[i] + Vector((sx * .34, .10, -.40)), b.sh[i] + Vector((sx * .14, -.32, -.44))], [.08, .07, .04], A, 8)
    n = b.neck
    with k.at((0, n.y - .06, n.z + .02), rx=4, s=1.25):
        skull(k, 1, .06)
        with k.at((0, .02, .32)):
            crest(k, "queen", "Team", 1.02)
    k.drape([[(x * (.24 + .07 * i), n.y + .12 + .14 * i, n.z - .02 - .19 * i) for x in (-1, -.5, 0, .5, 1)] for i in range(5)], "Team", .04, (0, .03, 0))
    eggs(k, [(.52, -1.10, z, .13), (-.54, -.90, z, .15), (-.52, 1.40, z, .14), (.56, 1.10, z, .12)])


SPECIAL = {
    ("pawn", "supporter"): pod, ("pawn", "tanker"): flesh_mound,
    ("bishop", "supporter"): shrine, ("bishop", "tanker"): idol,
    ("knight", "supporter"): burrow, ("knight", "tanker"): den,
    ("rook", "supporter"): hive, ("rook", "tanker"): bastion, ("rook", "archer"): obelisk, ("rook", "fighter"): abomination,
    ("queen", "supporter"): brood_mother, ("queen", "tanker"): womb, ("queen", "fighter"): maggot_queen,
}


def hero(k, base, role):
    if (base, role) in SPECIAL:
        SPECIAL[base, role](k)
    elif base == "king" and role in ("supporter", "tanker"):
        throne_king(k, role)
    elif base == "knight":
        knight_host(k, role)
    else:
        host(k, base, role)


ALL = make_all(hero)
