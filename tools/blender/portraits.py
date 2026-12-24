"""Renders the transparent pictures of the cards from the objects in items.py, with the same
sculpting and painting as the models. The pictures of the units come from the game itself, see
tools/portraits.gd.
blender --background --threads 8 --factory-startup --python tools/blender/portraits.py -- [--only a,b] [--part 0/4]"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import items  # noqa: E402
import kit  # noqa: E402
import paint  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

SIZE = 320
TURN = -26  # degrees the object is turned to show its side
RISE = 16  # degrees the camera looks down

args = sys.argv[sys.argv.index("--") + 1:]
opt = {a: args[i + 1] if i + 1 < len(args) else "" for i, a in enumerate(args) if a.startswith("--")}
dest = os.environ.get("DEST") or os.path.join(HERE, "..", "..", "scr", "ui", "cards")


def studio():
    sc = bpy.context.scene
    d = Vector((0, -math.cos(math.radians(RISE)), math.sin(math.radians(RISE))))
    lens = bpy.data.cameras.new("camera")
    lens.type = "ORTHO"
    cam = bpy.data.objects.new("camera", lens)
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    for at, power, size, color in (((-3, -4, 5), 520, 2.0, (1, .94, .86)), ((4.5, -3.5, 1.5), 170, 4, (.72, .84, 1)), ((2.5, 4, 4), 620, 1.4, (.80, .90, 1)), ((-3.5, 3, 1), 260, 1.5, (1, .80, .60))):
        lamp = bpy.data.lights.new("lamp", "AREA")
        lamp.energy, lamp.size, lamp.color = power, size, color
        ob = bpy.data.objects.new("lamp", lamp)
        ob.location = at
        ob.rotation_euler = (-Vector(at)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(ob)
    w = sc.world = bpy.data.worlds.new("sky")
    if not w.node_tree:
        w.use_nodes = True
    sky = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    sky.inputs[0].default_value, sky.inputs[1].default_value = (.30, .32, .38, 1), .9
    paint.device()
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 96, True
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    sc.view_settings.exposure = .35
    sc.render.film_transparent = True
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.resolution_percentage = 100
    return cam, d


keys = [n for n in items.ALL if "--only" not in opt or n in opt["--only"].split(",")]
if "--part" in opt:
    i, n = map(int, opt["--part"].split("/"))
    keys = keys[i::n]
for key in keys:
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module="cycles")
    kit.THEME = items.THEMES.get(key, "normal")
    k = kit.Kit()
    items.ALL[key](k)
    high, low, info = k.build(key, kit.THEME)
    ground = min(v.co.z for v in high.data.vertices)  # nothing sinks into the floor
    high.data.transform(Matrix.Translation((0, 0, -ground)))
    paint.occlusion(high)
    paint.dress(high, k.mats, kit.THEME)
    bpy.data.objects.remove(low)
    cam, d = studio()
    high.matrix_world = Matrix.Rotation(math.radians(TURN), 4, "Z")
    bpy.context.view_layer.update()
    inv = cam.rotation_euler.to_matrix().transposed()
    pts = [inv @ (high.matrix_world @ Vector(c)) for c in ([v.co for v in high.data.vertices][::7])]
    lo, hi = ([f(p[i] for p in pts) for i in (0, 1)] for f in (min, max))
    size = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.05
    # The lamps are made for an object two units high.
    high.matrix_world = Matrix.Scale(2.1 / size, 4) @ high.matrix_world
    cam.data.ortho_scale = 2.1
    cam.location = inv.transposed() @ Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0)) * (2.1 / size) + d * 20
    bpy.context.scene.render.filepath = os.path.join(dest, key + ".png")
    bpy.ops.render.render(write_still=True)
    print("PICTURE %s %.0fs" % (key, time.time() - t0), flush=True)
