"""Objects shown on the cards. Only rendered to pictures, never loaded in the game."""
import eldritch
import special
from hero import *


def ribbon_ring(k, mat, r=.95, z=0):
    k.ring(r, .07, (0, 0, z), mat, (90, 0, 0), 20)


def mend(k):
    k.lathe([(.30, -.8), (.62, -.55), (.62, -.1), (.22, .35), (.22, .62), (.30, .66)], "Glass", seg=8)
    k.cyl(.20, .17, .26, (0, 0, .66), "Wood", seg=8)
    k.box((.62, .12, .20), (0, -.60, -.34), "Red", bevel=.02)
    k.box((.20, .12, .62), (0, -.60, -.34), "Red", bevel=.02)


def haste(k):
    for z in (-.95, .95):
        k.cyl(.62, .62, .12, (0, 0, z - .06), "Gold", seg=8)
    k.lathe([(.50, -.86), (.44, -.5), (.09, 0), (.44, .5), (.50, .86)], "Glass", seg=8)
    k.lathe([(.42, -.84), (.36, -.56), (.04, -.30)], "DragonGlow", seg=8)
    for a in range(3):
        k.cyl(.05, .05, 1.8, (math.cos(a * 2.1 + .5) * .54, math.sin(a * 2.1 + .5) * .54, -.9), "Gold", seg=5)


def aegis(k):
    k.plate([(0, -1.0), (.70, -.30), (.78, .72), (0, .92), (-.78, .72), (-.70, -.30)], .18, "Gold", bevel=.04)
    k.plate([(0, -.80), (.56, -.24), (.62, .60), (0, .76), (-.62, .60), (-.56, -.24)], .26, "IronMain")
    k.plate([(0, -.34), (.13, .02), (.40, .10), (.18, .28), (.22, .56), (0, .40), (-.22, .56), (-.18, .28), (-.40, .10), (-.13, .02)], .34, "AetherGlow")


def insight(k):
    k.box((1.5, 1.0, .14), (0, 0, -.40), "Wood", (28, 0, 0), .03)
    for sx in (1, -1):
        k.box((.70, .92, .12), (sx * .36, -.02, -.29), "Paper", (28, sx * -9, 0), .02)
        for i in range(3):
            k.box((.46, .05, .03), (sx * .36, -.22 + i * .22, -.32 + i * .115), "Dark", (28, sx * -9, 0), 0)
    k.ball(.24, (0, -.05, .42), "AetherGlow", 1)
    for a in range(6):
        k.cyl(.04, 0, .22, (math.cos(a * 1.047) * .34, -.05, .42 + math.sin(a * 1.047) * .34), "Gold", (0, 90 - a * 60, 0), 4)


def war_cry(k):
    k.tube([(-.95, 0, -.30), (-.5, 0, -.38), (0, 0, -.16), (.42, 0, .30), (.62, 0, .62)], [.07, .13, .22, .34, .48], "Bone", 9)
    k.cyl(.46, .30, .04, (.64, 0, .64), "Dark", (0, 34, 0), 9)
    for p, r in (((-.5, 0, -.38), .16), ((.05, 0, -.12), .27)):
        k.ring(r, .08, p, "Gold", (0, 64, 0), 10)
    for i in range(3):
        k.ring(.36 + i * .20, .05, (.80, 0, .78), "Red", (90, 0, 0), 6, 70)


def recall(k):
    ribbon_ring(k, "AetherGlow", .80)
    ribbon_ring(k, "EldGlow", .60)
    k.plate([(-.16, -.5), (.16, -.5), (.16, .1), (.42, .1), (0, .58), (-.42, .1), (-.16, .1)], .16, "Gold", r=(0, 0, 0), bevel=.03)


def rune(k, glyph, glow):
    k.plate([(-.55, -.85), (.60, -.80), (.68, .30), (.30, .92), (-.42, .84), (-.68, .10)], .34, "Rock", bevel=.07)
    k.plate(glyph, .40, glow)


def rune_might(k):
    rune(k, [(-.08, -.55), (.08, -.55), (.08, .20), (.34, -.04), (.34, .18), (0, .58), (-.34, .18), (-.34, -.04), (-.08, .20)], "DragonGlow")


def rune_ward(k):
    rune(k, [(0, -.52), (.36, -.10), (.36, .42), (.20, .42), (.20, -.02), (0, -.26), (-.20, -.02), (-.20, .42), (-.36, .42), (-.36, -.10)], "AetherGlow")


def iron_sword(k):
    with k.at(ry=38):
        k.plate([(-.15, -.35), (.15, -.35), (.13, .95), (0, 1.22), (-.13, .95)], .08, "Glass")
        k.box((.05, .11, 1.1), (0, 0, .30), "IronMain", bevel=0)
        k.box((.72, .16, .14), (0, 0, -.40), "Gold", bevel=.03)
        k.cyl(.07, .07, .42, (0, 0, -.88), "Wood", seg=6)
        k.ball(.12, (0, 0, -.94), "Gold", 0)


def plate_armor(k):
    k.box((1.0, .60, 1.1), (0, 0, 0), "IronMain", taper=1.22, bevel=.14)
    k.box((.09, .66, 1.0), (0, 0, 0), "Gold", bevel=.02)
    k.box((1.08, .66, .12), (0, 0, -.52), "Gold", bevel=.02)
    for sx in (1, -1):
        k.ball(.34, (sx * .70, 0, .50), "IronMain", 1, (1, 1, .85))
        k.ring(.30, .06, (sx * .74, 0, .42), "Gold", (0, 24 * sx, 0), 8)
    k.ring(.26, .12, (0, 0, .60), "Dark", seg=8)


def boot(k, x, s=1):
    k.box((.34, .40, .74), (x, .12, .12), "Wood", bevel=.06)
    k.box((.38, .44, .14), (x, .12, .48), "Gold", bevel=.03)
    k.box((.36, .82, .28), (x, -.10, -.34), "Wood", bevel=.08)
    k.box((.38, .86, .08), (x, -.10, -.50), "Dark", bevel=.02)


def winged_boots(k):
    for sx in (1, -1):
        boot(k, sx * .30)
        for i in range(3):
            k.plate([(0, 0), (.54 - i * .10, .30), (.44 - i * .10, .04), (.10, -.12)], .05, "Paper", (sx * .46, .20, .22 - i * .17), (0, 0, 0 if sx > 0 else 180))


def longscope(k):
    with k.at(rz=-50, rx=14):
        for i, (r, y, ln) in enumerate(((.18, .9, .6), (.24, .35, .7), (.32, -.30, .7))):
            k.cyl(r, r, ln, (0, y, 0), "Wood" if i % 2 else "AetherMain", (90, 0, 0), 9)
            k.ring(r + .02, .07, (0, y - ln + .04, 0), "Gold", (90, 0, 0), 9, h=.10)
        k.cyl(.27, .27, .03, (0, -.99, 0), "AetherGlow", (90, 0, 0), 9)


def war_banner(k):
    k.cyl(.05, .05, 2.3, (-.55, 0, -1.15), "Wood", seg=6)
    k.cyl(.10, 0, .26, (-.55, 0, 1.15), "Gold", seg=4)
    k.plate([(0, .92), (1.16, .80), (.96, .30), (1.16, -.24), (0, -.12)], .07, "Red", (-.52, 0, 0))
    k.plate([(.24, .14), (.72, .14), (.78, .52), (.62, .38), (.48, .60), (.34, .38), (.18, .52)], .12, "Gold", (-.52, 0, .10))


def vampire_fang(k):
    k.box((1.1, .3, .30), (0, 0, .52), "Red", bevel=.08)
    for x, h in ((-.38, 1.1), (.38, 1.1), (-.12, .5), (.12, .5)):
        k.cyl(.17 if h > 1 else .11, 0, h, (x, 0, .42), "Paper", (180, 0, 0), 7)
    k.ball(.12, (.38, 0, -.86), "Red", 1, (1, 1, 1.4))


def thorn_mail(k):
    plate_armor(k)
    for x, z in ((-.3, .2), (.3, .2), (-.28, -.25), (.28, -.25)):
        k.cyl(.10, 0, .44, (x, -.30, z), "Bone", (90, 0, 0), 5)
    for sx in (1, -1):
        k.cyl(.11, 0, .5, (sx * .78, 0, .66), "Bone", (0, 28 * sx, 0), 5)


def jaws(k):
    k.cyl(.95, .95, .10, (0, 0, -.62), "Dark", seg=14)
    k.cyl(.26, .20, .10, (0, 0, -.52), "Red", seg=8)


def spike_trap(k):
    jaws(k)
    for s in (0, 1):
        with k.at((0, 0, -.52), rx=-38 if s else 38):
            k.ring(.86, .10, (0, 0, 0), "IronMain", (0, 0, 180 * s), 12, 180, .10)
            for i in range(7):
                a = math.radians(12 + i * 26 + 180 * s)
                k.cyl(.10, 0, .42, (math.cos(a) * .86, math.sin(a) * .86, .03), "Glass", seg=4)


def counter_sigil(k):
    ribbon_ring(k, "EldGlow", .90)
    ribbon_ring(k, "Gold", 1.02)
    for r in (45, -45):
        k.box((.20, .16, 1.5), (0, 0, 0), "IronMain", (0, r, 0), .04)
        k.box((.09, .20, 1.3), (0, 0, 0), "AetherGlow", (0, r, 0), 0)


def royal_switch(k):
    with k.at((-.52, 0, -.62)):
        crest(k, "king", "Gold", 1.5)
    with k.at((.52, 0, -.70), s=.85):
        k.lathe([(.40, 0), (.26, .25), (.20, .75), (.32, .85), (.18, 1.0)], "IronMain", seg=8)
        k.ball(.31, (0, 0, 1.2), "IronMain")
    k.ring(.92, .09, (0, 0, .0), "AetherGlow", (90, 0, 0), 9, 130)
    k.ring(.92, .09, (0, 0, .0), "AetherGlow", (90, 180, 0), 9, 130)


def blueprints(k):
    k.box((1.6, .05, 1.1), (0, 0, 0), "AetherAccent", bevel=.01)
    for z in (-.55, .55):
        k.cyl(.10, .10, 1.7, (-.85, 0, z), "Paper", (0, 90, 0), 8)
    k.gear(.30, .10, (-.32, -.02, .04), "Paper")
    k.cyl(.12, .12, .13, (-.32, .04, .04), "AetherAccent", (90, 0, 0), 8)
    for i in range(3):
        k.box((.52, .08, .05), (.42, -.01, .24 - i * .20), "Paper", bevel=0)


def syringe(k, mat):
    with k.at(ry=40):
        k.cyl(.22, .22, .95, (0, 0, -.30), "Glass", seg=8)
        k.cyl(.17, .17, .62, (0, 0, -.28), mat, seg=8)
        k.cyl(.12, .06, .16, (0, 0, -.46), "IronMain", (0, 0, 0), 8)
        k.cyl(.02, .035, .52, (0, 0, -.98), "Paper", seg=5)
        k.ring(.26, .08, (0, 0, .66), "IronMain", seg=8)
        k.cyl(.07, .07, .40, (0, 0, .66), "Dark", seg=6)
        k.cyl(.20, .20, .08, (0, 0, 1.04), "IronAccent", seg=8)


def overdrive(k):
    syringe(k, "IronGlow")


def conscription(k):
    for x, s in ((-.55, .8), (.55, .8), (0, 1.0)):
        with k.at((x, .35 if x else -.20, -.8), s=s):
            k.lathe([(.44, 0), (.40, .10), (.26, .30), (.20, .75), (.32, .85), (.18, 1.0)], "IronMain", seg=8)
            k.ball(.31, (0, 0, 1.2), "IronAccent" if not x else "IronMain")


def jump_jets(k):
    for sx in (1, -1):
        k.cyl(.26, .20, .90, (sx * .36, 0, -.20), "IronMain", seg=8)
        k.cyl(.20, .02, .30, (sx * .36, 0, .70), "IronAccent", seg=8)
        k.cyl(.30, .16, .24, (sx * .36, 0, -.42), "Dark", seg=8)
        k.lathe([(.05, -1.10), (.20, -.70), (.22, -.44)], "IronGlow", (sx * .36, 0, 0), seg=7)
    k.box((.50, .24, .34), (0, .05, .24), "Dark", bevel=.05)


def mine(k, x, y, s=1.0):
    with k.at((x, y, -.45), s=s):
        k.cyl(.46, .38, .24, (0, 0, 0), "IronMain", seg=10)
        k.cyl(.20, .16, .10, (0, 0, .24), "Red", seg=8)
        for i in range(6):
            a = math.tau * i / 6
            k.cyl(.04, .02, .14, (math.cos(a) * .32, math.sin(a) * .32, .22), "IronAccent", seg=4)


def minefield(k):
    mine(k, 0, -.45, 1.15)
    mine(k, -.62, .42, .9)
    mine(k, .66, .40, .9)


def infest(k):
    k.ball(.42, (0, 0, 0), "EldMain", 1)
    for i in range(12):
        z = 1 - 2 * (i + .5) / 12
        r = math.sqrt(1 - z * z)
        a = i * 2.4
        d = Vector((math.cos(a) * r, math.sin(a) * r, z))
        k.tube([d * .38, d * .74], [.06, .04], "EldAccent", 5)
        k.ball(.11, d * .80, "EldGlow", 0)


def brood_surge(k):
    for x, y, s in ((-.55, .2, .95), (.58, .3, .85), (0, -.42, 1.1)):
        with k.at((x, y, -.55), s=s):
            special.helling(k)


def dark_rebirth(k):
    k.lathe([(.80, -.72), (.66, -.30), (.20, -.05)], "EldMain", seg=8)
    k.tube([(.05, 0, -.3), (.12, -.05, .2), (.04, -.02, .5)], [.16, .13, .11], "Bone", 6)
    k.box((.30, .14, .30), (.02, -.04, .64), "Bone", bevel=.05)
    for i in range(4):
        k.tube([(-.10 + i * .08, -.04, .74), (-.15 + i * .11, -.10, .98), (-.14 + i * .10, -.20, 1.10)], [.045, .04, .03], "Bone", 5)
    for a in (.5, 2.2, 3.9, 5.4):
        eldritch.tentacle(k, a, .40, -.66, .55, .09, "EldAccent")
    k.ball(.10, (-.42, -.42, -.20), "EldGlow", 1)
    k.ball(.12, (.46, -.36, -.28), "EldGlow", 1)


def parasite_crown(k):
    with k.at((0, 0, -.35), s=2.3):
        crest(k, "queen", "EldAccent")
    for i in range(5):
        a = math.tau * i / 5 + .5
        k.tube([(math.cos(a) * .56, math.sin(a) * .56, -.30), (math.cos(a) * .80, math.sin(a) * .80, -.60), (math.cos(a) * .68, math.sin(a) * .68, -.92)], [.09, .06, .01], "EldMain")
    eldritch.eye(k, (0, -.56, -.20), .18)


def spore_sac(k):
    k.lathe([(.16, -.9), (.62, -.55), (.72, 0), (.44, .50), (.16, .72)], "EldMain", seg=9)
    for i in range(9):
        a = i * 2.4
        z = -.5 + i * .12
        k.ball(.17, (math.cos(a) * .62, math.sin(a) * .62, z), "EldGlow", 1)
    k.tube([(0, 0, .66), (.10, 0, .92), (.36, 0, 1.0)], [.14, .10, .03], "EldAccent")


def egg_shape(k, mat, z=0):
    k.lathe([(.18, z - .95), (.56, z - .62), (.70, z - .10), (.60, z + .42), (.34, z + .86), (.05, z + 1.05)], mat, seg=11)
    for row in range(5):
        rad = [.60, .69, .67, .55, .38][row]
        for i in range(9):
            a = math.tau * (i + row * .5) / 9
            k.box((.24, .05, .28), (math.cos(a) * rad, math.sin(a) * rad, z - .55 + row * .32), "DragonAccent" if (i + row) % 4 == 0 else mat, (-14 + row * 11, 0, math.degrees(a) + 90), .02, .5)


def egg_wings(k):
    egg_shape(k, "DragonMain")
    for sx in (1, -1):
        special.wing(k, sx, (sx * .48, .18, .10), 1.35, "Red", "DragonAccent", 1.0)


def egg_eye(k):
    egg_shape(k, "Jade")
    with k.at((0, -.74, .02)):
        k.plate([(-.44, 0), (-.2, .22), (0, .28), (.2, .22), (.44, 0), (.2, -.22), (0, -.28), (-.2, -.22)], .10, "DragonGlow")
        k.plate([(-.07, 0), (0, .25), (.07, 0), (0, -.25)], .16, "Dark")


def incubate(k):
    with k.at((0, 0, .22), s=.80):
        egg_shape(k, "DragonMain")
    for i in range(8):
        a = math.tau * i / 8
        k.lathe([(.05, 0), (.17, .16), (.11, .38), (.01, .70)], "DragonGlow", (math.cos(a) * .62, math.sin(a) * .62, -.92), seg=6)
    k.cyl(.80, .70, .12, (0, 0, -1.0), "Wood", seg=10)


def wyrmfire(k):
    with k.at((0, .35, -2.05), rz=-42):
        special.elder_dragon(k)
    for i, (r, d) in enumerate(((.16, .3), (.24, .62), (.34, 1.0))):
        k.ball(r, (-.70 - d * .66, -.62 - d * .5, .22 - d * .30), "DragonGlow", 1)


def dragonscale(k):
    for row in range(3):
        for i in range(3 - row % 2):
            x = (i - (2 - row % 2) / 2) * .62
            k.plate([(-.34, .36), (.34, .36), (.36, -.06), (0, -.52), (-.36, -.06)], .14, "Jade" if (row + i) % 2 else "DragonMain", (x, -.10 * (2 - row), .58 - row * .50), (-10, 0, 0), .04)
            k.plate([(-.06, .28), (.06, .28), (.04, -.30), (-.04, -.30)], .20, "DragonAccent", (x, -.10 * (2 - row), .58 - row * .50), (-10, 0, 0))


def backdraft(k):
    for r, n, h in ((.72, 9, .9), (.36, 5, 1.3)):
        for i in range(n):
            a = math.tau * i / n
            k.lathe([(.08, 0), (.24, .22 * h), (.15, .55 * h), (.01, h)], "DragonGlow" if (i % 2 or r < .5) else "Red", (math.cos(a) * r, math.sin(a) * r, -.62), seg=6)
    k.cyl(.95, .88, .14, (0, 0, -.74), "Dark", seg=12)
    k.ring(.92, .07, (0, 0, -.66), "DragonAccent", seg=12)


def scrap_drop(k):
    with k.at((0, 0, -.55), s=1.8):
        special.scrap(k)
    k.box((.16, .16, .50), (0, 0, .76), "AetherGlow", bevel=.02)
    k.cyl(.26, .02, .34, (0, 0, .52), "AetherGlow", (180, 0, 0), 4)


def rebuild(k):
    k.gear(.66, .20, (.18, .16, -.10), "AetherMain", (0, 0, 0), 10)
    k.cyl(.30, .30, .26, (.18, .29, -.10), "AetherGlow", (90, 0, 0), 10)
    with k.at((-.12, -.20, 0), ry=-42):
        k.box((.22, .14, 1.35), (0, 0, -.10), "IronMain", bevel=.04)
        k.ring(.27, .19, (0, 0, .76), "IronMain", (90, 45, 0), 8, 270, .15)
        k.ring(.20, .16, (0, 0, -.88), "IronMain", (90, 0, 0), 8, 360, .15)


def overclock(k):
    k.cyl(.92, .92, .20, (0, .10, 0), "AetherMain", (90, 0, 0), 16)
    k.cyl(.78, .78, .06, (0, -.10, 0), "Paper", (90, 0, 0), 16)
    for i in range(9):
        a = math.radians(-40 + i * 32.5)
        k.box((.07, .04, .18), (math.cos(a) * .64, -.17, math.sin(a) * .64), "Red" if i < 3 else "Dark", (0, 90 - math.degrees(a), 0), 0)
    k.box((.09, .06, .66), (.20, -.20, .10), "Red", (0, 62, 0), .01)
    k.cyl(.13, .13, .10, (0, -.16, 0), "Gold", (90, 0, 0), 8)


def scrap_magnet(k):
    import aether
    aether.horseshoe(k, (0, 0, .15), 2.4)
    k.gear(.22, .08, (-.30, -.10, -.78), "Gold", (30, 20, 0))
    k.gear(.18, .08, (.42, -.06, -.84), "AetherMain", (-20, 40, 0))
    k.box((.18, .18, .18), (.04, -.20, -.92), "AetherAccent", (30, 20, 40), .02)


def emp(k):
    k.ball(.46, (0, 0, 0), "Dark", 1)
    k.ring(.52, .12, (0, 0, 0), "AetherMain", seg=12)
    k.ring(.52, .12, (0, 0, 0), "AetherMain", (90, 0, 0), 12)
    k.ball(.20, (0, -.40, 0), "AetherGlow", 1)
    for i in range(6):
        a = math.tau * i / 6 + .3
        p = lambda d, o: (math.cos(a + o) * d, -.05, math.sin(a + o) * d)
        k.tube([p(.55, 0), p(.76, .16), p(.80, -.08), p(1.06, .06)], [.05, .045, .04, .005], "AetherGlow", 4)


ALL = {n: f for n, f in list(globals().items()) if n in """mend haste aegis insight war_cry recall rune_might rune_ward iron_sword plate_armor
winged_boots longscope war_banner vampire_fang thorn_mail spike_trap counter_sigil royal_switch blueprints overdrive conscription jump_jets minefield
infest brood_surge dark_rebirth parasite_crown spore_sac egg_wings egg_eye incubate wyrmfire dragonscale backdraft scrap_drop rebuild overclock
scrap_magnet emp""".split()}
