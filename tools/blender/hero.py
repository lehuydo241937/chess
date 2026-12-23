"""Shared pieces of hero anatomy. The crest keeps the chess piece readable."""
from kit import *

BASES = ["pawn", "rook", "knight", "bishop", "queen", "king"]
ROLES = ["supporter", "archer", "fighter", "tanker"]
SIDES = ((0, 1), (1, -1))  # (index, sign): right first


@part_of("head", True)
def crest(k, base, mat="Team", s=1.0):
    """Chess emblem worn on top of the head; origin is the top of the head."""
    with k.whole(), k.at(s=s):
        if base == "pawn":
            k.lathe([(.10, -.03), (.13, .02), (.07, .05)], mat, seg=10)
            k.ball(.14, (0, 0, .15), mat, 1)
        elif base == "rook":
            k.lathe([(.20, -.04), (.24, .02), (.30, .10), (.30, .16)], mat, seg=10)
            for i in range(6):
                a = math.tau * i / 6
                k.box((.12, .15, .14), (math.cos(a) * .24, math.sin(a) * .24, .21), mat, (0, 0, math.degrees(a)), .02)
        elif base == "knight":
            k.plate([(-.24, -.02), (.24, -.02), (.26, .14), (.18, .32), (.02, .44), (-.14, .40), (-.10, .22), (-.22, .10)], .08, mat, r=(0, 0, 90), bevel=.02)
        elif base == "bishop":
            k.lathe([(.14, -.03), (.20, .02), (.15, .05), (.24, .18), (.21, .34), (.09, .52), (.02, .58)], mat, seg=10)
            k.ball(.045, (0, 0, .60), mat, 0)
            k.box((.05, .36, .26), (.11, -.10, .36), "Dark", (0, 34, 0), 0)
        elif base == "queen":
            k.ring(.23, .07, (0, 0, .03), mat, seg=10, h=.10)
            for i in range(8):
                a = math.tau * (i + .5) / 8
                k.cyl(.06, 0, .27, (math.cos(a) * .22, math.sin(a) * .22, .05), mat, (0, 12, math.degrees(a)), 4)
            k.ball(.10, (0, 0, .14), mat, 1)
        elif base == "king":
            k.ring(.25, .07, (0, 0, .03), mat, seg=10, h=.12)
            k.lathe([(.21, .06), (.27, .20), (.20, .30), (.06, .34)], mat, seg=10)
            k.box((.08, .08, .36), (0, 0, .48), mat, bevel=.02)
            k.box((.27, .08, .08), (0, 0, .52), mat, bevel=.02)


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

    def __init__(self, z, w, h, lean=5, step=.08, spread=.20, crouch=0.0, twist=0):
        self.z, self.w, self.h, self.lean, self.twist = z, w, h, lean, twist
        a = math.radians(lean)
        self.up = Vector((0, -math.sin(a), math.cos(a)))
        self.hip = Vector((0, .04, z + (.46 - .13 * crouch) * h))
        self.waist = self.hip + self.up * .12 * h
        self.chest = self.hip + self.up * .34 * h
        self.neck = self.hip + self.up * .57 * h
        t = math.radians(twist)
        side = Vector((math.cos(t), math.sin(t), 0))
        self.sh = [self.neck - self.up * .08 * h + side * sx * .33 * w for _, sx in SIDES]
        self.feet = [Vector((sx * spread * w, -sx * step, z)) for _, sx in SIDES]
        self.hips = [self.hip + Vector((sx * .12 * w, 0, 0)) for _, sx in SIDES]

    @contextlib.contextmanager
    def on_chest(self, k):
        c = self.chest
        with k.at((c.x, c.y, c.z), rx=self.lean, rz=self.twist):
            if k.now()[0] == "weapon":  # what is not in the hands is on the back
                with k.kind("gear"):
                    yield
            else:
                yield

    def on_head(self, k, s=None):
        n = self.neck + self.up * .06 * self.h
        return k.at((n.x, n.y - .02, n.z), rx=self.lean * .3, rz=self.twist * .4, s=s or self.w)

    def hand(self, i, x, y, z):
        """A hand position measured from the shoulder, x outwards, scaled with the body."""
        s = self.sh[i]
        return Vector((s.x + (1, -1)[i] * x * self.w, s.y + y * self.w, s.z + z * self.w))


POSE = {
    "supporter": dict(lean=2, step=.05, spread=.17, crouch=.0, twist=0),
    "archer": dict(lean=5, step=.15, spread=.20, crouch=.25, twist=-16),
    "fighter": dict(lean=15, step=.20, spread=.24, crouch=.45, twist=14),
    "tanker": dict(lean=7, step=.09, spread=.27, crouch=.45, twist=-6),
}
SIZE = {"pawn": (.92, .98), "bishop": (.94, 1.16), "queen": (.98, 1.26), "king": (1.12, 1.28)}


def pose(z, base, role, **more):
    w, h = SIZE[base]
    if role == "tanker":
        w *= 1.08
    return Body(z, w, h, **{**POSE[role], **more})


def reach(k, b, i, hand, upper, lower, r=.085, hint=None, fist="Dark"):
    """An arm from the shoulder to `hand`. Returns the elbow."""
    sx = (1, -1)[i]
    s, w = b.sh[i], b.w
    hand = Vector(hand)
    e = ik(s, hand, .27 * w, hint or (sx * .7, .5, -.8))
    k.tips.append(hand)
    with k.kind("arm", s):
        k.tube([s, e], [r * w, r * .85 * w], upper, 8)
        k.ball(r * .95 * w, e, upper, 1)
    with k.kind("arm", e):
        k.tube([e + (s - e) * .06, hand], [r * 1.05 * w, r * .95 * w], lower, 8)
        k.ball(r * 1.12 * w, hand, fist, 1)
    return e


def stride(k, b, thigh, shin, boot, knee, r=.10):
    """Both legs with knees and boots."""
    w = b.w
    for i, sx in SIDES:
        foot = b.feet[i]
        ankle = foot + Vector((0, .03, .13 * w))
        j = ik(b.hips[i], ankle, .245 * b.h, (sx * .25, -1, 0))
        with k.kind("body", b.hips[i]):
            k.tube([b.hips[i], j], [r * 1.1 * w, r * .9 * w], thigh, 8)
        with k.kind("legs", j, True):  # greave, knee and boot are one piece of armour
            k.tube([j, j + (ankle - j) * .4, ankle], [r * .95 * w, r * 1.10 * w, r * .72 * w], shin, 8)
            k.ball(r * .88 * w, j + Vector((0, -.03, 0)), knee, 1)
            k.box((.20 * w, .33 * w, .13 * w), foot + Vector((0, -.04 * w, .065 * w)), boot, bevel=.035)


def cape(k, b, mat, wide=.30, flare=.52, low=.10, back=.42, z=None, folds=.03, trim_mat=None):
    """Cloth from the shoulders down the back."""
    w = b.w
    top = b.neck + Vector((0, .15 * w, -.02))
    end = b.z + low if z is None else z
    rows = []
    for i in range(6):
        t = i / 5
        half = (wide + (flare - wide) * t ** .8) * w
        y = top.y + .04 + back * w * (t ** 1.3)
        zz = top.z + (end - top.z) * t
        rows.append([(half * (j / 3 - 1), y - .16 * w * ((j / 3 - 1) ** 2), zz) for j in range(7)])
    with k.kind("cloth", top, True):
        k.drape(rows, mat, .045, (0, folds * w, 0))
        if not trim_mat:
            return
        a, c = rows[-2], rows[-1]
        k.drape([[(p[0] * 1.02, p[1] + .025, p[2] + .02) for p in a], [(p[0] * 1.02, p[1] + .025, p[2] - .01) for p in c]], trim_mat, .05, (0, folds * w, 0))


@part_of("legs")
def skirt(k, z0, z1, r0, r1, n, mat, other=None, gap=.90, open_front=0, thick=.05, tilt=0):
    """Ring of plates around the hips; r0 is the radius at the bottom (z0)."""
    for i in range(n):
        a = math.tau * (i + .5) / n - math.pi / 2
        if abs((i + .5) - n / 2) > n / 2 - open_front:
            continue
        half = math.pi / n * gap
        rows = []
        for z, r in ((z1, r1), ((z0 + z1) / 2, (r0 + r1) / 2 + tilt), (z0, r0)):
            rows.append([(math.cos(a + half * q) * r, math.sin(a + half * q) * r, z) for q in (-1, 0, 1)])
        k.drape(rows, other if other and i % 2 else mat, thick)


@part_of("wheel")
def wheel(k, loc, r, wide, tyre, hub, glow=None, axis=90):
    """Wheel whose axle runs along X."""
    x, y, z = loc
    with k.whole():
        k.lathe([(r * .80, -wide / 2), (r, -wide * .34), (r, wide * .34), (r * .80, wide / 2)], tyre, loc, (0, axis, 0), 12)
        k.lathe([(r * .60, -wide * .58), (r * .60, wide * .58)], hub, loc, (0, axis, 0), 10)
        k.lathe([(r * .22, -wide * .72), (r * .22, wide * .72)], glow or tyre, loc, (0, axis, 0), 8)


def make_all(faction):
    """{"pawn_supporter": fn, ...} from faction.body(k, base, role)."""
    return {"%s_%s" % (b, r): (lambda k, b=b, r=r: faction(k, b, r)) for b in BASES for r in ROLES}
