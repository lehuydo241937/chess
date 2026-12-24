"""The chess set again, cut into shards with thick walls: they burst when something hatches
from a piece and turn on their edges when a piece folds itself into a robot. They are cut from
the finished model, so they carry its pictures; the wood shows its grain where it broke."""
import math
import bmesh
import bpy
import numpy as np
import kit
import sculpt
from mathutils import Vector

SECTORS = 6
WALL = .16  # how far the inside of a shard lies towards the middle of the piece
# Heights at which each piece is cut
CUTS = {
    "pawn": (.26, .56, .88, 1.16, 1.46),
    "rook": (.26, .56, .92, 1.24, 1.52),
    "knight": (.26, .60, .92, 1.20, 1.50),
    "bishop": (.26, .58, .96, 1.32, 1.58, 1.96),
    "queen": (.26, .60, 1.02, 1.42, 1.76, 2.10),
    "king": (.26, .62, 1.08, 1.54, 1.90, 2.30),
}


def shatter(ob, name):
    """A new object: the model of a chess piece in pieces."""
    cuts = CUTS[name]
    bm = bmesh.new()
    light = ob.copy()  # nobody counts the triangles of something that flies apart
    light.data = ob.data.copy()
    bpy.context.scene.collection.objects.link(light)
    sculpt.reduce(light, 7000)
    bm.from_mesh(light.data)
    bpy.data.objects.remove(light)
    for z in cuts:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for i in range(SECTORS // 2):  # every plane through the middle cuts two sides
        a = math.pi * (i + .5) / (SECTORS // 2)  # one of them parts left from right
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(-math.sin(a), math.cos(a), 0))
    cells = {}
    for f in bm.faces:
        c = f.calc_center_median()
        turn = (math.atan2(c.y, c.x) - math.pi * .5 / (SECTORS // 2)) % math.tau
        cells.setdefault((sum(c.z > z for z in cuts), min(SECTORS - 1, int(turn / math.tau * SECTORS))), []).append(f)
    uv = bm.loops.layers.uv["UVMap"]
    dice = kit.random.Random(name)
    verts, faces, maps, more = [], [], [], []
    for cell, members in sorted(cells.items()):
        size = [f.calc_area() for f in members]
        centre = sum((f.calc_center_median() * s for f, s in zip(members, size)), Vector()) / max(sum(size), 1e-9)
        middle = Vector((0, 0, centre.z))
        about = (centre, middle, dice.random())
        index, at = {}, {}

        def point(v, inside):
            key = (v, inside)
            if key not in index:
                index[key] = len(verts)
                verts.append((v.co.lerp(middle, WALL) if inside else v.co)[:])
            return index[key]

        def face(loops, core):
            """loops: [(vertex, inside, uv)]"""
            faces.append([point(v, q) for v, q, _ in loops])
            maps.extend(t for _, _, t in loops)
            more.append((*about, core))

        for f in members:
            vs = [(l.vert, l[uv].uv[:]) for l in f.loops]
            face([(v, False, t) for v, t in vs], False)
            face([(v, True, t) for v, t in reversed(vs)], True)
            for (a, s), (b, t) in zip(vs, vs[1:] + vs[:1]):
                if (b, a) in at:
                    del at[b, a]
                else:
                    at[a, b] = (s, t)
        for (a, b), (s, t) in at.items():
            # both ends of a wall differ a little on the picture: otherwise it has no direction
            n = [(q[0] + .002, q[1] + .002) for q in (s, t)]
            i = len(verts)  # points of its own, so that the edge stays sharp
            verts.extend(p[:] for p in (b.co, a.co, a.co.lerp(middle, WALL), b.co.lerp(middle, WALL)))
            faces.append([i, i + 1, i + 2, i + 3])
            maps.extend((t, s, n[0], n[1]))
            more.append((*about, True))
    bm.free()
    me = bpy.data.meshes.new(name + " shards")
    me.from_pydata(verts, [], faces)
    counts = [len(f) for f in faces]
    rows = np.array([(c.x, c.z, -c.y, luck, j.x, j.z, -j.y, kit.KINDS.index("core" if core else "body")) for c, j, luck, core in more], np.float32).repeat(counts, axis=0)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(maps, np.float32).ravel())
    for i, title in enumerate(("Centre", "Luck", "Joint", "Kind")):
        q = rows[:, i * 2:i * 2 + 2].copy()
        q[:, 1] = 1 - q[:, 1]
        me.uv_layers.new(name=title).data.foreach_set("uv", q.ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.set_sharp_from_angle(angle=math.radians(42))
    out = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(out)
    return out
