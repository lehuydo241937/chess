"""Shared pieces of hero anatomy, on the skeleton that `rig` moves. The crest keeps the chess
piece readable."""
from kit import *

BASES = ["pawn", "rook", "knight", "bishop", "queen", "king"]
ROLES = ["supporter", "archer", "fighter", "tanker"]
SIDES = ((0, 1), (1, -1))  # (index, sign): the side of +x first


@part_of("head", True)
def crest(k, base, mat="Team", s=1.0, trim="Gold"):
    """Chess emblem worn on top of the head; origin is the top of the head."""
    with k.at(s=s):
        if base == "pawn":
            k.lathe([(.075, -.05), (.10, -.01), (.085, .02), (.045, .045), (.04, .075)], trim, seg=16)
            k.ball(.088, (0, 0, .135), mat)
            k.lathe([(.028, .19), (.034, .215), (.012, .25), (.002, .27)], trim, seg=12)
        elif base == "rook":
            k.lathe([(.155, -.06), (.17, .0), (.185, .03), (.225, .09), (.225, .13)], mat, seg=24)
            k.torus(.178, .016, (0, 0, .015), trim)
            for i in range(7):
                a = math.tau * i / 7
                k.box((.075, .115, .12), (math.cos(a) * .195, math.sin(a) * .195, .165), mat, (0, 0, math.degrees(a)), .015)
            with k.cut():
                k.cyl(.15, .15, .2, (0, 0, .10), "Dark", seg=24)
        elif base == "knight":
            horse_crest(k, mat, trim)
        elif base == "bishop":
            k.lathe([(.135, -.05), (.155, .0), (.15, .03), (.175, .11), (.170, .20), (.125, .33), (.055, .43), (.015, .46)], mat, seg=24)
            k.torus(.158, .019, (0, 0, .005), trim)
            k.box((.026, .02, .36), (0, -.158, .19), trim, (-14, 0, 0), .006)
            k.box((.13, .02, .026), (0, -.166, .19), trim, (-10, 0, 0), .006)
            k.ball(.034, (0, 0, .48), trim)
            with k.cut():
                k.box((.026, .40, .22), (.075, -.02, .33), "Dark", (0, 34, 0), 0)
        elif base == "queen":
            k.torus(.165, .024, (0, 0, .0), trim)
            k.shell(.19, -10, 14, thick=.022, mat=mat, loc=(0, 0, .035))
            for i in range(8):
                a = math.tau * (i + .5) / 8
                with k.at((math.cos(a) * .172, math.sin(a) * .172, .04), 0, 14, math.degrees(a)):
                    k.lathe([(.046, 0), (.036, .07), (.014, .155), (.010, .17)], mat, seg=10)
                    k.ball(.021, (0, 0, .185), trim)
            k.ball(.115, (0, 0, .03), "Dark", s=(1, 1, .8))
            k.ball(.040, (0, 0, .135), trim)
        elif base == "king":
            k.torus(.180, .028, (0, 0, .0), trim)
            k.torus(.180, .016, (0, 0, .07), trim)
            k.lathe([(.172, -.03), (.176, .07), (.195, .13), (.18, .20), (.11, .245), (.03, .25)], mat, seg=28)
            for i in range(4):
                a = math.tau * (i + .5) / 4
                k.tube([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((.185, .06), (.222, .15), (.17, .245), (.05, .275))], .017, trim, 8)
            for i in range(8):
                a = math.tau * i / 8
                k.ball(.020, (math.cos(a) * .198, math.sin(a) * .198, .035), "Red" if i % 2 else trim)
            k.ball(.036, (0, 0, .285), trim)
            k.plate([(-.018, 0), (.018, 0), (.026, .075), (.085, .062), (.085, .125), (.026, .112), (.032, .19), (-.032, .19), (-.026, .112), (-.085, .125), (-.085, .062), (-.026, .075)], .042, trim, (0, 0, .30), bevel=.008)


def horse_crest(k, mat, trim):
    """A small horse's head looking ahead, with a combed mane."""
    k.lathe([(.10, -.05), (.115, -.01), (.09, .02)], trim, seg=16)
    k.tube([(0, .03, -.02), (0, .06, .10), (0, .035, .22), (0, -.04, .30)], [.085, .076, .064, .058], mat, 14)
    k.ball(.066, (0, -.055, .30), mat, s=(.85, 1.1, 1))
    k.tube([(0, -.07, .30), (0, -.15, .245), (0, -.215, .19)], [.054, .043, .034], mat, 12)
    for sx in (1, -1):
        k.cyl(.020, .002, .075, (sx * .032, -.01, .345), mat, (-8, sx * 12, 0), 8)
        k.ball(.012, (sx * .050, -.095, .315), "Dark")
    for i in range(7):
        t = i / 6
        k.box((.030, .062, .072), (0, .125 - .10 * t * t, .06 + .275 * t), trim, (22 + 50 * t * t, 0, 0), .010)


def ik(a, b, bone, hint):
    """Middle joint of a limb whose two bones are `bone` long, bending towards `hint`."""
    a, b, hint = Vector(a), Vector(b), Vector(hint)
    way = b - a
    d = way.length
    if d >= bone * 2 or d < 1e-5:
        return (a + b) / 2
    way /= d
    side = (hint - way * hint.dot(way)).normalized()
    return (a + b) / 2 + side * math.sqrt(bone * bone - d * d / 4)


class Body:
    """Joints of a posed humanoid that faces -Y. w is girth, h is height."""

    def __init__(self, k, z, w, h, lean=5, step=.08, spread=.20, crouch=0.0, twist=0, root="root", raised=None):
        self.k, self.z, self.w, self.h, self.lean, self.twist = k, z, w, h, lean, twist
        a = math.radians(lean)
        self.up = Vector((0, -math.sin(a), math.cos(a)))
        self.hip = Vector((0, .04, z + (.53 - .13 * crouch) * h)) + (raised or Vector())
        self.waist = self.hip + self.up * .10 * h
        self.chest = self.hip + self.up * .31 * h
        self.neck = self.hip + self.up * .52 * h
        t = math.radians(twist)
        self.side = Vector((math.cos(t), math.sin(t), 0))
        self.sh = [self.neck - self.up * .085 * h + self.side * sx * .315 * w for _, sx in SIDES]
        self.feet = [Vector((sx * spread * w, -sx * step, z)) for _, sx in SIDES]
        self.hips = [self.hip + Vector((sx * .12 * w, 0, -.01)) for _, sx in SIDES]
        k.bone("hips", self.hip, root)
        k.bone("chest", self.waist, "hips")
        k.bone("head", self.neck + self.up * .02 * h, "chest")
        k.acts.setdefault("body", "biped")

    @contextlib.contextmanager
    def on_chest(self, k=None):
        k = self.k
        c = self.chest
        with k.on("chest"), k.at((c.x, c.y, c.z), rx=self.lean, rz=self.twist):
            if k.now()[0] == "weapon":  # what is not in the hands is on the back
                with k.kind("gear"):
                    yield
            else:
                yield

    @contextlib.contextmanager
    def on_hips(self):
        with self.k.on("hips"), self.k.at(self.hip, rx=self.lean * .4, rz=self.twist * .5):
            yield

    @contextlib.contextmanager
    def on_head(self, k=None, s=None):
        n = self.neck + self.up * .030 * self.h
        with self.k.on("head"), self.k.at((n.x, n.y - .02, n.z), rx=self.lean * .3, rz=self.twist * .4, s=(s or self.w) * .92):
            yield

    def hand(self, i, x, y, z):
        """A hand position measured from the shoulder, x outwards, scaled with the body."""
        s = self.sh[i]
        return Vector((s.x + (1, -1)[i] * x * self.w, s.y + y * self.w, s.z + z * self.w))


POSE = {
    "supporter": dict(lean=2, step=.05, spread=.17, crouch=.0, twist=0),
    "archer": dict(lean=5, step=.15, spread=.20, crouch=.25, twist=-16),
    "fighter": dict(lean=14, step=.20, spread=.25, crouch=.45, twist=14),
    "tanker": dict(lean=6, step=.09, spread=.27, crouch=.40, twist=-6),
}
SIZE = {"pawn": (.90, 1.00), "bishop": (.92, 1.16), "queen": (.96, 1.24), "king": (1.08, 1.28)}


def pose(k, z, base, role, **more):
    w, h = SIZE[base]
    if role == "tanker":
        w *= 1.07
    return Body(k, z, w, h, **{**POSE[role], **more})


def leg_joints(k, b):
    """Bones of both legs with the ankles above the feet. Returns [(hip, knee, ankle)]."""
    out = []
    for i, sx in SIDES:
        ankle = b.feet[i] + Vector((0, .035 * b.w, .115 * b.w))
        knee = ik(b.hips[i], ankle, .268 * b.h, (sx * .28, -1, 0))
        k.bone("leg%d" % i, b.hips[i], "hips")
        k.bone("shin%d" % i, knee, "leg%d" % i)
        k.bone("foot%d" % i, ankle, "shin%d" % i)
        out.append((b.hips[i], knee, ankle))
    return out


def arm_joints(k, b, i, hand, hint=None):
    """Bones of one arm. Returns (shoulder, elbow, hand)."""
    hand = Vector(hand)
    e = ik(b.sh[i], hand, .295 * b.w, hint or ((1, -1)[i] * .7, .5, -.8))
    k.bone("arm%d" % i, b.sh[i], "chest")
    k.bone("fore%d" % i, e, "arm%d" % i)
    k.bone("hand%d" % i, hand, "fore%d" % i)
    k.tips.append(hand)
    return b.sh[i], e, hand


def quad_joints(k, i, hip, foot, bone, pole=1, size=1.0, hang="barrel"):
    """Bones of one leg of a beast that walks on its toes. Returns (hip, knee, heel, foot)."""
    hip, foot = Vector(hip), Vector(foot)
    heel = foot + Vector((0, .10, .24)) * size
    j = ik(hip, heel, bone, (0, pole, .1))
    for n, p, q in (("q%d" % i, hip, hang), ("q%db" % i, j, "q%d" % i), ("q%dc" % i, heel, "q%db" % i)):
        k.bone(n, p, q)
    return hip, j, heel, foot


def held(k):
    """The bone that carries what is being built."""
    b = k.held_by[-1]
    return b if b in k.bones else k.chains[b][-1]


def fist(k, hand, elbow, mat, rod=None, s=1.0, claws=None, open_=False):
    """A hand closed around a rod (its direction), or open. Fingers and thumb are modelled."""
    d = (Vector(hand) - Vector(elbow)).normalized()
    rod = Vector(rod) if rod else Vector((0, 0, 1))
    rod = rod.normalized() if abs(rod.normalized().dot(d)) < .97 else d.orthogonal().normalized()
    side = d.cross(rod).normalized()  # the way the fingers close
    rod = side.cross(d).normalized()
    m = Matrix((side, d, rod)).transposed().to_4x4()
    k.stack.append(k.stack[-1] @ Matrix.Translation(hand) @ m @ Matrix.Scale(s, 4))
    if open_:
        k.box((.036, .10, .105), (.004, -.01, 0), mat, bevel=.014)
        for i in range(4):
            z = (i - 1.5) * .029
            tip = (-.045 - .01 * (i % 2), .125 - .008 * abs(i - 1.5), z * 1.5)
            k.tube([(0, .03, z), (-.004, .075, z * 1.25), (-.018, .105, z * 1.4), tip], [.0165, .0155, .0135, .009], mat, 10)
            if claws:
                k.tube([tip, (tip[0] - .02, tip[1] + .03, tip[2]), (tip[0] - .05, tip[1] + .045, tip[2])], [.011, .008, .002], claws, 8)
        k.tube([(0, -.03, .045), (-.03, .0, .075), (-.05, .035, .085)], [.018, .016, .010], mat, 10)
    else:
        k.box((.058, .072, .118), (.030, -.020, 0), mat, bevel=.018)
        k.box((.028, .075, .10), (.058, -.03, 0), mat, bevel=.010)  # back of the hand
        for i in range(4):
            z = (i - 1.5) * .0295
            k.tube([(.036, .010, z), (.024, .047, z), (-.018, .052, z), (-.046, .024, z), (-.036, -.012, z), (-.012, -.020, z)], [.0165, .0168, .016, .0155, .0145, .012], mat, 10)
            k.ball(.0205, (.030, .036, z), mat)  # knuckles
            if claws:
                k.tube([(-.012, -.020, z), (.0, -.04, z), (-.012, -.07, z)], [.011, .008, .002], claws, 8)
        k.tube([(.022, -.035, .050), (-.024, -.028, .066), (-.050, .006, .048)], [.020, .0185, .014], mat, 10)
    k.stack.pop()


def cape(k, b, mat, wide=.26, flare=.50, low=.08, back=.40, z=None, folds=5, trim_mat=None, name="cape", clasp=None):
    """Heavy cloth from the shoulders down the back, in deep folds that open towards the hem."""
    w = b.w
    top = b.neck + Vector((0, .13 * w, -.045))
    end = b.z + low if z is None else z
    n, m = 14, 40
    mid = lambda t: Vector((top.x, top.y + .05 + back * w * (t ** 1.35), top.z + (end - top.z) * t))
    k.chain(name, [mid(0), mid(.3), mid(.6), mid(.85)], "chest")
    rows = []
    for i in range(n):
        t = i / (n - 1)
        half = (wide + (flare - wide) * t ** .75) * w
        p = mid(t)
        row = []
        for j in range(m):
            u = j / (m - 1) * 2 - 1
            deep = (.018 + .062 * t) * w
            fold = math.cos(u * math.pi * folds + .5 * math.sin(3 * t)) * deep + math.cos(u * 9.0 + 2 + 2 * t) * deep * .3
            hem = .035 * math.sin(u * 13 + 1) * t * t
            row.append((p.x + half * u, p.y - .20 * w * u * u * (1 - .35 * t) + fold, p.z + hem))
        rows.append(row)
    with k.kind("cloth", top, True), k.on(name):
        k.drape(rows, mat, .026)
        if trim_mat:
            k.drape([[(x, y - .006, zz + d) for x, y, zz in rows[-1]] for d in (.075, .035, -.012)], trim_mat, .038)
    with k.on("chest"), k.kind("torso", join=True):  # collar roll and clasps
        k.tube([(top.x + wide * w * 1.02 * math.sin(a), top.y + .055 - .22 * w * (1 - math.cos(a)), top.z + .012) for a in (math.radians(q) for q in range(-80, 81, 20))], [.02, .03, .034, .036, .036, .036, .034, .03, .02], mat, 10)
        if clasp:
            for sx in (1, -1):
                k.cyl(.040, .032, .022, (top.x + sx * wide * w * .98, top.y - .125 * w, top.z + .010), clasp, (72, 0, sx * 26), 14, .005)


def tabard(k, b, mat, trim_mat=None, wide=.115, ln=.40, back=False, name="tab"):
    """A strip of cloth hanging from the belt, in front or behind."""
    w = b.w
    s = 1 if back else -1
    y = b.hip.y + s * .175 * w
    z = b.hip.z - .01 * b.h
    pts = [Vector((b.hip.x, y + s * .055 * t, z - ln * b.h * t)) for t in (0, .5, 1)]
    k.chain(name, pts[:2], "hips")
    rows = []
    for i in range(10):
        t = i / 9
        half = (wide + .035 * t) * w
        rows.append([(b.hip.x + half * u, y + s * (.060 * math.sin(t * 1.5) + .022 * math.cos(u * 4.4 + .6) * (.3 + t)) - s * .04 * u * u, z - ln * b.h * t + .02 * abs(u) * t - (.03 * t * t * math.sin(u * 7))) for u in (q / 8 - 1 for q in range(17))])
    with k.kind("cloth", pts[0], True), k.on(name):
        k.drape(rows, mat, .024)
        if trim_mat:
            k.drape([[(p[0] * 1.0, p[1] + s * .006, p[2] + d) for p in rows[-1]] for d in (.055, .02, -.012)], trim_mat, .036)


@part_of("legs")
def skirt(k, z0, z1, r0, r1, n, mat, other=None, gap=.90, open_front=0, thick=.035, tilt=0, y=0.0, trim_mat=None, bone="hips"):
    """Ring of curved plates around the hips; r0 is the radius at the bottom (z0)."""
    with k.on(bone):
        for i in range(n):
            a = math.tau * (i + .5) / n - math.pi / 2
            if abs((i + .5) - n / 2) > n / 2 - open_front:
                continue
            half = math.pi / n * gap
            rows = []
            for t in (0, .25, .5, .75, 1):
                r = r1 + (r0 - r1) * t + tilt * math.sin(t * math.pi)
                rows.append([(math.cos(a + half * q) * r, y + math.sin(a + half * q) * r * .94, z1 + (z0 - z1) * t - .02 * (1 - q * q) * t) for q in (-1, -.5, 0, .5, 1)])
            with k.kind("legs", join=True):
                k.drape(rows, other if other and i % 2 else mat, thick)
                if trim_mat:
                    k.line([(p[0] * 1.015, y + (p[1] - y) * 1.015, p[2] + .016) for p in rows[-1]], .022, trim_mat)


@part_of("wheel")
def wheel(k, loc, r, wide, tyre, hub, glow=None, axis=90, name=None, lugs=16):
    """Wheel with a treaded tyre, rim, bolts and hub cap. Its axle runs along X and is a bone."""
    x, y, z = loc
    name = name or "wheel%d" % sum(b.startswith("wheel") for b in k.bones)
    k.bone(name, loc)
    k.acts.setdefault("wheels", []).append((name, r))
    with k.on(name), k.kind("wheel", loc, True), k.at(loc, 0, axis, 0):
        k.lathe([(r * .66, -wide * .46), (r * .84, -wide * .5), (r * .96, -wide * .36), (r * .97, wide * .36), (r * .84, wide * .5), (r * .66, wide * .46)], tyre, seg=36)
        for i in range(lugs):
            a = math.tau * i / lugs
            for side in (1, -1):
                k.box((r * .10, r * .16, wide * .46), (math.cos(a + side * .1) * r * .955, math.sin(a + side * .1) * r * .955, side * wide * .23), tyre, (0, 0, math.degrees(a + side * .1)), .008)
        k.lathe([(r * .68, -wide * .44), (r * .70, wide * .44)], hub, seg=30)
        for s in (1, -1):
            with k.at((0, 0, s * wide * .44), 0 if s > 0 else 180):
                k.torus(r * .62, r * .055, (0, 0, .004), hub)
                k.lathe([(r * .34, -.02), (r * .30, .03), (r * .20, .055), (r * .12, .07)], hub, seg=20)
                k.ball(r * .13, (0, 0, .062), glow or tyre, s=(1, 1, .6))
                for i in range(6):
                    a = math.tau * i / 6
                    k.cyl(r * .045, r * .038, .025, (math.cos(a) * r * .46, math.sin(a) * r * .46, 0), "Steel", seg=6)


def tracks(k, hull, z, x, ln, r=.30, wide=.44, mats=("IronMain", "IronDeep", "IronAccent")):
    """Two caterpillar tracks around a row of wheels; mats: (wheel, lugs, trim)."""
    M, S, A = mats
    for i, sx in SIDES:
        with k.on(hull), k.kind("wheel", (sx * x, 0, z + r), True):
            path = []
            n = 56
            for q in range(n):
                a = math.tau * q / n
                c, s = math.cos(a), math.sin(a)
                path.append((sx * x, (abs(c) ** .35) * math.copysign(1, c) * (ln - .10), z + r + .02 + (abs(s) ** .62) * math.copysign(1, s) * r))
            out = path + path[:1]
            for a, c in zip(out, out[1:]):  # links
                a, c = Vector(a), Vector(c)
                d = c - a
                if d.length < .02:
                    continue
                many = max(1, round(d.length / .135))
                for q in range(many):
                    p = a + d * ((q + .5) / many)
                    nrm = Vector((0, d.z, -d.y)).normalized()
                    if nrm.dot(p - Vector((sx * x, 0, z + r))) < 0:
                        nrm = -nrm
                    with k.facing(p, nrm, d):
                        k.box((wide, .050, min(.115, d.length / many * .9)), (0, 0, 0), "Steel", bevel=.012)
                        k.box((wide * .90, .045, .030), (0, -.034, 0), S, bevel=.008)
            k.plate([(-ln + .22, z + r * .45), (ln - .22, z + r * .45), (ln - .16, z + r * 1.05), (ln - .30, z + r * 1.72), (-ln + .30, z + r * 1.72), (-ln + .16, z + r * 1.05)], wide * .62, "Dark", (sx * x, 0, 0), (0, 0, 90), .03)
        for q in range(5):
            y = (-ln + r) + q * (2 * ln - 2 * r) / 4
            name = "wheel%d" % sum(b.startswith("wheel") for b in k.bones)
            at = (sx * (x + wide * .33), y, z + r * .86)
            k.bone(name, at, hull)
            k.acts.setdefault("wheels", []).append((name, r))
            with k.on(name), k.kind("wheel", at, True), k.at(at, 0, 90 * sx, 0):
                k.lathe([(r * .30, 0), (r * .62, .01), (r * .66, .05), (r * .56, .07), (r * .30, .05), (r * .22, .09), (r * .10, .10)], M, seg=30)
                for b in range(5):
                    a = math.tau * b / 5
                    k.cyl(.020, .016, .03, (math.cos(a) * r * .43, math.sin(a) * r * .43, .050), "Steel", seg=6)
                k.torus(r * .60, .014, (0, 0, .055), A)
        with k.on(hull), k.kind("legs", join=True):
            k.box((wide + .10, 2 * ln - .24, .055), (sx * x, 0, z + r * 2.32), "Team", bevel=.018)
            k.box((.05, 2 * ln - .50, .16), (sx * (x + wide * .5 + .02), 0, z + r * 2.06), M, bevel=.014)
            for y in (-.8, 0, .8):
                k.box((.03, .30, .09), (sx * (x + wide * .5 + .05), y * ln, z + r * 2.06), A, bevel=.008)


def rocks(k, spots, mat="Rock"):
    """Rubble on the plinth: [(x, y, z, size)]."""
    dice = random.Random(len(spots) * 7 + 3)
    with k.kind("base", join=True):
        for x, y, z, s in spots:
            with k.at((x, y, z), dice.uniform(-20, 20), dice.uniform(-20, 20), dice.uniform(0, 360)):
                k.box((s, s * dice.uniform(.6, .9), s * dice.uniform(.5, .8)), (0, 0, s * .12), mat, bevel=s * .12, taper=dice.uniform(.5, .8))


def make_all(faction):
    """{"pawn_supporter": fn, ...} from faction.body(k, base, role)."""
    return {"%s_%s" % (b, r): (lambda k, b=b, r=r: faction(k, b, r)) for b in BASES for r in ROLES}
