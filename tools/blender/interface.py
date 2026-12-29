import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Matrix, Vector
import aether
import dragon
import eldritch
import iron
import items
import kit
import paint

SETS = ("normal", "iron", "eldritch", "dragon", "aether")
CARD = (2.40, 3.44)
WINDOW = (0, .82, 1.06, .76)

args = sys.argv[sys.argv.index("--") + 1:]
opt = {a: args[i + 1] if i + 1 < len(args) else "" for i, a in enumerate(args) if a.startswith("--")}
dest = os.environ.get("DEST") or os.path.join(HERE, "..", "..", "scr", "ui", "skin")


def beams(k, x, z, wide, deep, mat, y=0.0, bevel=.02):
    with k.kind("body", join=True):
        for s in (1, -1):
            k.box((2 * x + wide, deep, wide), (0, y, s * z), mat, bevel=bevel)
            k.box((wide, deep, 2 * z + wide), (s * x, y, 0), mat, bevel=bevel)


def rope(k, x, z, r, mat, y=0.0, cut=.0):
    c = cut or .001
    pts = [(-x + c, y, -z), (x - c, y, -z), (x, y, -z + c), (x, y, z - c), (x - c, y, z), (-x + c, y, z), (-x, y, z - c), (-x, y, -z + c)]
    dense = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        a, b = Vector(a), Vector(b)
        n = max(1, round((b - a).length / .08))
        dense += [a.lerp(b, i / n) for i in range(n)]
    k.line(dense + dense[:1], r, mat, closed=True, seg=14)


def four(fn, x, z):
    for sx in (1, -1):
        for sz in (1, -1):
            fn(sx * x, sz * z, sx, sz)


def octagon(w, h, c):
    return [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]


def round_(r, n=40, sx=1.0, sz=1.0):
    return [(math.cos(math.tau * i / n) * r * sx, math.sin(math.tau * i / n) * r * sz) for i in range(n)]


def hexbolt(k, x, z, r, y=0.0, head="Gold", ring="Steel", turn=0.0):
    k.cyl(r * 1.28, r * 1.22, r * .30, (x, y, z), ring, (90, 0, 0), 40, r * .07)
    with k.at((x, y - r * .26, z), ry=turn):
        k.cyl(r, r * .93, r * .62, (0, 0, 0), head, (90, 0, 0), 6, r * .09)


def sinew(k, x, z, r, mat, seed=1, waves=4, amp=.022, y=0.0):
    pts = []
    n = 64
    for a, b in (((-x, -z), (x, -z)), ((x, -z), (x, z)), ((x, z), (-x, z)), ((-x, z), (-x, -z))):
        for i in range(n):
            t = i / n
            q = amp * math.sin(math.tau * t * waves + seed)
            px, pz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            nx, nz = (0, 1) if a[1] == b[1] else (1, 0)
            pts.append((px + nx * q, y + .5 * amp * math.cos(math.tau * t * waves * 2 + seed), pz + nz * q))
    k.line(pts + pts[:1], r, mat, closed=True, seg=14)


def cloud(k, s=1.0, mat="DragonAccent", r=.030):
    with k.at(s=s):
        for (cx, cz, q, a0, turn) in ((0, 0, .17, 200, 470), (-.22, -.02, .11, 20, -400)):
            pts = [(cx + math.cos(math.radians(a0 + turn * t)) * q * (1 - .78 * t), 0, cz + math.sin(math.radians(a0 + turn * t)) * q * (1 - .78 * t)) for t in (i / 26 for i in range(27))]
            k.tube(pts, [r * (1 - .35 * i / 26) for i in range(27)], mat, 12)
        k.tube([(-.16, 0, -.10), (-.34, 0, -.15), (-.54, 0, -.12), (-.72, 0, -.13)], [r, r * .9, r * .6, .004], mat, 12)


def frame(k, s):
    if s == "iron":
        beams(k, 1.13, 1.13, .17, .16, "IronMain", bevel=.03)
        beams(k, 1.035, 1.035, .045, .13, "Steel", bevel=.012)
        rope(k, 1.215, 1.215, .020, "IronAccent", -.03)

        def corner(x, z, sx, sz):
            with k.kind("shoulder", join=True):
                k.plate([(x - sx * a, z - sz * b) for a, b in ((-.115, -.115), (.40, -.115), (.46, -.05), (.46, .055), (.10, .055), (.055, .10), (.055, .46), (-.05, .46), (-.115, .40))], .20, "Steel", (0, -.03, 0), bevel=.018)
            hexbolt(k, x + sx * .01, z + sz * .01, .060, -.13, "IronAccent", "IronDeep", 12)
            for q in (.30,):
                k.ball(.026, (x - sx * q, -.135, z + sz * .035), "IronAccent", s=(1, .6, 1))
                k.ball(.026, (x + sx * .035, -.135, z - sz * q), "IronAccent", s=(1, .6, 1))
        four(corner, 1.10, 1.10)
    elif s == "eldritch":
        beams(k, 1.12, 1.12, .12, .10, "EldDeep", .02, .04)
        sinew(k, 1.145, 1.145, .058, "EldFlesh", 1, 4, .026)
        sinew(k, 1.095, 1.095, .044, "EldMain", 3.6, 4, .034, -.02)
        sinew(k, 1.185, 1.185, .024, "EldAccent", 5.1, 8, .016, -.03)

        def corner(x, z, sx, sz):
            for i, (a, b, ln) in enumerate(((.02, .30, .30), (.30, .02, .30), (.10, .10, .22))):
                eldritch.spike(k, (x - sx * a, -.05, z - sz * b), ((.25 if i == 1 else 1) * sx * (1 if i != 0 else .9), -.35, (.25 if i == 0 else 1) * sz), .20 if i < 2 else .16, .034, "Bone")
            k.ball(.115, (x, -.01, z), "EldFlesh", s=(1, .8, 1))
            k.tube([(x - sx * .02, -.06, z - sz * .02), (x - sx * .16, -.10, z - sz * .05), (x - sx * .22, -.08, z - sz * .16), (x - sx * .14, -.06, z - sz * .21), (x - sx * .10, -.05, z - sz * .15)], [.062, .050, .036, .022, .006], "EldMain", 14)
        four(corner, 1.12, 1.12)
        for x, z in ((-1.12, 1.12), (1.12, -1.12)):
            eldritch.eye(k, (x, -.10, z), .072, (0, -1, 0), "EldMain")
    elif s == "dragon":
        beams(k, 1.13, 1.13, .15, .15, "Lacquer", bevel=.045)
        rope(k, 1.215, 1.215, .022, "DragonAccent", -.02)
        rope(k, 1.040, 1.040, .020, "DragonAccent", -.03)

        def corner(x, z, sx, sz):
            for along in (0, 1):
                with k.at((x, -.095, z), s=(sx, 1, sz)):
                    with k.at((-.13, 0, -.005) if not along else (-.005, 0, -.13), ry=-90 if along else 0, s=(1, 1, -1) if along else 1):
                        cloud(k, .52, r=.050)
            k.plate(round_(.105), .10, "DragonAccent", (x, -.05, z), bevel=.012)
            k.ball(.066, (x, -.115, z), "Jade", s=(1, .7, 1))
        four(corner, 1.125, 1.125)
    elif s == "aether":
        beams(k, 1.13, 1.13, .16, .13, "AetherMain", bevel=.028)
        beams(k, 1.13, 1.13, .060, .05, "AetherAccent", -.06, .010)
        rope(k, 1.035, 1.035, .015, "AetherGlow", -.02)
        rope(k, 1.215, 1.215, .018, "AetherDeep", -.02)

        def corner(x, z, sx, sz):
            k.plate(octagon(.17, .17, .055), .16, "AetherDeep", (x - sx * .02, -.02, z - sz * .02), bevel=.014)
            k.gear(.150, .05, (x - sx * .02, -.115, z - sz * .02), "Gold", teeth=10)
            aether.lens(k, (x - sx * .02, -.13, z - sz * .02), .052, ring="AetherMain")
            for a, b in ((.30, 0), (0, .30)):
                k.box((.15 if a else .185, .17, .15 if b else .185), (x - sx * a, 0, z - sz * b), "AetherDeep", bevel=.016)
                aether.bolt(k, (x - sx * a, -.088, z - sz * b), .030)
        four(corner, 1.12, 1.12)
    else:
        beams(k, 1.13, 1.13, .15, .13, "Wood", bevel=.035)
        rope(k, 1.215, 1.215, .018, "Gold", -.02)
        rope(k, 1.045, 1.045, .015, "Gold", -.02)

        def corner(x, z, sx, sz):
            k.plate(octagon(.125, .125, .045), .14, "Gold", (x, -.02, z), bevel=.018)
            k.box((.125, .03, .125), (x, -.105, z), "Ivory", (0, 45, 0), .012)
        four(corner, 1.12, 1.12)


def button(k, s, lit=False):
    x, z = 1.03, .37
    if s == "iron":
        k.plate(octagon(x, z, .11), .10, "IronMain", bevel=.022)
        beams(k, x - .035, z - .035, .055, .05, "IronAccent", -.045, .012)
        for sx in (1, -1):
            hexbolt(k, sx * (x - .14), 0, .040, -.045, "IronAccent", "Steel", 8)
    elif s == "eldritch":
        with k.carve(), k.kind("body", join=True):
            k.box((2 * x - .06, .14, 2 * z - .06), (0, .02, 0), "EldDeep", bevel=.07)
        sinew(k, x - .03, z - .03, .042, "EldFlesh", 2, 5, .016, -.03)
        sinew(k, x - .055, z - .055, .026, "EldMain", 4.4, 5, .024, -.06)
        for sx in (1, -1):
            for sz in (1, -1):
                eldritch.spike(k, (sx * (x - .06), -.05, sz * (z - .06)), (sx, -.4, sz), .15, .030, "Bone")
    elif s == "dragon":
        k.plate(octagon(x, z, .07), .10, "Lacquer", bevel=.028)
        rope(k, x - .040, z - .040, .020, "DragonAccent", -.05, .07)
        for sx in (1, -1):
            with k.at((sx * (x - .110), -.062, 0), s=(sx, 1, 1)):
                cloud(k, .17, r=.075)
    elif s == "aether":
        k.plate(octagon(x, z, .09), .10, "AetherAccent", bevel=.018)
        beams(k, x - .050, z - .050, .070, .05, "AetherMain", -.045, .014)
        rope(k, x - .105, z - .105, .011, "AetherGlow", -.045)
        for sx in (1, -1):
            for sz in (1, -1):
                aether.bolt(k, (sx * (x - .055), -.078, sz * (z - .055)), .026)
    else:
        k.plate(octagon(x, z, .06), .10, "Wood", bevel=.026)
        rope(k, x - .040, z - .040, .015, "Gold", -.05, .06)


def pattern(k, s, w, h):
    if s == "iron":
        for i in range(-1, 2, 2):
            k.box((.05, .05, 2 * h), (i * w * .52, 0, 0), "IronDeep", bevel=.012)
        for i in range(5):
            z = (i - 2) * h * .42
            k.box((2 * w, .05, .05), (0, 0, z), "IronDeep", bevel=.012)
            for sx in (-1, 1):
                k.ball(.030, (sx * w * .52, -.03, z), "Steel", s=(1, .6, 1))
    elif s == "dragon":
        r = .17
        for row in range(int(2 * h / (r * .92)) + 1):
            for col in range(int(2 * w / (2 * r)) + 2):
                x, z = -w + (col + (row % 2) * .5) * 2 * r, -h + row * r * .92
                if abs(x) < w - r * .4 and abs(z) < h - r * .3:
                    with k.at((x, -.004 * (row % 3), z), rx=-14):
                        k.plate([(math.cos(a) * r * .98, math.sin(a) * r * 1.05) for a in (math.pi + math.pi * i / 10 for i in range(11))] + [(r * .98, r * .3), (-r * .98, r * .3)], .035, "DragonDeep" if (row + col) % 3 else "DragonMain", bevel=.010)
    elif s == "eldritch":
        dice = random.Random(5)
        for i in range(16):
            a = math.tau * i / 16 + .1
            pts = [(math.cos(a + .55 * t + .13 * math.sin(6 * t + i)) * (.60 + 1.35 * t), 0, math.sin(a + .55 * t) * (.60 + 1.75 * t)) for t in (q / 9 for q in range(10))]
            pts = [p for p in pts if abs(p[0]) < w - .06 and abs(p[2]) < h - .06]
            if len(pts) > 3:
                k.tube(pts, [.062 * (1 - .75 * q / len(pts)) for q in range(len(pts))], ("EldMain", "EldFlesh", "EldAccent")[i % 3], 12)
        for _ in range(26):
            x, z = dice.uniform(-w + .1, w - .1), dice.uniform(-h + .1, h - .1)
            if math.hypot(x, z) > .85:
                k.ball(dice.uniform(.03, .065), (x, .0, z), "EldGlow" if dice.random() < .4 else "EldAccent", s=(1, .6, 1))
    elif s == "aether":
        r = .235
        for row in range(-5, 6):
            for col in range(-4, 5):
                x, z = (col + (row % 2) * .5) * r * 1.76, row * r * 1.53
                if abs(x) < w - .16 and abs(z) < h - .16:
                    k.plate([(x + math.sin(math.tau * i / 6) * r * .93, z + math.cos(math.tau * i / 6) * r * .93) for i in range(6)], .04 + .012 * ((row * 3 + col) % 3), "AetherAccent" if (row + 2 * col) % 5 == 0 else "AetherDeep", bevel=.012)
    else:
        for i in range(-3, 4):
            for j in range(-5, 6):
                if abs(i * .30) < w - .1 and abs(j * .30) < h - .1:
                    k.box((.27, .03 + .02 * ((i + j) % 2), .27), (i * .30, 0, j * .30), "Ivory" if (i + j) % 2 else "Wood", bevel=.012)


BACKING = {"iron": "IronMain", "eldritch": "EldDeep", "dragon": "DragonDeep", "aether": "AetherDeep", "normal": "Wood"}


def rim(k, s, w, h):
    if s == "iron":
        beams(k, w - .055, h - .055, .11, .14, "Steel", -.02, .022)
        rope(k, w - .125, h - .125, .014, "IronAccent", -.06)
        four(lambda x, z, sx, sz: (k.plate(octagon(.125, .125, .05), .10, "IronAccent", (x, -.06, z), bevel=.014), hexbolt(k, x, z, .042, -.10, "Steel", "IronDeep", 10)), w - .11, h - .11)
    elif s == "eldritch":
        sinew(k, w - .06, h - .06, .052, "EldFlesh", 1, 7, .014, -.02)
        sinew(k, w - .095, h - .095, .032, "EldMain", 3.8, 7, .020, -.05)
        four(lambda x, z, sx, sz: (k.ball(.080, (x, -.04, z), "EldFlesh"), eldritch.spike(k, (x, -.06, z), (-sx * .9, -.5, -sz * .5), .22, .036, "Bone"), eldritch.spike(k, (x, -.06, z), (-sx * .3, -.5, -sz), .22, .036, "Bone")), w - .07, h - .07)
    elif s == "dragon":
        beams(k, w - .050, h - .050, .095, .13, "Lacquer", -.02, .032)
        rope(k, w - .115, h - .115, .016, "DragonAccent", -.06)
        rope(k, w - .012, h - .012, .016, "DragonAccent", -.03)

        def corner(x, z, sx, sz):
            for along in (0, 1):
                with k.at((x, -.095, z), s=(sx, 1, sz)):
                    with k.at((-.10, 0, -.02) if not along else (-.02, 0, -.10), ry=-90 if along else 0, s=(1, 1, -1) if along else 1):
                        cloud(k, .42, r=.056)
            k.ball(.075, (x, -.11, z), "Jade", s=(1, .7, 1))
            k.torus(.085, .018, (x, -.10, z), "DragonAccent", (90, 0, 0))
        four(corner, w - .10, h - .10)
    elif s == "aether":
        beams(k, w - .055, h - .055, .11, .13, "AetherMain", -.02, .020)
        rope(k, w - .130, h - .130, .012, "AetherGlow", -.03)
        four(lambda x, z, sx, sz: (k.gear(.125, .07, (x, -.075, z), "Gold", teeth=10), k.cyl(.060, .050, .05, (x, -.10, z), "AetherAccent", (90, 0, 0), 24, .010)), w - .11, h - .11)
    else:
        beams(k, w - .050, h - .050, .095, .12, "Wood", -.02, .028)
        rope(k, w - .115, h - .115, .013, "Gold", -.05)
        four(lambda x, z, sx, sz: k.plate(octagon(.085, .085, .03), .09, "Gold", (x, -.06, z), bevel=.012), w - .08, h - .08)


def emblem(k, s):
    if s == "iron":
        k.gear(.74, .12, (0, .06, 0), "IronAccent", teeth=16)
        k.plate(round_(.52), .06, "IronDeep", (0, -.02, 0), bevel=.01)
        for sx in (1, -1):
            with k.at((0, -.07, -.02), ry=sx * 42), k.kind("weapon", join=True):
                k.cyl(.040, .040, 1.30, (0, 0, -.68), "Wood", seg=20)
                k.box((.40, .17, .22), (0, 0, .56), "Steel", bevel=.035)
                k.box((.10, .19, .24), (0, 0, .56), "IronAccent", bevel=.015)
                k.ball(.055, (0, 0, -.70), "IronAccent")
        with k.kind("body", join=True):
            shield = [(0, -.62), (.24, -.44), (.40, -.18), (.45, .14), (.44, .42), (0, .50), (-.44, .42), (-.45, .14), (-.40, -.18), (-.24, -.44)]
            k.plate(shield, .12, "IronAccent", (0, -.17, 0), bevel=.025)
            k.plate([(x * .84, z * .84) for x, z in shield], .14, "IronMain", (0, -.19, 0), bevel=.020)
        iron.skull(k, (0, -.31, .02), .60, "Bone")
        for x in (-1, 1):
            k.ball(.028, (x * .30, -.275, .34), "Gold", s=(1, .6, 1))
    elif s == "eldritch":
        for i in range(9):
            a = math.tau * i / 9 + .2
            pts = [(math.cos(a + 1.1 * t) * (.34 + .50 * t), -.06 * math.sin(t * 5), math.sin(a + 1.1 * t) * (.34 + .50 * t)) for t in (q / 8 for q in range(9))]
            pts.append((pts[-1][0] * .97 - math.sin(a + 1.1) * .10, -.10, pts[-1][2] * .97 + math.cos(a + 1.1) * .10))
            r = [.110 * (1 - .90 * q / 9) for q in range(10)]
            k.tube(pts, r, "EldMain" if i % 2 else "EldAccent", 14)
            for q in range(1, 7):
                p = Vector(pts[q])
                k.torus(r[q] * .34, r[q] * .14, p + Vector((0, -r[q] * .92, 0)), "EldFlesh", (90, 0, 0), seg=16)
        with k.kind("body", join=True):
            k.ball(.42, (0, .02, 0), "EldFlesh", s=(1, .72, 1))
        eldritch.eye(k, (0, -.18, 0), .29, (0, -1, 0), "EldMain")
        for i in range(10):
            a = math.tau * i / 10 + .3
            eldritch.spike(k, (math.cos(a) * .40, -.10, math.sin(a) * .38), (math.cos(a), -.7, math.sin(a)), .15, .034, "Bone")
    elif s == "dragon":
        k.plate(round_(.76), .07, "DragonAccent", (0, .16, 0), bevel=.015)
        k.plate(round_(.70), .08, "Lacquer", (0, .13, 0), bevel=.012)
        for i in range(16):
            a = math.tau * i / 16
            tip = .90 if i % 2 else .84
            k.tube([(math.cos(a) * .66, .08, math.sin(a) * .66), (math.cos(a + .10) * .76, .06, math.sin(a + .10) * .76), (math.cos(a + .02) * tip, .08, math.sin(a + .02) * tip)], [.075, .056, .004], "DragonAccent", 12)
        k.bone("mhead", (0, 0, 0))
        neck = [(.18, -.02, .16), (.44, -.02, .10), (.46, -.02, -.22), (.16, -.02, -.46), (-.22, -.02, -.52), (-.50, .02, -.34)]
        with k.kind("body", join=True):
            k.tube(neck, [.150, .165, .155, .125, .080, .020], "DragonMain", 26)
        line, _ = kit.curve([Vector(q) for q in neck], [.1] * 6, 4)
        for i in range(1, len(line) - 2, 2):
            d = (line[i + 1] - line[i - 1]).normalized()
            out = Vector((-d.z, 0, d.x)) * -1
            q = line[i] + out * .11
            k.tube([q, q + out * .10 - d * .02, q + out * .15 + d * .10], [.046, .034, .004], "DragonAccent", 10)
        with k.at((.20, -.10, .16), rz=-78, s=.98):
            dragon.dragon_head(k, 1, "DragonMain", "mhead", None, 24, "Bone", "Fire", True, "DragonGlow")
        k.ball(.13, (-.17, -.12, -.20), "Jade")
        k.torus(.135, .022, (-.17, -.12, -.20), "DragonAccent", (90, 0, 0))
    elif s == "aether":
        k.gear(.76, .14, (0, .06, 0), "AetherMain", teeth=14)
        k.plate(round_(.55), .08, "AetherDeep", (0, -.01, 0), bevel=.012)
        k.torus(.55, .035, (0, -.05, 0), "Gold", (90, 0, 0), seg=64)
        with k.kind("head", join=True):
            k.plate([(-.25, -.42), (.25, -.42), (.36, -.18), (.40, .16), (.30, .40), (.12, .46), (-.12, .46), (-.30, .40), (-.40, .16), (-.36, -.18)], .20, "AetherAccent", (0, -.10, 0), bevel=.035)
            k.plate([(-.075, -.05), (.075, -.05), (.10, .30), (.055, .58), (-.055, .58), (-.10, .30)], .14, "Ivory", (0, -.20, 0), bevel=.020)
            for sx in (1, -1):
                k.plate([(sx * a, b) for a, b in ((.36, -.10), (.47, .02), (.50, .44), (.42, .60), (.38, .30))], .12, "Ivory", (0, -.10, 0), bevel=.016)
            k.plate([(-.17, -.40), (.17, -.40), (.21, -.13), (-.21, -.13)], .14, "Steel", (0, -.18, 0), bevel=.018)
        for i in range(3):
            with k.fine():
                k.box((.26, .03, .022), (0, -.262, -.20 - i * .065), "Dark", bevel=.004)
        for sx in (1, -1):
            k.plate([(sx * a, b) for a, b in ((.075, .00), (.31, .05), (.33, .15), (.09, .09))], .05, "AetherGlow", (0, -.215, 0), bevel=.008)
    else:
        k.plate(round_(.72), .09, "Gold", (0, .05, 0), bevel=.02)
        for i in range(-2, 3):
            for j in range(-2, 3):
                if math.hypot(i, j) < 2.4:
                    k.box((.225, .05, .225), (i * .235, -.02, j * .235), "Ivory" if (i + j) % 2 else "Wood", bevel=.010)
        with k.kind("head", join=True):
            k.lathe([(.30, -.42), (.33, -.36), (.30, -.28), (.17, -.20), (.13, .06), (.22, .12), (.23, .17), (.17, .20), (.21, .40), (.16, .46), (.03, .50)], "Gold", (0, -.22, 0), seg=40)
            k.box((.075, .075, .28), (0, -.22, .60), "Gold", bevel=.014)
            k.box((.21, .075, .075), (0, -.22, .63), "Gold", bevel=.014)


def back(k, s):
    w, h = CARD[0] / 2 - .02, CARD[1] / 2 - .02
    k.plate(octagon(w, h, .10), .08, BACKING[s], (0, .06, 0), bevel=.02)
    with k.at((0, .0, 0)):
        pattern(k, s, w - .14, h - .14)
    rim(k, s, w, h)
    with k.at((0, -.16, 0), s=.98):
        emblem(k, s)
    for sz in (1, -1):
        with k.at((0, -.05, sz * 1.24)):
            if s == "iron":
                hexbolt(k, 0, 0, .11, 0, "IronAccent", "Steel", 0)
            elif s == "eldritch":
                eldritch.eye(k, (0, 0, 0), .11, (0, -1, 0), "EldMain")
            elif s == "dragon":
                k.ball(.12, (0, 0, 0), "Jade", s=(1, .7, 1))
                k.torus(.135, .024, (0, 0, 0), "DragonAccent", (90, 0, 0))
            elif s == "aether":
                aether.lens(k, (0, 0, 0), .095, ring="AetherMain")
            else:
                k.box((.17, .05, .17), (0, 0, 0), "Gold", (0, 45, 0), .02)


def front(k, s):
    w, h = CARD[0] / 2 - .02, CARD[1] / 2 - .02
    x0, z0, ww, wh = WINDOW
    base = BACKING[s] if s != "dragon" else "Leather"
    lo, hi = z0 - wh, z0 + wh
    k.plate([(-w, h - .1), (-w, -h + .1), (-w + .1, -h), (w - .1, -h), (w, -h + .1), (w, h - .1), (ww, h - .1), (ww, lo), (-ww, lo), (-ww, h - .1)], .08, base, (0, .06, 0), bevel=.004)
    k.box((2 * w - .1, .08, h - hi), (0, .06, (h + hi) / 2), base, bevel=.004)
    rim(k, s, w, h)
    line = {"iron": "Steel", "eldritch": "EldFlesh", "dragon": "DragonAccent", "aether": "AetherMain", "normal": "Gold"}[s]
    with k.at((x0, -.02, z0)):
        rope(k, ww + .005, wh + .005, .024, line)
    for z in (-.02, -.47):
        k.line([(-w + .14 + (2 * w - .28) * i / 20, -.01, z) for i in range(21)], .018, line, seg=12)
    for sx in (1, -1):
        for z in (-.02, -.47):
            k.ball(.034, (sx * (w - .15), -.03, z), line)


def mana(k, s, full=True):
    if s == "iron":
        k.plate(round_(.72, 64), .10, "IronDeep", (0, .12, 0), bevel=.02)
        k.torus(.64, .075, (0, .05, 0), "Steel", (90, 0, 0), seg=64)
        if full:
            k.cyl(.55, .50, .34, (0, .08, 0), "Gold", (90, 0, 0), 6, .060)
            k.cyl(.30, .30, .05, (0, -.25, 0), "Gold", (90, 0, 0), 40, .015)
            k.box((.42, .06, .11), (0, -.30, 0), "IronGlow", (0, 30, 0), .01)
            k.box((.11, .06, .42), (0, -.30, 0), "IronGlow", (0, 30, 0), .01)
        else:
            k.cyl(.50, .50, .05, (0, .08, 0), "Dark", (90, 0, 0), 6, .01)
            for r in (.42, .33, .24):
                k.torus(r, .030, (0, .02, 0), "Steel", (90, 0, 0), seg=48)
    elif s == "eldritch":
        for i in range(7):
            a = math.tau * i / 7 + .3
            k.tube([(math.cos(a) * .30, .10, math.sin(a) * .34 - .06), (math.cos(a) * .58, -.02, math.sin(a) * .60 - .06), (math.cos(a + .25) * .66, -.20, math.sin(a + .25) * .70 - .06)], [.15, .11, .012], "EldMain" if i % 2 else "EldAccent", 14)
        k.ball(.52, (0, .12, -.06), "EldFlesh", s=(1, .5, 1.05))
        if full:
            k.ball(.49, (0, -.12, .02), "EldGlow", s=(.92, .80, 1.16))
            for a in (.5, 2.2, 3.7, 5.2):
                k.tube([(math.cos(a) * .47, -.14, math.sin(a) * .55), (math.cos(a + .35) * .40, -.34, math.sin(a + .35) * .46), (math.cos(a + .8) * .24, -.47, math.sin(a + .8) * .26)], [.055, .040, .010], "EldFlesh", 10)
        else:
            k.ball(.36, (0, -.08, 0), "Dark", s=(1, .35, 1.1))
            for i in range(8):
                a = math.tau * i / 8
                k.tube([(math.cos(a) * .38, -.12, math.sin(a) * .42), (math.cos(a) * .29, -.24, math.sin(a) * .31)], [.075, .015], "EldAccent", 10)
    elif s == "dragon":
        out = [(0, -.74), (.26, -.52), (.50, -.18), (.60, .18), (.54, .50), (.30, .68), (0, .74), (-.30, .68), (-.54, .50), (-.60, .18), (-.50, -.18), (-.26, -.52)]
        if full:
            with k.at((0, .02, 0)):
                k.plate(out, .16, "DragonAccent", bevel=.05)
                k.ball(.62, (0, -.02, .06), "Red", s=(.80, .46, 1.02))
                k.tube([(0, -.20, .56), (0, -.315, .10), (0, -.20, -.50)], [.030, .060, .010], "DragonAccent", 12)
                for i, q in enumerate((.46, .27)):
                    pts = [(math.sin(a) * q, -.02 - .285 * math.sqrt(max(0, 1 - (math.sin(a) * q / .50) ** 2 * .9 - (math.cos(a) * q * 1.2 / .66) ** 2 * .8)), .10 - math.cos(a) * q * 1.22) for a in (math.radians(-78 + 156 * j / 16) for j in range(17))]
                    k.line(pts, .020 - .004 * i, "DragonGlow", seg=10)
        else:
            k.plate(out, .06, "Stone", (0, .06, 0), bevel=.02)
            k.plate([(x * .82, z * .84) for x, z in out], .08, "Dark", (0, .04, 0), bevel=.02)
            k.line([(x, -.0, z) for x, z in out + out[:1]], .035, "DragonAccent", closed=True)
    elif s == "aether":
        k.lathe([(.27, -.74), (.30, -.70), (.30, -.34), (.34, -.30), (.34, -.24)], "Gold", seg=40)
        for z in (-.64, -.54, -.44):
            k.torus(.30, .035, (0, 0, z), "AetherMain", seg=48)
        k.cyl(.10, .14, .08, (0, 0, -.80), "Steel", seg=24)
        prof = [(.30, -.27), (.34, -.14), (.50, .10), (.54, .34), (.44, .58), (.22, .72), (.02, .76)]
        if full:
            k.lathe(items.blown(prof), "AetherGlow", seg=64)
        else:
            k.lathe(items.blown(prof), "Visor", seg=64)
        for i in range(4):
            a = math.tau * i / 4 + math.pi / 4
            k.tube([(math.cos(a) * .33, math.sin(a) * .33, -.26), (math.cos(a) * .53, math.sin(a) * .53, .06), (math.cos(a) * .57, math.sin(a) * .57, .34), (math.cos(a) * .40, math.sin(a) * .40, .64), (0, 0, .80)], .028, "AetherMain", 10)
        if full:
            k.plate([(.10, .50), (-.24, .10), (-.05, .10), (-.14, -.22), (.22, .22), (.03, .22)], .06, "Ring", (0, -.54, .02), (8, 0, 0), .010)
    else:
        k.lathe([(.60, -.10), (.62, 0), (.60, .10)], "Gold", (0, .08, 0), (90, 0, 0), 48)
        with k.at((0, -.04, 0), rx=90):
            k.cyl(.50, .30, .26, (0, 0, 0), "Glass" if full else "Dark", seg=6)


def point(k, s):
    if s == "iron":
        with k.kind("body", join=True):
            k.cyl(.86, .82, .30, (0, .15, 0), "Steel", (90, 0, 0), 6, .06)
            with k.cut():
                k.cyl(.57, .57, 1, (0, .5, 0), "Steel", (90, 0, 0), 64)
        k.torus(.60, .040, (0, -.14, 0), "IronAccent", (90, 0, 0), seg=64)
    elif s == "eldritch":
        k.torus(.68, .110, (0, 0, 0), "EldFlesh", (90, 0, 0), seg=64)
        k.torus(.60, .045, (0, -.08, 0), "EldMain", (90, 0, 0), seg=64)
        for i in range(10):
            a = math.tau * i / 10
            if i % 2:
                eldritch.spike(k, (math.cos(a) * .72, -.04, math.sin(a) * .72), (math.cos(a + .5), -.2, math.sin(a + .5)), .20, .050, "Bone")
            else:
                k.ball(.060, (math.cos(a) * .71, -.11, math.sin(a) * .71), "EldGlow")
    elif s == "dragon":
        k.torus(.62, .050, (0, -.05, 0), "DragonAccent", (90, 0, 0), seg=64)
        for i in range(12):
            a = math.tau * i / 12
            with k.at((math.cos(a) * .72, 0, math.sin(a) * .72), ry=90 - math.degrees(a)):
                k.plate([(-.17, -.10), (.17, -.10), (.18, .02), (.10, .14), (0, .20), (-.10, .14), (-.18, .02)], .07, "Red" if i % 2 else "DragonMain", (0, .02 * (i % 2), 0), bevel=.018)
    elif s == "aether":
        with k.kind("wheel", join=True):
            k.gear(.88, .18, (0, .03, 0), "AetherMain", teeth=14)
            with k.cut():
                k.cyl(.57, .57, 1, (0, .5, 0), "AetherMain", (90, 0, 0), 64)
        k.torus(.61, .045, (0, -.06, 0), "AetherAccent", (90, 0, 0), seg=64)
    else:
        k.torus(.68, .10, (0, 0, 0), "Wood", (90, 0, 0), seg=64)
        k.torus(.60, .035, (0, -.07, 0), "Gold", (90, 0, 0), seg=64)


def now(k, s):
    if s == "iron":
        with k.kind("body", join=True):
            k.cyl(1.00, .93, .26, (0, .16, 0), "Steel", (90, 0, 0), 6, .06)
            with k.cut():
                k.cyl(.62, .62, .5, (0, .20, 0), "Steel", (90, 0, 0), 72)
        k.plate(round_(.66, 64), .10, "IronDeep", (0, .12, 0), bevel=.01)
        k.torus(.66, .068, (0, -.13, 0), "IronAccent", (90, 0, 0), seg=72)
        k.torus(.565, .020, (0, .05, 0), "IronGlow", (90, 0, 0), seg=72)
        for i in range(6):
            a = math.tau * i / 6
            hexbolt(k, math.cos(a) * .845, math.sin(a) * .845, .060, -.10, "Gold", "IronDeep", 30)
        for sx in (1, -1):
            for q in range(4):
                a = math.pi / 2 + sx * (.24 + .15 * q)
                with k.at((math.cos(a) * .80, -.13, math.sin(a) * .80), ry=-math.degrees(a) + sx * 26):
                    k.plate([(0, -.085), (.036, -.02), (.026, .05), (0, .10), (-.026, .05), (-.036, -.02)], .05, "IronAccent", bevel=.012)
        iron.skull(k, (0, -.22, .80), .36, "Bone")
    elif s == "dragon":
        k.ball(.62, (0, 0, 0), "Ivory")
        for i in range(7):
            a = math.tau * i / 7 - math.pi / 2
            with k.at((math.cos(a) * .66, .06, math.sin(a) * .66), ry=-math.degrees(a) + 90):
                cloud(k, .66, r=.062)
        k.torus(.65, .045, (0, .05, 0), "DragonAccent", (90, 0, 0), seg=72)
    elif s == "aether":
        k.plate(round_(.60, 64), .10, "Dark", (0, .10, 0), bevel=.01)
        k.torus(.62, .070, (0, 0, 0), "Gold", (90, 0, 0), seg=72)
        k.torus(.53, .022, (0, -.03, 0), "AetherGlow", (90, 0, 0), seg=72)
        for i in range(6):
            a = math.tau * i / 6 + math.pi / 6
            aether.bolt(k, (math.cos(a) * .62, -.075, math.sin(a) * .62), .040)
    else:
        k.plate(round_(.66, 64), .10, "Wood", (0, .06, 0), bevel=.02)
        k.torus(.68, .070, (0, 0, 0), "Gold", (90, 0, 0), seg=72)


def gear(k, s):
    with k.kind("wheel", join=True):
        k.gear(.96, .16, (0, 0, 0), "AetherMain", teeth=20)
        with k.cut():
            k.cyl(.56, .56, 1, (0, .5, 0), "AetherMain", (90, 0, 0), 64)
    k.torus(.72, .030, (0, -.07, 0), "AetherAccent", (90, 0, 0), seg=72)


def ball(k, s):
    k.ball(.70, (0, 0, 0), "Eye")


def iris(k, s):
    with k.kind("body", join=True):
        k.ball(.45, (0, 0, 0), "EldGlow", s=(1, .45, 1))
    k.ball(.33, (0, -.09, 0), "Dark", s=(1, .45, 1))


def lid(k, s):
    n = 18
    rows = []
    for i in range(9):
        t = i / 8
        rows.append([(math.cos(math.pi * j / n) * .74, -.30 - .46 * math.sin(math.pi * j / n) * math.sin(math.pi * .5 * (.35 + .65 * (1 - t))), (math.sin(math.pi * j / n) * .74) * (1 - t) + t * -.06 * math.sin(math.pi * j / n)) for j in range(n + 1)])
    k.drape(rows, "EldMain", .08)
    k.tube([(math.cos(math.pi * j / 14) * .72, -.32 - .30 * math.sin(math.pi * j / 14), -.06 * math.sin(math.pi * j / 14)) for j in range(15)], [.050 + .035 * math.sin(math.pi * j / 14) for j in range(15)], "EldFlesh", 14)
    for i in range(6):
        a = math.pi * (i + .8) / 6.6
        k.tube([(math.cos(a) * .68, -.42, .60 * math.sin(a)), (math.cos(a) * .46, -.72, .34 * math.sin(a)), (math.cos(a) * .34, -.76, .06)], [.030, .024, .006], "EldAccent", 10)


def socket(k, s):
    k.torus(.80, .120, (0, 0, 0), "EldFlesh", (90, 0, 0), seg=72)
    k.torus(.71, .055, (0, -.09, 0), "EldMain", (90, 0, 0), seg=72)
    for i in range(12):
        a = math.tau * i / 12
        if i % 3 == 0:
            k.ball(.070, (math.cos(a) * .83, -.10, math.sin(a) * .83), "EldGlow")
        else:
            eldritch.spike(k, (math.cos(a) * .84, -.04, math.sin(a) * .84), (math.cos(a + .7), -.3, math.sin(a + .7)), .20, .050, "Bone")


def point_of_action(k, s, full=True):
    out = [(0, -.74), (.56, 0), (0, .74), (-.56, 0)]
    k.plate([(x * 1.12, z * 1.12) for x, z in out], .14, "Gold", (0, .10, 0), bevel=.03)
    k.plate([(x * .88, z * .88) for x, z in out], .16, "Dark", (0, .06, 0), bevel=.02)
    if full:
        with k.at((0, -.04, 0), rx=90, s=(.76, 1.0, 1)):
            k.cyl(.66, .30, .22, (0, 0, 0), "DragonGlow", (0, 0, 45), 4)


SHIELD = [(0, -.62), (.24, -.44), (.40, -.18), (.45, .14), (.44, .42), (0, .50), (-.44, .42), (-.45, .14), (-.40, -.18), (-.24, -.44)]


def medal(k, s):
    if s == "iron":
        k.cyl(.86, .80, .22, (0, .10, 0), "Steel", (90, 0, 0), 6, .05)
        k.cyl(.68, .66, .10, (0, -.02, 0), "IronDeep", (90, 0, 0), 6, .02)
    elif s == "eldritch":
        k.plate(round_(.74), .12, "EldDeep", (0, .10, 0), bevel=.04)
        k.torus(.74, .095, (0, .04, 0), "EldFlesh", (90, 0, 0), seg=64)
        for i in range(8):
            a = math.tau * (i + .5) / 8
            eldritch.spike(k, (math.cos(a) * .76, -.02, math.sin(a) * .76), (math.cos(a + .6), -.2, math.sin(a + .6)), .18, .046, "Bone")
    elif s == "dragon":
        k.plate(round_(.80), .14, "Lacquer", (0, .08, 0), bevel=.04)
        k.torus(.80, .050, (0, .02, 0), "DragonAccent", (90, 0, 0), seg=64)
        k.torus(.68, .022, (0, .00, 0), "DragonAccent", (90, 0, 0), seg=64)
    elif s == "aether":
        k.gear(.88, .16, (0, .08, 0), "AetherMain", teeth=12)
        k.plate(round_(.66), .08, "AetherDeep", (0, -.01, 0), bevel=.012)
        k.torus(.66, .035, (0, -.05, 0), "Gold", (90, 0, 0), seg=64)
    else:
        k.plate(round_(.78), .14, "Wood", (0, .08, 0), bevel=.04)
        k.torus(.78, .050, (0, .02, 0), "Gold", (90, 0, 0), seg=64)


def sign(what):
    def build(k, s):
        medal(k, s)
        mat = "Gold" if s == "iron" else "Ivory"
        y = -.13
        if what == "heart":
            pts = [(.034 * 16 * math.sin(a) ** 3, .034 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) + .04) for a in (math.tau * i / 48 for i in range(48))]
            k.plate(pts, .16, "Red", (0, y, 0), bevel=.05)
        elif what == "spark":
            k.plate([(math.cos(math.tau * i / 8 + math.pi / 2) * (.60 if i % 4 == 0 else .46 if i % 2 == 0 else .15), math.sin(math.tau * i / 8 + math.pi / 2) * (.60 if i % 4 == 0 else .46 if i % 2 == 0 else .15)) for i in range(8)], .16, "IronGlow", (0, y, 0), bevel=.03)
        elif what == "sword":
            with k.at((0, y, 0), ry=45), k.kind("weapon", join=True):
                k.plate([(-.105, -.16), (.105, -.16), (.105, .48), (0, .66), (-.105, .48)], .13, "Steel" if s == "aether" else "Ivory", bevel=.030)
                k.box((.52, .16, .11), (0, 0, -.20), mat, bevel=.03)
                k.box((.12, .14, .30), (0, 0, -.38), "Leather", bevel=.02)
                k.ball(.095, (0, 0, -.56), mat)
        elif what == "shield":
            k.plate([(x * 1.02, z * 1.02 + .05) for x, z in SHIELD], .12, mat, (0, y, 0), bevel=.03)
            k.plate([(x * .78, z * .78 + .05) for x, z in SHIELD], .14, "AetherAccent", (0, y - .04, 0), bevel=.03)
        elif what == "arrow":
            with k.at((0, y, 0), ry=45), k.kind("weapon", join=True):
                k.box((.10, .12, .92), (0, 0, -.06), mat, bevel=.02)
                k.plate([(-.25, .24), (0, .66), (.25, .24), (0, .34)], .15, "Gold", bevel=.03)
                for z in (-.52, -.36):
                    k.plate([(-.22, z - .12), (0, z), (.22, z - .12), (.22, z + .02), (0, z + .14), (-.22, z + .02)], .10, "Red", bevel=.015)
        elif what == "cross":
            k.plate([(x * .165, z * .165) for x, z in ((-1, -3), (1, -3), (1, -1), (3, -1), (3, 1), (1, 1), (1, 3), (-1, 3), (-1, 1), (-3, 1), (-3, -1), (-1, -1))], .16, mat, (0, y, 0), bevel=.04)
    return build


def turned(pts, deg):
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(p * c - q * n, p * n + q * c) for p, q in pts]


def relief(k, pts, mat="Ivory", y=-.10, thick=.16, bevel=.030):
    k.plate(pts, thick, mat, (0, y, 0), bevel=bevel)


CROSS = [(x * .175, z * .175) for x, z in ((-1, -3), (1, -3), (1, -1), (3, -1), (3, 1), (1, 1), (1, 3), (-1, 3), (-1, 1), (-3, 1), (-3, -1), (-1, -1))]
BLADE = [(-.085, -.30), (.085, -.30), (.085, .50), (0, .66), (-.085, .50)]


def swords(k):
    for y, a in ((-.06, 38), (-.17, -38)):
        with k.at((0, y, .02), ry=a), k.kind("weapon", join=True):
            k.plate(BLADE, .10, "Ivory", bevel=.025)
            k.box((.42, .13, .10), (0, 0, -.30), "Gold", bevel=.025)
            k.box((.10, .11, .22), (0, 0, -.44), "Gold", bevel=.02)


def crosshair(k):
    k.torus(.40, .070, (0, -.12, 0), "Ivory", (90, 0, 0), seg=64)
    for a in range(0, 360, 90):
        relief(k, turned([(-.065, .26), (.065, .26), (.065, .66), (-.065, .66)], a))
    k.ball(.10, (0, -.16, 0), "IronGlow")


def shield(k):
    def flat(f):
        return [(x * f, z * f + .04) for x, z in SHIELD]
    relief(k, flat(1.04))
    k.plate(flat(.74), .08, "Amber", (0, -.18, 0), bevel=.02)
    k.plate(flat(.40), .08, "Ivory", (0, -.22, 0), bevel=.02)


TYPES = {"support": ("Green", lambda k: relief(k, CROSS)), "range": ("Blue", crosshair), "melee": ("Red", swords), "tank": ("Amber", shield)}


def kind_of_hero(what):
    def build(k, s):
        paint_, glyph = TYPES[what]
        k.plate(round_(.80, 64), .14, paint_, (0, .08, 0), bevel=.04)
        k.torus(.80, .060, (0, .02, 0), "Gold", (90, 0, 0), seg=72)
        glyph(k)
    return build


HEART = [(.046 * 16 * math.sin(a) ** 3, .046 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) + .10) for a in (math.tau * (i + .5) / 28 for i in range(28))]


def hp(k, s):
    k.plate(HEART, .30, "Heal", (0, 0, 0), bevel=.11)


def damage(k, s):
    with k.at((0, 0, 0), ry=45), k.kind("weapon", join=True):
        k.plate([(-.20, -.30), (.20, -.30), (.20, .74), (0, 1.04), (-.20, .74)], .18, "Hurt", bevel=.055)
        k.box((.80, .22, .17), (0, 0, -.36), "Hurt", bevel=.05)
        k.box((.17, .18, .34), (0, 0, -.60), "Gold", bevel=.04)
        k.ball(.14, (0, 0, -.84), "Gold")


def word_ability(k):
    for arm in range(3):
        n, outer, inner = 18, [], []
        for i in range(n + 1):
            t = i / n
            a = math.radians(120 * arm + 90 - 190 * t)
            r, w = .38 + .56 * t, .42 * (1 - t) ** .7 + .10
            outer.append((math.cos(a) * r, math.sin(a) * r))
            inner.append((math.cos(a) * (r - w), math.sin(a) * (r - w)))
        k.plate(outer + inner[::-1], .22, "Arcane", (0, .02 * arm, 0), bevel=.025)
    k.ball(.27, (0, -.12, 0), "ArcaneLight", s=(1, .7, 1))


def word_spell(k):
    k.plate([(-.52, -.60), (.52, -.60), (.52, .60), (-.52, .60)], .16, "ScrollPaper", (0, 0, 0), bevel=.03)
    for z in (.64, -.64):
        k.cyl(.19, .19, 1.30, (-.65, -.06, z), "Scroll", (0, 90, 0), 32, .04)
        for x in (-.74, .74):
            k.ball(.12, (x, -.06, z), "Gold")
    for z, w in ((.26, .34), (.02, .34), (-.22, .20)):
        k.box((w * 2, .08, .10), (w - .34, -.10, z), "Scroll", bevel=.02)


def word_shield(k):
    k.plate([(x * 1.75, z * 1.60 + .08) for x, z in SHIELD], .22, "Ward", (0, 0, 0), bevel=.07)
    k.plate([(x * 1.22, z * 1.14 + .06) for x, z in SHIELD], .14, "WardLight", (0, -.12, 0), bevel=.05)


def word_damage(k):
    def star(big, small):
        return [(math.cos(math.tau * i / 16 + .2) * (small if i % 2 else big * (1 if i % 4 else .80)), math.sin(math.tau * i / 16 + .2) * (small if i % 2 else big * (1 if i % 4 else .80))) for i in range(16)]
    k.plate(star(1.0, .50), .20, "Hurt", (0, 0, 0), bevel=.05)
    k.plate(star(.56, .27), .16, "HurtLight", (0, -.12, 0), bevel=.03)


def word_item(k):
    k.torus(.34, .085, (0, .02, .52), "Hide", (90, 0, 0), seg=40)
    k.plate([(-.62, -.80), (.62, -.80), (.80, -.58), (.72, .30), (.50, .52), (-.50, .52), (-.72, .30), (-.80, -.58)], .40, "Hide", (0, 0, 0), bevel=.12)
    k.plate([(-.70, .34), (-.50, .56), (.50, .56), (.70, .34), (.62, -.10), (0, -.32), (-.62, -.10)], .16, "HideLight", (0, -.22, 0), bevel=.05)
    k.ball(.16, (0, -.34, -.20), "Gold", s=(1, .6, 1))


def word_rune(k):
    k.plate([(-.42, -.92), (.40, -.90), (.68, -.40), (.62, .52), (.22, .94), (-.34, .90), (-.66, .44), (-.62, -.46)], .30, "RuneStone", (0, 0, 0), bevel=.10)
    for a, b in (((-.16, -.58), (-.16, .60)), ((-.16, .60), (.28, .28)), ((.28, .28), (-.16, .00)), ((-.02, .06), (.30, -.56))):
        k.tube([(a[0], -.17, a[1]), (b[0], -.17, b[1])], [.085, .085], "RuneLight", 14)
        k.ball(.085, (a[0], -.17, a[1]), "RuneLight")
        k.ball(.085, (b[0], -.17, b[1]), "RuneLight")


def word_trap(k):
    k.torus(.80, .125, (0, 0, 0), "Snare", (90, 0, 0), seg=64)
    for i in range(10):
        with k.at((0, -.02, 0), ry=36 * i + 18):
            k.plate([(-.17, .78), (.17, .78), (0, .30)], .16, "WardLight", bevel=.03)
    k.ball(.17, (0, -.05, 0), "Snare", s=(1, .7, 1))


def word_infection(k):
    k.ball(.56, (0, 0, 0), "Spore", s=(1, .7, 1))
    for i in range(8):
        a = math.tau * i / 8
        k.tube([(math.cos(a) * .48, 0, math.sin(a) * .48), (math.cos(a) * .80, 0, math.sin(a) * .80)], [.085, .075], "Spore", 14)
        k.ball(.145, (math.cos(a) * .84, 0, math.sin(a) * .84), "SporeLight")
    for x, z, r in ((-.16, .16, .15), (.20, .02, .12), (-.06, -.24, .11)):
        k.ball(r, (x, -.36, z), "SporeLight", s=(1, .6, 1))


def word_scales(k):
    one = [(0, -.62), (.30, -.34), (.42, .04), (.36, .34), (0, .42), (-.36, .34), (-.42, .04), (-.30, -.34)]
    for x, z, y in ((-.42, .42, .06), (.42, .42, .06), (0, -.24, -.10)):
        k.plate([(p * 1.12 + x, q * 1.04 + z) for p, q in one], .22, "Gilt", (0, y, 0), bevel=.08)


def word_scrap(k):
    k.gear(.92, .26, (0, 0, 0), "Cog", teeth=8)
    k.torus(.40, .11, (0, -.12, 0), "WardLight", (90, 0, 0), seg=48)
    k.cyl(.30, .30, .10, (0, -.08, 0), "Dark", (90, 0, 0), 40)


def word_research(k):
    k.plate([(-.20, .84), (.20, .84), (.20, .22), (.78, -.70), (.66, -.90), (-.66, -.90), (-.78, -.70), (-.20, .22)], .30, "WardLight", (0, 0, 0), bevel=.08)
    k.plate([(-.30, -.12), (.30, -.12), (.60, -.64), (.52, -.76), (-.52, -.76), (-.60, -.64)], .14, "Gilt", (0, -.14, 0), bevel=.04)
    k.box((.60, .38, .15), (0, 0, .84), "Ward", bevel=.05)


WORDS = {"ability": word_ability, "spell": word_spell, "shield": word_shield, "damage": word_damage, "item": word_item, "rune": word_rune, "trap": word_trap,
    "infection": word_infection, "scales": word_scales, "scrap": word_scrap, "research": word_research}


def squares(wide, deep):
    def build(k, s):
        for i in range(wide):
            for j in range(deep):
                x, z = (i - (wide - 1) / 2) * .86, (j - (deep - 1) / 2) * .86
                k.plate([(x + a * .37, z + b * .37) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .18, "Ivory", (0, 0, 0), bevel=.06)
    return build


def pause(k, s):
    medal(k, s)
    for sx in (1, -1):
        x = sx * .22
        if s == "iron":
            k.box((.22, .18, .78), (x, -.12, 0), "IronAccent", bevel=.035)
            for z in (.27, -.27):
                k.ball(.045, (x, -.22, z), "Steel", s=(1, .6, 1))
        elif s == "eldritch":
            k.tube([(x, -.08, -.44), (x + sx * .03, -.16, -.15), (x + sx * .02, -.16, .15), (x - sx * .04, -.08, .46)], [.085, .125, .110, .012], "Bone", 18)
            k.torus(.115, .035, (x, -.10, -.33), "EldFlesh", seg=24)
        elif s == "dragon":
            k.box((.20, .18, .62), (x, -.12, 0), "Jade", bevel=.05)
            for z in (.36, -.36):
                k.box((.26, .20, .12), (x, -.12, z), "DragonAccent", bevel=.03)
        elif s == "aether":
            k.cyl(.105, .105, .58, (x, -.12, -.29), "AetherGlow", seg=32, bevel=.02)
            for z in (.35, -.35):
                k.cyl(.135, .135, .13, (x, -.12, z - .065), "Gold", seg=32, bevel=.02)
        else:
            k.box((.21, .18, .78), (x, -.12, 0), "Gold", bevel=.04)


def undo(k, s):
    medal(k, s)
    r, first, last = .37, -70, 165
    arc = [(math.cos(math.radians(a)) * r, -.12, math.sin(math.radians(a)) * r) for a in range(first, last + 1, 235 // 10)]
    if s == "iron":
        out, back = ([(math.cos(math.radians(a)) * q, math.sin(math.radians(a)) * q) for a in range(first, last + 1, 5)] for q in (r + .095, r - .095))
        k.plate(out + back[::-1], .16, "IronAccent", (0, -.12, 0), bevel=.03)
        k.ball(.045, (arc[0][0], -.22, arc[0][2] + .02), "Steel", s=(1, .6, 1))
    elif s == "eldritch":
        k.tube(arc, [.030 + .075 * i / (len(arc) - 1) for i in range(len(arc))], "Bone", 18)
        k.torus(.110, .032, (arc[5][0], -.12, arc[5][2]), "EldFlesh", (0, 90, 0), seg=24)
    else:
        k.tube(arc, [.090] * len(arc), {"dragon": "Jade", "aether": "AetherGlow"}.get(s, "Gold"), 24)
        k.ball(.120, arc[0], {"dragon": "DragonAccent"}.get(s, "Gold"), s=(1, .8, 1))
    a = math.radians(last)
    x, z, along, across = math.cos(a) * r, math.sin(a) * r, (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    tip = [(x + along[0] * .36, z + along[1] * .36), (x + across[0] * .27, z + across[1] * .27), (x - across[0] * .27, z - across[1] * .27)]
    k.plate(tip, .20, {"iron": "IronAccent", "eldritch": "Bone", "dragon": "DragonAccent"}.get(s, "Gold"), (0, -.13, 0), bevel=.04)


def camera(k, s):
    medal(k, s)
    body, lens, glass = {"iron": ("IronAccent", "Steel", "IronDeep"), "eldritch": ("Bone", "EldFlesh", "EldGlow"), "dragon": ("Jade", "DragonAccent", "Lacquer"),
        "aether": ("Gold", "AetherMain", "AetherGlow")}.get(s, ("Gold", "Wood", "Gold"))
    with k.kind("body", join=True):
        k.plate(octagon(.45, .29, .07), .18, body, (0, -.12, -.04), bevel=.035)
        k.plate([(-.17, .20), (.17, .20), (.11, .36), (-.11, .36)], .16, body, (0, -.12, 0), bevel=.03)
    k.cyl(.225, .205, .10, (0, -.20, -.04), lens, (90, 0, 0), 40, .02)
    k.torus(.205, .034, (0, -.31, -.04), body, (90, 0, 0), seg=48)
    k.ball(.135, (0, -.28, -.04), glass, s=(1, .55, 1))
    k.ball(.045, (.34, -.21, .14), lens, s=(1, .6, 1))


def lock(k, s, lift=0.0):
    with k.kind("body", join=True):
        k.plate([(-.56, -.70), (.56, -.70), (.62, -.60), (.62, .08), (.54, .18), (-.54, .18), (-.62, .08), (-.62, -.60)], .34, "Gold", (0, 0, 0), bevel=.05)
    k.plate([(-.46, -.58), (.46, -.58), (.50, -.52), (.50, .02), (.44, .08), (-.44, .08), (-.50, .02), (-.50, -.52)], .06, "IronDeep", (0, -.17, 0), bevel=.015)
    bow = [(-.36, .10), (-.36, .42), (-.27, .66), (0, .78), (.27, .66), (.36, .42), (.36, .10 + lift)]
    with k.at((-.36, 0, .10), ry=-lift * 60):
        k.tube([(x + .36, 0, z - .10) for x, z in bow], [.092] * 7, "Steel", 24)
    k.torus(.17, .036, (0, -.21, -.18), "Gold", (90, 0, 0), seg=40)
    with k.kind("body", join=True):
        k.cyl(.105, .105, .06, (0, -.19, -.18), "Dark", (90, 0, 0), 32, .01)
        k.plate([(-.050, -.24), (.050, -.24), (.034, 0), (-.034, 0)], .07, "Dark", (0, -.21, -.20), bevel=.008)
    for x in (-.40, .40):
        for z in (-.02, -.48):
            k.ball(.040, (x, -.20, z), "Gold", s=(1, .6, 1))


PARTS = {
    "frame": (2.56, 2.56, 200, frame), "button": (2.20, .88, 200, button),
    "back": (*CARD, 200, back), "card": (*CARD, 200, front), "emblem": (1.92, 1.92, 134, emblem),
    "mana": (1.72, 1.72, 94, mana), "empty": (1.72, 1.72, 94, lambda k, s: mana(k, s, False)),
    "point": (1.92, 1.92, 84, point), "now": (2.16, 2.16, 120, now),
    "pause": (1.92, 1.92, 84, pause), "undo": (1.92, 1.92, 84, undo), "camera": (1.92, 1.92, 84, camera),
}
ONLY = {
    "aether_gear": (2.16, 2.16, 120, gear), "eldritch_ball": (2.16, 2.16, 120, ball), "eldritch_iris": (2.16, 2.16, 120, iris),
    "eldritch_lid": (2.16, 2.16, 120, lid), "eldritch_now": (2.16, 2.16, 120, socket),
    "normal_ap": (1.72, 1.72, 94, point_of_action), "normal_ap_empty": (1.72, 1.72, 94, lambda k, s: point_of_action(k, s, False)),
    **{"iron_" + w: (1.92, 1.92, 84, sign(w)) for w in ("heart", "spark", "sword")},
    **{"aether_" + w: (1.92, 1.92, 84, sign(w)) for w in ("cross", "arrow", "sword", "shield")},
    "normal_hp": (1.76, 1.76, 73, hp), "normal_damage": (1.76, 1.76, 73, damage),
    **{"normal_%dx%d" % n: (1.76, 1.76, 73, squares(*n)) for n in ((1, 1), (1, 2), (2, 1), (2, 2))},
    "normal_lock": (1.72, 1.92, 94, lock), "normal_unlock": (1.90, 2.20, 94, lambda k, s: lock(k, s, .22)),
}
JOBS = {"%s_%s" % (s, p): v for s in SETS for p, v in PARTS.items()} | ONLY | {"type_" + w: (1.76, 1.76, 91, kind_of_hero(w)) for w in TYPES}
JOBS |= {"word_" + w: (2.00, 2.00, 64, lambda k, s, make=make: make(k)) for w, make in WORDS.items()}


def studio(w, h, px):
    sc = bpy.context.scene
    lens = bpy.data.cameras.new("camera")
    lens.type = "ORTHO"
    lens.ortho_scale = max(w, h)
    cam = bpy.data.objects.new("camera", lens)
    cam.location, cam.rotation_euler = (0, -20, 0), (math.pi / 2, 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    big = max(1.0, max(w, h) / 2.4)
    for at, power, size, color in (((-2.6, -3.2, 3.6), 330, 1.6, (1, .95, .88)), ((3.4, -3.0, -1.6), 70, 3, (.66, .80, 1)), ((.4, -1.2, 4.2), 210, 2.2, (1, .92, .84)), ((0, -6, .4), 90, 5, (.92, .95, 1))):
        lamp = bpy.data.lights.new("lamp", "AREA")
        lamp.energy, lamp.size, lamp.color = power * big * big, size * big, color
        ob = bpy.data.objects.new("lamp", lamp)
        ob.location = Vector(at) * big
        ob.rotation_euler = (-ob.location).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(ob)
    world = sc.world = bpy.data.worlds.new("sky")
    if not world.node_tree:
        world.use_nodes = True
    sky = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    sky.inputs[0].default_value, sky.inputs[1].default_value = (.30, .32, .38, 1), .55
    paint.device()
    sc.cycles.samples, sc.cycles.use_denoising = 96, True
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Punchy"
    sc.view_settings.exposure = -.22
    sc.render.film_transparent = True
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    sc.render.resolution_x, sc.render.resolution_y = round(w * px), round(h * px)
    sc.render.resolution_percentage = 100


keys = [n for n in JOBS if "--only" not in opt or n in opt["--only"].split(",")]
if "--part" in opt:
    i, n = map(int, opt["--part"].split("/"))
    keys = keys[i::n]
for key in keys:
    t0 = time.time()
    folder, part = key.split("_", 1)
    theme = folder if folder in SETS else "normal"
    w, h, px, build = JOBS[key]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module="cycles")
    kit.THEME = theme
    k = kit.Kit()
    k.budget = 2000
    k.voxel = .008 if max(w, h) < 4 else .010
    build(k, theme)
    high, low, info = k.build(key, theme)
    bpy.data.objects.remove(low)
    high.data.transform(Matrix.Translation((0, 0, 20)))
    paint.occlusion(high)
    high.data.transform(Matrix.Translation((0, 0, -20)))
    for m in paint.dress(high, k.mats, theme):
        body = m.node_tree.nodes["body"].inputs["Emission Strength"]
        was = body.links[0].from_socket
        dim = m.node_tree.nodes.new("ShaderNodeMath")
        dim.operation, dim.inputs[1].default_value = "MULTIPLY", .34
        m.node_tree.links.new(was, dim.inputs[0])
        m.node_tree.links.new(dim.outputs[0], body)
    studio(w, h, px)
    folder = os.path.join(dest, folder)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, part + ".png")
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("PICTURE %s %.0fs" % (key, time.time() - t0), flush=True)
