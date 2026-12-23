"""Renders transparent pictures for cards and the unit panel.
blender --background --factory-startup --python tools/blender/portraits.py -- <set>"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

name = sys.argv[sys.argv.index("--") + 1]
mod = importlib.import_module(name)
out = os.path.join(HERE, "..", "..", "scr", "ui", "cards" if name == "items" else "portraits")
kit.reset()
sc = bpy.context.scene
cam = bpy.data.cameras.new("c")
cam.type = "ORTHO"
co = bpy.data.objects.new("c", cam)
sc.collection.objects.link(co)
sc.camera = co
for e, rx, rz, col in ((3.6, 48, -38, (1, .95, .88)), (1.6, 70, 130, (.65, .75, 1)), (1.2, 20, 0, (1, 1, 1))):
    li = bpy.data.lights.new("l", "SUN")
    li.energy = e
    li.color = col
    lo = bpy.data.objects.new("l", li)
    lo.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    sc.collection.objects.link(lo)
w = bpy.data.worlds.new("w")
sc.world = w
if not w.node_tree:
    w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.20, .22, .27, 1)
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "Standard"
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.resolution_x = sc.render.resolution_y = 224

todo = dict(mod.ALL)
if name == "special":
    for skip in ("dragon_wings", "mech_tanker", "mech_fighter", "mech_archer", "mech_supporter", "infection", "mech_core"):
        todo.pop(skip)

    def megamech(k):
        mod.mech_core(k)
        for i, f in enumerate((mod.mech_tanker, mod.mech_fighter, mod.mech_archer, mod.mech_supporter)):
            sx, sy = ((1, 1), (-1, 1), (1, -1), (-1, -1))[i]
            with k.at((sx, sy, 0), rz=math.degrees(math.atan2(sy, sx)) + 90):
                f(k)
    todo["megamech"] = megamech
if name == "tiles":
    todo = {n: f for n, f in todo.items() if n.startswith("tile_")}
d = Vector((0, -math.cos(math.radians(16)), math.sin(math.radians(16))))
co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
inv = co.rotation_euler.to_matrix().transposed()
for key, fn in todo.items():
    k = kit.Kit()
    fn(k)
    ob = k.build(key)
    show_shade()
    ob.rotation_euler = (0, 0, math.radians(-26 if name != "tiles" else 38))
    bpy.context.view_layer.update()
    pts = [inv @ (ob.matrix_world @ v.co) for v in ob.data.vertices]
    lo = [min(p[i] for p in pts) for i in (0, 1)]
    hi = [max(p[i] for p in pts) for i in (0, 1)]
    cam.ortho_scale = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.06
    mid = inv.transposed() @ Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0))
    co.location = mid + d * 40
    file = key if name in ("items", "tiles", "special") else "%s_%s" % (name, key)
    sc.render.filepath = os.path.join(out, file + ".png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob)
print("PORTRAITS", name, len(todo))
