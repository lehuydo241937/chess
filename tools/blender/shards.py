"""The chess set again, cut into shards with thick walls: they burst when something hatches
from a piece and turn on their edges when a piece folds itself into a robot."""
import normal
from kit import *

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


def hidden(bm):
    """Faces that lie inside other parts of the piece."""
    tree = BVHTree.FromBMesh(bm)
    out = []
    for f in bm.faces:
        n, mid = f.normal, f.calc_center_median()
        side = n.orthogonal().normalized()
        up = n.cross(side)
        spots = [mid] + [v.co.lerp(mid, .06) for v in f.verts] + [e.verts[0].co.lerp(e.verts[1].co, .5).lerp(mid, .06) for e in f.edges]
        if all(tree.ray_cast(p + n * .004, side * x + up * y + n * z, 3)[0] is not None for p in spots for x, y, z in RAYS):
            out.append(f)
    return out


def shatter(k, cuts):
    bm = k.bm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.delete(bm, geom=hidden(bm), context="FACES")
    for z in cuts:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))

    def band(f):
        return sum(f.calc_center_median().z > z for z in cuts)

    for b in range(len(cuts) + 1):
        for i in range(SECTORS // 2):  # every plane through the middle cuts two sides
            a = math.pi * (i + .5) / (SECTORS // 2)  # one of them parts left from right
            faces = [f for f in bm.faces if band(f) == b]
            geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + faces
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(-math.sin(a), math.cos(a), 0))
    k.closed = True
    k.mats.append("Core")
    core = len(k.mats) - 1
    k.what.clear()
    cells = {}
    for f in bm.faces:
        c = f.calc_center_median()
        b = band(f)
        turn = (math.atan2(c.y, c.x) - math.pi * .5 / (SECTORS // 2)) % math.tau
        cells.setdefault((b, int(turn / math.tau * SECTORS)), []).append(f)
    old = list(bm.faces)
    for part, (cell, faces) in enumerate(sorted(cells.items()), 1):
        k.what[part] = ("body", None, 0, "Team")
        corners_ = {v for f in faces for v in f.verts}
        core_at = Vector((0, 0, sum(v.co.z for v in corners_) / len(corners_)))
        outer = {v: bm.verts.new(v.co) for v in corners_}
        inner = {v: bm.verts.new(v.co.lerp(core_at, WALL)) for v in corners_}
        rim = {}
        for f in faces:
            vs = list(f.verts)
            for vv, mat in (([outer[v] for v in vs], f.material_index), ([inner[v] for v in reversed(vs)], core)):
                g = bm.faces.new(vv)
                g.material_index, g[k.part] = mat, part
            for a, b in zip(vs, vs[1:] + vs[:1]):
                if (b, a) in rim:
                    del rim[b, a]
                else:
                    rim[a, b] = True
        for a, b in rim:
            g = bm.faces.new((outer[b], outer[a], inner[a], inner[b]))
            g.material_index, g[k.part] = core, part
    bmesh.ops.delete(bm, geom=old, context="FACES")


ALL = {name: (lambda k, n=name: (getattr(normal, n)(k), shatter(k, CUTS[n]))) for name in CUTS}
