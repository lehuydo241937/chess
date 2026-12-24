"""The plain chess set: turned and carved wood with brass inlays. Every piece is made of three
stacked sections, so it can bow, lunge and turn its head without losing its shape."""
from hero import *


def rounds(k, z, r, lines, mat="Team"):
    """A turned moulding: lines are (radius, height) relative to r and z."""
    k.lathe([(r * a, z + b) for a, b in lines], mat, seg=64)


def brass(k, r, z, thick=.014):
    k.torus(r, thick, (0, 0, z), "Gold", seg=64)


def foot(k, rad, body, tall=.30):
    """Plinth and the fluted skirt every piece grows out of. Returns the height of its ground."""
    h = plinth(k, rad)
    k.budget = 15000
    k.bone("hull", (0, 0, h))
    k.bone("stem", (0, 0, h + tall), "hull")
    with k.on("hull"), k.kind("body", join=True):
        k.lathe([(rad * .74, h - .02), (rad * .79, h + .02), (rad * .80, h + .045), (rad * .755, h + .075), (rad * .70, h + .080), (rad * .675, h + .095), (rad * .67, h + .115)], seg=64)
        k.lathe([(rad * .66, h + .10), (rad * .69, h + .125), (rad * .655, h + .165), (rad * .57, h + .205), (body * 1.20, h + .27), (body * 1.06, h + tall + .04), (body * .8, h + tall + .05)], seg=64)
        with k.cut():
            n = 14
            for i in range(n):  # flutes
                a = math.tau * i / n
                k.tube([(math.cos(a) * q, math.sin(a) * q, z) for q, z in ((rad * .720, h + .125), (rad * .690, h + .165), (rad * .61, h + .212), (body * 1.27, h + .272))], [.018, .040, .036, .010], "Team", 10)
    with k.on("hull"), k.kind("body", join=True):
        brass(k, rad * .715, h + .088, .015)
        brass(k, body * 1.13, h + tall + .005, .015)
    k.acts["attack keys"] = [
        (.18, {"hull": (-9, 0, 0), "stem": (-9, 0, 0), "top": (-10, 0, 0), "whole@": (0, .07, .02)}, "out"),
        (.34, {"hull": (13, 0, 0), "stem": (13, 0, 0), "top": (16, 0, 0), "whole@": (0, -.14, .0)}, "in"),
        (.46, {"hull": (11, 0, 0), "stem": (8, 0, 0), "top": (4, 0, 0), "whole@": (0, -.12, .0)}),
        (.74, {"hull": (-3, 0, 0), "stem": (-3, 0, 0), "top": (-4, 0, 0)})]
    k.acts["skill keys"] = [
        (.20, {"hull": (0, 0, 0), "stem@": (0, 0, -.035), "top@": (0, 0, -.035), "whole@": (0, 0, 0)}),
        (.45, {"stem@": (0, 0, .09), "top@": (0, 0, .13), "whole@": (0, 0, .24)}, "out"),
        (.72, {"stem@": (0, 0, .08), "top@": (0, 0, .11), "whole@": (0, 0, .20)}),
        (.94, {"stem@": (0, 0, -.03), "top@": (0, 0, -.03), "whole@": (0, 0, 0)}, "in")]
    k.acts["skill also"] = lambda t, x: {"top": (0, 0, 360 * x * x * (3 - 2 * x))}
    k.acts["idle also"] = lambda t, x: {"stem": (.9 * math.sin(math.tau * x), .8 * math.cos(math.tau * x), 0), "top": (1.6 * math.sin(math.tau * x * 2 - .7), 1.2 * math.sin(math.tau * x - .5), 5 * math.sin(math.tau * x))}
    return h


def stem(k, h, profile, reeds=0, z0=0, z1=0):
    """The turned column, with reeds between two heights."""
    with k.kind("body", join=True):
        k.lathe([(r, h + z) for r, z in profile], seg=64)
        if reeds:
            def at(z):
                for (r0, a), (r1, b) in zip(profile, profile[1:]):
                    if a <= z <= b:
                        return r0 + (r1 - r0) * (z - a) / (b - a)
                return profile[-1][0]
            with k.cut():
                for i in range(reeds):
                    a = math.tau * i / reeds
                    zs = [z0 + (z1 - z0) * q / 8 for q in range(9)]
                    k.tube([(math.cos(a) * (at(z) + .004), math.sin(a) * (at(z) + .004), h + z) for z in zs], [.010] + [.030] * 7 + [.010], "Team", 10)


def collar(k, z, r, trim=True, beads=0):
    """Rings around the neck, one of them brass."""
    with k.kind("body", join=True):
        k.lathe([(r * .60, z - .075), (r * .72, z - .055), (r * .94, z - .015), (r * 1.03, z + .012), (r * 1.03, z + .036), (r * .95, z + .058), (r * .80, z + .062)], seg=64)
        k.lathe([(r * .60, z + .05), (r * .79, z + .066), (r * .82, z + .090), (r * .72, z + .112), (r * .55, z + .115)], seg=64)
        if beads:
            for i in range(beads):
                a = math.tau * i / beads
                k.ball(.021, (math.cos(a) * r * .80, math.sin(a) * r * .80, z + .118), "Gold")
    if trim:
        with k.kind("body", join=True):
            brass(k, r * .885, z + .066, .013)


def pawn(k):
    h = foot(k, .60, .235)
    k.bone("top", (0, 0, h + .92), "stem")
    with k.on("stem"):
        stem(k, h, [(.20, .30), (.235, .33), (.205, .40), (.172, .54), (.158, .68), (.170, .80), (.195, .86)], 8, .40, .76)
        collar(k, h + .87, .30)
    with k.on("top"):
        with k.kind("head", join=True):
            k.lathe([(.12, h + .94), (.155, h + .97), (.150, h + .99), (.165, h + 1.01), (.14, h + 1.03)], seg=48)
            k.ball(.285, (0, 0, h + 1.225))
            k.lathe([(.05, h + 1.485), (.060, h + 1.500), (.050, h + 1.515), (.028, h + 1.530), (.030, h + 1.545), (.010, h + 1.565)], "Gold", seg=30)
        with k.kind("head", join=True):
            brass(k, .287, h + 1.225, .013)


def rook(k):
    h = foot(k, .70, .38)
    k.bone("top", (0, 0, h + 1.16), "stem")
    with k.on("stem"):
        with k.kind("body", join=True):
            k.lathe([(.34, h + .30), (.385, h + .33), (.365, h + .40), (.350, h + 1.02), (.375, h + 1.10), (.40, h + 1.13)], seg=64)
            for row in range(5):  # courses of cut stone
                z, n = h + .455 + row * .125, 11
                r = .357 - row * .003
                for j in range(n):
                    a = math.tau * (j + .5 * (row % 2)) / n
                    k.box((math.tau * r / n * .84, .070, .098), (math.cos(a) * r * 1.0, math.sin(a) * r * 1.0, z), "Team", (0, 0, math.degrees(a) + 90), .012)
            with k.cut():  # the gate and arrow slits
                k.plate([(-.075, 0), (.075, 0), (.075, .17), (.053, .215), (0, .242), (-.053, .215), (-.075, .17)], .14, "Dark", (0, -.385, h + .385))
                for a in (60, 180, 300):
                    with k.at(rz=a):
                        k.box((.046, .18, .19), (0, -.36, h + .83), "Dark", bevel=0)
        with k.kind("body", join=True):  # portcullis
            for x in (-.045, 0, .045):
                k.cyl(.009, .009, .215, (x, -.338, h + .385), "Gold", seg=8)
            for z in (.05, .11, .17):
                k.box((.13, .014, .014), (0, -.338, h + .385 + z), "Gold", bevel=.003)
        collar(k, h + 1.15, .47)
    with k.on("top"):
        with k.kind("head", join=True):
            k.lathe([(.34, h + 1.23), (.40, h + 1.27), (.475, h + 1.35), (.500, h + 1.40), (.500, h + 1.55), (.36, h + 1.55)], seg=64)
            for i in range(14):  # corbels
                a = math.tau * (i + .5) / 14
                k.box((.060, .10, .085), (math.cos(a) * .455, math.sin(a) * .455, h + 1.345), "Team", (0, 0, math.degrees(a) + 90), .014)
            for i in range(7):
                a = math.tau * (i + .5) / 7
                k.box((.255, .125, .235), (math.cos(a) * .447, math.sin(a) * .447, h + 1.635), "Team", (0, 0, math.degrees(a) + 90), .022)
            with k.cut():
                k.cyl(.375, .375, .5, (0, 0, h + 1.47), "Dark", seg=64)
        with k.kind("head", join=True):
            brass(k, .503, h + 1.475, .014)
            for i in range(7):
                a = math.tau * (i + .5) / 7
                with k.facing((math.cos(a) * .512, math.sin(a) * .512, h + 1.64), (math.cos(a), math.sin(a), 0)):
                    k.plate([(0, -.050), (.036, 0), (0, .050), (-.036, 0)], .018, "Gold", bevel=.004)


def crest_line(t):
    """Along the back of the horse's neck, from the withers (0) to between the ears (1)."""
    pts = [Vector(p) for p in ((0, .40, .06), (0, .45, .30), (0, .445, .56), (0, .365, .84), (0, .215, 1.08), (0, .02, 1.245), (0, -.10, 1.27))]
    fine_ = curve(pts, [1] * len(pts), 8)[0]
    return fine_[min(int(t * (len(fine_) - 1)), len(fine_) - 1)]


def knight_head(k):
    """Horse's head on an arched neck, about 1.45 tall, standing on the origin, looking along -Y."""
    with k.on("neck"), k.kind("body", join=True), k.carve():
        k.tube([(0, .02, -.04), (0, .05, .20), (0, .10, .46), (0, .10, .74), (0, .03, .98), (0, -.06, 1.10)], [.31, .285, .240, .195, .165, .15], "Team", 32)
        k.tube([(0, .17, -.02), (0, .23, .24), (0, .255, .52), (0, .205, .80), (0, .085, 1.03), (0, -.05, 1.15)], [.23, .205, .175, .145, .125, .11], "Team", 28)
        k.tube([(0, -.19, .0), (0, -.15, .22), (0, -.09, .48), (0, -.06, .74), (0, -.09, .94)], [.205, .185, .160, .135, .12], "Team", 28)
        for sx in (1, -1):
            k.ball(.17, (sx * .125, -.22, .09), s=(.9, .95, 1.25))  # chest
            k.ball(.17, (sx * .185, .08, .06), s=(.8, 1.3, 1.1))
            k.tube([(sx * .215, -.06, .10), (sx * .195, -.03, .40), (sx * .150, -.03, .70), (sx * .110, -.10, .94)], [.070, .062, .052, .035], "Team", 14)  # the long muscle
    with k.on("mhead"), k.kind("head", join=True), k.carve():
        k.ball(.182, (0, -.10, 1.095), s=(.90, 1.18, .95))
        k.tube([(0, -.12, 1.10), (0, -.33, .985), (0, -.52, .850), (0, -.655, .765)], [.150, .118, .092, .086], "Team", 28)
        k.tube([(0, -.12, 1.225), (0, -.32, 1.085), (0, -.52, .935), (0, -.665, .820)], [.050, .046, .038, .030], "Team", 14)
        k.ball(.056, (0, -.625, .670), s=(1.1, 1.05, .8))
        for sx in (1, -1):
            k.ball(.145, (sx * .078, -.155, .985), s=(.60, 1.02, 1.05))  # cheek
            k.tube([(sx * .070, -.20, .880), (sx * .060, -.35, .795), (sx * .040, -.50, .705), (sx * .022, -.61, .668)], [.066, .052, .042, .036], "Team", 14)
            k.tube([(sx * .125, -.27, 1.045), (sx * .105, -.37, .960), (sx * .078, -.47, .880)], [.026, .022, .012], "Team", 12)
            k.ball(.044, (sx * .053, -.690, .785), s=(.85, 1.1, 1.15))
            k.tube([(sx * .070, .005, 1.200), (sx * .096, .010, 1.290), (sx * .100, -.004, 1.370), (sx * .080, -.030, 1.450)], [.044, .050, .036, .006], "Team", 14)
            k.tube([(sx * .096, -.150, 1.165), (sx * .142, -.205, 1.165), (sx * .152, -.270, 1.120)], [.026, .030, .016], "Team", 12)  # brow
            k.tube([(sx * .148, -.185, 1.075), (sx * .152, -.235, 1.062), (sx * .138, -.285, 1.075)], [.010, .015, .008], "Team", 10)
        with k.cut("soft"):
            for sx in (1, -1):
                k.ball(.024, (sx * .072, -.733, .790), "Dark", s=(.8, 1, 1.35))
                k.tube([(sx * .100, -.034, 1.265), (sx * .108, -.044, 1.340), (sx * .092, -.050, 1.405)], [.020, .024, .006], "Team", 10)
                k.tube([(sx * .030, -.735, .705), (sx * .066, -.665, .715), (sx * .072, -.58, .745)], [.010, .010, .006], "Team", 8)
                k.ball(.036, (sx * .150, -.232, 1.112), "Dark", s=(.8, 1.1, .85))
    with k.on("mhead"), k.kind("head", join=True), k.fine():
        for sx in (1, -1):
            k.ball(.034, (sx * .137, -.232, 1.112), "Dark")
            k.ball(.008, (sx * .166, -.243, 1.124), "Gold")
    for sx in (1, -1):  # mane: combed locks on both sides of a crest
        for i in range(9):
            t = .03 + i * .098
            p, q = crest_line(t), crest_line(min(1, t + .06))
            with k.on("neck" if t < .72 else "mhead"), k.kind("body", join=True):
                s = 1 - .34 * t
                k.tube([p + Vector((sx * .010, -.05, .02)), p + Vector((sx * .085 * s, .025, .0)), p + Vector((sx * .165 * s, -.015, -.095 * s)), p + Vector((sx * .195 * s, -.075, -.20 * s)), p + Vector((sx * .175 * s, -.150, -.27 * s))], [.030, .054 * s, .058 * s, .044 * s, .008], "Team", 16)
    for i in range(12):
        t = .02 + i / 11 * .90
        p, d = crest_line(t), (crest_line(min(1, t + .05)) - crest_line(max(0, t - .05))).normalized()
        with k.on("neck" if t < .72 else "mhead"), k.kind("body", join=True), k.along(p - d * .02, p + d, (0, 1, .3)):
            k.plate([(.02, -.05), (-.045, -.03), (-.075, .035), (-.055, .105), (.02, .07)], .040, "Team", (0, -.015, 0), (0, 0, 90), .010)
    with k.on("mhead"), k.kind("head", join=True):
        for x, ln in ((0, 1), (.040, .8), (-.040, .85)):  # forelock
            k.tube([(x * .4, .0, 1.265), (x, -.115, 1.262), (x * 1.5, -.215, 1.185), (x * 1.7, -.225 - .085 * ln, 1.115 - .04 * ln)], [.024, .034, .028, .005], "Team", 12)
    with k.on("mhead"), k.kind("gear", join=True):  # bridle
        way = Vector((0, -.80, -.60))
        with k.along((0, -.475, .868), Vector((0, -.475, .868)) + way, (0, -.6, .8)):
            k.torus(.104, .0125, (0, .034, 0), "Gold", s=(1, 1.36, 1))
        for sx in (1, -1):
            k.line([(sx * .100, -.470, .845), (sx * .122, -.38, .890), (sx * .166, -.24, .965), (sx * .176, -.13, 1.055), (sx * .145, -.030, 1.185), (sx * .080, .040, 1.262), (0, .070, 1.285)], .0115, "Gold")
            k.line([(sx * .160, -.060, 1.165), (sx * .135, -.135, 1.225), (sx * .070, -.185, 1.236), (0, -.205, 1.232)], .0105, "Gold")
            for p in ((sx * .163, -.072, 1.150), (sx * .108, -.462, .850)):
                with k.facing(p, (sx, 0, .05)):
                    k.lathe([(.034, -.006), (.036, .008), (.022, .018), (.004, .022)], "Gold", r=(90, 0, 0), seg=24)


def knight(k):
    h = foot(k, .68, .36)
    k.budget = 20000
    s = 1.04
    k.chain("neck", [(0, .05 * s, h + .44), (0, .10 * s, h + .44 + .36 * s), (0, .08 * s, h + .44 + .74 * s)], "stem")
    k.bone("mhead", (0, -.04 * s, h + .44 + 1.08 * s), "neck.2")
    with k.on("stem"):
        with k.kind("body", join=True):
            k.lathe([(.32, h + .30), (.365, h + .33), (.355, h + .37)], seg=64)
        collar(k, h + .40, .44, True, 18)
    with k.at((0, .02, h + .48), s=s):
        knight_head(k)
    k.acts["attack keys"] = [
        (.18, {"hull": (-10, 0, 0), "neck": (-22, 0, 0), "mhead": (-12, 0, 0), "whole@": (0, .08, .04)}, "out"),
        (.34, {"hull": (12, 0, 0), "neck": (34, 0, 0), "mhead": (8, 0, 0), "whole@": (0, -.16, .0)}, "in"),
        (.48, {"hull": (9, 0, 0), "neck": (26, 0, 0), "mhead": (-6, 0, 8), "whole@": (0, -.12, .0)}),
        (.74, {"hull": (-3, 0, 0), "neck": (-6, 0, 0)})]
    k.acts["skill keys"] = [
        (.20, {"hull": (4, 0, 0), "neck": (20, 0, 0), "mhead": (10, 0, 0), "whole@": (0, 0, 0)}),
        (.45, {"hull": (-14, 0, 0), "neck": (-26, 0, 0), "mhead": (-16, 0, 0), "whole@": (0, .04, .34)}, "out"),
        (.66, {"hull": (-10, 0, 0), "neck": (-18, 0, 16), "mhead": (6, 0, 14), "whole@": (0, .02, .30)}),
        (.92, {"hull": (4, 0, 0), "neck": (14, 0, 0), "mhead": (4, 0, 0), "whole@": (0, 0, 0)}, "in")]
    k.acts.pop("skill also")
    k.acts.pop("idle also")


def bishop(k):
    h = foot(k, .64, .27)
    k.bone("top", (0, 0, h + 1.36), "stem")
    with k.on("stem"):
        stem(k, h, [(.24, .30), (.27, .33), (.225, .43), (.180, .64), (.158, .88), (.168, 1.02), (.205, 1.10)], 8, .43, .98)
        collar(k, h + 1.12, .355, True, 16)
        collar(k, h + 1.28, .25, False)
    with k.on("top"):
        with k.kind("head", join=True):
            k.lathe([(.12, h + 1.36), (.17, h + 1.375), (.165, h + 1.395), (.235, h + 1.44), (.300, h + 1.54), (.318, h + 1.64), (.300, h + 1.76), (.245, h + 1.91), (.165, h + 2.04), (.085, h + 2.125), (.045, h + 2.15)], seg=64)
            with k.cut():
                k.box((.052, .70, .36), (.165, -.04, h + 1.90), "Dark", (0, 34, 0), 0)
        with k.kind("head", join=True):
            brass(k, .286, h + 1.50, .013)
            k.lathe([(.040, h + 2.135), (.052, h + 2.150), (.040, h + 2.170), (.030, h + 2.180)], "Gold", seg=30)
            k.ball(.066, (0, 0, h + 2.235), "Gold")
            with k.facing((0, -.313, h + 1.665), (0, -1, .10)):  # a cross on the mitre
                k.plate([(-.014, -.10), (.014, -.10), (.014, .020), (.055, .020), (.055, .048), (.014, .048), (.014, .10), (-.014, .10), (-.014, .048), (-.055, .048), (-.055, .020), (-.014, .020)], .026, "Gold", bevel=.004)


def royal(k, h, tall, neck):
    stem(k, h, [(.30, .30), (.335, .33), (.275, .46), (.222, .70), (.190, tall * .78), (.205, tall * .92), (.245, tall)], 9, .47, tall * .90)
    collar(k, h + tall + .02, .43, True, 20)
    collar(k, h + tall + .185, neck)


def queen(k):
    h = foot(k, .70, .33)
    k.bone("top", (0, 0, h + 1.54), "stem")
    z = h + 1.54
    with k.on("stem"):
        royal(k, h, 1.24, .30)
    with k.on("top"):
        with k.kind("head", join=True):
            k.lathe([(.16, z - .02), (.20, z + .01), (.215, z + .08), (.265, z + .20), (.345, z + .36), (.395, z + .455), (.405, z + .50), (.34, z + .51)], seg=64)
            n = 9
            for i in range(n):  # points of the coronet
                a = math.tau * (i + .5) / n
                with k.at((math.cos(a) * .372, math.sin(a) * .372, z + .47), 0, 15, math.degrees(a)):
                    k.plate([(-.112, -.02), (.112, -.02), (.080, .055), (.030, .135), (0, .205), (-.030, .135), (-.080, .055)], .060, "Team", (0, 0, 0), (0, 0, 90), .014)
            with k.cut():
                k.lathe([(.27, z + .42), (.335, z + .56), (.36, z + .9)], "Team", seg=64)
                for i in range(n):
                    a = math.tau * i / n
                    k.tube([(math.cos(a) * q, math.sin(a) * q, zz) for q, zz in ((.262, z + .16), (.330, z + .30), (.398, z + .42))], [.010, .026, .014], "Team", 12)
            k.lathe([(.28, z + .40), (.275, z + .455), (.21, z + .545), (.11, z + .600), (.05, z + .61)], seg=64)
        with k.kind("head", join=True):
            brass(k, .410, z + .475, .015)
            for i in range(9):
                a = math.tau * (i + .5) / 9
                k.ball(.030, (math.cos(a) * .428, math.sin(a) * .428, z + .690), "Gold")
            k.lathe([(.055, z + .60), (.068, z + .615), (.045, z + .635)], "Gold", seg=30)
            k.ball(.092, (0, 0, z + .705), "Gold")
        with k.kind("head", join=True):
            brass(k, .222, z + .055, .012)


def king(k):
    h = foot(k, .74, .36)
    k.bone("top", (0, 0, h + 1.66), "stem")
    z = h + 1.66
    with k.on("stem"):
        royal(k, h, 1.36, .33)
    with k.on("top"):
        with k.kind("head", join=True):
            k.lathe([(.17, z - .02), (.215, z + .01), (.23, z + .08), (.28, z + .21), (.355, z + .37), (.405, z + .455), (.420, z + .50), (.415, z + .56), (.36, z + .595)], seg=64)
            k.lathe([(.35, z + .56), (.345, z + .61), (.28, z + .685), (.17, z + .735), (.07, z + .750)], seg=64)
            with k.cut():
                for i in range(10):
                    a = math.tau * i / 10
                    k.tube([(math.cos(a) * q, math.sin(a) * q, zz) for q, zz in ((.278, z + .17), (.345, z + .32), (.405, z + .425))], [.010, .027, .014], "Team", 12)
        with k.kind("head", join=True):
            brass(k, .425, z + .475, .015)
            brass(k, .424, z + .565, .013)
            for i in range(10):
                a = math.tau * (i + .5) / 10
                k.ball(.026, (math.cos(a) * .425, math.sin(a) * .425, z + .520), "Red" if i % 2 else "Gold")
            for i in range(4):  # arches over the cap
                a = math.tau * (i + .5) / 4
                k.tube([(math.cos(a) * q, math.sin(a) * q, zz) for q, zz in ((.415, z + .57), (.385, z + .665), (.25, z + .745), (.05, z + .785))], [.020, .024, .022, .020], "Gold", 12)
        with k.kind("head", join=True):
            brass(k, .238, z + .055, .012)
            k.ball(.060, (0, 0, z + .800), "Gold")
            k.plate([(-.040, 0), (.040, 0), (.034, .09), (.060, .165), (.150, .135), (.165, .20), (.150, .265), (.060, .235), (.046, .30), (.074, .395), (0, .425), (-.074, .395), (-.046, .30), (-.060, .235), (-.150, .265), (-.165, .20), (-.150, .135), (-.060, .165), (-.034, .09)], .070, "Gold", (0, 0, z + .835), bevel=.013)
            for s in (1, -1):
                k.ball(.024, (0, s * .036, z + 1.035), "Red")


ALL = {"pawn": pawn, "rook": rook, "knight": knight, "bishop": bishop, "queen": queen, "king": king}
