"""From overlapping shapes to a sculpt.

Everything that belongs together is fused into one skin: the corners between the shapes are
filled like a weld or a tendon, all edges are rounded, and where two materials meet a thin
seam is cut. On top come rivets, weld beads and scales. The result is the high-poly model
that `paint` bakes from; a reduced copy of it, without the small things, is what the game draws.
"""
import math
import bpy
import numpy as np

HARD, SOFT, CLOTH, GLOW, BONY = "hard", "soft", "cloth", "glow", "bony"
SOFT_MATS = ("EldMain", "EldDeep", "EldFlesh", "EldAccent", "DragonMain", "DragonDeep", "JadeSkin", "Belly", "Slime", "Leather", "Horse")
BONY_MATS = ("Bone", "Eye", "Ivory")
GLOW_MATS = ("IronGlow", "EldGlow", "DragonGlow", "AetherGlow", "Fire", "Glass", "Ring")
# How often the corners are filled and the whole is softened, in voxels.
SKIN = {HARD: (3, 1), SOFT: (6, 2), CLOTH: (0, 2), GLOW: (0, 1), BONY: (2, 1)}
# Points a fused group may have, and how much coarser than hard things it may be.
POINTS = {HARD: 36000, SOFT: 110000, CLOTH: 30000, GLOW: 30000, BONY: 90000}
# Materials that are covered with scales: size of one scale
SCALES = {"DragonMain": .062, "DragonDeep": .05, "JadeSkin": .062}


class Tree:
    """Writes geometry nodes like formulas."""

    def __init__(self, name):
        old = bpy.data.node_groups.get(name)
        if old:
            bpy.data.node_groups.remove(old)
        self.t = bpy.data.node_groups.new(name, "GeometryNodeTree")
        self.t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        self.t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        self.start = self.t.nodes.new("NodeGroupInput").outputs[0]
        self.end = self.t.nodes.new("NodeGroupOutput").inputs[0]

    def put(self, kind, ins=(), **props):
        """Adds a node; `ins` are sockets or values, by position or by identifier."""
        n = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (ins.items() if isinstance(ins, dict) else enumerate(ins)):
            if v is None:
                continue
            s = n.inputs[k] if isinstance(k, int) else next(s for s in n.inputs if k in (s.identifier, s.name) and s.enabled)
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            else:
                s.default_value = v
        return n

    def node(self, kind, ins=(), **props):
        return next(s for s in self.put(kind, ins, **props).outputs if s.enabled)

    def math(self, op, *ins):
        return self.node("ShaderNodeMath", ins, operation=op)

    def attr(self, name, kind="FLOAT"):
        return self.node("GeometryNodeInputNamedAttribute", {"Name": name}, data_type=kind)

    def store(self, geo, name, value, kind="FLOAT", select=None, domain="POINT"):
        return self.node("GeometryNodeStoreNamedAttribute", {"Geometry": geo, "Selection": select, "Name": name, "Value": value}, data_type=kind, domain=domain)

    def blur(self, value, times, weight=None):
        return self.node("GeometryNodeBlurAttribute", {"Value": value, "Iterations": times, "Weight": weight}, data_type="FLOAT_VECTOR")

    def differs(self, name):
        """Edges between two faces that do not agree: the mean of the squares is not the
        square of the mean."""
        m = self.attr(name)
        a, b = (self.node("GeometryNodeFieldOnDomain", {"Value": v}, domain="FACE", data_type="FLOAT") for v in (self.math("MULTIPLY", m, m), m))
        a, b = (self.node("GeometryNodeFieldOnDomain", {"Value": v}, domain="EDGE", data_type="FLOAT") for v in (a, b))
        return self.more(self.math("SUBTRACT", a, self.math("MULTIPLY", b, b)), .01)

    def both(self, *tests):
        out = tests[0]
        for t in tests[1:]:
            out = self.node("FunctionNodeBooleanMath", (out, t), operation="AND")
        return out

    def less(self, a, b):
        return self.node("FunctionNodeCompare", {"A": a, "B": b}, data_type="FLOAT", operation="LESS_THAN")

    def more(self, a, b):
        return self.node("FunctionNodeCompare", {"A": a, "B": b}, data_type="FLOAT", operation="GREATER_THAN")

    def far(self, skin, edges):
        """Distance to the chosen edges of the skin, 1 if there are none."""
        lines = self.node("GeometryNodeSeparateGeometry", (skin, edges), domain="EDGE")
        near = self.put("GeometryNodeProximity", {"Target": lines}, target_element="EDGES")
        return self.node("GeometryNodeSwitch", {"Switch": near.outputs[2], "False": 1.0, "True": near.outputs[1]}, input_type="FLOAT")

    def done(self, geo):
        self.t.links.new(geo, self.end)
        return self.t


COPIED = (("mat", "FLOAT"), ("part", "FLOAT"), ("unit", "FLOAT"), ("bone", "FLOAT"), ("luck", "FLOAT"), ("woven", "FLOAT"), ("cut", "FLOAT"), ("big", "FLOAT"), ("flow", "FLOAT_VECTOR"))


def fuse_tree(voxel, fillet, soften, cuts=False):
    """One skin from overlapping closed shapes. It knows what the nearest shape was made of,
    and the distances `seam` to the next material and `weld` to the next shape. A second,
    `coarse` mesh of the same skin comes along."""
    key = "fuse %.4f %d %d %d" % (voxel, fillet, soften, cuts)
    if key in bpy.data.node_groups:
        return bpy.data.node_groups[key]
    t = Tree(key)
    away = t.more(t.attr("cut"), .5)
    solid = t.node("GeometryNodeDeleteGeometry", (t.start, away), domain="FACE") if cuts else t.start
    grid = t.node("GeometryNodeMeshToSDFGrid", (solid, voxel, 3))
    if fillet:
        grid = t.node("GeometryNodeSDFGridFillet", (grid, fillet))
    if cuts:
        hole = t.node("GeometryNodeMeshToSDFGrid", (t.node("GeometryNodeSeparateGeometry", (t.start, away), domain="FACE"), voxel, 3))
        grid = t.node("GeometryNodeSDFGridBoolean", {"Grid 1": grid, "Grid 2": hole}, operation="DIFFERENCE")
    if soften:
        grid = t.node("GeometryNodeSDFGridMeanCurvature", (grid, soften))
    skin = t.node("GeometryNodeGridToMesh", (grid, 0.0, 0.0))
    # Looked up from slightly smoothed places: the steps of the voxels would fray the borders.
    here = t.node("GeometryNodeInputPosition")
    skin = t.store(skin, "calm", t.blur(here, 4), "FLOAT_VECTOR")
    nearest = t.node("GeometryNodeSampleNearest", {"Geometry": t.start, "Sample Position": t.attr("calm", "FLOAT_VECTOR")}, domain="FACE")
    skin = t.store(skin, "from", nearest, "INT")
    for name, kind in COPIED:
        skin = t.store(skin, name, t.node("GeometryNodeSampleIndex", {"Geometry": t.start, "Value": t.attr(name, kind), "Index": t.attr("from", "INT")}, data_type=kind, domain="FACE"), kind)
    skin = t.store(skin, "flow", t.blur(t.attr("flow", "FLOAT_VECTOR"), 10), "FLOAT_VECTOR")
    skin = t.store(skin, "from2", nearest, "INT", domain="FACE")
    for name in ("mat", "part"):
        skin = t.store(skin, "f" + name, t.node("GeometryNodeSampleIndex", {"Geometry": t.start, "Value": t.attr(name), "Index": t.attr("from2", "INT")}, data_type="FLOAT", domain="FACE"), domain="FACE")
    # The border between two materials runs from quad to quad: smooth the line, put the
    # skin on it, and let the quads next to it follow.
    edge = t.differs("fmat")
    lines = t.node("GeometryNodeSeparateGeometry", (skin, edge), domain="EDGE")
    smooth = t.node("GeometryNodeSetPosition", {"Geometry": lines, "Position": t.blur(here, 16)})
    onto = t.node("GeometryNodeSampleIndex", {"Geometry": smooth, "Value": here, "Index": t.node("GeometryNodeSampleNearest", {"Geometry": lines, "Sample Position": here}, domain="POINT")}, data_type="FLOAT_VECTOR", domain="POINT")
    count = t.node("GeometryNodeSwitch", {"Switch": edge, "False": 0.0, "True": 1.0}, input_type="FLOAT")
    touch = t.more(t.node("GeometryNodeFieldOnDomain", {"Value": count}, domain="EDGE", data_type="FLOAT"), .01)
    skin = t.store(skin, "border", t.node("GeometryNodeSwitch", {"Switch": touch, "False": 0.0, "True": 1.0}, input_type="FLOAT"))
    skin = t.node("GeometryNodeSetPosition", {"Geometry": skin, "Selection": t.more(t.attr("border"), .5), "Position": onto})
    skin = t.store(skin, "seam", t.far(skin, t.differs("fmat")))
    loose = t.node("GeometryNodeSwitch", {"Switch": t.both(t.less(t.attr("seam"), voxel * 3), t.less(t.attr("border"), .5)), "False": 0.0, "True": .6}, input_type="FLOAT")
    skin = t.node("GeometryNodeSetPosition", {"Geometry": skin, "Position": t.blur(here, 3, loose)})
    border = t.differs("fpart")
    if cuts:  # nobody welds the edge of a hole
        border = t.both(border, t.less(t.attr("cut"), .01))
    skin = t.store(skin, "weld", t.far(skin, border))
    # The same with big faces where it is flat: a quick start for the reduction.
    rough = t.store(t.node("GeometryNodeGridToMesh", (grid, 0.0, .12)), "coarse", 1.0)
    both = t.put("GeometryNodeJoinGeometry")
    t.t.links.new(rough, both.inputs[0])
    t.t.links.new(t.store(skin, "coarse", 0.0), both.inputs[0])
    return t.done(both.outputs[0])


def pick_tree(coarse):
    """One of the two meshes that fuse_tree makes."""
    key = "pick %d" % coarse
    if key in bpy.data.node_groups:
        return bpy.data.node_groups[key]
    t = Tree(key)
    is_it = t.more(t.attr("coarse"), .5) if coarse else t.less(t.attr("coarse"), .5)
    return t.done(t.node("GeometryNodeSeparateGeometry", (t.start, is_it), domain="POINT"))


def groove_tree(deep, wide, bead=0.0):
    """Cuts the seams between materials into the skin, and lays a rippled weld where big
    plates of one material meet."""
    key = "groove %.4f %.4f %.4f" % (deep, wide, bead)
    if key in bpy.data.node_groups:
        return bpy.data.node_groups[key]
    t = Tree(key)

    def bell(name, wide):
        x = t.math("DIVIDE", t.attr(name), wide)
        return t.math("EXPONENT", t.math("MULTIPLY", t.math("MULTIPLY", x, x), -1.0))

    push = t.math("MULTIPLY", bell("seam", wide), -deep)
    if bead:
        xyz = t.node("ShaderNodeVectorMath", {0: t.node("GeometryNodeInputPosition"), 1: (1.0, 1.0, 1.0)}, operation="DOT_PRODUCT")
        ripple = t.math("ADD", .72, t.math("MULTIPLY", t.math("SINE", t.math("MULTIPLY", xyz, 260.0)), .28))
        there = t.node("GeometryNodeSwitch", {"Switch": t.both(t.more(t.attr("big"), .24), t.more(t.attr("seam"), .022)), "False": 0.0, "True": bead}, input_type="FLOAT")
        push = t.math("ADD", push, t.math("MULTIPLY", t.math("MULTIPLY", bell("weld", .009), ripple), there))
    off = t.node("ShaderNodeVectorMath", {"Vector": t.node("GeometryNodeInputNormal"), "Scale": push}, operation="SCALE")
    return t.done(t.node("GeometryNodeSetPosition", {"Geometry": t.start, "Offset": off}))


def studs_tree(key, select, gap, shape, mat, turn=None, vary=(1, 1), sink=0.0, seed=0):
    """Copies of a small shape on the selected places of the skin, about `gap` apart."""
    t = Tree(key)
    pts = t.put("GeometryNodeDistributePointsOnFaces", {"Mesh": t.start, "Selection": select(t), "Distance Min": gap, "Density Max": 3.0 / (gap * gap), "Seed": seed}, distribute_method="POISSON")
    size = t.node("FunctionNodeRandomValue", {"Min": vary[0], "Max": vary[1]}, data_type="FLOAT")
    spin = pts.outputs[2]
    if turn:
        spin = t.node("FunctionNodeAxesToRotation", {"Primary Axis": pts.outputs[1], "Secondary Axis": t.attr("flow", "FLOAT_VECTOR")}, primary_axis="Z", secondary_axis="Y")
    pts = t.node("GeometryNodeSetPosition", {"Geometry": pts.outputs[0], "Offset": t.node("ShaderNodeVectorMath", {"Vector": pts.outputs[1], "Scale": -sink}, operation="SCALE")}) if sink else pts.outputs[0]
    copies = t.node("GeometryNodeInstanceOnPoints", {"Points": pts, "Instance": shape(t), "Rotation": spin, "Scale": size})
    out = t.node("GeometryNodeRealizeInstances", {"Geometry": copies})
    if mat is not None:
        out = t.store(out, "mat", float(mat))
    out = t.store(out, "seam", .02)
    out = t.store(out, "weld", 1.0)
    out = t.node("GeometryNodeRemoveAttribute", {"Geometry": out, "Name": "fmat"})
    return t.done(t.store(out, "fmat", t.attr("mat"), domain="FACE"))


def dome(r, flat=.6):
    """A rivet head."""
    def shape(t):
        ball = t.node("GeometryNodeMeshIcoSphere", {"Radius": r, "Subdivisions": 3})
        return t.node("GeometryNodeTransform", {"Geometry": ball, "Scale": (1, 1, flat)})
    return shape


def scale_shape(size):
    """One overlapping scale: a pointed shield, thicker at the free end, lying along +Y."""
    me = bpy.data.meshes.get("scale %.3f" % size)
    if not me:
        n, m = 7, 7
        co, fc = [], []
        for i in range(n):
            v = i / (n - 1)
            half = .60 * math.sin(math.pi * min(.5, .16 + .5 * v)) * math.sqrt(max(0, 1 - max(0, (v - .45) / .56) ** 2.4))
            for j in range(m):
                u = j / (m - 1) * 2 - 1
                z = .05 + .17 * v - .22 * u * u * (1 - .3 * v) + .05 * max(0, 1 - abs(u) * 3)
                co.append((u * half * size, (v * 1.5 - .7) * size, z * size))
        fc = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
        rim = [i * m for i in range(n - 1, 0, -1)] + [j for j in range(m)] + [i * m + m - 1 for i in range(1, n)]
        low = len(co)  # the rim goes down into the skin
        co += [(co[a][0], co[a][1], co[a][2] - .20 * size) for a in rim]
        fc += [(rim[i + 1], rim[i], low + i, low + i + 1) for i in range(len(rim) - 1)]
        me = bpy.data.meshes.new("scale %.3f" % size)
        me.from_pydata(co, [], fc)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.get(me.name) or bpy.data.objects.new(me.name, me)
    return lambda t: t.put("GeometryNodeObjectInfo", {"Object": ob}).outputs["Geometry"]


def source(name, verts, faces, data):
    """A mesh with the face attributes in `data`: {name: values}."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for key, kind in COPIED:
        a = me.attributes.new(key, kind, "FACE")
        v = np.asarray(data[key], np.float32).ravel()
        a.data.foreach_set("vector" if kind == "FLOAT_VECTOR" else "value", v)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def run(ob, *trees):
    """A new object: `ob` after the node trees."""
    for t in trees:
        ob.modifiers.new("n", "NODES").node_group = t
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
    ob.modifiers.clear()
    if not len(me.polygons):
        bpy.data.meshes.remove(me)
        return None
    out = bpy.data.objects.new(ob.name + "+", me)
    bpy.context.scene.collection.objects.link(out)
    return out


def join(obs, name):
    """One object from several; their attributes stay."""
    obs = [o for o in obs if o]
    with bpy.context.temp_override(active_object=obs[0], selected_objects=obs, selected_editable_objects=obs, object=obs[0]):
        bpy.ops.object.join()
    obs[0].name = name
    obs[0].data.name = name
    return obs[0]


def tag(ob, group):
    """Remembers which fused group the points belong to."""
    a = ob.data.attributes.new("group", "FLOAT", "POINT")
    a.data.foreach_set("value", np.full(len(ob.data.vertices), group, np.float32))


def detail(verts, faces, voxel, points=36000, least=.58):
    """The voxel size that gives a group about `points` points: a face is modelled finer
    than a wall."""
    co = np.array(verts)
    a, b, c = (np.array([co[f[i * len(f) // 3]] for f in faces]) for i in range(3))
    many = np.array([max(1, len(f) - 2) for f in faces])
    area = float((np.linalg.norm(np.cross(b - a, c - a), axis=1) * .5 * np.where(many > 1, 1.6, 1)).sum())
    return round(min(voxel * 1.12, max(voxel * least, math.sqrt(area / points))), 4)


def kind_of(mat, kind):
    if mat in GLOW_MATS:
        return GLOW
    if kind == "cloth":
        return CLOTH
    return SOFT if mat in SOFT_MATS else BONY if mat in BONY_MATS else HARD


def sculpt(shapes, mats, theme="normal", voxel=.008, budget=16000, welds=False):
    """shapes: [(group, class, verts, faces, data)]. Returns (high, low) objects. Both have
    `group`, `unit`, `mat`, `bone` on their points; the high one all of COPIED and more."""
    skins, extra, plain, coarse, keen = [], [], [], [], []
    index = {m: i for i, m in enumerate(mats)}
    for group, sort, verts, faces, data in shapes:
        src = source("s", verts, faces, data)
        fillet, soften = SKIN[sort]
        if data["fine"]:
            fillet = min(fillet, 2)
        fine = detail(verts, faces, voxel, 24000 if data["fine"] else POINTS[sort], .3 if data["fine"] else .58) * (1.2 if sort == CLOTH else 1)
        both = run(src, fuse_tree(fine, fillet, soften, any(data["cut"])))
        bpy.data.objects.remove(src)
        if both is None:
            continue
        skin, flat = run(both, pick_tree(False)), run(both, pick_tree(True))
        bpy.data.objects.remove(both)
        tag(skin, group)
        tag(flat, group)
        (keen if data["keen"] else coarse).append(flat)
        plain.append(run(skin))
        broad = max(data["big"]) > .24
        if sort == HARD:
            cut = run(skin, groove_tree(min(.0075, fine), fine * 1.5, .0065 if welds and broad else 0.0))
            bpy.data.objects.remove(skin)
            skin = cut
        skins.append(skin)
        used = {mats[int(m)] for m in data["mat"]}
        if sort == HARD and theme == "iron" and broad:
            rivet = index.get("Steel", 0)
            extra.append(run(skin, studs_tree("rivets", lambda t: t.both(t.more(t.attr("big"), .24), t.more(t.attr("seam"), .030), t.less(t.attr("seam"), .037), t.more(t.attr("weld"), .029), t.less(t.attr("weld"), .20)), .10, dome(.0115), rivet)))
        for name in used & set(SCALES) if sort != CLOTH else ():
            size = SCALES[name]
            extra.append(run(skin, studs_tree("scales " + name, lambda t: t.both(t.less(t.math("ABSOLUTE", t.math("SUBTRACT", t.attr("mat"), float(index[name]))), .3), t.more(t.attr("seam"), size * .35)), size * .52, scale_shape(size), None, turn=True, vary=(.82, 1.1), sink=size * .02)))
    low = join(plain, "low")
    high = join(skins + extra, "high")
    rest = high.data.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    co = np.empty(len(high.data.vertices) * 3, np.float32)
    high.data.vertices.foreach_get("co", co)
    rest.data.foreach_set("vector", co)
    whole = low
    # Faces and hands get more than their share of the triangles.
    halves = [(join(obs, "coarse"), much) for obs, much in ((coarse, 1.0), (keen, 2.6)) if obs]
    count = [sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob, _ in halves]
    ratio = budget / sum(c * much for c, (_, much) in zip(count, halves))
    for c, (ob, much) in zip(count, halves):
        reduce(ob, c * min(1, much * ratio))
    low = join([ob for ob, _ in halves], "coarse")
    exact = run(low, again_tree(whole))
    for ob in (whole, low):
        bpy.data.objects.remove(ob)
    for ob in (high, exact):
        ob.data.polygons.foreach_set("use_smooth", np.ones(len(ob.data.polygons), bool))
    return high, exact


def again_tree(whole):
    """Reads the numbers again after the reduction, which has mixed them at the borders."""
    t = Tree("again")
    src = t.put("GeometryNodeObjectInfo", {"Object": whole}).outputs["Geometry"]
    group = t.node("FunctionNodeFloatToInt", (t.attr("group"),))
    out = t.start
    for name in ("mat", "part", "unit", "bone", "luck"):
        out = t.store(out, name, t.node("GeometryNodeSampleNearestSurface", {"Mesh": src, "Value": t.attr(name), "Group ID": group, "Sample Group ID": group}, data_type="FLOAT"))
    return t.done(out)


def reduce(ob, faces):
    now = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    mod = ob.modifiers.new("d", "DECIMATE")
    mod.ratio = min(1, faces / now)
    mod.use_collapse_triangulate = True
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


def read(me, name, width=1):
    a = np.empty(len(me.attributes[name].data) * width, np.float32)
    me.attributes[name].data.foreach_get("value" if width == 1 else "vector", a)
    return a if width == 1 else a.reshape(-1, width)
