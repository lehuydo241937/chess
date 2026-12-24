"""Lets a model move: weights, three animations and the .glb for the game.

The kit says which bone every shape hangs on. All bones rest without a rotation, so every
turn below is around the axes of the model: x to its left, -y ahead, z up. A move is a list
of key poses; feet stay where they stand, arms and legs follow with two-bone IK, and cloth,
tails and tentacles swing after on springs.

  idle    a loop
  attack  strikes after STRIKE seconds
  skill   takes effect after CAST seconds
"""
import json
import math
import struct
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
import sculpt

FPS = 30
STRIKE, CAST = .34, .45
LONG = {"idle": 3.2, "attack": 1.0, "skill": 1.3}


# --- Weights

def weights(ob, k, soft):
    """points x bones: how much every bone moves every point. `soft` are the fused groups
    that bend like flesh; armour stays stiff."""
    me = ob.data
    names = list(k.bones)
    all_names = names + list(k.chains)
    n = len(me.vertices)
    which = np.rint(sculpt.read(me, "bone")).astype(int)
    group = np.rint(sculpt.read(me, "group")).astype(int)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    w = np.zeros((n, len(names)), np.float32)
    plain = which < len(names)
    w[np.arange(n)[plain], which[plain]] = 1
    for c, chain in enumerate(k.chains):
        at = np.where(which == len(names) + c)[0]
        if not len(at):
            continue
        ids = [names.index(b) for b in k.chains[chain]]
        joints = np.array([k.bones[b][0] for b in k.chains[chain]], np.float32)
        ends = np.vstack([joints[1:], joints[-1:] + (joints[-1:] - joints[-2:-1] if len(joints) > 1 else [[0, 0, -.3]])])
        best, place = np.full(len(at), 1e9), np.zeros(len(at))
        for i, (a, b) in enumerate(zip(joints, ends)):
            d = b - a
            t = ((co[at] - a) @ d) / max(d @ d, 1e-9)
            t = np.clip(t, 0, 1 if i < len(joints) - 1 else 9)
            far = np.linalg.norm(co[at] - a - t[:, None] * d, axis=1)
            near = far < best
            best[near], place[near] = far[near], i + np.minimum(t[near], 1)
        s = np.clip(place - .5, 0, len(ids) - 1)
        i = np.floor(s).astype(int)
        j = np.minimum(i + 1, len(ids) - 1)
        w[at, np.array(ids)[i]] += 1 - (s - i)
        w[at, np.array(ids)[j]] += s - i
    flesh = np.isin(group, list(soft))
    if flesh.any():
        edges = np.empty(len(me.edges) * 2, np.int32)
        me.edges.foreach_get("vertices", edges)
        a, b = edges.reshape(-1, 2).T
        keep = flesh[a] & flesh[b]
        a, b = a[keep], b[keep]
        for _ in range(12):
            total, count = np.zeros_like(w), np.zeros(n, np.float32)
            np.add.at(total, a, w[b])
            np.add.at(total, b, w[a])
            np.add.at(count, a, 1)
            np.add.at(count, b, 1)
            some = count > 0
            w[some] = .4 * w[some] + .6 * total[some] / count[some, None]
    return w


def strongest(w, many=4):
    ids = np.argsort(-w, axis=1)[:, :many]
    if ids.shape[1] < many:
        ids = np.pad(ids, ((0, 0), (0, many - ids.shape[1])))
        val = np.take_along_axis(w, ids, 1)
        val[:, w.shape[1]:] = 0
    else:
        val = np.take_along_axis(w, ids, 1)
    val[val < .02] = 0
    val /= np.maximum(val.sum(1, keepdims=True), 1e-9)
    ids = np.where(val > 0, ids, 0)
    return ids.astype(np.uint16), val.astype(np.float32)


# --- Posing

def turn(r):
    return Euler([math.radians(a) for a in r]).to_quaternion() if any(r) else Quaternion()


def frame(way, pole):
    z = way.normalized()
    x = pole - z * pole.dot(z)
    x = x.normalized() if x.length > 1e-6 else z.orthogonal().normalized()
    return Matrix((x, z.cross(x), z)).transposed()


class Rig:
    """The bones of a kit, and where they are in a pose: {bone: (rotation, joint)}."""

    def __init__(self, k):
        self.acts = k.acts
        self.at = {b: Vector(j) for b, (j, _) in k.bones.items()}
        self.up = {b: p for b, (_, p) in k.bones.items()}
        self.chains = k.chains
        names = list(k.bones)
        self.order = []
        while len(self.order) < len(names):
            self.order += [b for b in names if b not in self.order and (self.up[b] is None or self.up[b] in self.order)]
        legs = [("leg%d" % i, "shin%d" % i, "foot%d" % i) for i in (0, 1)] if k.acts.get("body") != "rider" else []
        legs += [("q%d" % i, "q%db" % i, "q%dc" % i) for i in range(12)]
        self.legs = [l for l in legs if all(b in self.at for b in l)]
        self.arms = [a for a in (("arm%d" % i, "fore%d" % i, "hand%d" % i) for i in range(6)) if all(b in self.at for b in a)]
        self.limbs = {l[0]: l for l in self.legs + self.arms}
        self.size = max(j.z for j in self.at.values())

    def place(self, pose, b, rot, off):
        """Puts bone b where its parent takes it, then turned and moved."""
        p = self.up[b]
        if p == "root":
            r, o = pose["whole"]
            j = o + r @ self.at[b]
        else:
            r, o = pose[p]
            j = o + r @ (self.at[b] - self.at[p])
        pose[b] = (r @ turn(rot), j + r @ Vector(off))

    def limb(self, pose, l, goal, spin):
        """Two-bone IK: the end of limb l goes to `goal` with the rotation `spin`."""
        a, b, c = l
        ja, jb, jc = (self.at[x] for x in l)
        p = self.up[a]
        r, o = pose[p] if p != "root" else pose["whole"]
        start = o + r @ (ja - (self.at[p] if p != "root" else Vector()))
        one, two = (jb - ja).length, (jc - jb).length
        way = goal - start
        d = min(max(way.length, abs(one - two) + .01, .02), (one + two) * .999)
        way.normalize()
        old = (jc - ja).normalized()
        pole = (jb - ja) - old * (jb - ja).dot(old)
        if pole.length < .004:
            pole = Vector((0, -.1, 0)) if a.startswith(("leg", "q")) else Vector((0, .1, -.1))
        bend = r @ pole
        bend = bend - way * bend.dot(way)
        bend = bend.normalized() if bend.length > 1e-5 else way.orthogonal().normalized()
        x = (one * one - two * two + d * d) / (2 * d)
        mid = start + way * x + bend * math.sqrt(max(one * one - x * x, 0))
        end = start + way * d
        for bone, here, there, was in ((a, start, mid, jb - ja), (b, mid, end, jc - jb)):
            m = frame(there - here, bend) @ frame(was, pole).transposed()
            pose[bone] = (m.to_quaternion(), here)
        pose[c] = (spin, end)

    def solve(self, c):
        """One pose from the controls: a bone name turns the bone, with @ behind it moves it;
        "whole" is the figure without its plinth, and * behind a name makes the bone bigger."""
        get = lambda name: c.get(name, (0, 0, 0))
        w = turn(get("whole"))
        pose = {"root": (Quaternion(), Vector()), "whole": (w, Vector(get("whole@")))}
        pose["size"] = {name[:-1]: 1 + v[0] for name, v in c.items() if name.endswith("*")}
        chained = {b: (ch, i, len(bs)) for ch, bs in self.chains.items() for i, b in enumerate(bs)}
        done = {b for l in self.limbs.values() for b in l}
        for b in self.order:
            if b == "root" or (b in done and b not in self.limbs):
                continue
            if b in self.limbs:
                a, _, e = l = self.limbs[b]
                off = Vector(get(e + "@"))
                if l in self.legs:
                    r, o = pose["whole"]
                    self.limb(pose, l, o + r @ (self.at[e] + off), r @ turn(get(e)))
                elif e == "hand1" and self.acts.get("grip") and "hand0" in pose and not get("free")[0]:
                    r, o = pose["hand0"]
                    self.limb(pose, l, o + r @ (self.at[e] - self.at["hand0"]), r)
                else:
                    p = self.up[a]
                    r, o = pose[p]
                    self.limb(pose, l, o + r @ (self.at[e] - self.at[p] + off), r @ turn(get(e)))
                continue
            if b in chained:
                ch, i, n = chained[b]
                self.place(pose, b, [v / n for v in get(ch)], (0, 0, 0))
            else:
                self.place(pose, b, get(b), get(b + "@"))
        return pose


def spring(rig, poses, loop, theme):
    """Lets the chains swing after what they hang on."""
    if not rig.chains:
        return
    steps = 4
    dt = 1 / FPS / steps
    n = len(poses)
    lazy = rig.acts.get("lazy", {})
    for name, bones in rig.chains.items():
        own = lazy.get(name, 1.0)
        rest = [rig.at[b] for b in bones]
        rest.append(rest[-1] + (rest[-1] - rest[-2] if len(rest) > 1 else Vector((0, 0, -.2))))

        def goals(f):
            """The points of the chain as it is posed, without swinging."""
            pose = poses[f]
            out = [pose[b][1] for b in bones]
            r, o = pose[bones[-1]]
            return out + [o + r @ (rest[-1] - rest[-2])]
        first = goals(0)
        at, speed = [p.copy() for p in first], [Vector() for _ in first]
        track = []
        for f in (list(range(n - 1)) * 2 if loop else []) + list(range(n)):
            goal = goals(f)
            later = goals(min(f + 1, n - 1) if not loop else (f + 1) % (n - 1))
            keep = []
            for s in range(steps):
                for i in range(1, len(at)):
                    t = i / (len(at) - 1)
                    fast = math.tau * (3.4 - 1.7 * t) / own
                    aim = goal[i].lerp(later[i], s / steps)
                    # the swing of the bone before it is handed on
                    aim = aim + (at[i - 1] - goal[i - 1].lerp(later[i - 1], s / steps)) * .8
                    speed[i] += ((aim - at[i]) * fast * fast - speed[i] * 2 * .30 * fast) * dt
                    at[i] = at[i] + speed[i] * dt
                    at[0] = goal[0].lerp(later[0], s / steps)
                if s == 0:
                    keep = [p.copy() for p in at]
            track.append(keep)
        track = track[-n:]
        if loop:
            track[-1] = track[0]
        for f in range(n):
            calm = 1.0 if loop else min(1, (n - 1 - f) / (FPS * .22))
            goal, now = goals(f), track[f]
            pts = [g.lerp(p, calm) for g, p in zip(goal, now)]
            for p, r0 in zip(pts, rest):
                p.z = max(p.z, min(r0.z, .04))
            pose = poses[f]
            here = pose[bones[0]][1]
            for i, b in enumerate(bones):
                was = goal[i + 1] - goal[i]
                q = was.rotation_difference(pts[i + 1] - pts[i])
                r = q @ pose[b][0]
                pose[b] = (r, here)
                here = here + (pts[i + 1] - pts[i]).normalized() * was.length
            for b in rig.order:  # what sits on the chain comes along
                if rig.up[b] in pose and b not in bones and rig.up[b] in bones + pose.get("moved", []):
                    p = rig.up[b]
                    r, o = pose[p]
                    move, spin = pose["local"][b]
                    pose[b] = (r @ spin, o + r @ move)
                    pose.setdefault("moved", []).append(b)
            pose.pop("moved", None)


# --- Moves: [(time, {control: value}, how)]; how: "in" speeds up towards the key, "out" slows
# down, None both. Every control starts and ends at rest.

def ease(x, how, theme):
    x = min(max(x, 0), 1)
    if how == "in":
        return x * x * x
    if how == "out":
        return 1 - (1 - x) ** 3
    if how == "even":
        return x
    if theme == "aether":  # servos: quick, then exact
        x = min(1, x * 1.35)
    return x * x * (3 - 2 * x)


def play(keys, t, length, theme):
    out = {}
    names = {c for _, v, *_ in keys for c in v}
    for c in names:
        line = [(0, (0, 0, 0), None)] + [(k[0], k[1][c], k[2] if len(k) > 2 else None) for k in keys if c in k[1]]
        last = line[-1]
        if last[0] < length:
            whole = [round(v / 360) * 360 for v in last[1]] if not c.endswith("@") else [0, 0, 0]
            line.append((length, tuple(v if abs(v) >= 360 else 0 for v in whole), None))
        for (t0, a, _), (t1, b, how) in zip(line, line[1:]):
            if t <= t1 or t1 == line[-1][0]:
                x = ease((t - t0) / max(t1 - t0, 1e-6), how, theme)
                out[c] = tuple(p + (q - p) * x for p, q in zip(a, b))
                break
    return out


S_, C_ = STRIKE, CAST
ATTACK = {
    "swing": [
        (.17, {"chest": (-10, 0, 30), "hips@": (0, .05, -.03), "hand0@": (.06, .14, .16), "hand0": (-38, 0, 14), "head": (4, 0, -18)}, "out"),
        (S_, {"chest": (24, 0, -40), "hips@": (0, -.14, -.07), "hand0@": (-.20, -.26, -.36), "hand0": (88, 0, -26), "head": (-10, 0, 16), "foot0@": (0, -.10, 0)}, "in"),
        (.48, {"chest": (27, 0, -46), "hips@": (0, -.15, -.08), "hand0@": (-.24, -.24, -.42), "hand0": (100, 0, -34), "foot0@": (0, -.10, 0)}, "out")],
    "cross": [
        (.15, {"chest": (-8, 0, 32), "hips@": (0, .05, -.03), "hand0@": (.06, .14, .16), "hand0": (-34, 0, 14), "hand1@": (0, .08, .05)}, "out"),
        (S_, {"chest": (22, 0, -38), "hips@": (0, -.16, -.07), "hand0@": (-.20, -.24, -.34), "hand0": (84, 0, -26), "hand1@": (.05, .14, .16), "hand1": (-40, 0, -14)}, "in"),
        (.54, {"chest": (24, 0, 34), "hips@": (0, -.22, -.09), "hand0@": (-.05, .02, -.28), "hand0": (60, 0, 20), "hand1@": (-.16, -.26, -.30), "hand1": (90, 0, 26)}, "in"),
        (.64, {"chest": (24, 0, 38), "hand1": (98, 0, 30)}, "out")],
    "smash": [
        (.19, {"chest": (-20, 0, 12), "hips@": (0, .07, .03), "hand0@": (-.06, .10, .30), "hand0": (-46, 0, 0), "head": (-8, 0, 0)}, "out"),
        (S_, {"chest": (36, 0, -16), "hips@": (0, -.12, -.13), "hand0@": (-.12, -.30, -.40), "hand0": (96, 0, 0), "head": (-16, 0, 6)}, "in"),
        (.50, {"chest": (38, 0, -16), "hips@": (0, -.12, -.14), "hand0@": (-.12, -.30, -.42), "hand0": (92, 0, 0), "head": (-16, 0, 6)}, "out")],
    "thrust": [
        (.18, {"chest": (-6, 0, 26), "hips@": (0, .07, -.02), "hand0@": (.02, .20, .05), "hand0": (22, 0, 0), "hand1@": (0, -.05, .04)}, "out"),
        (S_, {"chest": (20, 0, -26), "hips@": (0, -.17, -.06), "hand0@": (-.12, -.34, .02), "hand0": (66, 0, 0), "head": (-10, 0, 10), "foot0@": (0, -.10, 0)}, "in"),
        (.47, {"chest": (21, 0, -28), "hips@": (0, -.18, -.06), "hand0@": (-.12, -.36, .0), "hand0": (68, 0, 0), "foot0@": (0, -.10, 0)}, "out")],
    "shoot": [
        (.16, {"chest": (9, 0, -10), "hips@": (0, -.06, -.05), "hand0@": (0, -.05, .02), "head": (4, 0, 4)}),
        (S_ - .03, {"chest": (9, 0, -10), "hand0@": (0, -.05, .02), "hips@": (0, -.06, -.05)}),
        (S_ + .05, {"chest": (-20, 0, 18), "hips@": (0, .12, -.04), "hand0@": (0, .16, .06), "hand0": (-20, 0, 0), "head": (-10, 0, -8), "foot1@": (0, .08, 0)}, "out"),
        (.60, {"chest": (5, 0, -2), "hips@": (0, .03, -.04), "hand0@": (0, .02, .0), "hand0": (6, 0, 0), "foot1@": (0, .08, 0)})],
    "dual": [
        (.18, {"chest": (10, 0, -10), "hips@": (0, -.06, -.05), "hand0@": (-.02, -.10, .04), "hand1@": (.02, -.04, .03)}),
        (S_ - .03, {"chest": (10, 0, -10), "hand0@": (-.02, -.10, .04)}),
        (S_ + .04, {"chest": (-9, 0, 24), "hips@": (0, .06, -.04), "hand0@": (0, .16, .12), "hand0": (-38, 0, 0), "hand1@": (.02, -.12, .04)}, "out"),
        (.50, {"chest": (4, 0, 12), "hand1@": (.02, -.12, .04), "hand0": (-6, 0, 0)}),
        (.56, {"chest": (-9, 0, -24), "hips@": (0, .08, -.04), "hand1@": (0, .16, .12), "hand1": (-38, 0, 0), "hand0@": (0, -.02, .02)}, "out"),
        (.76, {"chest": (2, 0, 0), "hand1": (4, 0, 0)})],
    "bash": [
        (.18, {"chest": (-4, 0, -24), "hips@": (0, .07, -.04), "hand1@": (0, .10, .02), "hand0@": (0, .06, .05)}, "out"),
        (S_, {"chest": (18, 0, 30), "hips@": (0, -.20, -.07), "hand1@": (.10, -.30, .05), "hand1": (-6, 0, 0), "foot1@": (0, -.12, 0)}, "in"),
        (.48, {"chest": (19, 0, 32), "hips@": (0, -.21, -.07), "hand1@": (.10, -.31, .05), "foot1@": (0, -.12, 0)}, "out")],
    "shove": [
        (.18, {"chest": (-8, 0, 0), "hips@": (0, .06, -.02), "hand0@": (0, .12, .04), "hand1@": (0, .12, .04)}, "out"),
        (S_, {"chest": (20, 0, 0), "hips@": (0, -.14, -.05), "hand0@": (-.05, -.34, .08), "hand1@": (.05, -.34, .08), "head": (-10, 0, 0)}, "in"),
        (.50, {"chest": (20, 0, 0), "hand0@": (-.05, -.35, .08), "hand1@": (.05, -.35, .08)}, "out")],
    "joust": [
        (.17, {"chest": (-6, 0, 12), "hand0@": (0, .16, .02), "hand0": (6, 0, 0), "barrel@": (0, .10, -.05), "barrel": (4, 0, 0)}, "out"),
        (S_, {"chest": (22, 0, -16), "hand0@": (-.02, -.28, .06), "hand0": (4, 0, 0), "head": (-14, 0, 8), "barrel@": (0, -.24, .03), "barrel": (-4, 0, 0)}, "in"),
        (.50, {"chest": (22, 0, -16), "hand0@": (-.02, -.28, .06), "barrel@": (0, -.24, .0)}, "out")],
    "ram": [
        (.18, {"hull@": (0, .16, 0), "hull": (-3, 0, 0)}, "out"),
        (S_, {"hull@": (0, -.30, .02), "hull": (5, 0, 0), "crane": (0, 0, 10)}, "in"),
        (.42, {"hull@": (0, -.24, .06), "hull": (-4, 0, 0), "crane": (0, 0, -12)}, "out"),
        (.58, {"hull@": (0, -.16, 0), "hull": (1, 0, 0)})],
    "cannon": [
        (.22, {"gun": (4, 0, 0), "hull@": (0, 0, -.01)}),
        (S_, {"gun": (4, 0, 0), "bore@": (0, 0, 0)}),
        (S_ + .06, {"bore@": (0, .36, -.12), "gun": (-7, 0, 0), "hull@": (0, .14, .02), "hull": (-3, 0, 0)}, "out"),
        (.74, {"bore@": (0, .02, 0), "gun": (1, 0, 0)})],
    "drill": [
        (.17, {"hull@": (0, .12, 0), "tower": (-5, 0, 0), "arm0": (-14, 0, 6), "arm1": (-14, 0, -6)}, "out"),
        (S_, {"hull@": (0, -.22, 0), "tower": (9, 0, 0), "arm0": (12, 0, -14), "arm1": (12, 0, 14), "blade": (6, 0, 0)}, "in"),
        (.66, {"hull@": (0, -.24, 0), "tower": (8, 0, 0), "arm0": (10, 0, -12), "arm1": (10, 0, 12)}, "even")],
    "turret": [
        (.20, {"tower@": (0, 0, .16), "tower": (2, 0, 14), "wallf@": (0, -.02, -.10), "wallb@": (0, .02, -.10), "wall0@": (.02, 0, -.10), "wall1@": (-.02, 0, -.10)}, "out"),
        (S_, {"bore@": (0, 0, 0), "tower@": (0, 0, .16), "tower": (2, 0, 0)}),
        (S_ + .05, {"bore@": (0, .30, 0), "tower@": (0, .10, .14), "tower": (-9, 0, 0), "hull": (-4, 0, 0), "hull@": (0, .10, .02)}, "out"),
        (.56, {"bore@": (0, .06, 0), "tower@": (0, .02, .14), "tower": (3, 0, 0), "hull": (1.5, 0, 0), "wallf@": (0, -.02, -.10), "wallb@": (0, .02, -.10), "wall0@": (.02, 0, -.10), "wall1@": (-.02, 0, -.10)}),
        (.78, {"bore@": (0, 0, 0), "tower@": (0, 0, .10)})],
    "bow": [
        (.10, {"chest": (3, 0, -12), "hips@": (0, -.04, -.02), "hand0@": (0, -.12, 0), "arrow@": (0, .0, 0)}),
        (S_ - .06, {"chest": (-8, 0, 22), "hips@": (0, .09, -.05), "hand0@": (.02, .14, .03), "head": (4, 0, -16), "arrow@": (0, .0, 0), "arrow*": (0, 0, 0)}, "out"),
        (S_, {"chest": (-9, 0, 24), "hips@": (0, .09, -.05), "hand0@": (.03, .16, .03), "arrow@": (0, .0, 0), "arrow*": (0, 0, 0)}),
        (S_ + .10, {"chest": (10, 0, -20), "hips@": (0, -.08, -.03), "hand0@": (.14, .24, .02), "hand1": (-16, 0, 0), "head": (-4, 0, 10), "arrow@": (0, -2.4, 0), "arrow*": (-.4, -.4, -.4)}, "out"),
        (S_ + .13, {"arrow@": (0, -2.6, 0), "arrow*": (-.999, -.999, -.999)}),
        (.74, {"arrow@": (0, 0, 0), "arrow*": (-.999, -.999, -.999), "hand0@": (.02, .06, 0)})],
    # --- without weapons
    "lash": [
        (.18, {"body": (-22, 0, 8)}, "out"), (S_, {"body": (46, 0, -6)}, "in"), (.50, {"body": (40, 0, -4)}, "out")],
    "spit": [
        (.20, {"body": (-26, 0, 0)}, "out"), (S_, {"body": (24, 0, 0)}, "in"), (.42, {"body": (6, 0, 0)}, "out"), (.60, {"body": (12, 0, 0)})],
    "claws": [
        (.17, {"chest": (-18, 0, 0), "hips@": (0, .07, -.03), "hand0@": (.10, .06, .34), "hand1@": (-.10, .06, .34), "hand0": (-40, 0, 0), "hand1": (-40, 0, 0), "head": (-14, 0, 0)}, "out"),
        (S_, {"chest": (30, 0, -10), "hips@": (0, -.20, -.08), "hand0@": (-.22, -.24, -.30), "hand1@": (.16, -.20, -.12), "hand0": (62, 0, -20), "hand1": (46, 0, 20), "head": (-22, 0, 4), "foot0@": (0, -.12, 0)}, "in"),
        (.50, {"chest": (32, 0, 12), "hips@": (0, -.20, -.09), "hand0@": (-.16, -.16, -.34), "hand1@": (.26, -.24, -.34), "hand1": (70, 0, 24), "foot0@": (0, -.12, 0)}, "in")],
    "reap": [
        (.19, {"chest": (4, 0, 48), "hips@": (0, .05, -.05), "hand0@": (.10, .16, .10), "hand0": (0, 0, 20), "head": (0, 0, -34)}, "out"),
        (S_, {"chest": (18, 0, -42), "hips@": (0, -.12, -.09), "hand0@": (-.16, -.16, -.10), "hand0": (0, 0, -40), "head": (-6, 0, 22), "foot0@": (0, -.10, 0)}, "in"),
        (.52, {"chest": (20, 0, -56), "hand0@": (-.18, -.12, -.12), "hand0": (0, 0, -52), "head": (-6, 0, 30), "foot0@": (0, -.10, 0)}, "out")],
    "pounce": [
        (.18, {"barrel@": (0, .20, -.14), "barrel": (-4, 0, 0), "neck": (-22, 0, 0), "mjaw": (34, 0, 0), "tail": (30, 0, 0)}, "out"),
        (S_, {"barrel@": (0, -.34, .06), "barrel": (-10, 0, 0), "neck": (44, 0, 0), "mjaw": (40, 0, 0), "q0c@": (.04, -.36, .16), "q1c@": (-.04, -.42, .10), "arm0": (30, 0, 0), "arm1": (30, 0, 0), "tail": (-24, 0, 0)}, "in"),
        (.44, {"barrel@": (0, -.36, -.06), "barrel": (4, 0, 0), "neck": (30, 0, 14), "mjaw": (0, 0, 0), "q0c@": (.04, -.38, 0), "q1c@": (-.04, -.44, 0)}, "in"),
        (.62, {"barrel@": (0, -.24, -.04), "neck": (16, 0, -18), "q0c@": (.02, -.2, .05), "q1c@": (-.02, -.2, 0)})],
    "slash": [
        (.18, {"barrel@": (0, .16, .02), "barrel": (-16, 0, 0), "neck": (-10, 0, 0), "arm0": (-46, 0, 10), "arm1": (-46, 0, -10), "mjaw": (26, 0, 0)}, "out"),
        (S_, {"barrel@": (0, -.24, -.06), "barrel": (9, 0, 0), "neck": (18, 0, 0), "arm0": (48, 0, -22), "arm1": (26, 0, 10), "mjaw": (8, 0, 0)}, "in"),
        (.50, {"barrel@": (0, -.26, -.06), "barrel": (8, 0, 0), "arm0": (40, 0, -18), "arm1": (54, 0, 24), "mjaw": (30, 0, 0)}, "in")],
    "sting": [
        (.18, {"tail": (24, 0, 0), "barrel@": (0, .10, -.06), "neck": (-12, 0, 0)}, "out"),
        (S_, {"tail": (-46, 0, 0), "barrel@": (0, -.10, -.12), "barrel": (5, 0, 0), "neck": (22, 0, 0), "mjaw": (30, 0, 0)}, "in"),
        (.46, {"tail": (-20, 0, 0), "barrel@": (0, .02, -.04)}, "out")],
    "pound": [
        (.19, {"barrel@": (0, .20, .20), "barrel": (-26, 0, 0), "q0c@": (.05, .10, 1.05), "q1c@": (-.05, .10, 1.05), "mhead": (-14, 0, 0), "mjaw": (34, 0, 0)}, "out"),
        (S_, {"barrel@": (0, -.22, -.18), "barrel": (13, 0, 0), "q0c@": (-.10, -.30, 0), "q1c@": (.10, -.30, 0), "q0c": (0, 0, 0), "mhead": (-10, 0, 0), "mjaw": (10, 0, 0)}, "in"),
        (.56, {"barrel@": (0, -.20, -.14), "barrel": (11, 0, 0), "q0c@": (-.10, -.30, 0), "q1c@": (.10, -.30, 0)}, "out")],
    "snap": [  # a lair whose door bites
        (.20, {"mhead": (-26, 0, 0), "mjaw": (24, 0, 0), "body": (-4, 0, 0), "arm0": (0, 0, 24), "arm1": (0, 0, -24)}, "out"),
        (S_, {"mhead": (12, 0, 0), "mhead@": (0, -.22, -.04), "mjaw": (-4, 0, 0), "body": (6, 0, 0), "arm0": (0, 0, -30), "arm1": (0, 0, 30)}, "in"),
        (.52, {"mhead": (8, 0, 0), "mhead@": (0, -.18, -.04), "arm0": (0, 0, -24), "arm1": (0, 0, 24)}, "out")],
}
SKILL = {
    "erupt": [
        (.24, {"body": (12, 0, 0), "body.0@": (0, 0, -.13)}), (C_, {"body": (-20, 0, 0), "body.0@": (0, 0, .13)}, "out"), (.64, {"body": (-14, 0, 20)}), (.86, {"body": (-14, 0, -20), "body.0@": (0, 0, .09)})],
    "scream": [
        (.20, {"chest": (24, 0, 0), "hips@": (0, .02, -.12), "head": (18, 0, 0), "hand0@": (-.10, -.04, -.10), "hand1@": (.10, -.04, -.10)}),
        (C_, {"chest": (-28, 0, 0), "hips@": (0, .02, .03), "head": (-24, 0, 0), "hand0@": (.24, .10, .30), "hand1@": (-.24, .10, .30), "hand0": (-60, 0, 0), "hand1": (-60, 0, 0)}, "out"),
        (.90, {"chest": (-30, 0, 0), "hips@": (0, .02, .02), "head": (-26, 0, 0), "hand0@": (.26, .12, .26), "hand1@": (-.26, .12, .26), "hand0": (-66, 0, 0), "hand1": (-66, 0, 0)})],
    "howl": [
        (.22, {"barrel@": (0, .10, -.14), "barrel": (4, 0, 0), "neck": (30, 0, 0)}),
        (C_, {"barrel@": (0, .08, .06), "barrel": (-13, 0, 0), "neck": (-46, 0, 0), "mjaw": (44, 0, 0), "tail": (30, 0, 0), "arm0": (-60, 0, 16), "arm1": (-60, 0, -16)}, "out"),
        (.92, {"barrel@": (0, .08, .05), "barrel": (-14, 0, 0), "neck": (-50, 0, 10), "mjaw": (40, 0, 0), "tail": (24, 0, 0), "arm0": (-66, 0, 16), "arm1": (-66, 0, -16)})],
    "volley": [
        (.26, {"tail": (30, 0, 0), "barrel@": (0, .08, -.10)}), (C_, {"tail": (-40, 0, 0), "neck": (16, 0, 0), "mjaw": (30, 0, 0)}, "in"), (.60, {"tail": (22, 0, 14)}, "out"),
        (.72, {"tail": (-40, 0, 10)}, "in"), (.84, {"tail": (20, 0, -14)}, "out"), (.95, {"tail": (-36, 0, -10)}, "in")],
    "quake": [
        (.24, {"barrel@": (0, .24, .24), "barrel": (-30, 0, 0), "q0c@": (.10, .14, 1.20), "q1c@": (-.10, .14, 1.20), "mhead": (-20, 0, 0), "mjaw": (40, 0, 0)}, "out"),
        (C_, {"barrel@": (0, -.14, -.24), "barrel": (12, 0, 0), "q0c@": (.16, -.16, 0), "q1c@": (-.16, -.16, 0), "mjaw": (30, 0, 0)}, "in"),
        (.90, {"barrel@": (0, -.12, -.20), "barrel": (10, 0, 0), "q0c@": (.16, -.16, 0), "q1c@": (-.16, -.16, 0), "mjaw": (34, 0, 0), "mhead": (-16, 0, 0)})],
    "gape": [
        (.22, {"mhead": (10, 0, 0), "body": (6, 0, 0)}), (C_, {"mhead": (-34, 0, 0), "mjaw": (30, 0, 0), "body": (-6, 0, 0), "arm0": (0, 0, 40), "arm1": (0, 0, -40)}, "out"),
        (.92, {"mhead": (-36, 0, 0), "mjaw": (28, 0, 0), "body": (-6, 0, 0), "arm0": (0, 0, 40), "arm1": (0, 0, -40)})],
    "raise": [
        (.20, {"hips@": (0, .02, -.08), "chest": (12, 0, 8), "hand0@": (-.02, -.02, -.12), "head": (10, 0, 0)}),
        (C_, {"hips@": (0, -.02, .03), "chest": (-13, 0, -4), "hand0@": (-.04, -.08, .34), "hand0": (-6, 0, 0), "hand1@": (.10, .02, .05), "head": (-20, 0, 0)}, "out"),
        (.86, {"hips@": (0, -.02, .03), "chest": (-14, 0, -4), "hand0@": (-.04, -.08, .36), "hand0": (-8, 0, 0), "hand1@": (.10, .02, .07), "head": (-22, 0, 0)})],
    "barrage": [  # sweeps the field from left to right
        (.24, {"hips@": (0, .03, -.12), "chest": (8, 0, -24), "hand0@": (0, -.04, .05), "head": (0, 0, 8), "foot1@": (0, .10, 0)}),
        (C_, {"chest": (6, 0, -28), "hand0@": (0, -.04, .05), "hand0": (0, 0, -8)}),
        (.51, {"chest": (-14, 0, -14), "hand0@": (0, .13, .09), "hand0": (-16, 0, -6), "hips@": (0, .10, -.10), "foot1@": (0, .10, 0)}, "out"),
        (.60, {"chest": (6, 0, -8), "hand0@": (0, -.04, .05), "hand0": (0, 0, 0)}),
        (.66, {"chest": (-14, 0, 6), "hand0@": (0, .13, .09), "hand0": (-16, 0, 2)}, "out"),
        (.75, {"chest": (6, 0, 12), "hand0@": (0, -.04, .05), "hand0": (0, 0, 8)}),
        (.81, {"chest": (-17, 0, 28), "hand0@": (0, .15, .10), "hand0": (-20, 0, 10), "hips@": (0, .11, -.10), "foot1@": (0, .10, 0)}, "out"),
        (1.02, {"chest": (2, 0, 2), "hand0@": (0, 0, .01), "hand0": (2, 0, 0)})],
    "rain": [  # one arrow for the sky
        (.24, {"chest": (-22, 0, 4), "hips@": (0, .04, -.08), "hand0@": (.02, .08, -.06), "head": (-14, 0, 0), "arrow@": (0, 0, 0), "arrow*": (0, 0, 0)}),
        (C_ - .02, {"chest": (-26, 0, 6), "hand0@": (.03, .12, -.08), "arrow@": (0, 0, 0), "arrow*": (.5, .5, .5)}),
        (C_ + .12, {"chest": (-20, 0, -4), "hips@": (0, .02, .02), "hand0@": (.12, .16, .0), "arrow@": (0, -2.6, 0), "arrow*": (.2, .2, .2)}, "even"),
        (C_ + .16, {"arrow@": (0, -2.8, 0), "arrow*": (-.999, -.999, -.999)}),
        (.95, {"chest": (-16, 0, 0), "head": (-14, 0, 0), "arrow@": (0, 0, 0), "arrow*": (-.999, -.999, -.999)})],
    "whirl": [
        (.20, {"whole": (0, 0, 46), "hips@": (0, 0, -.12), "chest": (10, 0, 22), "hand0@": (.10, .10, .0), "hand0": (30, 0, 10)}, "out"),
        (C_, {"whole": (0, 0, -170), "hips@": (0, 0, -.09), "chest": (12, 0, -22), "hand0@": (.14, -.10, -.18), "hand0": (78, 0, 0), "hand1@": (-.10, .06, .08)}, "in"),
        (.72, {"whole": (0, 0, -340), "hips@": (0, 0, -.06), "chest": (12, 0, -26), "hand0@": (.14, -.10, -.18), "hand0": (80, 0, 0)}, "out"),
        (.86, {"whole": (0, 0, -360)}, "out")],
    "slam": [
        (.16, {"hips@": (0, .02, -.14), "chest": (16, 0, 0), "hand0@": (0, .06, -.06)}),
        (.32, {"whole@": (0, 0, .42), "hips@": (0, 0, .02), "chest": (-20, 0, 0), "hand0@": (-.06, .06, .34), "hand0": (-46, 0, 0), "foot0": (24, 0, 0), "foot1": (24, 0, 0)}, "out"),
        (C_, {"whole@": (0, 0, 0), "hips@": (0, -.10, -.20), "chest": (40, 0, 0), "hand0@": (-.14, -.28, -.40), "hand0": (98, 0, 0), "head": (-18, 0, 0), "foot0": (0, 0, 0), "foot1": (0, 0, 0)}, "in"),
        (.80, {"hips@": (0, -.10, -.18), "chest": (38, 0, 0), "hand0@": (-.14, -.28, -.40), "hand0": (96, 0, 0), "head": (-18, 0, 0)}, "out")],
    "shield": [
        (.22, {"hips@": (0, .04, .03), "chest": (-8, 0, -16), "hand1@": (0, -.04, .20), "hand0@": (0, .05, .06)}, "out"),
        (C_, {"hips@": (0, -.06, -.16), "chest": (16, 0, 26), "hand1@": (.14, -.16, -.02), "hand1": (-12, 0, 6), "hand0@": (.02, .04, .10), "head": (6, 0, -14)}, "in"),
        (.95, {"hips@": (0, -.06, -.16), "chest": (16, 0, 26), "hand1@": (.14, -.16, -.02), "hand1": (-12, 0, 6), "hand0@": (.02, .04, .10), "head": (6, 0, -14)}, "even")],
    "hover": [
        (.18, {"hips@": (0, 0, -.12), "chest": (10, 0, 0)}),
        (C_, {"whole@": (0, 0, .46), "hips@": (0, 0, 0), "chest": (8, 0, 0), "hand0@": (.10, -.05, -.02), "hand1@": (-.10, -.05, -.02), "foot0": (34, 0, 0), "foot1": (40, 0, 0), "foot0@": (0, .10, .04), "foot1@": (0, .16, .10)}, "out"),
        (.60, {"hand0@": (.10, .08, .04), "hand0": (-18, 0, 0), "hand1@": (-.10, -.05, -.02)}, "out"),
        (.74, {"whole@": (0, 0, .50), "hand0@": (.10, -.05, -.02), "hand1@": (-.10, .08, .04), "hand1": (-18, 0, 0), "foot0": (36, 0, 0), "foot1": (42, 0, 0)}),
        (.90, {"whole@": (0, 0, .44), "foot0@": (0, .10, .04), "foot1@": (0, .16, .10)})],
    "unload": [  # brakes, swings the crane out and leans after its load
        (.14, {"hull@": (0, -.16, -.02), "hull": (6, 0, 0)}, "out"),
        (.27, {"crane": (0, 0, 40), "hook@": (0, 0, -.10), "hull@": (0, -.14, 0), "hull": (-3, 0, 0)}),
        (C_, {"crane": (0, 0, 118), "hook@": (0, 0, -.42), "hull@": (0, -.14, -.02), "hull": (0, 10, 0)}),
        (.58, {"hull": (0, 5, 0)}),
        (.72, {"crane": (0, 0, 118), "hook@": (0, 0, -.05), "hull@": (0, -.14, .03), "hull": (0, -6, 0)}, "out"),
        (.86, {"hull": (0, 3, 0), "hull@": (0, -.12, 0)}),
        (1.04, {"crane": (0, 0, 30), "hook@": (0, 0, 0), "hull": (0, 0, 0)})],
    "salvo": [
        (.30, {"gun": (-14, 0, 0), "hull@": (0, 0, -.02)}),
        (C_, {"gun": (-14, 0, 0), "bore@": (0, 0, 0)}),
        (.50, {"bore@": (0, .34, -.14), "gun": (-20, 0, 0), "hull@": (0, .10, 0), "hull": (-3, 0, 0)}, "out"),
        (.62, {"bore@": (0, .0, 0), "gun": (-13, 0, 3)}),
        (.67, {"bore@": (0, .34, -.14), "gun": (-20, 0, 4), "hull@": (0, .13, 0)}, "out"),
        (.80, {"bore@": (0, 0, 0), "gun": (-13, 0, -3)}),
        (.85, {"bore@": (0, .36, -.14), "gun": (-21, 0, -4), "hull@": (0, .15, 0), "hull": (-4, 0, 0)}, "out"),
        (1.08, {"bore@": (0, 0, 0), "gun": (-4, 0, 0)})],
    "slamdown": [
        (.26, {"blade": (-26, 0, 0), "tower": (0, 0, -24), "hull": (-7, 0, 0), "hull@": (0, .10, .06), "arm0": (-40, 0, 0), "arm1": (-40, 0, 0)}, "out"),
        (C_, {"blade": (6, 0, 0), "tower": (12, 0, 0), "hull": (4, 0, 0), "hull@": (0, -.14, -.02), "arm0": (22, 0, -10), "arm1": (22, 0, 10)}, "in"),
        (.62, {"blade": (3, 0, 0), "tower": (8, 0, 0), "hull": (0, 0, 0), "hull@": (0, -.12, 0), "arm0": (18, 0, -8), "arm1": (18, 0, 8)})],
    "lockdown": [
        (.24, {"wallf@": (0, -.03, .20), "wallb@": (0, .03, .20), "wall0@": (.03, 0, .20), "wall1@": (-.03, 0, .20), "tower@": (0, 0, .06)}, "out"),
        (C_, {"wallf@": (0, -.10, -.03), "wallb@": (0, .10, -.03), "wall0@": (.10, 0, -.03), "wall1@": (-.10, 0, -.03), "tower@": (0, 0, -.03), "tower": (0, 0, 120), "hull@": (0, 0, -.03)}, "in"),
        (.95, {"wallf@": (0, -.10, -.03), "wallb@": (0, .10, -.03), "wall0@": (.10, 0, -.03), "wall1@": (-.10, 0, -.03), "tower": (0, 0, 360), "tower@": (0, 0, 0)})],
}
# What a mount does under its rider.
MOUNT = {
    "swing": [(.17, {"barrel@": (0, .06, -.03), "neck": (-8, 0, 8)}), (S_, {"barrel@": (0, -.10, .0), "neck": (14, 0, -8), "q0c@": (0, -.12, 0)}, "in"), (.5, {"barrel@": (0, -.10, -.02), "q0c@": (0, -.12, 0)})],
    "shoot": [(S_, {"neck": (6, 0, 0)}), (S_ + .06, {"barrel@": (0, .06, -.03), "neck": (-8, 0, 6)}, "out")],
    "joust": [(.17, {"neck": (-16, 0, 0), "q0c@": (0, .02, .12)}, "out"), (S_, {"neck": (24, 0, 0), "q0c@": (0, -.26, .0), "q1c@": (0, -.10, .10), "mjaw": (18, 0, 0)}, "in"), (.52, {"neck": (20, 0, 0), "q0c@": (0, -.26, 0), "q1c@": (0, -.10, 0)})],
    "raise": [(.20, {"barrel@": (0, .08, -.10), "barrel": (4, 0, 0), "neck": (16, 0, 0)}),
              (C_, {"barrel@": (0, .22, .20), "barrel": (-26, 0, 0), "neck": (4, 0, 0), "mjaw": (24, 0, 0), "q0c@": (0, .06, .66), "q1c@": (0, -.06, .52), "q0c": (60, 0, 0), "q1c": (50, 0, 0)}, "out"),
              (.74, {"barrel@": (0, .22, .20), "barrel": (-27, 0, 0), "mjaw": (18, 0, 0), "q0c@": (0, -.06, .56), "q1c@": (0, .06, .66), "q0c": (50, 0, 0), "q1c": (60, 0, 0)}),
              (1.02, {"barrel@": (0, .0, -.05), "barrel": (3, 0, 0), "neck": (10, 0, 0), "q0c@": (0, 0, 0), "q1c@": (0, 0, 0), "q0c": (0, 0, 0), "q1c": (0, 0, 0)}, "in")],
    "stand": [(.22, {"barrel@": (0, .03, .02), "neck": (-10, 0, 0), "q1c@": (0, 0, .16)}), (C_, {"barrel@": (0, -.03, -.07), "neck": (18, 0, 0), "q1c@": (0, -.04, 0), "mjaw": (14, 0, 0)}, "in"), (.95, {"barrel@": (0, -.03, -.07), "neck": (16, 0, 0)})],
}
MOUNT_FOR = {"smash": "swing", "thrust": "swing", "cross": "swing", "bash": "joust", "dual": "shoot", "whirl": "raise", "shield": "stand", "barrage": "stand", "slam": "raise", "hover": "raise"}


def mixed(*lists):
    """Key poses of several lists together."""
    return sorted((k for l in lists for k in l), key=lambda k: k[0])


def keys_for(rig, what):
    table = ATTACK if what == "attack" else SKILL
    name = rig.acts.get(what)
    keys = rig.acts.get(what + " keys") or table.get(name) or table["thrust" if what == "attack" else "raise"]
    body = rig.acts.get("body")
    if body == "rider":
        # whoever sits cannot jump or spin; the mount does its part
        keys = [(k[0], {c: v for c, v in k[1].items() if not c.startswith(("whole", "hips", "foot"))}, *k[2:]) for k in keys]
        keys = mixed(keys, MOUNT.get(name) or MOUNT[MOUNT_FOR.get(name, "stand" if what == "skill" else "swing")])
    if "hand0" not in rig.at and "hand1" in rig.at:
        keys = [(k[0], {c.replace("hand0", "hand1"): v for c, v in k[1].items()}, *k[2:]) for k in keys]
    return keys


def idle(rig, t, theme):
    """Breathing, looking around, shifting the weight: everything comes round once per loop."""
    a = math.tau * t / LONG["idle"]
    s, c = math.sin, math.cos
    deep = {"iron": .8, "eldritch": 1.5, "dragon": 1.1, "aether": .7}.get(theme, 1)
    out = {
        "hips@": (.006 * s(a), 0, -.010 * deep * (1 - c(a * 2)) * .5),
        "hips": (0, .6 * s(a), 0),
        "chest": (1.6 * deep * s(a * 2 - .6), 0, 1.6 * s(a)),
        "head": (1.5 * s(a * 2 - 1.4), 0, 5 * s(a + .8) + 2 * s(a * 2)),
        "hand0@": (0, .004 * s(a * 2 - 1), .010 * deep * s(a * 2 - 1.0)),
        "hand0": (1.4 * deep * s(a * 2 - 1.5), 0, 1.0 * s(a)),
        "hand1@": (0, .004 * s(a * 2 - .8), .010 * deep * s(a * 2 - .7)),
        "hand1": (1.4 * deep * s(a * 2 - 1.2), 0, 0),
        "barrel@": (0, 0, -.012 * deep * (1 - c(a * 2)) * .5),
        "barrel": (.7 * s(a * 2), 0, 0),
        "neck": (3.0 * deep * s(a * 2 - .5), 0, 5 * s(a)),
        "mhead": (3 * s(a * 2 - 1.2), 0, 4 * s(a - .6)),
        "mjaw": (3 + 3 * s(a * 2 + 1), 0, 0),
        "tower": (0, 0, 9 * s(a) + 3 * s(a * 2)),
        "gun": (3.5 * s(a), 0, 0),
        "crane": (0, 0, 14 * s(a)),
        "hook@": (0, 0, -.03 * (1 - c(a))),
        "blade": (-1.6 * (1 - c(a * 2)) * .5, 0, 0),
        "arm0": (3 * s(a * 2), 0, 0) if "drill0" in rig.at else (0, 0, 0),
        "arm1": (-3 * s(a * 2), 0, 0) if "drill1" in rig.at else (0, 0, 0),
    }
    if rig.acts.get("body") == "vehicle":  # the engine
        out["hull@"] = (0, 0, .012 * (1 - c(a * 2)) + .005 * s(a * 16))
        out["hull"] = (.8 * s(a * 2) + .15 * s(a * 11), .9 * s(a) + .18 * s(a * 13), 0)
    return out


def extra(rig, c, t, length, what, theme):
    """What turns, flaps and writhes by itself, on top of the key poses."""
    x = t / length
    wave = math.tau * x * max(1, round(length / 1.6))
    bump = math.sin(math.pi * x)
    for name, axis, turns in rig.acts.get("spin", []):
        n = turns if what == "idle" else max(1, round(turns)) * (2 if what == "skill" else 1)
        if what == "idle" and turns != int(turns):  # looks to and fro
            angle = 60 * math.sin(math.tau * x)
        else:
            angle = 360 * n * (x if what == "idle" else x * x * (3 - 2 * x))
        c[name] = tuple(angle if a == axis else v for a, v in zip("xyz", c.get(name, (0, 0, 0))))
    for name in rig.acts.get("drills", []):
        if what != "idle":
            c[name] = (0, 1440 * x * x * (3 - 2 * x), 0)
    go = c.get("hull@", (0, 0, 0))
    for name, r in rig.acts.get("wheels", []):
        c[name] = (math.degrees(go[1] / r) * -1, 0, 0)
        if rig.up[name] == "root":
            c[name + "@"] = (0, go[1], 0)
    flap = rig.acts.get("wings", 0)
    if flap:
        amp = {"idle": 4, "attack": 9, "skill": 22}[what] * flap
        beat = math.sin(wave) if what == "idle" else math.sin(math.tau * x * (2 if what == "attack" else 4)) * bump
        lift = 0 if what == "idle" else (12 if what == "skill" else 5) * flap * bump
        for i in range(8):
            side = 1 if i % 2 == 0 else -1
            name = "wing%d" % i
            if name in rig.at or name in rig.chains:
                c[name] = tuple(a + b for a, b in zip(c.get(name, (0, 0, 0)), (0, -side * (amp * beat * .6 + lift), side * amp * beat * .5)))
    for j, (name, much) in enumerate(rig.acts.get("writhe", {}).items()):
        amp = much * (1 if what == "idle" else 1 + 1.6 * bump) * (1 if what == "idle" else 1)
        gate = 1 if what == "idle" else min(1, x * 8, (1 - x) * 8)
        old = c.get(name, (0, 0, 0))
        c[name] = (old[0] + amp * gate * math.sin(wave + j * 1.9), old[1] + amp * gate * .8 * math.sin(wave + j * 2.7 + 1), old[2] + amp * gate * .7 * math.cos(wave + j * 1.3))
    for name, a in rig.acts.get("reach", {}).items():  # tentacles rise and come down together
        if what != "idle":
            up = play([(.18, {"r": (62, 0, 0)}, "out"), (S_, {"r": (-24, 0, 0)}, "in"), (.52, {"r": (-18, 0, 0)})] if what == "attack" else [(C_, {"r": (88, 0, 0)}, "out"), (.9, {"r": (80, 0, 0)})], t, length, theme).get("r", (0, 0, 0))[0]
            if what == "attack":  # those in front do the work
                up *= .35 + .65 * max(0, -math.sin(a))
            old = c.get(name, (0, 0, 0))
            c[name] = (old[0] + up * math.sin(a), old[1] - up * math.cos(a), old[2])
    for j, name in enumerate(rig.acts.get("pulse", [])):
        beat = max(0, math.sin(wave * (1 if what == "idle" else 2) + j * 1.7)) ** 2
        c[name + "*"] = ((.07 * beat if what == "idle" else (.10 if what == "attack" else .22) * bump * (.6 + .4 * math.sin(math.tau * x * 4 + j))),) * 3
    for j, name in enumerate(rig.acts.get("bites", [])):
        c[name] = ((4 + 4 * math.sin(wave + j * 2), 0, 0) if what == "idle" else play([(.18, {"r": (34, 0, 0)}, "out"), (S_ + .03, {"r": (-6, 0, 0)}, "in")] if what == "attack" else [(C_, {"r": (38, 0, 0)}, "out"), (.92, {"r": (34, 0, 0)})], t, length, theme).get("r", (0, 0, 0)))
    if "jaw" in rig.at and "jaw" not in c:
        c["jaw"] = ((2.5 + 2.5 * math.sin(wave * 2), 0, 0) if what == "idle" else play([(.18, {"r": (30, 0, 0)}, "out"), (S_ + .02, {"r": (3, 0, 0)}, "in")] if what == "attack" else [(C_, {"r": (36, 0, 0)}, "out"), (.92, {"r": (33, 0, 0)})], t, length, theme).get("r", (0, 0, 0)))
    if what == "idle":  # a light wind
        for j, name in enumerate(rig.chains):
            if name not in rig.acts.get("writhe", {}):
                old = c.get(name, (0, 0, 0))
                c[name] = (old[0] + 3.5 * math.sin(wave - j), old[1] + 1.5 * math.sin(wave + 1.3 + j), old[2])
    for name, value in rig.acts.get(what + " also", lambda *_: {})(t, x).items():
        c[name] = tuple(a + b for a, b in zip(c.get(name, (0, 0, 0)), value))
    return c


def outline(g, rig):
    """{bone: its outermost points, seen from its joint}, out of the finished mesh."""
    def read(name, kind, width):
        a = g.doc["accessors"][g.doc["meshes"][0]["primitives"][0]["attributes"][name]]
        return np.frombuffer(bytes(g.blob), kind, a["count"] * width, g.doc["bufferViews"][a["bufferView"]]["byteOffset"]).reshape(-1, width)
    co = read("POSITION", np.float32, 3)
    co = np.stack([co[:, 0], -co[:, 2], co[:, 1]], 1)
    main = read("JOINTS_0", np.uint16, 4)[np.arange(len(co)), read("WEIGHTS_0", np.float32, 4).argmax(1)]
    ways = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], np.float32)
    out = {}
    for i, b in enumerate(rig.order):
        own = co[main == i]
        if len(own):
            out[b] = [Vector(p) - rig.at[b] for p in own[np.unique((own @ ways.T).argmax(0))].tolist()]
    return out


def above_ground(rig, c):
    """What a hand holds stops at the floor: the wrist gives way first, then the arm."""
    for _, _, hand in rig.arms:
        held = [hand]
        for b in rig.order:
            if rig.up[b] in held:
                held.append(b)

        def low():
            pose = rig.solve(c)
            return min(((pose[b][1] + pose[b][0] @ p).z for b in held for p in rig.outline.get(b, [])), default=0)
        deep = low()
        if deep >= 0:
            continue
        x, y, z = c.get(hand, (0, 0, 0))
        small, big = 0, min(max(x, 0), 50)
        for _ in range(7):
            half = (small + big) / 2
            c[hand] = (x - half, y, z)
            deep = low()
            small, big = (half, big) if deep < 0 else (small, half)
        c[hand] = (x - big, y, z)
        body = rig.up[next(a for a in rig.arms if a[2] == hand)[0]]
        for _ in range(6):  # a stretched arm follows only partly
            deep = low()
            if deep > -.005:
                break
            up = rig.solve(c)[body][0].inverted() @ Vector((0, 0, -deep))
            c[hand + "@"] = tuple(a + b for a, b in zip(c.get(hand + "@", (0, 0, 0)), up))


def sample(rig, what, theme):
    """[{bone: (rotation, joint)}] for every frame of a move."""
    length = LONG[what]
    n = round(length * FPS) + 1
    keys = None if what == "idle" else keys_for(rig, what)
    big = rig.acts.get("scale", 1.0)
    shiver = theme == "eldritch" and what == "skill"
    poses = []
    for f in range(n):
        t = f / FPS
        if what == "idle":
            c = idle(rig, t, theme)
        else:
            c = play(keys, t, length, theme)
        c = extra(rig, c, t, length, what, theme)
        if big != 1:
            c = {name: tuple(x * big for x in v) if name.endswith("@") else v for name, v in c.items()}
        if shiver:  # something inside shakes it
            much = 1.6 * math.sin(math.pi * t / length) ** 2
            for name in ("chest", "body", "neck", "mhead"):
                v = c.get(name, (0, 0, 0))
                c[name] = (v[0] + much * math.sin(t * 71), v[1] + much * math.sin(t * 83 + 1), v[2])
        if what != "idle":
            above_ground(rig, c)
        poses.append(rig.solve(c))
    for pose in poses:  # how the bones stand to their parents, before the chains swing
        pose["local"] = {b: local(rig, pose, b) for b in rig.order if rig.up[b] and b in pose}
    spring(rig, poses, what == "idle", theme)
    for pose in poses:
        pose.pop("local")
    return poses


def local(rig, pose, b):
    """(translation, rotation) of a bone in its parent."""
    p = rig.up[b]
    r, o = pose[p]
    q, j = pose[b]
    inv = r.inverted()
    return inv @ (j - o), inv @ q


# --- The file

def corners(me):
    """Points of the mesh as a graphics card wants them: one for every different corner."""
    n = len(me.loops)
    at = np.empty(n, np.int32)
    me.loops.foreach_get("vertex_index", at)
    normal = np.empty(n * 3, np.float32)
    me.corner_normals.foreach_get("vector", normal)
    normal = normal.reshape(-1, 3)
    maps = []
    for uv in me.uv_layers:
        a = np.empty(n * 2, np.float32)
        uv.data.foreach_get("uv", a)
        a = a.reshape(-1, 2)
        a[:, 1] = 1 - a[:, 1]
        maps.append(a)
    key = np.hstack([at[:, None].astype(np.float64), np.round(normal, 3), *[np.round(m, 5) for m in maps[:1]]])
    _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tri)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    return at[first], co.reshape(-1, 3)[at[first]], normal[first], [m[first] for m in maps], back.ravel()[tri].astype(np.uint32)


def axes(a):
    """Blender's z-up to y-up."""
    a = np.asarray(a, np.float32)
    return np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)


class Glb:
    def __init__(self):
        self.doc = {"asset": {"version": "2.0", "generator": "chess-war"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [{}]}
        self.blob = bytearray()

    def add(self, a, kind, target=None, bounds=False):
        a = np.ascontiguousarray(a)
        code = {"float32": 5126, "uint32": 5125, "uint16": 5123}[a.dtype.name]
        view = {"buffer": 0, "byteOffset": len(self.blob), "byteLength": a.nbytes}
        if target:
            view["target"] = target
        self.blob += a.tobytes()
        self.blob += b"\0" * (-len(self.blob) % 4)
        self.doc["bufferViews"].append(view)
        acc = {"bufferView": len(self.doc["bufferViews"]) - 1, "componentType": code, "count": len(a), "type": kind}
        if bounds:
            flat = a.reshape(len(a), -1)
            acc["min"], acc["max"] = flat.min(0).tolist(), flat.max(0).tolist()
        self.doc["accessors"].append(acc)
        return len(self.doc["accessors"]) - 1

    def write(self, path):
        self.doc["buffers"][0]["byteLength"] = len(self.blob)
        text = json.dumps(self.doc, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(self.blob)))
            f.write(struct.pack("<I4s", len(text), b"JSON") + text)
            f.write(struct.pack("<I4s", len(self.blob), b"BIN\0") + bytes(self.blob))


def moves(g, rig, theme):
    """Adds idle, attack and skill."""
    names = rig.order
    rig.outline = outline(g, rig)
    g.doc["animations"] = []
    for what in ("idle", "attack", "skill"):
        poses = sample(rig, what, theme)
        times = g.add(np.arange(len(poses), dtype=np.float32) / FPS, "SCALAR", None, True)
        anim = {"name": what + ("-loop" if what == "idle" else ""), "samplers": [], "channels": []}
        for i, b in enumerate(names):
            if b == "root":
                continue
            steps = [local(rig, pose, b) for pose in poses]
            move = axes([s[0] for s in steps])
            quat = np.array([(q.x, q.z, -q.y, q.w) for _, q in steps], np.float32)
            for j in range(1, len(quat)):
                if quat[j] @ quat[j - 1] < 0:
                    quat[j] *= -1
            rest = np.array(g.doc["nodes"][i + 2]["translation"], np.float32)
            size = np.array([[pose["size"].get(b, 1.0)] * 3 for pose in poses], np.float32)
            for path_, data, kind, still in (("scale", size, "VEC3", np.abs(size - 1).max() < 1e-3), ("translation", move, "VEC3", np.abs(move - rest).max() < 5e-4), ("rotation", quat, "VEC4", np.abs(quat[:, :3]).max() < 5e-4)):
                if not still:
                    anim["channels"].append({"sampler": len(anim["samplers"]), "target": {"node": i + 2, "path": path_}})
                    anim["samplers"].append({"input": times, "output": g.add(data, kind), "interpolation": "LINEAR"})
        g.doc["animations"].append(anim)


def remake_moves(path, k, theme):
    """Gives a finished model new moves; its mesh and pictures stay."""
    with open(path, "rb") as f:
        raw = f.read()
    n = struct.unpack("<I", raw[12:16])[0]
    g = Glb()
    g.doc = json.loads(raw[20:20 + n])
    if "skins" not in g.doc:  # lies still
        return
    rig = Rig(k)
    joints = [g.doc["nodes"][i]["name"] for i in g.doc["skins"][0]["joints"]]
    if joints != [b.replace(".", "_") for b in rig.order]:
        raise ValueError("%s has other bones now: build it again" % path)
    first = min(s[q] for a in g.doc["animations"] for s in a["samplers"] for q in ("input", "output"))
    view = g.doc["accessors"][first]["bufferView"]
    g.blob = bytearray(raw[28 + n:][:g.doc["bufferViews"][view]["byteOffset"]])
    del g.doc["accessors"][first:], g.doc["bufferViews"][view:]
    moves(g, rig, theme)
    g.write(path)


def export(ob, path, k=None, theme="normal", soft=()):
    """Writes the model; with a kit also its skeleton and its three moves."""
    g = Glb()
    point, co, normal, maps, tri = corners(ob.data)
    prim = {"attributes": {"POSITION": g.add(axes(co), "VEC3", 34962, True), "NORMAL": g.add(axes(normal), "VEC3", 34962)}, "indices": g.add(tri, "SCALAR", 34963)}
    for i, uv in enumerate(maps):
        prim["attributes"]["TEXCOORD_%d" % i] = g.add(uv, "VEC2", 34962)
    g.doc["meshes"].append({"name": "Model", "primitives": [prim]})
    if k is None:
        g.doc["nodes"] = [{"name": "Model", "mesh": 0}]
        g.write(path)
        return
    rig = Rig(k)
    names = rig.order
    ids, val = strongest(weights(ob, k, soft))
    remap = np.array([names.index(b) for b in k.bones], np.uint16)
    prim["attributes"]["JOINTS_0"] = g.add(remap[ids[point]], "VEC4", 34962)
    prim["attributes"]["WEIGHTS_0"] = g.add(val[point], "VEC4", 34962)
    nodes = g.doc["nodes"] = [{"name": "Rig", "children": [1, 2]}, {"name": "Model", "mesh": 0, "skin": 0}]
    for b in names:
        p = rig.up[b]
        nodes.append({"name": b.replace(".", "_"), "translation": axes(rig.at[b] - (rig.at[p] if p else Vector())).tolist()})
    for i, b in enumerate(names):
        kids = [names.index(c) + 2 for c in names if rig.up[c] == b]
        if kids:
            nodes[i + 2]["children"] = kids
    inverse = np.tile(np.eye(4, dtype=np.float32), (len(names), 1, 1))
    for i, b in enumerate(names):
        inverse[i, 3, :3] = -axes(rig.at[b])  # columns behind each other
    g.doc["skins"] = [{"joints": [i + 2 for i in range(len(names))], "skeleton": 2, "inverseBindMatrices": g.add(inverse.reshape(-1, 16), "MAT4")}]
    moves(g, rig, theme)
    g.write(path)
