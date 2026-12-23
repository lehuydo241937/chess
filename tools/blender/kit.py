"""Small low-poly modelling kit on top of bmesh.

Conventions: Z up, one board square is 2x2, a piece stands on z=0 and faces -Y.
Each model becomes one mesh; colours come from named materials so the game can
recolour "Team" and "Ring" for White and Black.
"""
import math
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

# name: (rgb, metallic, roughness, emission strength)
MATS = {
    "Team": ((.86, .82, .72), .0, .55, 0),
    "Ring": ((.25, .6, 1.0), .0, .4, 1.2),
    "Dark": ((.09, .09, .11), .3, .6, 0),
    "Bone": ((.80, .74, .58), .0, .7, 0),
    "Stone": ((.42, .43, .46), .0, .9, 0),
    "Gold": ((.83, .58, .16), .8, .35, 0),
    "Wood": ((.33, .19, .10), .0, .8, 0),
    "Paper": ((.90, .84, .68), .0, .8, 0),
    "Red": ((.75, .09, .08), .0, .5, 0),
    "Glass": ((.35, .70, .85), .1, .15, .3),
    "IronMain": ((.33, .40, .48), .55, .45, 0),
    "IronAccent": ((.90, .42, .08), .1, .5, 0),
    "IronGlow": ((1.0, .65, .20), .0, .4, 1.6),
    "EldMain": ((.27, .12, .33), .0, .45, 0),
    "EldAccent": ((.52, .20, .42), .0, .5, 0),
    "EldGlow": ((.45, 1.0, .20), .0, .4, 1.6),
    "DragonMain": ((.58, .06, .07), .1, .5, 0),
    "DragonAccent": ((.87, .60, .15), .75, .35, 0),
    "DragonGlow": ((1.0, .35, .06), .0, .4, 1.6),
    "Jade": ((.10, .55, .38), .1, .3, 0),
    "AetherMain": ((.66, .38, .20), .7, .38, 0),
    "AetherAccent": ((.08, .42, .46), .3, .45, 0),
    "TileTop": ((.55, .55, .55), .0, .75, 0),
    "TileSide": ((.20, .20, .24), .0, .85, 0),
    "Rock": ((.23, .22, .27), .0, .95, 0),
    "Slime": ((.36, .13, .40), .0, .25, 0),
    "AetherGlow": ((.20, .90, 1.0), .0, .4, 1.6),
}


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
        for f in faces:
            f.material_index = idx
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
        v = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=max(r1, .001), radius2=max(r2, .001), depth=h)["verts"]
        bmesh.ops.translate(self.bm, vec=(0, 0, h / 2), verts=v)
        bmesh.ops.rotate(self.bm, matrix=rot(0, 0, 180 / seg).to_3x3(), verts=v)
        self._finish(v, mat, loc, r, bevel)

    def ball(self, rad, loc=(0, 0, 0), mat="Team", sub=1, s=(1, 1, 1), r=(0, 0, 0)):
        v = bmesh.ops.create_icosphere(self.bm, subdivisions=sub + 1, radius=1)["verts"]
        for p in v:
            p.co = Vector((p.co.x * rad * s[0], p.co.y * rad * s[1], p.co.z * rad * s[2]))
        self._finish(v, mat, loc, r)

    def lathe(self, profile, mat="Team", loc=(0, 0, 0), r=(0, 0, 0), seg=10):
        """Turns [(radius, z), ...] around Z."""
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
        n = seg if arc < 360 else seg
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

    # --- output
    def build(self, name):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(material(m))
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def plinth(k, rad=.74, h=.24):
    """The base every piece stands on, with the coloured side ring."""
    k.cyl(rad, rad * .94, h * .55, mat="Team", seg=12)
    k.cyl(rad * .97, rad * .97, h * .22, (0, 0, h * .42), "Ring", seg=12)
    k.cyl(rad * .90, rad * .74, h * .45, (0, 0, h * .6), "Team", seg=12)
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


def big_plinth(k, wide, long, h=.24):
    """plinth() for a piece that covers wide x long squares of 2 m."""
    x, y = wide - .24, long - .24
    slab(k, x, y, 0, h * .55, "Team", .04)
    slab(k, x - .02, y - .02, h * .42, h * .64, "Ring")
    slab(k, x - .07, y - .07, h * .6, h * 1.05, "Team", .16)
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
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_animations=False, export_yup=True)


def sheet(obs, path, cols=6, cell=2.6, px=230, top=3.6, bg=(.045, .05, .065), angle=20, az=-28):
    """Contact sheet: lays objects out on a grid and renders them with Eevee."""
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
