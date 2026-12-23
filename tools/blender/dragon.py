"""Dragon Soul: lacquered armour, silk, horns, jade and fire."""
import kit
from hero import *

kit.THEME = "dragon"
M, A, G, J, S = "DragonMain", "DragonAccent", "DragonGlow", "Jade", "DragonDeep"


# --- Ornaments

def horns(k, z, s=1.0, mat=A):
    for sx in (1, -1):
        k.tube([(sx * .13 * s, .02, z), (sx * .28 * s, .10 * s, z + .10 * s), (sx * .34 * s, .08 * s, z + .30 * s), (sx * .27 * s, 0, z + .46 * s)], [.055 * s, .048 * s, .032 * s, .004], mat, 8)


@part_of("weapon", True)
def flame(k, loc, s=1.0, tongues=3):
    """Fire with a bright heart and curling tongues."""
    x, y, z = loc
    with k.whole():
        k.lathe([(.05 * s, 0), (.14 * s, .10 * s), (.10 * s, .24 * s), (.01, .46 * s)], G, loc, seg=8)
        for i in range(tongues):
            a = math.tau * i / tongues + .5
            c, q = math.cos(a), math.sin(a)
            k.tube([(x + c * .06 * s, y + q * .06 * s, z + .04 * s), (x + c * .15 * s, y + q * .15 * s, z + .16 * s), (x + c * .10 * s, y + q * .10 * s, z + .34 * s)], [.055 * s, .05 * s, .004], "Fire", 6)


def roof(k, z, rad, h, mat=M, edge=A):
    """Square pagoda roof with curved slopes and turned-up corners."""
    n = 5
    for r in range(4):
        with k.whole(), k.at((0, 0, 0), rz=90 * r):
            rows = []
            for i in range(n):
                t = i / (n - 1)
                out = rad * (1.0 - .72 * t)
                zz = z + h * (t ** 1.5)
                rows.append([(out * q, -out, zz + .16 * rad * abs(q) ** 3 * (1 - t)) for q in (-1, -.6, 0, .6, 1)])
            k.drape(rows, mat, .05)
            for q in (-.66, -.33, 0, .33, .66):  # tile ridges
                k.tube([(rad * q, -rad * .99, z + .04), (rad * q * .62, -rad * .62, z + h * .42 + .03), (rad * q * .30, -rad * .32, z + h + .01)], [.022, .022, .018], S, 5)
        c, s_ = math.cos(math.tau * (r + .5) / 4), math.sin(math.tau * (r + .5) / 4)
        d = rad * 1.414
        k.tube([(c * d * .94, s_ * d * .94, z + .13 * rad), (c * d * 1.04, s_ * d * 1.04, z + .22 * rad), (c * d * 1.06, s_ * d * 1.06, z + .44 * rad)], [.045, .04, .006], edge, 6)
    k.box((rad * 1.9, rad * 1.9, .05), (0, 0, z - .01), edge, bevel=.01)
    k.box((rad * .62, rad * .62, .08), (0, 0, z + h + .01), edge, bevel=.02)


def scales(k, rows, n, prof, mats=(M, "Team"), size=.20, tilt=0):
    """Rings of overlapping scales; prof(t) gives (radius, z) for t from 0 to 1."""
    for r in range(rows):
        rad, z = prof(r / max(1, rows - 1))
        for i in range(n):
            a = math.tau * (i + .5 * (r % 2)) / n
            k.plate([(-size * .5, size * .4), (size * .5, size * .4), (size * .42, -size * .2), (0, -size * .62), (-size * .42, -size * .2)], .05, mats[(i + r) % len(mats)], (math.cos(a) * rad, math.sin(a) * rad, z), (tilt, 0, math.degrees(a) + 90), .012)


def ribbon(k, pts, w=.09, mat=A, side=(0, 0, 1)):
    """Silk ribbon along a curve."""
    ps, _ = curve([Vector(p) for p in pts], [1] * len(pts), 4)
    s = Vector(side).normalized() * w
    k.drape([[p - s * (1 - .5 * i / len(ps)), p, p + s * (1 - .5 * i / len(ps))] for i, p in enumerate(ps)], mat, .02)


@part_of("weapon", True)
def bow(k, loc, s, rz=0):
    with k.whole(), k.at(loc, 0, 0, rz, s):
        k.tube([(0, .12, .66), (0, -.02, .60), (0, -.16, .32), (0, -.12, 0), (0, -.16, -.32), (0, -.02, -.60), (0, .12, -.66)], [.015, .035, .050, .045, .050, .035, .015], A, 8)
        k.ball(.06, (0, -.14, 0), M, 1)
        k.tube([(0, .12, .66), (0, .28, 0), (0, .12, -.66)], .010, "Paper", 4)
        k.tube([(0, .28, 0), (0, -.36, 0)], .018, "Wood", 4)
    with k.at(loc, 0, 0, rz, s):
        flame(k, (0, -.42, -.10), .8, 2)


@part_of("weapon", True)
def scale_shield(k, loc, r, rz=0, rx=0, mat=J):
    with k.whole(), k.at(loc, rx, 0, rz):
        k.lathe([(r * .55, -.05), (r, 0), (r * 1.02, .05), (r * .88, .09)], A, (0, 0, 0), (90, 0, 0), 14)
        k.lathe([(r * .90, .04), (r * .70, .13), (r * .30, .18), (.01, .19)], mat, (0, 0, 0), (90, 0, 0), 14)
        for i in range(8):
            a = math.tau * i / 8
            k.cyl(.055, 0, .10, (math.cos(a) * r * .78, -.10, math.sin(a) * r * .78), A, (90, 0, 0), 5)
        k.ball(r * .20, (0, -.19, 0), G, 1)
        for sx in (1, -1):
            k.tube([(sx * r * .16, -.18, r * .24), (sx * r * .42, -.18, r * .40), (sx * r * .48, -.18, r * .64)], [.05, .04, .005], A, 6)


@part_of("weapon", True)
def sword(k, p, ln, rx=0, ry=0, rz=0, s=1.0, mat="Steel"):
    """Curved single-edged blade."""
    with k.whole(), k.at(p, rx, ry, rz, s):
        k.cyl(.035, .035, .26, (0, 0, -.16), S, seg=8)
        k.ring(.08, .03, (0, 0, .11), A, seg=8, h=.03)
        k.plate([(-.04, .12), (.05, .12), (.09, ln * .5), (.02, ln * .86), (-.10, ln), (-.04, ln * .5)], .03, mat, r=(0, 0, 90))
        ribbon(k, [(0, 0, -.16), (.06, .12, -.24), (-.02, .26, -.22), (.05, .38, -.34)], .03, "Red")


@part_of("gear", True)
def beads(k, centre, rx, rz, n, r, mat="Wood", big=J, tilt=0):
    """A string of prayer beads around the neck."""
    with k.at(centre, rx=tilt):
        for i in range(n):
            a = math.tau * i / n
            k.ball(r * (1.5 if i % 6 == 0 else 1), (math.cos(a) * rx, math.sin(a) * rx * .8, -abs(math.sin(a / 1) if math.sin(a) < 0 else 0) * rz), big if i % 6 == 0 else mat, 1)


@part_of("weapon", True)
def lantern(k, p, s=1.0, mat=G):
    x, y, z = p
    with k.whole():
        k.lathe([(.05 * s, -.13 * s), (.12 * s, -.09 * s), (.14 * s, 0), (.12 * s, .09 * s), (.05 * s, .13 * s)], mat, p, seg=10)
        for q in (-.13, .13):
            k.cyl(.07 * s, .07 * s, .03 * s, (x, y, z + q * s - .015 * s), A, seg=8)
        k.cyl(.02 * s, .005, .16 * s, (x, y, z - .30 * s), "Red", seg=6)


def dragon_head(k, s=1.0, mat=M, crown=True, jaw=20):
    """Head looking along -Y; the origin is where it meets the neck."""
    with k.whole(), k.at(s=s):
        k.ball(.22, (0, -.02, .04), mat, 1, (1, 1.05, .92))
        k.box((.32, .46, .20), (0, -.30, .05), mat, (10, 0, 0), .06, (.86, .84))
        k.box((.26, .22, .15), (0, -.55, .0), mat, (12, 0, 0), .05)
        k.box((.22, .46, .08), (0, -.32, -.12), S, (jaw, 0, 0), .03)
        for sx in (1, -1):
            k.box((.09, .22, .07), (sx * .12, -.18, .18), A, (14, sx * 18, sx * -10), .02)
            k.ball(.045, (sx * .155, -.24, .12), G, 1)
            k.ball(.035, (sx * .07, -.655, .05), S, 1)
            k.tube([(sx * .11, -.60, .0), (sx * .28, -.66, -.02), (sx * .36, -.52, -.20), (sx * .30, -.40, -.32)], [.024, .022, .016, .003], A, 5)
            for i in range(3):
                k.cyl(.026, 0, .10, (sx * .10, -.36 - i * .10, -.03 - i * .02), "Bone", (180, 0, 0), 4)
            for i in range(3):  # cheek fins
                k.cyl(.05, 0, .24, (sx * .17, .02 + i * .02, .10 - i * .10), A, (-74, 0, sx * (24 + i * 10)), 5)
    if crown:
        with k.at((0, -.02, .16 * s), s=s):
            horns(k, 0, .95)


# --- The warrior

@part_of("head", True)
def helm(k, base, role):
    """Head at the origin, about .34 high."""
    with k.whole():
        k.lathe([(.10, -.03), (.15, .02), (.165, .12), (.15, .22), (.10, .28)], "Paper", seg=12)
        for sx in (1, -1):
            k.box((.07, .035, .028), (sx * .065, -.155, .14), G, (0, sx * -12, 0), 0)
    if base == "bishop":  # sage hat, split like a mitre
        k.lathe([(.40, .19), (.38, .23), (.20, .33), (.05, .42)], "Wood", seg=14)
        k.ring(.385, .03, (0, 0, .20), A, seg=14, h=.03)
        if role in ("supporter", "archer"):  # beard
            k.tube([(0, -.13, .03), (.01, -.20, -.12), (0, -.18, -.32)], [.075, .055, .006], "Paper", 7)
        with k.at((0, 0, .36)):
            crest(k, base, "Team", .74)
        return
    with k.whole():
        k.lathe([(.185, .16), (.195, .22), (.16, .31), (.08, .36), (.02, .37)], M, seg=12)
        k.ring(.185, .035, (0, 0, .165), A, seg=12, h=.05)
        for i in range(5):  # neck guard
            a = math.pi * (i + .5) / 5
            k.box((.12, .035, .16), (math.cos(a) * .195, math.sin(a) * .195, .10), "Team" if i % 2 else M, (16, 0, math.degrees(a) - 90), .015)
        if role in ("fighter", "tanker"):  # snarling mask
            k.box((.22, .08, .10), (0, -.14, .055), S, (6, 0, 0), .03)
            for i in range(4):
                k.cyl(.014, 0, .045, (-.05 + i * .034, -.185, .035), "Bone", seg=4)
    horns(k, .22, .92 if base != "king" else 1.05)
    with k.at((0, 0, .33)):
        crest(k, base, "Team", .88)


@part_of("torso")
def cuirass(k, b, robe=False):
    w, h = b.w, b.h
    k.box((.34 * w, .26 * w, .15 * h), b.hip, S, bevel=.04)
    k.tube([b.waist - b.up * .02, b.waist + b.up * .12 * h], [.165 * w, .175 * w], M, 10)
    k.ring(.185 * w, .06, b.waist, A, (b.lean, 0, 0), 12, h=.09)  # sash with a knot
    k.ball(.05 * w, b.waist + Vector((0, -.20 * w, .04)), A, 1)
    for sx in (1, -1):
        ribbon(k, [b.waist + Vector((sx * .02, -.21 * w, .03)), b.waist + Vector((sx * .07, -.27 * w, -.12)), b.waist + Vector((sx * .05, -.26 * w, -.30 * h))], .035, A, (1, 0, 0))
    with b.on_chest(k):
        k.box((.46 * w, .32 * w, .34 * h), (0, 0, .02 * h), "Team", taper=(1.18, 1.06), bevel=.09)
        for i in range(3):  # lacquered bands
            k.box(((.38 + i * .03) * w, .06, .065 * h), (0, -.155 * w - i * .004, (-.08 + i * .085) * h), M if not robe else "Team", bevel=.02)
        k.cyl(.075 * w, .075 * w, .05, (0, -.19 * w, .08 * h), A, (90, 0, 0), 12)
        k.ball(.05 * w, (0, -.23 * w, .08 * h), J, 1, (1, .6, 1))
        k.ring(.14 * w, .06, (0, -.01, .20 * h), A, seg=12, h=.07)


@part_of("shoulder")
def sode(k, b, rows=3, mats=(M, "Team"), s=1.0):
    """Layered shoulder plates."""
    w = b.w * s
    for i, sx in SIDES:
        p = b.sh[i]
        k.ball(.12 * w, p, S, 1)
        for r in range(rows):
            with k.at((p.x + sx * (.03 + r * .055) * w, p.y, p.z + (.10 - r * .085) * w), 0, sx * (22 + r * 16), b.twist):
                k.box((.26 * w, (.32 + r * .02) * w, .045), (0, 0, 0), mats[r % len(mats)], bevel=.018)
                k.box((.03, (.33 + r * .02) * w, .055), (sx * .125 * w, 0, 0), A, bevel=.01)


def sleeve(k, e, hand, w, mat="Team"):
    """Wide silk sleeve on the forearm."""
    d = (Vector(hand) - e)
    ln = d.length
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    r = tuple(math.degrees(v) for v in q)
    with k.whole():
        k.lathe([(.075 * w, 0), (.11 * w, ln * .45), (.18 * w, ln * .94), (.15 * w, ln * .95), (.06 * w, ln * .5)], mat, e, r, 12)
        k.ring(.172 * w, .025, Vector(e) + d * .92, A, r, 12, h=.03)


@part_of("legs")
def warrior(k, z, base, role, **more):
    """Lamellar warrior (pawns, kings) or robed sage (bishops, queens)."""
    robe = base in ("bishop", "queen")
    if robe:
        more = {"step": .03, "crouch": 0, "lean": 7 if role == "fighter" else 2, **more}
    b = pose(z, base, role, **more)
    w, h = b.w, b.h
    if robe:
        top = b.hip.z + .06 * h
        silk = "Team" if base == "queen" else M
        rad = .56 if base == "queen" else .46
        k.lathe([(rad * .84 * w, z + .02), (rad * .72 * w, z + .22 * h), (.19 * w, top)], S, seg=14)
        skirt(k, z + .02, top, rad * w, .21 * w, 9, silk, None, 1.04, 1, .045, -.03)
        skirt(k, z + .02, z + .08, (rad + .015) * w, (rad - .02) * w, 9, A, None, 1.04, 1, .05)
        k.drape([[(x * .12 * w * (1 + t * .5), -(.22 + (rad - .20) * t ** 1.2) * w - .01, top - (top - z - .08) * t) for x in (-1, 0, 1)] for t in (0, .35, .7, 1)], A if base == "queen" else "Team", .03)
    else:
        stride(k, b, S, M, A, "Team")
        skirt(k, z + .22 * h, b.hip.z + .05 * h, .36 * w, .22 * w, 7, "Team", M, .90, 0, .045, .02)
        if base == "king":
            skirt(k, z + .13 * h, z + .30 * h, .43 * w, .33 * w, 9, M, "Team", .90, 0, .045, .02)
    cuirass(k, b, robe)
    sode(k, b, 2 if robe else 3, (M, "Team") if base != "bishop" else ("Team", A), 1.18 if role == "tanker" else 1.0)
    with b.on_head(k):
        helm(k, base, role)
    return b


def arms(k, b, r, l, robe, thick=.085, hints=(None, None)):
    out = []
    for i, p in ((0, r), (1, l)):
        e = reach(k, b, i, p, M, S if not robe else "Paper", thick, hints[i], "Paper")
        if robe:
            with k.kind("arm", e):
                sleeve(k, e, p, b.w, "Team")
        out.append(e)
    return out


@part_of("weapon", True)
def talons(k, p, w, s=1.0, rz=0, aim=0):
    """Dragon-claw gauntlet."""
    with k.whole(), k.at(p, aim, 0, rz, w * s):
        k.box((.24, .24, .20), (0, .02, 0), A, bevel=.06)
        k.box((.20, .16, .08), (0, .06, .12), M, bevel=.03)
        for t in (-1, 0, 1):
            k.tube([(t * .08, -.08, .05), (t * .10, -.28, .14), (t * .10, -.46, .06), (t * .09, -.56, -.08)], [.045, .045, .03, .003], G, 6)
        k.tube([(.10, 0, -.04), (.20, -.10, -.08), (.20, -.24, -.06)], [.04, .03, .003], G, 6)


@part_of("weapon", True)
def staff(k, p, ln, below=.62, mat="Wood"):
    x, y, z = p
    k.cyl(.032, .032, ln, (x, y, z - below), mat, seg=8)
    return Vector((x, y, z - below + ln))


# --- One square

def foot_hero(k, base, role):
    z = plinth(k, {"pawn": .64, "bishop": .70, "queen": .76, "king": .80}[base])
    robe = base in ("bishop", "queen")
    b = warrior(k, z, base, role)
    w = b.w
    if base == "king":
        cape(k, b, "Team", trim_mat=A, low=.03)
    {"supporter": supporter, "archer": archer, "fighter": fighter, "tanker": tanker}[role](k, b, base, robe)


@part_of("weapon")
def supporter(k, b, base, robe):
    w = b.w
    r, l = b.hand(0, .16, -.34, -.18), b.hand(1, .02, -.42, -.16)
    if base == "bishop":  # Dragon Oracle: a small dragon circles the pearl
        r, l = b.hand(0, .0, -.40, -.18), b.hand(1, .0, -.40, -.18)
        arms(k, b, r, l, True)
        c = (r + l) / 2 + Vector((0, -.14, .20))
        k.ball(.17, c, J, 1)
        k.ball(.09, c + Vector((0, -.11, .02)), G, 1)
        pts = [c + Vector((math.cos(a) * .32, math.sin(a) * .22, .16 * math.sin(a * .5) - .10 + .05 * i)) for i, a in enumerate((-.4, .6, 1.6, 2.6, 3.6, 4.6))]
        k.tube(pts, [.01, .035, .05, .055, .05, .045], A, 8)
        with k.at(pts[-1], rz=60, s=.36):
            dragon_head(k, 1, A)
        with b.on_chest(k):  # scrolls on the back
            for i in range(4):
                k.cyl(.05, .05, .52, (-.26, .28 * w, -.12 + i * .11), "Paper" if i % 2 else "Team", (0, 90, 0), 8)
                for sx in (1, -1):
                    k.cyl(.03, .03, .05, (sx * .27 - (.05 if sx < 0 else 0), .28 * w, -.12 + i * .11), "Wood", (0, 90, 0), 8)
        return
    if base == "queen":  # Jade Empress: jade halo and fan
        arms(k, b, r, l, True)
        with b.on_chest(k), k.at((0, .24 * w, .34)):
            k.ring(.44 * w, .07, (0, 0, 0), J, (90, 0, 0), 20, h=.05)
            for i in range(12):
                a = math.tau * i / 12
                k.cyl(.045, 0, .20, (math.cos(a) * .47 * w, 0, math.sin(a) * .47 * w), A if i % 2 else J, (0, 90 - math.degrees(a), 0), 5)
        with k.whole(), k.at(r + Vector((.02, -.06, .02)), rx=-10, rz=8):
            for i in range(7):  # fan of jade leaves
                a = (i - 3) * 17
                k.plate([(-.03, .06), (.03, .06), (.075, .44), (0, .52), (-.075, .44)], .018, J if i % 2 else "Paper", (0, -.004 * i, 0), (0, a, 0), 0)
            k.ball(.05, (0, 0, .03), A, 1)
        k.ball(.14, l + Vector((0, -.10, .22)), J, 1)
        k.ring(.21, .025, l + Vector((0, -.10, .22)), A, (28, 0, 0), 14)
        for sx in (1, -1):
            ribbon(k, [b.chest + Vector((sx * .22, .16, .20)), b.chest + Vector((sx * .56, .26, .10)), b.chest + Vector((sx * .62, .16, -.24)), b.chest + Vector((sx * .72, .20, -.52))], .07, J)
        return
    if base == "king":  # Emperor of Bonds: rings that tie the army together
        arms(k, b, r, l, False)
        top = staff(k, r, 1.72, .72)
        k.ring(.19, .05, top + Vector((0, 0, .16)), A, (90, 0, 0), 16)
        k.ball(.10, top + Vector((0, 0, .16)), J, 1)
        for sx in (1, -1):
            k.ring(.07, .025, top + Vector((sx * .19, 0, .02)), J, (90, 0, 30), 10)
        for i in range(9):  # a chain of jade rings around him
            a = math.pi * (i / 8) + math.pi * .0
            p = b.chest + Vector((math.cos(a) * .66, .12 + math.sin(a) * .32, -.12 + .30 * math.cos(a) ** 2))
            k.ring(.095, .030, p, J if i % 2 else A, (90 if i % 2 else 20, 0, math.degrees(a)), 10)
        k.ball(.13, l + Vector((0, -.08, .20)), G, 1)
        k.ring(.19, .03, l + Vector((0, -.08, .20)), J, (20, 0, 0), 12)
        return
    # Shrine Acolyte: lantern staff, bell and paper charms
    arms(k, b, r, l, False)
    top = staff(k, r, 1.46, .60)
    k.tube([top - Vector((0, 0, .04)), top + Vector((0, -.08, .10)), top + Vector((0, -.26, .10))], [.032, .03, .02], "Wood", 7)
    lantern(k, top + Vector((0, -.27, -.10)), 1.15)
    with k.whole():
        k.lathe([(.12, 0), (.11, .04), (.09, .14), (.02, .19)], A, l + Vector((0, -.06, -.16)), seg=12)
        k.ball(.03, l + Vector((0, -.06, -.17)), S, 1)
    with b.on_chest(k):
        k.box((.38, .22, .42), (0, .26 * w, -.02), "Wood", bevel=.04)
        with k.at((0, .26 * w, 0)):
            roof(k, .20, .22, .14)
        for sx in (-1, 0, 1):
            k.box((.07, .02, .22), (sx * .12, .385 * w, -.04), "Paper", (4, 0, sx * 4), 0)


@part_of("weapon")
def archer(k, b, base, robe):
    w = b.w
    if base == "bishop":  # Fire Sage: fire in both hands and behind him
        r, l = b.hand(0, .20, -.34, .10), b.hand(1, .14, -.42, -.10)
        arms(k, b, r, l, True)
        flame(k, r + Vector((0, -.04, .06)), 1.15)
        flame(k, l + Vector((0, -.06, .06)), .95)
        for i in range(5):
            a = math.pi * (i + .5) / 5
            c = b.neck + Vector((math.cos(a) * .58, .26, -.10 + math.sin(a) * .62))
            flame(k, c, .72, 2)
        with b.on_chest(k):
            k.ring(.56, .035, (0, .26, .18), A, (90, 0, 0), 20, 180, .03)
        return
    r, l = b.hand(0, -.26, -.18, .02), b.hand(1, -.02, -.50, .02)
    if base == "king":  # Emperor of Flame: dragon cannon under the arm
        r, l = b.hand(0, .0, -.14, -.24), b.hand(1, -.08, -.36, -.20)
        arms(k, b, r, l, False)
        with k.at((r + l) / 2 + Vector((.10, .10, .02)), rx=-6):
            k.lathe([(.10, -.44), (.14, -.38), (.12, .0), (.15, .30), (.13, .34)], A, (0, 0, 0), (90, 0, 0), 12)
            k.ring(.14, .04, (0, -.06, 0), M, (90, 0, 0), 12, h=.08)
            with k.at((0, -.30, 0), s=.78):
                dragon_head(k, 1, M, True, 34)
            flame(k, (0, -.80, -.12), .9)
        with b.on_chest(k):
            for i in range(5):
                a = math.pi * (i + .5) / 5
                k.tube([(math.cos(a) * .22, .26, .16 + math.sin(a) * .14), (math.cos(a) * .50, .34, .16 + math.sin(a) * .40), (math.cos(a) * .52, .30, .30 + math.sin(a) * .60)], [.07, .06, .004], G if i % 2 else "Fire", 7)
        return
    arms(k, b, r, l, robe, hints=((1, .3, .1), (-.3, .2, -.9)))  # Ember Archer
    bow(k, l + Vector((0, -.04, 0)), .98 * w, -4)
    with b.on_chest(k), k.at((.06, .24 * w, .02), 0, 24):
        k.lathe([(.08, -.30), (.10, -.26), (.11, .22), (.09, .23)], "Wood", seg=10)
        k.ring(.11, .03, (0, 0, .18), A, seg=10, h=.05)
        for i in range(4):
            a = math.tau * i / 4
            x, y = math.cos(a) * .05, math.sin(a) * .05
            k.cyl(.012, .012, .24, (x, y, .18), "Wood", seg=5)
            k.lathe([(.01, 0), (.04, .04), (.03, .10), (.004, .18)], G, (x, y, .40), seg=6)


@part_of("weapon")
def fighter(k, b, base, robe):
    w = b.w
    if base == "queen":  # Crimson Empress: two blades and a storm of silk
        r, l = b.hand(0, .26, -.26, .10), b.hand(1, .22, -.34, -.16)
        arms(k, b, r, l, True)
        sword(k, r, .98, 30, 30, 0, w)
        sword(k, l, .86, 58, -44, 0, w)
        for sx, up in ((1, .30), (-1, .10)):
            ribbon(k, [b.waist + Vector((sx * .14, .16, .04)), b.waist + Vector((sx * .50, .40, up)), b.waist + Vector((sx * .78, .26, up + .30)), b.waist + Vector((sx * .66, .06, up + .62))], .085, "Red")
        return
    r, l = b.hand(0, .18, -.34, .18), b.hand(1, .14, -.42, -.10)
    if base == "king":  # longer claws need shorter arms
        r, l = b.hand(0, .24, -.16, .20), b.hand(1, .24, -.20, -.08)
    if base == "bishop":  # Monk of the Fang: the glaive is one long tooth
        r, l = b.hand(0, .06, -.36, .06), b.hand(1, -.02, -.30, -.26)
        arms(k, b, r, l, False)
        d = (r - l).normalized()
        k.tube([l - d * .46, r + d * .30], [.035, .035], "Wood", 8)
        tip = r + d * .28
        with k.whole():
            k.ball(.09, tip, A, 1)
            k.tube([tip, tip + d * .30 + Vector((0, -.10, .10)), tip + d * .54 + Vector((0, -.12, .02)), tip + d * .70 + Vector((0, -.02, -.16))], [.075, .10, .07, .003], "Bone", 6)
            k.tube([tip, tip + d * .10 + Vector((0, .14, .10)), tip + d * .02 + Vector((0, .24, .26))], [.05, .04, .003], "Bone", 6)
        ribbon(k, [tip, tip + Vector((.10, .12, -.10)), tip + Vector((.04, .26, -.22)), tip + Vector((.14, .34, -.38))], .05, "Red")
        beads(k, b.neck + Vector((0, -.02, .02)), .24 * w, .16, 18, .032, "Wood", A)
        return
    arms(k, b, r, l, False, .10)
    talons(k, r, w, 1.0 if base == "pawn" else 1.30, 0, -14)
    talons(k, l, w, 1.0 if base == "pawn" else 1.30, 0, 8)
    if base == "king":  # Emperor of Claws: dragons coil down his arms
        for i, sx in SIDES:
            p, s = (r, l)[i], b.sh[i]
            mid = (p + s) / 2
            k.tube([s + Vector((sx * .02, .16, .10)), s + Vector((sx * .22, .02, .02)), mid + Vector((sx * .16, .14, -.08)), mid + Vector((sx * .20, -.12, .0)), p + Vector((sx * .16, .0, .06))], [.03, .06, .07, .065, .05], J, 8)
            with k.at(s + Vector((sx * .10, .02, .20)), rz=sx * -18, s=.62):
                dragon_head(k, 1, A)
    else:  # Claw Initiate: headband tails
        n = b.neck
        for sx in (1, -1):
            ribbon(k, [n + Vector((sx * .06, .20, .22)), n + Vector((sx * .12, .40, .28)), n + Vector((sx * .10, .54, .16)), n + Vector((sx * .18, .68, .20))], .045, "Red")


@part_of("weapon")
def tanker(k, b, base, robe):
    w = b.w
    if base == "bishop":  # Monk of the Scale: a temple bell for a shield
        r, l = b.hand(0, .10, -.36, -.18), b.hand(1, .02, -.34, -.24)
        arms(k, b, r, l, True)
        with k.whole(), k.at(l + Vector((-.06, -.14, -.36)), rx=-6):
            k.lathe([(.32, 0), (.30, .06), (.25, .26), (.23, .50), (.15, .62), (.03, .66)], A, seg=16)
            k.ring(.315, .04, (0, 0, .03), M, seg=16, h=.05)
            k.ring(.255, .03, (0, 0, .30), M, seg=16, h=.04)
            for i in range(8):
                a = math.tau * i / 8
                k.ball(.032, (math.cos(a) * .245, math.sin(a) * .245, .42), M, 1)
        top = staff(k, r, 1.30, .62)
        k.box((.13, .34, .13), top, "Wood", bevel=.03)
        beads(k, b.neck + Vector((0, -.02, .02)), .27 * w, .24, 24, .045, "Wood", J)
        return
    if base == "queen":  # Golden Empress: five golden scales float around her
        r, l = b.hand(0, .18, -.36, -.10), b.hand(1, .18, -.36, -.10)
        arms(k, b, r, l, True)
        for i in range(5):
            a = math.radians(-90 + (i - 2) * 46)
            c = Vector((math.cos(a) * .72, math.sin(a) * .66, b.waist.z - .06 + (.05 if i % 2 else 0)))
            with k.whole(), k.at(c, 0, 0, math.degrees(a) + 90):
                k.plate([(-.20, .26), (0, .36), (.20, .26), (.23, -.02), (0, -.42), (-.23, -.02)], .07, A, bevel=.025)
                k.plate([(-.13, .18), (0, .25), (.13, .18), (.15, -.02), (0, -.28), (-.15, -.02)], .11, "Team", bevel=.015)
                k.ball(.05, (0, -.06, .02), J, 1)
        with b.on_chest(k), k.at((0, .24 * w, .30)):
            for i in range(9):
                a = math.pi * i / 8
                k.cyl(.05, 0, .30 + .10 * math.sin(a), (math.cos(a) * .34, 0, math.sin(a) * .34), A, (0, 90 - math.degrees(a), 0), 5)
            k.ring(.34, .05, (0, 0, 0), A, (90, 0, 0), 18, 180, .05)
        return
    r, l = b.hand(0, .12, -.34, -.16), b.hand(1, -.04, -.44, -.20)
    arms(k, b, r, l, False, .10)
    scale_shield(k, l + Vector((-.04, -.12, .0)), .44 * w if base == "pawn" else .50 * w, -10)
    top = staff(k, r, 1.16, .52)
    with k.whole():  # jade mace
        k.ball(.15 * w, top, J, 1)
        for i in range(6):
            a = math.tau * i / 6
            k.cyl(.04, 0, .11, top + Vector((math.cos(a) * .13, math.sin(a) * .13, 0)) * w, A, (0, 90, math.degrees(a)), 5)
    if base == "king":  # Emperor of Scales: scales down his whole back
        for r_ in range(5):
            for c in range(5 - r_ % 2):
                x = (c - (4 - r_ % 2) / 2) * .21
                t = r_ / 4
                y = b.neck.y + .24 + .42 * (t ** 1.2) - .14 * x * x
                k.plate([(-.12, .10), (.12, .10), (.10, -.06), (0, -.17), (-.10, -.06)], .05, (A, J)[(r_ + c) % 2], (x * (1 + .3 * t), y, b.neck.z - .10 - .22 * r_), (-24, 0, 0), .012)


# --- Two squares long

@part_of("mount", True)
def drake(k, z, mat=M, slim=1.0, belly=A):
    """Wingless riding dragon, 3.3 long. Its back is at z + 1.04."""
    spine = [(0, .94, z + .82), (0, .50, z + .92), (0, .0, z + .88), (0, -.50, z + .92), (0, -.82, z + 1.18), (0, -.94, z + 1.52)]
    k.tube(spine, [q * slim for q in (.26, .34, .33, .36, .23, .17)], mat, 12)
    for i in range(6):  # belly plates
        t = i / 5
        y = .56 - t * 1.30
        k.box((.34 * slim, .24, .10), (0, y, z + (.60 if t < .8 else .74)), belly, (0 if t < .7 else 34, 0, 0), .03)
    with k.at((0, -.98, z + 1.58), rx=6, s=1.12):
        dragon_head(k, 1, mat)
    k.tube([(0, .88, z + .84), (.08, 1.30, z + .66), (.30, 1.58, z + .60), (.42, 1.66, z + .92), (.28, 1.60, z + 1.24)], [.25, .18, .12, .08, .04], mat, 10)
    for sx in (1, -1):
        for front, y in ((True, -.56), (False, .74)):
            hip = Vector((sx * .27, y, z + .84))
            foot = Vector((sx * .44, y + (-.16 if front else .04) - (.09 if (sx > 0) == front else -.07), z))
            j = ik(hip, foot + Vector((0, .06, .20)), .40, (sx * .5, 1 if front else -1, 0))
            k.ball(.19 * slim, hip, mat, 1)
            k.tube([hip, j], [.16 * slim, .11], mat, 9)
            k.tube([j, foot + Vector((0, .06, .20))], [.105, .075], mat, 9)
            k.tube([foot + Vector((0, .06, .20)), foot + Vector((0, -.04, .06))], [.075, .09], belly, 9)
            for t in (-1, 0, 1):
                k.cyl(.034, 0, .17, foot + Vector((t * .06, -.10, .05)), "Bone", (94, 0, t * 12), 5)
            k.cyl(.06, 0, .22, j, A, (-80 if front else 60, 0, 0), 5)
    for i in range(9):  # dorsal fins
        t = i / 8
        y = -.84 + t * 2.0
        if -.34 < y < .44:
            continue
        zz = z + (1.36 - (y + .84) * 1.1 if y < -.3 else 1.20 - (y - .4) * .28)
        k.cyl(.07, 0, .30, (0, y + .08, zz - .04), A, (-36, 0, 0), 5)
    return z + 1.10


def rider(k, z, role):
    b = Body(z - .36, .92, 1.0, lean={"supporter": 2, "archer": 10, "fighter": 16, "tanker": 7}[role], twist=POSE[role]["twist"] * .7)
    lift = Vector((0, .02, z + .10 - b.hip.z))
    for v in [b.hip, b.waist, b.chest, b.neck] + b.sh + b.hips:
        v += lift
    with k.kind("legs"):
        for i, sx in SIDES:
            foot = Vector((sx * .46, b.hip.y - .20, z - .52))
            j = ik(b.hips[i], foot, .34, (sx * .6, -1, .2))
            k.tube([b.hips[i], j], [.12, .10], "Team", 8)
            k.tube([j, foot], [.10, .08], M, 8)
            k.ball(.09, j, A, 1)
            k.box((.14, .27, .11), foot + Vector((0, -.05, -.03)), S, bevel=.03)
        k.box((.48, .70, .12), (0, b.hip.y + .04, z - .02), "Red", bevel=.05)
        k.box((.44, .10, .22), (0, b.hip.y + .36, z + .10), A, (-12, 0, 0), .04)
    skirt(k, z - .06, b.hip.z + .06, .34, .21, 7, "Team", M, .9, 1, .04, .02)
    cuirass(k, b)
    sode(k, b)
    with b.on_head(k):
        helm(k, "knight", role)
    return b


@part_of("weapon")
def knight(k, role):
    z = big_plinth(k, 1, 2)
    mat, slim = {"supporter": ("Paper", .86), "archer": (M, .92), "fighter": (M, 1.0), "tanker": (J, 1.10)}[role]
    b = rider(k, drake(k, z, mat, slim, A if role != "supporter" else J), role)
    if role == "supporter":  # Wind Rider: a cloud dragon with a mane of silk
        r, l = b.hand(0, .14, -.32, .0), b.hand(1, .04, -.40, -.18)
        top = staff(k, r, 1.40, .56)
        k.ring(.17, .04, top + Vector((0, 0, .15)), J, (90, 0, 0), 14)
        for i in range(3):
            ribbon(k, [top + Vector((0, .02, .06 + i * .10)), top + Vector((.08, .26, .12 + i * .10)), top + Vector((-.04, .52, .04 + i * .12)), top + Vector((.06, .78, .12 + i * .13))], .05, ("Team", J, "Paper")[i])
        for x, y, r_ in ((.44, -.90, .16), (.56, -.70, .12), (-.46, .30, .17), (-.60, .10, .12), (.50, .98, .15), (-.44, 1.24, .13), (.34, 1.14, .11)):
            k.ball(r_, (x, y, z + r_ * .75), "Paper", 1, (1.2, 1.2, .8))  # clouds underfoot
        for i in range(5):
            y = -.86 + i * .07
            for sx in (1, -1):
                ribbon(k, [(sx * .10, y, z + 1.56 - i * .13), (sx * .24, y + .20, z + 1.66 - i * .13), (sx * .30, y + .42, z + 1.50 - i * .12)], .05, J if i % 2 else "Team")
    elif role == "archer":  # Comet Lancer: the lance is a falling star
        r, l = b.hand(0, .12, -.36, .08), b.hand(1, .02, -.42, -.20)
        with k.at(r, rx=74, ry=3):
            k.cyl(.035, .045, 1.30, (0, 0, -.62), "Wood", seg=8)
            k.ball(.17, (0, 0, .86), G, 1, (1, 1, 1.3))
            for i in range(5):
                a = math.tau * i / 5
                c, q = math.cos(a), math.sin(a)
                k.tube([(c * .12, q * .12, .90), (c * .24, q * .24, .60), (c * .18, q * .18, .28), (c * .24, q * .24, .0)], [.07, .06, .04, .003], "Fire", 6)
            k.lathe([(.09, .98), (.06, 1.10), (.004, 1.44)], "Steel", seg=8)
        flame(k, (.28, 1.58, z + 1.20), 1.0)
        for sx in (1, -1):
            flame(k, (sx * .46, .80, z + .18), .7, 2)
        with b.on_chest(k), k.at((0, .24, .10)):  # star chart on the back
            k.ring(.26, .04, (0, 0, 0), A, (90, 0, 0), 14)
            for i in range(5):
                a = math.tau * i / 5 + math.pi / 2
                k.cyl(.04, 0, .24, (0, 0, 0), G, (0, 90 - math.degrees(a), 0), 4)
    elif role == "fighter":  # Drake Rider: glaive and a roaring mount
        r, l = b.hand(0, .18, -.24, .12), b.hand(1, .02, -.40, -.18)
        with k.whole(), k.at(r, rx=34, ry=22):
            k.cyl(.035, .035, 1.30, (0, 0, -.62), "Wood", seg=8)
            k.ring(.06, .04, (0, 0, .64), A, seg=8, h=.07)
            k.plate([(-.05, .68), (.06, .68), (.16, .96), (.12, 1.26), (-.04, 1.48), (-.02, 1.14), (-.08, .92)], .04, "Steel", r=(0, 0, 90))
            ribbon(k, [(0, 0, .66), (.10, .10, .52), (.02, .22, .42), (.10, .32, .28)], .05, "Red")
        flame(k, (0, -1.72, z + 1.36), .9)
        for sx in (1, -1):
            k.box((.09, .56, .38), (sx * .38, .62, z + .98), "Team", (0, sx * -14, 0), .04)
            k.box((.10, .58, .06), (sx * .42, .62, z + .80), A, (0, sx * -14, 0), .02)
    else:  # Jade Charger: carved from one block
        r, l = b.hand(0, .12, -.34, -.10), b.hand(1, .02, -.38, -.20)
        top = staff(k, r, 1.10, .46)
        k.ball(.17, top, J, 1)
        k.ring(.17, .05, top, A, seg=12, h=.05)
        scale_shield(k, l + Vector((-.12, -.10, -.04)), .42, -22, 0, A)
        for sx in (1, -1):
            for r_ in range(3):
                for c in range(5):
                    y = -.62 + c * .32 + (r_ % 2) * .16
                    k.plate([(-.17, .13), (.17, .13), (.14, -.08), (0, -.22), (-.14, -.08)], .06, "Team" if (r_ + c) % 2 else A, (sx * (.42 + r_ * .025), y, z + 1.10 - r_ * .20), (0, 0, 90), .015)
    arms(k, b, r, l, False)


# --- Towers

def stone_lantern(k, z, x, y, s=1.0):
    with k.at((x, y, z), s=s):
        k.box((.44, .44, .14), (0, 0, .07), "Stone", bevel=.04)
        k.lathe([(.14, .14), (.09, .24), (.09, .54), (.15, .64)], "Stone", seg=10)
        k.box((.38, .38, .07), (0, 0, .66), "Stone", bevel=.02)
        k.box((.24, .24, .24), (0, 0, .81), G, bevel=.02)
        for sx in (1, -1):
            for sy in (1, -1):
                k.box((.05, .05, .26), (sx * .13, sy * .13, .81), "Stone", bevel=.01)
        roof(k, .94, .28, .20, "Stone", "Stone")


def storey(k, z, half, h, windows=True, wall="Team"):
    """One floor of a temple: walls, red pillars, lit windows."""
    k.box((half * 2, half * 2, h), (0, 0, z + h / 2), wall, bevel=.03)
    for r in range(4):
        with k.at(rz=90 * r):
            for q in (-1, -.36, .36, 1) if half > .5 else (-1, 1):
                k.cyl(.055 if half > .4 else .04, .055 if half > .4 else .04, h, (q * half, -half - .02, z), M, seg=8)
            if windows:
                k.box((half * .56, .05, h * .50), (0, -half - .01, z + h * .52), G, bevel=.01)
                for q in (-1, 0, 1):
                    k.box((.03, .07, h * .54), (q * half * .22, -half - .015, z + h * .52), S, bevel=0)
            k.box((half * 2.1, .06, .06), (0, -half - .04, z + h - .05), A, bevel=.01)


@part_of("torso")
def temple(k):
    """Temple Keeper: a shrine whose bell heals whoever hears it."""
    z = big_plinth(k, 2, 2)
    k.box((2.50, 2.50, .22), (0, .06, z + .11), "Stone", bevel=.05)
    k.box((2.20, 2.20, .16), (0, .06, z + .30), "Stone", bevel=.04)
    for i in range(3):
        k.box((.90, .22, .12), (0, -1.62 + i * .18, z + .06 + i * .10), "Stone", bevel=.02)
    with k.at((0, .06, 0)):
        for sx in (1, -1):  # open ground floor on eight pillars
            for y in (-.84, -.28, .28, .84):
                k.cyl(.10, .09, .92, (sx * .84, y, z + .38), M, seg=10)
                k.ring(.11, .03, (sx * .84, y, z + .44), A, seg=10, h=.05)
        k.box((1.94, 1.94, .12), (0, 0, z + 1.32), A, bevel=.02)
        with k.whole():  # the bell
            k.lathe([(.44, 0), (.41, .08), (.33, .34), (.30, .62), (.20, .74), (.04, .78)], A, (0, -.10, z + .46), seg=18)
            k.ring(.43, .05, (0, -.10, z + .50), J, seg=18, h=.06)
            k.ring(.335, .04, (0, -.10, z + .82), J, seg=18, h=.05)
        k.ball(.14, (0, -.10, z + .46), G, 1)
        roof(k, z + 1.40, 1.26, .44)
        storey(k, z + 1.80, .52, .48)
        roof(k, z + 2.30, .84, .34)
        with k.at((0, 0, z + 2.68)):
            crest(k, "rook", "Team", 1.35)
    stone_lantern(k, z, 1.46, -1.42, .92)
    stone_lantern(k, z, -1.46, -1.42, .92)
    for sx in (1, -1):  # jade dragons on the back corners
        k.tube([(sx * 1.10, 1.56, z + .10), (sx * 1.52, 1.40, z + .24), (sx * 1.56, .94, z + .52), (sx * 1.40, 1.30, z + .94), (sx * 1.46, 1.02, z + 1.34)], [.03, .13, .17, .16, .12], J, 10)
        with k.at((sx * 1.46, .94, z + 1.42), rz=sx * 12, s=.86):
            dragon_head(k, 1, J)
    for sx in (1, -1):
        for y in (-1.1, 0, 1.1):
            lantern(k, (sx * 1.22, .06 + y, z + 1.20), .95, "Red" if y else G)


@part_of("torso")
def flame_pagoda(k):
    """Flame Pagoda: four slim storeys around one fire."""
    z = plinth(k, .78)
    k.box((1.08, 1.08, .14), (0, 0, z + .07), "Stone", bevel=.04)
    zz = z + .14
    for i in range(4):
        half, h = .36 - i * .055, .36 - i * .025
        storey(k, zz, half, h)
        roof(k, zz + h, half * 1.62, .17)
        zz += h + .15
    for sx in (1, -1):
        for sy in (1, -1):
            flame(k, (sx * .50, sy * .50, z + .12), .62, 2)
    with k.at((0, 0, zz + .02)):
        crest(k, "rook", "Team", .84)
        flame(k, (0, 0, .12), 1.45, 4)
    with k.at((0, -.44, z + .92), rx=-8, s=.62):
        dragon_head(k, 1, A)


@part_of("torso")
def breaker(k):
    """Drake Breaker: a stone golem two squares wide with the drakes it broke on its fists."""
    z = big_plinth(k, 2, 1)
    for sx in (1, -1):
        k.box((.50, .64, .22), (sx * .52, -.04, z + .11), A, bevel=.06)
        k.tube([(sx * .52, 0, z + .16), (sx * .54, -.06, z + .52), (sx * .36, .04, z + .86)], [.21, .23, .25], "Stone", 10)
        k.box((.36, .16, .30), (sx * .54, -.24, z + .50), "Team", (-6, 0, 0), .05)
    k.box((1.00, .62, .30), (0, .04, z + .92), S, bevel=.08)
    k.box((1.36, .78, .84), (0, .04, z + 1.42), "Team", taper=(1.16, 1.06), bevel=.14)
    for i in range(3):
        k.box((1.06 + i * .10, .12, .16), (0, -.38, z + 1.18 + i * .20), M if i % 2 == 0 else "Stone", bevel=.04)
    k.cyl(.20, .20, .10, (0, -.40, z + 1.44), A, (90, 0, 0), 14)
    k.ball(.13, (0, -.50, z + 1.44), G, 1, (1, .6, 1))
    with k.at((0, .02, z + 1.86)):  # gatehouse for a head
        storey(k, 0, .27, .34, False)
        for sx in (1, -1):
            k.box((.15, .05, .08), (sx * .13, -.30, .20), G, (0, sx * -16, 0), .01)
        k.box((.34, .08, .07), (0, -.30, .07), S, bevel=.02)
        roof(k, .34, .50, .24)
        with k.at((0, 0, .60)):
            crest(k, "rook", "Team", .92)
    for sx in (1, -1):
        sh, el, fist = Vector((sx * .92, .04, z + 1.66)), Vector((sx * 1.40, .16, z + 1.22)), Vector((sx * 1.34, -.34, z + .80))
        k.ball(.34, sh, "Stone", 1)
        for r in range(3):
            with k.at((sh.x + sx * r * .10, sh.y, sh.z + .24 - r * .14), 0, sx * (16 + r * 18)):
                k.box((.62, .74, .08), (0, 0, 0), M if r % 2 == 0 else "Team", bevel=.03)
                k.box((.06, .76, .10), (sx * .29, 0, 0), A, bevel=.02)
        k.tube([sh, el], [.22, .19], "Stone", 10)
        k.tube([el, fist], [.21, .25], "Stone", 10)
        k.ring(.25, .07, (el + fist) / 2, A, (50, 0, 0), 12, h=.10)
        with k.at(fist + Vector((0, -.04, 0)), rx=14, rz=sx * 6, s=1.05):
            dragon_head(k, 1, M)


@part_of("torso")
def mountain(k):
    """Mountain Guardian: a dragon turtle that carries its own mountain."""
    z = big_plinth(k, 2, 2)
    for sx in (1, -1):
        for y in (-.92, 1.02):
            k.tube([(sx * .84, y * .8, z + .74), (sx * 1.30, y * 1.05, z + .62), (sx * 1.36, y * 1.16, z + .10)], [.34, .30, .27], J, 11)
            k.lathe([(.32, 0), (.30, .12), (.24, .20)], A, (sx * 1.36, y * 1.16, z), seg=12)
            for t in (-1, 0, 1):
                k.cyl(.07, 0, .24, (sx * 1.36 + t * .16, y * 1.16 - .26, z + .08), "Bone", (96, 0, t * 10), 5)
    k.lathe([(.90, z + .42), (1.30, z + .60), (1.38, z + .80), (1.20, z + 1.10), (.80, z + 1.36), (.40, z + 1.46)], S, (0, .06, 0), seg=16)
    k.lathe([(1.36, z + .62), (1.48, z + .74), (1.42, z + .86)], A, (0, .06, 0), seg=16)
    with k.at((0, .06, 0)):
        scales(k, 3, 11, lambda t: (1.30 - .52 * t, z + 1.00 + .40 * t), ("Team", M, J), .56, -46)
    # Mountain with a fort on its peak
    for x, y, r, h in ((.0, .14, .62, 1.10), (.48, .40, .40, .72), (-.46, .36, .42, .80), (.30, -.28, .34, .56), (-.34, -.24, .34, .50)):
        k.lathe([(r, 0), (r * .74, h * .34), (r * .52, h * .52), (r * .26, h * .84), (r * .16, h)], "Stone", (x, y, z + 1.24), seg=7)
        if h > .7:
            k.lathe([(r * .36, h * .76), (r * .22, h * .92), (r * .10, h * 1.03)], "Paper", (x, y, z + 1.24), seg=7)
    with k.at((0, .14, z + 2.24)):
        storey(k, 0, .27, .26)
        roof(k, .26, .46, .20)
        with k.at((0, 0, .48)):
            crest(k, "rook", "Team", 1.0)
    for x, y in ((.62, -.02), (-.64, .0), (.10, -.52)):  # pines
        k.lathe([(.13, 0), (.02, .26)], J, (x, y, z + 1.50), seg=7)
    k.tube([(0, -.90, z + .84), (0, -1.24, z + 1.00), (0, -1.38, z + 1.34)], [.38, .31, .25], J, 12)
    with k.at((0, -1.30, z + 1.46), rx=10, s=1.10):
        dragon_head(k, 1, J)
    k.tube([(0, 1.36, z + .72), (.10, 1.66, z + .50), (.40, 1.78, z + .36)], [.24, .14, .02], J, 9)


# --- The two-square empress

@part_of("weapon")
def phoenix(k):
    """Phoenix Empress: wings of fire two squares wide."""
    z = big_plinth(k, 2, 1)
    b = warrior(k, z, "queen", "archer", twist=0)
    r, l = b.hand(0, -.26, -.18, .02), b.hand(1, -.02, -.50, .02)
    arms(k, b, r, l, True, hints=((1, .3, .1), (-.3, .2, -.9)))
    bow(k, l + Vector((0, -.04, 0)), 1.05, -4)
    for sx in (1, -1):
        root = b.chest + Vector((sx * .10, .24, .12))
        pinion(k, sx, root, root + Vector((sx * .92, .16, .62)))
    with k.kind("cloth"):
        for i in range(5):  # tail feathers
            x = (i - 2) * .20
            k.tube([(x * .4, .26, z + .70), (x * .8, .52, z + .52), (x * 1.3, .70, z + .18)], [.05, .05, .02], ("Fire", "Team")[i % 2], 7)
            k.ball(.075, (x * 1.32, .71, z + .16), G, 1)
            k.ball(.035, (x * 1.32, .64, z + .18), J, 1)
    for sx in (1, -1):
        flame(k, (sx * 1.34, -.30, z), .95)
        flame(k, (sx * .98, -.52, z), .65, 2)


def pinion(k, sx, root, wrist):
    """Wing of feathers between the shoulder and the wrist."""
    with k.kind("wing", root, True):
        k.tube([root, root + Vector((sx * .44, .12, .50)), wrist, wrist + Vector((sx * .42, .02, .06))], [.09, .085, .065, .02], A, 9)
        for i in range(9):  # flight feathers
            t = i / 8
            p = root.lerp(wrist, .18 + t * .82) + Vector((sx * .10 * t, .02 + .006 * i, .10 * math.sin(t * 3)))
            ln = .52 + .46 * t
            fan = 100 + 62 * (1 - t)
            with k.at(p, 0, sx * fan):
                k.plate([(-.06, 0), (.06, 0), (.085, ln * .6), (0, ln), (-.085, ln * .6)], .025, ("Team", G, "Fire")[i % 3], bevel=.008)
        for i in range(6):  # coverts
            t = i / 5
            p = root.lerp(wrist, .12 + t * .80) + Vector((0, -.03, .06))
            with k.at(p, 0, sx * (112 + 40 * (1 - t))):
                k.plate([(-.06, 0), (.06, 0), (.07, .22), (0, .34), (-.07, .22)], .03, M, bevel=.01)


SPECIAL = {("rook", "supporter"): temple, ("rook", "archer"): flame_pagoda, ("rook", "fighter"): breaker, ("rook", "tanker"): mountain, ("queen", "archer"): phoenix}


def hero(k, base, role):
    if (base, role) in SPECIAL:
        SPECIAL[base, role](k)
    elif base == "knight":
        knight(k, role)
    else:
        foot_hero(k, base, role)


ALL = make_all(hero)
