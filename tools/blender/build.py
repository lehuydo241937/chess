"""blender --background --factory-startup --python tools/blender/build.py -- <set> [--sheet out.png] [--only a,b] [--no-export]
Sets: normal, iron, eldritch, dragon, aether, special, shards, props, tiles"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
name = args[0]
opt = {a: args[i + 1] if i + 1 < len(args) else "" for i, a in enumerate(args) if a.startswith("--")}
mod = importlib.import_module(name)
dest = os.path.join(HERE, "..", "..", "scr", "model", *(("environment",) if name == "tiles" else ("character", name)))
kit.reset()
obs = []
for key, fn in mod.ALL.items():
    if "--only" in opt and not any(p in key for p in opt["--only"].split(",")):
        continue
    k = kit.Kit()
    fn(k)
    ob = k.build(key)
    if "--no-export" not in opt:
        kit.export(ob, os.path.join(dest, key + ".glb"))
    obs.append(ob)
tris = [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs]
tall = [round(max(v.co.z for v in o.data.vertices), 2) for o in obs]
wide = [round(max(max(abs(v.co.x), abs(v.co.y)) for v in o.data.vertices), 2) for o in obs]
print("BUILT", len(obs), "tris", min(tris), "-", max(tris), "height", min(tall), "-", max(tall), "half width max", max(wide), obs[wide.index(max(wide))].name)
if "--sheet" in opt:
    kit.sheet(obs, opt["--sheet"], cols=int(opt.get("--cols", 6)), top=float(opt.get("--top", 3.6)), cell=float(opt.get("--cell", 2.6)), px=int(opt.get("--px", 230)))
