"""Everything on the board that is not a chess piece or a standard hero."""
import dragon
import eldritch
from hero import *


def helling(k):
    k.cyl(.50, .46, .10, mat="Team", seg=10)
    k.cyl(.48, .48, .06, (0, 0, .06), "Ring", seg=10)
    z = .12
    for sx in (1, -1):
        for y, r in ((-.16, 0), (.24, 1)):
            k.tube([(sx * .14, y, z + .34), (sx * .38, y - .02, z + .44), (sx * .36, y - .10 + r * .16, z)], [.08, .06, .02], "EldMain")
    k.ball(.30, (0, .08, z + .40), "EldMain", 1, (.9, 1.15, .85))
    k.ball(.25, (0, -.22, z + .58), "EldAccent", 1)
    k.box((.30, .22, .07), (0, -.38, z + .47), "Bone", (16, 0, 0), .01)
    for i in range(4):
        k.cyl(.03, 0, .10, (-.10 + i * .067, -.45, z + .49), "Bone", seg=4)
    for sx in (1, -1):
        k.ball(.06, (sx * .11, -.40, z + .66), "EldGlow", 0)
        k.cyl(.055, 0, .28, (sx * .13, -.14, z + .76), "Bone", (-14, sx * 20, 0), 4)
    k.tube([(0, .36, z + .40), (0, .56, z + .52), (0, .58, z + .78)], [.08, .05, .01], "EldAccent")


def husk(k):
    k.cyl(.66, .60, .12, mat="Team", seg=10)
    k.cyl(.63, .63, .07, (0, 0, .07), "Ring", seg=10)
    z = .14
    for sx in (1, -1):
        k.tube([(sx * .24, .05, z + .50), (sx * .44, -.02, z + .30), (sx * .36, -.06, z)], [.18, .14, .13], "EldMain")
        k.tube([(sx * .36, -.05, z + .84), (sx * .62, -.16, z + .62), (sx * .54, -.46, z + .40)], [.15, .13, .12], "EldMain")
        k.box((.30, .30, .26), (sx * .52, -.48, z + .38), "Bone", bevel=.07)
        k.ball(.055, (sx * .10, -.44, z + .86), "EldGlow", 0)
    k.ball(.46, (0, .06, z + .72), "EldMain", 1, (1.05, .95, .9))
    for i in range(4):
        k.box((.90 - i * .15, .34, .10), (0, .34 - i * .12, z + .62 + i * .19), "Bone", (52 - i * 12, 0, 0), .04)
    k.ball(.21, (0, -.30, z + .80), "EldAccent", 1)
    k.box((.26, .14, .10), (0, -.44, z + .68), "Bone", bevel=.02)


def egg(k):
    z = plinth(k, .78)
    for i in range(16):
        a = math.tau * i / 16
        k.tube([(math.cos(a) * .58, math.sin(a) * .58, z + .06 + (i % 3) * .06), (math.cos(a + .5) * .64, math.sin(a + .5) * .64, z + .16 + (i % 2) * .08), (math.cos(a + 1.0) * .56, math.sin(a + 1.0) * .56, z + .10 + (i % 4) * .05)], [.05, .06, .03], "DragonAccent" if i % 4 == 0 else "Wood", 5)
    k.lathe([(.20, z), (.46, z + .24), (.56, z + .62), (.50, z + 1.02), (.32, z + 1.36), (.08, z + 1.54)], "DragonMain", seg=10)
    for row in range(5):  # overlapping scales
        zz = z + .30 + row * .24
        rad = [.50, .55, .53, .44, .31][row]
        for i in range(9):
            a = math.tau * (i + row * .5) / 9
            k.box((.20, .05, .24), (math.cos(a) * rad, math.sin(a) * rad, zz), "DragonAccent" if (i + row) % 5 == 0 else "Team" if row % 2 else "DragonMain", (-14 + row * 11, 0, math.degrees(a) + 90), .02, .5)
    for a in (-1.9, -1.2, .4, 2.3):
        k.box((.05, .05, .42), (math.cos(a) * .55, math.sin(a) * .55, z + .74), "DragonGlow", (0, 24, math.degrees(a) + 90), 0)
    with k.at((0, 0, z + 1.50)):
        crest(k, "king", "Team", .72)


def wing(k, sx, base, span, mat, bone, s=1.0):
    """Bat wing spread to the side and back."""
    x0, y0, z0 = base
    tips = [(sx * span * .95, y0 + .55 * s, z0 + .95 * s), (sx * span * 1.0, y0 + .72 * s, z0 + .20 * s), (sx * span * .66, y0 + .66 * s, z0 - .28 * s), (sx * span * .28, y0 + .42 * s, z0 - .46 * s)]
    elbow = (sx * span * .46, y0 + .22 * s, z0 + .92 * s)
    k.tube([base, elbow, tips[0]], [.09 * s, .07 * s, .02], bone, 5)
    for t in tips[1:]:
        k.tube([elbow, ((elbow[0] + t[0]) / 2 + sx * .04, (elbow[1] + t[1]) / 2 + .06, (elbow[2] + t[2]) / 2), t], [.045 * s, .035 * s, .01], bone, 4)
    pts = [Vector(base), Vector(tips[3]), Vector(tips[2]), Vector(tips[1]), Vector(tips[0])]
    e = Vector(elbow)
    for a, b in zip(pts, pts[1:]):
        mid = (a + b) / 2 * .86 + e * .14
        for tri in ((e, a, mid), (e, mid, b)):
            off = Vector((0, .02, 0))
            vs = [k.bm.verts.new(p + o) for o in (Vector(), off) for p in tri]
            k.bm.faces.new(vs[:3])
            k.bm.faces.new(list(reversed(vs[3:])))
            for i in range(3):
                k.bm.faces.new((vs[(i + 1) % 3], vs[i], vs[3 + i], vs[3 + (i + 1) % 3]))
            k._finish(vs, mat, (0, 0, 0), (0, 0, 0))


def dragon_wings(k):
    """Worn by heroes once the Dragon-Eyed has hatched. Origin at the shoulder blades."""
    for sx in (1, -1):
        wing(k, sx, (sx * .10, .16, 0), 1.0, "DragonGlow", "DragonAccent", .85)


def elder_dragon(k):
    """Stands on 2x2 squares."""
    z = big_plinth(k, 2, 2)
    with grown(k, z, 1.62, 1.62, 1.32, .16):
        dragon_body(k, z)
    for sx in (1, -1):
        wing(k, sx, (sx * .34, .42, z + 1.58), 1.85, "Team", "DragonAccent", 1.35)
    # The broken shell it climbed out of
    for i in range(9):
        a = math.tau * i / 9 + .2
        k.plate([(-.26, 0), (.26, 0), (.30, .34 + .12 * (i % 3)), (.04, .52 + .16 * (i % 2)), (-.28, .36)], .07, "Bone" if i % 3 else "DragonAccent", (math.cos(a) * 1.42, math.sin(a) * 1.42, z), (14, 0, math.degrees(a) + 90), .02)


def dragon_body(k, z):
    for sx in (1, -1):
        for y, zz in ((-.34, .72), (.42, .66)):
            k.tube([(sx * .26, y, z + zz), (sx * .54, y + .10, z + zz * .62), (sx * .46, y - .12, z + .10)], [.20, .15, .11], "DragonMain")
            k.box((.26, .36, .12), (sx * .46, y - .18, z + .06), "DragonAccent", bevel=.03)
            for t in (-1, 0, 1):
                k.cyl(.035, 0, .14, (sx * .46 + t * .08, y - .34, z + .05), "Bone", (90, 0, 0), 4)
    k.tube([(.50, .30, z + .12), (.72, .72, z + .10), (.20, .96, z + .16), (-.10, .74, z + .46), (0, .36, z + .82), (0, -.14, z + .96), (0, -.42, z + 1.40), (0, -.26, z + 1.92), (0, -.36, z + 2.30)],
           [.02, .10, .17, .25, .38, .40, .31, .23, .20], "DragonMain", 8)
    for i, (y, zz, r) in enumerate(((-.50, .92, .30), (-.66, 1.22, .26), (-.62, 1.56, .22), (-.50, 1.86, .18))):
        k.box((r * 1.5, .12, .30), (0, y, z + zz), "Team", (16 - i * 8, 0, 0), .04)
    k.box((.40, .56, .30), (0, -.58, z + 2.40), "DragonMain", (12, 0, 0), .08, .85)
    k.box((.30, .44, .16), (0, -.90, z + 2.32), "DragonMain", (12, 0, 0), .05, .9)
    k.box((.28, .50, .09), (0, -.76, z + 2.12), "DragonAccent", (30, 0, 0), .03)
    k.ball(.10, (0, -.80, z + 2.21), "DragonGlow", 0)
    for sx in (1, -1):
        k.ball(.06, (sx * .18, -.70, z + 2.50), "DragonGlow", 0)
        k.tube([(sx * .14, -.42, z + 2.50), (sx * .30, -.14, z + 2.70), (sx * .34, .12, z + 2.66)], [.07, .05, .01], "DragonAccent")
        k.tube([(sx * .12, -1.06, z + 2.34), (sx * .34, -1.12, z + 2.26), (sx * .44, -1.02, z + 2.02)], [.025, .02, .005], "DragonAccent", 4)
    for i in range(7):
        y, zz = [(.80, .66), (.62, .96), (.36, 1.24), (.04, 1.38), (-.12, 1.66), (-.02, 1.96), (-.10, 2.24)][i]
        k.cyl(.09, 0, .26, (0, y, z + zz), "DragonAccent", (-40, 0, 0), 4)
    with k.at((0, -.50, z + 2.56)):
        crest(k, "king", "Team", .78)


def dragon_eyed(k):
    z = plinth(k, .78)
    sh, hand = dragon.body(k, "king", z, 1.12, 1.24)
    dragon.gear_up(k, "fighter", sh, hand, 1.15)
    for sx in (1, -1):
        dragon.flame(k, (sx * hand[0], hand[1] - .10, hand[2] + (.36 if sx > 0 else .14)), 1.0)
    with k.at((0, .46, sh + .42)):  # the eye behind him
        k.ring(.62, .08, (0, 0, 0), "DragonAccent", (90, 0, 0), 14)
        k.plate([(-.54, 0), (-.26, .24), (0, .32), (.26, .24), (.54, 0), (.26, -.24), (0, -.32), (-.26, -.24)], .04, "DragonGlow")
        k.plate([(-.08, 0), (0, .28), (.08, 0), (0, -.28)], .08, "Dark")
        for i in range(8):
            a = math.tau * i / 8
            k.cyl(.07, 0, .22, (math.cos(a) * .66, 0, math.sin(a) * .66), "DragonAccent", (0, 90 - math.degrees(a), 0), 4)


# --- MegaMech. The core stands over the middle of 2x2 squares. Each part stands on its
# own square, faces outwards (-Y) and reaches back to the core at (0, 1.41).
def mech_core(k):
    k.cyl(.62, .86, .34, (0, 0, 1.70), "Dark", seg=8)
    k.lathe([(.90, 2.0), (1.10, 2.25), (1.02, 2.70), (.66, 3.0)], "Team", seg=8)
    k.ring(1.06, .14, (0, 0, 2.30), "AetherMain", seg=8, h=.16)
    k.cyl(.34, .10, .5, (0, 0, 1.22), "AetherGlow", seg=8)
    k.gear(.46, .12, (0, -.98, 2.46), "AetherAccent")
    k.cyl(.26, .26, .14, (0, -.98, 2.46), "AetherGlow", (90, 0, 0), 10)
    k.lathe([(.42, 2.96), (.56, 3.12), (.52, 3.46), (.28, 3.66)], "AetherMain", seg=8)
    k.cyl(.24, .22, .16, (0, -.44, 3.30), "Dark", (90, 0, 0), 10)
    k.cyl(.18, .16, .08, (0, -.58, 3.30), "AetherGlow", (90, 0, 0), 10)
    for sx in (1, -1):
        k.cyl(.14, .14, .14, (sx * .50, 0, 3.30), "AetherAccent", (0, 90 * sx, 0), 8)
        k.cyl(.10, .13, .60, (sx * .34, .82, 2.60), "Dark", (-16, 0, 0), 6)
        k.cyl(.08, .08, .06, (sx * .34, .98, 3.16), "AetherGlow", (-16, 0, 0), 6)
    with k.at((0, 0, 3.62)):
        crest(k, "king", "Team", 1.5)


def mech_leg(k, trim):
    """Shared leg: foot, piston, knee and the shoulder that meets the core."""
    k.cyl(.62, .50, .20, (0, 0, 0), "Team", seg=8)
    k.cyl(.60, .60, .09, (0, 0, .08), "Ring", seg=8)
    k.box((.52, .60, .22), (0, -.04, .30), trim, bevel=.05)
    k.tube([(0, .02, .34), (0, -.20, .98), (0, .20, 1.66), (0, .72, 2.14)], [.18, .22, .24, .28], "AetherMain", 8)
    k.ball(.27, (0, -.20, .98), "Dark", 1)
    k.cyl(.31, .31, .12, (-.06, -.20, .98), trim, (0, 90, 0), 8)
    k.ball(.33, (0, .24, 1.70), "Team", 1)
    for sx in (1, -1):
        k.tube([(sx * .20, .08, .40), (sx * .24, .16, 1.40)], [.05, .04], "Dark")


def mech_tanker(k):
    mech_leg(k, "AetherAccent")
    with k.at((0, -.42, 1.30), rx=-6):
        k.plate([(-.70, -.80), (.70, -.80), (.82, .30), (.50, .78), (-.50, .78), (-.82, .30)], .18, "AetherMain", bevel=.04)
        k.plate([(-.52, -.60), (.52, -.60), (.62, .22), (.38, .58), (-.38, .58), (-.62, .22)], .24, "Team")
        k.cyl(.18, .18, .08, (0, -.12, 0), "AetherGlow", (90, 0, 0), 8)
        k.box((1.4, .27, .10), (0, 0, .36), "AetherAccent", bevel=.02)


def mech_fighter(k):
    mech_leg(k, "Red")
    k.tube([(0, .20, 1.72), (.44, -.10, 1.86), (.34, -.52, 1.66)], [.19, .17, .15], "AetherMain", 8)
    k.gear(.50, .08, (.34, -.66, 1.60), "Glass", (0, 0, 74), 12)
    k.cyl(.20, .20, .16, (.42, -.66, 1.60), "Red", (0, -90, 0), 8)
    k.cyl(.17, .22, .50, (-.40, .10, 1.52), "Red", (-30, 0, 0), 8)
    k.cyl(.10, .20, .18, (-.40, .20, 1.36), "AetherGlow", (-30, 0, 0), 8)


def mech_archer(k):
    mech_leg(k, "AetherAccent")
    with k.at((0, -.08, 2.24), rx=-12):
        k.box((.96, .72, .62), (0, 0, 0), "AetherAccent", bevel=.07)
        k.box((1.0, .16, .66), (0, .18, 0), "Team", bevel=.03)
        for i in (-1, 0, 1):
            for j in (-1, 1):
                k.cyl(.11, .11, .08, (i * .29, -.33, j * .15), "Dark", (90, 0, 0), 8)
                k.cyl(.08, 0, .24, (i * .29, -.38, j * .15), "Red", (90, 0, 0), 6)


def mech_supporter(k):
    mech_leg(k, "Gold")
    k.tube([(0, .20, 1.76), (.10, -.06, 2.50), (.04, -.62, 2.66)], [.15, .12, .10], "Gold", 8)
    k.tube([(.04, -.62, 2.66), (.04, -.64, 2.16)], [.03, .03], "Dark", 5)
    for i in range(4):
        a = math.tau * i / 4 + .4
        x, y = .04, -.64
        k.tube([(x, y, 2.18), (x + math.cos(a) * .28, y + math.sin(a) * .28, 1.98), (x + math.cos(a) * .10, y + math.sin(a) * .10, 1.66)], [.05, .05, .02], "AetherAccent", 5)
    k.box((.60, .40, .40), (-.02, .36, 2.10), "Dark", bevel=.05)
    k.gear(.22, .08, (-.14, .30, 2.34), "Gold", (20, 30, 0))
    k.gear(.17, .08, (.16, .34, 2.32), "AetherMain", (-30, 20, 0))


def scrap(k):
    k.gear(.34, .10, (-.18, -.10, .16), "AetherMain", (74, 14, 0))
    k.gear(.24, .09, (.28, .16, .14), "Gold", (62, -24, 40))
    k.box((.46, .30, .06), (.18, -.26, .10), "AetherAccent", (12, -14, 30), .01)
    k.box((.16, .16, .30), (-.12, .30, .14), "Dark", (30, 50, 0), .02)
    k.tube([(-.42, .10, .05), (-.26, .30, .24), (.02, .22, .30), (.16, .02, .22)], .035, "Dark", 5)
    k.ball(.10, (.04, .02, .30), "AetherGlow", 0)


def infection(k):
    """Growth wrapped around a Thrall."""
    for i in range(7):
        a = math.tau * i / 7
        k.tube([(math.cos(a) * .70, math.sin(a) * .70, .02), (math.cos(a + .5) * .62, math.sin(a + .5) * .62, .40), (math.cos(a + 1.1) * .46, math.sin(a + 1.1) * .46, .80), (math.cos(a + 1.6) * .52, math.sin(a + 1.6) * .52, 1.12)], [.10, .08, .06, .01], "Slime" if i % 2 else "EldAccent")
    for a, z, r in ((.3, .30, .13), (2.0, .55, .11), (3.6, .28, .14), (5.0, .62, .10)):
        k.ball(r, (math.cos(a) * .58, math.sin(a) * .58, z), "EldGlow", 1)


ALL = {"helling": helling, "husk": husk, "egg": egg, "dragon": elder_dragon, "dragoneye": dragon_eyed, "dragon_wings": dragon_wings,
       "mech_core": mech_core, "mech_tanker": mech_tanker, "mech_fighter": mech_fighter, "mech_archer": mech_archer, "mech_supporter": mech_supporter,
       "scrap": scrap, "infection": infection}
