"""Small low-poly modelling kit on top of bmesh.

Conventions: Z up, one board square is 2x2, a piece stands on z=0 and faces -Y.
Each model becomes one mesh; colours come from named materials so the game can
recolour "Team" and "Ring" for White and Black.

Every shape is a "part". Its centre, a random number, what it is and the joint it turns
around are stored in four UV maps (there are no textures), so the game can put armour on,
unfold a robot or fly in a dragon. Soft shadows are baked into the vertex colours.
"""
import contextlib
import functools
import math
import random
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

# name: (rgb, metallic, roughness, emission strength)
MATS = {
    "Team": ((.86, .82, .72), .0, .55, 0),
    "Ring": ((.25, .6, 1.0), .0, .4, 1.2),
    "Dark": ((.09, .09, .11), .3, .6, 0),
    "Leather": ((.24, .13, .08), .0, .7, 0),
    "Steel": ((.62, .67, .72), .75, .32, 0),
    "Bone": ((.80, .74, .58), .0, .7, 0),
    "Stone": ((.42, .43, .46), .0, .9, 0),
    "Gold": ((.83, .58, .16), .8, .35, 0),
    "Wood": ((.33, .19, .10), .0, .8, 0),
    "Paper": ((.90, .84, .68), .0, .8, 0),
    "Red": ((.75, .09, .08), .0, .5, 0),
    "Glass": ((.35, .70, .85), .1, .15, .3),
    "IronMain": ((.33, .40, .48), .55, .45, 0),
    "IronDeep": ((.17, .21, .27), .5, .5, 0),
    "IronAccent": ((.90, .42, .08), .1, .5, 0),
    "IronGlow": ((1.0, .65, .20), .0, .4, 1.6),
    "EldMain": ((.27, .12, .33), .0, .45, 0),
    "EldDeep": ((.15, .06, .20), .0, .4, 0),
    "EldFlesh": ((.70, .33, .46), .0, .4, 0),
    "EldAccent": ((.52, .20, .42), .0, .5, 0),
    "EldGlow": ((.45, 1.0, .20), .0, .4, 1.6),
    "DragonMain": ((.58, .06, .07), .1, .5, 0),
    "DragonDeep": ((.30, .03, .05), .1, .55, 0),
    "DragonAccent": ((.87, .60, .15), .75, .35, 0),
    "DragonGlow": ((1.0, .35, .06), .0, .4, 1.6),
    "Fire": ((.95, .16, .03), .0, .45, 1.0),
    "Jade": ((.10, .55, .38), .1, .3, 0),
    "AetherMain": ((.66, .38, .20), .7, .38, 0),
    "AetherDeep": ((.33, .19, .11), .6, .45, 0),
    "AetherAccent": ((.08, .42, .46), .3, .45, 0),
    "TileTop": ((.55, .55, .55), .0, .75, 0),
    "TileSide": ((.20, .20, .24), .0, .85, 0),
    "Rock": ((.23, .22, .27), .0, .95, 0),
    "Slime": ((.36, .13, .40), .0, .25, 0),
    "AetherGlow": ((.20, .90, 1.0), .0, .4, 1.6),
    "Core": ((.12, .12, .15), .5, .5, 0),
}

# What a part can be, in the order of ModelParts.KINDS in the game.
KINDS = ("base", "body", "legs", "torso", "shoulder", "arm", "head", "gear", "weapon", "mount", "wheel", "wing", "cloth", "spike", "sac")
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


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    rgb, metal, rough, glow = MATS[name]
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = glow
    m.diffuse_color = (*rgb, 1)
    return m


def rot(x=0, y=0, z=0):
    return Euler((math.radians(x), math.radians(y), math.radians(z))).to_matrix().to_4x4()


class Kit:
    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []
        self.stack = [Matrix.Identity(4)]
        self.part = self.bm.faces.layers.int.new("part")
        self.parts = 0
        self.held = 0
        self.frames = []
        self.groups = 0
        self.what = {}  # part: (kind, joint, group)
        self.tips = []  # hands, for the weapons they hold
        self.closed = False  # every face already looks outwards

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

    def now(self):
        """(kind, joint, group) of what is being built."""
        return next((f for f in self.frames if f[2]), self.frames[-1] if self.frames else (None, None, 0))

    def both(self, fn):
        """Runs fn(sign) for the right and the left side."""
        for sx in (1, -1):
            fn(sx)

    def _finish(self, geom_verts, mat, loc, r, bevel=0.0):
        m = self.stack[-1] @ Matrix.Translation(loc) @ rot(*r)
        if bevel > 0:
            edges = list({e for v in geom_verts for e in v.link_edges})
            res = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1, affect="EDGES", profile=.5)
            verts = set(res["verts"]) | {v for v in geom_verts if v.is_valid}
        else:
            verts = set(geom_verts)
        bmesh.ops.transform(self.bm, matrix=m, verts=list(verts))
        if mat not in self.mats:
            self.mats.append(mat)
        idx = self.mats.index(mat)
        faces = {f for v in verts for f in v.link_faces}
        if self.held == 0:
            self.parts += 1
        for f in faces:
            f.material_index = idx
            f[self.part] = self.parts
        self.what.setdefault(self.parts, self.now() + (mat,))
        if m.determinant() < 0:
            bmesh.ops.reverse_faces(self.bm, faces=list(faces))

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
        big = rad * max(s) * max(self.stack[-1].to_scale())
        v = bmesh.ops.create_icosphere(self.bm, subdivisions=sub + 1 + (1 if sub and big > .16 else 0), radius=1)["verts"]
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
        rings = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((0, 1, 0))).normalized()
            up = side.cross(d).normalized()
            rad = max(radii[i], .004)
            rings.append([self.bm.verts.new(p + (side * math.cos(a) + up * math.sin(a)) * rad)
                          for a in (2 * math.pi * j / seg for j in range(seg))])
        for a, b in zip(rings, rings[1:]):
            for i in range(seg):
                self.bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))
        self.bm.faces.new(rings[0])
        self.bm.faces.new(list(reversed(rings[-1])))
        self._finish([v for ring in rings for v in ring], mat, (0, 0, 0), (0, 0, 0))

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
        for f in self.bm.faces:
            p = f[self.part]
            c = heavy.setdefault(p, [Vector(), 0.0])
            c[0] += f.calc_center_median() * f.calc_area()
            c[1] += f.calc_area()
            lo, hi = box.setdefault(p, (Vector((9, 9, 9)), Vector((-9, -9, -9))))
            for v in f.verts:
                for i in range(3):
                    lo[i], hi[i] = min(lo[i], v.co[i]), max(hi[i], v.co[i])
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

    def build(self, name):
        if not self.closed:
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.normal_update()
        self.bm.faces.ensure_lookup_table()
        unit_of, about = self.units()
        units = [unit_of[f[self.part]] for f in self.bm.faces]
        tree = BVHTree.FromBMesh(self.bm)
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(material(m))
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(38))
        dice = random.Random(name)
        luck = {u: dice.random() for u in sorted(about)}
        rows = [[], [], [], []]
        for poly in me.polygons:
            u = units[poly.index]
            c, j, kind = about[u]
            # In the game's axes: x right, y up, z towards the viewer. V is flipped on export.
            for row, pair in zip(rows, ((c.x, 1 - c.z), (-c.y, 1 - luck[u]), (j.x, 1 - j.z), (-j.y, 1 - KINDS.index(kind)))):
                row += pair * poly.loop_total
        for name_, row in zip(("Part", "Order", "Joint", "Kind"), rows):
            me.uv_layers.new(name=name_).data.foreach_set("uv", row)
        shade(me, tree)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def fine(seg):
    """Round things are drawn round; anything with up to 6 sides keeps its edges."""
    return seg if seg < 7 else min(seg * 2, 28)


def curve(pts, radii, steps=3):
    """Catmull-Rom through the points, so bent tubes look grown and not folded."""
    out, rad = [], []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for j in range(steps):
            t = j / steps
            out.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
            rad.append(radii[i] + (radii[i + 1] - radii[i]) * t)
    return out + [pts[-1]], rad + [radii[-1]]


RAYS = []
for _i in range(18):
    _u, _v = (_i + .5) / 18, _i * .618034 % 1
    RAYS.append((math.sqrt(_u) * math.cos(math.tau * _v), math.sqrt(_u) * math.sin(math.tau * _v), math.sqrt(1 - _u)))


def shade(me, tree, reach=.85):
    """Bakes soft contact shadows into the vertex colours."""
    top = max((v.co.z for v in me.vertices), default=1) or 1
    seen, out = {}, []
    normals = me.corner_normals
    for i, loop in enumerate(me.loops):
        n = normals[i].vector
        key = (loop.vertex_index, round(n.x, 1), round(n.y, 1), round(n.z, 1))
        light = seen.get(key)
        if light is None:
            p = me.vertices[loop.vertex_index].co + n * .012
            side = n.orthogonal().normalized()
            up = n.cross(side)
            hidden = 0.0
            for x, y, z in RAYS:
                d = side * x + up * y + n * z
                hit = tree.ray_cast(p, d, reach)[3]
                if hit is None and d.z < -.05 and p.z / -d.z < reach:
                    hit = p.z / -d.z
                if hit is not None:
                    hidden += 1 - hit / reach * .6
            light = max(.34, 1 - .95 * hidden / len(RAYS)) * (.86 + .14 * min(1, p.z / top))
            seen[key] = light
        out += [light, light, light, 1]
    layer = me.color_attributes.new("Shade", "BYTE_COLOR", "CORNER")
    layer.data.foreach_set("color", out)
    me.color_attributes.active_color = layer
    me.color_attributes.render_color_index = 0


def show_shade():
    """Links the baked shadows into the materials for pictures made in Blender. Only
    after exporting: the game multiplies the vertex colours itself."""
    for m in bpy.data.materials:
        if not m.node_tree or "Shade" in m.node_tree.nodes:
            continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        a = m.node_tree.nodes.new("ShaderNodeVertexColor")
        a.name = "Shade"
        a.layer_name = "Shade"
        mix = m.node_tree.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
        m.node_tree.links.new(a.outputs[0], mix.inputs[7])
        m.node_tree.links.new(mix.outputs[2], b.inputs["Base Color"])


THEME = "normal"  # set by the faction scripts; decides how plinths are trimmed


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
    """Small ornaments along the rim in the style of the faction."""
    places = stud_places(rad, wide, long)
    with k.whole():
        for i, (x, y, a) in enumerate(places):
            if THEME == "iron":
                k.box((.05, .13, .11), (x, y, h * .30), "IronDeep", (0, 0, a), .015)
                if i % 3 == 0:
                    k.box((.06, .07, .05), (x, y, h * .30), "IronAccent", (0, 0, a), .01)
            elif THEME == "aether":
                k.box((.09, .10, .10), (x, y, h * .28), "AetherMain", (0, 0, a), .02)
            elif THEME == "dragon":
                k.ball(.045, (x, y, h * .30), "DragonAccent", 0)
            elif THEME == "eldritch" and i % 2 == 0:
                r = math.radians(a)
                k.tube([(x + math.cos(r) * .05, y + math.sin(r) * .05, 0), (x + math.cos(r) * .04, y + math.sin(r) * .04, h * .7), (x - math.cos(r) * .16, y - math.sin(r) * .16, h * 1.12)], [.07, .05, .01], "EldDeep")


@part_of("base")
def plinth(k, rad=.74, h=.24):
    """The base every piece stands on, with the coloured side ring."""
    with k.whole():
        k.lathe([(rad * .97, 0), (rad, h * .08), (rad, h * .40), (rad * .96, h * .48)], "Team", seg=14)
        k.lathe([(rad * .95, h * .44), (rad * .985, h * .50), (rad * .985, h * .62), (rad * .94, h * .68)], "Ring", seg=14)
        k.lathe([(rad * .92, h * .62), (rad * .92, h * .78), (rad * .86, h * .92), (rad * .60, h * 1.05)], "Team", seg=14)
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
    with k.whole():
        slab(k, x, y, 0, h * .46, "Team", .03)
        slab(k, x - .02, y - .02, h * .42, h * .64, "Ring", .01)
        slab(k, x - .07, y - .07, h * .6, h * .92, "Team", .06)
        slab(k, x - .16, y - .16, h * .86, h * 1.05, "Team", .10)
    trim(k, h, wide=wide, long=long)
    return h


def grown(k, z, sx, sy, sz, y=0.0):
    """Enlarges whatever is built inside while its feet stay at height z."""
    return k.at((0, y, z - z * sz), s=(sx, sy, sz))


def corners(fn, x, y, signs=((1, 1), (-1, 1), (1, -1), (-1, -1))):
    """Runs fn(x, y, sx, sy) for the corners of a big plinth."""
    for sx, sy in signs:
        fn(sx * x, sy * y, sx, sy)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def export(ob, path):
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_animations=False, export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False)


def sheet(obs, path, cols=6, cell=2.6, px=230, top=3.6, bg=(.045, .05, .065), angle=20, az=-28):
    """Contact sheet: lays objects out on a grid and renders them with Eevee."""
    show_shade()
    sc = bpy.context.scene
    rows = math.ceil(len(obs) / cols)
    v = top + .5
    for i, o in enumerate(obs):
        o.location = (0, 0, 0)
        o.rotation_euler = (0, 0, math.radians(az))
        piv = Vector(((i % cols - (cols - 1) / 2) * cell, 0, (rows - 1 - i // cols) * v))
        o.location = piv
    cam = bpy.data.cameras.new("c")
    cam.type = "ORTHO"
    w, hgt = cols * cell, rows * v
    cam.ortho_scale = max(w, hgt)
    co = bpy.data.objects.new("c", cam)
    sc.collection.objects.link(co)
    mid = Vector((0, 0, (rows - 1) * v / 2 + top / 2 - .2))
    d = Vector((0, -math.cos(math.radians(angle)), math.sin(math.radians(angle))))
    co.location = mid + d * 60
    co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.clip_end = 200
    sc.camera = co
    for e, rx, rz in ((3.2, 50, -35), (1.0, 65, 120), (1.4, 75, 200)):
        l = bpy.data.lights.new("l", "SUN")
        l.energy = e
        lo = bpy.data.objects.new("l", l)
        lo.rotation_euler = (math.radians(rx), 0, math.radians(rz))
        sc.collection.objects.link(lo)
    world = bpy.data.worlds.new("w")
    sc.world = world
    if not world.node_tree:
        world.use_nodes = True
    n = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    n.inputs[0].default_value = (*[c * 6 for c in bg], 1)
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 8
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = int(cols * px)
    sc.render.resolution_y = int(cols * px * hgt / w)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
