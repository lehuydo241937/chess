"""First half of the cover pictures: poses the finely sculpted models and writes down where
light, rim light and shadow fall, which way every surface looks and what it is made of.
`ink.py` draws the picture from that.
  blender --background --factory-startup --python tools/cover/render.py -- build <set/key>...
  blender --background --factory-startup --python tools/cover/render.py -- shot <name>... [--draft | --scout]
CACHE is the folder for the sculpts and the masks (default: build/cover, which git ignores)."""
import importlib
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "blender")]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402
import kit  # noqa: E402
import paint  # noqa: E402
import rig  # noqa: E402
import sculpt  # noqa: E402
import shots  # noqa: E402

CACHE = os.environ.get("CACHE") or os.path.join(HERE, "..", "..", "build", "cover")
args = sys.argv[sys.argv.index("--") + 1:]


clock = [time.time()]


def lap(what):
    print("    %-10s %5.1fs" % (what, time.time() - clock[0]), flush=True)
    clock[0] = time.time()


def kit_of(what):
    """The building instructions of a model and the set it belongs to."""
    name, key = what.split("/")
    mod = importlib.import_module(name)
    kit.THEME = getattr(mod, "THEMES", {}).get(key) or {"special": None}.get(name, name) or "normal"
    k = kit.Kit()
    mod.ALL[key](k)
    return k, kit.THEME


def build(what):
    """Sculpts a model once and keeps it, without the plinth it stands on."""
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    k, theme = kit_of(what)
    name = what.replace("/", "_")
    high, low, info = k.build(name, theme)
    bpy.data.objects.remove(low)
    me = high.data
    unit = np.rint(sculpt.read(me, "unit")).astype(int)
    base = np.array([i[2] == "base" for i in info])[unit]
    high["info"] = [kit.KINDS.index(i[2]) for i in info]
    high.name = me.name = name
    os.makedirs(CACHE, exist_ok=True)
    bpy.data.libraries.write(os.path.join(CACHE, name + ".blend"), {high})
    print("SCULPT %s %.0fs, %d points, %d of them plinth" % (what, time.time() - t0, len(me.vertices), base.sum()), flush=True)


def taller(z, a):
    """The figures of a chess set are stout. On a cover everything below the neck is longer."""
    much, neck = a["hero"], a["neck"]
    return np.where(z < neck, z * much, z + neck * (much - 1))


def bend(co, a):
    """Lays something straight along a curve through a["path"]: [(x, y, z, which way is up)].
    a["along"] is the axis it was built on, "y" for the serpent and "z" for the tentacle."""
    pts = np.array([p[:3] for p in a["path"]], float)
    ups = np.array([p[3] if len(p) > 3 else a.get("up", (0, 0, 1)) for p in a["path"]], float)
    t = np.linspace(0, len(pts) - 1, 60 * len(pts))
    i = np.clip(t.astype(int), 0, len(pts) - 2)
    f = (t - i)[:, None]

    def smooth(q):
        q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
        p0, p1, p2, p3 = q[i], q[i + 1], q[i + 2], q[i + 3]
        return .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
    line, up = smooth(pts), smooth(ups)
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    up -= way * (up * way).sum(1, keepdims=True)
    up /= np.linalg.norm(up, axis=1, keepdims=True)
    side = np.cross(way, up)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    if a.get("along", "y") == "y":
        at, x, h = co[:, 1], co[:, 0], co[:, 2]
    else:
        at, x, h = co[:, 2], co[:, 0], -co[:, 1]
    size = a.get("scale", 1.0)
    long = a.get("long", at.max())
    q = at / long * run[-1]
    out = np.zeros_like(co)
    for c in range(3):
        base = np.interp(q, run, line[:, c]) + (np.minimum(q, 0) + np.maximum(q - run[-1], 0)) * np.interp(q, run, way[:, c])
        out[:, c] = base + x * size * np.interp(q, run, side[:, c]) + h * size * np.interp(q, run, up[:, c])
    return out


def posed(a):
    """A model as an object of the scene, in the pose its shot asks for."""
    k, theme = kit_of(a["model"])
    name = a["model"].replace("/", "_")
    shapes, _ = k.shapes(random.Random(name))
    soft = {s[0] for s in shapes if s[1] in (sculpt.SOFT, sculpt.BONY)}
    with bpy.data.libraries.load(os.path.join(CACHE, name + ".blend")) as (there, here):
        here.objects = there.objects
    ob = here.objects[0]
    me = ob.data
    bpy.context.scene.collection.objects.link(ob)
    lap("loaded")
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    if "hero" in a:
        a = {**a, "neck": next(k.bones[b][0].z for b in ("head", "chest") if b in k.bones) - .04}
        co[:, 2] = taller(co[:, 2], a)
        for b, (j, up) in k.bones.items():
            k.bones[b] = (Vector((j.x, j.y, float(taller(j.z, a)))), up)
    if "path" in a:
        if a.get("jaw") and "mjaw" in k.bones:  # it opens its mouth before it is bent
            w = rig.weights(ob, k, soft)[:, list(k.bones).index("mjaw")][:, None]
            j = np.array(k.bones["mjaw"][0], np.float32)
            m = np.array(kit.rot(a["jaw"]).to_3x3(), np.float32)
            co = co * (1 - w) + ((co - j) @ m.T + j) * w
        co = bend(co, a)
    elif len(k.bones) > 1:
        r = rig.Rig(k)
        r.outline = {}
        what, when = a.get("move", ("idle", 0))
        poses = rig.sample(r, what, theme)
        pose = poses[min(len(poses) - 1, round(when * rig.FPS))]
        if "pose" in a:  # a pose of its own
            pose = r.solve(a["pose"])
        lap("moved")
        kept = os.path.join(CACHE, name + "_weights.npz")  # they take longer than all the rest
        if not os.path.exists(kept):
            ids, val = rig.strongest(rig.weights(ob, k, soft))
            np.savez(kept, ids=ids, val=val)
        with np.load(kept) as d:
            ids, val = d["ids"], d["val"]
        lap("weights")
        out = np.zeros_like(co)
        for i, b in enumerate(k.bones):
            q, j = pose[b]
            m = np.array(q.to_matrix(), np.float32)
            grow = pose["size"].get(b, 1.0) if "size" in pose else 1.0
            part = (co - np.array(r.at[b], np.float32)) * grow @ m.T + np.array(j, np.float32)
            much = np.where(ids == i, val, 0).sum(1)
            out += part * much[:, None]
        co = out
    me.vertices.foreach_set("co", co.ravel())
    lap("posed")
    if not a.get("plinth"):
        kinds = np.array(ob["info"])[np.rint(sculpt.read(me, "unit")).astype(int)]
        gone = kinds == kit.KINDS.index("base")
        low = a.get("above")  # what else is cut away below this height
        if low is not None:
            gone |= co[:, 2] < low
        me.attributes.new("gone", "BOOLEAN", "POINT").data.foreach_set("value", gone)
        mod = ob.modifiers.new("gone", "MASK")
        g = ob.vertex_groups.new(name="gone")
        g.add(np.flatnonzero(gone).tolist(), 1.0, "REPLACE")
        mod.vertex_group, mod.invert_vertex_group = "gone", True
    me.update()
    paint.dress(ob, k.mats, theme)
    lap("dressed")
    s = a.get("scale", 1.0) if "path" not in a else 1.0
    ob.matrix_world = Matrix.Translation(a.get("at", (0, 0, 0))) @ Matrix.Rotation(math.radians(a.get("tilt", 0)), 4, "Y") @ Matrix.Rotation(math.radians(a.get("turn", 0)), 4, "Z") @ Matrix.Rotation(math.radians(a.get("lean", 0)), 4, "X") @ Matrix.Scale(s, 4)
    ob.pass_index = a.get("id", 1)
    return ob


def emission(name, make):
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    e, end = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
    t.links.new(make(t), e.inputs[0])
    t.links.new(e.outputs[0], end.inputs[0])
    return m


def view_of(t):
    """Red and green: where the surface looks, as the camera sees it. Blue: how far it is."""
    geo, to, cam = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeVectorTransform"), t.nodes.new("ShaderNodeCameraData")
    to.vector_type, to.convert_from, to.convert_to = "NORMAL", "WORLD", "CAMERA"
    t.links.new(geo.outputs["Normal"], to.inputs[0])
    a, b = t.nodes.new("ShaderNodeSeparateXYZ"), t.nodes.new("ShaderNodeCombineXYZ")
    t.links.new(to.outputs[0], a.inputs[0])
    for i in (0, 1):
        plus = t.nodes.new("ShaderNodeMath")
        plus.inputs[1].default_value = 2.0  # light cannot be negative
        t.links.new(a.outputs[i], plus.inputs[0])
        t.links.new(plus.outputs[0], b.inputs[i])
    t.links.new(cam.outputs["View Z Depth"], b.inputs[2])
    return b.outputs[0]


def marks(m, number):
    """What a material is, how much it glows and whose it is, sent out as light."""
    t = m.node_tree
    c, who = t.nodes.new("ShaderNodeCombineXYZ"), t.nodes.new("ShaderNodeObjectInfo")
    c.inputs[0].default_value = number
    t.links.new(t.nodes["light"].outputs[0], c.inputs[1])
    t.links.new(who.outputs["Object Index"], c.inputs[2])
    t.links.new(c.outputs[0], t.nodes["emit"].inputs["Color"])
    t.links.new(t.nodes["emit"].outputs[0], t.nodes["end"].inputs[0])


def sun(way, color, soft):
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy, lamp.angle, lamp.color = math.pi, math.radians(soft), color
    ob = bpy.data.objects.new("sun", lamp)
    ob.rotation_euler = Vector(way).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)


def shot(name, draft, scout=False):
    t0 = time.time()
    s = shots.SHOTS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module="cycles")
    sc = bpy.context.scene
    obs = [posed(a) for a in s["actors"]]
    if "floor" in s:
        bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, s["floor"]))
        bpy.context.object.is_shadow_catcher = False
    lens = bpy.data.cameras.new("camera")
    lens.lens, lens.sensor_width, lens.clip_end = s.get("lens", 35), 36, 500
    lens.sensor_fit = "HORIZONTAL"
    lens.shift_x, lens.shift_y = s.get("shift", (0, 0))
    cam = bpy.data.objects.new("camera", lens)
    cam.location = s["eye"]
    cam.rotation_euler = ((Vector(s["look"]) - Vector(s["eye"])).to_track_quat("-Z", "Y").to_matrix() @ Matrix.Rotation(math.radians(s.get("roll", 0)), 3, "Z")).to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    paint.device()
    w, h = s["size"]
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 25 if scout else 50 if draft else 100
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "Raw"
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode, sc.render.image_settings.color_depth = "OPEN_EXR", "RGBA", "32"
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0
    world = sc.world = bpy.data.worlds.new("sky")
    if not world.node_tree:
        world.use_nodes = True
    sky = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    layer = bpy.context.view_layer
    used = sorted({m for ob in obs for m in ob.data.materials}, key=lambda m: m.name)

    def render(what, samples, crisp):
        sc.cycles.samples = samples
        sc.cycles.pixel_filter_type = "BOX" if crisp else "BLACKMAN_HARRIS"
        sc.cycles.filter_width = .01 if crisp else 1.5
        path = os.path.join(CACHE, "%s_%s.exr" % (name, what))
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path)
        img.colorspace_settings.name = "Non-Color"
        a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
        img.pixels.foreach_get(a)
        a = a.reshape(img.size[1], img.size[0], 4)[::-1]
        bpy.data.images.remove(img)
        os.remove(path)
        lap(what)
        return a
    if not scout:
        # What is where: one sample in the middle of every pixel.
        sky.inputs[1].default_value = 0
        for i, m in enumerate(used):
            marks(m, i + 1)
        what = render("what", 1, True)
        # Colours, for the pattern on scales, wood and cloth.
        paint.output(used, "color")
        color = render("color", 4, False)
        layer.material_override = emission("view", view_of)
        view = render("view", 1, True)
    # Three lights at once: red from the front, green along the edges, blue from everywhere.
    white = bpy.data.materials.new("white")
    if not white.node_tree:
        white.use_nodes = True
    white.node_tree.nodes.clear()
    d, end = white.node_tree.nodes.new("ShaderNodeBsdfDiffuse"), white.node_tree.nodes.new("ShaderNodeOutputMaterial")
    d.inputs[0].default_value = (1, 1, 1, 1)
    white.node_tree.links.new(d.outputs[0], end.inputs[0])
    layer.material_override = white
    sun(s["key"], (1, 0, 0), 2)
    sun(s["rim"], (0, 1, 0), 6)
    sky.inputs[0].default_value, sky.inputs[1].default_value = (0, 0, 1, 1), 1
    light = render("light", 12 if draft else 40, False)
    if scout:
        np.save(os.path.join(CACHE, name + "_scout.npy"), light)
        print("SHOT %s %.0fs" % (name, time.time() - t0), flush=True)
        return
    np.savez(os.path.join(CACHE, name + ".npz"), names=[m.name for m in used], what=what[..., 0].round().astype(np.uint8), glow=what[..., 1].astype(np.float16),
             who=what[..., 2].round().astype(np.uint8), color=color[..., :3].astype(np.float16), normal=(view[..., :2] - 2).astype(np.float16), far=view[..., 2].astype(np.float32),
             light=light[..., :3].astype(np.float16), solid=light[..., 3].astype(np.float16))
    print("SHOT %s %.0fs %s" % (name, time.time() - t0, [m.name for m in used]), flush=True)


todo = [a for a in args[1:] if not a.startswith("--")]
for a in todo:
    build(a) if args[0] == "build" else shot(a, "--draft" in args, "--scout" in args)
