"""Eldritch Pact: rooted brood structures and hunched plague hosts."""
from hero import *

M, A, G, B = "EldMain", "EldAccent", "EldGlow", "Bone"


def tentacle(k, a, out, up, ln, r=.09, mat=M, curl=1.0):
    """Tentacle leaving a point at angle a (radians), curling up at the tip."""
    c, s = math.cos(a), math.sin(a)
    pts, rad = [], []
    for i in range(6):
        t = i / 5
        d = out + ln * t
        pts.append((c * d - s * .10 * math.sin(t * 5), s * d + c * .10 * math.sin(t * 5), up + .32 * curl * (t ** 2) - .12 * math.sin(t * 3.1)))
        rad.append(r * (1 - t * .85))
    k.tube(pts, rad, mat)


def eye(k, loc, r, face=(0, -1, 0)):
    f = Vector(face).normalized()
    k.ball(r, loc, "Paper", 1)
    p = Vector(loc) + f * r * .72
    k.ball(r * .45, p, G, 0)


def mound(k, z, rad, h):
    k.lathe([(rad, z), (rad * .92, z + h * .35), (rad * .62, z + h * .7), (rad * .50, z + h)], M, seg=9)
    for i in range(6):
        tentacle(k, math.tau * i / 6 + .3, rad * .55, z + .10, .42, .10, A if i % 2 else M)


def spire(k, base, z):
    """The structure's body, shaped after its chess piece. Returns top height."""
    if base == "pawn":
        k.lathe([(.34, z), (.26, z + .30), (.40, z + .62), (.38, z + .92), (.16, z + 1.14)], M, seg=8)
        return z + 1.10
    if base == "rook":
        k.lathe([(.50, z), (.42, z + .5), (.46, z + 1.2), (.56, z + 1.45)], M, seg=6)
        for i in range(6):
            a = math.tau * i / 6 + .5
            k.box((.16, .14, .34), (math.cos(a) * .47, math.sin(a) * .47, z + 1.58), B, (0, 0, math.degrees(a)), .03, .6)
        return z + 1.40
    if base == "knight":
        k.tube([(0, .24, z), (0, .30, z + .5), (0, .18, z + 1.0), (0, -.10, z + 1.28)], [.42, .34, .28, .24], M, 8)
        k.box((.34, .66, .34), (0, -.36, z + 1.26), M, (20, 0, 0), .08, .8)
        for sx in (1, -1):
            k.cyl(.08, 0, .42, (sx * .14, .02, z + 1.40), B, (-20, sx * 14, 0), 5)
            k.ball(.07, (sx * .18, -.36, z + 1.36), G, 0)
        for i in range(4):
            k.cyl(.04, 0, .16, (-.10 + i * .066, -.62, z + 1.06), B, (180, 0, 0), 4)
        return z + 1.30
    if base == "bishop":
        k.lathe([(.36, z), (.24, z + .5), (.22, z + 1.0), (.40, z + 1.18), (.34, z + 1.5), (.04, z + 1.95)], M, seg=7)
        k.box((.08, .42, .50), (0, -.16, z + 1.50), G, (0, 0, 0), 0)
        return z + 1.80
    # queen and king: tall crowned brood mothers
    k.lathe([(.48, z), (.40, z + .35), (.24, z + .85), (.34, z + 1.25), (.26, z + 1.55), (.20, z + 1.65)], M, seg=8)
    k.ball(.27, (0, -.04, z + 1.82), M, 1, (1, 1, 1.1))
    for i in range(3):
        k.ball(.05, (-.12 + i * .12, -.27, z + 1.84 + (.06 if i == 1 else 0)), G, 0)
    with k.at((0, 0, z + 2.0)):
        crest(k, base, "Team", .95)
    return z + 1.5


def growths(k, z, x, y, n, tall):
    """Tentacles and curved ribs along the edge of a big structure."""
    for i in range(n):
        a = math.tau * (i + .5) / n
        with k.at((math.cos(a) * x, math.sin(a) * y, z)):
            tentacle(k, a, 0, .02, .55 + .15 * (i % 3), .12, A if i % 2 else M)

    def rib(cx, cy, sx, sy):
        k.tube([(cx, cy, z), (cx * 1.12, cy * 1.06, z + tall * .45), (cx * .98, cy * .96, z + tall * .82), (cx * .62, cy * .74, z + tall)], [.17, .14, .10, .02], B, 6)
    corners(rib, x, y)


def structure(k, base, role):
    if base in ("rook", "knight"):
        rook = base == "rook"
        z = big_plinth(k, 2 if rook else 1, 2)
        with grown(k, z, *((1.85, 1.85, 1.45) if rook else (1.12, 1.75, 1.3))):
            nest(k, base, role, z)
        growths(k, z, *((1.34, 1.34, 9, 1.9) if rook else (.52, 1.36, 7, 1.25)))
        return
    nest(k, base, role, plinth(k, .78))


def nest(k, base, role, z):
    mound(k, z, .66, .34)
    top = spire(k, base, z + .20)
    if base not in ("queen", "king"):
        with k.at((0, -.05 if base == "knight" else 0, top + (.02 if base != "knight" else .12))):
            if base in ("pawn", "rook"):
                crest(k, base, "Team", .95 if base == "pawn" else .8)
    # A banner of skin in the side's colour keeps ownership obvious
    k.plate([(-.17, 0), (.17, 0), (.14, -.44), (0, -.58), (-.14, -.44)], .05, "Team", (0, -.46 if base == "rook" else -.40, z + 1.02), (-10, 0, 0))
    if role == "supporter":  # egg clusters and an open maw
        for a, d, r, h in ((.2, .58, .20, .16), (2.7, .60, .22, .18), (1.4, .60, .18, .14), (-1.0, .62, .17, .13), (4.0, .60, .19, .15)):
            k.ball(r, (math.cos(a) * d, math.sin(a) * d, z + h), G, 1, (1, 1, 1.3))
            k.lathe([(r * 1.05, 0), (r * 1.15, r * .5), (r * .9, r * .9)], A, (math.cos(a) * d, math.sin(a) * d, z), seg=6)
        for sx in (1, -1):
            k.tube([(sx * .30, 0, top - .45), (sx * .62, -.05, top - .25), (sx * .74, -.12, top + .12), (sx * .60, -.18, top + .34)], [.10, .08, .06, .02], A)
            k.ball(.11, (sx * .58, -.18, top + .38), G, 1)
    else:  # bone shell
        for i in range(7):
            a = math.tau * i / 7 + .22
            k.plate([(-.20, 0), (.20, 0), (.24, .5), (0, .92), (-.24, .5)], .09, B, (math.cos(a) * .64, math.sin(a) * .64, z + .02), (12, 0, math.degrees(a) + 90), .02)
        for i in range(5):
            a = math.tau * i / 5
            k.cyl(.08, 0, .40, (math.cos(a) * .34, math.sin(a) * .34, top - .34), B, (0, 52, math.degrees(a)), 5)
        eye(k, (0, -.38, top - .30), .17)


def host(k, base, role):
    """Hunched, clawed carrier of the Virus."""
    if base == "rook":
        z = big_plinth(k, 2, 2)
        with grown(k, z, 1.75, 1.75, 1.4, -.10):
            carrier(k, base, role, z)
        for sx in (1, -1):  # a second pair of legs drags the swollen body along
            k.tube([(sx * .50, .60, z + .95), (sx * 1.30, .82, z + 1.35), (sx * 1.46, 1.16, z + .55), (sx * 1.40, 1.34, z + .04)], [.24, .19, .13, .05], M)
            for i in range(3):
                k.cyl(.07, 0, .34, (sx * (1.16 + i * .10), .84 + i * .10, z + 1.34 - i * .26), B, (-30, sx * 40, 0), 5)
        k.ball(.72, (0, 1.02, z + .82), M, 1, (1.05, 1.0, .9))
        for x, y, h, r in ((.34, 1.30, 1.28, .20), (-.30, 1.10, 1.42, .24), (.04, 1.56, 1.02, .19), (-.52, 1.44, .92, .16)):
            k.ball(r, (x, y, z + h), G, 1)
        return
    if base == "knight":
        z = big_plinth(k, 1, 2)
        with grown(k, z, 1.12, 1.6, 1.25, 0):
            mount(k, z)
        k.ball(.44, (0, 1.12, z + .86), M, 1, (.95, 1.25, .85))  # brood sac
        for x, y, h in ((.16, 1.22, 1.20), (-.18, 1.02, 1.22), (0, 1.52, 1.02)):
            k.ball(.14, (x, y, z + h), G, 1)
        with grown(k, z, 1.25, 1.25, 1.25, .04):
            carrier(k, base, role, z)
        return
    carrier(k, base, role, plinth(k, {"pawn": .62}.get(base, .72)))


def mount(k, z):
    """Skittering thing the knight rides."""
    k.ball(.38, (0, .18, z + .62), M, 1, (.85, 1.5, .8))
    for sx in (1, -1):
        for i, y in enumerate((-.34, .02, .38, .62)):
            k.tube([(sx * .22, y * .8 + .1, z + .60), (sx * .62, y, z + .84), (sx * .74, y * 1.1 - .04, z + .02)], [.07, .06, .02], B)
    k.box((.30, .44, .28), (0, -.52, z + .66), M, (14, 0, 0), .07, .8)
    for sx in (1, -1):
        k.ball(.06, (sx * .12, -.70, z + .74), G, 0)
        k.cyl(.05, 0, .30, (sx * .12, -.40, z + .76), B, (-30, sx * 12, 0), 4)


def carrier(k, base, role, z):
    big = {"pawn": .84, "rook": 1.22, "knight": .96, "bishop": 1.0, "queen": 1.06, "king": 1.16}[base]
    hip = z + (.48 if base != "rook" else .40) * big
    if base == "knight":
        hip = z + .92
    elif base in ("bishop", "queen", "king"):  # robes that end in tentacles
        k.lathe([(.46 * big, z + .06), (.36 * big, z + .35), (.24 * big, hip + .12)], "Team", seg=8)
        for i in range(7):
            tentacle(k, math.tau * i / 7, .28, z + .08, .34 * big, .08, M if i % 2 else A)
    else:
        for sx in (1, -1):
            k.tube([(sx * .16 * big, .05, hip), (sx * .30 * big, -.10, hip - .16), (sx * .26 * big, .08, z + .16), (sx * .27 * big, -.04, z + .03)], [.14 * big, .11 * big, .07 * big, .08 * big], M)
            for t in (-1, 0, 1):
                k.cyl(.035, 0, .16, (sx * .27 * big + t * .05, -.08, z + .04), B, (90, 0, 0), 4)
    s = big if base != "knight" else .82
    # Hunched torso leaning forward
    k.tube([(0, .08, hip), (0, .10, hip + .30 * s), (0, -.06, hip + .60 * s)], [.24 * s, .32 * s, .26 * s], M, 8)
    k.plate([(-.24 * s, 0), (.24 * s, 0), (.18 * s, -.42 * s), (0, -.54 * s), (-.18 * s, -.42 * s)], .06, "Team", (0, -.28 * s, hip + .56 * s), (-14, 0, 0), .01)
    for i in range(4):
        k.cyl(.07 * s, 0, .30 * s, (0, .32 * s - i * .05, hip + (.10 + i * .17) * s), B, (-62 + i * 14, 0, 0), 5)
    head = Vector((0, -.22 * s, hip + .80 * s))
    k.ball(.22 * s, head, M, 1, (1, 1.1, .95))
    k.plate([(-.14 * s, 0), (.14 * s, 0), (.10 * s, -.20 * s), (-.10 * s, -.20 * s)], .12 * s, B, (0, head.y - .16 * s, head.z - .02), (-12, 0, 0), .01)
    for sx in (1, -1):
        k.ball(.055 * s, (sx * .10 * s, head.y - .19 * s, head.z + .06 * s), G, 0)
    if base == "rook":
        for sx in (1, -1):
            k.box((.36, .40, .40), (sx * .44, .02, hip + .74 * s), B, (0, sx * 16, 0), .07, .8)
    with k.at((0, head.y + .02, head.z + .17 * s)):
        if base == "knight":
            for sx in (1, -1):
                k.tube([(sx * .08, 0, 0), (sx * .22, .10, .22), (sx * .18, .0, .44)], [.05, .04, .01], "Team")
        else:
            crest(k, base, "Team", .82 * s)
    sh = hip + .58 * s
    if role == "archer":
        for sx in (1, -1):
            k.tube([(sx * .28 * s, 0, sh), (sx * .48 * s, -.10, sh - .22 * s), (sx * .36 * s, -.42, sh - .20 * s)], [.10 * s, .08 * s, .05 * s], M)
            for t in (-1, 0, 1):
                k.cyl(.025, 0, .13, (sx * .36 * s + t * .04, -.44, sh - .20 * s), B, (100, 0, 0), 4)
        # Stinger tail arching overhead, loaded with spores
        k.tube([(0, .30, hip + .1), (0, .72, hip + .34 * s), (0, .74, hip + .95 * s), (0, .38, hip + 1.42 * s), (0, -.04, hip + 1.52 * s)], [.13 * s, .13 * s, .11 * s, .09 * s, .07 * s], A, 7)
        k.ball(.19 * s, (0, -.10, hip + 1.52 * s), G, 1, (1, 1.2, 1))
        k.cyl(.07 * s, 0, .30, (0, -.24, hip + 1.50 * s), B, (105, 0, 0), 5)
        for sx in (1, -1):
            k.ball(.13 * s, (sx * .24 * s, .24, sh + .16), G, 1)
    else:
        for sx in (1, -1):  # scythe arms
            k.tube([(sx * .28 * s, 0, sh), (sx * .60 * s, .02, sh + .16 * s), (sx * .58 * s, -.30, sh + .10 * s)], [.13 * s, .10 * s, .09 * s], M)
            with k.at((sx * .58 * s, -.32, sh + .14 * s), rx=0, rz=sx * -8, s=s):
                k.plate([(-.03, .08), (-.10, -.10), (-.34, -.42), (-.56, -.84), (-.20, -.58), (.10, -.22), (.12, .04)], .07, B, r=(0, 0, 90))
        k.ball(.15 * s, (0, -.20 * s, hip + .22 * s), G, 1, (1.2, .8, 1))


def hero(k, base, role):
    if base == "king" and role in ("supporter", "tanker"):
        return structure(k, base, role)
    (structure if role in ("supporter", "tanker") else host)(k, base, role)


ALL = make_all(hero)
