"""The cover pictures: what is painted behind, before and around the figures.
Units: a WIDE picture is 1920 x 1080, a TALL one 1080 x 1620."""
import math

import numpy as np
import torch
import torch.nn.functional as F
from ink import GPU, Figure, Sheet, blur, draw, drops, hexed, lay, over, paper, step, times, warp

IVORY = "#f3e6c8"
IRON = {"IronMain": "#3f5672", "IronDeep": "#2a3648", "IronAccent": "#c98a3a", "IronGlow": "#ff9a3c", "Steel": "#9fa9b4", "Gold": "#dca445", "Team iron": "#e6dcc3", "Bone": "#ecdcb4", "Leather": "#7a4a2c", "Red": "#b32c20", "Paper": "#e8d6a8", "Wood": "#7d4f2b"}
ELDRITCH = {"EldMain": "#6d2f7d", "EldDeep": "#35184a", "EldFlesh": "#c04a66", "EldAccent": "#9a3a72", "EldGlow": "#b8f03a", "Eye": "#e6d9a0", "Team eldritch": "#eadfc0", "Bone": "#eadfbe", "Slime": "#5d2a6c"}
DRAGON = {"DragonMain": "#c4301e", "DragonDeep": "#7e1a1a", "Lacquer": "#a8241c", "Fire": "#ee7a24", "DragonGlow": "#ffb23a", "Belly": "#eec06c", "DragonAccent": "#dda03a", "Jade": "#2f9270", "JadeSkin": "#2c7f62", "Team dragon": "#f0e3c6", "Red": "#96201a", "Ivory": "#f0e3c6"}
AETHER = {"AetherMain": "#c47a4a", "AetherDeep": "#75452f", "AetherAccent": "#1f8f92", "AetherGlow": "#6fe6ff", "Visor": "#123c4c", "Team aether": "#efe6ce", "Ivory": "#efe6ce"}
COMMON = {"Dark": "#2b2630", "Core": "#2b2630", "Stone": "#6f6a72", "Rock": "#4a4450", "Ring": "#f3e6c8", "Glass": "#9fd8e0", "Team normal": "#efe3c8", "Gold": "#dca445", "Steel": "#a6adb4", "*": "#5a4a50"}
ALL_PAINT = {**ELDRITCH, **DRAGON, **AETHER, **IRON, **COMMON}


def sheet(tall, draft, seed):
    w, h = ((1080, 1620) if draft else (1800, 2700)) if tall else ((1920, 1080) if draft else (2560, 1440))
    return Sheet(w, h, seed)


def put(pic, drawn):
    a, m = drawn
    return pic * (1 - m) + a * m


def pawn_shape(s, place):
    """The outline of a Pawn as a letter."""
    x, foot, tall = place
    m = Figure("cast", Sheet(3600, 1200)).cut(5)
    h = int(tall * 1.16 * s.u)
    w = int(h * m.shape[1] / m.shape[0] * 1.06)
    m = F.interpolate(m[None, None], (h, w), mode="area")[0, 0]
    out = torch.zeros((s.h, s.w), device=GPU)
    top, left = int(foot * s.u) - h, int(x * s.u - w / 2)
    a, b = max(0, -top), max(0, -left)
    part = m[a:, b:][:max(0, s.h - max(top, 0)), :max(0, s.w - max(left, 0))]
    out[max(top, 0):max(top, 0) + part.shape[0], max(left, 0):max(left, 0) + part.shape[1]] = part
    return s.shape(out, .9, .8, 22)


def title(s, pic, y, color=IVORY, ink="#140d14", tall=None, x=None, small=None):
    """CHESS over WAR, the Pawn standing in for the A."""
    x = x or s.W / 2
    tall = tall or 152
    a, _ = s.letters("CHESS", x, y, tall, 900, .06)
    b, place = s.letters("W~R", x, y + tall * 1.72, tall * 1.42, 900, .02)
    m = torch.maximum(a, torch.maximum(b, pawn_shape(s, place)))
    under = s.shape(blur(m, 2.2 * s.u) * 2.2, 2.0, 1.5, 40)
    under = torch.maximum(under, warp(under, -5 * s.u, -6 * s.u))
    pic = over(pic, ink, under * .92)
    return over(pic, color, m)


# --- Dragon Soul: it lies around the sun like around an egg.

def dragon(draft, tall=False):
    s = sheet(tall, draft, 11)
    fig = Figure("dragon_tall" if tall else "dragon", s)
    look = {"paint": ALL_PAINT, "ink": "#1c0d14", "rim": "#ff9a4a", "shade": "#a35f6e", "dark": .36, "glow": "#ffd24a", "core": "#fff8d0", "shine": ("DragonGlow",), "hairs": .19, "pattern": .5, "long": 30}
    pic = s.fade([(0, "#f0dcae"), (.35, "#efd6a0"), (.75, "#e6b878"), (1.0, "#cf8f5c")], dry=.05)
    x, y, r = (560, 690, 420) if tall else (1290, 480, 420)
    pic = times(pic, "#f6b27a", step(1.9, .9, torch.sqrt((s.x - x) ** 2 + (s.y - y) ** 2) / r) * .55)
    pic = over(pic, "#dd4a28", s.disc(x, y, r, 4, 1.0))
    # Mountains in the mist, the nearer the darker.
    low = s.H
    for i, (h, c) in enumerate(((.30, "#d79a70"), (.20, "#a9606a"), (.10, "#5d3148"))):
        n = s.noise(520 - 120 * i, 5, .55, sy=9)
        ridge = low - low * h - 95 * n - 40 * s.noise(110, 3, sy=9)
        m = step(-1.2, 1.2, s.y - ridge + 3 * s.noise(12, 2))
        pic = over(pic, c, m * step(ridge + 520, ridge + 30, s.y + 40 * s.noise(300, 3)))
    # Clouds, each curl one stroke.
    dice = np.random.default_rng(5)
    spots = [(150, 1290, 1.5), (930, 1390, 1.7), (820, 250, 1.0), (240, 420, .9), (478, 1368, 1.55)] if tall else [(925, 900, 1.4), (1690, 890, 1.6), (1190, 1005, 1.4), (1700, 170, 1.1), (860, 150, 1.0), (300, 985, 1.2)]
    back, front = spots[2:4] if tall else spots[3:5], [q for q in spots if q not in (spots[2:4] if tall else spots[3:5])]

    def clouds(pic, places):
        for cx, cy, q in places:
            for _ in range(3):  # long tails
                a = dice.uniform(-26, 34) * q
                ln = dice.uniform(150, 300) * q
                d = dice.choice((-1, 1))
                pts = [(cx + d * t * ln, cy + a + 10 * q * math.sin(3 * t + a)) for t in (0, .33, .66, 1)]
                pic = over(pic, "#f8e6c0", s.stroke(pts, 34 * q, .55, (.6, .05)))
            for sx in (1, -1):
                w = dice.uniform(38, 58) * q
                pts = [(cx + sx * (18 * q + math.cos(t) * w * (1 - .12 * t)), cy - 8 * q - math.sin(t) * w * (1 - .12 * t)) for t in np.linspace(-.7, 5.2, 12)]
                pic = over(pic, "#f8e6c0", s.disc(cx + sx * 20 * q, cy - 6 * q, w * .96, 3))
                pic = over(pic, "#b2553c", s.stroke(pts, 9 * q, .25, (.5, .15)))
        return pic
    pic = clouds(pic, back)
    pic = put(pic, draw(s, fig.only(1), look))
    ex, ey, ew = fig.only(1).centre("DragonGlow")
    pic = over(pic, "#1c0d14", s.poly([(ex + 3 + math.cos(a) * ew * .13, ey - 1 + math.sin(a) * ew * .44) for a in np.linspace(0, math.tau, 20)], 1.1, .5))
    pic = clouds(pic, front)
    kx, ky = (400, 1560) if tall else (640, 1026)  # the rock on which their King stands
    rock = s.poly([(kx - 210, s.H + 20), (kx - 170, ky + 22), (kx - 96, ky - 4), (kx + 60, ky - 10), (kx + 130, ky + 14), (kx + 190, s.H + 20)] if tall else [(kx - 300, s.H + 20), (kx - 240, ky + 14), (kx - 110, ky - 10), (kx + 70, ky - 14), (kx + 170, ky + 6), (kx + 260, s.H + 20)], 3, 3)
    pic = over(pic, "#1c0d14", rock)
    pic = over(pic, "#a2443a", rock * step(.35, .45, s.hairs(torch.ones_like(s.x), .5 + 0 * s.x, 40) - .012 * (s.y - ky)) * .8)
    pic = put(pic, draw(s, fig.place(s, 2, kx, ky + 4, 250 if tall else 204), {**look, "dark": .34, "shine": ()}))
    pic = over(pic, "#dd4a28", drops(s, 60, (x, y + 300), 700, 5))
    pic = over(pic, "#1c0d14", drops(s, 24, (x, y + 200), 800, 4))
    if tall:
        pic = title(s, pic, 190, "#a3201a", "#f3dfb2")
    return paper(s, pic, "#f6e3b4", dark=.30)


# --- Eldritch Pact: their King prays, and something looks.

def eldritch(draft, tall=False):
    s = sheet(tall, draft, 23)
    fig = Figure("eldritch_tall" if tall else "eldritch", s)
    look = {"paint": ALL_PAINT, "ink": "#0f0818", "rim": "#a6e83a", "shade": "#7a6aa0", "dark": .50, "glow": "#b8f03a", "core": "#f4ffc0", "hairs": .20, "pattern": .4, "long": 30}
    x, y = (540, 685) if tall else (1307, 387)
    d = torch.sqrt((s.x - x) ** 2 + ((s.y - y) * 1.15) ** 2)
    a = torch.atan2(s.y - y, s.x - x)
    pic = s.full("#170d26")
    glow = 1 - d / (900 if not tall else 820)
    rays = s.hairs(torch.cos(a), torch.sin(a), 120, 1.6)
    swirl = s.noise(260, 5)
    field = glow + .16 * rays + .22 * warp(swirl, 60 * s.u * s.noise(200, 3), 60 * s.u * s.noise(200, 3))
    pic = lay(pic, field, (.12, "#24163a"), (.34, "#33204c"), (.52, "#37424a"), (.66, "#54703c"), (.80, "#86a83a"))
    pic = over(pic, "#d9e6a0", drops(s, 170, (x, y - 100), 1300, 3.2) * step(.55, .2, field))
    eye = draw(s, fig.only(3), {**look, "dark": .40, "rim": "#d06a9a", "rims": .7})
    pic = put(pic, eye)
    # Mist hangs before the eye and below it.
    pic = lay(pic, s.mist(300, y + 150, s.H), (.02, "#3c4a40"), (.16, "#34384a"), (.40, "#261a3a"))
    pic = put(pic, draw(s, fig.only(2), {**look, "dark": .56, "shade": "#6a5a98"}))
    pic = lay(pic, s.mist(260, s.H - 330, s.H + 60), (.05, "#33284e"), (.30, "#1d1230"))
    pic = over(pic, "#b8f03a", drops(s, 46, (x, s.H - 260), 700, 5, -90))
    pic = put(pic, draw(s, fig.only(1), {**look, "dark": .58, "rims": 1.0}))
    pic = lay(pic, s.mist(220, s.H - 200, s.H + 60), (.10, "#241838"), (.34, "#140b22"))
    if tall:
        pic = title(s, pic, 190, "#dcecA0".lower(), "#0f0818")
    return paper(s, pic, "#e8e0c0", .9, .42)


# --- Iron Sovereignty: the banners go forward.

def banner(s, pic, x, y, w, h, lean, pole, cloth, sign=None):
    """A banner that hangs from a crossbeam: (x, y) is the top of its pole."""
    c, q = math.cos(lean), math.sin(lean)
    at = lambda a, b: (x + a * c - b * q, y + a * q + b * c)
    dice = np.random.default_rng(int(x * 7 + y))
    pic = over(pic, pole, s.poly([[at(-4, 0), at(4, 0), at(5, 1700), at(-5, 1700)], [at(-w * .62, 26), at(w * .62, 26), at(w * .62, 36), at(-w * .62, 36)], [at(0, -46), at(13, -10), at(0, 8), at(-13, -10)]], 1.2, .8))
    foot = []
    n = 9
    for i in range(n + 1):  # torn at the lower edge
        foot.append(at(w / 2 - w * i / n, h * (1 + (.12 if i % 2 else -.05) * dice.uniform(.5, 1.4))))
    m = s.poly([at(-w / 2, 36), at(w / 2, 36), at(w / 2 + 6, h * .5)] + foot + [at(-w / 2 - 6, h * .5)], 1.4, 1.6)
    folds = s.hairs(torch.full_like(s.x, -q), torch.full_like(s.x, c), 60, 1.5)
    pic = over(pic, cloth, m)
    pic = over(pic, pole, m * step(.55, .75, folds))
    if sign:
        def ring(a0, a1, r0, r1, n=14):
            return [at(math.cos(t) * r1 * w, h * .42 + math.sin(t) * r1 * w) for t in np.linspace(a0, a1, n)] + [at(math.cos(t) * r0 * w, h * .42 + math.sin(t) * r0 * w) for t in np.linspace(a1, a0, n)]
        crown = [at(-.26 * w, h * .42 + .16 * w), at(-.30 * w, h * .42 - .14 * w), at(-.13 * w, h * .42), at(0, h * .42 - .24 * w), at(.13 * w, h * .42), at(.30 * w, h * .42 - .14 * w), at(.26 * w, h * .42 + .16 * w)]
        pic = over(pic, sign, s.poly([crown], 1.2, 1.2) * (1 - .6 * step(.4, .7, folds)))
        pic = over(pic, sign, s.poly([ring(0, math.tau, .36, .41, 30)], 1.0, 1.2) * (1 - .6 * step(.4, .7, folds)))
    return pic


def spears(s, pic, color, count, low, high, seed, wide=5, lean=.10):
    dice = np.random.default_rng(seed)
    out = []
    for i in range(count):
        x, y, q = dice.uniform(-40, s.W + 40), dice.uniform(low, high), dice.normal(.04, lean)
        w = wide * dice.uniform(.7, 1.2)
        end = (x - math.tan(q) * (s.H - y), s.H + 10)
        out.append([(x - w / 2, y), (x + w / 2, y), (end[0] + w / 2, end[1]), (end[0] - w / 2, end[1])])
        out.append([(x + math.tan(q) * 60, y - 62), (x + w * 1.9, y - 12), (x, y + 6), (x - w * 1.9, y - 12)])
    return over(pic, color, s.poly(out, 1.1, .8))


def iron(draft, tall=False):
    s = sheet(tall, draft, 31)
    fig = Figure("iron_tall" if tall else "iron", s)
    look = {"paint": ALL_PAINT, "ink": "#140f18", "rim": "#ffb25a", "shade": "#75799a", "dark": .47, "glow": "#ff9a3c", "hairs": .19, "pattern": .35, "long": 28}
    pic = s.fade([(0, "#55262a"), (.30, "#a63f28"), (.62, "#e3793a"), (.95, "#f6b85e")], dry=.10)
    x, y, r = (470, 860, 330) if tall else (1090, 600, 330)
    pic = over(pic, "#fbdc92", s.disc(x, y, r, 4, .9))
    smoke = s.noise(430, 6, .55, sx=1.7)
    smoke = warp(smoke, 90 * s.u * s.noise(240, 3), 90 * s.u * s.noise(240, 3)) + .05 * s.hairs(torch.ones_like(s.x), .4 * s.noise(200, 3), 40)
    high = step(s.H * .62, 0, s.y)
    pic = lay(pic, smoke + 1.0 * high - .62, (.12, "#7c332c"), (.40, "#4a2230"), (.72, "#2c1a28"))
    # Three ranks, darker as they come nearer.
    pic = spears(s, pic, "#a54a30", 26, s.H * .46, s.H * .60, 3, 3.5)
    for bx, by, bw, bh, l in ([(180, 640, 90, 210, -.05), (860, 600, 96, 220, .06)] if tall else [(840, 420, 80, 190, -.04), (1330, 380, 86, 200, .05), (1810, 430, 80, 190, .02), (520, 480, 70, 170, -.03)]):
        pic = banner(s, pic, bx, by, bw, bh, l, "#7a3230", "#a83c2c")
    pic = lay(pic, s.mist(300, s.H * .50, s.H), (.05, "#c25a34"), (.45, "#8a3a30"))
    pic = spears(s, pic, "#4a2230", 20, s.H * .40, s.H * .58, 8, 5)
    for bx, by, bw, bh, l in ([(60, 470, 150, 330, -.07), (1010, 520, 150, 330, .08)] if tall else [(690, 250, 140, 320, -.06), (1650, 170, 150, 340, .07)]):
        pic = banner(s, pic, bx, by, bw, bh, l, "#2c1a28", "#6f2428", "#e0a04a")
    pic = put(pic, draw(s, fig.only(2), {**look, "dark": .55, "shade": "#6a5a70"}))
    stand = 1.5 * step(1290, 1400, s.y) if tall else 0  # they stand in it, not above it
    pic = lay(pic, s.mist(260, s.H * (.78 if tall else .62), s.H) + stand, (.05, "#8a3a30"), (.45, "#4a2230"))
    pic = put(pic, draw(s, fig.only(1), look))
    stand = 1.5 * step(1420, 1500, s.y) if tall else 0
    pic = lay(pic, s.mist(240, s.H - 230, s.H + 60) + stand, (.05, "#4a2230"), (.32, "#23141f"))
    for near, n, c, big in (((x, s.H), 120, "#ffb84a", 5), ((x + 200, s.H), 60, "#fff0b8", 3)):
        pic = over(pic, c, drops(s, n, near, 1200, big, -80))
    if tall:
        pic = title(s, pic, 190, IVORY, "#23141f")
    return paper(s, pic, "#f6dcae", dark=.42)


# --- Aether-Mech: the clockwork behind the sky.

def cog(s, x, y, r, teeth, spokes=6, turn=0.0, inner=.72):
    a = torch.atan2(s.y - y, s.x - x) + turn
    d = torch.sqrt((s.x - x) ** 2 + (s.y - y) ** 2) / r
    tooth = step(-.12, .12, torch.cos(a * teeth) + .15)
    m = (d < .88 + .12 * tooth) & (d > inner)
    m |= (d <= inner + .01) & (d > .20) & (torch.cos(a * spokes) > 1 - .055 / d.clamp(min=.05) ** 1.2)
    m |= (d < .24) & (d > .10)
    return s.shape(m.float(), 1.4, 1.2, 40)


def aether(draft, tall=False):
    s = sheet(tall, draft, 41)
    fig = Figure("aether_tall" if tall else "aether", s)
    look = {"paint": {**ALL_PAINT, "Gold": "#d99a4a"}, "ink": "#0e2029", "rim": "#fff0c0", "shade": "#7fa0a8", "dark": .43, "glow": "#7debff", "core": "#ffffff", "hairs": .17, "pattern": .3, "long": 24}
    pic = s.fade([(0, "#1f6470"), (.30, "#3f9490"), (.62, "#a9d0b4"), (.86, "#f2e2b0")], dry=.08)
    x, y, r = (540, 760, 470) if tall else (1270, 470, 470)
    d = torch.sqrt((s.x - x) ** 2 + (s.y - y) ** 2)
    pic = over(pic, "#f6e8bd", s.disc(x, y, r * .70, 3, .7))
    pic = over(pic, "#e9c47e", cog(s, x, y, r, 28, 8, .1))
    pic = over(pic, "#c47a4a", cog(s, x + r * 1.05, y - r * .86, r * .42, 14, 5, .2, .66) * .9)
    pic = over(pic, "#c47a4a", cog(s, x - r * 1.18, y + r * .50, r * .36, 12, 5, .0, .66) * .75)
    pic = lay(pic, s.mist(380, s.H * .62, -s.H * .35, 3.2, .16), (.02, "#8cc4b0"), (.20, "#c9e0c0"))
    # A city of chimneys and pylons.
    dice = np.random.default_rng(12)
    lift = .115 if tall else 0
    for h, c, w in ((.30 + lift, "#7fb0a0", 34), (.21 + lift, "#3f7f82", 46)):
        out, cx = [], -20
        while cx < s.W + 40:
            q = w * dice.uniform(.5, 1.5)
            top = s.H * (1 - h) - dice.uniform(-60, 90) - (90 if dice.random() < .2 else 0)
            out.append([(cx, s.H), (cx + q * .10, top), (cx + q * .90, top), (cx + q, s.H)])
            if dice.random() < .4:
                out.append([(cx + q * .42, top), (cx + q * .46, top - 90), (cx + q * .54, top - 90), (cx + q * .58, top)])
            cx += q * dice.uniform(.8, 1.5)
        pic = over(pic, c, s.poly(out, 1.2, 1.2))
        pic = lay(pic, s.mist(300, s.H * (1 - h), s.H), (.05, "#cfe0b8" if w == 34 else "#e6dcae"))
    horizon = s.H * (.685 if tall else .795)
    light, far = s.floor(horizon, x, 1.15, .42)
    ground = step(horizon - 1, horizon + 1, s.y)
    pic = over(pic, "#205a62", ground)
    pic = over(pic, "#ecdcaa", light * ground)
    pic = over(pic, "#e6dcae", ground * step(3.0, 13.0, far))
    # The sun stands low in front: shadows run back to the right.
    for who in (1, 2):
        part = fig.only(who).solid
        foot = float(torch.where(part > 0)[0].max()) / s.u - (26 if who == 1 else 6)
        back = (foot - s.y).clamp(min=0)
        shade = warp(blur(part, 1.5 * s.u), -back * 3.4 * s.u, -back * 4.5 * s.u) * (s.y < foot)
        pic = times(pic, "#3a6a78", s.shape(shade, 2.4, 2) * ground * .85)
    pic = put(pic, draw(s, fig.only(1), look))
    pic = lay(pic, s.mist(240, horizon - 130, horizon + 130, 2.6, .16) - 1.1 * step(horizon + 40, horizon + 190, s.y) - 2 * step(horizon - 120, horizon - 220, s.y) - (.55 if tall else 0), (.10, "#dfe6c4"), (.30, "#f7efd0"))
    pic = put(pic, draw(s, fig.only(2), {**look, "dark": .50, "shade": "#8fa0a8"}))
    pic = over(pic, "#fff6d0", drops(s, 60, (x + 330, y + 60), 500, 4))
    if tall:
        pic = title(s, pic, 190, IVORY, "#0e2b34")
    return paper(s, pic, "#f4ecca", dark=.32)


# --- The war of all four.

def war(draft, tall=False):
    s = sheet(tall, draft, 53)
    fig = Figure("war_tall" if tall else "war", s)
    look = {"paint": ALL_PAINT, "ink": "#130d17", "rim": {1: "#ffb25a", 2: "#ff7a4a", 3: "#b8f03a", 4: "#7de6f2"}, "shade": "#7f7896", "dark": .47, "glow": "#ffd27a", "hairs": .19, "pattern": .35, "long": 28}
    x, y = (540, 900) if tall else (1290, 640)
    a = torch.atan2(s.y - y, s.x - x)
    d = torch.sqrt((s.x - x) ** 2 + (s.y - y) ** 2)
    # Each faction has its own quarter of the sky.
    ring = lambda q: (torch.atan2(torch.sin(a - q), torch.cos(a - q))).abs()
    rays = s.hairs(torch.cos(a), torch.sin(a), 150, 1.8)
    pic = s.full("#2a2030")
    quarter = [(-math.pi / 2, "#3d2456", "#5c7a34"), (math.pi * .98, "#8e2019", "#d8552a"), (0.02, "#12525c", "#3fa09c"), (math.pi / 2, "#2b3a50", "#7a8696")]
    near = torch.stack([ring(q) - (.30 if i == 0 else 0) for i, (q, _, _) in enumerate(quarter)])
    first = near.argmin(0)
    beams = torch.cos(a * 22 + .5) + .30 * rays + .4 * s.noise(200, 3)
    for i, (_, dark, light) in enumerate(quarter):
        m = s.shape((first == i).float(), 1.6, 2.0)
        pic = over(pic, dark, m)
        pic = over(pic, light, m * step(.05, .13, beams) * step(1250, 120, d + 120 * s.noise(200, 3)))
    pic = over(pic, "#f6dc9c", s.disc(x, y - 60, 250 if tall else 290, 6, 1.0))
    smoke = s.noise(380, 6, .55, sx=1.6)
    smoke = warp(smoke, 80 * s.u * s.noise(220, 3), 80 * s.u * s.noise(220, 3)) + .20 * rays
    pic = lay(pic, smoke + .9 * (step(1000, 1500, d) if tall else step(700, 1350, d)) - (.75 if tall else .55), (.30, "#3a1c26"), (.52, "#1c1220"))
    pic = put(pic, draw(s, fig.only(3), {**look, "dark": .53, "glow": "#b8f03a"}))
    pic = lay(pic, s.mist(260, s.H * .45, s.H * .95), (.08, "#6a4a4a"), (.32, "#3a2432"))
    pic = put(pic, draw(s, fig.only(2), look))
    pic = put(pic, draw(s, fig.only(4), {**look, "glow": "#7debff"}))
    pic = lay(pic, s.mist(260, s.H * .60, s.H), (.06, "#5a3638"), (.32, "#2c1a28"))
    pic = put(pic, draw(s, fig.only(1), {**look, "dark": .44}))
    pic = lay(pic, s.mist(240, s.H - 210, s.H - (0 if tall else 50)) + 1.5 * step(s.H - 110, s.H - 40, s.y), (.08, "#23141f"), (.36, "#130d17"))
    for c, n in (("#ffb84a", 90), ("#fff0c0", 50), ("#130d17", 60)):
        pic = over(pic, c, drops(s, n, (x, y), 1200, 6))
    if tall:
        pic = title(s, pic, 170, IVORY, "#130d17")
    return paper(s, pic, "#f4e2ba", dark=.45)


# --- One Pawn, four shadows.

def pawn(draft, tall=False, named=False):
    s = sheet(tall, draft, 61)
    cast = Figure("cast", Sheet(3600, 1200))
    pic = s.full("#f0e2c2")
    x, foot, high = (540, 1430, 330) if tall else (1290, 925, 270)
    pic = pic * (1 + .05 * s.noise(500, 4)) * (1 + .03 * s.hairs(torch.ones_like(s.x), .1 * s.noise(300, 2), 90, 1.2))
    long = 900 if tall else 760
    for who, way, c in ((4, 50, "#1f8f92"), (2, 17, "#6d3a86"), (3, -17, "#d0361f"), (1, -50, "#46597a")):
        m = cast.cut(who)
        t = math.radians(way)
        # A shadow grows wider the further it falls.
        up = ((foot - 14 - s.y) * math.cos(t) + (s.x - x) * math.sin(t)) / long
        side = ((s.x - x) * math.cos(t) - (foot - 14 - s.y) * math.sin(t)) / long / (.42 + .75 * up.clamp(min=0))
        ratio = m.shape[1] / m.shape[0]
        grid = torch.stack([side * 2 / ratio * (-1 if way > 0 else 1), 1 - up * 2], -1)[None]
        got = F.grid_sample(m[None, None], grid, mode="bilinear", padding_mode="zeros", align_corners=False)[0, 0]
        got = s.shape(got, 2.0, 2.2, 60)
        dry = s.hairs(torch.full_like(s.x, math.sin(t)), torch.full_like(s.x, -math.cos(t)), 90, 1.3)
        body = got * step(-1.35 + 1.0 * up, -1.05 + 1.0 * up, dry + .5 * s.noise(200, 3))
        pic = times(pic, c, body * .94)
    # The Pawn itself, bright, in ink.
    look = {"paint": {**COMMON, "Team normal": "#fbf3df", "Ring": "#fbf3df", "Gold": "#e0a83e", "*": "#fbf3df"}, "ink": "#17111a", "rim": "#fbf3df", "shade": "#b9a48e", "dark": .40, "hairs": .18, "pattern": .2, "long": 22, "rims": .25}
    pic = put(pic, draw(s, cast.place(s, 5, x, foot, high), look))
    pic = over(pic, "#17111a", drops(s, 60, (x, foot - 40), 620, 7) * step(foot - high, foot, s.y + 200))
    if tall:
        pic = title(s, pic, 190, "#17111a", "#f0e2c2")
    if named:
        pic = title(s, pic, 460, "#17111a", "#f0e2c2", 118, 455)
    return paper(s, pic, "#f4e7c8", 1.1, .22)


# --- Small things for the game: the name alone, and the icon.

def logo(draft):
    """The name on nothing: drawn on black and on white, the difference is what shows through."""
    both = []
    for ground in ("#000000", "#ffffff"):
        s = Sheet(1700, 940, 3, 1700 / 850)
        pic = title(s, s.full(ground), 176, IVORY, "#140d14", 152, 425)
        both.append(pic)
    solid = (1 - (both[1] - both[0]).mean(0, keepdim=True)).clamp(0, 1)
    return torch.cat([(both[0] / solid.clamp(min=1e-3)).clamp(0, 1), solid])


def icon(draft):
    s = Sheet(1024, 1024, 8, 1024 / 540)
    x, y = 270, 270
    a = torch.atan2(s.y - y, s.x - x) + .05 * s.noise(200, 3)
    pic = s.full("#c4301e")
    for lo, c in ((-math.pi / 2, "#1f8f92"), (0, "#3f5672"), (math.pi / 2, "#6d3a86")):
        pic = over(pic, c, step(lo - .004, lo + .004, a) * step(lo + math.pi / 2 + .004, lo + math.pi / 2 - .004, a))
    d = torch.sqrt((s.x - x) ** 2 + (s.y - y) ** 2)
    pic = times(pic, "#4a3040", step(-.1, .5, s.hairs(torch.cos(a), torch.sin(a), 90, 1.6) + step(90, 330, d) - .6) * .8)
    pic = over(pic, "#f0dfb4", s.disc(x, y, 176, 4, 1.0))
    m = pawn_shape(s, (x, 470, 368))
    pic = over(pic, "#17111a", s.shape(blur(m, 5 * s.u) * 2.4, 2, 1.5, 40))
    pic = over(pic, IVORY, m)
    side = warp(m, -26 * s.u * torch.ones_like(m), torch.zeros_like(m)) + .22 * s.hairs(torch.ones_like(m), .1 * torch.ones_like(m), 30, 1.0)
    pic = over(pic, "#8a7484", m * step(.62, .5, side))
    pic = paper(s, pic, "#f4e2ba", 1.0, .2)
    ix, iy = (s.x - x).abs(), (s.y - y).abs()  # rounded corners
    q = torch.sqrt((ix - 190).clamp(min=0) ** 2 + (iy - 190).clamp(min=0) ** 2)
    return torch.cat([pic.clamp(0, 1), step(75.5, 74.5, q)[None]])


ALL = {}
for _name, _fn in (("war", war), ("iron", iron), ("eldritch", eldritch), ("dragon", dragon), ("aether", aether), ("pawn", pawn)):
    ALL[_name] = _fn
    ALL[_name + "_tall"] = lambda draft, fn=_fn: fn(draft, True)
ALL["splash"] = lambda draft: pawn(draft, named=True)
ALL["logo"], ALL["icon"] = logo, icon
