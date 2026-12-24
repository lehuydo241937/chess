"""Aether-Mech Assemblies: robots that were something else a moment ago. Car doors, wheels,
windscreens and exhausts have become their armour; chest and shoulders still open on hinges."""
from mathutils import Quaternion
import kit
from hero import *

kit.THEME = "aether"
M, A, G, D, S, T, V = "AetherMain", "AetherAccent", "AetherGlow", "Dark", "AetherDeep", "Steel", "Visor"


# --- What moves by itself

def hump(t, a, b, c, d):
    """Rises from a to b, stays, and is down again at d."""
    x = min(max((t - a) / (b - a), 0), max((d - t) / (d - c), 0), 1)
    return x * x * (3 - 2 * x)


def also(k, what, fn):
    """Adds fn(t, x) -> {control: value} to a move."""
    old = k.acts.get(what + " also")

    def both(t, x):
        out = dict(old(t, x)) if old else {}
        for name, v in fn(t, x).items():
            out[name] = tuple(a + b for a, b in zip(out.get(name, (0, 0, 0)), v))
        return out
    k.acts[what + " also"] = both


def launch(k, what, names, start, gap, way, flight=.20):
    """Missiles leave one after the other; new ones slide in at the end."""
    way, length = Vector(way), {"attack": 1.0, "skill": 1.3}[what]

    def fly(t, x):
        out = {}
        for j, n in enumerate(names):
            u = (t - start - j * gap) / flight
            if 0 < u < 1:
                out[n + "@"] = tuple(way * u ** 1.5)
                out[n + "*"] = (-.999 * u ** 4,) * 3
            elif u >= 1:
                out[n + "*"] = (-.999 * (1 - min(max((t - length + .2) / .18, 0), 1)),) * 3
        return out
    also(k, what, fly)


def spin(k, name, axis, turns):
    k.acts.setdefault("spin", []).append((name, axis, turns))


# --- Machine parts

def cutout(w0, w1, z0, z1, c=.02):
    """Outline with cut corners; half width w0 at the bottom and w1 at the top."""
    return [(-w0 + c, z0), (w0 - c, z0), (w0, z0 + c), (w1, z1 - c), (w1 - c, z1), (-w1 + c, z1), (-w1, z1 - c), (-w0, z0 + c)]


def shrunk(pts, f):
    x, z = (sum(p[i] for p in pts) / len(pts) for i in (0, 1))
    return [(x + (p[0] - x) * f, z + (p[1] - z) * f) for p in pts]


def bolt(k, loc, r=.013, turn=(90, 0, 0)):
    k.cyl(r, r * .8, .016, loc, T, turn, 6)


def panel(k, outline, thick, mat="Team", loc=(0, 0, 0), r=(0, 0, 0), line=.76, bolts=0, bevel=.010):
    """Armour sheet that looks along -y, with an engraved line and bolts in the corners."""
    with k.at(loc, *r):
        k.plate(outline, thick, mat, bevel=bevel)
        if line:
            pts = shrunk(outline, line)
            with k.cut():
                k.line([(x, -thick / 2, z) for x, z in pts + pts[:1]], .0085, mat, closed=True, seg=6)
        if bolts:
            for x, z in shrunk(outline, .88)[::max(1, len(outline) // bolts)]:
                bolt(k, (x, -thick / 2 + .004, z), .011)


def flank(k, sx, pts, thick, mat, loc, tilt=0, bevel=.010, line=0, bolts=0):
    """A panel on the side sx, looking outwards. pts are (backwards, up)."""
    panel(k, [(x * sx, z) for x, z in pts], thick, mat, loc, (tilt, 0, sx * 90), line, bolts, bevel)


def piston(k, a, b, r, mat=S):
    """Hydraulic cylinder from a, its bright rod up to b."""
    with k.along(a, b) as ln:
        k.ball(r * 1.15, (0, 0, 0), S)
        k.lathe([(r * .8, 0), (r, .01), (r, ln * .52), (r * 1.18, ln * .53), (r * 1.18, ln * .58), (r * .7, ln * .60)], mat, seg=18)
        k.cyl(r * .52, r * .52, ln * .48, (0, 0, ln * .52), T, seg=14)
        k.ball(r * 1.0, (0, 0, ln), S)


def servo(k, p, r, wide, mat=S, cap=M, axis=(0, 90, 0)):
    """Round joint: a drum with a ringed cap and a hexagon bolt on both ends."""
    with k.at(p, *axis):
        k.lathe([(r * .84, -wide), (r, -wide * .86), (r, wide * .86), (r * .84, wide)], mat, seg=30)
        for s in (1, -1):
            with k.at((0, 0, s * wide), 0 if s > 0 else 180):
                k.lathe([(r * .66, -.01), (r * .66, r * .10), (r * .52, r * .17), (r * .36, r * .10)], cap, seg=26)
                k.cyl(r * .24, r * .22, r * .24, (0, 0, 0), T, seg=6)


def grille(k, loc, w, h, r=(0, 0, 0), n=4, mat=S, glow=G):
    """Slats over a dark opening, light behind them."""
    with k.at(loc, *r):
        with k.cut():
            k.box((w, .08, h), (0, 0, 0), D, bevel=.006)
        if glow:
            k.box((w * .92, .012, h * .92), (0, .034, 0), glow, bevel=0)
        with k.fine():  # a group of their own, or the opening would swallow them
            for i in range(n):
                k.box((w * 1.04, .030, h / n * .46), (0, .006, (i - (n - 1) / 2) * h / n), mat, (30, 0, 0), .004)


def lens(k, loc, r, turn=(90, 0, 0), ring=S, glow=G):
    """Round eye or lamp in a stepped housing; looks along its own z."""
    with k.at(loc, *turn):
        k.lathe([(r * 1.15, -r * .8), (r * 1.42, -r * .5), (r * 1.42, r * .30), (r * 1.16, r * .50), (r * .98, r * .30), (r * .5, r * .30)], ring, seg=28)
        k.lathe([(r * .98, r * .1), (r * .98, r * .34), (r * .62, r * .52), (r * .02, r * .60)], glow, seg=24)


def cable(k, pts, r=.012, mat=D):
    k.tube(pts, r, mat, 10)


@part_of("wheel")
def tyre(k, loc, r, wide, parent, turns=0):
    """Wheel with lugs and a five-spoked rim. It rolls while its robot moves."""
    name = "roll%d" % sum(b.startswith("roll") for b in k.bones)
    k.bone(name, loc, parent)
    spin(k, name, "x", turns)
    with k.on(name), k.kind("wheel", loc, True), k.at(loc, 0, 90, 0):
        k.lathe([(r * .62, -wide * .46), (r * .86, -wide * .5), (r * .97, -wide * .34), (r * .97, wide * .34), (r * .86, wide * .5), (r * .62, wide * .46)], D, seg=36)
        for i in range(14):
            for side in (1, -1):
                a = math.tau * (i + side * .22) / 14
                k.box((r * .12, r * .20, wide * .44), (math.cos(a) * r * .95, math.sin(a) * r * .95, side * wide * .22), D, (0, 0, math.degrees(a)), .006)
        k.lathe([(r * .60, -wide * .36), (r * .60, wide * .36)], S, seg=30)
        for s in (1, -1):
            with k.at((0, 0, s * wide * .36), 0 if s > 0 else 180):
                k.torus(r * .59, r * .070, (0, 0, .004), M)
                for i in range(5):
                    a = math.tau * i / 5
                    k.box((r * .42, r * .13, r * .09), (math.cos(a) * r * .34, math.sin(a) * r * .34, r * .06), T, (0, 0, math.degrees(a)), .005)
                k.lathe([(r * .22, 0), (r * .20, r * .16), (r * .10, r * .22)], M, seg=20)
                k.ball(r * .085, (0, 0, r * .21), G)


@part_of("gear", True)
def jet(k, loc, s=1.0, r=(180, 0, 0), mat=A, fire=True):
    """Thruster; the nozzle points along its own z."""
    with k.at(loc, *r, s):
        k.lathe([(.05, -.22), (.105, -.17), (.125, -.06), (.125, .04), (.090, .10)], mat, seg=28)
        k.lathe([(.070, .08), (.082, .12), (.108, .23), (.112, .26), (.094, .26), (.070, .15), (.04, .14)], S, seg=28)
        for z in (-.10, .02):
            k.torus(.126, .012, (0, 0, z), M)
        for i in range(6):
            a = math.tau * i / 6
            k.box((.018, .034, .12), (math.cos(a) * .125, math.sin(a) * .125, -.04), T, (0, 0, math.degrees(a)), .005)
        if fire:
            k.lathe([(.066, .15), (.074, .22), (.050, .32), (.018, .42), (.002, .47)], G, seg=20)


def missile(k, loc, s=1.0, r=(90, 0, 0), mat="Red"):
    with k.at(loc, *r, s):
        k.lathe([(.040, 0), (.050, .015), (.052, .05), (.052, .21), (.046, .25), (.024, .32), (.004, .36)], mat, seg=20)
        k.torus(.053, .007, (0, 0, .20), "Paper")
        k.cyl(.030, .036, .03, (0, 0, -.022), S, seg=16)
        for i in range(4):
            with k.at(rz=45 + 90 * i):
                k.plate([(.045, 0), (.088, -.015), (.088, .045), (.045, .085)], .012, M, bevel=.003)


def rack(k, loc, nx, nz, name, parent, s=1.0, rx=0, mat="Team"):
    """Box of missiles looking ahead; every missile is a bone. Returns their names."""
    w, h, names = nx * .135 + .07, nz * .135 + .07, []
    with k.at(loc, rx, 0, 0, s):
        with k.kind("gear", join=True), k.on(parent):
            k.box((w, .40, h), (0, .02, 0), mat, bevel=.026)
            k.box((w + .030, .07, h + .030), (0, -.165, 0), M, bevel=.014)
            k.box((w + .024, .05, h + .024), (0, .11, 0), S, bevel=.012)
            k.box((w * .6, .06, h * .6), (0, .235, 0), S, bevel=.014)
            for sx in (1, -1):
                flank(k, sx, cutout(.11, .11, -h * .34, h * .34, .03), .022, A, (sx * w / 2, .0, 0))
            with k.cut():
                for i in range(nx):
                    for j in range(nz):
                        k.cyl(.057, .057, .20, ((i - (nx - 1) / 2) * .135, -.06, (j - (nz - 1) / 2) * .135), D, (90, 0, 0), 22)
        for j in range(nz):
            for i in range(nx):
                x, z = (i - (nx - 1) / 2) * .135, (j - (nz - 1) / 2) * .135
                names.append(k.bone("%s%d" % (name, len(names)), (x, -.15, z), parent))
                with k.on(names[-1]), k.kind("gear", join=True):
                    missile(k, (x, -.02, z), .84)
    return names


@part_of("weapon", True)
def claw(k, p, s, d=(0, -1, 0), n=3, mat=M, front=(0, 0, 1)):
    """Gripper with n jointed fingers that closes along d."""
    with k.along(p, Vector(p) + Vector(d), front), k.at(s=s):
        k.lathe([(.052, -.07), (.085, -.05), (.100, .0), (.092, .045), (.050, .055)], S, seg=26)
        k.torus(.096, .010, (0, 0, .004), mat)
        k.cyl(.040, .034, .02, (0, 0, .050), G, seg=18)
        for i in range(n):
            with k.at(rz=360 * i / n + 90):
                servo(k, (0, -.088, .040), .030, .032, S, T)
                k.tube([(0, -.09, .04), (0, -.155, .125)], [.026, .023], mat, 12)
                servo(k, (0, -.158, .130), .025, .026, S, T)
                k.plate([(-.026, 0), (.026, 0), (.022, .09), (.0, .185), (-.022, .09)], .034, mat, (0, -.160, .130), (-26, 0, 0), .007)
                k.box((.012, .02, .10), (0, -.146, .195), T, (-26, 0, 0), .003)


@part_of("weapon", True)
def saw(k, name, loc, r, parent, turns=2):
    """Circular saw standing upright with its axle along x, under a guard."""
    k.bone(name, loc, parent)
    spin(k, name, "x", turns)
    with k.on(name), k.at(loc, 0, 90, 0):
        pts, n = [], 18
        for i in range(n):  # hooked teeth
            for q, f in ((0, .86), (.62, 1.0), (.80, .98), (.95, .86)):
                a = math.tau * (i + q) / n
                pts.append((math.cos(a) * r * f, math.sin(a) * r * f))
        with k.at(rx=90):
            k.plate(pts, .026, T, bevel=.004)
        for s in (1, -1):
            with k.at(rx=0 if s > 0 else 180):
                k.lathe([(r * .50, .008), (r * .48, .030), (r * .30, .042), (r * .26, .060), (r * .10, .066)], A, seg=30)
                k.ball(r * .10, (0, 0, .066), G, s=(1, 1, .6))
                for i in range(6):
                    a = math.tau * i / 6
                    k.cyl(.010, .008, .016, (math.cos(a) * r * .38, math.sin(a) * r * .38, .034), T, seg=6)
        with k.cut():
            for i in range(6):
                a = math.tau * (i + .5) / 6
                k.cyl(r * .075, r * .075, .1, (math.cos(a) * r * .66, math.sin(a) * r * .66, -.05), D, seg=14)
    with k.on(parent), k.at(loc):  # guard over the upper half
        for x in (-.050, .050):
            k.torus(r * 1.05, .016, (x, 0, 0), M, (0, 90, 0), arc=170, start=95)
        k.drape([[(x, math.sin(a) * r * 1.08, math.cos(a) * r * 1.08) for a in (math.radians(-20 + 160 * q / 12) for q in range(13))] for x in (-.052, .052)], "Team", .020)


@part_of("weapon", True)
def magnet(k, loc, s, r=(0, 0, 0)):
    """Horseshoe magnet, its open end along its own z."""
    with k.at(loc, *r, s):
        pts = [(-.20, 0, .24)] + [(math.cos(a) * .20, 0, math.sin(a) * .20 - .04) for a in (math.radians(180 + 15 * i) for i in range(13))] + [(.20, 0, .24)]
        k.line(pts, .078, "Red", seg=20)
        for sx in (1, -1):
            k.cyl(.084, .084, .13, (sx * .20, 0, .20), T, seg=26, bevel=.010)
            k.torus(.086, .012, (sx * .20, 0, .20), M)
            k.cyl(.058, .050, .025, (sx * .20, 0, .325), G, seg=20)
        for a in (215, 270, 325):  # windings
            c = math.radians(a)
            for q in (-7, 0, 7):
                e = math.radians(a + q)
                k.torus(.083, .012, (math.cos(e) * .20, 0, math.sin(e) * .20 - .04), M, (0, 180 - (a + q), 0))
        servo(k, (0, 0, -.26), .062, .07, S, M)


@part_of("gear", True)
def coil(k, p, h, r, n=4, turn=(0, 0, 0)):
    """Tesla coil standing on p."""
    with k.at(p, *turn):
        k.lathe([(r * .95, -.01), (r, .01), (r * .9, h * .08), (r * .5, h * .12), (r * .42, h * .85)], S, seg=26)
        for i in range(n):
            k.torus(r * (.80 - .10 * i), r * .17, (0, 0, h * (.20 + .60 * i / max(1, n - 1))), M)
        for i in range(3):
            a = math.tau * i / 3
            cable(k, [(math.cos(a) * r * .85, math.sin(a) * r * .85, h * .05), (math.cos(a) * r * .9, math.sin(a) * r * .9, h * .4), (math.cos(a) * r * .4, math.sin(a) * r * .4, h * .8)], r * .07)
        k.torus(r * .52, r * .16, (0, 0, h * .92), T)
        k.ball(r * .60, (0, 0, h + r * .35), G)


def lightning(k, name, a, b, parent, wide=.09, r=.013, seed=1):
    """A bolt between two points that comes and goes."""
    dice = random.Random(seed)
    a, b = Vector(a), Vector(b)
    k.bone(name, (a + b) / 2, parent)
    n = 8
    with k.on(name), k.kind("gear", join=True):
        pts = [a.lerp(b, i / n) + (Vector((dice.uniform(-1, 1), dice.uniform(-1, 1), dice.uniform(-1, 1))) * wide if 0 < i < n else Vector()) for i in range(n + 1)]
        k.line(pts, r, G, seg=8)
        for i in (2, 5):  # branches
            c = pts[i] + Vector((dice.uniform(-1, 1), dice.uniform(-1, 0), dice.uniform(-1, 1))) * wide * 1.3
            k.line([pts[i], c, c + Vector((dice.uniform(-1, 1), dice.uniform(-1, 0), dice.uniform(-1, 1))) * wide], r * .7, G, seg=8)
    also(k, "idle", lambda t, x: {name + "*": (0 if math.sin(math.tau * (x * 4 + seed * .37)) + .6 * math.sin(math.tau * (x * 11 + seed * .2)) > .55 else -.999,) * 3})
    for what, on, off in (("attack", .26, .66), ("skill", .34, 1.08)):
        also(k, what, lambda t, x, on=on, off=off: {name + "*": ((.20 + .25 * math.sin(t * 90 + seed)) if on < t < off else -.999 if t < on - .1 or t > off else -.5,) * 3, name: (0, 0, 40 * math.sin(t * 47 + seed) if on < t < off else 0)})


@part_of("weapon", True)
def slab(k, p, w, h, r=(0, 0, 0), chevron=True):
    """Shield made of a tailgate: frame, two doors, cross bars and a turning lock."""
    with k.at(p, *r):
        c = min(w, h) * .22
        k.plate(cutout(w, w, -h, h, c), .060, M, bevel=.016)
        for sx in (1, -1):
            for sz in (1, -1):
                x0, x1, z0, z1 = sx * w * .05, sx * w * .86, sz * h * .05, sz * h * .88
                pts = [(x0, z0), (x1, z0), (x1, z1 - sz * c * .8), (x1 - sx * c * .8, z1), (x0, z1)]
                panel(k, pts, .050, "Team", (0, -.038, 0), line=.74, bevel=.012)
        for z in (-.52, .52):
            k.box((w * 1.96, .055, h * .085), (0, -.055, z * h), A, bevel=.010)
            for x in (-.86, -.3, .3, .86):
                bolt(k, (x * w, -.080, z * h), .015)
        k.gear(w * .42, .070, (0, -.050, 0), S, teeth=12)
        k.lathe([(w * .30, 0), (w * .31, .018), (w * .25, .034), (w * .19, .020)], M, (0, -.080, 0), (90, 0, 0), 32)
        k.lathe([(w * .20, 0), (w * .19, .024), (w * .06, .034)], G, (0, -.080, 0), (90, 0, 0), 28)
        if chevron:
            for sx in (1, -1):
                for q in (.66, .72, .78):
                    k.box((w * .44, .020, h * .026), (sx * w * .44, -.066, h * q), T, (24, 0, 0), .003)
        for sx in (1, -1):  # rams behind it
            piston(k, (sx * w * .5, .05, -h * .6), (sx * w * .5, .05, h * .5), .026)
        k.box((w * .5, .07, .10), (0, .060, 0), S, bevel=.018)


@part_of("weapon", True)
def hexplate(k, p, r, face, mat="Team"):
    """Six-sided shield panel looking along `face`."""
    with k.facing(p, face):
        pts = [(math.cos(math.tau * i / 6) * r, math.sin(math.tau * i / 6) * r) for i in range(6)]
        k.plate(pts, .040, M, bevel=.010)
        panel(k, shrunk(pts, .80), .050, mat, (0, -.014, 0), line=.62, bevel=.008)
        k.cyl(r * .24, r * .20, .022, (0, -.036, 0), G, (90, 0, 0), 6)
        for i in range(6):
            a = math.tau * i / 6
            bolt(k, (math.cos(a) * r * .88, -.020, math.sin(a) * r * .88), .010)


@part_of("weapon", True)
def rail(k, p, ln, s=1.0, rx=0, rz=0):
    """Rail gun pointing ahead: two bright rails, light between them, coils around them."""
    with k.at(p, rx, 0, rz, s):
        k.box((.028, .07, .12), (0, .03, -.05), D, (-14, 0, 0), .010)
        k.box((.090, .36, .125), (0, -.03, .060), "Team", bevel=.020, taper=(.80, .92))
        k.box((.104, .16, .070), (0, -.06, .042), S, bevel=.014)
        k.plate([(-.07, 0), (.04, 0), (.05, .10), (-.02, .13), (-.07, .08)], .060, M, (0, .235, -.02), (0, 0, 90), .012)
        for q in (1, -1):
            k.box((.050, ln, .030), (0, -.18 - ln / 2, .062 + q * .038), T, bevel=.008)
        k.box((.022, ln * .96, .030), (0, -.18 - ln / 2, .062), G, bevel=.004)
        n = max(3, round(ln / .13))
        for i in range(n):
            y = -.24 - i * (ln - .10) / (n - 1)
            k.box((.086 - .004 * i, .040, .150 - .005 * i), (0, y, .062), A if i % 2 else M, bevel=.012)
        k.cyl(.026, .026, .17, (0, .07, .155), S, (90, 0, 0), 18, .004)
        lens(k, (0, -.105, .155), .020)
        k.box((.020, .07, .05), (0, -.01, .130), S, bevel=.005)
        cable(k, [(.045, .10, .07), (.085, .04, .02), (.085, -.12, -.01), (.045, -.20, .04)], .011)


@part_of("weapon", True)
def blade(k, p, ln, rx=0, ry=0, rz=0, s=1.0):
    """Energy sword folded out of a forearm; its edge glows."""
    with k.at(p, rx, ry, rz, s):
        servo(k, (0, 0, .0), .052, .050, S, M)
        k.box((.075, .115, .13), (0, 0, .075), "Team", bevel=.022, taper=(.8, .9))
        k.box((.088, .13, .030), (0, 0, .135), M, bevel=.010)
        out = [(-.050, .12), (.048, .12), (.070, ln * .30), (.062, ln * .74), (-.012, ln), (-.050, ln * .66)]
        k.plate(out, .030, T, (0, 0, 0), (0, 0, 90), .009)
        k.plate([(-.034, .13), (.018, .13), (.026, ln * .52), (-.030, ln * .52)], .046, M, (0, 0, 0), (0, 0, 90), .008)
        k.plate([(.052, .15), (.074, ln * .30), (.066, ln * .74), (-.008, ln), (.044, ln * .73), (.050, ln * .30)], .040, G, (0, 0, 0), (0, 0, 90), .004)
        with k.cut():
            for i in range(3):
                k.box((.1, .030, .010), (0, -.004, ln * (.20 + .10 * i)), D, (24, 0, 0), 0)


# --- The robot

@part_of("head", True)
def helm(k, base, role):
    """Built at the origin of the head, about .33 high."""
    k.box((.19, .20, .21), (0, .015, .14), D, bevel=.04)
    k.box((.262, .290, .150), (0, .020, .242), "Team", bevel=.040, taper=(.72, .78))
    k.box((.282, .262, .046), (0, .034, .172), S, bevel=.013)
    k.box((.060, .30, .034), (0, .020, .312), M, bevel=.011)
    k.plate([(-.030, -.03), (.030, -.03), (.046, .08), (0, .165), (-.046, .08)], .046, M, (0, -.142, .205), (-18, 0, 0), .010)
    k.cyl(.017, .013, .016, (0, -.160, .235), G, (72, 0, 0), 14)
    with k.cut():
        for sx in (1, -1):
            k.line([(sx * .075, -.16, .20), (sx * .062, -.08, .325), (sx * .060, .14, .325)], .0085, "Team", seg=6)
    for sx in (1, -1):
        flank(k, sx, [(-.115, -.075), (-.02, -.105), (.070, -.060), (.085, .06), (-.075, .085)], .042, A, (sx * .128, .005, .125), 4, line=.66)
        with k.at((sx * .148, .035, .170), 0, 90 * sx, 0):
            k.lathe([(.056, -.01), (.060, .010), (.056, .030), (.040, .042), (.034, .030)], S, seg=28)
            k.ball(.026, (0, 0, .032), G, s=(1, 1, .5))
        flank(k, sx, [(-.016, 0), (.030, -.01), (.052, .12), (.050, .24), (.030, .205)], .018, M, (sx * .178, .040, .165), -6, .005)
    with k.fine():
        if role == "supporter":  # two round friendly lenses over a small grille
            k.box((.170, .08, .160), (0, -.085, .100), T, bevel=.026, taper=(1.12, 1))
            for sx in (1, -1):
                lens(k, (sx * .050, -.128, .142), .032)
            with k.cut():
                for i in range(3):
                    k.box((.066, .06, .008), (0, -.125, .048 + i * .017), D, bevel=0)
        elif role == "archer":  # one great eye and two small ones
            k.box((.180, .08, .155), (0, -.085, .100), S, bevel=.024, taper=(1.10, 1))
            lens(k, (.040, -.130, .135), .046, ring=M)
            lens(k, (-.052, -.128, .160), .020, ring=T)
            lens(k, (-.050, -.126, .100), .024, ring=T)
            k.box((.09, .03, .012), (0, -.122, .040), T, bevel=.004)
        elif role == "fighter":  # a mask with a scowl
            k.box((.155, .08, .150), (0, -.090, .095), T, bevel=.018, taper=(1.14, 1))
            k.plate([(-.052, -.055), (.052, -.055), (.064, .02), (.022, .045), (-.022, .045), (-.064, .02)], .034, M, (0, -.136, .070), (4, 0, 0), .008)
            k.box((.024, .05, .070), (0, -.128, .145), T, (-10, 0, 0), .006)
            with k.cut():
                for sx in (1, -1):
                    k.box((.074, .06, .026), (sx * .048, -.138, .148), D, (0, sx * -22, 0), .004)
                for i in range(5):
                    k.box((.008, .05, .046), ((i - 2) * .020, -.158, .058), D, bevel=0)
            for sx in (1, -1):
                k.box((.068, .02, .021), (sx * .048, -.118, .148), G, (0, sx * -22, 0), .003)
                k.box((.086, .04, .018), (sx * .048, -.126, .172), S, (0, sx * -22, 0), .005)
        else:  # a slit in a bucket
            k.box((.200, .09, .175), (0, -.085, .105), M, bevel=.022, taper=(1.05, 1))
            k.box((.130, .06, .070), (0, -.128, .050), S, bevel=.016, taper=(1.2, 1))
            with k.cut():
                k.box((.170, .07, .026), (0, -.130, .140), D, bevel=.004)
                for i in range(3):
                    k.box((.09, .04, .008), (0, -.160, .034 + i * .016), D, bevel=0)
            k.box((.162, .02, .020), (0, -.106, .140), G, bevel=.003)
            for sx in (1, -1):
                bolt(k, (sx * .080, -.128, .175), .010)
                bolt(k, (sx * .078, -.126, .090), .010)
    with k.at((0, .020, .326)):
        crest(k, base, "Team", .92, M)


@part_of("torso")
def torso(k, b, legged=True):
    """Hips, a waist of rings, and a chest whose two windscreens open over the core."""
    w, h = b.w, b.h
    with b.on_hips():
        with k.kind("body", join=True):
            k.box((.27 * w, .20 * w, .12 * h), (0, .0, .005 * h), S, bevel=.028, taper=(1.12, 1.05))
            k.cyl(.105 * w, .095 * w, .05 * h, (0, .0, .055 * h), D, seg=26)
        with k.kind("legs", join=True):
            panel(k, [(-.080 * w, .055 * h), (-.084 * w, .0), (-.040 * w, -.115 * h), (.040 * w, -.115 * h), (.084 * w, .0), (.080 * w, .055 * h)], .050, "Team", (0, -.125 * w, 0), (5, 0, 0), .70)
            k.box((.115 * w, .05, .050 * h), (0, -.142 * w, .042 * h), M, bevel=.012)
            k.cyl(.024 * w, .020 * w, .014, (0, -.142 * w - .024, .042 * h), G, (90, 0, 0), 6)
            if legged:
                for sx in (1, -1):
                    flank(k, sx, [(-.10 * w, .05 * h), (-.115 * w, -.04 * h), (-.05 * w, -.10 * h), (.07 * w, -.09 * h), (.10 * w, .05 * h)], .036, A, (sx * .232 * w, .0, -.005), 10, line=.66)
    with k.on("chest"):
        with k.kind("body", join=True), k.at(b.waist, rx=b.lean):
            k.cyl(.080 * w, .080 * w, .20 * h, (0, .0, -.05 * h), D, seg=20)
            for i in range(3):
                z = (-.010 + i * .044) * h
                k.box(((.205 + .012 * i) * w, .165 * w, .034 * h), (0, -.004, z), M if i % 2 else S, bevel=.011)
                k.box((.085 * w, .03, .022 * h), (0, -.088 * w, z), T, bevel=.006)
            for sx in (1, -1):
                piston(k, (sx * .120 * w, .02 * w, -.035 * h), (sx * .150 * w, .0, .145 * h), .019 * w)
    with b.on_chest():
        with k.kind("torso", join=True):  # the block everything hangs on
            k.box((.36 * w, .25 * w, .29 * h), (0, .015, .025 * h), S, bevel=.035, taper=(1.10, 1.0))
            k.box((.20 * w, .06, .10 * h), (0, -.125 * w, -.105 * h), M, bevel=.014, taper=(1.25, 1))
            grille(k, (0, -.148 * w, -.095 * h), .15 * w, .060 * h, (6, 0, 0), 3, T)
            k.lathe([(.090 * w, -.02), (.095 * w, .012), (.078 * w, .026), (.062 * w, .014)], M, (0, -.128 * w, .040 * h), (90, 0, 0), 32)
            for i in range(6):
                a = math.tau * i / 6
                k.box((.020, .016, .030), (math.cos(a) * .078 * w, -.128 * w - .024, .040 * h + math.sin(a) * .078 * w), T, (0, -math.degrees(a), 0), .004)
            for sx in (1, -1):  # shoulder axles and collar
                k.cyl(.060 * w, .060 * w, .13 * w, (sx * .17 * w, .0, .125 * h), D, (0, 90 * sx, 0), 24)
                k.torus(.064 * w, .012, (sx * .225 * w, 0, .125 * h), M, (0, 90, 0))
                k.box((.085 * w, .19 * w, .10 * h), (sx * .128 * w, .005, .195 * h), A, (0, sx * 14, 0), .020, (.70, .80))
        with k.kind("sac"):
            k.ball(.060 * w, (0, -.142 * w, .040 * h), G, s=(1, .6, 1))
        for i, sx in SIDES:  # the windscreens
            k.bone("plate%d" % i, (sx * .262 * w, -.090 * w, .03 * h), "chest")
            with k.on("plate%d" % i), k.kind("torso", join=True), k.at((0, -.172 * w, .035 * h), -7, 0, sx * 7):
                out = [(sx * x * w, z * w) for x, z in ((.010, -.100), (.150, -.112), (.232, -.080), (.270, .040), (.244, .140), (.010, .140))]
                k.plate(out, .105 * w, "Team", (0, .025 * w, 0), bevel=.011)
                glass = [(sx * x * w, z * w) for x, z in ((.026, .004), (.212, -.008), (.240, .044), (.222, .116), (.026, .116))]
                with k.cut():
                    k.plate(glass, .040, D, (0, -.030 * w, 0))
                k.plate(shrunk(glass, .96), .020, V, (0, -.016 * w, 0), bevel=.005)
                k.line([(x, -.030 * w, z) for x, z in glass + glass[:1]], .0065, M, closed=True)
                k.line([(sx * .060 * w, -.026 * w, .008 * w), (sx * .165 * w, -.026 * w, .092 * w)], .0045, T)  # wiper
                k.box((.120 * w, .020, .010), (sx * .090 * w, -.028 * w, -.036 * w), M, bevel=.003)
                k.box((.120 * w, .020, .010), (sx * .090 * w, -.028 * w, -.060 * w), M, bevel=.003)
                lens(k, (sx * .195 * w, -.028 * w, -.054 * w), .022 * w, (90, 0, 0), M)
        with k.kind("gear", join=True):  # the back: a radiator between folded doors
            k.box((.24 * w, .10 * w, .27 * h), (0, .155 * w, .02 * h), S, bevel=.026, taper=(.92, .85))
            grille(k, (0, .208 * w, .02 * h), .15 * w, .16 * h, (0, 0, 180), 5, M)
    with k.on("head"), k.kind("body", join=True), k.at(b.neck, rx=b.lean * .5):
        k.cyl(.058 * w, .058 * w, .17, (0, .010, -.09), D, seg=22)
        for i in range(3):
            k.torus(.066 * w, .014, (0, .010, -.040 + i * .032), S)
        for sx in (1, -1):
            piston(k, (sx * .075 * w, -.040, -.075), (sx * .060 * w, -.045, .055), .013)


@part_of("shoulder")
def shoulders(k, b, role, s=1.0, wheels=False):
    """Angular shoulder guards on a hinge of their own."""
    w = b.w * s
    for i, sx in SIDES:
        p = b.sh[i]
        k.bone("pad%d" % i, p, "arm%d" % i if "arm%d" % i in k.bones else "chest")
        at = Vector((p.x + sx * .070 * w, p.y, p.z + .010))
        with k.on("pad%d" % i), k.at(at, 0, sx * 7, b.twist):
            with k.kind("shoulder", join=True):
                k.box((.250 * w, .300 * w, .150 * w), (0, 0, .055 * w), "Team", bevel=.028, taper=(.70, .78))
                k.box((.272 * w, .322 * w, .034 * w), (0, 0, -.016 * w), M, bevel=.010)
                k.box((.215 * w, .265 * w, .050 * w), (0, 0, -.040 * w), S, bevel=.012)
                k.box((.120 * w, .150 * w, .024), (sx * -.004, 0, .134 * w), A, bevel=.008)
                with k.cut():
                    k.line([(sx * .045 * w, y * .160 * w, z) for y, z in ((-1, .0), (-.80, .137 * w), (.80, .137 * w), (1, .0))], .0085, "Team", seg=6)
                for y in (-.115, .115):
                    bolt(k, (sx * .118 * w, y * w, .012 * w), .012, (0, 78 * sx, 0))
                if role == "fighter":  # fins
                    for q in range(2):
                        flank(k, sx, [(-.07 * w, 0), (.09 * w, 0), (.22 * w, .20 * w), (.14 * w, .21 * w)], .024, (A, M)[q], (sx * (.030 - .075 * q) * w, .02, .10 * w), 8, .006)
                elif role == "supporter":  # a beacon
                    k.lathe([(.036, 0), (.040, .012), (.032, .020)], S, (0, 0, .140 * w), seg=22)
                    k.lathe([(.027, .01), (.027, .040), (.016, .056), (.002, .060)], G, (0, 0, .140 * w), seg=20)
            if role == "tanker":  # a second layer
                with k.kind("shoulder", join=True):
                    panel(k, cutout(.150 * w, .125 * w, -.17 * w, .13 * w, .035), .045, "Team", (sx * .150 * w, 0, -.035 * w), (-14, 0, sx * 90), .72, 4)
                    k.box((.05, .20 * w, .05), (sx * .135 * w, 0, -.10 * w), M, bevel=.012)
        if wheels:
            tyre(k, at + Vector((sx * .165 * w, .015, -.004)), .118 * w, .085 * w, "pad%d" % i)
        elif role != "tanker":
            with k.on("pad%d" % i), k.kind("shoulder", join=True):
                lens(k, at + Vector((sx * .128 * w, 0, .022 * w)), .030 * w, (0, 84 * sx, 0), S)


def legs(k, b, heavy=1.0, wheels=True):
    """Robot legs: rod, hinge, a shin that widens to the ground, two toes and a heel."""
    w = b.w
    for (i, sx), (hip, knee, ankle) in zip(SIDES, leg_joints(k, b)):
        v = w * heavy
        with k.on("leg%d" % i), k.kind("legs", join=True):
            servo(k, hip, .078 * w, .070 * w, S, M)
            with k.along(hip, knee) as ln:
                k.cyl(.052 * v, .046 * v, ln, (0, 0, 0), D, seg=20)
                k.box((.130 * v, .140 * v, .58 * ln), (0, 0, .52 * ln), M, bevel=.022, taper=(.86, .84))
                panel(k, cutout(.060 * v, .048 * v, -.27 * ln, .27 * ln, .018), .036, "Team", (0, -.074 * v, .50 * ln), (0, 0, 0), .70)
                piston(k, (sx * -.055 * v, .070 * v, .16 * ln), (sx * -.050 * v, .072 * v, .92 * ln), .018 * v)
        with k.on("shin%d" % i), k.kind("legs", knee, True):
            servo(k, knee, .072 * v, .078 * v, S, M)
            with k.along(knee, ankle) as ln:
                k.cyl(.050 * v, .055 * v, ln, (0, 0, 0), D, seg=20)
                panel(k, [(-.052 * v, -.030 * v), (0, -.075 * v), (.052 * v, -.030 * v), (.062 * v, .045 * v), (0, .085 * v), (-.062 * v, .045 * v)], .044, A, (0, -.088 * v, -.005), (-4, 0, 0), .60)
                k.box((.160 * v, .175 * v, .70 * ln), (0, .008 * v, .60 * ln), "Team", bevel=.028, taper=(1.22, 1.20))
                k.box((.068 * v, .04, .52 * ln), (0, -.094 * v, .60 * ln), S, (-3, 0, 0), .012, (1.15, 1))
                k.box((.018 * v, .02, .34 * ln), (0, -.112 * v, .60 * ln), G, (-3, 0, 0), .004)
                k.box((.205 * v, .222 * v, .055 * ln + .02), (0, .008 * v, .93 * ln), M, bevel=.012)
                for q in (.42, .56):
                    k.box((.176 * v, .188 * v, .018), (0, .008 * v, q * ln), S, bevel=.005)
                for s in (1, -1):
                    bolt(k, (s * .072 * v, -.092 * v, .84 * ln), .012)
                k.lathe([(.036 * v, 0), (.046 * v, .03), (.050 * v, .07), (.036 * v, .068), (.030 * v, .03)], S, (0, .105 * v, .62 * ln), (-28, 0, 0), 22)
                k.cyl(.034 * v, .034 * v, .012, (0, .122 * v, .62 * ln + .034), G, (-28, 0, 0), 18)
        if wheels:
            m = knee.lerp(ankle, .55)
            tyre(k, m + Vector((sx * .135 * v, .040 * v, .0)), .088 * v, .062 * v, "shin%d" % i)
        with k.on("foot%d" % i), k.kind("legs", ankle, True), k.at(b.feet[i], rz=-sx * 7, s=v):
            servo(k, (0, .035, .110), .046, .062, S, T)
            k.box((.165, .30, .034), (0, -.030, .018), D, bevel=.010)
            k.box((.150, .17, .090), (0, -.015, .072), "Team", bevel=.024, taper=(.78, .62))
            for s in (1, -1):  # toes
                k.plate([(-.115, 0), (.055, 0), (.060, .060), (-.045, .062), (-.115, .030)], .066, M, (s * .042, -.120, .022), (0, 0, 90), .012)
                k.box((.040, .04, .012), (s * .042, -.150, .070), T, (-18, 0, 0), .003)
            k.plate([(-.04, 0), (.075, 0), (.050, .070), (-.03, .085)], .085, S, (0, .110, .020), (0, 0, 90), .012)


def arm(k, b, i, hand, hint=None, rod=None, heavy=1.0, open_=False, fingers=True):
    """Robot arm with a gauntlet that widens to the wrist. Returns the elbow."""
    s, e, hand = arm_joints(k, b, i, hand, hint)
    w = b.w * heavy
    with k.on("arm%d" % i), k.kind("arm", s, True):
        k.ball(.074 * w, s, D)
        with k.along(s, e) as ln:
            k.cyl(.040 * w, .038 * w, ln, (0, 0, 0), D, seg=18)
            k.box((.108 * w, .116 * w, .46 * ln), (0, 0, .60 * ln), M, bevel=.020, taper=(.90, .90))
            k.box((.122 * w, .130 * w, .050), (0, 0, .50 * ln), S, bevel=.010)
    out = e - (Vector(s) + hand) / 2
    out = out if out.length > .01 else Vector((0, 1, 0))
    with k.on("fore%d" % i), k.kind("arm", e, True), k.along(e, hand, out) as ln:
        servo(k, (0, 0, 0), .058 * w, .066 * w, S, M)
        k.cyl(.042 * w, .040 * w, ln * .96, (0, 0, 0), D, seg=18)
        k.box((.125 * w, .135 * w, .62 * ln), (0, 0, .50 * ln), "Team", bevel=.022, taper=(1.16, 1.16))
        k.box((.156 * w, .168 * w, .040), (0, 0, .80 * ln), M, bevel=.010)
        panel(k, cutout(.040 * w, .050 * w, -.22 * ln, .25 * ln, .016), .032, A, (0, -.078 * w, .50 * ln), (5, 0, 0), .66, 2)
        for q in (1, -1):
            with k.cut():
                for j in range(3):
                    k.box((.04, .062 * w, .010), (q * .072 * w, .012 * w, (.36 + .10 * j) * ln), D, bevel=0)
        k.lathe([(.050 * w, .82 * ln), (.058 * w, .85 * ln), (.046 * w, .91 * ln)], S, seg=24)
    if fingers:
        with k.on("hand%d" % i), k.kind("arm", e, True), k.fine():
            fist(k, hand, e, S, rod, 1.16 * w, open_=open_)
    return e


def turbine(k, b):
    """What the savants stand on: a cone over a ducted fan that never touches the ground."""
    z, w, y = b.z, b.w, b.hip.y
    k.bone("gown", b.hip, "hips")
    k.acts["body"] = "gown"
    top = b.hip.z
    with k.on("gown"), k.at((0, y, 0)):
        with k.kind("legs", join=True):
            k.lathe([(.12 * w, top + .02), (.150 * w, top - .02), (.150 * w, top - .06), (.185 * w, top - .14), (.27 * w, z + .44), (.29 * w, z + .40), (.24 * w, z + .35), (.10 * w, z + .34)], S, seg=44)
            for q in (.06, .12):
                k.torus((.150 + (q - .06) * .55) * w, .014, (0, 0, top - q), M)
        for i in range(6):  # petals over the cone
            a = 60 * i + 30
            with k.kind("legs", join=True), k.at(rz=a):
                rows = [[(r * w * math.cos(u), r * w * math.sin(u), zz) for u in (-.44, -.22, 0, .22, .44)] for r, zz in ((.175, top - .06), (.225, top - .20), (.330, z + .40), (.345, z + .355))]
                k.drape([list(reversed(r)) for r in rows], "Team" if i % 2 else A, .030)
                k.line([(p[0] * 1.02, p[1] * 1.02, p[2]) for p in rows[-1]], .015, M)
                bolt(k, (.215 * w, 0, top - .13), .013, (0, 66, 0))
        with k.kind("legs", join=True):  # the duct
            k.lathe([(.36 * w, z + .150), (.455 * w, z + .150), (.490 * w, z + .185), (.495 * w, z + .285), (.455 * w, z + .335), (.36 * w, z + .335)], "Team", seg=64)
            k.torus(.492 * w, .016, (0, 0, z + .236), M)
            k.torus(.440 * w, .015, (0, 0, z + .338), M)
            for i in range(12):
                a = math.tau * (i + .5) / 12
                k.box((.024, .075 * w, .050), (math.cos(a) * .494 * w, math.sin(a) * .494 * w, z + .236), S, (0, 0, math.degrees(a)), .008)
            with k.cut():
                k.cyl(.400 * w, .400 * w, .30, (0, 0, z + .10), D, seg=56)
        with k.kind("legs", join=True):
            k.torus(.425 * w, .016, (0, 0, z + .148), G)
        with k.kind("legs", join=True):  # struts
            for i in range(3):
                with k.at(rz=120 * i + 90):
                    k.box((.24 * w, .036, .055), (.31 * w, 0, z + .315), M, bevel=.010)
        k.bone("fan", (0, 0, z + .235), "gown")
        spin(k, "fan", "z", 3)
        with k.on("fan"), k.kind("legs", join=True), k.at((0, 0, z + .235)):
            k.lathe([(.05, -.045), (.085 * w, -.02), (.090 * w, .05), (.05, .075)], M, seg=28)
            for i in range(9):
                with k.at(rz=40 * i):
                    k.box((.31 * w, .085 * w, .012), (.225 * w, 0, 0), T, (32, 0, 0), .004)
        with k.on("gown"), k.kind("legs", join=True):
            k.lathe([(.075 * w, z + .17), (.095 * w, z + .13), (.060 * w, z + .06), (.012, z + .015)], G, seg=26)
    also(k, "idle", lambda t, x: {"whole@": (0, 0, .018 * math.sin(math.tau * x * 2))})


def bell(k, b):
    """The queens' gown: three rings of blades that turn against each other."""
    z, w, y = b.z, b.w, b.hip.y
    top, tall = b.hip.z + .04 * b.h, b.hip.z + .04 * b.h - b.z
    k.bone("gown", b.hip, "hips")
    k.acts["body"] = "gown"
    with k.on("gown"), k.at((0, y, 0), s=(1, .95, 1)):
        with k.kind("legs", join=True):
            k.lathe([(.44 * w, z + .035), (.46 * w, z + .06), (.43 * w, z + .10), (.36 * w, z + .30 * b.h), (.26 * w, z + .44 * b.h), (.15 * w, top)], S, seg=48)
            k.torus(.455 * w, .022, (0, 0, z + .062), M)
            for i in range(24):
                a = math.tau * i / 24
                k.line([(math.cos(a) * r * w, math.sin(a) * r * w, z + q) for r, q in ((.436, .10), (.366, .30 * b.h), (.266, .44 * b.h))], .008, T, seg=6)
        with k.kind("legs", join=True):
            k.lathe([(.36 * w, z + .040), (.40 * w, z + .030), (.30 * w, z + .008), (.1, z + .004)], G, seg=40)
    for q, (z0, z1, r0, r1, one, two) in enumerate(((.045, .44, .580, .425, "Team", A), (.36, .74, .490, .310, A, "Team"), (.66, 1.02, .385, .180, "Team", A))):
        k.bone("tier%d" % q, (0, y, z + z0 * tall), "gown")
        skirt(k, z + z0 * tall, z + z1 * tall, r0 * w, r1 * w, 8, one, two, .90, 0, .036, -.012, y, M, "tier%d" % q)
        with k.on("tier%d" % q), k.kind("legs", join=True):
            for i in range(8):  # a light in every gap
                a = math.tau * i / 8 - math.pi / 2
                r = r0 * w * .985
                k.box((.020, .022, .070), (math.cos(a) * r, y + math.sin(a) * r * .94, z + z0 * tall + .055), G, (0, 0, math.degrees(a)), .005)
    also(k, "idle", lambda t, x: {"tier%d" % q: (0, 0, (3 - q) * (1, -1, 1)[q] * 2.2 * math.sin(math.tau * x)) for q in range(3)})
    also(k, "skill", lambda t, x: {n: v for q in range(3) for n, v in (("tier%d" % q, (0, 0, (90, -90, 90)[q] * hump(t, .12, .45, .85, 1.25))), ("tier%d@" % q, (0, 0, .03 * (q + 1) * hump(t, .12, .40, .9, 1.2))))})


def stacks(k, b, s=1.0):
    """Two exhaust pipes behind the shoulders of a king."""
    w = b.w
    with b.on_chest():
        for sx in (1, -1):
            with k.kind("gear", join=True):
                k.tube([(sx * .15 * w, .20 * w, -.06), (sx * .205 * w, .235 * w, .06), (sx * .215 * w, .24 * w, .20), (sx * .220 * w, .25 * w, .30 + .30 * s)], [.040, .044, .042, .042], T, 20)
                k.lathe([(.046, 0), (.054, .01), (.054, .17 * s), (.046, .18 * s)], S, (sx * .216 * w, .245 * w, .20 * s + .04), (-2, 0, 0), 24)
                for q in range(4):
                    k.torus(.055, .007, (sx * .216 * w, .245 * w, .20 * s + .07 + q * .032 * s), M)
                with k.cut():
                    k.cyl(.031, .031, .2, (sx * .220 * w, .25 * w, .24 + .30 * s), D, seg=20)
                k.torus(.044, .009, (sx * .220 * w, .25 * w, .30 + .30 * s), M)


def flourish(k, much=1.0):
    """Chest and shoulders open when the robot uses its skill, and give a little in a blow."""
    def opened(q):
        out = {}
        for i, sx in SIDES:
            out["plate%d" % i] = (0, 0, sx * 62 * q)
            out["pad%d@" % i] = (sx * .045 * q, 0, .055 * q)
            out["pad%d" % i] = (0, sx * -15 * q, 0)
        return out
    also(k, "skill", lambda t, x: opened(much * hump(t, .16, .42, .92, 1.22)))
    also(k, "attack", lambda t, x: opened(.22 * hump(t, .06, .22, .34, .80)))


def deck(k, z, rad):
    """Hexagonal plates, a cable and scrap on the ground."""
    with k.kind("base", join=True):
        size = rad * .145
        for i in range(-4, 5):
            for j in range(-4, 5):
                x, y = (i + (j % 2) * .5) * size * 1.80, j * size * 1.56
                if math.hypot(x, y) < rad * .70:
                    k.cyl(size * .92, size * .86, .014, (x, y, z - .004), M if (i * 2 + j) % 5 == 0 else S, (0, 0, 30), 6)
        cable(k, [(rad * .70, -rad * .20, z + .008), (rad * .52, -rad * .46, z + .012), (rad * .30, -rad * .50, z + .010), (rad * .10, -rad * .70, z + .008)], .012)
    scrap(k, [(rad * .58, rad * .34, z), (-rad * .62, -rad * .28, z), (-rad * .44, rad * .55, z), (rad * .20, -rad * .66, z), (-rad * .30, -rad * .62, z)])


def on_line(pts, t):
    """The place t (0 to 1) along a line of points."""
    x = min(t, .9999) * (len(pts) - 1)
    return Vector(pts[int(x)]).lerp(Vector(pts[int(x) + 1]), x - int(x))


def scrap(k, spots, s=1.0):
    dice = random.Random(len(spots) * 11 + 5)
    with k.kind("base", join=True):
        for i, (x, y, z) in enumerate(spots):
            with k.at((x, y, z + .018 * s), dice.uniform(-24, 24), dice.uniform(-24, 24), dice.uniform(0, 360), s):
                if i % 3 == 0:
                    k.gear(.052, .022, (0, 0, 0), M, (90, 0, 0), 8)
                    k.cyl(.018, .018, .035, (0, 0, -.017), T, seg=6)
                elif i % 3 == 1:
                    k.cyl(.022, .022, .085, (-.04, 0, 0), T, (0, 90, 0), 6)
                    k.cyl(.036, .036, .022, (-.045, 0, 0), T, (0, 90, 0), 6)
                else:
                    k.box((.09, .07, .014), (0, 0, 0), "Team", bevel=.005)


def robot(k, z, base, role, **more):
    if base in ("bishop", "queen"):
        more = {"step": .02, "crouch": 0, "lean": {"supporter": 2, "archer": 4, "fighter": 8, "tanker": 4}[role], "raised": Vector((0, 0, .06 if base == "bishop" else 0)), **more}
    b = pose(k, z, base, role, **more)
    if base == "bishop":
        turbine(k, b)
    elif base == "queen":
        bell(k, b)
    else:
        legs(k, b, 1.10 if base == "king" else 1.0)
    torso(k, b, base in ("pawn", "king"))
    with b.on_head():
        helm(k, base, role)
    if base == "king":
        stacks(k, b)
    flourish(k)
    return b


# --- One square

def foot_hero(k, base, role):
    rad = {"pawn": .64, "bishop": .68, "queen": .74, "king": .78}[base]
    z = plinth(k, rad)
    deck(k, z, rad)
    b = robot(k, z, base, role)
    {"supporter": supporter, "archer": archer, "fighter": fighter, "tanker": tanker}[role](k, b, base)
    shoulders(k, b, role, (1.16 if role == "tanker" else 1.0) * (1.06 if base == "king" else 1), base in ("pawn", "king") and role != "tanker")


@part_of("gear", True)
def basket(k, b, s=1.0):
    """Scrap in a crate on the back."""
    with b.on_chest(), k.at((0, .34 * b.w, -.03), s=s * b.w):
        k.box((.44, .24, .26), (0, 0, 0), S, bevel=.026)
        for z in (-.10, .12):
            k.box((.47, .27, .040), (0, 0, z), M, bevel=.010)
        for sx in (1, -1):
            for y in (-.115, .115):
                k.box((.040, .040, .28), (sx * .215, y, 0), A, bevel=.008)
        panel(k, cutout(.14, .14, -.055, .065, .02), .02, "Team", (0, .122, .0), (0, 0, 180), .7)
        k.gear(.125, .040, (-.12, .0, .19), M, (30, 24, 0), 10)
        k.cyl(.040, .040, .06, (-.12, 0, .17), T, (30, 24, 0), 6)
        k.gear(.095, .034, (.13, .03, .18), T, (-26, 40, 0), 9)
        k.box((.11, .10, .09), (.03, -.04, .18), "Team", (24, 30, 40), .016)
        k.tube([(.06, -.02, .12), (.13, -.05, .27), (.20, -.02, .30)], .018, T, 10)
        k.cyl(.034, .034, .12, (-.02, .06, .15), "Red", (20, -30, 0), 16, .006)


def crane(k, b, root, elbow, tip, r=.034):
    """Lifting arm over the shoulder; bone `crane` turns it, `hook` hangs on a cable."""
    root, elbow, tip = (Vector(p) for p in (root, elbow, tip))
    k.bone("crane", root, "chest")
    with k.on("crane"), k.kind("gear", join=True):
        k.lathe([(.060, -.05), (.066, -.02), (.056, .02)], S, root, seg=24)
        for p, q in ((root, elbow), (elbow, tip)):
            with k.along(p, q, (1, 0, 0)) as ln:
                k.box((r * 1.7, r * 1.9, ln * .84), (0, 0, ln * .5), "Team", bevel=.010, taper=.82)
                for t in (.3, .5, .7):
                    k.box((r * 1.9, r * 2.0, .014), (0, 0, ln * t), M, bevel=.004)
        for p in (elbow, tip):
            servo(k, p, r * 1.15, r * 1.15, S, M)
        piston(k, root + Vector((0, .05, .02)), root.lerp(elbow, .72) + Vector((0, .05, -.02)), .014)
    k.bone("hook", tip - Vector((0, 0, .03)), "crane")
    with k.on("hook"), k.kind("weapon", join=True):
        f = r / .034
        cable(k, [tip, tip - Vector((0, 0, .13 * f))], .008 * f)
        claw(k, tip - Vector((0, 0, .17 * f)), .58 * f, (0, 0, -1), 3, M, (0, -1, 0))
    also(k, "idle", lambda t, x: {"crane": (0, 0, 9 * math.sin(math.tau * x)), "hook@": (0, 0, -.03 * (1 - math.cos(math.tau * x * 2)))})
    also(k, "skill", lambda t, x: {"crane": (0, 0, 38 * hump(t, .1, .40, .7, 1.1)), "hook@": (0, 0, -.16 * hump(t, .30, .48, .60, .85))})


def tool_arm(k, b, i, root, elbow, hand, r=.034):
    """One of the thin extra arms from the back; moves like an arm."""
    root, elbow, hand = (Vector(p) for p in (root, elbow, hand))
    k.bone("arm%d" % i, root, "chest")
    k.bone("fore%d" % i, elbow, "arm%d" % i)
    k.bone("hand%d" % i, hand, "fore%d" % i)
    k.tips.append(hand)
    for bone, p, q, mat in (("arm%d" % i, root, elbow, M), ("fore%d" % i, elbow, hand, "Team")):
        with k.on(bone), k.kind("arm", p, True):
            servo(k, p, r * 1.35, r * 1.3, S, M)
            with k.along(p, q) as ln:
                k.cyl(r * .7, r * .6, ln, (0, 0, 0), D, seg=16)
                k.box((r * 1.9, r * 2.0, ln * .56), (0, 0, ln * .5), mat, bevel=.011, taper=.86)
                piston(k, (0, r * 1.5, ln * .12), (0, r * 1.4, ln * .86), r * .36)


def busy(k, hands, far=.10):
    """Extra hands that never keep still, and join in every move."""
    def work(t, x):
        out = {}
        for j, i in enumerate(hands):
            a = math.tau * x
            out["hand%d@" % i] = (.02 * math.sin(a * 2 + j * 2), .03 * math.sin(a * 3 + j), .03 * math.sin(a * 2 + 1 + j * 3))
        return out
    also(k, "idle", work)
    also(k, "attack", lambda t, x: {"hand%d@" % i: (0, -far * 2 * hump(t, .16 + .05 * j, .34 + .05 * j, .5, .85), -far * hump(t, .16, .34, .5, .85)) for j, i in enumerate(hands)})
    also(k, "skill", lambda t, x: {"hand%d@" % i: ((far, -far)[i % 2] * hump(t, .15, .45, .9, 1.2), 0, far * 1.6 * hump(t, .15, .45, .9, 1.2)) for i in hands})


@part_of("weapon")
def supporter(k, b, base):
    w = b.w
    k.acts.update(attack="thrust", skill="raise")
    r, l = b.hand(0, .12, -.42, -.14), b.hand(1, .06, -.42, -.20)
    if base == "king":  # Core Regent: the reactor that feeds the army
        arm(k, b, 0, r, None, (0, 0, 1), open_=True)
        arm(k, b, 1, l, None, (1, 0, 0))
        c = r + Vector((0, -.07, .20))
        k.bone("orb", c, "hand0")
        spin(k, "orb", "z", 1)
        with k.on("orb"), k.kind("weapon", join=True):
            k.ball(.105, c, G)
            k.torus(.165, .015, c, M, (28, 0, 0))
            k.torus(.145, .012, c, A, (96, 30, 0))
            for q in range(3):
                with k.at(c, 28, 0, 120 * q):
                    k.box((.040, .040, .040), (.165, 0, 0), T, bevel=.010)
        with k.on("hand1"), k.kind("weapon", join=True), k.at(l + Vector((0, 0, -.62))):  # sceptre
            k.cyl(.020, .020, 1.12, (0, 0, 0), S, seg=16)
            for q in (.08, .42, .92):
                k.lathe([(.022, -.03), (.034, 0), (.022, .03)], M, (0, 0, q), seg=20)
            k.gear(.105, .040, (0, 0, 1.18), M, teeth=10)
            k.cyl(.052, .052, .06, (0, .03, 1.18), G, (90, 0, 0), 24)
        with b.on_chest():
            k.bone("core", (0, .37 * w, .03), "chest")
            k.acts.setdefault("pulse", []).append("core")
            with k.kind("gear", join=True), k.at((0, .37 * w, .03)):
                for s in (1, -1):
                    with k.at((0, 0, s * .20), 0 if s > 0 else 180):
                        k.lathe([(.11, 0), (.165, .012), (.170, .045), (.13, .075), (.06, .085)], A, seg=36)
                        k.torus(.160, .012, (0, 0, .012), M)
                for i in range(6):
                    a = math.tau * i / 6
                    k.cyl(.014, .014, .42, (math.cos(a) * .148, math.sin(a) * .148, -.21), T, seg=12)
                for sx in (1, -1):
                    cable(k, [(sx * .10, -.02, -.24), (sx * .25, -.06, -.33), (sx * .27, -.22, -.22), (sx * .15, -.30, -.10)], .024, "Red")
            with k.on("core"), k.kind("gear", join=True), k.at((0, .37 * w, .03)):
                k.lathe([(.10, -.18), (.112, -.10), (.112, .10), (.10, .18)], G, seg=32)
        return
    arm(k, b, 0, r, None, (1, 0, 0), fingers=base == "bishop")
    if base == "bishop":  # Tinker Savant: four hands, five tools
        with k.on("hand0"), k.kind("weapon", join=True), k.at(r, 24):  # a spanner as long as an arm
            k.plate([(-.026, -.16), (.026, -.16), (.020, .24), (-.020, .24)], .026, T, bevel=.008)
            for s in (1, -1):
                k.plate([(s * .012, .22), (s * .070, .27), (s * .080, .37), (s * .042, .40), (s * .034, .31), (s * .010, .285)], .036, T, bevel=.008)
            k.lathe([(.034, -.02), (.034, .02)], M, (0, .02, -.15), (90, 0, 0), 22)
            k.box((.045, .040, .12), (0, 0, -.04), "Red", bevel=.012)
        arm(k, b, 1, l, None, (1, 0, 0), open_=True)
        with k.on("hand1"), k.kind("weapon", join=True), k.at(l + Vector((0, -.05, .10))):
            k.gear(.105, .040, (0, 0, 0), M, (14, 0, 12), 10)
            k.lathe([(.05, 0), (.045, .030), (.02, .036)], G, (0, -.012, 0), (104, 0, 12), 22)
        n = b.neck
        for i, sx in ((2, 1), (3, -1)):
            tool_arm(k, b, i, n + Vector((sx * .14, .21, -.10)), n + Vector((sx * .50, .16, .22)), n + Vector((sx * .40, -.26, .24)))
            tip = n + Vector((sx * .40, -.26, .24))
            with k.on("hand%d" % i), k.kind("weapon", join=True):
                if sx > 0:  # torch
                    k.lathe([(.030, -.03), (.036, .0), (.034, .07), (.018, .10), (.018, .13)], S, tip, (112, 0, -10), 20)
                    k.lathe([(.012, .13), (.026, .16), (.014, .22), (.002, .27)], G, tip, (112, 0, -10), 16)
                else:
                    claw(k, tip, .48, (-.1, -1, -.35), 3)
        busy(k, (2, 3))
        basket(k, b, .80)
        return
    if base == "queen":  # Prime Assembler: builds while she walks
        arm(k, b, 1, l, None, (1, 0, 0), fingers=False)
        for i, p in ((0, r), (1, l)):
            with k.on("hand%d" % i):
                claw(k, p + Vector((0, -.02, 0)), .74, (0, -1, .12))
        n = b.neck
        for i, sx in ((2, 1), (3, -1)):
            tip = n + Vector((sx * .26, -.36, .34))
            tool_arm(k, b, i, n + Vector((sx * .15, .22, -.06)), n + Vector((sx * .52, .10, .42)), tip, .038)
            with k.on("hand%d" % i):
                claw(k, tip, .56, (-sx * .5, -.25, -1), 3, M, (0, -1, 0))
        c = Vector((0, (r.y + l.y) / 2 - .16, (r.z + l.z) / 2 + .04))
        k.bone("work", c, "chest")
        spin(k, "work", "z", 1)
        with k.on("work"), k.kind("weapon", join=True), k.at(c):  # a drone, half finished
            k.lathe([(.03, -.11), (.085, -.07), (.110, .0), (.095, .05), (.04, .07)], "Team", seg=30)
            k.torus(.110, .012, (0, 0, .0), M)
            lens(k, (0, -.095, .005), .030)
            for sx in (1, -1):
                servo(k, (sx * .115, 0, .01), .030, .020, S, T)
            k.cyl(.012, .012, .08, (0, 0, .06), T, seg=10)
            k.box((.16, .022, .008), (0, 0, .135), T, bevel=.003)
        busy(k, (2, 3), .08)
        k.acts.update(attack="shove")
        basket(k, b, .92)
        return
    # Salvage Drone
    with k.on("hand0"):
        claw(k, r + Vector((0, -.02, 0)), .90, (0, -1, .05))
    arm(k, b, 1, l, None, (1, 0, 0), open_=True)
    with k.on("hand1"), k.kind("weapon", join=True), k.at(l + Vector((0, -.06, .115)), 12, 0, 20):
        k.gear(.12, .05, (0, 0, 0), M, (90, 0, 0), 10)
        k.gear(.080, .05, (.03, .02, .05), T, (90, 0, 30), 8)
        k.cyl(.030, .030, .13, (0, 0, -.02), S, seg=6)
    n = b.neck
    crane(k, b, n + Vector((-.17, .24, -.16)), n + Vector((-.30, .22, .30)), n + Vector((-.40, -.34, .36)))
    basket(k, b, .84)


@part_of("weapon")
def archer(k, b, base):
    w = b.w
    k.acts.update(attack="shoot", skill="barrage")
    if base == "bishop":  # Targeting Savant: more lens than robot
        r, l = b.hand(0, -.13, -.30, -.12), b.hand(1, -.22, -.62, -.08)
        aim = l - r
        arm(k, b, 0, r, (.8, .5, -.5), (0, .25, 1))
        arm(k, b, 1, l + Vector((0, .01, .010)), (-.5, .2, -.9), (1, 0, .2))
        k.acts["grip"] = 1
        with k.on("hand0"):
            rail(k, r, .52, 1.04, -math.degrees(math.atan2(-aim.z, -aim.y)) * .6, math.degrees(math.atan2(aim.x, -aim.y)))
        with b.on_chest():
            for i, sx in SIDES:  # dishes that listen
                root = (sx * .17 * w, .20 * w, .10)
                top = Vector((sx * .34 * w, .22 * w, .50))
                with k.kind("gear", join=True):
                    k.tube([root, (sx * .30 * w, .25 * w, .22), top], [.030, .026, .022], S, 14)
                    servo(k, root, .040, .036, S, M)
                k.bone("dish%d" % i, top, "chest")
                with k.on("dish%d" % i), k.kind("gear", join=True), k.at(top, 64, 0, sx * -16):
                    k.ball(.036, (0, 0, 0), S)
                    k.lathe([(.03, .02), (.10, .05), (.165, .110), (.172, .125), (.150, .120), (.085, .072), (.02, .055)], "Team" if sx > 0 else A, seg=36)
                    k.torus(.168, .010, (0, 0, .118), M)
                    k.cyl(.008, .006, .13, (0, 0, .05), T, seg=8)
                    k.ball(.022, (0, 0, .185), G)
            also(k, "idle", lambda t, x: {"dish0": (0, 0, 24 * math.sin(math.tau * x)), "dish1": (0, 0, 18 * math.sin(math.tau * x * 2 + 1))})
        marks = b.hand(0, -.32, -.86, .02)
        k.bone("mark", marks, "hand0")
        spin(k, "mark", "y", 1)
        with k.on("mark"), k.kind("gear", join=True), k.at(marks, 90):  # what he sees, drawn in light
            k.torus(.125, .007, (0, 0, 0), G)
            k.torus(.070, .006, (0, 0, 0), G)
            for i in range(4):
                with k.at(rz=90 * i):
                    k.box((.050, .010, .010), (.140, 0, 0), G, bevel=.002)
        return
    if base == "queen":  # Prime Bombardier: a tail of missiles like a peacock's
        k.acts.update(attack="dual")
        r, l = b.hand(0, .10, -.42, -.06), b.hand(1, .10, -.42, -.06)
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, None, (1, 0, 0), fingers=False)
            with k.on("hand%d" % i), k.kind("weapon", join=True):
                gauntlet_gun(k, p)
        with b.on_chest():
            hub = Vector((0, .27 * w, .10))
            with k.kind("gear", join=True), k.at(hub):
                k.gear(.17, .06, (0, 0, 0), M, teeth=12)
                k.lathe([(.12, 0), (.11, .03), (.04, .04)], A, (0, .03, 0), (-90, 0, 0), 30)
            names, ribs = [], []
            for i in range(7):
                a = -66 + i * 22
                ribs.append(k.bone("rib%d" % i, hub, "chest"))
                with k.at(hub, 0, a, 0):
                    with k.on(ribs[-1]), k.kind("gear", join=True):
                        k.box((.050, .050, .36), (0, 0, .24), S, bevel=.012)
                        panel(k, cutout(.040, .060, .20, .52, .018), .026, "Team" if i % 2 else A, (0, .034, 0), line=.70)
                        for q in (.24, .40):
                            k.torus(.056, .010, (0, -.045, q), M)
                    names.append(k.bone("miss%d" % i, (0, -.045, .20), ribs[-1]))
                    with k.on(names[-1]), k.kind("gear", join=True):
                        missile(k, (0, -.045, .22), 1.04, (0, 0, 0), "Red" if i % 2 else M)
        also(k, "idle", lambda t, x: {n: (0, (j - 3) * 1.6 * math.sin(math.tau * x * 2), 0) for j, n in enumerate(ribs)})
        also(k, "skill", lambda t, x: {n: (12 * hump(t, .1, .4, .9, 1.2), (j - 3) * 5 * hump(t, .1, .4, .9, 1.2), 0) for j, n in enumerate(ribs)})
        for j, n in enumerate(names):
            a = math.radians(-66 + j * 22)
            launch(k, "skill", [n], .44 + .05 * abs(j - 3) + .02 * (j % 2), 0, (math.sin(a) * 1.4, -.7, math.cos(a) * 1.4 + .3))
        return
    if base == "king":  # Ballistic Regent: twin cannons over the shoulders
        r, l = b.hand(0, .16, -.32, -.26), b.hand(1, .16, -.32, -.26)
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, None, (1, 0, 0))
        with b.on_chest():
            for i, sx in SIDES:
                c = Vector((sx * .335 * w, .10, .36))
                k.bone("gun%d" % i, c, "chest")
                k.bone("bore%d" % i, c, "gun%d" % i)
                with k.kind("gear", join=True):
                    piston(k, (sx * .16 * w, .24 * w, .06), c + Vector((0, .05, -.05)), .028)
                    k.tube([(sx * .15 * w, .22 * w, .12), (sx * .26 * w, .24 * w, .26), c], [.045, .042, .040], S, 18)
                with k.on("gun%d" % i), k.kind("weapon", join=True), k.at(c, -5):
                    servo(k, (0, 0, 0), .085, .105, S, M)
                    k.box((.185, .32, .170), (0, .03, .035), "Team", bevel=.030, taper=(.80, .92))
                    k.box((.200, .050, .185), (0, -.12, .035), M, bevel=.014)
                    grille(k, (0, .192, .04), .11, .09, (0, 0, 180), 3, M)
                    k.cyl(.024, .024, .14, (sx * .085, .02, .14), S, (90, 0, 0), 16, .004)
                    lens(k, (sx * .085, -.13, .14), .020)
                with k.on("bore%d" % i), k.kind("weapon", join=True), k.at(c, -5):
                    k.lathe([(.060, .10), (.064, .14), (.058, .40), (.052, .42), (.052, .54), (.074, .55), (.080, .58), (.080, .65), (.066, .67)], T, (0, 0, .035), (90, 0, 0), 32)
                    for q in (.20, .28, .36):
                        k.torus(.064, .011, (0, -q, .035), A, (90, 0, 0))
                    with k.cut():
                        k.cyl(.044, .044, .22, (0, -.52, .035), D, (90, 0, 0), 24)
                    k.cyl(.042, .042, .02, (0, -.56, .035), G, (90, 0, 0), 22)

        def fire(times):
            def move(t, x):
                out = {}
                for i, at in times:
                    q = hump(t, at, at + .04, at + .05, at + .26)
                    old = out.get("bore%d@" % i, (0, 0, 0))
                    out["bore%d@" % i] = (0, max(old[1], .17 * q), 0)
                    out["gun%d" % i] = (min(out.get("gun%d" % i, (0,))[0], -7 * q), 0, 0)
                return out
            return move
        also(k, "attack", fire(((0, .33), (1, .42))))
        also(k, "skill", fire(((0, .44), (1, .54), (0, .74), (1, .84))))
        k.acts.update(attack="shove", skill="barrage")
        k.acts["attack keys"] = [(.24, {"chest": (6, 0, 0), "hips@": (0, -.03, -.05), "head": (6, 0, 0)}), (.33, {"chest": (6, 0, 0)}), (.42, {"chest": (-8, 0, 8), "hips@": (0, .06, -.04)}, "out"), (.52, {"chest": (-9, 0, -8), "hips@": (0, .08, -.04)}, "out")]
        return
    # Dart Drone: racks on the shoulders, a launcher in each arm
    k.acts.update(attack="dual")
    for i, sx in SIDES:
        p = b.hand(i, .07, -.38, -.20)
        arm(k, b, i, p, None, (1, 0, 0), fingers=False)
        with k.on("hand%d" % i), k.kind("weapon", join=True):
            gauntlet_gun(k, p, .86)
    with b.on_chest():
        both = []
        for i, sx in SIDES:
            c = Vector((sx * .32 * w, .13, .40))
            k.bone("rack%d" % i, c, "chest")
            with k.kind("gear", join=True):
                k.tube([(sx * .13 * w, .20 * w, .10), (sx * .22 * w, .22 * w, .24), c], [.036, .033, .032], S, 16)
            both.append(rack(k, c, 2, 2, "dart%d_" % i, "rack%d" % i, .82, -8))
    order = [n for pair in zip(*both) for n in pair]
    launch(k, "skill", order, .42, .055, (0, -2.0, .35))
    also(k, "skill", lambda t, x: {"rack0": (-14 * hump(t, .1, .35, .9, 1.2), 0, 0), "rack1": (-14 * hump(t, .1, .35, .9, 1.2), 0, 0)})


def gauntlet_gun(k, p, s=1.0):
    """Three short barrels where a hand would be."""
    with k.at(p, 90, 0, 0, s):
        k.lathe([(.045, -.05), (.082, -.02), (.086, .05), (.060, .07)], S, seg=28)
        k.torus(.086, .011, (0, 0, .020), M)
        for i in range(3):
            a = math.tau * i / 3 + math.pi / 2
            x, y = math.cos(a) * .040, math.sin(a) * .040
            k.lathe([(.029, .04), (.029, .20), (.035, .21), (.035, .25), (.028, .255)], T, (x, y, 0), seg=20)
            with k.cut():
                k.cyl(.019, .019, .10, (x, y, .18), D, seg=14)
            k.cyl(.018, .018, .012, (x, y, .185), G, seg=12)
        k.torus(.066, .012, (0, 0, .13), A)


@part_of("weapon")
def fighter(k, b, base):
    w = b.w
    k.acts.update(attack="swing", skill="whirl")
    if base == "bishop":  # Arc Savant: lightning between two coils
        r, l = b.hand(0, .22, -.40, -.02), b.hand(1, .22, -.40, -.02)
        ends = []
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, None, (1, 0, 0), fingers=False)
            with k.on("hand%d" % i), k.kind("weapon", join=True):
                coil(k, p, .22, .085, 3, (74, 0, 0))
            ends.append(p + Vector((0, -.25, .075)))
        for j in range(2):
            lightning(k, "arc%d" % j, ends[0], ends[1], "chest", .075, .012, j + 1)
        with b.on_chest():
            tops = []
            for sx in (1, -1):
                coil(k, (sx * .17 * w, .22 * w, .10), .42, .095, 4, (-8, sx * 14, 0))
                tops.append(Vector((sx * (.17 * w + .11), .22 * w + .06, .54)))
            lightning(k, "arc2", tops[0], tops[1], "chest", .06, .010, 5)
        k.acts.update(attack="shove", skill="raise")
        return
    if base == "queen":  # Prime Executor: four blades
        k.acts.update(attack="cross")
        n = b.neck
        for i, sx in SIDES:
            p = b.hand(i, .28, -.28, -.04)
            arm(k, b, i, p, (sx, .3, -.6), (sx * .5, -.35, 1))
            with k.on("hand%d" % i):
                blade(k, p, .72, 32, sx * 24)
            tip = n + Vector((sx * .52, -.02, .30))
            tool_arm(k, b, i + 2, n + Vector((sx * .15, .22, -.06)), n + Vector((sx * .50, .30, .06)), tip, .038)
            with k.on("hand%d" % (i + 2)):
                blade(k, tip, .60, 20, sx * 30, 0, .92)

        def reap(at, t):
            out = {}
            for j in (2, 3):
                sx = (1, -1)[j % 2]
                up, cut = hump(t, .04, at - .12, at - .10, at + .04), hump(t, at - .10 + .06 * (j - 2), at + .04 + .06 * (j - 2), at + .16, at + .5)
                out["hand%d@" % j] = (-sx * .22 * cut, .06 * up - .34 * cut, .10 * up - .16 * cut)
                out["hand%d" % j] = (-30 * up + 84 * cut, 0, -sx * 24 * cut)
            return out
        also(k, "attack", lambda t, x: reap(.40, t))
        also(k, "skill", lambda t, x: {n: v for j in (2, 3) for n, v in (("hand%d@" % j, ((.16, -.16)[j % 2] * hump(t, .1, .4, .8, 1.15), -.08 * hump(t, .1, .4, .8, 1.15), -.10 * hump(t, .1, .4, .8, 1.15))), ("hand%d" % j, (74 * hump(t, .1, .4, .8, 1.15), 0, 0)))})
        also(k, "idle", lambda t, x: {"hand2@": (0, 0, .02 * math.sin(math.tau * x * 2)), "hand3@": (0, 0, .02 * math.sin(math.tau * x * 2 + 1)), "hand2": (4 * math.sin(math.tau * x), 0, 0), "hand3": (4 * math.sin(math.tau * x + 1), 0, 0)})
        return
    if base == "king":  # Piston Regent: two fists like steam hammers
        k.acts.update(attack="smash", skill="slam")
        r, l = b.hand(0, .24, -.24, .02), b.hand(1, .24, -.32, -.16)
        for i, p in ((0, r), (1, l)):
            e = arm(k, b, i, p, None, None, 1.14, fingers=False)
            d = (p - e).normalized()
            k.bone("ram%d" % i, p, "hand%d" % i)
            with k.on("hand%d" % i), k.kind("weapon", join=True), k.along(p, p + d, (0, 0, 1)):
                k.lathe([(.09, -.10), (.135, -.07), (.140, .05), (.110, .07)], S, seg=36)
                for q in (-.05, .03):
                    k.torus(.139, .013, (0, 0, q), M)
                for q in range(4):
                    a = math.tau * (q + .5) / 4
                    k.cyl(.020, .020, .16, (math.cos(a) * .095, math.sin(a) * .095, .04), T, seg=14)
            with k.on("ram%d" % i), k.kind("weapon", join=True), k.along(p, p + d, (0, 0, 1)):
                k.cyl(.060, .060, .16, (0, 0, .03), T, seg=26)
                k.box((.250, .250, .130), (0, 0, .235), "Team", bevel=.034)
                k.box((.272, .272, .040), (0, 0, .185), M, bevel=.012)
                for q in range(4):  # knuckles
                    k.box((.050, .076, .050), ((q - 1.5) * .060, -.060, .305), T, bevel=.012, taper=.8)
                    k.box((.050, .076, .050), ((q - 1.5) * .060, .050, .305), T, bevel=.012, taper=.8)
                for s in (1, -1):
                    k.box((.012, .13, .040), (s * .130, 0, .245), G, bevel=.003)
            for what, at, off in (("attack", .33, .60), ("skill", .44, .85)):
                also(k, what, lambda t, x, i=i, d=d, at=at, off=off: {"ram%d@" % i: tuple(d * (-.05 * hump(t, .08, at - .08, at - .06, at) + .20 * hump(t, at - .05, at + .01, at + .10, off)))})
        with b.on_chest():
            with k.kind("gear", join=True):  # boiler
                k.cyl(.115, .115, .34, (-.17, .30 * w, -.05), "Team", (0, 90, 0), 32, .020)
                for x in (-.13, 0, .13):
                    k.torus(.117, .012, (x, .30 * w, -.05), M, (0, 90, 0))
                lens(k, (0, .30 * w + .105, -.02), .030, (-90, 0, 0), M)
        return
    # Saw Drone
    r, l = b.hand(0, .20, -.30, .06), b.hand(1, .14, -.42, -.18)
    for i, p, size in ((0, r, .215), (1, l, .165)):
        arm(k, b, i, p, None, (1, 0, 0), fingers=False)
        c = p + Vector((0, -.05 - size * .72, .02))
        with k.on("hand%d" % i), k.kind("weapon", join=True):
            k.lathe([(.045, -.05), (.066, -.02), (.066, .03), (.040, .05)], S, p, (90, 0, 0), 26)
            for x in (-.045, .045):  # fork
                k.plate([(-.03, -.030), (.05 + size * .72, -.022), (.05 + size * .72, .042), (-.03, .040)], .018, M, (p.x + x, p.y, p.z), (0, 0, -90), .005)
        saw(k, "saw%d" % i, c, size, "hand%d" % i)
    for what in ("attack", "skill"):
        also(k, what, lambda t, x: {"saw0": (1080 * x * x * (3 - 2 * x), 0, 0), "saw1": (1080 * x * x * (3 - 2 * x), 0, 0)})
    with b.on_chest():
        for sx in (1, -1):
            jet(k, (sx * .135 * w, .30 * w, .04), .86, (-158, 0, 0), "Team")


@part_of("weapon")
def tanker(k, b, base):
    w = b.w
    k.acts.update(attack="bash", skill="shield")
    if base == "bishop":  # Field Savant: a wall of hexagons that circles him
        r, l = b.hand(0, .16, -.36, -.06), b.hand(1, .16, -.36, -.06)
        for i, p in ((0, r), (1, l)):
            arm(k, b, i, p, None, (0, 0, 1), open_=True)
            with k.on("hand%d" % i), k.kind("weapon", join=True):
                k.ball(.045, p + Vector((0, -.09, .09)), G)
                k.torus(.070, .009, p + Vector((0, -.09, .09)), M, (30, 0, 0))
        mid = Vector((0, b.hip.y, b.z + .92))
        names = []
        for row, (zz, n) in enumerate(((.54, 6), (1.20, 6))):
            k.bone("field%d" % row, mid + Vector((0, 0, zz - .92)), "root")
            spin(k, "field%d" % row, "z", (1, -1)[row])
            for i in range(n):
                a = math.tau * (i + .5 * row) / n
                p = Vector((math.cos(a) * .70, b.hip.y + math.sin(a) * .70, b.z + zz))
                names.append(k.bone("hex%d" % len(names), p, "field%d" % row))
                with k.on(names[-1]):
                    hexplate(k, p, .150, (math.cos(a), math.sin(a), .12 if row else -.08), "Team" if (i + row) % 2 else A)
        with b.on_chest():
            coil(k, (0, .27 * w, .10), .42, .11, 4, (-6, 0, 0))
        also(k, "skill", lambda t, x: {n + "*": (.28 * hump(t, .15, .45, .95, 1.22),) * 3 for n in names})
        also(k, "attack", lambda t, x: {n + "*": (.14 * hump(t, .15, .34, .5, .9),) * 3 for n in names})
        k.acts.update(attack="shove", skill="raise")
        return
    if base == "queen":  # Prime Defender: four doors on arms
        n = b.neck
        for i, sx in SIDES:
            p = b.hand(i, .08, -.42, -.24)
            arm(k, b, i, p, None, (0, 0, 1), 1.06)
            with k.on("hand%d" % i):
                slab(k, p + Vector((sx * .055, -.11, -.05)), .185 * w, .42 * w, (0, 0, sx * 16))
            tip = n + Vector((sx * .56, .16, -.20))
            tool_arm(k, b, i + 2, n + Vector((sx * .15, .22, -.10)), n + Vector((sx * .42, .34, .08)), tip, .040)
            with k.on("hand%d" % (i + 2)):
                slab(k, tip + Vector((sx * .085, .01, -.06)), .185 * w, .40 * w, (0, 0, sx * 84))
        also(k, "skill", lambda t, x: {n: v for j, sx in ((2, 1), (3, -1)) for n, v in (("hand%d@" % j, (-sx * .06 * hump(t, .15, .45, .95, 1.22), -.44 * hump(t, .15, .45, .95, 1.22), .14 * hump(t, .15, .45, .95, 1.22))), ("hand%d" % j, (0, 0, -sx * 46 * hump(t, .15, .45, .95, 1.22))))})
        also(k, "attack", lambda t, x: {"hand2@": (0, -.16 * hump(t, .1, .34, .5, .85), 0), "hand3@": (0, -.16 * hump(t, .1, .34, .5, .85), 0)})
        return
    r, l = b.hand(0, .16, -.36, -.10), b.hand(1, .0, -.42, -.22)
    arm(k, b, 0, r, None, (1, 0, 0), 1.08, fingers=False)
    arm(k, b, 1, l, None, (0, 0, 1), 1.08)
    with k.on("hand1"):
        slab(k, l + Vector((-.05, -.115, -.02)), (.29 if base == "king" else .27) * w, (.52 if base == "king" else .46) * w, (0, 0, -9))
    with k.on("hand0"):
        magnet(k, r + Vector((0, -.23, .02)), .84 if base == "king" else .74, (84, 0, 0))
    if base == "king":  # Armoured Regent: plate upon plate
        with b.on_chest():
            for q in range(3):
                k.bone("scute%d" % q, (0, .26 * w, .26 - q * .16), "chest")
                with k.on("scute%d" % q), k.kind("gear", join=True):
                    panel(k, cutout((.24 - q * .02) * w, (.30 - q * .02) * w, -.13, .13, .05), .050, "Team" if q % 2 == 0 else A, (0, (.29 + q * .035) * w, .24 - q * .19), (-10, 0, 180), .74, 4)
                    k.box((.36 * w, .05, .030), (0, (.30 + q * .035) * w, .13 - q * .19), M, bevel=.009)
            also(k, "skill", lambda t, x: {"scute%d" % q: (-(26 - 6 * q) * hump(t, .15 + .04 * q, .45, .95, 1.22), 0, 0) for q in range(3)})
    else:
        with b.on_chest(), k.kind("gear", join=True):  # a spare plate on the back
            k.box((.12, .10, .12), (0, .24 * w, .0), S, bevel=.02)
            panel(k, cutout(.20 * w, .20 * w, -.24 * w, .22 * w, .05), .055, "Team", (0, .30 * w, .0), (0, 0, 180), .74, 4)
            k.box((.42 * w, .07, .040), (0, .305 * w, .0), M, bevel=.010)


# --- Striders

def prow(k, p, s=1.0, rx=0):
    """The horse of the machines: optics for eyes and cooling blades for a mane."""
    with k.at(p, rx, 0, 0, s):
        with k.on("mhead"), k.kind("mount", join=True):
            k.box((.20, .32, .22), (0, -.06, .0), S, bevel=.045, taper=(.9, .95))
            k.box((.150, .30, .130), (0, -.34, -.020), S, bevel=.034, taper=(.84, 1))
            panel(k, [(-.078, -.36), (.078, -.36), (.108, -.06), (.100, .14), (0, .21), (-.100, .14), (-.108, -.06)], .042, "Team", (0, -.20, .094), (95, 0, 0), .74, bevel=.010)
            k.box((.026, .40, .024), (0, -.22, .120), M, (5, 0, 0), .007)
            for sx in (1, -1):
                flank(k, sx, [(-.36, -.050), (-.12, -.100), (.10, -.090), (.12, .06), (-.12, .055), (-.34, .010)], .030, A, (sx * .098, -.12, -.005), 4, line=.70)
                lens(k, (sx * .108, -.14, .042), .026, (0, 82 * sx, 0), M)
                k.plate([(-.030, 0), (.030, 0), (.018, .13), (-.004, .19), (-.022, .12)], .024, M, (sx * .070, .075, .10), (-14, sx * 14, 0), .006)
                k.cyl(.020, .018, .03, (sx * .046, -.475, .000), D, (90, 0, 0), 16)
            grille(k, (0, -.485, -.045), .09, .045, (0, 0, 0), 3, M)
        with k.on("mjaw"), k.kind("mount", join=True):
            k.box((.115, .32, .050), (0, -.29, -.125), M, (-4, 0, 0), .014, (.9, 1))
            servo(k, (0, -.09, -.105), .036, .082, S, T)


def strider(k, z, role):
    """Six-legged machine, 3.3 long. Returns the height of its seat."""
    heavy = 1.12 if role == "tanker" else 1.0
    k.bone("barrel", (0, .20, z + .90))
    k.acts["body"] = "rider"
    with k.on("barrel"):
        with k.kind("mount", join=True):  # chassis
            k.box((.30 * heavy, 1.90, .16), (0, .22, z + .78), S, bevel=.035)
            k.box((.40 * heavy, .72, .30), (0, -.46, z + .94), S, bevel=.060, taper=(.86, .90))
            k.box((.44 * heavy, .80, .30), (0, .90, z + .94), S, bevel=.060, taper=(.84, .86))
            k.box((.26, .60, .20), (0, .22, z + .96), D, bevel=.040)
            for i in range(5):  # engine between the hulls
                k.box((.40 * heavy, .045, .20), (0, -.02 + i * .115, z + .92), M if i % 2 else T, bevel=.010)
            for sx in (1, -1):
                k.tube([(sx * .20, -.10, z + .80), (sx * .27, .20, z + .74), (sx * .26, .60, z + .80), (sx * .22, 1.10, z + .92)], .034, T, 16)
                cable(k, [(sx * .16, -.12, z + 1.04), (sx * .25, .10, z + 1.08), (sx * .25, .36, z + 1.06), (sx * .17, .56, z + 1.05)], .020)
        with k.kind("mount", join=True):  # nose: bonnet, grille and headlights
            k.plate([(-.36, .02), (-.28, -.16), (.28, -.16), (.34, .06), (.22, .20), (-.22, .18)], .42 * heavy, "Team", (0, -.52, z + 1.00), (0, 0, 90), .035)
            grille(k, (0, -.875, z + .96), .20, .12, (-10, 0, 0), 4, T)
            for sx in (1, -1):
                lens(k, (sx * .150 * heavy, -.850, z + 1.00), .040, (84, 0, sx * 8), M)
            k.box((.34 * heavy, .06, .050), (0, -.880, z + .84), M, bevel=.014)
            with k.cut():
                for sx in (1, -1):
                    k.line([(sx * .10, -.80, z + 1.14), (sx * .12, -.32, z + 1.21)], .0095, "Team", seg=6)
        with k.kind("mount", join=True):  # tail fairing
            k.plate([(-.36, -.14), (.34, -.12), (.48, .16), (.30, .20), (-.32, .22)], .46 * heavy, "Team", (0, .92, z + .98), (0, 0, 90), .040)
            for sx in (1, -1):
                k.box((.030, .20, .040), (sx * .232 * heavy, 1.20, z + 1.08), "Red", bevel=.008)
        for sx in (1, -1):  # side panels
            with k.kind("mount", join=True):
                for y, ln in ((-.46, .30), (.92, .34)):
                    flank(k, sx, [(-ln, -.11), (ln * .8, -.13), (ln, .05), (ln * .6, .12), (-ln * .8, .12)], .040, A, (sx * .232 * heavy, y, z + .95), 6, line=.74, bolts=3)
        for sx in (1, -1):
            jet(k, (sx * .13, 1.32, z + .90), .74, (-98, 0, 0), M)
    pts = [(0, -.70, z + 1.10), (0, -.86, z + 1.30), (0, -.99, z + 1.50), (0, -1.10, z + 1.70)]
    k.chain("neck", pts[:3], "barrel")
    with k.on("neck"), k.kind("mount", join=True):
        k.tube(pts, [.115, .10, .09, .08], D, 22)
        for i in range(6):
            t = i / 5
            p = on_line(pts, t)
            with k.along(p, p + Vector((0, -.45, .66))):
                k.box((.27 - .10 * t, .30 - .11 * t, .074), (0, 0, 0), "Team" if i % 2 else M, bevel=.018, taper=(.88, .86))
                k.plate([(.10 - .03 * t, -.03), (.24 - .05 * t, .02), (.30 - .06 * t, .15), (.20 - .04 * t, .11), (.10 - .03 * t, .045)], .022, A, (0, 0, 0), (0, 0, 90), .005)
                k.box((.026, .02, .09), (0, .255 - .055 * t, .075), G, (-32, 0, 0), .004)
        for sx in (1, -1):
            piston(k, (sx * .125, -.66, z + 1.12), (sx * .085, -1.02, z + 1.58), .020)
    k.bone("mhead", (0, -1.10, z + 1.70), "neck.2")
    k.bone("mjaw", (0, -1.18, z + 1.60), "mhead")
    prow(k, (0, -1.14, z + 1.74), 1.0, 26)
    for i, (y, reach) in enumerate((q for q in ((-.60, -.24), (.24, .02), (1.02, .26)) for _ in (0, 1))):
        sx = 1 if i % 2 == 0 else -1
        hip = Vector((sx * .22 * heavy, y, z + .80))
        foot = Vector((sx * .60, y + reach + (.07 if (i // 2 + i) % 2 else -.07), z + .10))
        j = ik(hip, foot, .52, (sx * 1.0, reach * .4, 1.2))
        for n, p, q in (("q%d" % i, hip, "barrel"), ("q%db" % i, j, "q%d" % i), ("q%dc" % i, foot, "q%db" % i)):
            k.bone(n, p, q)
        with k.on("q%d" % i), k.kind("mount", join=True):
            servo(k, hip, .092 * heavy, .070, S, M)
            with k.along(hip, j, (0, 0, 1)) as ln:
                k.cyl(.040, .036, ln, (0, 0, 0), D, seg=18)
                k.box((.112 * heavy, .118 * heavy, ln * .62), (0, 0, ln * .54), M, bevel=.022, taper=(.82, .82))
                piston(k, (0, .080, ln * .18), (0, .070, ln * .92), .020)
        with k.on("q%db" % i), k.kind("mount", join=True):
            servo(k, j, .070 * heavy, .070, S, M, (0, 90, 0))
            with k.along(j, foot, (sx, 0, 0)) as ln:
                k.cyl(.034, .030, ln, (0, 0, 0), D, seg=18)
                k.plate([(-.085, -.030), (.030, -.060), (.075, .06), (.050, ln * .62), (.020, ln * .82), (-.030, ln * .82), (-.060, ln * .40)], .070 * heavy, "Team", (0, 0, .02), (0, 0, 90), .016)
                k.box((.080 * heavy, .030, ln * .40), (0, -.066, ln * .32), A, bevel=.009, taper=.8)
                k.box((.016, .014, ln * .28), (0, -.084, ln * .34), G, bevel=.003)
        with k.on("q%dc" % i), k.kind("mount", join=True), k.at(foot):
            k.ball(.046, (0, 0, 0), S)
            k.lathe([(.100, -.10), (.104, -.075), (.075, -.045), (.040, -.01)], D, seg=26)
            k.torus(.098, .010, (0, 0, -.070), M)
            for q in range(3):
                with k.at(rz=120 * q - 90):
                    k.box((.075, .036, .026), (.105, 0, -.085), T, (0, 14, 0), .008)
    return z + 1.12


def pilot(k, seat, role, y=.10):
    """Rider from the hips up, plugged into the machine."""
    w, h = .92, 1.0
    b = Body(k, seat - .53 * h + .10, w, h, lean={"supporter": 2, "archer": 8, "fighter": 15, "tanker": 7}[role], twist=POSE[role]["twist"] * .6, root="barrel", raised=Vector((0, y, 0)))
    k.acts["body"] = "rider"
    with k.on("barrel"), k.kind("torso", join=True), k.at((0, b.hip.y, seat)):  # the socket
        k.lathe([(.22, -.10), (.255, -.05), (.262, .02), (.225, .055), (.18, .045)], S, seg=44)
        k.torus(.256, .016, (0, 0, .018), M)
        for i in range(8):
            a = math.tau * (i + .5) / 8
            k.box((.05, .055, .070), (math.cos(a) * .250, math.sin(a) * .250, -.02), A, (0, 0, math.degrees(a)), .010)
    torso(k, b, False)
    with b.on_head():
        helm(k, "knight", role)
    flourish(k)
    return b


def courier(k):
    """Courier Strider: two long legs and a satchel."""
    z = plinth(k, .74)
    deck(k, z, .74)
    k.budget = 30000
    k.acts.update(body="beast")
    k.bone("barrel", (0, .06, z + 1.06))
    with k.on("barrel"):
        with k.kind("torso", join=True):
            k.box((.24, .50, .26), (0, .06, z + 1.12), S, bevel=.050)
            k.plate([(-.40, .05), (-.26, -.13), (.20, -.16), (.36, .02), (.22, .17), (-.16, .19)], .34, "Team", (0, .04, z + 1.16), (0, 0, 90), .034)
            grille(k, (0, -.345, z + 1.165), .17, .08, (-22, 0, 0), 3, T)
            for sx in (1, -1):
                lens(k, (sx * .125, -.300, z + 1.21), .026, (76, 0, sx * 10), M)
                k.box((.020, .16, .030), (sx * .172, .28, z + 1.22), "Red", bevel=.006)
            k.box((.36, .06, .040), (0, -.02, z + 1.335), M, bevel=.010)
        for sx in (1, -1):  # satchels
            with k.kind("gear", join=True), k.at((sx * .265, .12, z + 1.12), 0, sx * 6, 0):
                k.box((.13, .36, .27), (0, 0, 0), "Leather", bevel=.034)
                k.box((.145, .37, .11), (0, 0, .09), "Leather", bevel=.026)
                for y in (-.10, .10):
                    k.box((.155, .034, .285), (0, y, 0), S, bevel=.008)
                    k.box((.020, .048, .044), (sx * .078, y, .045), M, bevel=.006)
                k.box((.010, .11, .08), (sx * .074, 0, -.05), "Paper", bevel=.003)
        with k.kind("gear", join=True):  # parcels and a pennant pole
            k.box((.28, .28, .20), (0, .17, z + 1.44), "Wood", (0, 0, 8), .020)
            for y in (-.07, .07):
                k.box((.290, .030, .21), (-y * .1, .17 + y, z + 1.44), S, (0, 0, 8), .006)
            k.box((.20, .19, .14), (.02, .17, z + 1.61), "Paper", (0, 0, -14), .016)
            k.box((.205, .030, .145), (.02, .17, z + 1.61), "Red", (0, 0, -14), .005)
            k.cyl(.012, .009, .74, (-.13, .32, z + 1.28), S, seg=12)
            k.ball(.022, (-.13, .32, z + 2.03), M)
        k.chain("flag", [(-.13, .33, z + 1.93), (-.15, .47, z + 1.92), (-.17, .61, z + 1.90)], "barrel")
        with k.on("flag"), k.kind("cloth", (-.13, .33, z + 1.93), True):
            k.drape([[(-.13 - .06 * t + .018 * math.sin(t * 7), .33 + .40 * t, z + 1.93 + u * (.085 - .06 * t) - .03 * t) for u in (-1, -.5, 0, .5, 1)] for t in (i / 9 for i in range(10))], "Team", .022)
        for sx in (1, -1):
            jet(k, (sx * .10, .42, z + 1.06), .56, (-120, 0, 0), M)
    pts = [(0, -.22, z + 1.24), (0, -.34, z + 1.40), (0, -.41, z + 1.56), (0, -.46, z + 1.72)]
    k.chain("neck", pts[:3], "barrel")
    with k.on("neck"), k.kind("mount", join=True):
        k.tube(pts, [.075, .065, .058, .052], D, 20)
        for i in range(5):
            t = i / 4
            p = on_line(pts, t)
            with k.along(p, p + Vector((0, -.26, .46))):
                k.box((.175 - .05 * t, .195 - .06 * t, .060), (0, 0, 0), "Team" if i % 2 else M, bevel=.014, taper=.88)
                k.plate([(.07 - .02 * t, -.02), (.16 - .03 * t, .02), (.20 - .04 * t, .11), (.07 - .02 * t, .035)], .018, A, (0, 0, 0), (0, 0, 90), .004)
    k.bone("mhead", (0, -.46, z + 1.72), "neck.2")
    k.bone("mjaw", (0, -.52, z + 1.65), "mhead")
    prow(k, (0, -.49, z + 1.75), .76, 18)
    for i, sx in SIDES:
        hip = Vector((sx * .165, .08, z + 1.04))
        foot = Vector((sx * .23, -.06 - .13 * sx, z + .10))
        heel = foot + Vector((0, .20, .30))
        j = ik(hip, heel, .33, (0, -1, .1))
        for n, p, q in (("q%d" % i, hip, "barrel"), ("q%db" % i, j, "q%d" % i), ("q%dc" % i, heel, "q%db" % i)):
            k.bone(n, p, q)
        with k.on("q%d" % i), k.kind("legs", hip, True):
            servo(k, hip, .085, .060, S, M)
            with k.along(hip, j) as ln:
                k.cyl(.036, .034, ln, (0, 0, 0), D, seg=18)
                k.box((.105, .140, ln * .66), (0, 0, ln * .50), "Team", bevel=.022, taper=(.8, .74))
                panel(k, cutout(.036, .028, -ln * .22, ln * .22, .012), .026, A, (0, -.066, ln * .46), (-4, 0, 0), .66)
        with k.on("q%db" % i), k.kind("legs", j, True):
            servo(k, j, .058, .056, S, M)
            with k.along(j, heel) as ln:
                k.cyl(.032, .028, ln, (0, 0, 0), D, seg=18)
                k.box((.080, .090, ln * .60), (0, 0, ln * .52), M, bevel=.016, taper=.80)
                piston(k, (0, -.062, ln * .16), (0, -.054, ln * .92), .016)
        with k.on("q%dc" % i), k.kind("legs", heel, True):
            servo(k, heel, .044, .046, S, T)
            with k.along(heel, foot) as ln:
                k.box((.066, .075, ln * .84), (0, 0, ln * .48), "Team", bevel=.014, taper=.86)
                k.box((.014, .012, ln * .44), (0, -.044, ln * .46), G, bevel=.003)
            for q in (-26, 0, 26):  # toes
                with k.at(foot, 0, 0, q):
                    k.plate([(-.20, -.095), (-.02, -.095), (.03, -.03), (.0, .035), (-.06, .0)], .044, M, (0, 0, 0), (0, 0, 90), .010)
            k.plate([(-.02, -.09), (.12, -.095), (.06, -.02), (-.02, .02)], .050, S, foot, (0, 0, 90), .010)
    k.acts["attack keys"] = [(.17, {"barrel@": (0, .10, -.08), "barrel": (-8, 0, 0), "neck": (-26, 0, 0), "mjaw": (22, 0, 0)}, "out"), (.34, {"barrel@": (0, -.14, -.10), "barrel": (14, 0, 0), "neck": (44, 0, 0), "mhead": (-22, 0, 0), "mjaw": (34, 0, 0), "q0c@": (0, -.14, .0)}, "in"), (.42, {"mjaw": (-4, 0, 0), "neck": (46, 0, 0)}, "in"), (.56, {"barrel@": (0, -.12, -.08), "neck": (34, 0, 10), "q0c@": (0, -.14, 0)})]
    k.acts["skill keys"] = [(.20, {"barrel@": (0, .02, -.22), "neck": (18, 0, 0), "barrel": (6, 0, 0)}), (.45, {"whole@": (0, 0, .42), "barrel@": (0, 0, .06), "barrel": (-10, 0, 0), "neck": (-22, 0, 0), "q0c@": (0, -.16, .14), "q1c@": (0, .20, .10), "mjaw": (24, 0, 0)}, "out"), (.66, {"whole@": (0, 0, .40), "q0c@": (0, .16, .10), "q1c@": (0, -.16, .16), "neck": (-8, 0, 0)}), (.88, {"whole@": (0, 0, 0), "barrel@": (0, 0, -.18), "barrel": (6, 0, 0), "neck": (20, 0, 0), "q0c@": (0, 0, 0), "q1c@": (0, 0, 0)}, "in")]


@part_of("weapon")
def knight(k, role):
    if role == "supporter":
        return courier(k)
    z = big_plinth(k, 1, 2)
    k.voxel, k.budget = .009, 38000
    ground(k, z, .72, 1.72)
    seat = strider(k, z, role)
    b = pilot(k, seat, role)
    w = b.w
    if role == "archer":  # Rail Strider: the gun is as long as the machine
        k.acts.update(attack="shoot", skill="barrage")
        r, l = b.hand(0, .10, -.40, -.12), b.hand(1, .06, -.42, -.18)
        arm(k, b, 0, r, None, (1, 0, 0))
        arm(k, b, 1, l, None, (1, 0, 0))
        for i, p in ((0, r), (1, l)):  # firing levers
            with k.on("hand%d" % i), k.kind("weapon", join=True):
                k.cyl(.016, .016, .16, p + Vector((-.08, 0, 0)), S, (0, 90, 0), 14)
                k.cyl(.022, .022, .03, p + Vector(((.08, -.11)[i], 0, 0)), "Red", (0, 90, 0), 16, .004)
        c = Vector((.40, .02, z + 1.42))
        k.bone("gun", c, "barrel")
        k.bone("bore", c, "gun")
        with k.on("barrel"), k.kind("gear", join=True):
            k.tube([(.17, .30, z + 1.06), (.30, .24, z + 1.18), c], [.070, .064, .060], S, 20)
            piston(k, (.20, .62, z + 1.10), c + Vector((.0, .30, -.04)), .030)
        with k.on("gun"), k.kind("weapon", join=True), k.at(c):
            servo(k, (0, 0, 0), .10, .11, S, M)
            k.box((.200, .62, .220), (0, .26, .02), "Team", bevel=.036, taper=(.80, .94))
            k.box((.216, .070, .236), (0, -.04, .02), M, bevel=.016)
            k.box((.216, .060, .236), (0, .42, .02), S, bevel=.014)
            grille(k, (0, .575, .02), .12, .12, (0, 0, 180), 4, M)
            k.cyl(.034, .034, .26, (0, .22, .170), S, (90, 0, 0), 22, .006)
            lens(k, (0, -.055, .170), .028)
            for q in (.05, .19):
                k.box((.026, .040, .06), (0, q, .125), S, bevel=.006)
        with k.on("bore"), k.kind("weapon", join=True), k.at(c):
            for q in (1, -1):
                k.box((.085, 1.42, .046), (0, -.72, .02 + q * .070), T, bevel=.012)
            k.box((.034, 1.34, .070), (0, -.70, .02), G, bevel=.006)
            for i in range(7):
                k.box((.150 - .006 * i, .075, .236 - .008 * i), (0, -.20 - i * .185, .02), A if i % 2 else M, bevel=.020)
                k.box((.158 - .006 * i, .024, .08), (0, -.20 - i * .185, .02), S, bevel=.006)
        with k.on("barrel"):
            for sx in (1, -1):
                coil(k, (sx * .13, .98, z + 1.17), .36, .095, 4, (-10, sx * 10, 0))
            lightning(k, "arc0", (.20, 1.05, z + 1.58), (-.20, 1.05, z + 1.58), "barrel", .05, .010, 3)

        def fire(times):
            return lambda t, x: {"bore@": (0, max(.28 * hump(t, at, at + .04, at + .06, at + .34) for at in times), 0), "gun": (-6 * max(hump(t, at, at + .05, at + .08, at + .4) for at in times), 0, 0), "barrel@": (0, .10 * max(hump(t, at, at + .06, at + .1, at + .4) for at in times), 0)}
        also(k, "attack", fire((.33,)))
        also(k, "skill", fire((.44, .80)))
    elif role == "fighter":  # Rocket Strider: aimed, not steered
        k.acts.update(attack="joust", skill="whirl")
        with k.on("barrel"):
            for sx in (1, -1):
                with k.kind("gear", join=True), k.at((sx * .30, 1.02, z + 1.18), -84, 0, 0):
                    k.lathe([(.04, -.66), (.12, -.50), (.155, -.24), (.160, .16), (.130, .26)], "Team", seg=40)
                    k.lathe([(.10, .24), (.115, .30), (.155, .44), (.160, .48), (.136, .48), (.10, .32), (.05, .31)], S, seg=36)
                    for q in (-.26, .0, .15):
                        k.torus(.160, .014, (0, 0, q), M)
                    for i in range(3):
                        with k.at(rz=120 * i + (30 if sx > 0 else 90)):
                            k.plate([(.15, -.02), (.27, .20), (.28, .38), (.15, .24)], .026, A, bevel=.006)
                    k.lathe([(.094, .32), (.105, .44), (.070, .62), (.026, .80), (.003, .92)], G, seg=26)
                with k.kind("gear", join=True):
                    k.tube([(sx * .12, .90, z + 1.10), (sx * .22, .92, z + 1.16)], .050, S, 16)
        r, l = b.hand(0, .16, -.32, .02), b.hand(1, .10, -.42, -.18)
        aim = Vector((0, -.95, .30)).normalized()
        arm(k, b, 0, r, None, aim)
        arm(k, b, 1, l, None, (1, 0, 0))
        tip = r + aim * .42
        k.bone("drill", tip, "hand0")
        spin(k, "drill", "x", 0)
        with k.on("hand0"), k.kind("weapon", join=True), k.along(r, r + aim, (0, 0, 1)):
            k.lathe([(.03, -.62), (.050, -.58), (.046, -.30), (.034, -.10), (.034, .10), (.07, .16)], S, seg=26)
            for q in (-.56, -.34):
                k.torus(.052, .010, (0, 0, q), M)
            k.lathe([(.07, .14), (.125, .18), (.135, .24), (.128, .38), (.09, .41)], "Team", seg=34)
            k.torus(.133, .014, (0, 0, .22), M)
            for i in range(6):
                with k.at(rz=60 * i):
                    k.box((.024, .05, .10), (.128, 0, .31), A, bevel=.006)
        with k.on("drill"), k.kind("weapon", join=True), k.along(tip, tip + aim, (0, 0, 1)):
            k.lathe([(.08, -.02), (.130, .02), (.128, .06), (.085, .40), (.040, .72), (.004, 1.0)], T, seg=34)
            for turn in (0, 180):
                with k.at(rz=turn):
                    k.tube([(math.cos(t * 13) * (.136 * (1 - t) + .008), math.sin(t * 13) * (.136 * (1 - t) + .008), .04 + .90 * t) for t in (q / 26 for q in range(27))], [.024 * (1 - .7 * q / 26) for q in range(27)], M, 8)
        k.acts["spin"].remove(("drill", "x", 0))
        # the bit turns around the way it points, which no single axis does: two small turns
        also(k, "attack", lambda t, x: {"drill": tuple(math.degrees(v) for v in Quaternion(aim, math.tau * 4 * x * x * (3 - 2 * x)).to_euler())})
        also(k, "skill", lambda t, x: {"drill": tuple(math.degrees(v) for v in Quaternion(aim, math.tau * 6 * x * x * (3 - 2 * x)).to_euler())})
        also(k, "idle", lambda t, x: {"drill": tuple(math.degrees(v) for v in Quaternion(aim, math.tau * x).to_euler())})
    else:  # Magnet Strider: pulls the enemy out of line
        k.acts.update(attack="bash", skill="shield")
        r, l = b.hand(0, .10, -.40, -.12), b.hand(1, .04, -.40, -.20)
        arm(k, b, 0, r, None, (1, 0, 0))
        arm(k, b, 1, l, None, (0, 0, 1))
        with k.on("hand0"), k.kind("weapon", join=True):
            k.cyl(.016, .016, .20, r + Vector((0, 0, -.10)), S, seg=14)
            k.ball(.034, r + Vector((0, 0, .12)), "Red")
        with k.on("hand1"):
            slab(k, l + Vector((-.10, -.08, -.02)), .21, .36, (0, 0, -24))
        root, mid, tip = Vector((0, .84, z + 1.14)), Vector((0, 1.06, z + 1.86)), Vector((0, .34, z + 2.36))
        k.bone("crane", root, "barrel")
        k.bone("boom", mid, "crane")
        k.bone("hook", tip, "boom")
        for bone, p, q, mat in (("crane", root, mid, M), ("boom", mid, tip, "Team")):
            with k.on(bone), k.kind("weapon", join=True):
                servo(k, p, .100, .11, S, M)
                with k.along(p, q) as ln:
                    k.box((.135, .150, ln * .80), (0, 0, ln * .5), mat, bevel=.028, taper=.84)
                    for t in (.3, .7):
                        k.box((.150, .165, .034), (0, 0, ln * t), S, bevel=.009)
                    for s in (1, -1):
                        piston(k, (s * .085, .05, ln * .12), (s * .075, .05, ln * .90), .022)
        with k.on("hook"), k.kind("weapon", join=True):
            servo(k, tip, .075, .09, S, M)
            magnet(k, tip + Vector((0, -.36, -.12)), 1.16, (112, 0, 0))
        k.bone("pull", tip + Vector((0, -.80, -.30)), "hook")
        with k.on("pull"), k.kind("weapon", join=True):
            for i in range(3):
                k.torus(.11 + .055 * i, .008, tip + Vector((0, -.74 - i * .085, -.27 - i * .034)), G, (112, 0, 0))
        with k.on("barrel"):
            for sx in (1, -1):
                for y in (-.44, .92):
                    slab(k, (sx * .36, y, z + .98), .27, .26, (0, 0, sx * 90), False)
        also(k, "idle", lambda t, x: {"crane": (0, 0, 8 * math.sin(math.tau * x)), "boom": (3 * math.sin(math.tau * x * 2), 0, 0), "pull*": (.18 * math.sin(math.tau * x * 4),) * 3})
        also(k, "attack", lambda t, x: {"boom": (-16 * hump(t, .02, .18, .2, .34) + 34 * hump(t, .20, .34, .5, .9), 0, 0), "crane": (14 * hump(t, .20, .34, .5, .9), 0, 0), "pull*": (.5 * hump(t, .3, .36, .5, .7),) * 3})
        also(k, "skill", lambda t, x: {"boom": (-26 * hump(t, .1, .45, .9, 1.2), 0, 0), "pull*": (1.1 * hump(t, .35, .5, .9, 1.15) * (.8 + .2 * math.sin(t * 40)),) * 3, "pull": (0, 0, 0)})
    shoulders(k, b, role, 1.10 if role == "tanker" else 1.0)


def ground(k, z, x, y):
    """Hexagonal plates and scrap for the long and the big plinths."""
    size = .20 if k.voxel < .010 else .30
    with k.kind("base", join=True):
        for i in range(-6, 7):
            for j in range(-7, 8):
                px, py = (i + (j % 2) * .5) * size * 1.80, j * size * 1.56
                if abs(px) < x - .15 and abs(py) < y - .15 and abs(px) + abs(py) < x + y - .50:
                    k.cyl(size * .92, size * .86, .022, (px, py, z - .006), M if (i * 3 + j * 5) % 11 == 0 else S, (0, 0, 30), 6)
    dice = random.Random(int(x * 100 + y * 10))
    scrap(k, [(sx * (x - .12) * dice.uniform(.82, 1), y * dice.uniform(-.86, .86), z) for sx in (1, -1) for _ in range(6)], 1.2)


# --- The works

@part_of("head", True)
def parapet(k, x, y, z, hx, hy, n=(3, 3), s=.20):
    """Crenellated rim around a rectangle: the sign of the rook. z is the walkway."""
    k.box((hx * 2 + s * 1.25, hy * 2 + s * 1.25, s * .42), (x, y, z - s * .55), "Team", bevel=s * .10)
    k.box((hx * 2 + s * 1.45, hy * 2 + s * 1.45, s * .18), (x, y, z - s * .74), M, bevel=s * .05)
    for i in range(n[0]):
        for j in range(n[1]):
            if i in (0, n[0] - 1) or j in (0, n[1] - 1):
                px, py = x + hx * (2 * i / (n[0] - 1) - 1), y + hy * (2 * j / (n[1] - 1) - 1)
                k.box((s * .82, s * .82, s * 1.0), (px, py, z + s * .08), "Team", bevel=s * .12)
                k.box((s * .56, s * .56, s * .12), (px, py, z + s * .60), A, bevel=s * .04)
    with k.cut():
        k.box((hx * 2 - s * .5, hy * 2 - s * .5, s * .5), (x, y, z - s * .22), D, bevel=.01)


@part_of("torso")
def recycler(k):
    """Recycler Unit: eats wrecks at the front, hands out parts at the back."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .0135, 52000
    ground(k, z, 1.72, 1.72)
    k.welds = True
    k.acts.update(body="vehicle", skill="unload")
    k.bone("hull", (0, .1, z + .62))
    tracks(k, "hull", z, 1.20, 1.46, .31, .46, (M, S, A))
    with k.on("hull"):
        with k.kind("torso", join=True):
            k.box((1.70, 2.30, .46), (0, .20, z + .72), M, bevel=.07, taper=(.94, .94))
            k.box((1.50, .60, .12), (0, -1.10, z + .42), S, (-14, 0, 0), .03)
            for sx in (1, -1):  # cheeks of the maw
                flank(k, sx, [(-.52, -.40), (.10, -.44), (.34, -.10), (.30, .46), (-.20, .52), (-.46, .24)], .16, "Team", (sx * .80, -1.06, z + .98), 0, .035, .78, 3)
                for zz in (.82, 1.24):
                    servo(k, (sx * .86, -1.16, z + zz), .12, .05, S, M)
                lens(k, (sx * .80, -1.50, z + 1.36), .075, (84, 0, sx * 6), M)
        k.bone("maw", (0, -.80, z + 1.56), "hull")
        with k.on("maw"), k.kind("head", join=True):  # upper jaw
            k.box((1.42, .56, .20), (0, -1.10, z + 1.54), "Team", (8, 0, 0), .045, (.92, .85))
            k.box((1.46, .10, .10), (0, -1.36, z + 1.46), M, (8, 0, 0), .022)
            for i in range(7):
                k.cyl(.060, .010, .16, ((i - 3) * .20, -1.35, z + 1.44), T, (188, 0, 0), 5)
        for q, zz in enumerate((.82, 1.24)):  # crushing rollers
            c = Vector((0, -1.16, z + zz))
            k.bone("roller%d" % q, c, "hull")
            with k.on("roller%d" % q), k.kind("weapon", c, True), k.at(c, 0, 90, 0):
                k.cyl(.125, .125, 1.44, (0, 0, -.72), S, seg=36)
                for i in range(8):
                    for t in range(6):
                        a = math.tau * (t + (i % 2) * .5) / 6
                        with k.at((math.cos(a) * .115, math.sin(a) * .115, -.62 + i * .177), 0, 90, math.degrees(a)):
                            k.cyl(.058, .012, .12, (0, 0, 0), T, (0, 0, 0), 5)
                for i in range(5):
                    k.torus(.128, .012, (0, 0, -.70 + i * .35), M)
        with k.kind("torso", join=True):  # hopper
            with k.at((0, -.14, z + .92), 0, 0, 0):
                rows = []
                for hx, hy, zz in ((.44, .40, 0), (.56, .50, .16), (.80, .70, .52), (.82, .72, .60)):
                    rows.append([(math.copysign(abs(math.cos(a)) ** .45, math.cos(a)) * hx, math.copysign(abs(math.sin(a)) ** .45, math.sin(a)) * hy, zz) for a in (math.tau * i / 40 for i in range(41))])
                k.drape([list(reversed(r)) for r in rows], "Team", .060)
                k.line(rows[-1], .040, M, closed=True)
                for i in range(8):
                    a = math.tau * (i + .5) / 8
                    x, y = (math.copysign(abs(math.cos(a)) ** .45, math.cos(a)) * .74, math.copysign(abs(math.sin(a)) ** .45, math.sin(a)) * .64)
                    k.line([(x * .66, y * .68, .10), (x, y, .46)], .034, A)
                k.box((1.0, .9, .10), (0, 0, .16), D, bevel=.02)
        with k.kind("gear", join=True):  # what is in it
            dice = random.Random(4)
            for i in range(9):
                x, y = dice.uniform(-.46, .46), dice.uniform(-.40, .36) - .14
                r = (dice.uniform(-50, 50), dice.uniform(-50, 50), dice.uniform(0, 180))
                if i % 3 == 0:
                    k.gear(.24, .07, (x, y, z + 1.42), (M, T)[i % 2], r, 11)
                elif i % 3 == 1:
                    k.box((.28, .24, .10), (x, y, z + 1.44), ("Team", A)[i % 2], r, .024)
                else:
                    k.cyl(.075, .075, .42, (x, y, z + 1.32), (T, "Red")[i % 2], r, 20, .012)
            k.box((1.10, .96, .24), (0, -.14, z + 1.26), S, bevel=.06)
        with k.kind("torso", join=True):  # the keep
            k.box((.96, .74, 1.02), (0, 1.02, z + 1.42), "Team", taper=.92, bevel=.055)
            for sx in (1, -1):
                k.box((.12, .80, .96), (sx * .40, 1.02, z + 1.40), A, (0, sx * -2, 0), .025)
                with k.cut():
                    k.box((.2, .34, .14), (sx * .46, 1.00, z + 1.66), D, bevel=.02)
            grille(k, (0, .665, z + 1.40), .44, .20, (0, 0, 0), 4, M)
            lens(k, (0, .650, z + 1.72), .095, ring=M)
        parapet(k, 0, 1.02, z + 2.10, .36, .27, (3, 3), .20)
        with k.kind("gear", join=True):
            for sx in (1, -1):
                k.tube([(sx * .62, 1.22, z + .92), (sx * .64, 1.26, z + 1.40), (sx * .66, 1.34, z + 1.96)], [.075, .078, .078], T, 24)
                for q in (.3, .55, .8):
                    k.torus(.088, .017, (sx * (.62 + .04 * q), 1.22 + .10 * q, z + .92 + 1.04 * q), M, (-6, 0, 0))
                with k.cut():
                    k.cyl(.056, .056, .3, (sx * .66, 1.34, z + 1.84), D, (-6, 0, 0), 22)
            k.box((.74, .32, .16), (0, 1.50, z + .84), A, (18, 0, 0), .03)  # chute
            for i in range(3):
                k.gear(.09, .04, (-.22 + i * .22, 1.52 + .03 * i, z + .95), (M, T, M)[i], (70, 20 * i, 0), 9)
        root, mid, tip = Vector((-.74, .86, z + 1.10)), Vector((-1.02, .60, z + 2.16)), Vector((-.70, -.62, z + 2.46))
        k.bone("crane", root, "hull")
        with k.on("crane"), k.kind("arm", root, True):
            k.lathe([(.20, -.20), (.21, -.12), (.17, -.04), (.13, .0)], S, root, seg=36)
            for p, q, mat in ((root, mid, M), (mid, tip, "Team")):
                with k.along(p, q) as ln:
                    k.box((.17, .19, ln * .86), (0, 0, ln * .5), mat, bevel=.034, taper=.84)
                    for t in (.25, .5, .75):
                        k.box((.185, .20, .036), (0, 0, ln * t), S, bevel=.010)
                    piston(k, (.0, .12, ln * .10), (0, .11, ln * .88), .034)
            for p in (root + Vector((0, 0, .06)), mid, tip):
                servo(k, p, .125, .13, S, M)
        k.bone("hook", tip - Vector((0, 0, .08)), "crane")
        with k.on("hook"), k.kind("weapon", join=True):
            cable(k, [tip, tip - Vector((0, 0, .30))], .022)
            claw(k, tip - Vector((0, 0, .36)), 1.5, (0, 0, -1), 4, M, (0, -1, 0))
    k.acts["attack keys"] = [(.18, {"hull@": (0, .18, 0), "hull": (-3, 0, 0), "maw": (-34, 0, 0)}, "out"), (.34, {"hull@": (0, -.26, .02), "hull": (4, 0, 0), "maw": (-30, 0, 0), "crane": (0, 0, 12)}, "in"), (.42, {"maw": (12, 0, 0), "hull@": (0, -.26, 0)}, "in"), (.58, {"hull@": (0, -.16, 0), "maw": (-10, 0, 0)}), (.70, {"maw": (8, 0, 0)}, "in")]
    also(k, "idle", lambda t, x: {"roller0": (360 * x, 0, 0), "roller1": (-360 * x, 0, 0), "maw": (-3 - 3 * math.sin(math.tau * x * 2), 0, 0)})
    for what in ("attack", "skill"):
        also(k, what, lambda t, x: {"roller0": (1080 * x * x * (3 - 2 * x), 0, 0), "roller1": (-1080 * x * x * (3 - 2 * x), 0, 0)})


@part_of("torso")
def missile_tower(k):
    """Missile Tower: tall, thin and full."""
    z = plinth(k, .76)
    deck(k, z, .76)
    k.budget = 32000
    k.acts.update(body="rooted")
    k.bone("hull", (0, 0, z + .60))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        c, s = math.cos(a), math.sin(a)
        hip, foot = Vector((c * .22, s * .22, z + .60)), Vector((c * .56, s * .56, z + .10))
        j = ik(hip, foot, .34, (c, s, 1.6))
        for n, p, q in (("q%d" % i, hip, "hull"), ("q%db" % i, j, "q%d" % i), ("q%dc" % i, foot, "q%db" % i)):
            k.bone(n, p, q)
        with k.on("q%d" % i), k.kind("legs", hip, True), k.along(hip, j, (0, 0, 1)) as ln:
            k.cyl(.034, .034, ln, (0, 0, 0), D, seg=18)
            k.box((.100, .110, ln * .74), (0, 0, ln * .52), M, bevel=.020, taper=.88)
        with k.on("q%db" % i), k.kind("legs", j, True):
            with k.along(j, foot, (c, s, 0)) as ln:
                servo(k, (0, 0, 0), .066, .064, S, M)
                k.cyl(.032, .030, ln, (0, 0, 0), D, seg=18)
                k.box((.104, .110, ln * .66), (0, -.006, ln * .50), "Team", bevel=.022, taper=.74)
                k.box((.016, .014, ln * .34), (0, -.064, ln * .46), G, bevel=.003)
        with k.on("q%dc" % i), k.kind("legs", foot, True), k.at(foot):
            k.ball(.046, (0, 0, 0), S)
            k.lathe([(.108, -.10), (.112, -.074), (.080, -.044), (.040, -.01)], S, seg=26)
            k.torus(.106, .010, (0, 0, -.070), M)
    with k.on("hull"):
        with k.kind("body", join=True):
            k.lathe([(.12, z + .30), (.22, z + .38), (.30, z + .50), (.31, z + .64), (.26, z + .72), (.18, z + .74)], S, seg=48)
            k.torus(.305, .020, (0, 0, z + .58), M)
            k.lathe([(.06, z + .22), (.12, z + .26), (.14, z + .34)], G, seg=30)
            for i in range(4):
                with k.at((0, 0, z + .56), rz=90 * i):
                    lens(k, (0, -.29, 0), .030)
        with k.kind("torso", join=True):  # shaft
            k.box((.36, .36, .70), (0, 0, z + 1.06), "Team", taper=.90, bevel=.045)
            for i in range(4):
                with k.at((0, 0, z), rz=90 * i):
                    k.box((.060, .060, .72), (.165, -.165, 1.06), M, (2, 2, 0), .014)
                    if i % 2 == 0:
                        with k.cut():
                            for q in range(3):
                                k.cyl(.054, .054, .20, (0, -.10, .84 + q * .20), D, (90, 0, 0), 22)
                    else:
                        panel(k, cutout(.10, .09, .78, 1.34, .03), .030, A, (0, -.175, 0), (-2, 0, 0), .72, 4)
            k.box((.42, .42, .050), (0, 0, z + .74), M, bevel=.012)
            for sx in (1, -1):
                cable(k, [(sx * .10, .19, z + .70), (sx * .16, .26, z + .90), (sx * .12, .24, z + 1.20), (sx * .06, .18, z + 1.38)], .020)
        stored = []
        for f in range(2):
            for q in range(3):
                y = -.17 if f == 0 else .17
                n = k.bone("shaft%d" % len(stored), (0, y, z + .84 + q * .20), "hull")
                stored.append(n)
                with k.on(n), k.kind("gear", join=True):
                    missile(k, (0, y * .35, z + .84 + q * .20), .84, (90 if f == 0 else -90, 0, 0))
    k.bone("tower", (0, 0, z + 1.42), "hull")
    with k.on("tower"):
        with k.kind("torso", join=True):
            k.lathe([(.18, z + 1.38), (.26, z + 1.41), (.27, z + 1.47), (.20, z + 1.52)], S, seg=44)
            k.torus(.266, .014, (0, 0, z + 1.44), M)
            k.box((.30, .30, .40), (0, .01, z + 1.72), S, bevel=.040)
            k.box((.24, .08, .28), (0, -.15, z + 1.74), "Team", (-4, 0, 0), .024)
            lens(k, (0, -.200, z + 1.78), .062, ring=M)
            for sx in (1, -1):
                lens(k, (sx * .078, -.190, z + 1.66), .018, ring=T)
            servo(k, (0, .02, z + 1.76), .085, .23, S, M)
            grille(k, (0, .165, z + 1.72), .16, .18, (0, 0, 180), 4, M)
        with k.at((0, .01, z + 1.95)):
            crest(k, "rook", "Team", 1.0, M)
        names = []
        for i, sx in SIDES:
            c = Vector((sx * .385, -.02, z + 1.78))
            k.bone("rack%d" % i, Vector((sx * .22, .02, z + 1.76)), "tower")
            names.append(rack(k, c, 2, 3, "miss%d_" % i, "rack%d" % i, .98, -10))
        with k.kind("gear", join=True):  # radar
            k.cyl(.010, .008, .34, (.0, .18, z + 1.86), S, seg=12)
        k.bone("dish", (0, .18, z + 2.20), "tower")
        spin(k, "dish", "z", 1)
        with k.on("dish"), k.kind("gear", join=True), k.at((0, .18, z + 2.20), 62, 0, 0):
            k.lathe([(.02, 0), (.07, .02), (.115, .070), (.120, .082), (.104, .078), (.055, .044), (.02, .034)], A, seg=32)
            k.torus(.117, .008, (0, 0, .076), M)
            k.ball(.018, (0, 0, .115), G)
    order = [n for pair in zip(*names) for n in pair]
    launch(k, "attack", order[-2:], .33, .09, (0, -2.2, .45))
    launch(k, "skill", order, .42, .045, (0, -1.9, 1.0))
    launch(k, "skill", stored[:3], .60, .08, (0, -2.0, .2))
    tilt = lambda q: {"rack0": (-24 * q, 0, 0), "rack1": (-24 * q, 0, 0)}
    also(k, "skill", lambda t, x: tilt(hump(t, .08, .36, .95, 1.22)))
    k.acts["attack keys"] = [(.20, {"hull@": (0, 0, -.05), "tower": (4, 0, 0)}), (.33, {"tower": (4, 0, 0), "hull@": (0, 0, -.05)}), (.40, {"tower": (-7, 0, 0), "hull@": (0, .05, -.02), "hull": (-2, 0, 0)}, "out"), (.52, {"tower": (-6, 0, 0)}), (.70, {"tower": (1, 0, 0), "hull@": (0, 0, 0)})]
    k.acts["skill keys"] = [(.24, {"hull@": (0, 0, -.12), "tower": (0, 0, 0)}), (.42, {"hull@": (0, 0, .07), "tower": (-4, 0, -10)}, "out"), (.70, {"hull@": (0, .02, .05), "tower": (-6, 0, 10)}), (.95, {"hull@": (0, 0, .06), "tower": (-3, 0, 0)})]


def golem_limb(k, a, b, r0, r1, mat=M, front="Team"):
    """Thick limb of a giant: rod, boxed armour, front plate and two pistons."""
    with k.along(a, b) as ln:
        k.cyl(r0 * .52, r1 * .52, ln, (0, 0, 0), D, seg=24)
        k.box((r0 * 1.5, r0 * 1.6, ln * .62), (0, 0, ln * .52), mat, bevel=r0 * .22, taper=(r1 / r0 * .96, r1 / r0 * .96))
        for q in (.30, .74):
            k.box((r0 * 1.66, r0 * 1.76, .045), (0, 0, ln * q), S, bevel=.012)
        panel(k, cutout(r0 * .58, r1 * .54, -ln * .25, ln * .25, r0 * .18), .050, front, (0, -r0 * .84, ln * .52), (0, 0, 0), .72, 4, .014)
        for s in (1, -1):
            piston(k, (s * r0 * .70, r0 * .66, ln * .06), (s * r1 * .66, r0 * .60, ln * .94), r0 * .15)


def golem(k, z, w, h, reach, shoulder, thick, **more):
    """Skeleton and legs of the two giants. Returns the body."""
    b = Body(k, z, w, h, **more)
    b.sh = [Vector((sx * reach, .0, z + shoulder)) for _, sx in SIDES]
    for i, sx in SIDES:
        hip = b.hips[i] + Vector((sx * thick * .5, 0, 0))
        ankle = b.feet[i] + Vector((0, .05, .22))
        knee = ik(hip, ankle, (hip - ankle).length * .54, (sx * .3, -1, 0))
        k.bone("leg%d" % i, hip, "hips")
        k.bone("shin%d" % i, knee, "leg%d" % i)
        k.bone("foot%d" % i, ankle, "shin%d" % i)
        with k.on("leg%d" % i), k.kind("legs", hip, True):
            servo(k, hip, thick * 1.0, thick * .95, S, M)
            golem_limb(k, hip, knee, thick * .95, thick * .82)
        with k.on("shin%d" % i), k.kind("legs", knee, True):
            servo(k, knee, thick * .82, thick * .98, S, M)
            golem_limb(k, knee, ankle, thick * .95, thick * 1.12, "Team", A)
            with k.along(knee, ankle):
                panel(k, [(-thick * .62, -.02), (0, -thick * .8), (thick * .62, -.02), (thick * .5, thick * .62), (-thick * .5, thick * .62)], .075, "Team", (0, -thick * .98, 0), (-5, 0, 0), .66, 0, .018)
        with k.on("foot%d" % i), k.kind("legs", ankle, True), k.at(b.feet[i], 0, 0, -sx * 5):
            f = thick / .20
            servo(k, (0, .05, .22), thick * .55, thick * .80, S, T)
            k.box((.44 * f, .66 * f, .070), (0, -.05, .035), D, bevel=.018)
            k.box((.40 * f, .38 * f, .17), (0, -.01, .145), "Team", bevel=.045, taper=(.76, .66))
            for q in (-1, 0, 1):
                k.plate([(-.20, 0), (.10, 0), (.10, .13), (-.05, .13), (-.20, .055)], .115 * f, M, (q * .135 * f, -.24 * f, .055), (0, 0, 90), .020)
            k.plate([(-.06, 0), (.14, 0), (.09, .12), (-.05, .16)], .20 * f, S, (0, .22 * f, .055), (0, 0, 90), .020)
    with k.on("hips"), k.kind("body", join=True):
        k.box((w * .40, thick * 2.5, .26), b.hip + Vector((0, 0, .0)), S, bevel=.055)
        panel(k, [(-.17, .14), (-.18, -.02), (-.08, -.26), (.08, -.26), (.18, -.02), (.17, .14)], .08, "Team", b.hip + Vector((0, -thick * 1.32, 0)), (4, 0, 0), .72, 0, .020)
        k.box((.24, .08, .09), b.hip + Vector((0, -thick * 1.42, .10)), M, bevel=.02)
    return b


@part_of("torso")
def piston_golem(k):
    """Piston Golem: two steam hammers with a tower between them."""
    z = big_plinth(k, 2, 2)
    k.voxel, k.budget = .013, 52000
    ground(k, z, 1.72, 1.72)
    k.welds = True
    k.acts.update(body="biped", attack="smash", skill="slam", scale=1.7)
    b = golem(k, z, 2.30, 2.10, 1.02, 2.12, .225, lean=9, crouch=.30, spread=.27, step=.09)
    c = Vector((0, -.06, z + 1.86))
    with k.on("chest"):
        with k.kind("body", join=True):
            for i in range(4):
                k.box((.82 - .02 * i, .62, .095), b.hip + Vector((0, -.012 * i, .16 + i * .10)), M if i % 2 else S, bevel=.026)
            for sx in (1, -1):
                piston(k, b.hip + Vector((sx * .46, .02, .06)), c + Vector((sx * .56, .02, -.10)), .060)
        with k.kind("torso", join=True), k.at(c, b.lean):
            k.box((1.34, .92, .78), (0, .06, .06), S, bevel=.11, taper=(1.12, 1.02))
            grille(k, (0, -.425, -.24), .52, .16, (4, 0, 0), 4, T)
            k.gear(.34, .10, (0, -.44, .10), M, teeth=16)
            k.lathe([(.25, 0), (.26, .05), (.21, .09), (.175, .06)], S, (0, -.47, .10), (90, 0, 0), 48)
        with k.kind("sac"), k.at(c, b.lean):
            k.lathe([(.18, 0), (.17, .05), (.08, .085), (.01, .095)], G, (0, -.50, .10), (90, 0, 0), 40)
        for i, sx in SIDES:  # bonnets of two lorries
            k.bone("plate%d" % i, c + Vector((sx * .74, -.30, .10)), "chest")
            with k.on("plate%d" % i), k.kind("torso", join=True), k.at(c, b.lean):
                pts = [(sx * x, zz) for x, zz in ((.30, -.26), (.56, -.34), (.78, -.10), (.80, .28), (.62, .42), (.24, .44), (.22, .32), (.36, .18), (.38, -.04))]
                panel(k, pts, .22, "Team", (0, -.42, .06), (-4, 0, sx * 7), 0, 0, .030)
                lens(k, (sx * .60, -.52, -.12), .060, (90, 0, sx * 7), M)
                for q in range(3):
                    k.box((.24, .05, .030), (sx * .60, -.555, .16 + q * .07), S, (0, 0, sx * 7), .008)
        with k.kind("gear", join=True), k.at(c, b.lean):  # boiler and chimneys
            k.box((.86, .30, .62), (0, .62, .04), S, bevel=.06)
            k.cyl(.23, .23, .96, (-.48, .78, .0), "Team", (0, 90, 0), 44, .035)
            for x in (-.34, 0, .34):
                k.torus(.235, .024, (x, .78, .0), M, (0, 90, 0))
            for sx in (1, -1):
                k.tube([(sx * .32, .72, .16), (sx * .36, .76, .50), (sx * .42, .82, 1.02)], [.095, .098, .10], T, 28)
                for q in (.35, .60, .85):
                    k.torus(.114, .022, (sx * (.32 + .10 * q), .72 + .10 * q, .16 + .86 * q), M, (-6, sx * 6, 0))
                with k.cut():
                    k.cyl(.070, .070, .4, (sx * .41, .81, .84), D, (-6, sx * 6, 0), 26)
                k.cyl(.068, .068, .03, (sx * .413, .812, .90), G, (-6, sx * 6, 0), 24)
    n = c + Vector((0, -.16, .52))
    with k.on("head"), k.at(n):  # a gatehouse for a head
        with k.kind("head", join=True):
            k.cyl(.17, .17, .16, (0, .02, -.12), D, seg=30)
            k.box((.54, .52, .34), (0, 0, .18), "Team", bevel=.045, taper=(.92, .92))
            k.box((.60, .56, .070), (0, 0, .035), M, bevel=.018)
            k.box((.44, .10, .10), (0, -.255, .30), S, (14, 0, 0), .024)
            with k.cut():
                k.box((.36, .12, .070), (0, -.27, .215), D, bevel=.010)
                for i in range(5):
                    k.box((.030, .10, .070), ((i - 2) * .060, -.27, .095), D, bevel=0)
            for sx in (1, -1):
                k.box((.150, .03, .050), (sx * .088, -.232, .215), G, (0, sx * -9, 0), .008)
                servo(k, (sx * .27, .02, .17), .085, .05, S, M)
        parapet(k, 0, 0, .49, .185, .175, (3, 3), .15)
    for i, sx in SIDES:
        sh, hand = b.sh[i], Vector((sx * 1.34, -.66, z + 1.16))
        el = ik(sh, hand, .62, (sx, .6, -.3))
        k.bone("arm%d" % i, sh, "chest")
        k.bone("fore%d" % i, el, "arm%d" % i)
        k.bone("hand%d" % i, hand, "fore%d" % i)
        k.bone("pad%d" % i, sh, "arm%d" % i)
        d = (hand - el).normalized()
        k.bone("ram%d" % i, hand, "hand%d" % i)
        with k.on("arm%d" % i), k.kind("arm", sh, True):
            k.ball(.25, sh, S)
            k.cyl(.13, .13, .36, sh - Vector((sx * .40, 0, 0)), D, (0, 90 * sx, 0), 30)
            golem_limb(k, sh, el, .20, .18)
        with k.on("pad%d" % i), k.at(sh, 0, sx * 10):
            with k.kind("shoulder", join=True):
                k.box((.62, .72, .34), (sx * .09, 0, .15), "Team", bevel=.070, taper=(.72, .80))
                k.box((.67, .77, .080), (sx * .09, 0, -.02), M, bevel=.022)
                k.box((.30, .38, .050), (sx * .08, 0, .33), A, bevel=.016)
                for y in (-.28, .28):
                    bolt(k, (sx * .385, y, .06), .030, (0, 76 * sx, 0))
        tyre(k, sh + Vector((sx * .49, 0, .0)), .25, .17, "pad%d" % i)
        with k.on("fore%d" % i), k.kind("arm", el, True):
            servo(k, el, .19, .21, S, M)
            with k.along(el, hand, (0, 0, 1)) as ln:
                k.lathe([(.13, .10), (.215, .16), (.225, .24), (.225, ln - .04), (.19, ln + .02)], "Team", seg=44)
                for q in (.24, .55, .86):
                    k.torus(.226, .024, (0, 0, .12 + (ln - .14) * q), M)
                for q in range(4):
                    with k.at(rz=90 * q + 45):
                        k.box((.050, .10, ln * .44), (.222, 0, .16 + ln * .32), A, bevel=.014)
                        k.box((.016, .030, ln * .30), (.250, 0, .16 + ln * .32), G, bevel=.004)
        with k.on("ram%d" % i), k.kind("weapon", el, True), k.along(hand, hand + d, (0, 0, 1)):
            k.cyl(.115, .115, .34, (0, 0, -.12), T, seg=34)
            for q in range(4):
                a = math.tau * (q + .5) / 4
                k.cyl(.034, .034, .36, (math.cos(a) * .155, math.sin(a) * .155, -.14), T, seg=18)
            k.box((.54, .54, .30), (0, 0, .34), "Team", bevel=.070)
            k.box((.59, .59, .080), (0, 0, .235), M, bevel=.022)
            k.box((.57, .57, .070), (0, 0, .46), S, bevel=.022)
            for x in (-.15, 0, .15):
                for y in (-.15, 0, .15):
                    k.box((.110, .110, .080), (x, y, .52), T, bevel=.022, taper=.72)
        for what, at, off in (("attack", .33, .62), ("skill", .44, .88)):
            also(k, what, lambda t, x, i=i, d=d, at=at, off=off: {"ram%d@" % i: tuple(d * (-.05 * hump(t, .08, at - .08, at - .06, at) + .17 * hump(t, at - .05, at + .01, at + .12, off)))})
    also(k, "skill", lambda t, x: {n: v for i, sx in SIDES for n, v in (("plate%d" % i, (0, 0, sx * 34 * hump(t, .14, .40, .92, 1.22))), ("pad%d@" % i, (sx * .03 * hump(t, .14, .40, .92, 1.22), 0, .06 * hump(t, .14, .40, .92, 1.22))))})


@part_of("torso")
def bulkhead(k):
    """Bulkhead Golem: a vault door that walks."""
    z = big_plinth(k, 2, 1)
    k.voxel, k.budget = .011, 46000
    ground(k, z, 1.70, .72)
    k.welds = True
    k.acts.update(body="biped", attack="shove", skill="shield", scale=1.3)
    b = golem(k, z, 2.10, 1.45, 1.36, 1.56, .175, lean=3, crouch=.20, spread=.32, step=.04)
    m = Vector((0, .10, z + 1.42))
    with k.on("chest"):
        with k.kind("torso", join=True), k.at(m):  # the wall
            k.box((2.30, .38, 1.22), (0, .04, 0), S, bevel=.07)
            for sx in (1, -1):
                panel(k, [(sx * .64, -.56), (sx * 1.12, -.56), (sx * 1.18, -.44), (sx * 1.18, .44), (sx * 1.12, .56), (sx * .64, .56)], .12, "Team", (0, -.17, 0), line=.82, bolts=6, bevel=.026)
                for i in range(3):  # bolts that hold it in its frame
                    k.cyl(.062, .062, .22, (sx * 1.10, .02, -.38 + i * .38), T, (0, 90 * sx, 0), 24, .010)
                    k.torus(.066, .014, (sx * 1.18, .02, -.38 + i * .38), M, (0, 90, 0))
                grille(k, (sx * .90, -.235, -.30), .28, .16, (0, 0, 0), 4, M)
                lens(k, (sx * .90, -.240, .30), .075, ring=M)
            for zz in (.62, -.62):
                k.box((2.42, .48, .12), (0, .04, zz), M, bevel=.032)
                for i in range(9):
                    bolt(k, (-1.04 + i * .26, -.200, zz), .024)
            for sx in (1, -1):
                k.box((.16, .50, 1.30), (sx * .58, .02, 0), A, bevel=.030)
        with k.kind("gear", join=True), k.at(m):  # the machinery behind it
            k.box((1.30, .22, .90), (0, .30, 0), S, bevel=.05)
            for sx in (1, -1):
                k.tube([(sx * .52, .36, .20), (sx * .54, .38, .46), (sx * .56, .40, .92)], [.065, .068, .070], T, 22)
                for q in (.62, .78):
                    k.torus(.078, .015, (sx * .55, .39, q), M)
                with k.cut():
                    k.cyl(.048, .048, .3, (sx * .56, .40, .80), D, seg=20)
                piston(k, (sx * .20, .44, -.36), (sx * .20, .44, .36), .045)
            grille(k, (0, .415, .28), .26, .20, (0, 0, 180), 4, M)
        # the round door, on a hinge at its side
        k.bone("door", m + Vector((.52, -.20, 0)), "chest")
        k.bone("lock", m + Vector((0, -.34, 0)), "door")
        with k.kind("sac"), k.at(m):
            k.cyl(.40, .40, .05, (0, -.150, 0), G, (90, 0, 0), 44)
        with k.on("door"), k.kind("weapon", join=True), k.at(m, 90, 0, 0):
            k.lathe([(.50, .17), (.545, .19), (.555, .26), (.52, .32), (.44, .335), (.42, .30), (.18, .30)], M, seg=64)
            k.lathe([(.41, .28), (.40, .335), (.30, .355), (.16, .355)], "Team", seg=56)
            for i in range(10):
                a = math.tau * i / 10
                with k.at(rz=math.degrees(a)):
                    k.box((.13, .085, .070), (.485, 0, .325), T, bevel=.018)
            for i in range(20):
                a = math.tau * (i + .5) / 20
                k.cyl(.016, .013, .02, (math.cos(a) * .345, math.sin(a) * .345, .345), T, seg=6)
            for q in (.24, -.24):  # hinges
                k.box((.20, .11, .10), (.50, q, .24), S, bevel=.022)
        with k.on("lock"), k.kind("weapon", join=True), k.at(m, 90, 0, 0):  # wheel lock
            k.lathe([(.075, .34), (.080, .42), (.055, .44), (.050, .42)], S, seg=30)
            k.cyl(.050, .046, .03, (0, 0, .42), G, seg=26)
            k.torus(.215, .024, (0, 0, .400), M)
            for i in range(5):
                a = math.tau * i / 5
                k.line([(math.cos(a) * .06, math.sin(a) * .06, .395), (math.cos(a) * .26, math.sin(a) * .26, .400)], .017, T)
                k.ball(.027, (math.cos(a) * .27, math.sin(a) * .27, .400), "Red")
    with k.on("chest"):
        with k.kind("head", join=True), k.at(m):
            k.box((2.36, .44, .10), (0, .04, .73), "Team", bevel=.026)
            for i in range(7):
                k.box((.20, .34, .20), (-1.05 + i * .35, .04, .86), "Team", bevel=.032)
                k.box((.13, .24, .030), (-1.05 + i * .35, .04, .97), A, bevel=.010)
    for i, sx in SIDES:  # short arms with magnets
        sh, hand = b.sh[i], Vector((sx * 1.52, -.40, z + 1.02))
        el = ik(sh, hand, .37, (sx, .5, -.3))
        k.bone("arm%d" % i, sh, "chest")
        k.bone("fore%d" % i, el, "arm%d" % i)
        k.bone("hand%d" % i, hand, "fore%d" % i)
        with k.on("arm%d" % i), k.kind("arm", sh, True):
            servo(k, sh, .135, .13, S, M)
            golem_limb(k, sh, el, .115, .100)
            k.box((.26, .34, .14), sh + Vector((sx * .04, 0, .13)), "Team", (0, sx * 12, 0), .034, (.74, .8))
        with k.on("fore%d" % i), k.kind("arm", el, True):
            servo(k, el, .105, .11, S, M)
            golem_limb(k, el, hand, .115, .120, "Team", A)
        with k.on("hand%d" % i):
            magnet(k, hand + Vector((0, -.24, -.02)), .92, (86, 0, 0))
    also(k, "idle", lambda t, x: {"lock": (0, 30 * math.sin(math.tau * x), 0)})
    also(k, "attack", lambda t, x: {"lock": (0, 360 * x * x * (3 - 2 * x), 0)})
    also(k, "skill", lambda t, x: {"lock": (0, 720 * min(1, x * 1.4) ** 2 * (3 - 2 * min(1, x * 1.4)), 0), "door": (0, 0, 52 * hump(t, .30, .52, .86, 1.2))})
    k.acts["skill keys"] = [(.22, {"hips@": (0, .05, .03), "chest": (-6, 0, 0), "hand0@": (.02, .10, .10), "hand1@": (-.02, .10, .10)}, "out"), (.45, {"hips@": (0, -.05, -.10), "chest": (4, 0, 0), "hand0@": (.02, -.12, -.10), "hand1@": (-.02, -.12, -.10)}, "in"), (.95, {"hips@": (0, -.05, -.10), "chest": (4, 0, 0), "hand0@": (.02, -.12, -.10), "hand1@": (-.02, -.12, -.10)})]


def hero(k, base, role):
    if base == "rook":
        return {"supporter": recycler, "archer": missile_tower, "fighter": piston_golem, "tanker": bulkhead}[role](k)
    if base == "knight":
        return knight(k, role)
    foot_hero(k, base, role)


ALL = make_all(hero)
