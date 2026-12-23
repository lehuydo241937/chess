"""Iron Sovereignty: riveted power armour, engines, guns and tracked fortresses."""
import kit
from hero import *

kit.THEME = "iron"
M, A, G, D, S, T = "IronMain", "IronAccent", "IronGlow", "Dark", "IronDeep", "Steel"


# --- Parts of the soldier

@part_of("head", True)
def helmet(k, base, role="", plume=True):
    """Built at the origin of the head, about .34 high."""
    with k.whole():
        k.lathe([(.12, -.02), (.17, .04), (.185, .16), (.165, .26), (.09, .33), (.02, .345)], M, seg=10)
        k.box((.30, .14, .05), (0, -.12, .235), S, (10, 0, 0), .015)
        k.box((.24, .09, .055), (0, -.145, .185), G, bevel=.01)
        k.box((.15, .13, .11), (0, -.13, .07), S, bevel=.03)
        for sx in (1, -1):
            k.cyl(.040, .040, .07, (sx * .09, -.17, .055), D, (75, 0, sx * -28), 8)
            k.cyl(.055, .055, .04, (sx * .165, 0, .16), A, (0, 90 * sx, 0), 8)
    if role == "archer":  # rangefinder over one eye
        k.cyl(.045, .055, .16, (.10, -.13, .19), D, (90, 0, 0), 8)
        k.cyl(.038, .038, .02, (.10, -.285, .19), A, (90, 0, 0), 8)
    with k.at((0, 0, .32)):
        crest(k, base, "Team", .92)


@part_of("torso")
def torso(k, b):
    w, h = b.w, b.h
    with k.kind("legs", join=True):  # belt
        k.box((.36 * w, .28 * w, .15 * h), b.hip, S, bevel=.04)
        k.box((.42 * w, .33 * w, .05), b.hip + Vector((0, 0, .07 * h)), A, bevel=.015)
        for x in (-.13, 0, .13):
            k.box((.09 * w, .07, .09), b.hip + Vector((x * w, -.18 * w, .035 * h)), "Leather", bevel=.02)
    with k.kind("body"):
        k.tube([b.waist - b.up * .02, b.waist + b.up * .12 * h], [.155 * w, .175 * w], D, 8)
    with b.on_chest(k):
        with k.kind("torso", join=True):  # breastplate
            k.box((.50 * w, .36 * w, .34 * h), (0, 0, .02 * h), "Team", taper=(1.16, 1.06), bevel=.08)
            k.box((.40 * w, .10, .20 * h), (0, -.185 * w, .05 * h), M, bevel=.04)
            k.cyl(.085 * w, .085 * w, .05, (0, -.225 * w, .05 * h), S, (90, 0, 0), 10)
            k.cyl(.060 * w, .060 * w, .06, (0, -.235 * w, .05 * h), G, (90, 0, 0), 10)
        with k.kind("torso", join=True):  # backplate with the collar
            k.box((.38 * w, .12, .28 * h), (0, .20 * w, .03 * h), S, bevel=.04)
            k.ring(.155 * w, .07, (0, -.01, .20 * h), M, seg=10, h=.10)


@part_of("shoulder")
def pauldrons(k, b, s=1.0, mat=M, stripe="Team"):
    w = b.w * s
    for i, sx in SIDES:
        p = b.sh[i]
        with k.whole(), k.at((p.x + sx * .05 * w, p.y, p.z + .01), 0, sx * 12, b.twist):
            k.lathe([(.205 * w, -.07 * w), (.215 * w, 0), (.17 * w, .11 * w), (.07 * w, .165 * w), (.01, .175 * w)], mat, seg=10)
            k.ring(.205 * w, .035, (0, 0, -.06 * w), A, seg=10, h=.05)
            k.box((.08 * w, .36 * w, .03), (sx * .05 * w, 0, .145 * w), stripe, (0, sx * 22, 0), .01)


def soldier(k, z, base, role, legs=True, **more):
    """Armour, legs and head, ready for weapons."""
    b = pose(z, base, role, **more)
    if legs:
        stride(k, b, D, M, S, "Team")
        with k.kind("legs"):
            for i, sx in SIDES:  # thigh plates
                k.box((.17 * b.w, .06, .20 * b.h), b.hips[i] + Vector((sx * .03, -.15 * b.w, -.10 * b.h)), "Team", (-12, 0, sx * 6), .02)
    torso(k, b)
    pauldrons(k, b, 1.18 if role == "tanker" else 1.0)
    with b.on_head(k):
        helmet(k, base, role)
    return b


# --- Equipment

@part_of("weapon", True)
def rifle(k, p, ln, s=1.0, rx=0, rz=0):
    """Gun pointing forward from p."""
    with k.whole(), k.at(p, rx, 0, rz, s):
        k.box((.10, .46, .15), (0, .04, 0), S, bevel=.03)
        k.box((.08, .24, .16), (0, .32, -.05), "Leather", (-14, 0, 0), .03)
        k.cyl(.045, .045, ln, (0, -.18, .03), T, (90, 0, 0), 8)
        k.cyl(.070, .070, .14, (0, -.18 - ln, .03), A, (90, 0, 0), 8)
        k.box((.05, .22, .05), (0, -.02, .10), G, bevel=.01)
        k.cyl(.035, .035, .22, (0, .06, .16), D, (90, 0, 0), 8)
        k.box((.06, .10, .20), (0, -.06, -.14), D, (12, 0, 0), .02)


def cross(k, loc, s, r=(0, 0, 0)):
    with k.whole():
        k.box((s, .05, s * .34), loc, "Red", r, 0)
        k.box((s * .34, .05, s), loc, "Red", r, 0)


@part_of("weapon", True)
def tower_shield(k, loc, w, h, r=(0, 0, 0)):
    with k.whole(), k.at(loc, *r):
        k.plate([(-w, -h), (w, -h), (w * 1.08, h * .72), (w * .6, h), (-w * .6, h), (-w * 1.08, h * .72)], .12, M, bevel=.035)
        k.plate([(-w * .74, -h * .80), (w * .74, -h * .80), (w * .80, h * .62), (w * .44, h * .82), (-w * .44, h * .82), (-w * .80, h * .62)], .17, "Team", bevel=.02)
        k.box((w * 1.5, .20, h * .11), (0, 0, h * .30), A, bevel=.01)
        k.box((w * .8, .22, h * .10), (0, 0, h * .30), G, bevel=.01)
        for x in (-.86, .86):
            for y in (-.7, 0, .5):
                k.cyl(.035, .03, .03, (x * w, -.06, y * h), T, (90, 0, 0), 6)


@part_of("weapon", True)
def chainsword(k, p, ln, rx=0, ry=0, rz=0, s=1.0):
    with k.whole(), k.at(p, rx, ry, rz, s):
        k.box((.09, .10, .24), (0, 0, -.02), "Leather", bevel=.02)
        k.box((.13, .30, .10), (0, 0, .14), A, bevel=.03)
        k.box((.08, .20, ln), (0, 0, .18 + ln / 2), T, bevel=.025)
        k.box((.10, .08, ln * .82), (0, 0, .18 + ln / 2), S, bevel=.01)
        n = max(4, round(ln / .13))
        for i in range(n):
            for sy in (1, -1):
                k.cyl(.045, 0, .08, (0, sy * .09, .24 + i * ln * .92 / n), G, (-90 * sy, 0, 0), 4)


@part_of("weapon", True)
def hammer(k, p, ln, rx=0, ry=0, s=1.0):
    with k.whole(), k.at(p, rx, ry, 0, s):
        k.cyl(.035, .035, ln, (0, 0, -.25), "Leather", seg=8)
        k.box((.24, .44, .26), (0, 0, ln - .24), S, bevel=.05)
        for sy in (1, -1):
            k.box((.27, .10, .29), (0, sy * .22, ln - .24), A, bevel=.03)
        k.box((.25, .12, .08), (0, 0, ln - .24), G, bevel=.01)


@part_of("gear", True)
def engine(k, b, s=1.0, pipes=2):
    """Back-mounted engine with exhausts."""
    with b.on_chest(k), k.at((0, .32 * b.w, .02), s=s * b.w):
        k.box((.44, .24, .40), (0, 0, 0), S, bevel=.05)
        k.box((.30, .06, .22), (0, .13, -.02), D, bevel=.01)
        for i in range(3):
            k.box((.32, .05, .03), (0, .155, -.09 + i * .07), M, bevel=0)
        for sx in (1, -1)[:pipes]:
            with k.whole():
                k.tube([(sx * .15, .04, .14), (sx * .19, .10, .34), (sx * .20, .20, .52)], [.065, .06, .075], T, 8)
                k.cyl(.055, .055, .03, (sx * .20, .205, .525), G, (-25, 0, 0), 8)


@part_of("gear", True)
def medic_pack(k, b, s=1.0):
    with b.on_chest(k), k.at((0, .36 * b.w, .04), s=s * b.w):
        k.box((.56, .30, .50), (0, 0, 0), "Paper", bevel=.05)
        k.box((.58, .32, .06), (0, 0, .12), A, bevel=.02)
        cross(k, (0, .165, -.04), .26)
        k.cyl(.09, .09, .54, (-.27, 0, .31), "Team", (0, 90, 0), 8)


@part_of("weapon", True)
def flag(k, p, tall):
    x, y, z = p
    k.cyl(.028, .028, tall, (x, y, z), D, seg=8)
    k.ball(.05, (x, y, z + tall), "Gold", 1)
    top = z + tall - .04
    k.drape([[(x + .02 + j * .14, y + .05 * math.sin(j * 1.5), top - r * .19 - j * .015) for j in range(5)] for r in range(3)], "Paper", .03)
    cross(k, (x + .30, y - .0, top - .22), .24)


@part_of("legs")
def coat(k, b, mat="Team", edge=A):
    """A scholar's long coat, open at the front."""
    z0, z1 = b.z + .10, b.hip.z + .07 * b.h
    skirt(k, z0, z1, .44 * b.w, .22 * b.w, 10, mat, None, 1.02, 1, .045, -.01)
    skirt(k, z0 - .015, z0 + .07, .46 * b.w, .435 * b.w, 10, edge, None, 1.02, 1, .05)


@part_of("legs")
def gown(k, b, dome=False):
    """The queens' armoured gown."""
    z, w = b.z, b.w
    top = b.hip.z + .06 * b.h
    k.lathe([(.44 * w, z + .02), (.38 * w, z + .30 * b.h), (.20 * w, top)], S, seg=10)
    skirt(k, z + .03, z + .32 * b.h, .54 * w, .42 * w, 8, "Team", M, .90, 0, .05, .02)
    skirt(k, z + .28 * b.h, top, .43 * w, .23 * w, 8, M, "Team", .92, 0, .05, .02)
    for i in range(8):
        a = math.tau * i / 8
        k.ball(.035, (math.cos(a) * .56 * w, math.sin(a) * .56 * w, z + .08), A if not dome else G, 1)


# --- One square

def foot_hero(k, base, role):
    z = plinth(k, {"pawn": .64, "bishop": .68, "queen": .74, "king": .78}[base])
    b = soldier(k, z, base, role, base != "queen", **({"step": .03, "crouch": .0, "lean": 6 if role == "fighter" else 3} if base == "queen" else {}))
    w = b.w
    if base == "queen":
        gown(k, b, role == "tanker")
    if base == "bishop":
        coat(k, b)
        for i in range(3):  # rolled plans on the belt
            k.cyl(.045, .045, .34, b.hip + Vector((-.24 * w, .05 + i * .10, -.16 + (i % 2) * .05)), "Paper", (8, 10, 0), 8)
    if base == "king":
        cape(k, b, "Team", trim_mat="Gold", low=.03)
        for i, sx in SIDES:
            p = b.sh[i]
            k.ring(.20 * w, .05, p + Vector((sx * .06, 0, .03)), "Gold", (0, sx * 12, 0), 10, h=.05)
    {"supporter": supporter, "archer": archer, "fighter": fighter, "tanker": tanker}[role](k, b, base)


@part_of("weapon")
def supporter(k, b, base):
    w = b.w
    r, l = b.hand(0, .14, -.34, -.22), b.hand(1, .06, -.40, -.26)
    reach(k, b, 0, r, D, M)
    reach(k, b, 1, l, D, M)
    if base == "bishop":  # Scholar of Medicine: a syringe as long as a spear
        with k.at(r, rx=0):
            k.cyl(.03, .03, .55, (0, 0, -.62), T, seg=8)
            k.cyl(.095, .095, .56, (0, 0, -.10), "Glass", seg=10)
            k.cyl(.07, .07, .36, (0, 0, -.06), G, seg=10)
            k.ring(.10, .04, (0, 0, .46), A, seg=10, h=.06)
            k.ring(.10, .04, (0, 0, -.10), A, seg=10, h=.06)
            k.cyl(.02, .004, .34, (0, 0, .48), T, seg=6)
        medic_pack(k, b, .85)
    elif base == "queen":  # Quartermaster General: a loading crane and crates
        with b.on_chest(k), k.at((0, .34 * w, 0)):
            k.box((.62, .30, .30), (0, .02, -.14), "Wood", bevel=.03)
            k.box((.34, .28, .24), (-.13, .02, .14), "Paper", bevel=.03)
            cross(k, (-.13, .17, .14), .15)
            k.box((.22, .26, .20), (.18, .02, .12), "Wood", bevel=.03)
            k.tube([(.10, .05, .20), (.14, .10, .72), (.16, -.10, .98), (.20, -.46, 1.00)], [.05, .05, .045, .035], A, 8)
        tip = b.chest + Vector((.24, -.10, 1.02 * w))
        k.tube([tip, tip - Vector((0, 0, .26))], .012, D, 5)
        k.box((.17, .17, .15), tip - Vector((0, 0, .33)), "Wood", bevel=.02)
        k.box((.26, .03, .32), l + Vector((.04, -.06, .06)), "Paper", (-24, 0, 0), .01)
    elif base == "king":  # Logistics Sovereign: a clockwork halo
        with b.on_chest(k):
            k.gear(.44 * w, .07, (0, .34 * w, .36), "Gold", teeth=12)
            k.ring(.26 * w, .05, (0, .30 * w, .36), G, (90, 0, 0), 12)
        flag(k, r - Vector((0, 0, .70)), 1.70)
        k.box((.24, .20, .20), l + Vector((0, -.05, .10)), "Paper", bevel=.03)
        cross(k, l + Vector((0, -.16, .10)), .14)
    else:
        medic_pack(k, b)
        flag(k, r - Vector((0, 0, .60)), 1.50)


@part_of("weapon")
def archer(k, b, base):
    w = b.w
    r, l = b.hand(0, -.16, -.36, -.13), b.hand(1, -.24, -.60, -.12)
    if base == "queen":  # Sky Marshal: jet wings and two pistols
        r, l = b.hand(0, .04, -.48, -.10), b.hand(1, .04, -.48, -.02)
        for i, p in ((0, r), (1, l)):
            reach(k, b, i, p, D, M)
            rifle(k, p + Vector((0, -.10, .06)), .22, .85)
        with b.on_chest(k):
            for sx in (1, -1):
                k.lathe([(.07, -.22), (.12, -.14), (.12, .14), (.05, .26)], S, (sx * .17 * w, .32 * w, .04), seg=10)
                k.cyl(.09, .12, .08, (sx * .17 * w, .32 * w, -.27), G, seg=10)
                for j in range(3):
                    t = j * .16
                    k.plate([(0, 0), (.62 - t, .34 - t * .9), (.70 - t, .20 - t), (.05, -.16)] if sx > 0 else [(0, 0), (-.62 + t, .34 - t * .9), (-.70 + t, .20 - t), (-.05, -.16)], .05, "Team" if j != 1 else M, (sx * .20 * w, (.30 + j * .06) * w, .10 - j * .08), (0, 0, sx * 18), .012)
        return
    reach(k, b, 0, r, D, M, hint=(.8, .5, -.5))
    reach(k, b, 1, l, D, M, hint=(-.5, .2, -.9))
    rifle(k, (r + l) / 2 + Vector((.02, -.04, .05)), {"pawn": .46, "bishop": .44, "king": .40}[base], 1.05, -3, -4)
    if base == "bishop":  # Scholar of Ballistics: a survey cannon on the shoulder
        with b.on_chest(k), k.at((.26 * w, .04, .34), rx=-6):
            k.cyl(.10, .12, .16, (0, .04, -.14), S, seg=8)
            k.cyl(.10, .085, .52, (0, .24, .04), T, (90, 0, 0), 10)
            k.cyl(.125, .125, .10, (0, -.24, .04), A, (90, 0, 0), 10)
            k.cyl(.085, .085, .02, (0, -.335, .04), G, (90, 0, 0), 10)
    elif base == "king":  # Artillery Sovereign: two mortars
        with b.on_chest(k):
            for sx in (1, -1):
                k.cyl(.13, .13, .16, (sx * .24 * w, .32 * w, -.06), S, (-18, 0, 0), 10)
                k.cyl(.105, .125, .74, (sx * .24 * w, .33 * w, .04), T, (14, sx * 6, 0), 10)
                k.ring(.12, .05, (sx * .31 * w, .33 * w - .17, .74), "Gold", (14, sx * 6, 0), 10, h=.08)
                k.cyl(.085, .085, .02, (sx * .315 * w, .33 * w - .18, .765), G, (14, sx * 6, 0), 10)
    else:
        engine(k, b, .85, 1)
        with b.on_chest(k):  # spare shells
            for i in range(4):
                k.cyl(.035, .015, .16, (-.20 + i * .09, .36 * w, .14), A, (0, 0, 0), 8)


@part_of("weapon")
def fighter(k, b, base):
    w = b.w
    r, l = b.hand(0, .16, -.26, .22), b.hand(1, .12, -.44, -.12)
    if base == "queen":  # War Marshal: two blades
        r, l = b.hand(0, .24, -.24, .12), b.hand(1, .24, -.24, .12)
        for i, sx in SIDES:
            p = (r, l)[i]
            reach(k, b, i, p, M, M, .10, (sx, .3, -.6), S)
            chainsword(k, p, .78, 24, sx * 34, 0, .95)
        cape(k, b, A, low=.10, flare=.46)
        return
    reach(k, b, 0, r, M, M, .10, (.9, .5, -.3), S)
    reach(k, b, 1, l, M, M, .10, None, S)
    if base == "bishop":  # Scholar of Warfare: sabre and battle orders
        with k.whole(), k.at(r, rx=26, ry=16):
            k.box((.07, .07, .22), (0, 0, 0), "Leather", bevel=.02)
            k.ring(.10, .03, (0, -.05, .02), "Gold", (0, 90, 0), 10)
            k.plate([(-.05, .10), (.05, .10), (.06, .60), (.01, .98), (-.02, 1.06), (-.05, .60)], .035, T, r=(0, 0, 90))
        with b.on_chest(k):
            for sx in (1, -1):
                k.cyl(.022, .022, 1.05, (sx * .20 * w, .28 * w, -.10), D, (0, sx * 10, 0), 6)
            k.drape([[(x * .34 * w, .29 * w + .02 * math.cos(x * 4), .98 - r2 * .20) for x in (-1, -.33, .33, 1)] for r2 in range(4)], "Paper", .03)
            k.box((.26 * w, .03, .05), (0, .275 * w, .80), A, bevel=0)
            k.box((.18 * w, .03, .05), (0, .275 * w, .66), A, bevel=0)
    elif base == "king":  # Conquering Sovereign: a hammer that levels gates
        hammer(k, r, 1.30, 34, 18, 1.15)
    else:
        chainsword(k, r, .74, 32, 16)
        with b.on_chest(k):  # stim canisters
            for sx in (1, -1):
                k.cyl(.05, .05, .20, (sx * .17 * w, -.21 * w, -.13), G, seg=8)
                k.cyl(.055, .055, .04, (sx * .17 * w, -.21 * w, -.14), T, seg=8)
    engine(k, b, 1.05 if base != "king" else .9)


@part_of("weapon")
def tanker(k, b, base):
    w = b.w
    r, l = b.hand(0, .10, -.34, -.18), b.hand(1, -.06, -.42, -.24)
    if base == "queen":  # Iron Matron: a gate of two shields
        for i, sx in SIDES:
            p = b.hand(i, .02, -.40, -.26)
            reach(k, b, i, p, M, M, .10, None, S)
            tower_shield(k, p + Vector((sx * .04, -.12, -.10)), .24 * w, .60 * w, (0, 0, sx * 16))
        for i in range(5):  # view ports in the gown
            a = math.tau * (i + .5) / 5
            k.box((.16, .06, .05), (math.cos(a) * .52 * w, math.sin(a) * .52 * w, b.z + .30), G, (0, 0, math.degrees(a) + 90), .01)
        return
    reach(k, b, 0, r, M, M, .10, None, S)
    reach(k, b, 1, l, M, M, .10, None, S)
    tower_shield(k, l + Vector((-.06, -.14, -.04)), .30 * w, .60 * w, (0, 0, -10))
    if base == "bishop":  # Scholar of Armour: test plates of every thickness
        with b.on_chest(k):
            for i in range(4):
                k.box((.50 - i * .06, .045, .56 - i * .08), (0, (.29 + i * .085) * w, .04 + i * .03), (T, "Team", M, A)[i], (-7, 0, 0), .02)
        hammer(k, r, .60, 12, 6, .8)
    elif base == "king":  # Fortress Sovereign: battlements for shoulders
        for i, sx in SIDES:
            p = b.sh[i]
            with k.whole(), k.at((p.x + sx * .10, p.y, p.z + .14)):
                k.box((.40, .46, .16), (0, 0, 0), "Team", bevel=.03)
                for x in (-.13, .13):
                    for y in (-.16, 0, .16):
                        k.box((.11, .11, .12), (x, y, .13), "Team", bevel=.02)
        hammer(k, r, .80, 10, 8)
    else:
        hammer(k, r, .62, 14, 8)
        engine(k, b, .8, 0)


# --- Two squares long

@part_of("mount")
def steed(k, z, role):
    """Mechanical war horse, 3.3 long. Its back is at z + 1.05."""
    heavy = role == "tanker"
    body = "Team" if heavy else M
    k.tube([(0, 1.30, z + .92), (0, .90, z + .96), (0, .30, z + .88), (0, -.30, z + .90), (0, -.72, z + 1.00)], [.20, .37, .32, .36, .27], M, 10)
    k.box((.40, 1.30, .20), (0, .20, z + .66), S, bevel=.06)
    for i in range(4):  # ribs
        k.ring(.355 - .015 * (i % 2), .05, (0, -.18 + i * .22, z + .89), S, (90, 0, 0), 10, h=.06)
    k.tube([(0, -.66, z + 1.00), (0, -.96, z + 1.34), (0, -1.10, z + 1.70)], [.27, .20, .16], M, 10)
    k.box((.22, .50, .24), (0, -1.36, z + 1.70), M, (24, 0, 0), .07, (.9, .9))
    k.box((.17, .30, .19), (0, -1.60, z + 1.57), S, (24, 0, 0), .05)
    k.plate([(-.11, -.26), (.11, -.26), (.14, .10), (.09, .26), (-.09, .26), (-.14, .10)], .06, "Team", (0, -1.42, z + 1.80), (66, 0, 0), .015)
    for sx in (1, -1):
        k.cyl(.055, 0, .24, (sx * .09, -1.14, z + 1.82), "Team", (-8, sx * 8, 0), 5)
        k.ball(.045, (sx * .125, -1.40, z + 1.74), G, 1)
    for i in range(5):  # cooling fins instead of a mane
        k.box((.06, .20, .26), (0, -.60 - i * .11, z + 1.24 + i * .13), A, (-38, 0, 0), .015)
    for sx in (1, -1):
        for y, bend, top in ((-.56, -1, .92), (.98, 1, .92)):
            hip, foot = Vector((sx * .27, y, z + top)), Vector((sx * .32, y - .06 * bend - (.16 if sx > 0 else -.08), z + .12))
            j = ik(hip, foot, .44, (0, bend, 0))
            k.ball(.17, hip, "Team", 1)
            k.tube([hip, j], [.14, .10], M, 8)
            k.ball(.10, j, A, 1)
            k.tube([j, foot], [.085, .07], S, 8)
            k.tube([j + Vector((sx * .06, .05 * bend, 0)), foot + Vector((sx * .04, .06 * bend, .10))], .025, T, 6)
            k.lathe([(.13, 0), (.12, .08), (.07, .15)], D, foot - Vector((0, 0, .12)), seg=8)
    k.tube([(0, 1.26, z + .98), (0, 1.54, z + 1.02), (.04, 1.66, z + .74), (0, 1.62, z + .40)], [.06, .055, .05, .02], A, 7)
    for sx in (1, -1):
        k.tube([(sx * .14, 1.12, z + 1.10), (sx * .20, 1.36, z + 1.34), (sx * .22, 1.52, z + 1.40)], [.06, .06, .07], T, 8)
        k.cyl(.05, .05, .03, (sx * .22, 1.525, z + 1.405), G, (-62, 0, 0), 8)
    return z + 1.06


def rider(k, z, role):
    """Rider from the hips up, legs around the saddle at z."""
    b = Body(z - .36, .94, 1.0, lean={"supporter": 2, "archer": 8, "fighter": 16, "tanker": 8}[role], twist=POSE[role]["twist"] * .7)
    b.hip.z = z + .10
    delta = b.hip.z - (b.z + .46)
    for v in [b.waist, b.chest, b.neck] + b.sh + b.hips:
        v.z += delta
        v.y += .10
    b.hip.y += .10
    with k.kind("legs"):
        for i, sx in SIDES:
            foot = Vector((sx * .44, b.hip.y - .22, z - .52))
            j = ik(b.hips[i], foot, .34, (sx * .6, -1, .2))
            k.tube([b.hips[i], j], [.12, .10], D, 8)
            k.tube([j, foot], [.10, .08], M, 8)
            k.ball(.095, j, "Team", 1)
            k.box((.15, .28, .12), foot + Vector((0, -.05, -.03)), S, bevel=.03)
        k.box((.50, .70, .14), (0, b.hip.y + .08, z - .02), "Leather", bevel=.05)
        k.box((.44, .10, .24), (0, b.hip.y + .40, z + .10), "Leather", (-12, 0, 0), .04)
    torso(k, b)
    pauldrons(k, b)
    with b.on_head(k):
        helmet(k, "knight", role)
    return b


@part_of("weapon")
def knight(k, role):
    z = big_plinth(k, 1, 2)
    b = rider(k, steed(k, z, role), role)
    if role == "supporter":  # Scout Engineer: dish, tool bags, survey flag
        r, l = b.hand(0, .12, -.30, -.18), b.hand(1, .0, -.42, -.24)
        flag(k, r - Vector((0, 0, .44)), 1.36)
        for sx in (1, -1):
            k.box((.22, .56, .40), (sx * .42, .92, z + 1.00), "Paper", (0, sx * -6, 0), .05)
            cross(k, (sx * .54, .92, z + 1.00), .24, (0, 0, 90))
            k.box((.24, .60, .07), (sx * .42, .92, z + 1.18), A, (0, sx * -6, 0), .02)
        k.cyl(.04, .04, .52, (0, 1.00, z + 1.24), D, seg=8)
        k.lathe([(.03, 0), (.16, .05), (.27, .14), (.25, .14), (.13, .07)], T, (0, 1.00, z + 1.74), (62, 0, 20), 12)
        k.ball(.05, (.04, .86, z + 1.86), G, 1)
    elif role == "archer":  # Outrider Gunner: rifle in hand, gatling at the saddle
        r, l = b.hand(0, -.14, -.36, -.10), b.hand(1, -.22, -.60, -.08)
        rifle(k, (r + l) / 2 + Vector((.02, -.04, .05)), .66, 1.05, -2, -3)
        with k.at((.52, -.10, z + .98)):
            k.cyl(.13, .13, .40, (0, .34, 0), S, (90, 0, 0), 10)
            for i in range(6):
                a = math.tau * i / 6
                k.cyl(.030, .030, .72, (math.cos(a) * .07, -.04, math.sin(a) * .07), T, (90, 0, 0), 6)
            k.cyl(.12, .12, .07, (0, -.62, 0), A, (90, 0, 0), 10)
        k.box((.30, .40, .34), (-.44, .30, z + .92), A, (0, 6, 0), .04)
        k.cyl(.12, .12, .60, (-.30, 1.02, z + 1.34), "Leather", (0, 90, 0), 10)
    elif role == "fighter":  # Hussar Walker: the winged hussar
        r, l = b.hand(0, .14, -.30, .06), b.hand(1, .06, -.40, -.20)
        with k.whole(), k.at(r, rx=68, ry=4):  # lance
            k.cyl(.045, .06, 1.10, (0, 0, -.75), "Leather", seg=8)
            k.lathe([(.05, .30), (.16, .36), (.10, .46), (.045, .60), (.02, 1.45), (.002, 1.62)], T, seg=10)
            k.ring(.07, .04, (0, 0, .50), A, seg=8, h=.05)
        with b.on_chest(k):
            for sx in (1, -1):
                k.tube([(sx * .16, .24, -.10), (sx * .34, .42, .40), (sx * .36, .40, .90), (sx * .28, .14, 1.30)], [.045, .04, .035, .02], "Wood", 8)
                for i in range(7):
                    t = i / 6
                    y, zz = .40 - .22 * max(0, t - .4) * 1.7, .16 + t * 1.04
                    k.plate([(-.03, 0), (.03, 0), (.045, .22), (0, .34), (-.045, .22)], .03, "Team" if i % 2 else "Paper", (sx * (.33 - .05 * t), y + .06, zz), (-62 + t * 66, 0, sx * -10), .0)
    else:  # Iron Cavalier: barded from head to tail
        r, l = b.hand(0, .10, -.32, -.10), b.hand(1, .02, -.36, -.22)
        hammer(k, r, .84, 18, 14)
        tower_shield(k, l + Vector((-.12, -.10, -.08)), .27, .52, (0, 0, -24))
        for sx in (1, -1):
            for y0, y1, low in ((-.92, -.26, .34), (.50, 1.36, .34)):
                k.drape([[(sx * (.34 + .05 * r2), y0 + (y1 - y0) * c / 4, z + 1.08 - (1.08 - low) * r2 / 2 - (.06 if c % 2 else 0) * (r2 == 2)) for c in range(5)] for r2 in range(3)], "Team", .05)
                k.box((.07, y1 - y0, .07), (sx * .45, (y0 + y1) / 2, z + low + .06), A, bevel=.02)
        k.box((.66, .08, .36), (0, -.98, z + .92), "Team", (-14, 0, 0), .04)
    reach(k, b, 0, r, D, M)
    reach(k, b, 1, l, D, M)


@part_of("head", True)
def battlement(k, x, y, z, hx, hy, n=(3, 3), s=.20, mat="Team"):
    """Crenellated rim around a rectangle: the sign of the rook."""
    with k.whole():
        for i in range(n[0]):
            for j in range(n[1]):
                if i in (0, n[0] - 1) or j in (0, n[1] - 1):
                    k.box((s, s, s * 1.1), (x + hx * (2 * i / (n[0] - 1) - 1), y + hy * (2 * j / (n[1] - 1) - 1), z), mat, bevel=.03)


@part_of("torso")
def hauler(k):
    """Supply Hauler: a six-wheeled truck with a keep for a cabin."""
    z = big_plinth(k, 1, 2)
    for y in (-1.10, .28, 1.12):
        for sx in (1, -1):
            wheel(k, (sx * .54, y, z + .30), .30, .22, D, M, A)
    k.box((.74, 3.10, .22), (0, 0, z + .46), S, bevel=.05)
    k.box((.96, 1.02, .80), (0, -1.04, z + .92), "Team", taper=(.92, .90), bevel=.08)
    k.box((.70, .08, .26), (0, -1.53, z + 1.08), G, (4, 0, 0), .02)
    k.box((.80, .16, .30), (0, -1.58, z + .60), M, bevel=.04)
    for sx in (1, -1):
        k.cyl(.09, .11, .07, (sx * .30, -1.60, z + .66), G, (90, 0, 0), 10)
        k.box((.05, .30, .22), (sx * .46, -1.10, z + 1.08), G, bevel=.01)
        k.cyl(.06, .06, .90, (sx * .40, -.46, z + .60), T, seg=8)
        k.cyl(.075, .075, .08, (sx * .40, -.46, z + 1.48), A, seg=8)
    k.box((1.06, 1.12, .14), (0, -1.04, z + 1.38), M, bevel=.04)
    battlement(k, 0, -1.04, z + 1.54, .40, .43)
    k.box((1.02, 1.90, .12), (0, .62, z + .62), "Wood", bevel=.02)
    for sx in (1, -1):
        for i in range(2):
            k.box((.06, 1.90, .12), (sx * .50, .62, z + .76 + i * .18), M, bevel=.02)
    for x, y, zz, sz, mat in ((-.20, .02, .90, .46, "Paper"), (.24, .06, .86, .38, "Wood"), (-.18, .56, .92, .50, "Wood"), (.24, .52, .90, .46, "Paper"), (0, 1.14, .94, .54, "Paper"), (.0, .30, 1.30, .40, "Paper")):
        with k.kind("gear", join=True):
            k.box((sz * .92, sz, sz), (x, y, z + zz), mat, (0, 0, (x * 30)), .035)
            if mat == "Paper":
                cross(k, (x, y, z + zz + sz / 2 + .01), sz * .55, (90, 0, x * 30))
    with k.kind("weapon", join=True):
        k.tube([(.30, 1.44, z + .70), (.30, 1.46, z + 1.50), (.18, 1.10, z + 1.96), (0, .52, z + 2.06)], [.075, .07, .06, .045], A, 8)
        k.tube([(0, .52, z + 2.05), (0, .52, z + 1.80)], .014, D, 5)
        k.ring(.05, .025, (0, .52, z + 1.75), T, (90, 0, 0), 8)


@part_of("torso")
def cannon(k):
    """Siege Cannon: a barrel on a fortified carriage."""
    z = big_plinth(k, 1, 2)
    for sx in (1, -1):
        wheel(k, (sx * .62, -.30, z + .52), .52, .16, S, M, G)
        for i in range(8):
            a = math.tau * i / 8
            k.box((.18, .06, .34), (sx * .62, -.30 + math.cos(a) * .24, z + .52 + math.sin(a) * .24), "Team", (90 - math.degrees(a) - 90, 0, 0), .01)
        k.tube([(sx * .28, -.20, z + .60), (sx * .34, .80, z + .38), (sx * .42, 1.56, z + .10)], [.13, .12, .10], M, 8)
        k.box((.26, .12, .36), (sx * .42, 1.60, z + .16), A, (18, 0, 0), .03)
    k.box((.70, .80, .50), (0, -.16, z + .66), M, bevel=.08)
    with k.kind("weapon", join=True), k.at((0, .02, z + 1.08), rx=-20):  # everything on the gun tilts up
        k.lathe([(.27, -.62), (.31, -.50), (.31, -.10), (.25, .10), (.21, .90), (.17, 1.56), (.215, 1.60), (.215, 1.82), (.15, 1.84)], T, (0, 0, 0), (90, 0, 0), 12)
        for y, r in ((.36, .33), (-.24, .27), (-.80, .235)):
            k.ring(r, .06, (0, y, 0), A, (90, 0, 0), 12, h=.10)
        k.cyl(.13, .13, .02, (0, -1.835, 0), G, (90, 0, 0), 12)
        k.box((.34, .30, .34), (0, .60, 0), S, bevel=.05)
        k.ball(.11, (0, .80, 0), A, 1)
        for sx in (1, -1):
            k.cyl(.055, .055, .86, (sx * .22, .14, -.20), D, (90, 0, 0), 8)
    k.box((.96, .10, .70), (0, -.66, z + .96), "Team", (-14, 0, 0), .04)
    k.box((.20, .14, .74), (0, -.66, z + .96), M, (-14, 0, 0), .03)
    # The gunner's keep
    k.box((.70, .60, .70), (0, 1.10, z + .66), "Team", taper=.92, bevel=.06)
    k.box((.80, .70, .12), (0, 1.10, z + 1.04), M, bevel=.03)
    battlement(k, 0, 1.10, z + 1.18, .30, .26, (3, 3), .17)
    k.box((.44, .06, .10), (0, .79, z + .84), G, bevel=.01)
    for i in range(3):
        k.lathe([(.07, 0), (.07, .20), (.045, .30), (.01, .36)], A, (-.50 + .0 * i, .42 + i * .17, z + .10), seg=8)


# --- Four squares

@part_of("wheel")
def tracks(k, z, x, ln, r=.30, wide=.44):
    for sx in (1, -1):
        k.plate([(-ln + r, 0), (ln - r, 0), (ln, r * .9), (ln - r * .4, r * 1.9), (-ln + r * .4, r * 1.9), (-ln, r * .9)], wide, D, (sx * x, 0, z), (0, 0, 90), .05)
        n = round(ln * 5)
        for i in range(n):
            k.box((wide + .05, .10, .05), (sx * x, -ln + r + (i + .5) * (2 * ln - 2 * r) / n, z + r * 1.93), S, bevel=.01)
        for i in range(5):
            y = (-ln + r) + i * (2 * ln - 2 * r) / 4
            k.cyl(r * .62, r * .62, .07, (sx * (x + wide / 2 - .02), y, z + r * .92), M, (0, 90 * sx, 0), 10)
            k.cyl(r * .24, r * .24, .10, (sx * (x + wide / 2 - .02), y, z + r * .92), A, (0, 90 * sx, 0), 8)
        k.box((wide + .10, 2 * ln - .30, .08), (sx * x, 0, z + r * 2.2), "Team", bevel=.03)


@part_of("torso")
def breacher(k):
    """Breacher Tank: drills, dozer blade and a fighting tower."""
    z = big_plinth(k, 2, 2)
    tracks(k, z, 1.18, 1.52, .36, .56)
    k.box((1.80, 2.60, .60), (0, .04, z + .70), M, taper=(.94, .92), bevel=.10)
    k.box((1.30, .40, .40), (0, -1.36, z + .78), S, (28, 0, 0), .06)
    k.plate([(-1.46, 0), (1.46, 0), (1.30, .66), (-1.30, .66)], .16, A, (0, -1.56, z + .06), (-14, 0, 0), .04)
    k.plate([(-1.30, .10), (1.30, .10), (1.18, .52), (-1.18, .52)], .20, S, (0, -1.57, z + .06), (-14, 0, 0), .02)
    for i in range(7):
        k.cyl(.12, 0, .30, (-1.20 + i * .40, -1.58, z + .16), T, (100, 0, 0), 5)
    # Tower
    k.lathe([(.96, z + .98), (.92, z + 1.10), (.72, z + 1.22)], S, seg=12)
    k.box((1.26, 1.26, .94), (0, .16, z + 1.62), "Team", taper=.90, bevel=.12)
    k.box((.62, .12, .15), (0, -.46, z + 1.74), G, bevel=.02)
    k.box((.76, .10, .08), (0, -.47, z + 1.88), S, bevel=.02)
    k.box((1.42, 1.42, .18), (0, .16, z + 2.12), M, bevel=.05)
    battlement(k, 0, .16, z + 2.32, .56, .56, (4, 4), .23)
    k.cyl(.30, .30, .10, (0, .16, z + 2.20), S, seg=10)
    for sx in (1, -1):  # drill arms
        with k.kind("arm"):
            k.ball(.30, (sx * .84, -.10, z + 1.58), M, 1)
            k.tube([(sx * .84, -.10, z + 1.58), (sx * 1.02, -.62, z + 1.46)], [.22, .20], S, 10)
        with k.kind("weapon", join=True), k.at((sx * 1.02, -.80, z + 1.46), rx=90):
            k.cyl(.27, .27, .24, (0, 0, -.24), A, seg=10)
            k.lathe([(.25, 0), (.24, .10), (.18, .34), (.10, .60), (.01, .84)], T, seg=12)
            for t in range(3):
                k.ring(.23 - t * .065, .05, (0, 0, .16 + t * .20), S, (0, 10, 0), 10, h=.05)
        k.tube([(sx * .40, 1.02, z + 1.06), (sx * .44, 1.24, z + 1.60), (sx * .46, 1.36, z + 2.00)], [.13, .12, .15], T, 10)
        k.cyl(.11, .11, .04, (sx * .46, 1.365, z + 2.01), G, (-16, 0, 0), 10)
    k.box((1.30, .60, .36), (0, 1.16, z + 1.06), S, bevel=.06)
    for i in range(4):
        k.box((1.0, .05, .05), (0, 1.47, z + .94 + i * .08), M, bevel=0)


@part_of("torso")
def bunker(k):
    """Bunker Crawler: an eight-sided bunker behind walls of steel."""
    z = big_plinth(k, 2, 2)
    tracks(k, z, .86, 1.40, .28, .44)
    k.lathe([(1.26, z + .56), (1.30, z + .72), (1.10, z + 1.42), (1.00, z + 1.50)], "Team", (0, 0, 0), (0, 0, 22.5), 6)
    k.lathe([(1.12, z + 1.48), (1.12, z + 1.62), (.70, z + 1.78)], M, (0, 0, 0), (0, 0, 22.5), 6)
    for i in range(6):
        a = math.tau * i / 6 - math.pi / 2
        k.box((.62, .14, .14), (math.cos(a) * 1.02, math.sin(a) * 1.02, z + 1.22), G, (0, 0, math.degrees(a) + 90), .02)
        k.box((.78, .20, .07), (math.cos(a) * 1.04, math.sin(a) * 1.04, z + 1.34), S, (0, 0, math.degrees(a) + 90), .02)
    with k.kind("head", join=True):
        k.lathe([(.60, z + 1.66), (.56, z + 2.10), (.66, z + 2.16), (.66, z + 2.28)], "Team", seg=12)
        for i in range(8):
            a = math.tau * i / 8
            k.box((.22, .20, .22), (math.cos(a) * .56, math.sin(a) * .56, z + 2.38), "Team", (0, 0, math.degrees(a)), .03)
    with k.kind("weapon", join=True):
        k.cyl(.10, .10, .60, (0, -.40, z + 1.94), T, (90, 0, 0), 10)
        k.cyl(.13, .13, .12, (0, -.92, z + 1.94), A, (90, 0, 0), 10)
    tower_shield(k, (0, -1.46, z + .86), .74, .74)
    for sx in (1, -1):
        tower_shield(k, (sx * 1.46, 0, z + .82), .74, .68, (0, 0, sx * 90))
        for sy in (1, -1):  # pillboxes on the corners
            x, y = sx * 1.32, sy * 1.32
            k.lathe([(.34, z), (.30, z + .60), (.38, z + .66), (.38, z + .76)], M, (x, y, 0), seg=10)
            with k.whole():
                for q in range(5):
                    a = math.tau * q / 5
                    k.box((.14, .13, .13), (x + math.cos(a) * .28, y + math.sin(a) * .28, z + .83), "Team", (0, 0, math.degrees(a)), .02)
            k.cyl(.09, .09, .05, (x + sx * .29, y, z + .40), G, (0, 90 * sx, 0), 8)
    tower_shield(k, (0, 1.46, z + .80), .62, .62, (0, 0, 180))


def hero(k, base, role):
    if base == "rook":
        return {"supporter": hauler, "archer": cannon, "fighter": breacher, "tanker": bunker}[role](k)
    if base == "knight":
        return knight(k, role)
    foot_hero(k, base, role)


ALL = make_all(hero)
