"""Paints a sculpt and bakes it onto the reduced model.

Every material is a small recipe of layers: paint with chips down to the steel, bronze with
green in the corners, chitin, lacquer, cloth. The recipes look at the sculpt itself: worn at
its edges, dirty where little light gets in. Baked are three pictures:
  albedo: colour; alpha says where the colour of the side goes
  normal: the shape of the sculpt (OpenGL)
  orm:    ambient occlusion, roughness, metal; alpha says where it glows
"""
import math
import os
import bpy
import numpy as np
import sculpt

STEEL = (.46, .47, .49)
RUST = (.19, .062, .022)
DUST = (.30, .25, .19)


class Mix:
    """Shader nodes, written like formulas."""

    def __init__(self, tree):
        self.t = tree
        self.kept = {}

    def node(self, kind, ins=(), out=0, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (ins.items() if isinstance(ins, dict) else enumerate(ins)):
            if v is None:
                continue
            s = n.inputs[k] if isinstance(k, int) else next(s for s in n.inputs if k in (s.identifier, s.name) and s.enabled)
            self.link(v, s)
        return n.outputs[out]

    def link(self, v, s):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, s)
        elif s.type == "RGBA" and not isinstance(v, (int, float)):
            s.default_value = (*v[:3], 1)
        elif s.type == "VECTOR" and isinstance(v, (int, float)):
            s.default_value = (v, v, v)
        else:
            s.default_value = v

    def once(self, key, make):
        if key not in self.kept:
            self.kept[key] = make()
        return self.kept[key]

    def m(self, op, a, b=None, c=None, clamp=False):
        return self.node("ShaderNodeMath", (a, b, c), operation=op, use_clamp=clamp)

    def add(self, a, b): return self.m("ADD", a, b)
    def sub(self, a, b): return self.m("SUBTRACT", a, b)
    def mul(self, a, b): return self.m("MULTIPLY", a, b)
    def top(self, a, b): return self.m("MAXIMUM", a, b)
    def sat(self, a): return self.m("ADD", a, 0.0, clamp=True)
    def inv(self, a): return self.m("SUBTRACT", 1.0, a, clamp=True)

    def ramp(self, x, a, b, to=(0.0, 1.0)):
        """Smooth step from a to b (a may be the larger one)."""
        lo, hi, t0, t1 = (a, b, *to) if a < b else (b, a, to[1], to[0])
        return self.node("ShaderNodeMapRange", {"Value": x, "From Min": lo, "From Max": hi, "To Min": t0, "To Max": t1}, interpolation_type="SMOOTHSTEP")

    def lerp(self, a, b, f):
        n = self.t.nodes.new("ShaderNodeMix")
        n.data_type = "FLOAT"
        for v, i in ((f, 0), (a, 2), (b, 3)):
            self.link(v, n.inputs[i])
        return n.outputs[0]

    def blend(self, a, b, f, how="MIX"):
        """Mixes two colours."""
        n = self.t.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = how
        for v, i in ((f, 0), (a, 6), (b, 7)):
            self.link(v, n.inputs[i])
        return n.outputs[2]

    def shade(self, color, f):
        """A colour made darker or lighter by a factor."""
        return self.node("ShaderNodeVectorMath", {"Vector": color, "Scale": f}, operation="SCALE")

    def attr(self, name, out="Fac"):
        n = self.t.nodes.new("ShaderNodeAttribute")
        n.attribute_name = name
        return n.outputs[out]

    # --- what the sculpt says about this spot
    @property
    def at(self): return self.once("at", lambda: self.attr("rest", "Vector"))
    @property
    def ao(self): return self.once("ao", lambda: self.attr("AO"))
    @property
    def luck(self): return self.once("luck", lambda: self.attr("luck"))
    @property
    def curve(self): return self.once("curve", lambda: self.node("ShaderNodeNewGeometry", out=7))
    @property
    def edge(self): return self.once("edge", lambda: self.ramp(self.curve, .510, .570))
    @property
    def cave(self): return self.once("cave", lambda: self.ramp(self.curve, .485, .40))
    @property
    def seam(self): return self.once("seam", lambda: self.ramp(self.attr("seam"), .022, .002))
    @property
    def up(self): return self.once("up", lambda: self.ramp(self.node("ShaderNodeSeparateXYZ", (self.node("ShaderNodeNewGeometry", out=1),), 2), .15, .95))
    @property
    def grime(self):
        """Dirt collects where little light gets in and in the seams."""
        def make():
            deep = self.ramp(self.ao, .80, .22)
            spots = self.ramp(self.noise(7, 5), .30, .72)
            return self.sat(self.mul(self.top(self.top(deep, self.mul(self.cave, .8)), self.mul(self.seam, .75)), self.lerp(.55, 1.15, spots)))
        return self.once("grime", make)

    def coords(self, stretch):
        """Position along and across the part: x and y across, z along it."""
        if stretch is None:
            return self.at
        def make():
            way = self.attr("flow", "Vector")
            along = self.node("ShaderNodeVectorMath", (self.at, way), 1, operation="DOT_PRODUCT")
            rest = self.node("ShaderNodeVectorMath", (self.at, self.node("ShaderNodeVectorMath", {"Vector": way, "Scale": self.mul(along, 1 - stretch)}, operation="SCALE")), operation="SUBTRACT")
            return rest
        return self.once("coords%s" % stretch, make)

    def noise(self, scale, detail=3.0, rough=.55, stretch=None, warp=0.0):
        return self.once("noise%s" % ((scale, detail, rough, stretch, warp),), lambda: self.node("ShaderNodeTexNoise", {"Vector": self.coords(stretch), "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": warp}))

    def cells(self, scale, feature="F1", stretch=None, out=0, wild=1.0):
        return self.node("ShaderNodeTexVoronoi", {"Vector": self.coords(stretch), "Scale": scale, "Randomness": wild}, out, feature=feature)

    def scratches(self, much=.5):
        """Fine lines in two directions."""
        def make():
            out = 0.0
            for i, turn in enumerate(((.3, .5, .2), (1.2, -.4, .9))):
                v = self.node("ShaderNodeMapping", {"Vector": self.at, "Rotation": turn, "Scale": (6, 190, 190)})
                line = self.ramp(self.node("ShaderNodeTexNoise", {"Vector": v, "Scale": 1.0, "Detail": 1.0}), .66, .74)
                out = self.top(out, self.mul(line, self.ramp(self.noise(3.1 + i, 2), .48, .62)))
            return out
        return self.mul(self.once("scratches", make), much)


# --- Recipes. Each returns colour, roughness, metal, height in metres, side colour and glow.

def painted(s, base, rough=.42, under=STEEL, wear=1.0, rust=0.0, team=0.0):
    """Enamel over metal: chipped at the edges, scratched, dirty in the corners."""
    tone = s.blend(base, s.shade(base, .72), s.ramp(s.noise(4.5, 5), .35, .7))
    tone = s.shade(tone, s.lerp(.90, 1.10, s.luck))
    ragged = s.add(s.mul(s.edge, .85), s.sub(s.mul(s.noise(34, 6, .65), 1.1), .62))
    chips = s.mul(s.ramp(ragged, .42, .50), wear)
    halo = s.mul(s.ramp(ragged, .30, .46), wear)
    marks = s.scratches(.8 * wear)
    bare = s.top(chips, s.mul(marks, .55))
    color = s.blend(s.blend(tone, s.shade(tone, 1.35), s.mul(halo, .5)), under, bare)
    metal, rgh = bare, s.lerp(s.add(rough, s.mul(s.sub(s.noise(19, 4), .5), .28)), .34, bare)
    if rust:
        r = s.mul(s.ramp(s.mul(s.grime, s.noise(16, 6, .7)), .24, .46), rust)
        color, metal, rgh = s.blend(color, RUST, r), s.mul(metal, s.inv(r)), s.lerp(rgh, .9, r)
    color, rgh = dirt(s, color, rgh, .85)
    high = s.sub(s.mul(s.noise(75, 2), .0006), s.add(s.mul(chips, .0016), s.mul(marks, .0010)))
    return color, rgh, metal, high, s.mul(s.inv(bare), team), 0.0


def dirt(s, color, rough, much=.8, dust=.28):
    """Dark grime in the corners and a little pale dust on what looks up."""
    color = s.blend(color, s.shade(color, .16), s.mul(s.grime, much))
    lies = s.mul(s.mul(s.up, s.ramp(s.noise(9, 6, .65), .42, .78)), dust)
    return s.blend(color, DUST, lies), s.lerp(s.lerp(rough, .88, s.mul(s.grime, much)), .9, lies)


def metal(s, base, rough=.30, dark=None, patina=None, brush=.5):
    """Bare metal: brushed along the part, polished edges, tarnish or verdigris in the corners."""
    grain = s.noise(70, 3, .6, stretch=.06)
    tone = s.blend(base, dark or s.shade(base, .45), s.ramp(s.noise(6, 6, .62), .42, .78))
    tone = s.blend(tone, s.shade(base, 1.35), s.mul(s.edge, .75))
    rgh = s.add(s.add(rough, s.mul(s.sub(grain, .5), .30 * brush)), s.sub(s.mul(s.ramp(s.noise(8, 5), .3, .8), .24), s.mul(s.edge, .10)))
    met, marks = 1.0, s.scratches(.6)
    color = tone
    if patina:
        p = s.ramp(s.mul(s.add(s.grime, .10), s.ramp(s.noise(11, 6, .68), .30, .66)), .16, .50)
        color, rgh, met = s.blend(color, patina, s.mul(p, .85)), s.lerp(rgh, .86, p), s.inv(s.mul(p, .85))
    color, rgh = dirt(s, color, rgh, .72, .16)
    high = s.sub(s.add(s.mul(grain, .0005 * brush), s.mul(s.noise(17, 3), .0010)), s.mul(marks, .0009))
    return color, rgh, met, high, 0.0, 0.0


def chitin(s, base, rim, rough=.30, wet=.0):
    """Horn and shell: ridges across the limb, veins, a waxy shine."""
    ridges = s.node("ShaderNodeTexWave", {"Vector": s.coords(1.0), "Scale": 9.0, "Distortion": 7.0, "Detail": 3.0, "Detail Scale": 1.4}, 1)
    cell = s.cells(15, "DISTANCE_TO_EDGE", .5)
    vein = s.ramp(cell, .07, .0)
    tone = s.blend(s.shade(base, .7), rim, s.ramp(s.noise(5, 5, .6, warp=.8), .40, .74))
    tone = s.blend(tone, s.shade(rim, 1.35), s.mul(s.edge, .65))
    tone = s.blend(tone, s.shade(base, .35), s.mul(vein, .55))
    rgh = s.sub(s.add(rough, s.mul(s.noise(22, 4), .22)), wet)
    color, rgh = dirt(s, tone, rgh, .75, .0)
    high = s.add(s.mul(ridges, .0024), s.sub(s.mul(s.noise(48, 4), .0022), s.mul(vein, .0030)))
    return color, rgh, 0.0, high, 0.0, 0.0


def flesh(s, base, deep, rough=.34):
    """Raw muscle: strands along the limb, blood in the furrows."""
    strand = s.noise(26, 4, .6, stretch=.13, warp=.4)
    vein = s.ramp(s.m("ABSOLUTE", s.sub(s.noise(7.5, 3, .5, warp=1.2), .5)), .028, .004)
    tone = s.blend(deep, base, s.ramp(strand, .32, .62))
    tone = s.blend(tone, (.30, .10, .30), s.mul(vein, .7))
    tone = s.blend(tone, s.shade(base, 1.3), s.mul(s.edge, .5))
    color, rgh = dirt(s, tone, s.add(rough, s.mul(s.noise(30, 3), .2)), .7, 0)
    return color, rgh, 0.0, s.add(s.mul(strand, .0052), s.add(s.mul(vein, .0040), s.mul(s.noise(90, 2), .0010))), 0.0, 0.0


def scaled(s, base, rim, rough=.36, metal_=.0):
    """Skin under scales; each scale is a little different and pale at its tip."""
    tone = s.blend(s.shade(base, .62), base, s.ramp(s.noise(4, 5), .32, .66))
    tone = s.blend(tone, rim, s.mul(s.edge, .60))
    tone = s.blend(tone, s.shade(base, .30), s.mul(s.cave, .8))
    rgh = s.add(rough, s.mul(s.sub(s.noise(28, 4), .5), .35))
    color, rgh = dirt(s, tone, rgh, .75, .10)
    return color, rgh, metal_, s.add(s.mul(s.noise(60, 3), .0010), s.mul(s.noise(40, 2, stretch=.2), .0012)), 0.0, 0.0


def lacquer(s, base, team=0.0):
    """Many coats of polish with fine cracks; worn to dark wood at the edges."""
    crack = s.ramp(s.cells(11, "DISTANCE_TO_EDGE"), .012, .002)
    crack = s.mul(crack, s.ramp(s.noise(3, 3), .5, .62))
    worn = s.ramp(s.add(s.mul(s.edge, .8), s.sub(s.noise(30, 5, .65), .52)), .46, .58)
    tone = s.blend(s.shade(base, .70), base, s.ramp(s.noise(5, 5), .3, .7))
    tone = s.blend(tone, (.060, .028, .018), s.top(worn, s.mul(crack, .8)))
    color, rgh = dirt(s, tone, s.lerp(s.add(.20, s.mul(s.noise(16, 4), .22)), .62, worn), .8, .22)
    return color, rgh, 0.0, s.sub(s.mul(s.noise(55, 2), .0005), s.add(s.mul(worn, .0012), s.mul(crack, .0016))), s.mul(s.inv(worn), team), 0.0


def stone(s, base, team=0.0, veins=.0, rough=.80):
    """Chiselled stone: pits, chips, moss-dark corners; `veins` turns it into marble."""
    pits = s.ramp(s.cells(38), .30, .06)
    chips = s.ramp(s.add(s.mul(s.edge, .7), s.sub(s.noise(15, 6, .62), .45)), .40, .58)
    tone = s.blend(s.shade(base, .74), s.shade(base, 1.1), s.noise(8, 7, .62))
    if veins:
        v = s.ramp(s.m("ABSOLUTE", s.sub(s.noise(2.6, 7, .58, warp=1.6), .5)), .045, .0)
        tone = s.blend(tone, s.shade(base, .42), s.mul(v, veins))
    tone = s.blend(tone, s.shade(base, 1.25), s.mul(chips, .6))
    color, rgh = dirt(s, tone, s.add(rough - .1, s.mul(s.noise(24, 5), .2)), .8, .3)
    high = s.sub(s.mul(s.noise(20, 8, .62), .0060 * (1 if rough > .5 else .15)), s.add(s.mul(pits, .0030 * (1 if rough > .5 else .1)), s.mul(chips, .0030)))
    return color, rgh, 0.0, high, team, 0.0


def wood(s, base, team=0.0, rough=.45):
    """Turned and oiled wood: long grain, year rings, dents."""
    ring = s.node("ShaderNodeTexWave", {"Vector": s.coords(.16), "Scale": 5.0, "Distortion": 9.0, "Detail": 4.0, "Detail Scale": .8, "Detail Roughness": .6}, 1)
    fibre = s.noise(95, 4, .7, stretch=.035)
    tone = s.blend(s.shade(base, .74), base, s.ramp(s.add(s.mul(ring, .30), s.mul(fibre, .75)), .25, .72))
    tone = s.blend(tone, s.shade(base, 1.18), s.mul(s.edge, .55))
    color, rgh = dirt(s, tone, s.add(rough - .12, s.mul(fibre, .30)), .82, .12)
    high = s.sub(s.add(s.mul(fibre, .0011), s.mul(ring, .0007)), s.mul(s.scratches(), .0010))
    return color, rgh, 0.0, high, team, 0.0


def bone(s, base, team=0.0):
    """Old bone: stained in the corners, cracked along its length."""
    crack = s.ramp(s.m("ABSOLUTE", s.sub(s.noise(17, 3, .5, stretch=.10), .5)), .030, .004)
    crack = s.mul(crack, s.ramp(s.noise(4, 2), .52, .66))
    tone = s.blend(s.shade(base, .62), base, s.ramp(s.noise(7, 6, .6), .30, .60))
    tone = s.blend(tone, (.10, .052, .025), s.top(s.mul(crack, .6), s.mul(s.grime, .60)))
    tone = s.blend(tone, s.shade(base, 1.2), s.mul(s.edge, .5))
    color, rgh = dirt(s, tone, s.add(.42, s.mul(s.noise(30, 4), .25)), .55, .08)
    return color, rgh, 0.0, s.sub(s.mul(s.noise(42, 5, .6, stretch=.4), .0030), s.mul(crack, .0035)), team, 0.0


def jade(s, base, pale):
    """Polished stone: clouds in the depth, a waxy shine, dirt only in the corners."""
    cloud = s.ramp(s.noise(5, 5, .6, warp=1.6), .36, .66)
    tone = s.blend(base, pale, s.mul(cloud, .75))
    tone = s.blend(tone, s.shade(pale, 1.25), s.mul(s.edge, .5))
    color, rgh = dirt(s, tone, s.add(.12, s.mul(s.noise(30, 4), .10)), .45, 0)
    return color, rgh, 0.0, s.mul(s.noise(60, 3), .0005), 0.0, 0.0


def ivory(s, base):
    """Smooth carved mask, stained where it is deep."""
    tone = s.blend(s.shade(base, .80), base, s.ramp(s.noise(6, 4), .35, .6))
    tone = s.blend(tone, (.16, .085, .045), s.mul(s.grime, .60))
    color, rgh = dirt(s, tone, s.add(.30, s.mul(s.noise(26, 4), .12)), .35, 0)
    return color, rgh, 0.0, s.mul(s.noise(70, 3), .0006), 0.0, 0.0


def leather(s, base):
    """Grained hide, rubbed pale at the edges."""
    grain = s.cells(62, "DISTANCE_TO_EDGE")
    tone = s.blend(s.shade(base, .55), base, s.ramp(s.noise(9, 5), .3, .7))
    tone = s.blend(tone, s.shade(base, 2.1), s.mul(s.edge, .55))
    color, rgh = dirt(s, tone, s.add(.52, s.mul(s.noise(26, 4), .25)), .8, .2)
    return color, rgh, 0.0, s.add(s.mul(s.ramp(grain, 0, .16), .0016), s.mul(s.noise(14, 4), .0022)), 0.0, 0.0


def cloth(s, base, team=0.0):
    """Heavy woven cloth with a frayed, muddy hem."""
    v = s.node("ShaderNodeSeparateXYZ", (s.at,))
    n = s.t.nodes.new("ShaderNodeSeparateXYZ")
    s.link(s.at, n.inputs[0])
    warp = s.m("SINE", s.mul(s.add(n.outputs[0], n.outputs[1]), 420))
    weft = s.m("SINE", s.mul(n.outputs[2], 420))
    weave = s.mul(s.add(s.mul(warp, weft), 1.0), .5)
    fold = s.noise(5, 4, .5, stretch=.25)
    mud = s.mul(s.ramp(s.add(n.outputs[2], s.mul(s.noise(8, 5), .22)), .62, .26), .75)
    tone = s.blend(s.shade(base, .58), base, s.ramp(fold, .28, .62))
    tone = s.blend(tone, s.shade(base, 1.25), s.mul(s.edge, .5))
    tone = s.blend(tone, (.085, .062, .045), mud)
    color, rgh = dirt(s, tone, s.add(.80, s.mul(weave, .12)), .75, .12)
    return color, rgh, 0.0, s.add(s.mul(weave, .0011), s.mul(fold, .0085)), s.mul(s.inv(mud), team), 0.0


def rubber(s, base):
    """Dark gunmetal, tyres and gloves."""
    tone = s.blend(base, s.shade(base, 2.1), s.mul(s.edge, .8))
    color, rgh = dirt(s, tone, s.add(.44, s.mul(s.noise(18, 5), .28)), .6, .22)
    return color, rgh, .35, s.sub(s.mul(s.noise(85, 3), .0008), s.mul(s.scratches(), .0008)), 0.0, 0.0


def glow(s, base, team=0.0, veins=0.0):
    """Light behind a skin: hot in the middle, darker towards its frame, with veins and
    something floating in it."""
    if team:
        return s.shade(base, 1.0), .25, 0.0, 0.0, team, s.ramp(s.ao, .1, .6)
    heart = s.ramp(s.ao, .30, .95)
    swirl = s.ramp(s.noise(7, 4, .55, warp=1.8), .30, .68)
    vein = s.mul(s.ramp(s.cells(13, "DISTANCE_TO_EDGE"), .09, .0), veins) if veins else 0.0
    light = s.mul(heart, s.mul(s.lerp(.30, 1.0, swirl), s.sub(1.0, s.mul(vein, .55))))
    tone = s.blend(s.shade(base, .30), s.blend(base, (1, 1, .9), .12), light)
    return tone, .16, 0.0, s.add(s.mul(s.noise(20, 3), .0012), s.mul(vein, .0016)), 0.0, s.lerp(.22, 1.0, light)


KIND = "CUDA"  # OPTIX has to compile its kernels for the occlusion node, which takes many minutes
WHITE = (.80, .80, .80)
# Recipes by material. "Team" and cloth depend on the faction.
MATS = {
    "Dark": lambda s: rubber(s, (.032, .033, .038)),
    "Leather": lambda s: leather(s, (.155, .072, .036)),
    "Steel": lambda s: metal(s, (.50, .52, .55), .30, (.20, .20, .22)),
    "Bone": lambda s: bone(s, (.62, .52, .36)),
    "Stone": lambda s: stone(s, (.19, .195, .21)),
    "Gold": lambda s: metal(s, (.83, .52, .17), .26, (.36, .18, .05), (.05, .035, .02)),
    "Wood": lambda s: wood(s, (.20, .098, .045)),
    "Paper": lambda s: cloth(s, (.66, .54, .36)),
    "Red": lambda s: painted(s, (.42, .022, .020), .35),
    "Blue": lambda s: painted(s, (.020, .115, .40), .35),
    "Green": lambda s: painted(s, (.030, .24, .075), .35),
    "Amber": lambda s: painted(s, (.50, .215, .012), .35),
    "Heal": lambda s: painted(s, (.075, .62, .13), .35),
    "Hurt": lambda s: painted(s, (.80, .040, .025), .35),
    "Glass": lambda s: glow(s, (.35, .70, .85)),
    "IronMain": lambda s: painted(s, (.062, .092, .135), .40, rust=.5),
    "IronDeep": lambda s: painted(s, (.034, .040, .052), .48, rust=.7),
    "IronAccent": lambda s: metal(s, (.70, .40, .16), .30, (.24, .11, .04), (.045, .030, .020)),
    "IronGlow": lambda s: glow(s, (1.0, .30, .035)),
    "EldMain": lambda s: chitin(s, (.085, .026, .115), (.26, .085, .30)),
    "EldDeep": lambda s: chitin(s, (.030, .012, .045), (.105, .040, .150), .26),
    "EldFlesh": lambda s: flesh(s, (.40, .095, .115), (.125, .018, .036)),
    "EldAccent": lambda s: flesh(s, (.30, .075, .19), (.095, .020, .075)),
    "Eye": lambda s: chitin(s, (.62, .55, .30), (.72, .30, .16), .06),
    "EldGlow": lambda s: glow(s, (.30, .90, .045), veins=1.0),
    "DragonMain": lambda s: scaled(s, (.36, .020, .018), (.70, .16, .06)),
    "DragonDeep": lambda s: scaled(s, (.135, .012, .016), (.36, .05, .03)),
    "Belly": lambda s: bone(s, (.66, .42, .20)),
    "DragonAccent": lambda s: metal(s, (.86, .52, .16), .24, (.40, .18, .05), (.07, .030, .015)),
    "DragonGlow": lambda s: glow(s, (1.0, .24, .025)),
    "Lacquer": lambda s: lacquer(s, (.34, .014, .014)),
    "Fire": lambda s: glow(s, (1.0, .20, .02)),
    "JadeSkin": lambda s: scaled(s, (.022, .20, .125), (.20, .55, .34), .24),
    "Jade": lambda s: jade(s, (.018, .235, .135), (.16, .52, .30)),
    "Ivory": lambda s: ivory(s, (.80, .72, .60)),
    "AetherMain": lambda s: metal(s, (.72, .36, .19), .28, (.30, .125, .06), (.10, .34, .27)),
    "AetherDeep": lambda s: metal(s, (.26, .145, .085), .36, (.10, .055, .035), (.05, .16, .13)),
    "AetherAccent": lambda s: painted(s, (.012, .165, .185), .30, (.60, .33, .18)),
    "AetherGlow": lambda s: glow(s, (.045, .62, 1.0)),
    "Visor": lambda s: jade(s, (.012, .060, .085), (.040, .200, .270)),
    "TileTop": lambda s: stone(s, WHITE, 1.0, veins=.35, rough=.42),
    "TileSide": lambda s: stone(s, (.11, .11, .13)),
    "Rock": lambda s: stone(s, (.105, .10, .12)),
    "Slime": lambda s: chitin(s, (.10, .020, .12), (.30, .10, .30), .10, .05),
    "Horse": lambda s: leather(s, (.10, .055, .035)),
    "Core": lambda s: rubber(s, (.05, .05, .06)),
    "Ring": lambda s: glow(s, (.92, .92, .92), 1.0),
}
TEAM = {
    "normal": lambda s: wood(s, WHITE, 1.0, .40),
    "iron": lambda s: painted(s, WHITE, .42, rust=.35, team=1.0),
    "eldritch": lambda s: bone(s, WHITE, 1.0),
    "dragon": lambda s: lacquer(s, WHITE, 1.0),
    "aether": lambda s: painted(s, WHITE, .30, (.60, .33, .18), team=1.0),
}


def recipe(name, theme, woven):
    """A Blender material with one output per picture."""
    key = "%s %s%s" % (name, theme if name == "Team" else "", " cloth" if woven else "")
    old = bpy.data.materials.get(key)
    if old:
        return old
    m = bpy.data.materials.new(key)
    if not m.node_tree:
        m.use_nodes = True
    m.node_tree.nodes.clear()
    s = Mix(m.node_tree)
    if woven and name != "Bone":
        base = {"Team": WHITE, "IronMain": (.055, .070, .10), "IronAccent": (.34, .185, .055), "Red": (.30, .02, .02), "DragonMain": (.30, .018, .016), "Lacquer": (.30, .018, .016), "Jade": (.022, .24, .14), "Paper": (.62, .54, .42), "Horse": (.045, .028, .022), "Fire": (.80, .16, .02), "DragonGlow": (.85, .28, .04), "DragonDeep": (.12, .012, .016), "DragonAccent": (.62, .36, .10),
                "EldMain": (.085, .03, .11), "EldDeep": (.035, .015, .05), "EldAccent": (.24, .06, .15), "AetherAccent": (.015, .13, .15), "AetherMain": (.42, .22, .12)}.get(name, (.12, .10, .10))
        got = cloth(s, base, 1.0 if name == "Team" else 0.0)
    else:
        got = TEAM[theme](s) if name == "Team" else MATS[name](s)
    color, rough, met, high, team, light = got
    emit = s.t.nodes.new("ShaderNodeEmission")
    body = s.t.nodes.new("ShaderNodeBsdfPrincipled")
    bump = s.node("ShaderNodeBump", {"Height": high, "Distance": 1.0, "Strength": 1.0})
    s.link(bump, body.inputs["Normal"])
    for part, value in (("color", color), ("light", light)):
        r = s.t.nodes.new("NodeReroute")
        r.name = part
        s.link(value, r.inputs[0]) if isinstance(value, bpy.types.NodeSocket) else s.link(s.m("ADD", value, 0.0), r.inputs[0])
    for part, three in (("orm", (s.ao, s.sat(rough), s.sat(met))), ("masks", (s.sat(team), s.sat(light), 0.0))):
        c = s.t.nodes.new("ShaderNodeCombineXYZ")
        c.name = part
        for v, i in zip(three, c.inputs):
            s.link(v, i)
    # For pictures made in Blender: the finished surface
    s.link(s.blend(color, s.blend(color, (.80, .72, .56), 1.0, "MULTIPLY"), s.sat(team)), body.inputs["Base Color"])
    s.link(s.sat(rough), body.inputs["Roughness"])
    s.link(s.sat(met), body.inputs["Metallic"])
    s.link(s.shade(color, 1.0), body.inputs["Emission Color"])
    s.link(s.mul(light, .9), body.inputs["Emission Strength"])
    end = s.t.nodes.new("ShaderNodeOutputMaterial")
    emit.name, body.name, end.name = "emit", "body", "end"
    s.t.links.new(body.outputs[0], end.inputs[0])
    return m


def output(mats, what):
    """Lets the materials send out one of their pictures as light, or the finished surface."""
    for m in mats:
        n, l = m.node_tree.nodes, m.node_tree.links
        if what in ("body", "normal"):
            l.new(n["body"].outputs[0], n["end"].inputs[0])
        else:
            l.new(n[what].outputs[0], n["emit"].inputs["Color"])
            l.new(n["emit"].outputs[0], n["end"].inputs[0])


def dress(ob, mats, theme):
    """Gives the points of the sculpt their materials. `cloth` marks woven parts."""
    me = ob.data
    n = len(me.polygons)
    first = np.empty(n, np.int32)
    me.polygons.foreach_get("loop_start", first)
    loops = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", loops)
    mat = np.rint(sculpt.read(me, "fmat")).astype(np.int32)
    slot = mat * 2 + (sculpt.read(me, "woven")[loops[first]] > .5)
    used = sorted(set(slot.tolist()))
    me.materials.clear()
    for u in used:
        me.materials.append(recipe(mats[u // 2], theme, bool(u % 2)))
    me.polygons.foreach_set("material_index", np.searchsorted(used, slot).astype(np.int32))
    return list(me.materials)


def device():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = KIND
    p.get_devices()
    for d in p.devices:
        d.use = d.type == KIND
    sc.cycles.device = "GPU"
    sc.cycles.use_denoising = False


def occlusion(ob, samples=3):
    """How much light reaches every point of the assembled sculpt, standing on a floor."""
    device()
    sc = bpy.context.scene
    me = ob.data
    col = me.color_attributes.get("AO") or me.color_attributes.new("AO", "FLOAT_COLOR", "POINT")
    me.color_attributes.active_color = col
    top = max(ob.dimensions.z, .5)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -.001))
    floor = bpy.context.object
    m = bpy.data.materials.get("ao")
    if not m:
        m = bpy.data.materials.new("ao")
        if not m.node_tree:
            m.use_nodes = True
        m.node_tree.nodes.clear()
        s = Mix(m.node_tree)
        near = s.node("ShaderNodeAmbientOcclusion", {"Distance": .10}, 1, samples=8)
        far = s.node("ShaderNodeAmbientOcclusion", {"Distance": .75}, 1, samples=8)
        e = s.node("ShaderNodeEmission", {"Color": s.mul(s.lerp(.35, 1.0, near), far)})
        s.t.links.new(e, s.t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    kept = [x for x in me.materials]
    me.materials.clear()
    me.materials.append(m)
    others = [o for o in sc.objects if o not in (ob, floor) and not o.hide_render]
    for o in others:  # the reduced model lies on the sculpt and would darken it
        o.hide_render = True
    alone(ob)
    sc.cycles.samples = samples
    sc.render.bake.use_selected_to_active = False
    sc.render.bake.target = "VERTEX_COLORS"
    bpy.ops.object.bake(type="EMIT")
    sc.render.bake.target = "IMAGE_TEXTURES"
    bpy.data.objects.remove(floor)
    for o in others:
        o.hide_render = False
    me.materials.clear()
    for x in kept:
        me.materials.append(x)
    calm = sculpt.Tree("calm")  # few rays, but a neighbour is as good as another ray
    light = calm.node("GeometryNodeBlurAttribute", {"Value": calm.attr("AO", "FLOAT_COLOR"), "Iterations": 3}, data_type="FLOAT_COLOR")
    better = sculpt.run(ob, calm.done(calm.store(calm.start, "AO", light, "FLOAT_COLOR")))
    ob.data = better.data
    bpy.data.objects.remove(better)
    bpy.data.meshes.remove(me)


def alone(*obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[-1]


def unwrap(ob, margin=.004):
    """Flat pieces for the pictures. Hard edges lie only between pieces."""
    alone(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0, area_weight=.4, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=margin, shape_method="AABB")
    bpy.ops.uv.seams_from_islands()
    bpy.ops.object.mode_set(mode="OBJECT")
    me = ob.data
    me.set_sharp_from_angle(angle=math.radians(42))
    seam = np.empty(len(me.edges), bool)
    sharp = np.empty(len(me.edges), bool)
    me.edges.foreach_get("use_seam", seam)
    me.edges.foreach_get("use_edge_sharp", sharp)
    me.edges.foreach_set("use_edge_sharp", seam & sharp)


def explode(obs, step=7.0, back=False):
    """Moves the fused groups far apart (or back), so that none catches rays meant for another."""
    for ob in obs:
        me = ob.data
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        g = np.empty(len(me.vertices), np.float32)
        me.attributes["group"].data.foreach_get("value", g)
        co = co.reshape(-1, 3)
        co[:, 0] += (g % 8) * step * (-1 if back else 1)
        co[:, 1] += (g // 8) * step * (-1 if back else 1)
        me.vertices.foreach_set("co", co.ravel())
        me.update()


def bake(high, low, size, reach=.022):
    """{name: size x size x 4 floats}, the first row at the bottom."""
    device()
    sc = bpy.context.scene
    img = bpy.data.images.new("bake", size, size, alpha=False, float_buffer=True, is_data=True)
    m = bpy.data.materials.new("target")
    if not m.node_tree:
        m.use_nodes = True
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = img
    m.node_tree.nodes.active = t
    low.data.materials.clear()
    low.data.materials.append(m)
    low.data.polygons.foreach_set("material_index", np.zeros(len(low.data.polygons), np.int32))
    high.hide_render = low.hide_render = False
    explode((high, low))
    bpy.context.view_layer.update()
    alone(high, low)
    b = sc.render.bake
    b.use_selected_to_active = True
    b.use_cage = False
    b.cage_extrusion = reach
    b.max_ray_distance = reach * 2.2
    b.margin = max(4, size // 128)
    b.margin_type = "EXTEND"
    b.normal_space = "TANGENT"
    mats = list(high.data.materials)
    out = {}
    for what, samples in (("color", 24), ("orm", 24), ("masks", 8), ("normal", 24)):
        output(mats, what)
        sc.cycles.samples = samples
        bpy.ops.object.bake(type="NORMAL" if what == "normal" else "EMIT")
        px = np.empty(size * size * 4, np.float32)
        img.pixels.foreach_get(px)
        out[what] = px.reshape(size, size, 4)
    output(mats, "body")
    explode((high, low), back=True)
    bpy.data.materials.remove(m)
    bpy.data.images.remove(img)
    return out


# WebP forgets the colour of pixels whose alpha is 0, so a mask of 0 is stored as this.
FLOOR = .1


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - .055)


def save(pics, folder, name, quality=92):
    """Writes the three pictures; returns {picture: path}."""
    os.makedirs(folder, exist_ok=True)
    size = pics["color"].shape[0]
    masks = FLOOR + (1 - FLOOR) * np.clip(pics["masks"], 0, 1)
    ones = {
        "albedo": np.dstack([srgb(pics["color"][..., :3]), masks[..., 0]]),
        "normal": np.dstack([np.clip(pics["normal"][..., :3], 0, 1), np.ones((size, size))]),
        "orm": np.dstack([np.clip(pics["orm"][..., :3], 0, 1), masks[..., 1]]),
    }
    paths = {}
    sc = bpy.context.scene
    for key, px in ones.items():
        img = bpy.data.images.new(name + key, size, size, alpha=True, is_data=True)
        img.alpha_mode = "CHANNEL_PACKED"
        img.pixels.foreach_set(px.astype(np.float32).ravel())
        path = os.path.join(folder, "%s_%s.webp" % (name, key))
        img.filepath_raw = path
        img.file_format = "WEBP"
        img.save(quality=quality)
        bpy.data.images.remove(img)
        paths[key] = path
    return paths
