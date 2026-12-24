"""Everything on the board that is not a chess piece or a standard hero."""
import kit
import aether
import dragon
import eldritch
from aether import also, hump
from hero import *

AM, AA, AG, AS, ST, DK = "AetherMain", "AetherAccent", "AetherGlow", "AetherDeep", "Steel", "Dark"
DM, DA, DG = "DragonMain", "DragonAccent", "DragonGlow"
EM, EA, EG, ES, EF, B = "EldMain", "EldAccent", "EldGlow", "EldDeep", "EldFlesh", "Bone"


def token(k, r, h):
    """Low disc under spawns, so they never pass for a chess piece."""
    with k.kind("base", join=True):
        k.lathe([(r * .92, 0), (r * .98, h * .12), (r, h * .30), (r * .97, h * .42), (r * .5, h * .42)], ES, seg=64)
        k.torus(r * .965, h * .13, (0, 0, h * .52), "Ring", seg=64)
        k.lathe([(r * .5, h * .4), (r * .95, h * .58), (r * .97, h * .74), (r * .90, h * .92), (r * .82, h), (r * .5, h)], "Team", seg=64)
    dice = random.Random(round(r * 100))
    with k.kind("base", join=True):
        for i in range(9):  # living ground runs over the edge
            a = math.tau * i / 9 + dice.uniform(-.2, .2)
            c, s = math.cos(a), math.sin(a)
            far = dice.uniform(.80, 1.02)
            k.tube([(c * r * .3, s * r * .3, h), (c * r * .62, s * r * .62, h * 1.10), (c * r * .92 * far, s * r * .92 * far, h * .96), (c * r * 1.0 * far, s * r * 1.0 * far, h * .45)], [.050, .042, .032, .010], EF if i % 3 else EM, 12)
        k.lathe([(r * .1, h * 1.12), (r * .45, h * 1.08), (r * .74, h * .98), (r * .5, h * .8)], ES, seg=40)
    return h


def helling(k):
    """A brood hound: four legs, a horned skull and a barbed tail."""
    z = token(k, .50, .11)
    k.voxel, k.budget = .0062, 18000
    k.acts.update(body="beast", attack="pounce", skill="howl", scale=.42)
    k.bone("barrel", (0, .12, z + .44))
    with k.on("barrel"):
        with k.kind("body", join=True):
            k.tube([(0, .34, z + .42), (0, .16, z + .47), (0, -.02, z + .47), (0, -.18, z + .55)], [.095, .135, .125, .165], EM, 26)
            for sx in (1, -1):
                k.ball(.105, (sx * .09, -.16, z + .50), EM, s=(.8, 1.05, 1.25))
                k.ball(.100, (sx * .08, .25, z + .44), EM, s=(.8, 1.15, 1.15))
                k.tube([(sx * .13, .22, z + .42), (sx * .115, .04, z + .40), (sx * .15, -.14, z + .42)], [.012, .019, .010], EF, 10)
        for i in range(4):  # ribs through the hide
            y, g = -.22 + i * .092, .160 - .010 * i
            for sx in (1, -1):
                eldritch.rib(k, [(sx * .025, y - .02, z + .47 - g * .95), (sx * g * .74, y - .01, z + .48 - g * .72), (sx * (g + .018), y + .01, z + .50), (sx * g * .6, y + .04, z + .49 + g * .86)], .021, tip=.4)
        for i in range(6):  # thorns down the back, in the colour of the side
            t = i / 5
            eldritch.spike(k, (0, -.17 + .48 * t, z + .69 - .16 * t), (0, .7, 1), .19 * (1 - .45 * t), .030, "Team" if i % 2 == 0 else B, (0, .03, 0))
        eldritch.sac(k, (.085, .10, z + .565), .052, EF, "barrel")
        eldritch.sac(k, (-.080, .20, z + .545), .046, EF, "barrel")
    k.chain("neck", [(0, -.18, z + .56), (0, -.27, z + .63)], "barrel")
    with k.on("neck"), k.kind("body", join=True):
        k.tube([(0, -.16, z + .55), (0, -.26, z + .63), (0, -.31, z + .70)], [.120, .090, .075], EM, 22)
        for sx in (1, -1):
            k.tube([(sx * .09, -.17, z + .56), (sx * .06, -.28, z + .66)], [.022, .016], EF, 10)
    k.bone("mhead", (0, -.29, z + .70), "neck.1")
    with k.at((0, -.30, z + .74), rx=14):
        k.bone("mjaw", (0, .01, .0), "mhead")
        eldritch.horse_skull(k, .74, B, "mhead")
        with k.on("mhead"):
            for sx in (1, -1):
                eldritch.spike(k, (sx * .055, -.34, .02), (sx * .5, -.8, .7), .11, .016)
    for i, (sx, end) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        y = -.17 if end < 0 else .25
        eldritch.quad_leg(k, i, (sx * .11, y, z + .47), (sx * .27, y + end * .06 - sx * end * .04, z), .225, .068, pole=-end, size=.50)
    eldritch.grow(k, "tail", [(0, .34, z + .43), (0, .48, z + .50), (.05, .52, z + .70), (.02, .42, z + .88), (0, .30, z + .93)], [.062, .050, .036, .026, .018], EA, "barrel", B, None, much=9)


def husk(k):
    """What is left of a rook's garrison: a hunched brute under a shell of bone."""
    z = token(k, .66, .13)
    k.voxel, k.budget = .0072, 22000
    k.acts.update(attack="claws", skill="slam", scale=1.0)
    b = Body(k, z, 1.22, .84, lean=34, step=.10, spread=.26, crouch=.15)
    w, h = b.w, b.h
    eldritch.crouched(k, b)
    with k.on("hips"), k.kind("body", join=True):
        k.ball(.175 * w, b.hip, EM, s=(1.15, .95, .9))
    with k.on("chest"), k.kind("body", b.waist, True):
        k.tube([b.hip, b.waist, b.chest - b.up * .04, b.chest + b.up * .08, b.neck], [.165 * w, .175 * w, .250 * w, .265 * w, .150 * w], EM, 28)
        for sx in (1, -1):
            k.ball(.155 * w, b.sh[0 if sx > 0 else 1] + Vector((sx * -.02, .03, .03)), EM, s=(1, .95, 1.1))
            k.tube([b.chest + Vector((sx * .16 * w, -.10 * w, .05)), b.neck + Vector((sx * .07, -.04, .0))], [.050 * w, .036 * w], EF, 12)
    eldritch.cage(k, b, 4)
    with k.on("chest"):  # shingles of bone over the hump
        n = b.chest.lerp(b.neck, .8)
        for i in range(5):
            s = i / 4
            c = b.hip.lerp(n, .10 + .96 * s) + Vector((0, .02, 0))
            r = (.225 + .085 * math.sin(math.pi * (.2 + .7 * s))) * w
            rows = []
            for q in range(6):
                t = q / 5
                row = []
                for j in range(11):
                    u = j / 5 - 1
                    a = u * math.radians(84)
                    f = r * (1 + .17 * t - .05 * abs(u) ** 3)
                    p = Vector((math.sin(a) * f, math.cos(a) * f * .92, .10 * h - .27 * h * t * (1 - .35 * u * u)))
                    p.rotate(Euler((-math.radians(b.lean) * .55, 0, 0)))
                    row.append(c + p)
                rows.append(row)
            eldritch.carapace(k, rows, B if i % 2 else ES, "Team" if i % 2 else B, .034 * w)
        for i in range(4):
            p = b.hip.lerp(n, .22 + .26 * i) + Vector((0, (.265 + .06 * math.sin(i * .9)) * w, .05))
            eldritch.spike(k, p, (0, 1, .8), .20 + .05 * (i % 2), .042, "Team" if i % 2 else B, (0, .02, .04))
        for sx in (1, -1):
            for q in range(3):
                eldritch.spike(k, b.sh[0 if sx > 0 else 1] + Vector((sx * (.05 + .05 * q), .06 - .09 * q, .13 - .05 * q)), (sx * (.5 + .4 * q), .3, 1), .20 - .03 * q, .036)
    for i, sx in SIDES:
        eldritch.arm(k, b, i, b.hand(i, .20, -.30, -.42), (sx * .9, .5, -.1), None, EM, 1.36)
    with k.on("head"), k.kind("body"):
        k.tube([b.neck, b.neck + Vector((0, -.09, .02)), b.neck + Vector((0, -.15, .05))], [.13 * w, .105 * w, .085 * w], EM, 18)
    with k.at((0, b.neck.y - .20, b.neck.z + .0), rx=10, s=1.16):
        eldritch.skull(k, 1)
    eldritch.hide(k, (0, b.hip.y - .19 * w, b.hip.z + .02), .30, .30, -10, "hips")


def nest(k, z, rad, n=30):
    """Branches woven into a ring."""
    dice = random.Random(n)
    with k.kind("base", join=True):
        for i in range(n):
            a = math.tau * i / n + dice.uniform(-.1, .1)
            up, r = dice.uniform(.02, .24), rad + dice.uniform(-.045, .045)
            pts = [(math.cos(a + q * .30) * (r + (.05 if q == 1 else 0) + (.10 if q == 3 and i % 4 == 0 else 0)), math.sin(a + q * .30) * (r + (.05 if q == 1 else 0)), z + max(.02, up + dice.uniform(-.05, .05) + (.10 if q == 3 and i % 4 == 0 else 0))) for q in range(4)]
            k.tube(pts, [.022, .034, .028, .010], "Wood", 10)


def scales(k, prof, z, mats, rows=9, step=.158, size=1.0, trim_=True):
    """Covers a body turned from `prof`, [(radius, height), ...], with overlapping scales."""
    line = [Vector((r, 0, h)) for r, h in prof]
    smooth, _ = curve(line, [1] * len(line), 8)
    top = smooth[-1].z - .01

    def skin(h):
        """Radius of the body at the height h."""
        for p, q in zip(smooth, smooth[1:]):
            if p.z <= h <= q.z:
                return p.x + (q.x - p.x) * (h - p.z) / max(q.z - p.z, 1e-6)
        return smooth[0].x if h < smooth[0].z else .01
    for row in range(rows):
        h = smooth[0].z + .08 * size + row * step
        r = skin(h + .06 * size)
        n = max(5, round(math.tau * r / .30 / size))
        wide, tall = math.tau * r / n * .56, .285 * size * (1 - .035 * row)
        for i in range(n):
            a = math.tau * (i + .5 * (row % 2)) / n
            lines = []
            for q in range(7):
                t = q / 6 * .97
                half = wide * (1 - t ** 2.6) ** .5
                zz = h - .06 * size + tall * t
                out = skin(min(zz, top)) + (.004 + .040 * t) * size
                lines.append([(math.cos(a + u * half / max(r, .1)) * (out + .016 * size * (1 - u * u)), math.sin(a + u * half / max(r, .1)) * (out + .016 * size * (1 - u * u)), z + zz) for u in (-1, -.6, -.2, .2, .6, 1)])
            with k.kind("torso", join=True):
                k.drape(lines, mats[(i + row * 2) % 3 and 1 + row % 2], .030 * size)
                if trim_ and (i + row) % 2 == 0:
                    k.tube([Vector(rw[0]) for rw in lines[1:]] + [Vector(rw[-1]) for rw in lines[-2:0:-1]], .0085 * size, DA, 8)
    return smooth


EGG = [(.16, .02), (.36, .13), (.500, .34), (.550, .58), (.540, .80), (.475, 1.04), (.355, 1.27), (.20, 1.44), (.03, 1.53)]


def egg(k):
    """An egg covered with scales; what is inside shines through and does not keep still."""
    z = plinth(k, .78)
    k.voxel, k.budget = .0072, 26000
    dragon.scenery(k, z, .74, 6)
    nest(k, z, .56)
    k.acts["body"] = "rooted"
    k.acts["attack keys"] = [(.18, {"egg": (-9, 0, 5), "egg@": (0, .03, 0)}, "out"), (.34, {"egg": (13, 0, -3), "egg@": (0, -.05, .03)}, "in"), (.52, {"egg": (-5, 0, 2)}, "out"), (.72, {"egg": (2, 0, 0)})]
    k.acts["skill keys"] = [(.45, {"egg@": (0, 0, .07)}, "out"), (.95, {"egg@": (0, 0, .06)})]
    also(k, "skill", lambda t, x: {"egg": (5 * math.sin(t * 38) * hump(t, .1, .45, .9, 1.25), 0, 6 * math.sin(t * 31) * hump(t, .1, .45, .9, 1.25))})
    also(k, "idle", lambda t, x: {"egg": (3.4 * math.sin(t * 17) * hump(t, .9, 1.1, 1.3, 1.6), 0, 2.6 * math.sin(t * 23) * hump(t, 2.3, 2.45, 2.5, 2.8))})
    k.bone("egg", (0, 0, z + .08))
    with k.on("egg"):
        smooth = scales(k, EGG, z, ("Team", DM, "DragonDeep"))
        with k.kind("sac", (0, 0, z + .3), True):
            k.lathe([(p.x * .965, z + p.z) for p in smooth], DG, seg=64)
        with k.at((0, 0, z + 1.52)):
            crest(k, "king", "Team", .70, DA)
    for i in range(5):
        a = math.tau * i / 5 + .5
        dragon.flame(k, (math.cos(a) * .60, math.sin(a) * .60, z + .10), .34 + .10 * (i % 2), 3)


def dragon_wings(k):
    """Worn by heroes once the Dragon-Eyed has hatched. Origin at the shoulder blades."""
    k.voxel, k.budget = .0068, 14000
    k.acts.update(body="rooted", wings=1.6)
    k.acts["attack keys"] = k.acts["skill keys"] = [(.2, {})]
    with k.kind("wing", (0, .10, 0), True):  # a clasp between the shoulders
        k.lathe([(.075, 0), (.082, .02), (.060, .045), (.040, .040)], DA, (0, .115, .0), (-90, 0, 0), 30)
        k.ball(.044, (0, .150, 0), DG)
    for i, sx in SIDES:
        dragon.pinion(k, i, (sx * .06, .12, .0), (sx * .32, .30, .34), (sx * .46, .22, .78),
                      [(sx * .94, .46, .86), (sx * .98, .60, .30), (sx * .76, .62, -.12), (sx * .44, .50, -.36)], (sx * .08, .22, -.24), "Team", DM, .020, "root", .92)


def elder_dragon(k):
    """Stands on 2x2 squares: the biggest thing on the board."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0138, 64000
    dragon.scenery(k, z, 0, 21, 1.70, 1.70)
    k.acts.update(body="beast", wings=.9, scale=1.0)
    k.acts["attack keys"] = [  # breathes fire
        (.20, {"barrel@": (0, .22, .04), "barrel": (-7, 0, 0), "neck": (-34, 0, 0), "mhead": (10, 0, 0), "mjaw": (6, 0, 0), "tail": (14, 0, 0)}, "out"),
        (.34, {"barrel@": (0, -.20, -.08), "barrel": (5, 0, 0), "neck": (40, 0, -4), "mhead": (-14, 0, 0), "mjaw": (30, 0, 0), "tail": (-10, 0, 0)}, "in"),
        (.66, {"barrel@": (0, -.20, -.09), "barrel": (5, 0, 0), "neck": (34, 0, 10), "mhead": (-12, 0, 6), "mjaw": (28, 0, 0)})]
    k.acts["skill keys"] = [  # rears up and roars
        (.24, {"barrel@": (0, .10, -.16), "barrel": (5, 0, 0), "neck": (26, 0, 0), "mjaw": (0, 0, 0)}),
        (.45, {"barrel@": (0, .30, .34), "barrel": (-25, 0, 0), "neck": (-24, 0, 0), "mhead": (-10, 0, 0), "mjaw": (34, 0, 0), "tail": (16, 0, 0), "q0c@": (.06, -.10, 1.05), "q1c@": (-.06, .10, .90), "q0c": (50, 0, 0), "q1c": (40, 0, 0)}, "out"),
        (.86, {"barrel@": (0, .30, .33), "barrel": (-26, 0, 0), "neck": (-28, 0, 8), "mhead": (-12, 0, 0), "mjaw": (32, 0, 0), "q0c@": (.06, .05, .95), "q1c@": (-.06, -.10, 1.05), "q0c": (40, 0, 0), "q1c": (50, 0, 0)}),
        (1.06, {"barrel@": (0, -.06, -.12), "barrel": (4, 0, 0), "neck": (10, 0, 0), "mjaw": (8, 0, 0), "q0c@": (0, 0, 0), "q1c@": (0, 0, 0), "q0c": (0, 0, 0), "q1c": (0, 0, 0)}, "in")]
    k.bone("barrel", (0, .34, z + 1.22))
    back = [(0, 1.28, z + 1.08), (0, .80, z + 1.26), (0, .14, z + 1.26), (0, -.42, z + 1.42), (0, -.72, z + 1.62)]
    with k.on("barrel"):
        with k.kind("body", join=True):
            k.tube(back, [.34, .53, .52, .60, .47], DM, 36)
            for sx in (1, -1):
                k.ball(.36, (sx * .30, -.44, z + 1.42), DM, s=(.8, 1.1, 1.25))
                k.ball(.38, (sx * .28, .90, z + 1.16), DM, s=(.8, 1.15, 1.15))
        dragon.belly(k, [Vector((0, 1.02 - i * .165, z + 1.26 - .50 + .10 * (i / 9 - .5) ** 2 + .34 * max(0, i - 7) / 3)) for i in range(11)], [.20 + .16 * math.sin(math.pi * (i + 1) / 13) for i in range(11)])
    neck = [Vector(p) for p in ((0, -.66, z + 1.62), (0, -.98, z + 1.96), (0, -.98, z + 2.36), (0, -.84, z + 2.72))]
    k.chain("neck", neck[:3], "barrel")
    line, rad = curve(neck, [.43, .33, .265, .235], 5)
    with k.on("neck"), k.kind("body", join=True):
        k.tube(neck, [.43, .33, .265, .235], DM, 34)
        for i in range(1, len(line) - 1):
            d = (line[i + 1] - line[i - 1]).normalized()
            front = Vector((0, -d.z, d.y))
            k.ball(rad[i] * .80, line[i] + front * rad[i] * .70, "Belly", s=(1, .52, .36), r=(math.degrees(math.atan2(-d.y, d.z)) - 14, 0, 0))
    k.bone("mhead", neck[3], "neck.2")
    with k.at((0, -.86, z + 2.76), rx=13, s=1.62):
        k.bone("mjaw", (0, -.02, -.03), "mhead")
        dragon.dragon_head(k, 1, DM, "mhead", "mjaw", 20, B, "Team", True)
        with k.on("mhead"), k.at((0, -.40, -.050), rx=76):  # the fire it keeps in its mouth
            dragon.flame(k, (0, 0, 0), .40, 4)
    also(k, "attack", lambda t, x: {"fire0.0*": (3.4 * hump(t, .27, .40, .62, .82),) * 3, "fire0": (6 * math.sin(t * 60) * hump(t, .3, .4, .6, .8), 0, 0)})
    also(k, "skill", lambda t, x: {"fire0.0*": (1.5 * hump(t, .36, .50, .84, 1.05),) * 3})
    with k.on("mhead"), k.at((0, -.80, z + 3.07), rx=-6):
        crest(k, "king", "Team", 1.15, DA)
    tail = [(0, 1.24, z + 1.06), (.22, 1.66, z + .72), (.84, 1.74, z + .40), (1.42, 1.38, z + .30), (1.62, .78, z + .32), (1.58, .22, z + .50), (1.62, -.12, z + .80)]
    k.chain("tail", tail[:6], "barrel")
    k.acts.setdefault("writhe", {})["tail"] = 4
    with k.on("tail"), k.kind("body", join=True):
        k.tube(tail, [.35, .27, .205, .155, .115, .080, .045], DM, 28)
        for i in range(8):
            a = math.tau * i / 8
            e = Vector(tail[-1])
            k.tube([e + Vector((0, 0, -.10)), e + Vector((math.cos(a) * .13, math.sin(a) * .13, .10)), e + Vector((math.cos(a) * .10, math.sin(a) * .10 - .05, .36 + .08 * (i % 2)))], [.050, .064, .004], "Team", 12)
    for i, (sx, end) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        hip = (sx * (.44 if end < 0 else .46), -.42 if end < 0 else .86, z + (1.32 if end < 0 else 1.14))
        foot = (sx * (.84 if end < 0 else .90), (-.80 - sx * .10) if end < 0 else (.94 + sx * .06), z)
        dragon.dragon_leg(k, i, hip, foot, .56, .235, DM, -end, 1.75, toes=3, fur="Team")
    with k.on("neck"):
        dragon.fins(k, [p + Vector((0, .20 + rad[q] * .3, .10)) for q, p in zip((3, 6, 9, 12), (line[3], line[6], line[9], line[12]))], (.40, .36, .32, .28), (DA, "Team"))
    with k.on("barrel"):
        dragon.fins(k, [(0, -.28, z + 1.96), (0, .08, z + 1.74), (0, .46, z + 1.74), (0, .84, z + 1.74), (0, 1.14, z + 1.56)], (.44, .42, .44, .42, .38), ("Team", DA))
    with k.on("tail"):
        dragon.fins(k, [(.06, 1.46, z + 1.20), (.36, 1.74, z + .90)], (.32, .26), (DA, "Team"))
        ps, rr = curve([Vector(p) for p in tail], [.35, .27, .205, .155, .115, .080, .045], 3)
        for q in range(7, 17):
            dragon.spike_(k, ps[q] + Vector((0, 0, rr[q] * .8)), (0, 0, 1), rr[q] * 1.3, rr[q] * .32, DA if q % 2 else "Team")
    for i, sx in SIDES:
        dragon.pinion(k, i, (sx * .34, .02, z + 1.80), (sx * .92, .42, z + 2.42), (sx * 1.30, .22, z + 3.24),
                      [(sx * 2.22, .72, z + 3.38), (sx * 2.28, 1.06, z + 2.52), (sx * 2.02, 1.18, z + 1.80), (sx * 1.40, 1.14, z + 1.46)], (sx * .40, .84, z + 1.62), "Team", DM, .036, "barrel", 1.75)
    dice = random.Random(8)
    with k.kind("base", join=True):  # the shell it climbed out of
        for i in range(11):
            a = math.tau * i / 11 + .15
            if .2 < math.sin(a) and math.cos(a) > -.1:  # room for the tail
                continue
            wide, h = .20 + .05 * (i % 2), .26 + .16 * (i * 3 % 4) / 3
            tilt = dice.uniform(.02, .16)
            k.drape([[(math.cos(a + q * wide) * (1.52 + tilt * t), math.sin(a + q * wide) * (1.52 + tilt * t), z + h * t * (1 + .38 * math.sin(q * 7 + i))) for q in (-1, -.6, -.2, .2, .6, 1)] for t in (0, .33, .66, 1)], "DragonDeep" if i % 3 else "Team", .050)


def dragon_eyed(k):
    """The champion the dragon looks out of."""
    z = plinth(k, .80)
    k.budget = 32000
    dragon.scenery(k, z, .60, 14)
    b = dragon.warrior(k, z, "king", "fighter")
    w = b.w
    cape(k, b, "Team", trim_mat=DA, low=.05, clasp=DA)
    k.acts.update(attack="claws", skill="hover")
    r, l = b.hand(0, .26, -.26, .22), b.hand(1, .24, -.32, -.06)
    for i, p, rx in ((0, r, -10), (1, l, 8)):
        dragon.arm(k, b, i, p)
        with k.on("hand%d" % i):
            dragon.talons(k, p, w, 1.22, rx, (-1, 1)[i] * 6)
            dragon.flame(k, p + Vector((0, .02, .15)), .62, 4)
    # the eye behind him: a burning ring, two lids and a slit that watches
    c = Vector((0, b.neck.y + .42, b.neck.z + .50))
    k.bone("halo", c, "hips")
    k.bone("gaze", c, "hips")
    k.acts.setdefault("spin", []).append(("halo", "y", 1))
    with k.on("halo"), k.kind("gear", c, True), k.at(c):
        k.torus(.62, .034, (0, 0, 0), DA, (90, 0, 0), seg=72)
        k.torus(.62, .014, (0, -.036, 0), "Fire", (90, 0, 0), seg=72)
        for i in range(12):
            a = math.tau * i / 12
            far = .30 if i % 3 == 0 else .17
            p = Vector((math.cos(a), 0, math.sin(a)))
            q = Vector((-math.sin(a), 0, math.cos(a)))
            k.tube([p * .63, p * (.64 + far * .4) + q * .03, p * (.64 + far * .75) + q * .02, p * (.64 + far) - q * .02], [.040, .034, .020, .003], "Team" if i % 3 == 0 else DA, 14)
            k.ball(.026, p * .62 + Vector((0, -.036, 0)), "Jade" if i % 2 else DA)
    lid = lambda t, up: Vector((math.cos(t) * .56, 0, up * math.sin(t) ** 1.15 * .31))
    with k.on("gaze"), k.at(c):
        with k.kind("sac", (0, 0, 0), True):
            rows = [[lid(math.pi * i / 16, 1).lerp(lid(math.pi * i / 16, -1), v) + Vector((0, -.055 * math.sin(math.pi * v) * math.sin(math.pi * i / 16), 0)) for i in range(1, 16)] for v in (0, .15, .35, .5, .65, .85, 1)]
            k.drape(rows, "DragonGlow", .024)
            k.ball(.215, (0, -.045, 0), "Fire", s=(1, .30, 1.12))
            with k.fine():
                k.plate([(0, -.235), (.034, -.13), (.050, 0), (.034, .13), (0, .235), (-.034, .13), (-.050, 0), (-.034, -.13)], .040, DK, (0, -.110, 0), bevel=.012)
        with k.kind("gear", (0, 0, 0), True):
            for up in (1, -1):
                k.tube([lid(math.pi * i / 14, up) * 1.03 + Vector((0, -.02, 0)) for i in range(15)], [.012 + .024 * math.sin(math.pi * i / 14) for i in range(15)], DM, 14)
                for i in range(3, 12, 2):  # lashes of horn
                    p = lid(math.pi * i / 14, up)
                    dragon.spike_(k, p * 1.05, (p.x * .8, -.15, p.z * 1.6), .10, .018, B)
    also(k, "idle", lambda t, x: {"gaze*": (.03 * math.sin(math.tau * x * 2),) * 3, "gaze@": (.03 * math.sin(math.tau * x), 0, 0)})
    also(k, "attack", lambda t, x: {"gaze*": (.22 * hump(t, .16, .34, .5, .8),) * 3})
    also(k, "skill", lambda t, x: {"gaze*": (.34 * hump(t, .20, .45, .92, 1.2),) * 3, "halo*": (.16 * hump(t, .20, .45, .92, 1.2),) * 3})
    dragon.finish(k, b, "king", "fighter")


# --- MegaMech. The core stands over the middle of 2x2 squares. Each part stands on its
# own square, faces outwards (-Y) and reaches back to the core at (0, 1.41). All five move
# their hips the same way, so the giant stays in one piece.
GIANT = {
    "attack": [(.18, {"hips@": (0, 0, -.07)}, "out"), (.34, {"hips@": (0, 0, .05)}, "in"), (.52, {"hips@": (0, 0, -.03)}), (.74, {"hips@": (0, 0, 0)})],
    "skill": [(.24, {"hips@": (0, 0, -.12)}, "out"), (.45, {"hips@": (0, 0, .10)}, "out"), (.90, {"hips@": (0, 0, .09)}), (1.08, {"hips@": (0, 0, -.05)}, "in")]}


def giant(k, attack=(), skill=()):
    """What the part does itself, on top of what all of them do."""
    k.acts["body"] = "rooted"
    k.acts["attack keys"] = sorted(GIANT["attack"] + list(attack), key=lambda q: q[0])
    k.acts["skill keys"] = sorted(GIANT["skill"] + list(skill), key=lambda q: q[0])


def coupling(k, r, wide=.10):
    """Where two robots lock into each other: a flange with bolts, looking along z."""
    k.lathe([(r * .55, -wide), (r * .96, -wide), (r, -wide * .7), (r, wide * .3), (r * .92, wide * .6), (r * .78, wide * .6), (r * .74, wide * .2), (r * .5, wide * .2)], ST, seg=48)
    k.torus(r * .99, .020, (0, 0, -wide * .2), AM)
    k.torus(r * .64, .020, (0, 0, wide * .24), AG)
    for i in range(10):
        a = math.tau * i / 10
        k.cyl(.026, .022, .040, (math.cos(a) * r * .86, math.sin(a) * r * .86, wide * .5), ST, seg=6)


def mech_core(k):
    k.voxel, k.budget, k.welds = .0125, 54000, True
    giant(k, [(.18, {"chest": (-6, 0, 10), "head": (4, 0, -6)}, "out"), (.34, {"chest": (13, 0, -8), "head": (-8, 0, 4)}, "in"), (.56, {"chest": (9, 0, -5)})],
          [(.24, {"chest": (10, 0, 0), "head": (12, 0, 0)}), (.45, {"chest": (-10, 0, 0), "head": (-14, 0, 0), "plate0": (0, 0, 44), "plate1": (0, 0, -44)}, "out"), (.90, {"chest": (-10, 0, 0), "head": (-14, 0, 0), "plate0": (0, 0, 44), "plate1": (0, 0, -44)})])
    k.bone("hips", (0, 0, 2.02))
    k.bone("chest", (0, 0, 2.26), "hips")
    k.bone("head", (0, -.10, 3.14), "chest")
    k.bone("reactor", (0, 0, 1.52), "hips")
    k.bone("heart", (0, -.62, 2.66), "chest")
    aether.spin(k, "reactor", "z", 1)
    with k.on("reactor"), k.kind("gear", (0, 0, 1.52), True):  # hangs under the giant
        k.lathe([(.04, 1.10), (.16, 1.15), (.23, 1.30), (.25, 1.52), (.20, 1.74)], AG, seg=40)
        for i in range(6):
            with k.at(rz=60 * i):
                k.plate([(.20, 1.76), (.44, 1.76), (.42, 1.52), (.31, 1.26), (.20, 1.12), (.17, 1.18), (.25, 1.34), (.27, 1.54)], .050, AM, bevel=.012)
        for zz, r in ((1.34, .30), (1.62, .385)):
            k.torus(r, .030, (0, 0, zz), ST, seg=56)
    with k.on("hips"):
        with k.kind("body", join=True):
            k.lathe([(.40, 1.66), (.70, 1.70), (.90, 1.82), (.97, 1.98), (.92, 2.16), (.70, 2.26), (.4, 2.28)], AS, seg=64)
            k.lathe([(.60, 1.74), (.52, 1.70), (.50, 1.78)], ST, seg=48)
            for zz, r in ((1.83, .925), (2.15, .945)):
                k.torus(r, .030, (0, 0, zz), AM, seg=72)
        for q in range(4):
            with k.kind("legs", join=True), k.at((0, 0, 2.02), rz=45 + 90 * q):  # one for each partner
                k.box((.34, .62, .46), (.86, 0, 0), "Team", bevel=.060, taper=(.95, .90))
                with k.at((1.00, 0, .0), 0, 84, 0):
                    coupling(k, .29)
                for s in (1, -1):
                    aether.piston(k, (.62, s * .40, -.18), (1.00, s * .30, .10), .045)
            with k.kind("body", join=True), k.at((0, 0, 1.99), rz=90 * q):
                aether.panel(k, aether.cutout(.26, .30, -.15, .15, .05), .060, AA if q % 2 else "Team", (0, -.955, 0), (0, 0, 0), .74, 4, .014)
                for x in (-.11, .11):
                    aether.lens(k, (x, -.99, .0), .050, ring=AM)
    with k.on("chest"):
        with k.kind("body", join=True):
            for i in range(4):  # waist
                k.lathe([(.40, 0), (.50 - .02 * i, .01), (.50 - .02 * i, .070), (.40, .080)], AM if i % 2 else ST, (0, 0, 2.22 + i * .080), seg=52)
            for a in (35, 145, 215, 325):
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                aether.piston(k, (c * .66, s * .56, 2.22), (c * .56, s * .40, 2.64), .052)
        c = Vector((0, .02, 2.80))
        with k.kind("torso", join=True), k.at(c):
            k.box((1.46, .92, .66), (0, .04, 0), AS, bevel=.11, taper=(1.10, 1.02))
            k.box((.96, .64, .16), (0, .02, .38), ST, bevel=.05)
            aether.grille(k, (0, -.44, .23), .40, .12, (0, 0, 0), 4, ST)
            k.gear(.31, .12, (0, -.42, -.14), AM, teeth=16)
            k.lathe([(.23, 0), (.24, .05), (.20, .09), (.165, .06)], ST, (0, -.47, -.14), (90, 0, 0), 48)
        with k.kind("gear", join=True), k.at(c):  # engine at the back
            k.box((.90, .34, .58), (0, .62, .02), ST, bevel=.06)
            aether.grille(k, (0, .80, .02), .56, .34, (0, 0, 180), 6, AM)
            for sx in (1, -1):
                k.tube([(sx * .40, .66, .14), (sx * .46, .70, .46), (sx * .54, .74, .98)], [.090, .094, .096], ST, 28)
                for q in (.3, .55, .8):
                    k.torus(.110, .022, (sx * (.40 + .14 * q), .66 + .08 * q, .14 + .84 * q), AM, (-6, sx * 8, 0))
                with k.cut():
                    k.cyl(.066, .066, .4, (sx * .525, .73, .80), DK, (-6, sx * 8, 0), 26)
                k.cyl(.064, .064, .03, (sx * .530, .734, .86), AG, (-6, sx * 8, 0), 24)
                aether.jet(k, (sx * .26, .86, -.24), 1.35, (152, 0, 0))
        for i, sx in SIDES:  # bonnet and windscreen of one lorry on each side
            k.bone("plate%d" % i, c + Vector((sx * .80, -.34, 0)), "chest")
            with k.on("plate%d" % i), k.kind("torso", join=True), k.at(c):
                pts = [(sx * x, zz) for x, zz in ((.30, -.28), (.42, -.40), (.70, -.38), (.84, -.16), (.88, .20), (.76, .36), (.24, .36), (.22, .22), (.38, .10), (.42, -.10))]
                aether.panel(k, pts, .20, "Team", (0, -.46, .02), (-3, 0, sx * 8), 0, 0, .030)
                aether.panel(k, [(sx * x, zz) for x, zz in ((.32, .13), (.46, .30), (.72, .30), (.78, .14), (.76, .04), (.48, .04))], .07, "Visor", (0, -.555, .0), (-3, 0, sx * 8), 0, 0, .012)
                aether.lens(k, (sx * .62, -.555, -.22), .062, (90, 0, sx * 8), AM)
                for q in range(3):
                    k.box((.26, .05, .028), (sx * .64, -.590, -.09 + q * .038), ST, (0, 0, sx * 8), .008)
            k.bone("pad%d" % i, c + Vector((sx * .66, .04, .26)), "chest")
            with k.on("pad%d" % i), k.at(c + Vector((sx * .86, .04, .20)), 0, sx * 10):
                with k.kind("shoulder", join=True):
                    k.box((.56, .76, .32), (0, 0, .10), "Team", bevel=.070, taper=(.74, .82))
                    k.box((.61, .81, .080), (0, 0, -.06), AM, bevel=.022)
                    k.box((.28, .40, .050), (-sx * .01, 0, .27), AA, bevel=.016)
                    for y in (-.28, 0, .28):
                        aether.bolt(k, (sx * .290, y, .04), .028, (0, 78 * sx, 0))
            aether.tyre(k, c + Vector((sx * 1.10, .04, .02)), .27, .17, "pad%d" % i)
    with k.on("heart"), k.kind("sac", (0, -.5, 2.66), True):
        k.lathe([(.17, 0), (.16, .05), (.08, .085), (.01, .095)], AG, (0, -.49, 2.66), (90, 0, 0), 40)
    also(k, "idle", lambda t, x: {"heart*": (.06 * math.sin(math.tau * x * 2),) * 3})
    also(k, "attack", lambda t, x: {"heart*": (.55 * hump(t, .20, .34, .44, .70),) * 3})
    also(k, "skill", lambda t, x: {"heart*": (.75 * hump(t, .25, .45, .92, 1.15),) * 3, "reactor*": (.16 * hump(t, .25, .45, .92, 1.15),) * 3})
    for i, sx in SIDES:
        also(k, "skill", lambda t, x, i=i, sx=sx: {"pad%d@" % i: (sx * .05 * hump(t, .2, .42, .92, 1.2), 0, .09 * hump(t, .2, .42, .92, 1.2))})
    with k.on("head"):
        with k.kind("head", join=True):
            k.cyl(.19, .17, .16, (0, -.08, 3.08), DK, seg=32)
            k.torus(.20, .030, (0, -.08, 3.13), AM)
        with k.at((0, -.12, 3.17), rx=4, s=1.95):
            aether.helm(k, "king", "fighter")


def mech_leg(k, trim):
    """Shared leg: foot, piston, knee and the shoulder that locks into the core."""
    z = plinth(k, .66)
    k.voxel, k.budget, k.welds = .0088, 34000, True
    aether.deck(k, z, .66)
    hips, hip, ankle = Vector((0, .74, 2.02)), Vector((0, .22, 1.70)), Vector((0, .04, z + .27))
    knee = ik(hip, ankle, (hip - ankle).length * .54, (0, -1, 0))
    k.bone("hips", hips)
    k.bone("chest", (0, .34, 1.86), "hips")
    k.bone("leg0", hip, "hips")
    k.bone("shin0", knee, "leg0")
    k.bone("foot0", ankle, "shin0")
    with k.on("foot0"), k.kind("legs", ankle, True), k.at((0, 0, z)):
        aether.servo(k, (0, .04, .27), .125, .20, AS, AM)
        k.box((.50, .74, .11), (0, -.06, .065), AS, bevel=.030)
        k.box((.46, .44, .19), (0, .02, .16), "Team", bevel=.050, taper=(.76, .66))
        for q in (-1, 0, 1):
            k.plate([(-.22, 0), (.12, 0), (.12, .14), (-.05, .14), (-.22, .06)], .135, AM if q else trim, (q * .155, -.28, .060), (0, 0, 90), .022)
        k.plate([(-.06, 0), (.16, 0), (.10, .14), (-.05, .18)], .24, AS, (0, .26, .060), (0, 0, 90), .022)
    with k.on("shin0"), k.kind("legs", knee, True):
        aether.servo(k, knee, .180, .215, AS, AM)
        aether.golem_limb(k, knee, ankle, .200, .225, "Team", trim)
        with k.along(knee, ankle):
            aether.panel(k, [(-.13, -.03), (0, -.19), (.13, -.03), (.115, .15), (-.115, .15)], .080, "Team", (0, -.215, 0), (-5, 0, 0), .66, 0, .020)
            aether.lens(k, (0, -.262, .04), .030)
    with k.on("leg0"), k.kind("legs", hip, True):
        aether.servo(k, hip, .230, .240, AS, AM)
        aether.golem_limb(k, hip, knee, .205, .185)
    with k.on("hips"), k.kind("shoulder", join=True):
        d = (hips - hip).normalized()
        for sx in (1, -1):  # fork that carries the leg
            with k.at((sx * .275, 0, 0)):
                with k.along(hip, hips) as ln:
                    k.box((.090, .30, ln * .96), (0, 0, ln * .46), "Team", bevel=.030)
                    k.box((.110, .12, ln * .60), (0, 0, ln * .46), trim, bevel=.020)
                k.cyl(.17, .17, .10, hip - Vector((.05, 0, 0)), "Team", (0, 90, 0), 36, .018)
                k.cyl(.060, .050, .05, hip + Vector((sx * .055, 0, 0)), ST, (0, 90 * sx, 0), 6)
        with k.along(hip, hips) as ln:
            k.box((.56, .36, .26), (0, 0, ln - .10), AS, bevel=.050)
        with k.along(hips - d * .02, hips + d * .2):
            coupling(k, .26, .09)
    with k.on("chest"), k.kind("body", join=True):  # turntable for what the part brings along
        k.lathe([(.16, 1.80), (.25, 1.86), (.27, 1.94), (.27, 2.02), (.22, 2.06)], AS, (0, .22, 0), seg=44)
        k.torus(.268, .020, (0, .22, 1.98), AM)
        for sx in (1, -1):
            aether.cable(k, [(sx * .22, .30, 1.96), (sx * .32, .42, 1.80), (sx * .24, .30, 1.42), (sx * .12, .16, 1.24)], .024)


def mech_tanker(k):
    """A wall that walks: the shield is let down until it stands on the ground."""
    mech_leg(k, AA)
    k.acts["grip"] = 1
    giant(k, [(.18, {"hand0@": (0, .16, .06), "hand0": (-8, 0, 0)}, "out"), (.34, {"hand0@": (0, -.32, .04), "hand0": (6, 0, 0)}, "in"), (.54, {"hand0@": (0, -.30, .03)})],
          [(.24, {"hand0@": (0, .02, .22), "hand0": (-6, 0, 0)}, "out"), (.45, {"hand0@": (0, -.10, -.46), "hand0": (0, 0, 0)}, "in"), (.95, {"hand0@": (0, -.10, -.46)}, "even")])
    for i, sx in SIDES:
        aether.tool_arm(k, None, i, (sx * .30, .20, 2.02), (sx * .56, .02, 1.72), (sx * .30, -.44, 1.50), .074)
        with k.on("hand%d" % i), k.kind("arm", join=True):
            aether.servo(k, (sx * .30, -.44, 1.50), .100, .085, AS, AM)
    with k.on("chest"), k.kind("gear", join=True):
        k.box((.44, .36, .26), (0, .20, 2.16), "Team", bevel=.050, taper=(.84, .84))
        aether.lens(k, (0, .01, 2.18), .070, ring=AM)
        for sx in (1, -1):
            aether.lens(k, (sx * .13, .015, 2.12), .026, ring=ST)
    with k.on("hand0"):
        aether.slab(k, (0, -.62, 1.44), .56, .76, (4, 0, 0))


def mech_fighter(k):
    """One arm is a circular saw as big as a knight, the other a gripper."""
    mech_leg(k, "Red")
    giant(k, [(.18, {"chest": (-6, 0, 30), "hand0@": (.04, .22, .30), "hand0": (-24, 0, 0), "hand1@": (0, -.05, 0)}, "out"), (.34, {"chest": (6, 0, -26), "hand0@": (-.10, -.26, -.34), "hand0": (22, 0, 0), "hand1@": (0, .12, .06)}, "in"), (.56, {"chest": (6, 0, -34), "hand0@": (-.14, -.24, -.40), "hand0": (26, 0, 0)}, "out")],
          [(.24, {"chest": (0, 0, 50), "hand0@": (.10, .10, .10)}, "out"), (.45, {"chest": (4, 0, -30), "hand0@": (0, -.24, -.10), "hand1@": (0, .10, .10)}, "in"), (.68, {"chest": (4, 0, 34), "hand0@": (.06, -.24, -.20)}), (.90, {"chest": (4, 0, -34), "hand0@": (-.06, -.24, -.28)})])
    with k.on("chest"), k.kind("gear", join=True):
        k.box((.62, .42, .30), (0, .22, 2.18), "Team", bevel=.060, taper=(.80, .84))
        aether.lens(k, (0, .0, 2.20), .060, ring=AM)
        aether.grille(k, (0, .435, 2.18), .30, .16, (0, 0, 180), 4, AM)
    aether.tool_arm(k, None, 0, (.30, .20, 2.12), (.62, .10, 2.44), (.52, -.40, 2.00), .092)
    aether.tool_arm(k, None, 1, (-.30, .20, 2.12), (-.62, .06, 1.92), (-.44, -.46, 1.66), .082)
    with k.on("hand0"), k.kind("weapon", join=True):
        aether.servo(k, (.52, -.40, 2.00), .115, .120, AS, AM)
        for x in (-.085, .085):  # fork
            k.box((.036, .52, .12), (.52 + x, -.64, 1.95), "Red", (12, 0, 0), .014)
    aether.saw(k, "saw0", (.52, -.86, 1.90), .44, "hand0", 2)
    with k.on("hand1"):
        aether.claw(k, (-.44, -.60, 1.64), 2.05, (0, -1, -.08), 3, "Red")


def mech_archer(k):
    """Twelve missiles on a turntable."""
    mech_leg(k, AA)
    giant(k, [(.20, {"rack": (-5, 0, 0)}), (.34, {"rack": (0, 0, 0)}), (.42, {"rack": (-10, 0, 0), "chest": (-3, 0, 0)}, "out"), (.70, {"rack": (0, 0, 0)})],
          [(.30, {"rack": (-26, 0, 0)}), (.95, {"rack": (-26, 0, 0)})])
    with k.on("chest"), k.kind("gear", join=True):
        k.box((.30, .34, .34), (0, .22, 2.18), AS, bevel=.040)
        aether.lens(k, (0, .035, 2.16), .075, ring=AM)
        for sx in (1, -1):
            k.box((.075, .34, .54), (sx * .56, .14, 2.34), "Team", bevel=.024, taper=(1, .70))
            aether.servo(k, (sx * .56, .10, 2.52), .095, .055, AS, AM)
        k.box((1.10, .24, .12), (0, .22, 2.12), AM, bevel=.030)
    k.bone("rack", (0, .10, 2.52), "chest")
    names = aether.rack(k, (0, .0, 2.54), 4, 3, "miss", "rack", 1.42, -10)
    with k.on("rack"), k.kind("gear", join=True), k.at((0, .0, 2.54), rx=-10):
        for sx in (1, -1):
            k.box((.10, .30, .10), (sx * .28, .06, .38), AA, bevel=.022)
            aether.lens(k, (sx * .28, -.10, .39), .030, ring=ST)
    aether.launch(k, "attack", names[8:11], .33, .08, (0, -2.0, .45))
    aether.launch(k, "skill", names, .43, .040, (0, -1.7, 1.2))


def mech_supporter(k):
    """A crane, a basket of spare parts, and a gripper that is good with both."""
    mech_leg(k, "Gold")
    giant(k, [(.34, {"chest": (4, 0, -6)}, "in")], [(.45, {"chest": (0, 0, 10)}), (.9, {"chest": (0, 0, -10)})])
    aether.crane(k, None, (.0, .20, 2.10), (.20, .16, 2.86), (.06, -.66, 2.78), .074)
    also(k, "attack", lambda t, x: {"crane": (0, 0, -34 * hump(t, .05, .2, .22, .36) + 30 * hump(t, .24, .36, .5, .9)), "hook@": (0, -.10 * hump(t, .26, .36, .5, .8), -.42 * hump(t, .22, .34, .46, .8))})
    with k.on("chest"), k.kind("gear", join=True), k.at((-.02, .48, 2.22)):
        k.box((.74, .46, .10), (0, 0, -.08), AS, bevel=.026)
        for sx in (1, -1):
            k.box((.050, .48, .32), (sx * .37, 0, .06), "Team", bevel=.016)
            k.box((.76, .050, .32), (0, sx * .23, .06), "Team", bevel=.016)
            k.box((.78, .070, .050), (0, sx * .23, .23), AM, bevel=.014)
            k.box((.070, .50, .050), (sx * .37, 0, .23), AM, bevel=.014)
        k.gear(.20, .070, (-.17, -.02, .26), "Gold", (24, 30, 0), 12)
        k.gear(.15, .060, (.17, .06, .25), AM, (-34, 20, 0), 10)
        k.cyl(.050, .050, .34, (.05, -.08, .12), ST, (30, 38, 0), 6, .008)
        k.box((.16, .16, .16), (.16, -.08, .24), AA, (20, 30, 40), .030)
        k.ball(.075, (-.02, .10, .30), AG)
    with k.on("chest"), k.kind("gear", join=True):
        k.box((.32, .24, .24), (0, .06, 2.14), "Team", bevel=.040)
        for sx in (1, -1):
            aether.lens(k, (sx * .075, -.07, 2.16), .050, ring=AM)


def scrap(k):
    """What a wreck leaves behind; three of these pay for a new form."""
    k.voxel, k.budget = .0065, 9000
    with k.kind("base", join=True):
        k.gear(.32, .080, (-.16, -.10, .13), AM, (70, 14, 0), 14)
        k.torus(.19, .022, (-.16, -.115, .17), ST, (-20, 14, 0))
        k.cyl(.060, .060, .12, (-.16, -.08, .10), ST, (-20, 14, 0), 28, .010)
    with k.kind("base", join=True):
        k.gear(.22, .070, (.28, .16, .13), "Gold", (62, -24, 40), 12)
        k.cyl(.050, .050, .10, (.28, .16, .10), ST, (-28, -24, 40), 6, .008)
    with k.kind("base", join=True):
        k.gear(.13, .050, (.32, -.24, .15), ST, (30, 50, 10), 10)
        with k.at((.12, -.30, .08), 12, -14, 30):
            aether.panel(k, aether.cutout(.24, .20, -.14, .14, .05), .036, AA, (0, 0, 0), (-90, 0, 0), .74, 4)
    with k.kind("base", join=True), k.at((-.34, .24, .13), 70, 0, 40):
        k.lathe([(.060, -.18), (.095, -.16), (.100, -.10), (.100, .10), (.080, .14), (.045, .15), (.045, .24)], "Team", seg=32)
        for zz in (-.08, .08):
            k.torus(.101, .012, (0, 0, zz), AM)
    with k.kind("base", join=True):
        aether.servo(k, (-.02, .30, .14), .090, .080, AS, AM, (20, 60, 0))
        aether.cable(k, [(-.42, .08, .03), (-.30, .28, .24), (.02, .24, .32), (.18, .02, .20)], .024, "Red")
        aether.cable(k, [(.44, -.02, .03), (.22, -.10, .29), (-.04, -.24, .27), (-.16, -.38, .04)], .020)
        aether.lens(k, (.05, .02, .30), .060, (18, 16, 0), ST)
    aether.scrap(k, [(.44, .02, 0), (-.46, -.12, 0), (.06, -.48, 0), (-.18, .46, 0), (.40, -.42, 0), (.20, .42, 0)], 1.1)


def infection(k):
    """Growth that has climbed a Thrall."""
    k.voxel, k.budget = .0072, 18000
    k.acts["body"] = "rooted"
    k.acts["attack keys"] = k.acts["skill keys"] = [(.2, {})]
    with k.kind("base", join=True):
        k.line([(math.cos(math.tau * i / 28) * (.68 + .030 * math.sin(i * 2.1)), math.sin(math.tau * i / 28) * (.68 + .030 * math.sin(i * 2.1)), .045) for i in range(28)], .072, EM, closed=True, seg=18)
        for i in range(17):
            a, r = math.tau * i / 17, .66 + .06 * (i % 2)
            k.ball(.070 + .032 * (i * 7 % 5) / 4, (math.cos(a) * r, math.sin(a) * r, .050), (EF, EM, EA)[i % 3], s=(1.25, 1.1, .85))
        for i in range(6):  # swollen roots
            a = math.tau * i / 6
            k.ball(.135, (math.cos(a - .02) * .73, math.sin(a - .02) * .73, .06), (EM, EA, EF)[i % 3], s=(1.1, 1.1, .9))
    for i in range(6):
        a = math.tau * i / 6
        turn = [(0, .73, .06), (.45, .67, .30), (.95, .56, .62), (1.45, .49, .94), (1.85, .55, 1.20), (2.10, .68, 1.30)]
        pts = [(math.cos(a + q) * r, math.sin(a + q) * r, zz * (1 - .14 * (i % 2))) for q, r, zz in turn]
        eldritch.grow(k, "t%d" % i, pts, [.115, .095, .074, .054, .036, .016], (EM, EA, "Slime")[i % 3], "root", B, EF, 5, 6, 18, a + 1.4)
    for a, zz, r in ((.3, .20, .115), (2.0, .48, .100), (3.5, .18, .125), (5.0, .54, .090), (1.2, .80, .075), (4.2, .86, .070)):
        d = .64 - .10 * zz
        eldritch.sac(k, (math.cos(a) * d, math.sin(a) * d, zz), r, EF, "root")
    eldritch.eye(k, (math.cos(-1.7) * .60, math.sin(-1.7) * .60, .52), .105, (math.cos(-1.7), math.sin(-1.7), .15))


THEMES = {"egg": "dragon", "dragon": "dragon", "dragoneye": "dragon", "dragon_wings": "dragon", "helling": "eldritch", "husk": "eldritch", "infection": "eldritch",
          "mech_core": "aether", "mech_tanker": "aether", "mech_fighter": "aether", "mech_archer": "aether", "mech_supporter": "aether", "scrap": "aether"}
ALL = {"helling": helling, "husk": husk, "egg": egg, "dragon": elder_dragon, "dragoneye": dragon_eyed, "dragon_wings": dragon_wings,
       "mech_core": mech_core, "mech_tanker": mech_tanker, "mech_fighter": mech_fighter, "mech_archer": mech_archer, "mech_supporter": mech_supporter,
       "scrap": scrap, "infection": infection}
