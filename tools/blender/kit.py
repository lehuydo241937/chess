"""Modelling kit: shapes, what they are made of, and which bone moves them.

Conventions: Z up, one board square is 2x2, a piece stands on z=0 and faces -Y.
`Team` and `Ring` are materials that the game colours for White and Black.

Every shape is a "part". Parts that move as one in the transformation scenes are a "unit":
its centre, a random number, what it is and the joint it turns around go along to the game.
`sculpt` fuses the parts, `paint` gives them their surface, `rig` lets them move.
"""
import contextlib
import functools
import math
import random
import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
import sculpt

# What a part can be, in the order of ModelParts.KINDS in the game.
KINDS = ("base", "body", "legs", "torso", "shoulder", "arm", "head", "gear", "weapon", "mount", "wheel", "wing", "cloth", "spike", "sac", "core")
# Shapes of these kinds that touch each other move as one.
CLUSTERS = ("weapon", "gear", "head")
# Where a part without a joint of its own is attached: how much of the way out from the axis.
ROOTS = {"torso": 0, "shoulder": .45, "gear": .25, "legs": .55, "wheel": .55, "mount": .4, "body": 0}


def part_of(kind, join=False, joint=None):
    """Everything the decorated function builds is of this kind."""
    def wrap(fn):
        @functools.wraps(fn)
        def run(k, *args, **more):
            with k.kind(kind, joint, join):
                return fn(k, *args, **more)
        return run
    return wrap


def rot(x=0, y=0, z=0):
    return Euler((math.radians(x), math.radians(y), math.radians(z))).to_matrix().to_4x4()


class Kit:
    def __init__(self):
        self.bm = bmesh.new()  # the shape that is being made
        self.made = []  # finished ones: (part, material index, points, faces, [flow of each face])
        self.mats = []
        self.stack = [Matrix.Identity(4)]
        self.parts = 0
        self.held = 0
        self.frames = []
        self.alias = None
        self.groups = 0
        self.what = {}  # part: (kind, joint, group)
        self.tips = []  # hands, for the weapons they hold
        self.welds = False  # weld beads between big plates
        self.voxel = .008  # finest detail of the sculpt
        self.budget = 24000  # triangles in the game
        self.pixels = 0  # width of the pictures, 0: by size
        self.bones = {"root": (Vector((0, 0, 0)), None)}  # name: (joint, parent)
        self.chains = {}  # name: its bones, one behind the other
        self.held_by = ["root"]
        self.skins = [None]
        self.cutting = None
        self.carving = False
        self.carved = set()
        self.relief = 0
        self.reliefs = 0
        self.acts = {}  # what `rig` needs to know to move it

    # --- transforms: with k.at((x, y, z), rx, ry, rz, scale): ...
    def at(self, loc=(0, 0, 0), rx=0, ry=0, rz=0, s=1.0):
        sc = s if isinstance(s, (tuple, list)) else (s, s, s)
        m = Matrix.Translation(loc) @ rot(rx, ry, rz) @ Matrix.Diagonal((*sc, 1))
        kit = self

        class Ctx:
            def __enter__(self):
                kit.stack.append(kit.stack[-1] @ m)

            def __exit__(self, *_):
                kit.stack.pop()
        return Ctx()

    def whole(self):
        """Everything built inside counts as one part."""
        kit = self

        class Ctx:
            def __enter__(self):
                if kit.held == 0:
                    kit.parts += 1
                kit.held += 1

            def __exit__(self, *_):
                kit.held -= 1
        return Ctx()

    @contextlib.contextmanager
    def kind(self, name, joint=None, join=False):
        """Says what the parts built inside are and what they turn around. With `join`
        they move as one, whatever is said further in."""
        if join:
            self.groups += 1
        self.frames.append((name, self.stack[-1] @ Vector(joint) if joint is not None else None, self.groups if join else 0))
        yield
        self.frames.pop()

    @contextlib.contextmanager
    def called(self, name):
        """Everything built inside is of this kind, however it is put together."""
        self.alias = name
        yield
        self.alias = None

    def bone(self, name, joint, parent="root"):
        """Adds a bone that turns around `joint`, given in the current place."""
        self.bones[name] = (self.stack[-1] @ Vector(joint), parent)
        return name

    def chain(self, name, points, parent="root"):
        """Bones along a line of points, for tails, necks, tentacles and cloth. What is built
        on the chain bends smoothly with all of them."""
        self.chains[name] = []
        for i, p in enumerate(points):
            self.chains[name].append(self.bone("%s.%d" % (name, i), p, parent))
            parent = self.chains[name][-1]
        return name

    @contextlib.contextmanager
    def cut(self, sort="hard"):
        """What is built inside is taken away from the unit it belongs to."""
        self.cutting = sort
        yield
        self.cutting = None

    @contextlib.contextmanager
    def carve(self):
        """Hard things with flowing forms: their shapes melt into each other like flesh."""
        self.carving = True
        yield
        self.carving = False

    @contextlib.contextmanager
    def fine(self):
        """Small ornaments: sculpted for themselves, much finer than what they sit on."""
        if self.relief:
            yield
            return
        self.reliefs += 1
        self.relief = self.reliefs
        yield
        self.relief = 0

    @contextlib.contextmanager
    def along(self, a, b, front=(0, -1, 0)):
        """Builds in a frame that starts at a, has z towards b and -y towards `front`.
        Gives the distance."""
        a, b, front = Vector(a), Vector(b), Vector(front)
        z = (b - a).normalized()
        y = -(front - z * front.dot(z))
        y = (y if y.length > 1e-4 else z.orthogonal()).normalized()
        m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
        self.stack.append(self.stack[-1] @ Matrix.Translation(a) @ m)
        yield (b - a).length
        self.stack.pop()

    @contextlib.contextmanager
    def facing(self, loc, normal, up=(0, 0, 1)):
        """Builds something flat that looks along `normal`: -y there, z upwards."""
        y = -Vector(normal).normalized()
        z = Vector(up)
        z = (z - y * z.dot(y)).normalized()
        self.stack.append(self.stack[-1] @ Matrix.Translation(loc) @ Matrix((y.cross(z), y, z)).transposed().to_4x4())
        yield
        self.stack.pop()

    @contextlib.contextmanager
    def on(self, name):
        """What is built inside hangs on this bone or chain."""
        assert name in self.bones or name in self.chains, name
        self.held_by.append(name)
        yield
        self.held_by.pop()

    @contextlib.contextmanager
    def skin(self, name):
        """Soft parts built inside grow together, whatever they are; "" keeps each unit apart."""
        self.skins.append(name)
        yield
        self.skins.pop()

    def now(self):
        """(kind, joint, group) of what is being built."""
        kind, joint, group = next((f for f in self.frames if f[2]), self.frames[-1] if self.frames else (None, None, 0))
        return self.alias or kind, joint, group

    def both(self, fn):
        """Runs fn(sign) for the right and the left side."""
        for sx in (1, -1):
            fn(sx)

    def _finish(self, geom_verts, mat, loc, r, bevel=0.0, flow=None):
        m = self.stack[-1] @ Matrix.Translation(loc) @ rot(*r)
        if bevel > 0:
            edges = list({e for v in geom_verts for e in v.link_edges})
            res = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=3, affect="EDGES", profile=.5)
            verts = set(res["verts"]) | {v for v in geom_verts if v.is_valid}
        else:
            verts = set(geom_verts)
        if mat not in self.mats:
            self.mats.append(mat)
        if self.held == 0:
            self.parts += 1
        along = (m.to_3x3() @ Vector((0, 0, 1))).normalized()[:]
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.verts.index_update()
        flip = m.determinant() < 0
        faces = [[v.index for v in (reversed(f.verts) if flip else f.verts)] for f in bm.faces]
        flows = [flow[f][:] if flow else along for f in bm.faces]
        self.made.append((self.parts, self.mats.index(mat), [(m @ v.co)[:] for v in bm.verts], faces, flows))
        if self.carving:
            self.carved.add(self.parts)
        self.what.setdefault(self.parts, self.now() + (mat, self.held_by[-1], self.skins[-1], self.cutting, self.relief))
        bm.clear()

    # --- shapes
    def box(self, size, loc=(0, 0, 0), mat="Team", r=(0, 0, 0), bevel=.04, taper=1.0):
        """Box centred on loc. taper scales the top face."""
        v = bmesh.ops.create_cube(self.bm, size=1)["verts"]
        for p in v:
            t = taper if p.co.z > 0 else 1
            tx, ty = t if isinstance(t, tuple) else (t, t)
            p.co = Vector((p.co.x * size[0] * tx, p.co.y * size[1] * ty, p.co.z * size[2]))
        self._finish(v, mat, loc, r, min(bevel, min(size) * .3))

    def cyl(self, r1, r2, h, loc=(0, 0, 0), mat="Team", r=(0, 0, 0), seg=8, bevel=0.0):
        """Cylinder or cone standing on loc."""
        seg = fine(seg)
        v = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=max(r1, .001), radius2=max(r2, .001), depth=h)["verts"]
        bmesh.ops.translate(self.bm, vec=(0, 0, h / 2), verts=v)
        bmesh.ops.rotate(self.bm, matrix=rot(0, 0, 180 / seg).to_3x3(), verts=v)
        self._finish(v, mat, loc, r, bevel)

    def ball(self, rad, loc=(0, 0, 0), mat="Team", sub=1, s=(1, 1, 1), r=(0, 0, 0)):
        v = bmesh.ops.create_icosphere(self.bm, subdivisions=4 if sub else 2, radius=1)["verts"]
        for p in v:
            p.co = Vector((p.co.x * rad * s[0], p.co.y * rad * s[1], p.co.z * rad * s[2]))
        self._finish(v, mat, loc, r)

    def lathe(self, profile, mat="Team", loc=(0, 0, 0), r=(0, 0, 0), seg=10):
        """Turns [(radius, z), ...] around Z."""
        seg = fine(seg)
        rings = []
        for rad, z in profile:
            rings.append([self.bm.verts.new((math.cos(a) * max(rad, .002), math.sin(a) * max(rad, .002), z))
                          for a in (2 * math.pi * (i + .5) / seg for i in range(seg))])
        for a, b in zip(rings, rings[1:]):
            for i in range(seg):
                self.bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
        self.bm.faces.new(list(reversed(rings[0])))
        self.bm.faces.new(rings[-1])
        self._finish([v for ring in rings for v in ring], mat, loc, r)

    def plate(self, outline, thick, mat="Team", loc=(0, 0, 0), r=(0, 0, 0), bevel=0.0):
        """Extrudes an (x, z) outline along Y; the shape faces the front."""
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
        pts = outline if area > 0 else list(reversed(outline))
        f = [self.bm.verts.new((x, -thick / 2, z)) for x, z in pts]
        b = [self.bm.verts.new((x, thick / 2, z)) for x, z in pts]
        self.bm.faces.new(f)
        self.bm.faces.new(list(reversed(b)))
        n = len(pts)
        for i in range(n):
            self.bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))
        self._finish(f + b, mat, loc, r, bevel)

    def tube(self, pts, radii, mat="Team", seg=6):
        """Tapering tube through points: tentacles, horns, cables, limbs."""
        pts = [Vector(p) for p in pts]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(pts)
        if len(pts) > 3:
            pts, radii = curve(pts, radii)
        seg = fine(seg)
        rings, up = [], None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if up is None:
                up = Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((0, 1, 0))
            elif abs(d.dot(up)) > .95:  # carried along the line, so that the skin is never twisted
                up = d.orthogonal()
            side = d.cross(up).normalized()
            up = side.cross(d).normalized()
            rad = max(radii[i], .004)
            rings.append([self.bm.verts.new(p + (side * math.cos(a) + up * math.sin(a)) * rad)
                          for a in (2 * math.pi * j / seg for j in range(seg))])
        flow = {}
        for n, (a, b) in enumerate(zip(rings, rings[1:])):
            way = ((self.stack[-1].to_3x3() @ (pts[n + 1] - pts[n])) or Vector((0, 0, 1))).normalized()
            for i in range(seg):
                flow[self.bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))] = way
        flow[self.bm.faces.new(rings[0])] = way
        flow[self.bm.faces.new(list(reversed(rings[-1])))] = way
        self._finish([v for ring in rings for v in ring], mat, (0, 0, 0), (0, 0, 0), flow=flow)

    def ring(self, rad, thick, loc=(0, 0, 0), mat="Team", r=(0, 0, 0), seg=12, arc=360, h=None):
        """Square-section ring or arc in the XY plane."""
        h = h or thick
        seg = fine(seg)
        n = seg
        cols = []
        for i in range(n + (1 if arc < 360 else 0)):
            a = math.radians(arc * i / n)
            cols.append([self.bm.verts.new((math.cos(a) * q, math.sin(a) * q, z))
                         for q, z in ((rad - thick / 2, -h / 2), (rad + thick / 2, -h / 2), (rad + thick / 2, h / 2), (rad - thick / 2, h / 2))])
        pairs = list(zip(cols, cols[1:])) + ([(cols[-1], cols[0])] if arc >= 360 else [])
        for a, b in pairs:
            for j in range(4):
                self.bm.faces.new((a[j], b[j], b[(j + 1) % 4], a[(j + 1) % 4]))
        if arc < 360:
            self.bm.faces.new(list(reversed(cols[0])) if True else cols[0])
            self.bm.faces.new(cols[-1])
        self._finish([v for c in cols for v in c], mat, loc, r)

    def torus(self, rad, r2, loc=(0, 0, 0), mat="Team", r=(0, 0, 0), arc=360, start=0, seg=40, s=(1, 1, 1)):
        """Round ring or arc in the XY plane, with round ends."""
        n = max(6, round(seg * arc / 360))
        pts = [(math.cos(math.radians(start + arc * i / n)) * rad * s[0], math.sin(math.radians(start + arc * i / n)) * rad * s[1], 0) for i in range(n + 1)]
        with self.at(loc, *r):
            self.line(pts, r2, mat, closed=arc >= 360)

    def line(self, pts, rad, mat="Team", closed=False, seg=10):
        """A rod of even thickness that follows the points exactly."""
        pts = [Vector(p) for p in pts]
        if closed:
            pts = pts[:-1]
        n = len(pts)
        rings, up = [], None
        for i, p in enumerate(pts):
            d = ((pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)]) - (pts[i - 1] if closed or i else pts[0])).normalized()
            side = d.cross(up if up and abs(d.dot(up)) < .95 else d.orthogonal()).normalized()
            up = side.cross(d).normalized()
            rings.append([self.bm.verts.new(p + (side * math.cos(a) + up * math.sin(a)) * rad) for a in (math.tau * j / seg for j in range(seg))])
        flow = {}
        for i in range(n if closed else n - 1):
            a, b = rings[i], rings[(i + 1) % n]
            way = (self.stack[-1].to_3x3() @ (pts[(i + 1) % n] - pts[i])).normalized()
            best = min(range(seg), key=lambda q: (a[0].co - b[q].co).length) if closed and i == n - 1 else 0
            for j in range(seg):
                flow[self.bm.faces.new((a[j], b[(j + best) % seg], b[(j + 1 + best) % seg], a[(j + 1) % seg]))] = way
        if not closed:
            flow[self.bm.faces.new(rings[0])] = way
            flow[self.bm.faces.new(list(reversed(rings[-1])))] = way
        self._finish([v for r in rings for v in r], mat, (0, 0, 0), (0, 0, 0), flow=flow)

    def shell(self, rad, lo=0, hi=90, a0=0, a1=360, thick=.035, mat="Team", loc=(0, 0, 0), r=(0, 0, 0), s=(1, 1, 1), wave=None):
        """Part of a hollow ball: `lo` to `hi` degrees above its equator, `a0` to `a1` around
        it (0 is +x, -90 the front). `wave(angle)` moves the lower rim up or down in degrees."""
        full = a1 - a0 >= 360
        n, m = 14, 48 if full else max(8, round((a1 - a0) / 8))
        sides = []
        for q in (rad, rad - thick):
            rows = []
            for i in range(n + 1):
                row = []
                for j in range(m if full else m + 1):
                    a = a0 + (a1 - a0) * j / m
                    low = lo + (wave(a) if wave else 0)
                    e = math.radians(low + (min(hi, 89.5) - low) * i / n)
                    a = math.radians(a)
                    row.append(self.bm.verts.new((math.cos(a) * math.cos(e) * q * s[0], math.sin(a) * math.cos(e) * q * s[1], math.sin(e) * q * s[2])))
                rows.append(row)
            sides.append(rows)
        o, u = sides
        w = len(o[0])
        for i in range(n):
            for j in range(w if full else w - 1):
                k = (j + 1) % w
                self.bm.faces.new((o[i][j], o[i][k], o[i + 1][k], o[i + 1][j]))
                self.bm.faces.new((u[i][j], u[i + 1][j], u[i + 1][k], u[i][k]))
        for j in range(w if full else w - 1):
            k = (j + 1) % w
            self.bm.faces.new((o[0][j], u[0][j], u[0][k], o[0][k]))
            self.bm.faces.new((o[n][j], o[n][k], u[n][k], u[n][j]))
        if not full:
            for i in range(n):
                self.bm.faces.new((o[i][0], o[i + 1][0], u[i + 1][0], u[i][0]))
                self.bm.faces.new((o[i][-1], u[i][-1], u[i + 1][-1], o[i + 1][-1]))
        self._finish([v for q in sides for row in q for v in row], mat, loc, r)

    def gear(self, rad, thick, loc=(0, 0, 0), mat="Team", r=(0, 0, 0), teeth=8):
        pts = []
        for i in range(teeth * 4):
            a = 2 * math.pi * i / (teeth * 4)
            q = rad if i % 4 in (0, 1) else rad * .78
            pts.append((math.cos(a) * q, math.sin(a) * q))
        self.plate(pts, thick, mat, loc, r)

    def drape(self, rows, mat="Team", thick=.05, inward=(0, 0, 0)):
        """Cloth or plating through a grid of points. The back side lies `thick` further
        along the surface normal; `inward` pushes the middle columns for folds."""
        g = [[Vector(p) for p in row] for row in rows]
        n, m = len(g), len(g[0])
        for row in g:
            for j in range(1, m - 1):
                row[j] += Vector(inward) * (1 if j % 2 else -1)
        back = []
        for i in range(n):
            line = []
            for j in range(m):
                u = g[min(i + 1, n - 1)][j] - g[max(i - 1, 0)][j]
                v = g[i][min(j + 1, m - 1)] - g[i][max(j - 1, 0)]
                q = u.cross(v)
                line.append(g[i][j] + (q.normalized() if q.length > 1e-6 else Vector((0, 1, 0))) * thick)
            back.append(line)
        a = [[self.bm.verts.new(p) for p in row] for row in g]
        b = [[self.bm.verts.new(p) for p in row] for row in back]
        for i in range(n - 1):
            for j in range(m - 1):
                self.bm.faces.new((a[i][j], a[i][j + 1], a[i + 1][j + 1], a[i + 1][j]))
                self.bm.faces.new((b[i][j], b[i + 1][j], b[i + 1][j + 1], b[i][j + 1]))
        rim = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]
        for (i, j), (p, q) in zip(rim, rim[1:] + rim[:1]):
            self.bm.faces.new((a[i][j], a[p][q], b[p][q], b[i][j]))
        self._finish([v for row in a + b for v in row], mat, (0, 0, 0), (0, 0, 0))

    # --- output
    def units(self):
        """Which parts move together: ({part: unit}, {unit: (centre, joint, kind)})."""
        heavy, box = {}, {}
        for p, _, points, faces, _ in self.made:
            co = np.array(points)
            a = np.array([co[f[0]] for f in faces])
            b = np.array([co[f[len(f) // 3]] for f in faces])
            c = np.array([co[f[2 * len(f) // 3]] for f in faces])
            size = np.linalg.norm(np.cross(b - a, c - a), axis=1) * .5
            h = heavy.setdefault(p, [Vector(), 0.0])
            h[0] += Vector(((a + b + c) / 3 * size[:, None]).sum(0))
            h[1] += float(size.sum())
            lo, hi = box.get(p, (np.full(3, 9.0), np.full(3, -9.0)))
            box[p] = (np.minimum(lo, co.min(0)), np.maximum(hi, co.max(0)))
        self.extent = {p: float(sorted(hi - lo)[1]) for p, (lo, hi) in box.items()}
        kind = {p: self.what[p][0] or {"Bone": "spike", "EldGlow": "sac"}.get(self.what[p][3], "body") for p in heavy}
        unit_of = {p: ("group", self.what[p][2]) if self.what[p][2] else ("part", p) for p in heavy}
        for name in CLUSTERS:
            loose = [p for p in heavy if kind[p] == name and not self.what[p][2]]
            for i, p in enumerate(loose):
                for q in loose[:i]:
                    if unit_of[p] != unit_of[q] and all(box[p][0][a] <= box[q][1][a] + .01 and box[q][0][a] <= box[p][1][a] + .01 for a in range(3)):
                        old, new = unit_of[p], unit_of[q]
                        unit_of.update({r: new for r in loose if unit_of[r] == old})
        about = {}
        for u in set(unit_of.values()):
            ps = [p for p in heavy if unit_of[p] == u]
            c = sum((heavy[p][0] for p in ps), Vector()) / max(sum(heavy[p][1] for p in ps), 1e-9)
            joint = next((self.what[p][1] for p in ps if self.what[p][1] is not None), None)
            if joint is None and kind[ps[0]] == "weapon":
                near = min(self.tips, key=lambda t: (t - c).length, default=None)
                if near is not None and (near - c).length < .9:
                    joint = near
            if joint is None:
                out = ROOTS.get(kind[ps[0]], 1)
                joint = Vector((c.x * out, c.y * out, c.z))
            about[u] = (c, joint, kind[ps[0]])
        return unit_of, about

    def shapes(self, dice):
        """What `sculpt` fuses, group by group: [(group, class, verts, faces, data)], and the
        units: [(centre, joint, kind, luck)]."""
        unit_of, about = self.units()
        order = sorted(about)
        number = {u: i for i, u in enumerate(order)}
        info = [(*about[u], dice.random()) for u in order]
        names = list(self.bones) + list(self.chains)
        groups = {}
        for shape in self.made:
            p, m = shape[:2]
            kind, _, _, _, _, skin, cut, relief = self.what[p]
            sort = cut or sculpt.kind_of(self.mats[m], kind)
            if p in self.carved and sort == sculpt.HARD:
                sort = sculpt.SOFT
            stiff = " " + self.what[p][4] if sort == sculpt.HARD else ""  # must not stretch
            if relief:
                key = ("fine", str(relief) + stiff, sort)
            elif skin or (skin is None and sort in (sculpt.SOFT, sculpt.BONY) and about[unit_of[p]][2] not in ("weapon", "gear", "base")):
                key = ("skin", skin or "", sort)
            else:
                key = ("unit", str(number[unit_of[p]]) + stiff, sort)
            groups.setdefault(key, []).append(shape)
        out = []
        for i, (key, members) in enumerate(sorted(groups.items(), key=lambda g: g[0])):
            verts, faces, flows, data = [], [], [], {}
            for p, m, points, corners_, flow in members:
                kind, _, _, _, bone, _, cut, relief = self.what[p]
                u = number[unit_of[p]]
                faces += [[v + len(verts) for v in f] for f in corners_]
                verts += points
                flows += flow
                for name, x in (("mat", m), ("part", p), ("unit", u), ("bone", names.index(bone)), ("luck", info[u][3]), ("woven", kind == "cloth"), ("cut", bool(cut)), ("big", 0.0 if kind == "base" else self.extent[p])):
                    data.setdefault(name, []).extend([x] * len(corners_))
            data["flow"] = flows
            data["fine"] = key[0] == "fine"
            data["keen"] = any(self.what[p][0] == "head" or self.what[p][4].startswith(("hand", "head", "mhead", "mjaw", "jaw")) for p, *_ in members)
            out.append((i, key[2], verts, faces, data))
        return out, info

    def build(self, name, theme=None):
        """The finished sculpt and the model for the game: (high, low, info)."""
        shapes, info = self.shapes(random.Random(name))
        self.soft = {s[0] for s in shapes if s[1] in (sculpt.SOFT, sculpt.BONY)}
        high, low = sculpt.sculpt(shapes, self.mats, theme or THEME, self.voxel, self.budget, self.welds)
        high.name, low.name = name + " sculpt", name
        store_units(low, info)
        return high, low, info


def store_units(ob, info):
    """What the transformation scenes need, in UV maps 3 to 6 (CUSTOM0 and CUSTOM1 in Godot):
    centre and luck, joint and kind, in the axes of the game: x right, y up, z to the viewer."""
    me = ob.data
    unit = np.rint(sculpt.read(me, "unit")).astype(int)
    rows = np.array([(c.x, c.z, -c.y, luck, j.x, j.z, -j.y, KINDS.index(kind)) for c, j, kind, luck in info], np.float32)
    loops = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", loops)
    values = rows[unit[loops]]
    me.uv_layers.new(name="UVMap")  # for the pictures, see paint.unwrap
    for i, title in enumerate(("Centre", "Luck", "Joint", "Kind")):
        uv = values[:, i * 2:i * 2 + 2].copy()
        uv[:, 1] = 1 - uv[:, 1]  # V is turned around on export
        me.uv_layers.new(name=title).data.foreach_set("uv", uv.ravel())
    me.uv_layers.active = pictures = me.uv_layers["UVMap"]
    pictures.active_render = True


def fine(seg):
    """Round things are drawn round; anything with up to 6 sides keeps its edges."""
    return seg if seg < 7 else 40


def curve(pts, radii, steps=6):
    """Catmull-Rom through the points, so bent tubes look grown and not folded."""
    out, rad = [], []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for j in range(steps):
            t = j / steps
            out.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
            rad.append(radii[i] + (radii[i + 1] - radii[i]) * t)
    return out + [pts[-1]], rad + [radii[-1]]


THEME = "normal"  # set by the faction scripts; decides how plinths are trimmed


# What the plinths are made of: (foot, ground)
GROUND = {"normal": ("Team", "Team"), "iron": ("IronDeep", "IronDeep"), "eldritch": ("EldDeep", "EldDeep"), "dragon": ("Stone", "Rock"), "aether": ("AetherDeep", "AetherDeep")}


def stud_places(rad, wide, long):
    """Points along the rim of a plinth: (x, y, angle)."""
    if rad:
        return [(math.cos(a) * rad, math.sin(a) * rad, math.degrees(a)) for a in (math.tau * i / 12 for i in range(12))]
    x, y = wide - .24, long - .24
    out = []
    for side, along, ang in ((x, y, 0), (-x, y, 180)):
        n = round(along * 2.4)
        out += [(side, (i + .5) / n * 2 * (along - .3) - along + .3, ang) for i in range(n)]
    for side, along, ang in ((y, x, 90), (-y, x, -90)):
        n = round(along * 2.4)
        out += [((i + .5) / n * 2 * (along - .3) - along + .3, side, ang) for i in range(n)]
    return out


def trim(k, h, rad=0, wide=0, long=0):
    """Ornaments along the rim in the style of the faction."""
    for i, (x, y, a) in enumerate(stud_places(rad, wide, long)):
        with k.at((x, y, 0), rz=a):
            if THEME == "iron":
                k.box((.045, .15, .115), (-.004, 0, .070), "IronMain", bevel=.012, taper=(1, .86))
                k.box((.030, .19, .026), (0, 0, .020), "IronAccent", bevel=.007)
                if i % 3 == 0:
                    k.cyl(.034, .030, .022, (.014, 0, .078), "IronAccent", (0, 90, 0), 14, .005)
                else:
                    for q in (-.045, .045):
                        k.cyl(.013, .010, .014, (.016, q, .078), "Steel", (0, 90, 0), 6)
            elif THEME == "aether":
                k.cyl(.042, .042, .035, (-.014, 0, .068), "AetherMain", (0, 90, 0), 24, .006)
                k.cyl(.020, .020, .020, (.012, 0, .068), "AetherAccent" if i % 2 else "Gold", (0, 90, 0), 16, .004)
                k.box((.026, .15, .022), (0, 0, .020), "AetherMain", bevel=.006)
            elif THEME == "dragon":
                k.torus(.040, .011, (.004, 0, .070), "DragonAccent", (0, 90, 0))
                k.ball(.022, (.004, 0, .070), "Red" if i % 2 else "Jade")
                k.tube([(0, .055, .030), (.008, .085, .075), (0, .062, .105)], .011, "DragonAccent", 8)
                k.tube([(0, -.055, .030), (.008, -.085, .075), (0, -.062, .105)], .011, "DragonAccent", 8)
            elif THEME == "eldritch":
                dice = random.Random(i * 7 + round(x * 100))
                if i % 2 == 0:
                    k.tube([(.045, 0, 0), (.055, .02, h * .35), (.02, .0, h * .85), (-.10, -.02, h * 1.10), (-.20, -.03, h * 1.02)], [.050, .046, .036, .024, .008], "EldFlesh" if i % 4 else "EldMain", 14)
                else:
                    k.ball(.050, (.0, 0, .062), "EldMain", s=(.8, 1.3, 1))
                    k.ball(dice.uniform(.02, .034), (.022, dice.uniform(-.03, .03), .075), "EldGlow")


@part_of("base")
def plinth(k, rad=.74, h=.24):
    """The base every piece stands on, with the coloured side ring. Returns the height of the
    ground."""
    foot, ground = GROUND[THEME]
    with k.kind("base", join=True):
        k.lathe([(rad * .965, 0), (rad, h * .05), (rad, h * .13), (rad * .972, h * .18), (rad * .972, h * .40), (rad * .985, h * .46), (rad * .955, h * .50), (rad * .5, h * .5)], foot, seg=64)
        k.lathe([(rad * .5, h * .46), (rad * .925, h * .47), (rad * .958, h * .54), (rad * .952, h * .60), (rad * .915, h * .64), (rad * .5, h * .66)], "Ring", seg=64)
        k.lathe([(rad * .5, h * .60), (rad * .905, h * .62), (rad * .935, h * .70), (rad * .925, h * .84), (rad * .880, h * .93), (rad * .835, h * .95), (rad * .80, h * .90), (rad * .5, h * .9)], "Team", seg=64)
        k.lathe([(rad * .5, h * .80), (rad * .81, h * .80), (rad * .81, h * .955), (rad * .74, h * .99), (rad * .4, h * 1.0)], ground, seg=64)
        if THEME != "normal":
            trim(k, h, rad=rad)
    return h


def slab(k, hx, hy, z0, z1, mat, inset=0.0, cut=.34):
    """Flat block with cut corners; the top is `inset` smaller on every side."""
    rings = []
    for z, d in ((z0, 0), (z1, inset)):
        x, y = hx - d, hy - d
        rings.append([k.bm.verts.new((px, py, z)) for px, py in (
            (x - cut, -y), (x, -y + cut), (x, y - cut), (x - cut, y), (-x + cut, y), (-x, y - cut), (-x, -y + cut), (-x + cut, -y))])
    a, b = rings
    for i in range(8):
        k.bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
    k.bm.faces.new(list(reversed(a)))
    k.bm.faces.new(b)
    k._finish(a + b, mat, (0, 0, 0), (0, 0, 0))


@part_of("base")
def big_plinth(k, wide, long, h=.24):
    """plinth() for a piece that covers wide x long squares of 2 m."""
    x, y = wide - .24, long - .24
    foot, ground = GROUND[THEME]
    with k.kind("base", join=True):
        slab(k, x, y, 0, h * .14, foot)
        slab(k, x - .022, y - .022, h * .08, h * .46, foot)
        slab(k, x - .035, y - .035, h * .40, h * .62, "Ring", .012)
        slab(k, x - .045, y - .045, h * .58, h * .80, "Team")
        slab(k, x - .045, y - .045, h * .76, h * .94, "Team", .06)
        slab(k, x - .125, y - .125, h * .90, h, ground, .018)
        trim(k, h, wide=wide, long=long)
    return h


def grown(k, z, sx, sy, sz, y=0.0):
    """Enlarges whatever is built inside while its feet stay at height z."""
    return k.at((0, y, z - z * sz), s=(sx, sy, sz))


def corners(fn, x, y, signs=((1, 1), (-1, 1), (1, -1), (-1, -1))):
    """Runs fn(x, y, sx, sy) for the corners of a big plinth."""
    for sx, sy in signs:
        fn(sx * x, sy * y, sx, sy)
