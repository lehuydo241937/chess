"""Sculpts, paints, bakes and rigs the models of one set.
blender --background --threads 8 --factory-startup --python tools/blender/build.py -- <set> [--only a,b] [--part 0/4] [--quick] [--moves]
--moves only gives finished models new animations.
Sets: normal (also writes its shards), iron, eldritch, dragon, aether, special, props, tiles
Writes <name>.glb (mesh, skeleton, idle, attack, skill) and <name>_albedo, _normal, _orm.webp"""
import importlib
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import kit  # noqa: E402
import paint  # noqa: E402
import rig  # noqa: E402
import shards  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
name = args[0]
opt = {a: args[i + 1] if i + 1 < len(args) else "" for i, a in enumerate(args) if a.startswith("--")}
mod = importlib.import_module(name)
dest = os.environ.get("DEST") or os.path.join(HERE, "..", "..", "scr", "model", *(("environment",) if name == "tiles" else ("character", name)))
theme = {"special": None, "props": None, "tiles": None}.get(name, name)
quick = "--quick" in opt
keys = [n for n in mod.ALL if "--only" not in opt or n in opt["--only"].split(",")]
if "--part" in opt:
    i, n = map(int, opt["--part"].split("/"))
    keys = keys[i::n]
for key in keys:
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module="cycles")
    kit.THEME = getattr(mod, "THEMES", {}).get(key) or theme or "normal"
    k = kit.Kit()
    mod.ALL[key](k)
    if "--moves" in opt:
        k.shapes(random.Random(key))
        rig.remake_moves(os.path.join(dest, key + ".glb"), k, kit.THEME)
        print("MOVED %s %.0fs" % (key, time.time() - t0), flush=True)
        continue
    if quick:
        k.voxel *= 1.4
    high, low, info = k.build(key, kit.THEME)
    paint.occlusion(high)
    paint.dress(high, k.mats, kit.THEME)
    paint.unwrap(low)
    size = k.pixels or (1536 if max(low.dimensions.x, low.dimensions.y) > 2.4 else 1024)
    paint.save(paint.bake(high, low, size // 2 if quick else size), dest, key)
    still = len(k.bones) == 1 or name == "props" or key.startswith(("tile", "island"))
    rig.export(low, os.path.join(dest, key + ".glb"), None if still else k, kit.THEME, k.soft)
    if name == "normal":
        folder = os.path.join(dest, "..", "shards")
        os.makedirs(folder, exist_ok=True)
        rig.export(shards.shatter(low, key), os.path.join(folder, key + ".glb"))
    bpy.context.view_layer.update()
    print("BUILT %s %.0fs tris %d bones %d high %.2f wide %.2f" % (key, time.time() - t0, len(low.data.polygons), len(k.bones), low.dimensions.z, max(low.dimensions.x, low.dimensions.y) / 2), flush=True)
