"""Objects shown on the cards. Only rendered to pictures by portraits.py, never loaded in the
game. About two units high, the front is -y."""
import aether
import dragon
import eldritch
import iron
import special
from hero import *

ST, WD = "Steel", "Wood"


def hoop(k, r, mat, thick=.045, z=0):
    k.torus(r, thick, (0, 0, z), mat, (90, 0, 0), seg=64)


def arrow(w, h, stem=.36):
    """An arrow that points up, `w` wide and `h` high, centred."""
    q = w * stem / 2
    return [(-q, -h / 2), (q, -h / 2), (q, h * .10), (w / 2, h * .10), (0, h / 2), (-w / 2, h * .10), (-q, h * .10)]


def flat(outline, f):
    """The same outline, smaller or larger."""
    return [(x * f, z * f) for x, z in outline]


def studs(k, places, mat="Gold", r=.032, y=-.1):
    for x, z in places:
        k.ball(r, (x, y, z), mat, s=(1, .7, 1))


# --- For everyone -----------------------------------------------------------

def blown(profile, times=3):
    """Glass has no edges: cuts the corners of a profile until it is round."""
    for _ in range(times):
        cut = [((3 * a[0] + b[0]) / 4, (3 * a[1] + b[1]) / 4, (a[0] + 3 * b[0]) / 4, (a[1] + 3 * b[1]) / 4) for a, b in zip(profile, profile[1:])]
        profile = profile[:1] + [q for c in cut for q in (c[:2], c[2:])] + profile[-1:]
    return profile


def mend(k):
    k.lathe(blown([(.30, -.88), (.66, -.82), (.74, -.46), (.66, -.10), (.36, .18), (.20, .32), (.21, .58)]) + [(.27, .62), (.27, .68), (.20, .70)], "Red", seg=72)
    k.torus(.235, .040, (0, 0, .40), "Gold")
    k.torus(.27, .035, (0, 0, .66), "Gold")
    k.torus(.50, .045, (0, 0, -.82), "Gold")
    k.lathe([(.15, .60), (.19, .74), (.18, .90), (.13, .95)], WD, seg=24)
    with k.kind("body", join=True):
        for r in ((0, 0, 0), (0, 90, 0)):
            k.box((.20, .20, .62), (0, -.70, -.40), "Ivory", r, .03)
    for a in range(5):
        t = math.tau * a / 5 + .3
        k.line([(math.cos(t) * .245, math.sin(t) * .245, .42), (math.cos(t) * .44, math.sin(t) * .44, .10), (math.cos(t) * .685, math.sin(t) * .685, -.30)], .018, "Gold")
    k.torus(.685, .030, (0, 0, -.30), "Gold")


def haste(k):
    for s in (1, -1):
        with k.at((0, 0, s * .90), 0 if s > 0 else 180):
            k.lathe([(.62, -.10), (.68, -.05), (.68, .02), (.56, .07), (.50, .14), (.20, .17)], "Gold", seg=48)
            k.torus(.60, .030, (0, 0, -.10), WD)
            k.ball(.085, (0, 0, .20), "Red")
            studs(k, [], y=0)
            for i in range(10):
                a = math.tau * i / 10
                k.ball(.032, (math.cos(a) * .67, math.sin(a) * .67, -.015), "Red" if i % 2 else "Ivory")
    k.lathe(blown([(.47, -.80), (.52, -.50), (.42, -.20), (.05, -.06), (.05, .06), (.42, .20), (.52, .50), (.47, .80)]), "Glass", seg=72)
    k.lathe(blown([(.485, -.80), (.535, -.56), (.48, -.34)], 2) + [(.30, -.30), (.04, -.24)], "DragonGlow", seg=72)
    k.lathe(blown([(.075, .02), (.30, .14), (.44, .25), (.43, .30)], 2) + [(.36, .31)], "DragonGlow", seg=72)
    for a in range(4):
        t = math.tau * a / 4 + .55
        k.lathe([(.055, -.84), (.075, -.70), (.045, -.55), (.040, 0), (.045, .55), (.075, .70), (.055, .84)], WD, (math.cos(t) * .57, math.sin(t) * .57, 0), seg=20)
        k.torus(.052, .018, (math.cos(t) * .57, math.sin(t) * .57, 0), "Gold")


SHIELD = [(0, -1.0), (.36, -.74), (.66, -.34), (.78, .16), (.80, .74), (.42, .82), (0, .95), (-.42, .82), (-.80, .74), (-.78, .16), (-.66, -.34), (-.36, -.74)]


def aegis(k):
    k.plate(SHIELD, .16, "Gold", bevel=.04)
    k.plate(flat(SHIELD, .84), .25, "IronMain", bevel=.03)
    star = [(math.sin(math.tau * i / 16) * (.46 if i % 4 == 0 else .15 if i % 2 else .30), math.cos(math.tau * i / 16) * (.52 if i % 4 == 0 else .15 if i % 2 else .30)) for i in range(16)]
    k.plate(star, .32, "Gold", (0, 0, .04), bevel=.02)
    k.lathe([(.20, 0), (.19, .05), (.14, .08)], "Gold", (0, -.13, .04), (90, 0, 0), 36)
    k.ball(.13, (0, -.19, .04), "AetherGlow", s=(1, .7, 1))
    studs(k, [(x * .92, z * .92) for x, z in SHIELD], ST, .045, -.08)


def insight(k):
    with k.at((0, .08, -.34), 28):
        k.box((1.66, 1.10, .07), (0, 0, -.10), "Leather", bevel=.03)
        k.cyl(.07, .07, 1.12, (0, .56, -.08), "Leather", (90, 0, 0), 20)
        for sx in (1, -1):
            with k.at((sx * .40, 0, 0), 0, sx * -7):
                for i in range(4):
                    k.box((.76 - i * .01, 1.0 - i * .01, .030), (sx * -.01 * i, 0, -.03 + i * .034), "Paper", bevel=.008)
                for i in range(6):
                    k.box((.30 if i in (0, 5) else .54, .030, .016), (0, .36 - i * .13, .092), "Dark" if i else "Red", bevel=.004)
            for sy in (1, -1):
                k.plate([(0, 0), (.20, 0), (0, .20)], .04, "Gold", (sx * .83, sy * .55, -.10), (90 if sy < 0 else -90, 0, 0 if sx < 0 else 180), .01)
        k.box((.09, .62, .02), (0, -.40, .07), "Red", bevel=.006)
    with k.at((0, -.10, .48)):
        k.ball(.27, (0, 0, 0), "AetherGlow")
        for r in ((90, 0, 0), (60, 50, 0), (60, -50, 0)):
            k.torus(.37, .022, (0, 0, 0), "Gold", r)
        for a in range(8):
            t = math.tau * a / 8
            with k.at((math.cos(t) * .44, 0, math.sin(t) * .44), 0, 90 - math.degrees(t)):
                k.lathe([(.040, 0), (.022, .08), (.004, .20)], "Gold", seg=12)


def war_cry(k):
    pts = [(-.98, 0, -.16), (-.66, 0, -.40), (-.22, 0, -.40), (.16, 0, -.12), (.40, 0, .20), (.60, 0, .56)]
    k.tube(pts, [.075, .115, .17, .25, .34, .46], "Bone", 40)
    with k.at((.605, 0, .575), 0, 30):
        k.lathe([(.44, -.03), (.50, .0), (.49, .05), (.42, .05), (.30, -.16), (.14, -.30)], "Gold", seg=48)
        k.cyl(.405, .405, .012, (0, 0, .048), "Dark", seg=48)
        k.cyl(.27, .27, .016, (0, 0, .048), "Dark", seg=48)
    for i, r in ((1, .135), (2, .20), (3, .285)):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        with k.along(a, b):
            k.lathe([(r - .02, -.07), (r + .015, -.05), (r + .015, .05), (r + .01, .07)], "Gold", seg=40)
            for j in range(8):
                k.ball(.026, (math.cos(math.tau * j / 8) * (r + .02), math.sin(math.tau * j / 8) * (r + .02), 0), "Red")
    k.lathe([(.05, 0), (.10, .03), (.08, .08)], "Gold", (-.98, 0, -.14), (0, -55, 0), 24)
    k.line([(-.60, 0, -.50), (-.45, -.04, -.86), (.0, -.06, -.90), (.32, -.02, -.52), (.30, 0, -.20)], .030, "Red")
    for x in (-.22, -.10):
        k.lathe([(.05, 0), (.075, -.10), (.02, -.30)], "Red", (x, -.06, -.90), seg=16)


def recall(k):
    hoop(k, .92, "Gold", .055)
    for r, mat, s in ((.76, "AetherGlow", 0), (.60, "EldGlow", 40)):
        for i in range(3):
            k.torus(r, .035, (0, 0, 0), mat, (90, 0, 0), 92, s + i * 120, 60)
    for i in range(12):
        a = math.tau * i / 12
        k.box((.05, .16, .16 if i % 3 == 0 else .10), (math.cos(a) * .92, 0, math.sin(a) * .92), ST, (0, 90 - math.degrees(a), 0), .015)
    k.plate(arrow(.70, 1.02), .18, "Gold", bevel=.035)
    k.plate(flat(arrow(.70, 1.02), .62), .26, "Ivory", (0, 0, -.02), bevel=.02)


STELE = [(-.58, -.90), (.10, -.95), (.62, -.84), (.70, .28), (.52, .66), (.26, .94), (-.30, .90), (-.60, .60), (-.70, .10)]


def rune(k, glyph, glow):
    with k.carve():
        k.plate(STELE, .30, "Rock", bevel=.06)
        for x, z, s in ((-.52, -.92, .24), (.56, -.90, .20), (0, -.98, .22)):
            k.ball(s, (x, .02, z), "Rock", s=(1.2, 1, .8), r=(20, 30, 0))
    with k.cut():
        k.plate(flat(glyph, 1.14), .20, "Rock", (0, -.20, 0))
    k.plate(glyph, .12, glow, (0, -.12, 0), bevel=.015)
    for i in range(10):
        a = math.tau * i / 10
        with k.at((math.sin(a) * .56, -.155, math.cos(a) * .70 - .02), 0, math.degrees(a)):
            k.box((.030, .04, .10), (0, 0, 0), "Gold", bevel=.008)


def rune_might(k):
    rune(k, arrow(.66, 1.10, .28), "DragonGlow")


def rune_ward(k):
    rune(k, [(0, -.52), (.36, -.10), (.36, .42), (.20, .42), (.20, -.02), (0, -.26), (-.20, -.02), (-.20, .42), (-.36, .42), (-.36, -.10)], "AetherGlow")


def iron_sword(k):
    with k.at((-.06, 0, -.04), ry=36):
        k.plate([(-.155, -.42), (.155, -.42), (.135, .80), (0, 1.16), (-.135, .80)], .075, ST, bevel=.028)
        with k.cut():
            for sy in (1, -1):
                k.box((.065, .06, 1.02), (0, sy * .045, .12), ST, bevel=.02)
        for i in range(5):
            k.box((.07, .066, .035), (0, 0, -.22 + i * .15), "Gold", (0, 45, 0), .006)
        k.tube([(-.44, 0, -.38), (-.26, 0, -.49), (0, 0, -.47), (.26, 0, -.49), (.44, 0, -.38)], [.045, .062, .085, .062, .045], "Gold", 20)
        for sx in (1, -1):
            k.ball(.075, (sx * .45, 0, -.36), "Gold")
        k.ball(.085, (0, -.055, -.47), "Red", s=(1, .6, 1))
        k.lathe([(.058, -.96), (.070, -.80), (.060, -.52)], "Leather", seg=20)
        for i in range(6):
            k.torus(.070, .015, (0, 0, -.90 + i * .066), "Gold", (0, 14, 0))
        k.lathe([(.05, -1.18), (.115, -1.12), (.125, -1.04), (.07, -.96)], "Gold", seg=28)


def plate_armor(k):
    with k.carve():
        k.ball(.62, (0, 0, .20), ST, s=(1, .62, .86))
        k.ball(.50, (0, .0, -.28), ST, s=(.98, .66, .86))
    with k.cut():
        k.cyl(.27, .30, .5, (0, .02, .52), ST, seg=32)
        k.box((1.4, 1.4, .5), (0, 0, -.86), ST, bevel=0)
    k.torus(.275, .045, (0, 0, .62), "Gold", s=(1, .82, 1))
    k.line([(0, -.34, .54), (0, -.402, .20), (0, -.36, -.28), (0, -.32, -.58)], .024, "Gold")
    for sx in (1, -1):
        k.line([(sx * .10, -.385, .30), (sx * .34, -.31, .40), (sx * .50, -.16, .38)], .018, "Gold")
        k.line([(sx * .06, -.375, -.02), (sx * .30, -.30, .06), (sx * .48, -.14, .02)], .018, "Gold")
        with k.at((sx * .68, 0, .44), 0, sx * 24):
            for i in range(3):
                k.shell(.36 + i * .02, -6, 74, thick=.05, mat=ST, loc=(sx * .02 * i, 0, -.12 * i), s=(1, .95, .80))
                k.torus(.352 + i * .02, .020, (sx * .02 * i, 0, -.15 - .12 * i), "Gold", s=(1, .95, 1))
            k.ball(.055, (0, 0, .27), "Gold")
    for i in range(3):
        k.shell(.52 + i * .05, 0, 26, thick=.05, mat=ST, loc=(0, 0, -.68 - i * .13), s=(1, .70, 1))
        k.torus(.515 + i * .05, .018, (0, 0, -.68 - i * .13), "Gold", s=(1, .70, 1))
    iron.wings(k, (0, -.40, .22), .52, "Gold")


def boot(k, x, y=0.0):
    with k.at((x, y, 0)):
        with k.carve():
            k.lathe([(.20, -.36), (.19, -.10), (.215, .20), (.24, .44)], "Leather", (0, .10, 0), seg=28)
            k.ball(.20, (0, .08, -.40), "Leather", s=(1, 1.1, 1))
            k.ball(.20, (0, -.24, -.47), "Leather", s=(.98, 1.35, .72))
        with k.carve():
            k.ball(.185, (0, -.24, -.585), "Dark", s=(1.02, 1.42, .30))
            k.ball(.185, (0, .08, -.585), "Dark", s=(1.0, 1.15, .30))
        k.box((.30, .26, .11), (0, .13, -.67), "Dark", bevel=.03)
        k.torus(.245, .042, (0, .10, .44), "Gold")
        k.torus(.205, .026, (0, .10, -.08), "Gold")
        k.shell(.225, 10, 78, a0=-165, a1=-15, thick=.03, mat="Gold", loc=(0, -.27, -.52), s=(1, 1.35, .80))
        for i in range(3):
            k.box((.26, .05, .034), (0, -.10 - i * .012, .20 - i * .13), "Gold", (-6, 0, 0), .01)


def feathered(k, sx, at, size, rows=6, mat="Ivory"):
    """A small wing that points outwards and up."""
    with k.at(at, 0, 0, 0 if sx > 0 else 180, size):
        k.tube([(0, 0, 0), (.18, 0, .20), (.44, 0, .40)], [.055, .050, .020], "Gold", 16)
        for row, (n, ln, y, w) in enumerate(((rows, .62, .0, .085), (rows - 1, .36, -.035, .070))):
            for i in range(n):
                f = i / (n - 1)
                p = Vector((0, y, 0)).lerp(Vector((.42, y, .38)), f)
                with k.at(p, 0, 118 - 62 * f):
                    q = ln * (.55 + .55 * f)
                    k.plate([(-.02, 0), (w * .8, .10 * q), (w, .62 * q), (.02, q), (-w * .8, .66 * q), (-w * .7, .12 * q)], .030, mat, bevel=.008)


def winged_boots(k):
    for sx in (1, -1):
        boot(k, sx * .30, sx * -.10)
        feathered(k, sx, (sx * .48, .02 - sx * .10, .02), 1.0)


def longscope(k):
    with k.at((0, 0, .02), 14, 0, -52):
        for i, (r, y, ln, mat) in enumerate(((.16, 1.0, .62, "Leather"), (.21, .42, .66, WD), (.27, -.20, .74, "Leather"))):
            k.cyl(r, r, ln, (0, y, 0), mat, (90, 0, 0), 40)
            for q in (0, ln):
                k.lathe([(r, -.05), (r + .035, -.035), (r + .035, .035), (r, .05)], "Gold", (0, y - q, 0), (90, 0, 0), 40)
        k.lathe([(.27, 0), (.33, .04), (.35, .12), (.34, .16), (.28, .16)], "Gold", (0, -.92, 0), (90, 0, 0), 40)
        k.ball(.29, (0, -1.02, 0), "AetherGlow", s=(1, .22, 1))
        k.lathe([(.15, 0), (.20, .03), (.20, .10), (.12, .12)], "Gold", (0, 1.02, 0), (-90, 0, 0), 32)
        with k.at((0, -.10, .27)):
            k.cyl(.06, .06, .16, (0, 0, -.02), "Gold", seg=20)
            k.torus(.14, .032, (0, 0, .24), "Gold", (90, 0, 0))
            k.ball(.12, (0, 0, .24), "Red", s=(1, .3, 1))


def war_banner(k):
    k.cyl(.042, .042, 2.25, (-.62, 0, -1.18), WD, seg=20)
    for z in (-1.0, -.40, .30, .96):
        k.torus(.048, .020, (-.62, 0, z), "Gold")
    k.lathe([(.05, 0), (.095, .05), (.05, .11), (.10, .18), (.075, .24), (.012, .48)], "Gold", (-.62, 0, 1.06), seg=20)
    k.cyl(.032, .032, 1.36, (-.70, -.03, .92), "Gold", (0, 90, 0), 16)
    k.ball(.055, (.70, -.03, .92), "Gold")
    rows = []
    for i in range(12):
        f = i / 11
        row = []
        for j in range(17):
            x = -.56 + 1.18 * j / 16
            wave = math.sin(j * .75 + f * 2.2) * .075 * (.25 + f)
            tail = .30 * (abs(j - 8) / 8) * max(0, f - .55) / .45
            row.append((x, -.03 + wave, .90 - f * 1.46 - tail))
        rows.append(row)
    k.drape(rows, "Red", .035)
    for i in (0, 16):
        k.line([(r[i][0], r[i][1] - .016, r[i][2]) for r in rows], .024, "Gold")
    k.line([(p[0], p[1] - .016, p[2]) for p in rows[-1]], .024, "Gold")
    with k.at((.03, -.10, .14)):
        k.plate([(-.26, -.22), (.26, -.22), (.34, .22), (.14, .02), (0, .30), (-.14, .02), (-.34, .22)], .07, "Gold", bevel=.018)
        k.box((.56, .085, .07), (0, 0, -.30), "Gold", bevel=.015)


def vampire_fang(k):
    k.line([(math.sin(math.radians(a)) * .70, .10, .60 + math.cos(math.radians(a)) * .42) for a in range(-118, 119, 12)], .030, "Gold")
    with k.at((0, 0, .18)):
        k.lathe([(.20, -.12), (.26, -.06), (.24, .06), (.16, .14), (.07, .20)], "Gold", seg=32)
        for i in range(8):
            a = math.tau * i / 8
            k.ball(.035, (math.cos(a) * .255, math.sin(a) * .255, -.02), "Red")
        k.torus(.075, .026, (0, 0, .25), "Gold", (90, 0, 0))
    k.tube([(0, 0, .12), (.02, -.02, -.24), (-.02, -.10, -.64), (-.10, -.24, -.98)], [.215, .195, .115, .012], "Bone", 32)
    for sx in (1, -1):
        k.tube([(sx * .42, .06, .30), (sx * .45, .02, .06), (sx * .43, -.05, -.18), (sx * .38, -.12, -.36)], [.105, .095, .055, .008], "Bone", 24)
        k.lathe([(.10, -.05), (.13, 0), (.10, .08), (.03, .13)], "Gold", (sx * .42, .06, .32), seg=24)
    k.lathe([(.004, .16), (.045, .05), (.075, -.05), (.05, -.12), (.01, -.14)], "Red", (-.10, -.26, -1.12), seg=24)


def thorn_mail(k):
    plate_armor(k)
    for x, y, z, rx, ry in ((-.26, -.36, .28, 80, -14), (.26, -.36, .28, 80, 14), (-.24, -.32, -.30, 96, -12), (.24, -.32, -.30, 96, 12), (-.72, 0, .72, 0, -24), (.72, 0, .72, 0, 24), (-.98, -.06, .46, 20, -66), (.98, -.06, .46, 20, 66), (-.84, -.26, .50, 54, -30), (.84, -.26, .50, 54, 30)):
        with k.at((x, y, z), rx, ry):
            k.lathe([(.085, -.05), (.10, 0), (.075, .05)], "Gold", seg=20)
            k.tube([(0, 0, 0), (.0, .01, .14), (.02, .04, .30), (.05, .08, .42)], [.070, .055, .030, .004], "Bone", 16)


def jaws(k, chain=True):
    k.lathe([(.60, -.70), (.62, -.64), (.52, -.60), (.10, -.58)], "Dark", seg=48)
    k.lathe([(.27, -.60), (.28, -.53), (.20, -.49)], "Gold", seg=32)
    k.ball(.15, (0, 0, -.49), "Red", s=(1, 1, .5))
    k.box((2.02, .16, .08), (0, 0, -.68), ST, bevel=.02)
    for sx in (1, -1):
        k.cyl(.10, .10, .22, (sx * .92, .11, -.62), ST, (90, 0, 0), 24)
        aether.bolt(k, (sx * .92, -.12, -.62), .05)
    if chain:
        for i in range(4):
            k.torus(.085, .026, (.98 + i * .06, -.20 - i * .13, -.70), ST, (0, 0 if i % 2 else 80, 60), s=(1.35, 1, 1))


def spike_trap(k):
    jaws(k, False)
    for s in (0, 1):
        with k.at((0, 0, -.60), rx=-44 if s else 44):
            k.torus(.88, .058, (0, 0, 0), ST, (0, 0, 180 * s), 180)
            for i in range(8):
                a = math.radians(11 + i * 22.6 + 180 * s)
                with k.at((math.cos(a) * .88, math.sin(a) * .88, 0), 0, 0, math.degrees(a)):
                    k.lathe([(.085, 0), (.060, .16), (.004, .42)], ST, seg=4)


def counter_sigil(k):
    hoop(k, 1.0, "Gold", .050)
    hoop(k, .87, "EldGlow", .030)
    k.lathe([(.80, 0), (.82, .03), (.78, .05)], "IronDeep", (0, .06, 0), (90, 0, 0), 56)
    for i in range(16):
        a = math.tau * i / 16
        k.ball(.034, (math.cos(a) * 1.0, -.045, math.sin(a) * 1.0), "Red" if i % 4 == 0 else ST)
    for r in (42, -42):
        with k.at((0, -.10 if r > 0 else -.02, -.06), 0, r):
            k.plate([(-.085, -.40), (.085, -.40), (.075, .66), (0, .88), (-.075, .66)], .06, ST, bevel=.022)
            k.box((.42, .11, .075), (0, 0, -.42), "Gold", bevel=.02)
            k.lathe([(.040, -.76), (.052, -.62), (.040, -.45)], "Leather", seg=18)
            k.ball(.070, (0, 0, -.80), "Gold")
    with k.at((0, -.20, .0)):
        k.ball(.15, (0, 0, 0), "AetherGlow", s=(1, .6, 1))
        k.torus(.165, .030, (0, 0, 0), "Gold", (90, 0, 0))


def pawn(k, mat, trim="Gold"):
    k.lathe([(.44, 0), (.46, .06), (.40, .13), (.28, .22), (.20, .42), (.165, .72), (.20, .80)], mat, seg=40)
    k.torus(.415, .035, (0, 0, .13), trim)
    k.lathe([(.20, .78), (.31, .82), (.30, .88), (.17, .93)], trim, seg=40)
    k.ball(.275, (0, 0, 1.13), mat)


def royal_switch(k):
    with k.at((-.50, .10, -.78)):
        k.lathe([(.42, 0), (.44, .06), (.37, .14), (.25, .26), (.175, .60), (.155, .96), (.22, 1.08), (.24, 1.12)], "Ivory", seg=40)
        k.torus(.39, .035, (0, 0, .14), "Gold")
        k.torus(.19, .030, (0, 0, 1.03), "Gold")
        with k.at((0, 0, 1.16), s=1.25):
            crest(k, "king", "Ivory")
    with k.at((.54, -.14, -.86), s=.90):
        pawn(k, "IronDeep")
    for s in (0, 180):
        k.torus(.98, .035, (0, 0, .02), "AetherGlow", (90, s, 0), 118, 32, 60)
        a = math.radians(32 if s else 212)
        with k.at((math.cos(a) * .98 * (1 if s else 1), 0, .02 + math.sin(a) * .98 * (-1 if s else -1)), 0, 30 if s else 210):
            k.lathe([(.12, -.10), (.004, .14)], "AetherGlow", seg=24)


# --- Iron Sovereignty -------------------------------------------------------

def blueprints(k):
    rows = [[(x / 14 * 1.56 - .78, -.02 - .05 * math.sin(math.pi * x / 14), .52 - 1.04 * i / 6) for x in range(15)] for i in range(7)]
    k.drape(rows, "AetherMain", .03)
    for z in (-.56, .56):
        k.cyl(.10, .10, 1.62, (-.81, 0, z), "Paper", (0, 90, 0), 32)
        k.cyl(.045, .045, 1.86, (-.93, 0, z), WD, (0, 90, 0), 20)
        for sx in (1, -1):
            k.lathe([(.05, 0), (.075, .03), (.055, .07), (.02, .09)], "Gold", (sx * .90, 0, z), (0, 90 * sx, 0), 20)
        k.torus(.105, .018, (-.55, 0, z), "Red", (0, 90, 0))
    with k.at((-.30, -.075, .06)):
        k.torus(.25, .013, (0, 0, 0), "Ivory", (90, 0, 0))
        k.torus(.11, .013, (0, 0, 0), "Ivory", (90, 0, 0))
        for i in range(8):
            a = math.tau * i / 8
            k.box((.075, .026, .085), (math.cos(a) * .285, 0, math.sin(a) * .285), "Ivory", (0, 90 - math.degrees(a), 0), .006)
        k.line([(-.40, 0, 0), (.40, 0, 0)], .008, "Ivory")
        k.line([(0, 0, -.38), (0, 0, .38)], .008, "Ivory")
    for i in range(5):
        k.box((.46 if i % 2 else .34, .026, .026), (.44 - (0 if i % 2 else .06), -.072, .30 - i * .13), "Ivory", bevel=.004)
    with k.at((.38, -.17, -.34), 0, 62):
        k.lathe([(.040, -.30), (.040, .22), (.004, .36)], "Gold", seg=6)


def syringe(k, mat):
    with k.at((0, 0, -.02), ry=40):
        k.lathe([(.205, -.38), (.215, -.30), (.215, .44), (.205, .50)], mat, seg=40)
        for a in range(4):
            t = math.tau * a / 4 + .3
            k.box((.05, .05, .92), (math.cos(t) * .215, math.sin(t) * .215, .06), "IronMain", (0, 0, math.degrees(t)), .012)
        for z in (-.40, .06, .50):
            k.lathe([(.22, -.05), (.265, -.035), (.265, .035), (.22, .05)], "IronAccent" if z else ST, (0, 0, z), seg=40)
        for a in range(6):
            aether.bolt(k, (math.cos(math.tau * a / 6) * .265, math.sin(math.tau * a / 6) * .265, .50), .022, (90, 0, math.degrees(math.tau * a / 6) + 90))
        k.lathe([(.13, -.62), (.16, -.56), (.17, -.44)], ST, seg=32)
        k.lathe([(.055, -.76), (.075, -.70), (.075, -.60)], "Gold", seg=24)
        k.lathe([(.004, -1.22), (.020, -1.14), (.024, -.74)], ST, seg=16)
        k.cyl(.055, .055, .42, (0, 0, .52), ST, seg=20)
        k.lathe([(.17, .90), (.20, .94), (.19, 1.0), (.10, 1.02)], "Red", seg=32)
        for sx in (1, -1):
            k.torus(.12, .036, (sx * .34, 0, .52), ST, (90, 0, 0))


def overdrive(k):
    syringe(k, "IronGlow")


def conscription(k):
    for x, y, s in ((-.60, .34, .82), (.60, .34, .82), (0, -.20, 1.06)):
        with k.at((x, y, -.92), s=s):
            pawn(k, "IronMain")
            with k.at((0, 0, 1.13)):  # a helmet with a badge
                k.shell(.315, -4, 88, thick=.045, mat="IronDeep", s=(1, 1.08, 1))
                k.torus(.325, .032, (0, 0, -.02), "Gold", s=(1, 1.10, 1))
                k.ball(.050, (0, -.33, .12), "Red", s=(1, .6, 1))
                k.lathe([(.05, .29), (.055, .33), (.02, .37)], "Gold", seg=20)


def jump_jets(k):
    k.box((.62, .26, .70), (0, .10, .06), "IronMain", bevel=.07)
    iron.vent(k, (0, -.045, .20), .34, .22, n=4)
    iron.skull(k, (0, -.08, -.14), 1.0)
    for sx in (1, -1):
        with k.at((sx * .52, 0, 0)):
            k.lathe([(.22, -.34), (.27, -.26), (.28, .28), (.24, .48), (.13, .66), (.02, .74)], "IronMain", seg=40)
            k.torus(.283, .030, (0, 0, .28), "Gold")
            k.torus(.278, .030, (0, 0, -.22), "Gold")
            k.box((.05, .05, .40), (0, -.28, .02), "Red", bevel=.012)
            k.lathe([(.16, -.32), (.19, -.42), (.27, -.60), (.25, -.61), (.12, -.46)], ST, seg=40)
            k.lathe([(.17, -.52), (.20, -.66), (.15, -.90), (.06, -1.12), (.004, -1.26)], "IronGlow", seg=32)
            for a in range(8):
                t = math.tau * a / 8
                aether.bolt(k, (math.cos(t) * .275, math.sin(t) * .275, .02), .020, (90, 0, math.degrees(t) + 90))
        aether.cable(k, [(sx * .16, -.02, .38), (sx * .28, -.16, .52), (sx * .44, -.20, .44), (sx * .48, -.22, .30)], .034, "Red")
        k.box((.16, .12, .14), (sx * .28, .12, .10), ST, bevel=.02)


def mine(k, x, y, s=1.0):
    with k.at((x, y, -.44), s=s):
        k.lathe([(.44, -.06), (.50, 0), (.50, .10), (.44, .18), (.30, .22)], "IronMain", seg=48)
        k.torus(.50, .028, (0, 0, .05), ST)
        k.lathe([(.20, .20), (.21, .28), (.16, .32)], "Gold", seg=32)
        k.ball(.145, (0, 0, .31), "Red", s=(1, 1, .7))
        for i in range(6):
            a = math.tau * i / 6 + .3
            with k.at((math.cos(a) * .355, math.sin(a) * .355, .19)):
                k.lathe([(.050, 0), (.040, .07), (.018, .09), (.016, .20)], ST, seg=16)
            k.box((.10, .16, .05), (math.cos(a) * .50, math.sin(a) * .50, .05), "Gold", (0, 0, math.degrees(a)), .012)


def minefield(k):
    iron_ground = [(-.30, -.92, .20), (.55, -.80, .13), (-.85, -.20, .14), (.98, .02, .12), (.02, .30, .16), (-.18, -.10, .10)]
    for x, y, s in iron_ground:
        k.ball(s, (x, y, -.52), "Rock", s=(1.2, 1, .7), r=(20 * x, 30, 50 * y))
    k.lathe([(1.12, -.62), (1.10, -.54), (.96, -.50)], "Rock", seg=20)
    mine(k, 0, -.46, 1.08)
    mine(k, -.60, .42, .88)
    mine(k, .64, .36, .88)


# --- Eldritch Pact ----------------------------------------------------------

def infest(k):
    eldritch.sac(k, (0, 0, 0), .40, s=(1, 1, 1))
    for i in range(14):
        z = 1 - 2 * (i + .5) / 14
        r = math.sqrt(1 - z * z)
        a = i * 2.4 + .6
        d = Vector((math.cos(a) * r, math.sin(a) * r, z))
        side = d.orthogonal().normalized() * .10
        k.tube([d * .34, d * .56 + side, d * .74 - side * .4, d * .86], [.085, .055, .045, .040], "EldAccent", 14)
        k.ball(.105, d * .92, "EldGlow")
    eldritch.eye(k, (0, -.38, .02), .17)


def brood_surge(k):
    eldritch.creep(k, -.86, .95, seed=3)
    for x, y, s, r in ((-.58, .30, .84, 24), (.62, .34, .80, -20), (0, -.40, 1.02, 0)):
        with k.at((x, y, -.84), s=s, rz=r):
            k.bones.clear()
            k.bones["root"] = (Vector((0, 0, 0)), None)
            k.chains.clear()
            special.helling(k)
    k.acts.clear()


def dark_rebirth(k):
    eldritch.creep(k, -.86, .88, seed=5)
    with k.at((0, 0, -.88)):
        k.lathe([(.50, 0), (.40, .14), (.26, .30), (.20, .44)], "EldMain", seg=32)
    # a hand of bone that comes out of the ground
    k.tube([(.10, .04, -.66), (.12, .02, -.30), (.05, 0, .06)], [.10, .085, .10], "Bone", 18)
    k.tube([(-.02, .06, -.66), (-.03, .04, -.30), (-.02, .02, .06)], [.085, .070, .085], "Bone", 18)
    with k.carve():
        k.ball(.20, (.02, 0, .22), "Bone", s=(1.10, .60, 1.0))
        k.ball(.15, (.02, 0, .06), "Bone", s=(1.0, .70, .8))
    for i, (x, tilt, ln) in enumerate(((-.17, -.26, .92), (-.06, -.09, 1.06), (.07, .08, 1.02), (.18, .24, .88))):
        pts = [(x, 0, .34), (x + tilt * .34, -.05, .34 + .30 * ln), (x + tilt * .62, -.18, .34 + .52 * ln), (x + tilt * .72, -.33, .34 + .60 * ln)]
        for j in range(3):
            k.tube([pts[j], Vector(pts[j]).lerp(Vector(pts[j + 1]), .5), pts[j + 1]], [.060, .042, .054], "Bone", 14)
        k.tube([pts[3], (pts[3][0] + tilt * .10, pts[3][1] - .12, pts[3][2] - .03), (pts[3][0] + tilt * .14, pts[3][1] - .19, pts[3][2] - .14)], [.050, .034, .004], "EldDeep", 12)
    k.tube([(-.14, -.04, .12), (-.34, -.10, .26), (-.44, -.20, .44), (-.42, -.30, .58)], [.065, .050, .046, .006], "Bone", 14)
    eldritch.eye(k, (.02, -.13, .22), .105)
    for i, a in enumerate((20, 95, 170, 250, 320)):
        eldritch.tentacle(k, "t%d" % i, a, .42, -.80, .60, .10)
    eldritch.eggs(k, [(-.52, -.44, -.80, .13), (.56, -.40, -.80, .15), (.34, -.62, -.82, .09)])


def parasite_crown(k):
    k.torus(.56, .085, (0, 0, .02), "Gold")
    k.torus(.56, .040, (0, 0, .18), "Gold")
    k.lathe([(.55, .0), (.57, .10), (.60, .22)], "EldDeep", seg=48)
    for i in range(8):
        a = math.tau * i / 8
        with k.at((math.cos(a) * .59, math.sin(a) * .59, .18), 0, 16, math.degrees(a)):
            big = i % 2 == 0
            k.lathe([(.12, 0), (.085, .18), (.030, .42 if big else .30), (.018, .46 if big else .33)], "Gold", seg=20)
            k.ball(.060 if big else .045, (0, 0, .50 if big else .37), "EldGlow")
    for i in range(7):
        a = math.tau * i / 7 + .5
        c, s = math.cos(a), math.sin(a)
        k.tube([(c * .52, s * .52, .02), (c * .74, s * .74, -.16), (c * .72, s * .72, -.46), (c * .52, s * .52, -.70), (c * .58, s * .58, -.92)], [.095, .085, .062, .040, .006], "EldMain" if i % 2 else "EldFlesh", 18)
    eldritch.eye(k, (0, -.62, .06), .20)
    for sx in (1, -1):
        eldritch.eye(k, (sx * .42, -.46, .04), .10, (sx * .7, -1, 0))


def spore_sac(k):
    eldritch.creep(k, -.92, .62, seed=2)
    k.lathe([(.16, -.92), (.24, -.74), (.52, -.56), (.70, -.18), (.68, .16), (.46, .46), (.22, .62), (.15, .78), (.22, .90), (.16, .94)], "EldMain", seg=40)
    for i in range(7):
        a = math.tau * i / 7
        k.tube([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((.18, -.88), (.52, -.60), (.72, -.18), (.70, .16), (.46, .48), (.20, .66))], [.045, .050, .040, .036, .036, .040], "EldFlesh", 14)
    for i, (a, z, r) in enumerate(((-92, -.10, .21), (-50, .18, .14), (-134, .20, .15), (-62, -.34, .15), (-120, -.38, .14), (-10, -.06, .17), (170, -.05, .17), (60, .1, .17), (-88, .36, .11), (-24, -.40, .11))):
        t = math.radians(a)
        q = .70 - abs(z) * .34
        eldritch.sac(k, (math.cos(t) * q, math.sin(t) * q, z), r, s=(1, 1, 1), veins=3)
    for i in range(5):
        a = math.tau * i / 5
        k.tube([(math.cos(a) * .16, math.sin(a) * .16, .86), (math.cos(a) * .26, math.sin(a) * .26, 1.02), (math.cos(a) * .40, math.sin(a) * .40, 1.02)], [.050, .036, .004], "EldAccent", 12)
    k.ball(.10, (.02, 0, 1.02), "EldGlow")


# --- Dragon Soul ------------------------------------------------------------

def egg_shape(k, mats):
    k.voxel = .0072
    size = 1.26
    smooth = special.scales(k, [(r * size, h * size) for r, h in special.EGG], -.95, mats, 9, .158 * size, size)
    with k.kind("sac", join=True):
        k.lathe([(p.x * .965, p.z - .95) for p in smooth], "DragonGlow", seg=64)


def straw(k):
    dice = random.Random(4)
    for i in range(44):
        a = math.tau * i / 44
        r = .56 + dice.random() * .22
        p = Vector((math.cos(a) * r, math.sin(a) * r, -.98 + dice.random() * .16))
        d = Vector((-math.sin(a), math.cos(a), dice.uniform(-.25, .25))) * .36
        k.tube([p - d, p + Vector((math.cos(a), math.sin(a), .4)) * .05, p + d], [.022, .034, .016], WD, 8)


def egg_wings(k):
    egg_shape(k, ("DragonMain", "DragonMain", "DragonDeep"))
    for i, sx in enumerate((1, -1)):
        with k.at((0, .20, .02), s=1.0):
            dragon.pinion(k, i, (sx * .50, .02, .06), (sx * .74, .06, .46), (sx * .86, .02, .92), [(sx * 1.34, .10, .98), (sx * 1.38, .14, .44), (sx * 1.18, .14, .02), (sx * .84, .08, -.26)], (sx * .52, .02, -.24), "Red", "DragonMain", .026, "root", 1.2)
    straw(k)


def egg_eye(k):
    egg_shape(k, ("JadeSkin", "JadeSkin", "Jade"))
    lid = [(-.52, .0), (-.28, .21), (0, .29), (.28, .21), (.52, 0), (.28, -.21), (0, -.29), (-.28, -.21)]
    with k.at((0, -.60, -.08), 4):
        k.plate(flat(lid, 1.12), .26, "JadeSkin", bevel=.05)
        k.line([(x * 1.06, -.13, z * 1.06) for x, z in lid + lid[:1]], .034, "Gold", closed=True)
        k.ball(.40, (0, .10, 0), "Fire", s=(1.10, .72, .66))
        k.ball(.20, (0, -.12, 0), "Dark", s=(.24, .55, 1.15))
    straw(k)


def incubate(k):
    with k.at((0, 0, .24), s=.80):
        egg_shape(k, ("DragonMain", "DragonMain", "DragonDeep"))
    k.lathe([(.42, -1.02), (.62, -.96), (.86, -.74), (.92, -.60), (.84, -.60), (.66, -.76)], "Gold", seg=48)
    k.torus(.90, .040, (0, 0, -.62), "Gold")
    for i in range(10):
        a = math.tau * i / 10
        k.ball(.050, (math.cos(a) * .80, math.sin(a) * .80, -.82), "Jade")
    for i in range(3):
        a = math.tau * i / 3 - math.pi / 2
        k.tube([(math.cos(a) * .52, math.sin(a) * .52, -.96), (math.cos(a) * .70, math.sin(a) * .70, -1.06), (math.cos(a) * .72, math.sin(a) * .72, -1.22)], [.085, .070, .050], "Gold", 16)
    for i in range(9):
        a = math.tau * i / 9 + .2
        dragon.flame(k, (math.cos(a) * .72, math.sin(a) * .72, -.70), .74 if i % 2 else .56)


def wyrmfire(k):
    k.voxel = .0072
    k.bone("mhead", (0, 0, 0))
    with k.at((.30, .20, .12), 0, 0, -48):
        k.tube([(0, .05, -.10), (0, .36, -.34), (.04, .56, -.74), (.10, .60, -1.14)], [.24, .27, .32, .36], "DragonMain", 32)
        with k.at((0, 0, 0), 14, s=2.05):
            dragon.dragon_head(k, open_=26)
    for i, (r, d) in enumerate(((.10, .72), (.15, .92), (.21, 1.16), (.28, 1.44))):
        with k.at((.30 - d * .74, .20 - d * .66, .02 - d * .26), 0, -62, 20):
            k.lathe([(.02, -r * 1.2), (r * .8, -r * .5), (r, 0), (r * .8, r * .7), (.01, r * 2.2)], "Fire", seg=28)
            for j in range(4):
                a = math.tau * j / 4 + i
                k.tube([(math.cos(a) * r * .7, math.sin(a) * r * .7, -r * .4), (math.cos(a) * r * 1.15, math.sin(a) * r * 1.15, r * .5), (math.cos(a) * r * .9, math.sin(a) * r * .9, r * 1.9)], [r * .30, r * .22, .004], "Fire", 12)


def dragonscale(k):
    one = [(-.35, .34), (0, .42), (.35, .34), (.38, -.04), (.20, -.40), (0, -.60), (-.20, -.40), (-.38, -.04)]
    for row in range(3):
        n = 3 - row % 2
        for i in range(n):
            x = (i - (n - 1) / 2) * .64
            with k.at((x, -.09 * (2 - row), .56 - row * .50), -11):
                k.plate(one, .11, "JadeSkin" if (row + i) % 2 else "DragonMain", bevel=.045)
                k.tube([(0, -.05, .30), (0, -.085, .0), (0, -.05, -.48)], [.030, .045, .010], "Gold", 14)
                for sx in (1, -1):
                    k.line([(sx * .13, -.062, .26), (sx * .20, -.062, -.02), (sx * .10, -.062, -.34)], .014, "Gold")


def backdraft(k):
    k.lathe([(.98, -.86), (1.0, -.80), (.94, -.74), (.70, -.72)], "DragonDeep", seg=56)
    k.torus(.96, .040, (0, 0, -.77), "Gold")
    for i in range(12):
        a = math.tau * i / 12
        k.ball(.045, (math.cos(a) * .985, math.sin(a) * .985, -.80), "Jade")
    for r, n, h in ((.72, 9, .95), (.40, 6, 1.35)):
        for i in range(n):
            a = math.tau * i / n + r
            dragon.flame(k, (math.cos(a) * r, math.sin(a) * r, -.74), h, tall=1.15)
    dragon.flame(k, (0, 0, -.74), 1.75, 5, 1.2)


# --- Aether-Mech ------------------------------------------------------------

def scrap_drop(k):
    with k.at((0, 0, -.66), s=1.85):
        special.scrap(k)
    k.voxel, k.budget = .008, 24000
    k.plate(arrow(.62, .84, .40), .16, "AetherGlow", (0, 0, .66), (0, 180, 0), .03)


def rebuild(k):
    k.gear(.66, .18, (.20, .18, .02), "AetherMain", (0, 0, 0), 12)
    k.torus(.40, .040, (.20, .08, .02), "Gold", (90, 0, 0))
    k.lathe([(.22, 0), (.21, .05), (.16, .07)], ST, (.20, .10, .02), (90, 0, 0), 36)
    k.ball(.13, (.20, .03, .02), "AetherGlow", s=(1, .6, 1))
    for i in range(6):
        a = math.tau * i / 6
        aether.bolt(k, (.20 + math.cos(a) * .30, .075, .02 + math.sin(a) * .30), .036)
    with k.at((-.16, -.16, -.02), ry=-40):
        k.plate([(-.085, -.70), (.085, -.70), (.105, .52), (-.105, .52)], .11, ST, bevel=.025)
        with k.cut():
            k.box((.075, .10, .86), (0, -.07, -.08), ST, bevel=.02)
        k.plate([(-.20, .46), (.20, .46), (.30, .66), (.28, .94), (.13, 1.04), (.13, .76), (-.13, .76), (-.13, 1.04), (-.28, .94), (-.30, .66)], .16, ST, bevel=.035)
        k.torus(.16, .062, (0, 0, -.80), ST, (90, 0, 0))
        k.box((.21, .135, .11), (0, 0, .40), "AetherAccent", bevel=.02)


def overclock(k):
    k.lathe([(.90, -.14), (1.0, -.08), (1.0, .02), (.96, .05)], "AetherMain", (0, 0, 0), (90, 0, 0), 64)
    k.torus(.91, .075, (0, -.06, 0), "Gold", (90, 0, 0), seg=72)
    k.cyl(.86, .86, .04, (0, -.05, 0), "Ivory", (90, 0, 0), 64)
    for i in range(16):
        a = math.tau * i / 16
        aether.bolt(k, (math.cos(a) * .91, -.13, math.sin(a) * .91), .034)
    for i in range(19):
        a = math.radians(-36 + i * 14)
        big = i % 2 == 0
        k.box((.050 if big else .028, .05, .18 if big else .11), (math.cos(a) * (.64 if big else .68), -.095, math.sin(a) * (.64 if big else .68)), "Red" if i < 6 else "Dark", (0, 90 - math.degrees(a), 0), .008)
    k.torus(.46, .024, (0, -.09, 0), "AetherGlow", (90, 0, 0), 262, 144)
    with k.at((0, -.16, 0), 0, 58):
        k.plate([(-.055, -.16), (.055, -.16), (.014, .62), (-.014, .62)], .05, "Red", bevel=.014)
    k.lathe([(.13, 0), (.12, .06), (.07, .09)], "Gold", (0, -.13, 0), (90, 0, 0), 32)
    with k.at((0, -.08, -.42)):
        k.box((.40, .07, .17), (0, 0, 0), "Dark", bevel=.02)
        for i in range(3):
            k.box((.075, .05, .10), (-.12 + i * .12, -.03, 0), "AetherGlow", bevel=.012)
    k.cyl(.12, .16, .22, (0, 0, 1.0), ST, seg=6, bevel=.02)


def scrap_magnet(k):
    aether.magnet(k, (0, 0, .22), 2.6)
    k.gear(.24, .075, (-.34, -.12, -.74), "Gold", (30, 20, 0), 10)
    k.gear(.17, .070, (.44, -.10, -.80), "AetherMain", (-20, 40, 0), 8)
    k.gear(.11, .055, (.10, -.30, -.60), ST, (50, 10, 0), 8)
    k.cyl(.085, .085, .06, (.06, -.16, -.92), ST, (30, 20, 0), 6, .012)
    k.cyl(.035, .035, .26, (-.02, -.10, -.98), "AetherAccent", (60, 50, 0), 14)


def emp(k):
    k.ball(.50, (0, 0, 0), "AetherDeep")
    for r in ((0, 0, 0), (90, 0, 0), (90, 0, 90)):
        k.lathe([(.50, -.075), (.555, -.055), (.555, .055), (.50, .075)], "AetherMain", (0, 0, 0), r, 56)
        for i in range(12):
            a = math.tau * (i + .5) / 12
            p = rot(*r) @ Vector((math.cos(a) * .555, math.sin(a) * .555, 0))
            k.ball(.026, p[:], ST)
    k.lathe([(.24, 0), (.23, .06), (.17, .09)], "Gold", (0, -.50, 0), (90, 0, 0), 36)
    k.ball(.17, (0, -.56, 0), "AetherGlow", s=(1, .6, 1))
    k.box((.30, .24, .16), (0, 0, .60), ST, bevel=.03)
    k.torus(.15, .034, (0, 0, .76), "Red", (90, 0, 0))
    dice = random.Random(3)
    for i in range(7):
        a = math.tau * i / 7 + .4
        side = Vector((-math.sin(a), 0, math.cos(a)))
        d = Vector((math.cos(a), 0, math.sin(a)))
        pts = [d * q + side * dice.uniform(-.09, .09) + Vector((0, -.12, 0)) for q in (.52, .66, .78, .92, 1.08)]
        for p, q, r0 in zip(pts, pts[1:], (.036, .030, .024, .018)):
            k.line([p, q], r0, "AetherGlow")


ALL = {n: globals()[n] for n in """mend haste aegis insight war_cry recall rune_might rune_ward iron_sword plate_armor
winged_boots longscope war_banner vampire_fang thorn_mail spike_trap counter_sigil royal_switch blueprints overdrive conscription jump_jets minefield
infest brood_surge dark_rebirth parasite_crown spore_sac egg_wings egg_eye incubate wyrmfire dragonscale backdraft scrap_drop rebuild overclock
scrap_magnet emp""".split()}
# How things age: polished, forged, slimy, weathered or oily.
THEMES = {n: t for t, names in {"iron": "blueprints overdrive conscription jump_jets minefield", "eldritch": "infest brood_surge dark_rebirth parasite_crown spore_sac",
          "dragon": "egg_wings egg_eye incubate wyrmfire dragonscale backdraft", "aether": "scrap_drop rebuild overclock scrap_magnet emp"}.items() for n in names.split()}
