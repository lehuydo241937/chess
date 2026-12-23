"""Aether-Mech Assemblies: brass robots with pistons, gears, visible joints and cyan cores."""
import kit
from hero import *

kit.THEME = "aether"
M, A, G, D, S = "AetherMain", "AetherAccent", "AetherGlow", "Dark", "AetherDeep"


# --- Machine parts

def optic(k, loc, r, rz=0, rx=0):
    """One round eye in a brass housing."""
    with k.whole(), k.at(loc, rx, 0, rz):
        k.lathe([(r * 1.10, -.04), (r * 1.45, 0), (r * 1.45, .08), (r * 1.15, .11)], M, (0, 0, 0), (90, 0, 0), 14)
        k.lathe([(r * 1.08, .07), (r * .8, .115), (.01, .13)], G, (0, 0, 0), (90, 0, 0), 14)


def hinge(k, p, r, mat=A):
    """Round joint with a bolt on both sides."""
    with k.whole():
        k.lathe([(r * .8, -r), (r, -r * .7), (r, r * .7), (r * .8, r)], mat, p, (0, 90, 0), 12)
        k.lathe([(r * .45, -r * 1.2), (r * .45, r * 1.2)], S, p, (0, 90, 0), 8)


def limb(k, pts, r, mat=M, piston=True):
    """Armoured segments with hinges between them and a piston beside each."""
    pts = [Vector(p) for p in pts]
    what = "legs" if k.now()[0] in ("legs", "mount") else "arm"
    k.tips.append(k.stack[-1] @ pts[-1])
    for a, b in zip(pts, pts[1:]):
        d = b - a
        with k.kind(what, a):
            k.tube([a + d * .10, a + d * .30, a + d * .78, a + d * .92], [r * .75, r * 1.12, r * 1.0, r * .70], mat, 9)
            if piston and d.length > r * 3:
                side = d.cross(Vector((1, 0, 0)))
                side = (side.normalized() if side.length > 1e-4 else Vector((0, 1, 0))) * r * 1.25
                k.tube([a + d * .14 + side, a + d * .52 + side], r * .42, S, 7)
                k.tube([a + d * .50 + side, a + d * .90 + side], r * .24, "Steel", 7)
    for a, p in zip(pts[:1] + pts, pts):
        with k.kind(what, a):
            hinge(k, p, r * 1.22)


@part_of("weapon", True)
def grab(k, p, s, d=(0, -1, 0), n=3, mat=A):
    """Claw with n fingers pointing along d."""
    q = Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()).to_euler()
    with k.whole(), k.at(p, *[math.degrees(v) for v in q], s=s):
        k.lathe([(.07, -.06), (.10, 0), (.08, .06)], S, seg=10)
        for i in range(n):
            a = math.tau * i / n + math.pi / 2
            c, t = math.cos(a), math.sin(a)
            k.tube([(c * .07, t * .07, .03), (c * .19, t * .19, .14), (c * .16, t * .16, .28), (c * .04, t * .04, .38)], [.045, .045, .038, .012], mat, 6)


@part_of("weapon", True)
def saw(k, loc, r, rx=0, rz=0):
    """Circular saw standing upright, axle along X."""
    with k.whole(), k.at(loc, rx, 0, rz):
        k.gear(r, .045, (0, 0, 0), "Steel", (0, 0, 90), 14)
        k.lathe([(r * .55, -.06), (r * .55, .06)], A, (0, 0, 0), (0, 90, 0), 14)
        k.lathe([(r * .24, -.09), (r * .24, .09)], G, (0, 0, 0), (0, 90, 0), 10)


@part_of("weapon", True)
def horseshoe(k, loc, s, r=(0, 0, 0)):
    """Magnet with its open end towards +Z of the local frame."""
    with k.whole(), k.at(loc, *r, s=s):
        k.tube([(-.26, 0, .24), (-.26, 0, .04), (-.18, 0, -.16), (0, 0, -.25), (.18, 0, -.16), (.26, 0, .04), (.26, 0, .24)], .095, "Red", 10)
        for sx in (1, -1):
            k.cyl(.10, .10, .15, (sx * .26, 0, .22), "Paper", seg=10)
            k.cyl(.06, .06, .03, (sx * .26, 0, .37), G, seg=8)


@part_of("gear", True)
def jet(k, loc, s=1.0, rx=180, mat=A, fire=True):
    """Thruster; the nozzle points along its local +Z."""
    with k.whole(), k.at(loc, rx, 0, 0, s):
        k.lathe([(.06, -.20), (.12, -.12), (.13, .06), (.09, .12), (.13, .24)], mat, seg=12)
        k.ring(.13, .03, (0, 0, -.02), M, seg=12, h=.05)
        if fire:
            k.lathe([(.10, .20), (.075, .30), (.004, .46)], G, seg=10)


@part_of("weapon", True)
def missile(k, loc, s=1.0, rx=90, mat="Red"):
    with k.whole(), k.at(loc, rx, 0, 0, s):
        k.lathe([(.055, 0), (.06, .04), (.06, .20), (.045, .27), (.004, .36)], mat, seg=9)
        k.ring(.06, .015, (0, 0, .16), "Paper", seg=9, h=.03)


@part_of("weapon", True)
def pod(k, loc, nx, nz, s=1.0, rx=0, mat=A):
    """Box of missiles looking along -Y."""
    w, h = nx * .15 + .10, nz * .15 + .10
    with k.at(loc, rx, 0, 0, s):
        k.box((w, .46, h), (0, 0, 0), mat, bevel=.04)
        k.box((w + .04, .12, h + .04), (0, .10, 0), "Team", bevel=.025)
        for i in range(nx):
            for j in range(nz):
                x, z = (i - (nx - 1) / 2) * .15, (j - (nz - 1) / 2) * .15
                k.cyl(.066, .066, .04, (x, -.22, z), S, (90, 0, 0), 8)
                missile(k, (x, -.16, z), .80)


@part_of("gear")
def coil(k, p, h, r, n=4):
    """Tesla coil standing on p."""
    x, y, z = p
    k.lathe([(r * .9, 0), (r * .55, h * .10), (r * .45, h * .8)], S, p, seg=10)
    for i in range(n):
        k.ring(r * (.80 - .08 * i), r * .30, (x, y, z + h * (.20 + .60 * i / max(1, n - 1))), "Gold", seg=12, h=h * .08)
    k.ball(r * .78, (x, y, z + h + r * .4), G, 1)


def spark(k, pts, r=.02):
    """Lightning: a jagged line."""
    ps = [Vector(p) for p in pts]
    with k.whole():
        for a, b in zip(ps, ps[1:]):
            k.tube([a, b], [r, r * .8], G, 5)


@part_of("weapon", True)
def hexplate(k, p, r, face, mat="Team", rim=A):
    """Six-sided shield panel facing a direction."""
    d = Vector(face)
    rz = math.degrees(math.atan2(d.x, -d.y))
    rx = math.degrees(math.asin(max(-1, min(1, d.normalized().z))))
    pts = [(math.cos(math.tau * i / 6) * r, math.sin(math.tau * i / 6) * r) for i in range(6)]
    with k.whole(), k.at(p, -rx, 0, rz):
        k.plate(pts, .06, rim, bevel=.015)
        k.plate([(x * .78, y * .78) for x, y in pts], .10, mat, bevel=.01)
        k.cyl(r * .24, r * .24, .03, (0, -.04, 0), G, (90, 0, 0), 8)


# --- Bodies

@part_of("head", True, (0, 0, -.06))
def head(k, base, role, s=1.0):
    """Robot head at the origin, about .36 high."""
    with k.at(s=s):
        with k.whole():
            k.cyl(.075, .075, .08, (0, 0, -.06), D, seg=8)
            k.lathe([(.12, 0), (.20, .05), (.225, .16), (.20, .27), (.11, .34), (.03, .355)], M, seg=14)
            k.ring(.215, .03, (0, 0, .225), S, seg=14, h=.04)
        if role == "archer":  # three lenses
            optic(k, (-.05, -.18, .15), .075)
            optic(k, (.10, -.17, .19), .042)
            optic(k, (.09, -.18, .08), .035)
        elif role == "tanker":  # a slit
            k.box((.30, .10, .13), (0, -.17, .15), S, bevel=.03)
            k.box((.23, .05, .045), (0, -.215, .155), G, bevel=.01)
        else:
            optic(k, (0, -.18, .15), .095 if role == "supporter" else .08)
            if role == "fighter":
                k.box((.26, .10, .06), (0, -.19, .265), "Team", (18, 0, 0), .02)
        for sx in (1, -1):
            k.lathe([(.075, 0), (.08, .04), (.04, .08)], A, (sx * .195, 0, .15), (0, 90 * sx, 0), 10)
        k.cyl(.012, .010, .30, (.235, .02, .18), D, (-8, 6, 0), 5)
        k.ball(.024, (.265, .062, .48), G, 1)
        with k.at((0, 0, .32)):
            crest(k, base, "Team", .90)


@part_of("torso")
def barrel(k, b, r=1.0, core=.10):
    """Boiler-like chest with a window on the core."""
    w, h = b.w * r, b.h
    with b.on_chest(k):
        k.lathe([(.14 * w, -.26 * h), (.27 * w, -.16 * h), (.33 * w, .02 * h), (.30 * w, .15 * h), (.15 * w, .23 * h)], "Team", seg=16)
        k.ring(.315 * w, .05, (0, 0, -.09 * h), M, seg=16, h=.06)
        k.ring(.32 * w, .05, (0, 0, .11 * h), M, seg=16, h=.05)
        with k.whole():
            k.gear(core * 2.0 * w, .06, (0, -.31 * w, .01 * h), A, teeth=10)
            k.lathe([(core * 1.25 * w, .02), (core * 1.1 * w, .07), (.01, .10)], G, (0, -.31 * w, .01 * h), (90, 0, 0), 14)
        for i in range(8):  # rivets
            a = math.tau * (i + .5) / 8
            k.ball(.018, (math.cos(a) * .335 * w, math.sin(a) * .335 * w, .125 * h), "Gold", 1)
        k.box((.30 * w, .14, .28 * h), (0, .29 * w, 0), S, bevel=.04)
        for i in range(3):
            k.box((.22 * w, .04, .03), (0, .29 * w + .08, (-.07 + i * .07) * h), M, bevel=0)


@part_of("shoulder")
def shoulders(k, b, s=1.0, mat=M):
    w = b.w * s
    for i, sx in SIDES:
        p = b.sh[i]
        with k.whole(), k.at((p.x + sx * .05 * w, p.y, p.z), 0, sx * 14, b.twist):
            k.lathe([(.17 * w, -.06 * w), (.19 * w, 0), (.15 * w, .11 * w), (.02, .16 * w)], mat, seg=14)
            k.ring(.18 * w, .03, (0, 0, -.045 * w), A, seg=14, h=.045)
        k.cyl(.045 * w, .045 * w, .03, (p.x + sx * .20 * w, p.y, p.z + .02), G, (0, 90 * sx, 0), 10)


@part_of("legs")
def lower(k, b, base, role):
    """Whatever carries the torso, different for each chess piece."""
    z, w, h = b.z, b.w, b.h
    if base == "pawn":  # one gyro wheel in a fork
        r = .30
        with k.whole():
            k.lathe([(r * .74, -.10), (r, -.06), (r, .06), (r * .74, .10)], D, (0, 0, z + r), (0, 90, 0), 18)
            for i in range(12):
                a = math.tau * i / 12
                k.box((.15, .05, .035), (0, math.cos(a) * r, z + r + math.sin(a) * r), S, (math.degrees(a) + 90, 0, 0), .005)
        k.lathe([(r * .55, -.115), (r * .55, .115)], M, (0, 0, z + r), (0, 90, 0), 14)
        k.lathe([(r * .30, -.14), (r * .30, .14)], G, (0, 0, z + r), (0, 90, 0), 10)
        for sx in (1, -1):
            k.tube([(sx * .17, 0, z + r), (sx * .20, .02, z + r + .20), (sx * .11, .03, b.hip.z + .06)], [.05, .055, .05], A, 8)
        k.lathe([(.12, -.08), (.17, 0), (.14, .08)], S, b.hip + Vector((0, 0, .06)), seg=12)
        for sy in (1, -1):  # little stabilisers
            k.tube([(0, sy * .10, b.hip.z), (0, sy * .36, z + .36), (0, sy * .42, z + .07)], [.035, .03, .025], S, 6)
            k.ball(.055, (0, sy * .42, z + .055), A, 1)
        return
    if base == "bishop":  # hovering cone
        top = b.hip.z + .04
        k.lathe([(.10, z + .16), (.30 * w, z + .22), (.42 * w, z + .34), (.36 * w, z + .46), (.22 * w, z + .68 * (top - z) + .06), (.15 * w, top)], M, seg=18)
        k.ring(.415 * w, .05, (0, 0, z + .345), A, seg=18, h=.07)
        k.lathe([(.05, z + .0), (.20, z + .02), (.26, z + .16), (.10, z + .17)], G, seg=14)
        for i in range(6):
            a = math.tau * i / 6
            k.box((.05, .09, .26), (math.cos(a) * .34 * w, math.sin(a) * .34 * w, z + .52), "Team", (0, -26, math.degrees(a)), .015)
        k.ring(.52 * w, .03, (0, 0, z + .20), "Gold", (6, 0, 0), 22, h=.03)
        return
    if base == "queen":  # a bell of sliding rings
        top = b.hip.z + .06
        n = 5
        for i in range(n):
            t = i / n
            r = (.56 - .34 * t ** .8) * w
            z0 = z + .03 + (top - z) * t
            hh = (top - z) / n * 1.12
            k.lathe([(r * .96, 0), (r, .02), (r * .86, hh), (r * .70, hh)], ("Team", M)[i % 2], (0, 0, z0), seg=20)
            k.ring(r, .025, (0, 0, z0 + .015), G if i % 2 == 0 else A, seg=20, h=.03)
        for i in range(8):
            a = math.tau * (i + .5) / 8
            k.ball(.03, (math.cos(a) * .55 * w, math.sin(a) * .55 * w, z + .13), "Gold", 1)
        return
    for i, sx in SIDES:  # king: two piston legs
        foot = b.feet[i] + Vector((0, .02, .12))
        j = ik(b.hips[i], foot, .27 * h, (sx * .35, -1, 0))
        limb(k, [b.hips[i], j, foot], .095 * w)
        k.box((.25 * w, .38 * w, .11), b.feet[i] + Vector((0, -.05, .055)), A, bevel=.035)
        k.box((.17 * w, .10, .06), b.feet[i] + Vector((0, -.24 * w, .05)), M, bevel=.02)
        k.box((.17 * w, .09, .20), j + Vector((0, -.12 * w, .02)), "Team", (-8, 0, 0), .03)
    k.box((.42 * w, .28 * w, .17), b.hip, S, bevel=.05)
    k.tube([b.hip, b.waist + b.up * .06], [.15 * w, .13 * w], D, 10)


def robot(k, base, role, z, **more):
    d = {"step": .02 if base != "king" else POSE[role]["step"], "crouch": {"king": POSE[role]["crouch"]}.get(base, 0)}
    b = pose(z, base, role, **{**d, **more})
    if base == "pawn":
        lift = Vector((0, 0, .08))
        for v in [b.hip, b.waist, b.chest, b.neck] + b.sh + b.hips:
            v += lift
    lower(k, b, base, role)
    barrel(k, b, {"tanker": 1.12, "archer": .94}.get(role, 1.0), .10 if base != "king" else .13)
    shoulders(k, b, 1.16 if role == "tanker" else 1.0)
    with b.on_head(k):
        head(k, base, role)
    return b


def arm(k, b, i, p, r=.062, hint=None):
    """Arm from the shoulder to p; returns the elbow."""
    sx = (1, -1)[i]
    e = ik(b.sh[i], p, .28 * b.w, hint or (sx * .8, .5, -.7))
    limb(k, [b.sh[i], e, p], r * b.w)
    return e


# --- One square

def foot_hero(k, base, role):
    z = plinth(k, {"pawn": .62, "bishop": .70, "queen": .76, "king": .80}[base])
    b = robot(k, base, role, z)
    if base == "king":
        with b.on_chest(k), k.kind("gear", join=True):  # gear halo
            k.gear(.34 * b.w, .05, (0, .30 * b.w, .32), "Gold", teeth=14)
            k.ring(.20 * b.w, .04, (0, .27 * b.w, .32), G, (90, 0, 0), 16, h=.03)
    {"supporter": supporter, "archer": archer, "fighter": fighter, "tanker": tanker}[role](k, b, base)


@part_of("gear")
def basket(k, b, s=1.0):
    """Scrap in a crate on the back."""
    with b.on_chest(k), k.at((0, .46 * b.w, -.02), s=s):
        k.box((.50, .28, .26), (0, 0, 0), S, bevel=.03)
        k.box((.54, .32, .05), (0, 0, .12), A, bevel=.02)
        k.gear(.15, .05, (-.12, 0, .22), "Gold", (24, 20, 0), 9)
        k.gear(.12, .05, (.13, .03, .20), M, (-20, 40, 0), 8)
        k.box((.13, .13, .13), (.02, .05, .21), "Steel", (20, 30, 40), .02)
        k.tube([(.06, -.04, .12), (.14, -.06, .34), (.24, -.02, .38)], .025, "Steel", 6)


@part_of("gear")
def crane(k, root, tip, drop, r=.05, load=None):
    """Lifting arm over the head with a claw or a load on a cable."""
    root, tip = Vector(root), Vector(tip)
    mid = (root + tip) / 2 + Vector((0, .12, .34))
    limb(k, [root, mid, tip], r)
    low = tip - Vector((0, 0, drop))
    k.tube([tip, low], .012, D, 5)
    grab(k, low, .85, (0, 0, -1))
    if load:
        load(low - Vector((0, 0, .26)))


@part_of("weapon")
def supporter(k, b, base):
    w = b.w
    r, l = b.hand(0, .12, -.36, -.14), b.hand(1, .08, -.38, -.18)
    if base == "bishop":  # Tinker Savant: four tools at once
        for i, p, tool in ((0, r, 0), (1, l, 1)):
            arm(k, b, i, p)
        with k.whole():  # spanner
            k.box((.05, .04, .34), r + Vector((0, -.04, .10)), "Steel", (12, 0, 0), .015)
            k.ring(.075, .045, r + Vector((0, -.08, .32)), "Steel", (102, 0, 0), 10, 280, .04)
        k.gear(.13, .05, l + Vector((0, -.12, .06)), "Gold", teeth=9)
        k.ball(.04, l + Vector((0, -.17, .06)), G, 1)
        for sx in (1, -1):  # second pair over the shoulders
            root = b.neck + Vector((sx * .16, .22, -.08))
            tip = b.neck + Vector((sx * .46, -.26, .36))
            limb(k, [root, b.neck + Vector((sx * .52, .20, .34)), tip], .042 * w)
            if sx > 0:
                k.lathe([(.02, 0), (.05, .03), (.035, .14), (.004, .22)], G, tip, (110, 0, 0), 8)
            else:
                k.box((.16, .10, .10), tip + Vector((0, -.05, 0)), "Steel", bevel=.02)
        basket(k, b, .85)
        return
    if base == "queen":  # Prime Assembler: a gantry that builds as she walks
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p)
            grab(k, p + Vector((0, -.04, 0)), .62)
        for sx in (1, -1):
            root = b.chest + Vector((sx * .18, .28, .10))
            limb(k, [root, b.neck + Vector((sx * .56, .30, .34)), b.neck + Vector((sx * .34, -.30, .62))], .048)
            grab(k, b.neck + Vector((sx * .34, -.32, .60)), .62, (-sx * .5, -.2, -1))
        c = b.neck + Vector((0, -.46, .30))
        c.z = b.chest.z + .02
        k.gear(.15, .06, c + Vector((0, -.14, .02)), "Gold", (20, 20, 0), 10)  # the half-built part
        k.ball(.06, c + Vector((0, -.15, .02)), G, 1)
        basket(k, b, .95)
        return
    if base == "king":  # Core Regent: a reactor on his back feeds the army
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, .075)
        k.ball(.15, r + Vector((0, -.14, .10)), G, 1)
        k.ring(.21, .03, r + Vector((0, -.14, .10)), "Gold", (24, 0, 0), 16)
        k.ring(.18, .025, r + Vector((0, -.14, .10)), A, (100, 30, 0), 16)
        grab(k, l + Vector((0, -.04, 0)), .70)
        with b.on_chest(k), k.at((0, .44 * w, .04)):
            k.lathe([(.18, -.34), (.24, -.28), (.24, -.22)], A, seg=14)
            k.lathe([(.17, -.22), (.17, .22)], G, seg=14)
            k.lathe([(.24, .22), (.24, .28), (.14, .36)], A, seg=14)
            for i in range(6):
                a = math.tau * i / 6
                k.cyl(.022, .022, .46, (math.cos(a) * .215, math.sin(a) * .215, -.23), M, seg=6)
            for sx in (1, -1):
                k.tube([(sx * .20, -.02, -.24), (sx * .42, -.06, -.36), (sx * .38, -.30, -.10)], .035, "Red", 7)
        return
    # Salvage Drone
    arm(k, b, 0, r)
    grab(k, r + Vector((0, -.04, 0)), .80)
    k.box((.20, .20, .20), l + Vector((0, -.14, .06)), "Steel", (20, 15, 30), .03)
    arm(k, b, 1, l)
    root = b.chest + Vector((-.14, .24, .16))
    crane(k, root, b.neck + Vector((-.34, -.36, .52)), .16, .042)
    basket(k, b, .9)


@part_of("weapon")
def archer(k, b, base):
    w = b.w
    if base == "bishop":  # Targeting Savant: more lens than robot
        r, l = b.hand(0, .02, -.40, -.10), b.hand(1, .02, -.40, -.10)
        arm(k, b, 0, r)
        arm(k, b, 1, l)
        c = (r + l) / 2 + Vector((0, -.04, .10))
        with k.at(c, rx=-6):
            k.lathe([(.07, -.30), (.09, -.24), (.09, .10), (.14, .22), (.14, .32)], M, (0, 0, 0), (90, 0, 0), 14)
            k.ring(.145, .03, (0, -.30, 0), A, (90, 0, 0), 14, h=.05)
            k.lathe([(.125, .28), (.09, .33), (.01, .35)], G, (0, 0, 0), (90, 0, 0), 14)
            k.box((.05, .20, .10), (0, .04, .13), S, bevel=.02)
        with b.on_chest(k):  # dishes and masts
            for sx in (1, -1):
                k.tube([(sx * .16, .26, .06), (sx * .34, .32, .30), (sx * .38, .28, .62)], [.035, .03, .025], S, 7)
                k.lathe([(.02, 0), (.10, .03), (.17, .10), (.16, .10), (.08, .05)], A, (sx * .38, .27, .62), (64, 0, sx * -12), 14)
                k.ball(.03, (sx * .38, .16, .67), G, 1)
        for i in range(3):  # floating range marks
            k.ring(.11 + i * .055, .018, c + Vector((0, -.42 - i * .08, .06 + i * .012)), G, (84, 0, 0), 18, h=.015)
        return
    if base == "queen":  # Prime Bombardier: bomb racks like a peacock's tail
        r, l = b.hand(0, .10, -.38, -.06), b.hand(1, .10, -.38, -.06)
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p)
            k.lathe([(.07, -.10), (.09, 0), (.09, .20), (.11, .22), (.11, .28)], S, p, (90, 0, 0), 12)
            k.cyl(.075, .075, .02, p + Vector((0, -.27, 0)), G, (90, 0, 0), 12)
        with b.on_chest(k), k.at((0, .30 * w, .10)):
            for i in range(7):
                a = math.radians(-66 + i * 22)
                with k.at(ry=math.degrees(a)):
                    k.box((.10, .10, .40), (0, .02, .26), S, bevel=.02)
                    missile(k, (0, -.04, .42), 1.05, 0, "Red" if i % 2 else A)
            k.gear(.20, .07, (0, -.02, 0), "Gold", teeth=12)
        return
    if base == "king":  # Ballistic Regent: twin cannons over the shoulders
        r, l = b.hand(0, .14, -.32, -.24), b.hand(1, .14, -.32, -.24)
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, .075)
            grab(k, p + Vector((0, -.04, 0)), .70)
        with b.on_chest(k):
            for sx in (1, -1):
                with k.at((sx * .40 * w, .18, .38), rx=-8):
                    k.box((.24, .36, .24), (0, .10, 0), A, bevel=.05)
                    k.lathe([(.085, -.10), (.09, .30), (.075, .56), (.105, .58), (.105, .70)], "Steel", (0, 0, 0), (90, 0, 0), 14)
                    k.ring(.10, .03, (0, -.24, 0), M, (90, 0, 0), 14, h=.06)
                    k.cyl(.07, .07, .02, (0, -.69, 0), G, (90, 0, 0), 12)
                    k.box((.10, .28, .14), (0, .32, -.02), S, bevel=.03)
                k.cyl(.05, .05, .30, (sx * .30 * w, .10, .12), S, (0, sx * 14, 0), 8)
        return
    # Dart Drone: two pods and a third eye
    for i, sx in SIDES:
        p = b.hand(i, .06, -.32, -.20)
        arm(k, b, i, p, .055)
        k.lathe([(.04, 0), (.06, .06), (.05, .20)], S, p, (90, 0, 0), 10)
        k.lathe([(.03, .18), (.004, .30)], G, p, (90, 0, 0), 8)
        with b.on_chest(k):
            pod(k, (sx * .36, .02, .36), 2, 2, .92, -10)
            k.cyl(.035, .035, .20, (sx * .28, .04, .12), S, (0, sx * 16, 0), 7)


@part_of("weapon")
def fighter(k, b, base):
    w = b.w
    r, l = b.hand(0, .16, -.38, .06), b.hand(1, .12, -.42, -.14)
    if base == "bishop":  # Arc Savant: lightning between two coils
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p)
            with k.at(p, rx=62):
                coil(k, (0, 0, .02), .26, .10, 3)
        a, c = r + Vector((0, -.28, .16)), l + Vector((0, -.28, .16))
        n = 7
        for q in range(2):
            spark(k, [a.lerp(c, i / n) + Vector((0, -.05 - .05 * q, (.09 if (i + q) % 2 else -.07) * (0 if i in (0, n) else 1))) for i in range(n + 1)], .018)
        with b.on_chest(k):
            for sx in (1, -1):
                coil(k, (sx * .20, .30, .06), .48, .12, 4)
        return
    if base == "queen":  # Prime Executor: four blades
        r, l = b.hand(0, .24, -.30, -.06), b.hand(1, .24, -.30, -.06)
        for i, sx in SIDES:
            p = (r, l)[i]
            arm(k, b, i, p, .066)
            with k.whole(), k.at(p, rx=62, ry=sx * 16):
                k.box((.12, .12, .14), (0, 0, .02), A, bevel=.03)
                k.plate([(-.06, .08), (.06, .08), (.10, .36), (.02, .80), (-.05, .40)], .04, "Steel", r=(0, 0, 90))
                k.plate([(.05, .10), (.075, .10), (.115, .36), (.035, .78), (.085, .36)], .05, G, r=(0, 0, 90))
            root = b.chest + Vector((sx * .18, .28, .12))
            tip = b.neck + Vector((sx * .56, .02, .42))
            limb(k, [root, b.neck + Vector((sx * .50, .34, .16)), tip], .048)
            with k.whole(), k.at(tip, rx=28, ry=sx * 26):
                k.plate([(-.05, 0), (.05, 0), (.085, .30), (.01, .68), (-.05, .32)], .035, "Steel", r=(0, 0, 90))
                k.plate([(.04, .02), (.06, .02), (.095, .30), (.02, .66), (.07, .30)], .045, G, r=(0, 0, 90))
        return
    if base == "king":  # Piston Regent: two fists like steam hammers
        r, l = b.hand(0, .24, -.18, .02), b.hand(1, .24, -.26, -.20)
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, .085)
            with k.whole(), k.at(p, rx=90):
                k.lathe([(.13, -.18), (.16, -.12), (.16, .08), (.12, .10)], M, seg=14)
                k.cyl(.075, .075, .20, (0, 0, .08), "Steel", seg=10)
                k.box((.32, .32, .20), (0, 0, .34), "Team", bevel=.06)
                k.box((.34, .34, .06), (0, 0, .44), A, bevel=.02)
                k.ring(.165, .03, (0, 0, -.06), G, seg=14, h=.03)
        with b.on_chest(k):
            for sx in (1, -1):  # chimneys
                k.lathe([(.075, 0), (.065, .30), (.085, .36), (.085, .44)], S, (sx * .20, .32, .12), (-10, sx * 8, 0), 12)
                k.cyl(.06, .06, .02, (sx * .26, .395, .55), G, (-10, sx * 8, 0), 10)
        return
    # Saw Drone
    arm(k, b, 0, r, .070)
    saw(k, r + Vector((0, -.22, .04)), .27, 0, 0)
    k.box((.10, .26, .08), r + Vector((.09, -.10, .02)), A, bevel=.02)
    arm(k, b, 1, l, .070)
    saw(k, l + Vector((0, -.18, .02)), .20, 0, 0)
    k.box((.09, .22, .07), l + Vector((-.08, -.08, .02)), A, bevel=.02)
    with b.on_chest(k):
        for sx in (1, -1):
            jet(k, (sx * .15, .36, -.04), .95, 160)


@part_of("weapon", True)
def slab(k, p, w, h, rz=0, rx=0):
    """Riveted shield."""
    with k.whole(), k.at(p, rx, 0, rz):
        k.plate([(-w, -h * .82), (-w * .72, -h), (w * .72, -h), (w, -h * .82), (w, h * .82), (w * .72, h), (-w * .72, h), (-w, h * .82)], .10, M, bevel=.03)
        k.plate([(-w * .76, -h * .78), (w * .76, -h * .78), (w * .76, h * .78), (-w * .76, h * .78)], .15, "Team", bevel=.02)
        for q in (.42, -.42):
            k.box((w * 1.9, .17, h * .12), (0, 0, h * q), A, bevel=.012)
        k.gear(w * .42, .20, (0, 0, 0), S, teeth=10)
        k.cyl(w * .24, w * .24, .04, (0, -.09, 0), G, (90, 0, 0), 12)
        for x in (-.86, .86):
            for y in (-.74, 0, .74):
                k.cyl(.026, .022, .03, (x * w, -.05, y * h), "Gold", (90, 0, 0), 7)


@part_of("weapon")
def tanker(k, b, base):
    w = b.w
    r, l = b.hand(0, .10, -.36, -.12), b.hand(1, -.02, -.40, -.20)
    if base == "bishop":  # Field Savant: a dome of hexagons
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p)
            k.ball(.08, p + Vector((0, -.08, .04)), G, 1)
        for row, (zz, rad, n, tilt) in enumerate(((.46, .74, 7, .10), (.92, .72, 7, .26))):
            for i in range(n):
                a = math.radians(-90 + (i - (n - 1) / 2) * 34 + (17 if row else 0))
                if math.sin(a) > .35:
                    continue
                hexplate(k, (math.cos(a) * rad, math.sin(a) * rad, b.z + zz), .20, (math.cos(a), math.sin(a), tilt), "Glass" if (i + row) % 3 else "Team", M)
        with b.on_chest(k):
            coil(k, (0, .32, .06), .50, .14, 4)
        return
    if base == "queen":  # Prime Defender: four doors on arms
        for i, sx in SIDES:
            p = b.hand(i, .06, -.40, -.22)
            arm(k, b, i, p, .066)
            slab(k, p + Vector((sx * .06, -.12, -.06)), .21, .46, sx * 18)
            root = b.chest + Vector((sx * .18, .28, .06))
            q = b.chest + Vector((sx * .64, .16, .02))
            limb(k, [root, b.chest + Vector((sx * .50, .38, .22)), q], .045)
            slab(k, q + Vector((sx * .08, 0, -.04)), .20, .42, sx * 82)
        return
    arm(k, b, 0, r, .075)
    if base == "king":  # Armoured Regent: plate upon plate
        arm(k, b, 1, l, .080)
        slab(k, l + Vector((-.06, -.14, -.06)), .34, .66, -10)
        with k.at(r, rx=70):
            horseshoe(k, (0, 0, .22), .90)
        for i, sx in SIDES:
            p = b.sh[i]
            for q in range(3):
                with k.at((p.x + sx * (.05 + q * .08), p.y, p.z + .20 - q * .12), 0, sx * (12 + q * 20)):
                    k.box((.36, .44, .06), (0, 0, 0), ("Team", M, "Team")[q], bevel=.025)
                    k.box((.05, .46, .075), (sx * .17, 0, 0), A, bevel=.015)
        with b.on_chest(k):
            for q in range(3):
                k.box((.56 - q * .10, .05, .30), (0, (.44 + q * .02) * w, .24 - q * .24), ("Team", M, "Team")[q], (-10, 0, 0), .03)
        return
    arm(k, b, 1, l, .070)  # Plate Drone
    slab(k, l + Vector((-.04, -.14, -.06)), .28, .50, -8)
    with k.at(r, rx=78):
        horseshoe(k, (0, 0, .20), .72)
    with b.on_chest(k):
        slab(k, (0, .44 * w, .0), .22, .28, 180)


# --- Knights

@part_of("head", True)
def prow(k, p, s=1.0, rx=0):
    """The horse-like bow of a strider, looking along -Y."""
    with k.at(p, rx, 0, 0, s):
        k.plate([(-.52, -.02), (-.46, -.20), (-.20, -.22), (.10, -.30), (.26, -.10), (.22, .20), (.02, .26), (-.24, .14)], .26, "Team", (0, 0, 0), (0, 0, 90), .05)
        k.box((.30, .20, .10), (0, -.40, -.12), M, (8, 0, 0), .03)
        for sx in (1, -1):
            optic(k, (sx * .145, -.16, .02), .055, sx * 78)
            k.lathe([(.05, 0), (.055, .06), (.004, .26)], A, (sx * .09, .08, .20), (-12, sx * 10, 0), 8)
        for i in range(4):  # mane of cooling fins
            k.box((.05, .16, .24), (0, .14 + i * .075, .20 - i * .13), A, (-34 - i * 10, 0, 0), .015)


@part_of("torso")
def pilot(k, z, y, role):
    """Rider from the hips up, plugged into the machine."""
    b = Body(z - .40, .90, 1.0, lean={"supporter": 3, "archer": 10, "fighter": 18, "tanker": 6}[role], twist=POSE[role]["twist"] * .5)
    lift = Vector((0, y - b.hip.y, z + .06 - b.hip.z))
    for v in [b.hip, b.waist, b.chest, b.neck] + b.sh + b.hips:
        v += lift
    k.lathe([(.27, -.06), (.27, .02), (.17, .10), (.13, .18)], S, (0, y, z), seg=14)
    barrel(k, b, 1.0)
    shoulders(k, b, 1.12 if role == "tanker" else 1.0)
    with b.on_head(k):
        head(k, "knight", role)
    return b


@part_of("mount")
def strider(k, z, heavy=1.0, legs=((-.92, -1), (.04, 1), (1.10, 1))):
    """Six-legged machine, 3.3 long. The deck is at z + 1.06."""
    k.box((.50 * heavy, 2.10, .30), (0, .16, z + .86), M, bevel=.09)
    k.box((.36, 1.90, .16), (0, .16, z + .66), S, bevel=.05)
    for sx in (1, -1):
        k.box((.08, 1.50, .24), (sx * .27 * heavy, .20, z + .90), "Team", bevel=.03)
        k.box((.09, 1.52, .05), (sx * .28 * heavy, .20, z + .76), A, bevel=.015)
        for y, bend in legs:
            hip = Vector((sx * .30 * heavy, y * .82 + .06, z + .82))
            knee = Vector((sx * .62, y + bend * .10, z + .98))
            foot = Vector((sx * .66, y + bend * .30 - .04, z + .12))
            limb(k, [hip, knee, foot], .068 * heavy)
            k.lathe([(.12, -.12), (.10, -.05), (.05, .02)], A, foot, seg=10)
    k.gear(.22, .08, (0, .16, z + .52), "Gold", (90, 0, 0), 12)
    limb(k, [(0, -.78, z + .92), (0, -1.06, z + 1.28)], .13)
    prow(k, (0, -1.24, z + 1.46), 1.0, 6)
    return z + 1.02


@part_of("torso")
def courier(k):
    """Courier Strider: two long legs and a satchel."""
    z = plinth(k, .76)
    for sx in (1, -1):
        hip = Vector((sx * .20, .10, z + 1.04))
        knee = Vector((sx * .32, .40 - .04 * sx, z + .66))
        foot = Vector((sx * .28, -.02 - .20 * sx, z + .10))
        with k.kind("legs"):
            limb(k, [hip, knee, foot], .062)
            k.box((.15, .36, .07), foot + Vector((0, -.06, -.065)), A, bevel=.02)
    k.lathe([(.10, -.40), (.25, -.24), (.28, .06), (.18, .32), (.08, .38)], "Team", (0, .04, z + 1.16), (90, 0, 0), 16)
    k.ring(.275, .04, (0, .04, z + 1.16), M, (90, 0, 0), 16, h=.06)
    for sx in (1, -1):
        k.box((.14, .40, .32), (sx * .34, .12, z + 1.10), "Leather", (0, sx * 5, 0), .04)
        k.box((.16, .42, .12), (sx * .345, .12, z + 1.22), "Paper", (0, sx * 5, 0), .03)
        k.cyl(.035, .035, .03, (sx * .42, .12, z + 1.16), "Gold", (0, 90 * sx, 0), 9)
    limb(k, [(0, -.26, z + 1.24), (0, -.40, z + 1.62)], .085)
    prow(k, (0, -.48, z + 1.80), .86, 4)
    k.box((.32, .34, .26), (0, .22, z + 1.52), "Wood", (0, 0, 8), .03)
    k.box((.24, .24, .18), (.02, .22, z + 1.74), "Paper", (0, 0, -14), .03)
    k.cyl(.014, .010, .62, (-.14, .34, z + 1.40), D, seg=5)
    k.drape([[(-.14 - .10 * j, .34 + .10 * j + .03 * (j % 2), z + 2.00 - .12 * i) for j in range(4)] for i in range(2)], "Team", .02)
    for sx in (1, -1):
        jet(k, (sx * .14, .46, z + 1.02), .72, 118)


@part_of("weapon")
def knight(k, role):
    if role == "supporter":
        return courier(k)
    z = big_plinth(k, 1, 2)
    if role == "archer":  # Rail Strider: the gun is as long as the machine
        deck = strider(k, z, .94)
        b = pilot(k, deck, .34, role)
        with k.at((.46, -.10, z + 1.42), rx=-3):
            k.box((.24, .70, .26), (0, .60, 0), A, bevel=.05)
            for q in (1, -1):
                k.box((.10, 2.20, .055), (0, -.44, q * .095), "Steel", bevel=.015)
            k.box((.05, 2.10, .07), (0, -.42, 0), G, bevel=.01)
            for i in range(6):
                k.box((.17, .10, .30), (0, -1.36 + i * .34, 0), M if i % 2 else "Team", bevel=.025)
            k.cyl(.07, .07, .50, (0, .72, .20), S, (90, 0, 0), 10)
            k.cyl(.055, .055, .02, (0, .215, .20), G, (90, 0, 0), 10)
        for sx in (1, -1):
            coil(k, (sx * .16, 1.08, z + 1.00), .42, .13, 4)
        r, l = b.hand(0, .04, -.34, -.12), b.hand(1, .04, -.40, -.20)
    elif role == "fighter":  # Rocket Strider: aimed, not steered
        deck = strider(k, z, 1.0)
        b = pilot(k, deck, .16, role)
        for sx in (1, -1):
            with k.at((sx * .34, 1.10, z + 1.22), rx=-82):
                k.lathe([(.05, -.62), (.16, -.40), (.20, -.10), (.20, .24), (.14, .34), (.21, .52)], "Team" if sx > 0 else "Team", seg=16)
                k.ring(.20, .04, (0, 0, .10), A, seg=16, h=.08)
                k.ring(.20, .04, (0, 0, -.12), M, seg=16, h=.05)
                k.lathe([(.17, .46), (.12, .62), (.004, .90)], G, seg=12)
                for i in range(3):
                    a = math.tau * i / 3 + .5
                    k.plate([(.0, .06), (.18, .30), (.18, .44), (.0, .34)], .03, A, (math.cos(a) * .19, math.sin(a) * .19, 0), (0, 0, math.degrees(a)), .008)
        r, l = b.hand(0, .16, -.34, .02), b.hand(1, .04, -.42, -.18)
        with k.whole(), k.at(r, rx=78, ry=2):  # drill lance
            k.cyl(.05, .06, .70, (0, 0, -.40), S, seg=9)
            k.lathe([(.08, .28), (.17, .34), (.15, .46), (.09, .86), (.004, 1.30)], "Steel", seg=14)
            for i in range(4):
                k.ring(.155 - i * .03, .025, (0, 0, .48 + i * .18), A, (0, 10, 0), 14, h=.03)
            k.ring(.12, .04, (0, 0, .30), G, seg=12, h=.03)
    else:  # Magnet Strider: pulls the enemy out of line
        deck = strider(k, z, 1.12)
        b = pilot(k, deck, .22, role)
        limb(k, [(0, .92, z + 1.04), (0, 1.12, z + 1.70), (0, .62, z + 2.20)], .12)
        with k.at((0, .40, z + 2.26), rx=78):
            horseshoe(k, (0, 0, .10), 1.60)
        for i in range(3):
            k.ring(.18 + .07 * i, .02, (0, -.34 - i * .14, z + 2.16 - i * .03), G, (84, 0, 0), 20, h=.02)
        for sx in (1, -1):
            slab(k, (sx * .60, -.44, z + 1.12), .30, .34, sx * 84)
            slab(k, (sx * .60, .76, z + 1.12), .30, .34, sx * 84)
        r, l = b.hand(0, .10, -.36, -.12), b.hand(1, .0, -.38, -.18)
        slab(k, l + Vector((-.08, -.12, -.04)), .22, .36, -16)
    arm(k, b, 0, r)
    arm(k, b, 1, l)


# --- Rooks

@part_of("head", True)
def merlons(k, z, hx, hy, n=3, s=.22, y0=0):
    with k.whole():
        for i in range(n):
            for j in range(n):
                if i in (0, n - 1) or j in (0, n - 1):
                    k.box((s, s, s * 1.1), ((i / (n - 1) * 2 - 1) * hx, y0 + (j / (n - 1) * 2 - 1) * hy, z), "Team", bevel=.03)


@part_of("torso")
def recycler(k):
    """Recycler Unit: eats wrecks at the front, hands out parts at the back."""
    z = big_plinth(k, 2, 2)
    for sx in (1, -1):  # tracks
        with k.kind("wheel"):
            k.plate([(-1.30, 0), (1.30, 0), (1.58, .28), (1.40, .58), (-1.40, .58), (-1.58, .28)], .46, D, (sx * 1.24, 0, z), (0, 0, 90), .05)
            for i in range(12):
                k.box((.50, .10, .05), (sx * 1.24, -1.28 + i * .233, z + .60), S, bevel=.01)
            for i in range(5):
                y = -1.12 + i * .56
                k.gear(.21, .08, (sx * 1.50, y, z + .29), A if i % 2 else M, (0, 0, 90), 10)
                k.cyl(.07, .07, .05, (sx * 1.53, y, z + .29), G, (0, 90 * sx, 0), 9)
    k.box((1.90, 2.50, .50), (0, .16, z + .72), M, bevel=.10)
    # Crusher mouth
    k.box((1.56, .50, .20), (0, -1.38, z + .34), A, (-16, 0, 0), .05)
    for q in (0, 1):
        with k.whole():
            k.lathe([(.20, -.66), (.20, .66)], S, (0, -1.24, z + .66 + q * .46), (0, 90, 0), 12)
            for i in range(8):
                for t in range(5):
                    a = math.tau * (t + (i % 2) * .5) / 5
                    k.cyl(.075, 0, .15, (-.58 + i * .165, -1.24 + math.cos(a) * .17, z + .66 + q * .46 + math.sin(a) * .17), "Steel", (90 - math.degrees(a) - 180, 0, 0), 5)
    k.box((1.60, .22, .26), (0, -1.18, z + 1.44), "Team", bevel=.06)
    for sx in (1, -1):
        k.box((.20, .56, 1.06), (sx * .80, -1.10, z + .96), "Team", bevel=.05)
    # Hopper full of scrap
    k.lathe([(.60, 0), (.66, .10), (.98, .62), (1.00, .72), (.90, .72)], "Team", (0, -.16, z + .98), (0, 0, 45), 6)
    for i, (x, y, r, m) in enumerate(((-.30, -.40, .30, "Gold"), (.34, -.30, .26, M), (.02, .16, .32, A), (-.42, .14, .22, "Steel"), (.44, .20, .22, "Gold"))):
        k.gear(r, .10, (x, y, z + 1.72 + (i % 2) * .06), m, (50 + i * 24, 20 * i, 0), 10)
    k.box((.30, .30, .30), (.05, -.42, z + 1.76), "Steel", (30, 20, 40), .04)
    # Keep with the crane
    k.box((.94, .72, 1.00), (0, 1.02, z + 1.42), "Team", taper=.94, bevel=.07)
    k.box((1.08, .86, .14), (0, 1.02, z + 1.96), M, bevel=.04)
    merlons(k, z + 2.14, .40, .30, 3, .22, 1.02)
    optic(k, (0, .66, z + 1.70), .13)
    limb(k, [(-.72, .92, z + 1.10), (-1.10, .70, z + 2.10), (-.86, -.50, z + 2.56)], .12)
    k.tube([(-.86, -.50, z + 2.56), (-.86, -.50, z + 2.24)], .02, D, 6)
    grab(k, (-.86, -.50, z + 2.20), 1.35, (0, 0, -1), 4)
    for sx in (1, -1):
        k.lathe([(.12, 0), (.10, .60), (.14, .66), (.14, .78)], S, (sx * .74 + .0, 1.24, z + .96) if sx > 0 else (-.40, 1.52, z + .96), seg=12)
    k.cyl(.10, .10, .03, (.74, 1.24, z + 1.74), G, seg=12)


@part_of("torso")
def missile_tower(k):
    """Missile Tower: tall, thin and full."""
    z = plinth(k, .78)
    for i in range(4):
        a = math.tau * (i + .5) / 4
        c, s = math.cos(a), math.sin(a)
        with k.kind("legs"):
            limb(k, [(c * .24, s * .24, z + .62), (c * .52, s * .52, z + .56), (c * .60, s * .60, z + .12)], .060)
            k.lathe([(.12, -.12), (.10, -.04), (.05, .02)], A, (c * .60, s * .60, z + .12), seg=10)
    k.lathe([(.18, z + .34), (.30, z + .46), (.32, z + .66), (.26, z + .74)], M, seg=16)
    k.lathe([(.10, z + .22), (.16, z + .36)], G, seg=12)
    k.box((.46, .46, .84), (0, 0, z + 1.12), "Team", taper=.94, bevel=.06)
    for r in range(4):
        with k.at(rz=90 * r):
            k.box((.07, .07, .86), (.22, -.22, z + 1.12), A, bevel=.015)
            if r % 2 == 0:
                for j in range(3):
                    k.cyl(.075, .075, .03, (0, -.225, z + .86 + j * .26), S, (90, 0, 0), 10)
                    missile(k, (0, -.17, z + .86 + j * .26), .86)
    k.lathe([(.24, z + 1.54), (.36, z + 1.60), (.36, z + 1.68), (.20, z + 1.72)], M, seg=16)
    for sx in (1, -1):
        pod(k, (sx * .42, -.02, z + 1.90), 2, 3, .86, -14)
    k.box((.34, .32, .44), (0, 0, z + 1.90), S, bevel=.05)
    optic(k, (0, -.17, z + 1.92), .10)
    with k.at((0, 0, z + 2.14)):
        crest(k, "rook", "Team", .92)
    k.cyl(.012, .010, .44, (0, .10, z + 2.20), D, seg=5)
    k.lathe([(.02, 0), (.08, .03), (.13, .08), (.12, .08)], A, (0, .10, z + 2.62), (50, 0, 0), 12)


@part_of("legs")
def golem_legs(k, z, x, y, r, top, stance=1.0):
    for sx in (1, -1):
        hip = Vector((sx * x * .62, y, top))
        knee = Vector((sx * x * stance, y - .26, z + (top - z) * .52))
        foot = Vector((sx * x * stance, y + .04, z + .20))
        limb(k, [hip, knee, foot], r)
        k.box((r * 3.6, r * 5.0, .22), foot + Vector((0, -.08, -.09)), A, bevel=.05)
        k.box((r * 2.6, r * 1.2, .14), foot + Vector((0, -.08 - r * 2.5, -.10)), M, bevel=.03)
        k.box((r * 2.5, r * .9, r * 3.2), knee + Vector((0, -r * 1.3, .02)), "Team", (-6, 0, 0), .04)


@part_of("torso")
def piston_golem(k):
    """Piston Golem: two steam hammers with a tower between them."""
    z = big_plinth(k, 2, 2)
    golem_legs(k, z, .74, .34, .22, z + 1.16)
    k.box((1.10, .80, .34), (0, .34, z + 1.20), S, bevel=.09)
    k.box((1.62, 1.16, 1.06), (0, .22, z + 1.80), "Team", taper=(1.14, 1.08), bevel=.16)
    k.gear(.42, .12, (0, -.40, z + 1.80), A, teeth=14)
    k.lathe([(.27, .06), (.22, .16), (.01, .22)], G, (0, -.40, z + 1.80), (90, 0, 0), 18)
    for sx in (1, -1):
        k.box((.16, 1.24, .90), (sx * .56, .22, z + 1.80), M, bevel=.04)
        for i in range(4):
            k.ball(.045, (sx * .56, -.42, z + 1.48 + i * .22), "Gold", 1)
    k.box((1.20, 1.04, .16), (0, .22, z + 2.40), M, bevel=.05)
    k.box((.70, .66, .36), (0, .14, z + 2.60), "Team", bevel=.06)
    k.box((.50, .10, .12), (0, -.20, z + 2.62), G, bevel=.02)
    merlons(k, z + 2.88, .28, .26, 3, .20, .14)
    for sx in (1, -1):  # arms: cylinder, rod and hammer
        sh = Vector((sx * 1.12, .18, z + 2.08))
        with k.kind("shoulder"):
            k.ball(.40, sh, M, 1)
            k.ring(.39, .07, sh, A, (0, 90, 0), 16, h=.12)
        el = Vector((sx * 1.40, .22, z + 1.42))
        limb(k, [sh, el], .20)
        with k.kind("weapon", el, True), k.at(el, rx=112 if sx > 0 else 128):
            k.lathe([(.26, -.36), (.32, -.28), (.32, .34), (.25, .40)], "Team", seg=16)
            k.ring(.32, .05, (0, 0, -.12), M, seg=16, h=.09)
            k.ring(.32, .05, (0, 0, .20), M, seg=16, h=.09)
            k.cyl(.15, .15, .60, (0, 0, .34), "Steel", seg=14)
            k.ring(.20, .05, (0, 0, .42), G, seg=14, h=.05)
            k.box((.68, .68, .38), (0, 0, 1.06), M, bevel=.10)
            k.box((.72, .72, .12), (0, 0, 1.24), A, bevel=.04)
            for i in range(4):
                a = math.tau * i / 4 + .785
                k.cyl(.05, .05, .74, (math.cos(a) * .24, math.sin(a) * .24, .26), S, seg=8)
        k.lathe([(.15, 0), (.12, .60), (.17, .68), (.17, .82)], S, (sx * .46, .92, z + 1.96), (-12, sx * 6, 0), 14)
        k.cyl(.13, .13, .03, (sx * .55, 1.09, z + 2.76), G, (-12, sx * 6, 0), 12)
    k.box((1.00, .40, .80), (0, .92, z + 1.76), S, bevel=.07)
    k.gear(.28, .10, (0, 1.14, z + 1.76), "Gold", teeth=12)


@part_of("torso")
def bulkhead(k):
    """Bulkhead Golem: a vault door that walks."""
    z = big_plinth(k, 2, 1)
    golem_legs(k, z, .84, .24, .17, z + .84, 1.0)
    k.box((2.30, .52, .30), (0, .26, z + .90), S, bevel=.07)
    k.box((2.70, .46, 1.40), (0, .16, z + 1.34), "Team", bevel=.10)
    k.box((2.90, .56, .16), (0, .16, z + 2.06), M, bevel=.05)
    k.box((2.90, .56, .16), (0, .16, z + .66), M, bevel=.05)
    for sx in (1, -1):
        k.box((.18, .60, 1.52), (sx * 1.38, .16, z + 1.36), M, bevel=.05)
        for i in range(3):  # locking bolts
            k.cyl(.075, .075, .20, (sx * 1.44, .16, z + .92 + i * .44), "Steel", (0, 90 * sx, 0), 12)
    # The round door
    door(k, z)
    for x in (-1.05, 1.05):
        optic(k, (x, -.08, z + 1.78), .10)
        for i in range(3):
            k.box((.36, .05, .05), (x, -.09, z + .92 + i * .12), S, bevel=.01)
    with k.whole(), k.kind("head"):
        for i in range(7):
            k.box((.24, .34, .26), (-1.20 + i * .40, .16, z + 2.26), "Team", bevel=.035)
    for sx in (1, -1):  # short arms with magnets behind the wall's edge
        limb(k, [(sx * 1.46, .20, z + 1.62), (sx * 1.66, .06, z + 1.22), (sx * 1.60, -.38, z + 1.06)], .11)
        with k.at((sx * 1.60, -.40, z + 1.06), rx=90):
            horseshoe(k, (0, 0, .20), .74)
        k.lathe([(.10, 0), (.085, .40), (.12, .46), (.12, .56)], S, (sx * .70, .50, z + 1.66), (-8, 0, 0), 12)
        k.cyl(.09, .09, .02, (sx * .70, .575, z + 2.22), G, (-8, 0, 0), 12)


@part_of("weapon", True)
def door(k, z):
    """The round door of the vault with its wheel lock."""
    k.lathe([(.74, 0), (.78, .05), (.78, .12), (.66, .18), (.62, .15), (.30, .15)], M, (0, -.06, z + 1.34), (90, 0, 0), 28)
    k.lathe([(.60, .10), (.56, .17), (.01, .19)], A, (0, -.06, z + 1.34), (90, 0, 0), 28)
    for i in range(8):
        a = math.tau * i / 8
        k.box((.10, .12, .24), (math.cos(a) * .70, -.22, z + 1.34 + math.sin(a) * .70), "Steel", (0, 90 - math.degrees(a), 0), .02)
    with k.whole():  # wheel lock
        k.ring(.30, .05, (0, -.38, z + 1.34), "Gold", (90, 0, 0), 24, h=.05)
        for i in range(3):
            k.box((.05, .05, .58), (0, -.38, z + 1.34), "Gold", (0, 60 * i, 0), .01)
    k.lathe([(.12, .18), (.10, .38), (.01, .40)], G, (0, -.06, z + 1.34), (90, 0, 0), 14)


SPECIAL = {"supporter": recycler, "archer": missile_tower, "fighter": piston_golem, "tanker": bulkhead}


def hero(k, base, role):
    if base == "rook":
        SPECIAL[role](k)
    elif base == "knight":
        knight(k, role)
    else:
        foot_hero(k, base, role)


ALL = make_all(hero)
