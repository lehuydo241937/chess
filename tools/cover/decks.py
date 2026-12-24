"""The pictures of the eight decks, each for one half of the screen where a match is set up.
Units: 960 x 1080. The settings cover the right edge from y = 300 to 750, name and logos of
the deck everything below 730. On the right half of the screen the picture is mirrored."""
import math

import numpy as np
import torch
from ink import Figure, Sheet, blur, draw, drops, lay, over, paper, step, times, warp
from pictures import ALL_PAINT, cog, put, spears


def start(name, draft, seed):
    s = Sheet(960, 1080, seed, 1.0) if draft else Sheet(1600, 1800, seed, 1800 / 1080)
    return s, Figure(name, s)


def around(s, x, y):
    """How far every place is from (x, y), and in which direction."""
    return torch.sqrt((s.x - x) ** 2 + (s.y - y) ** 2), torch.atan2(s.y - y, s.x - x)


def ring(s, x, y, r, wide):
    """A circle drawn with a pair of compasses."""
    d, _ = around(s, x, y)
    return s.shape(((d - r).abs() < wide / 2).float(), .7, .6, 60)


def ridge(s, pic, high, color, size=420, seed_sy=9, mist=None):
    """Hills whose tops lie around y = high."""
    n = s.noise(size, 5, .55, sy=seed_sy)
    top = high - 80 * n - 26 * s.noise(90, 3, sy=seed_sy)
    pic = over(pic, color, step(-1.2, 1.2, s.y - top + 3 * s.noise(12, 2)))
    if mist:
        pic = lay(pic, s.mist(260, high + 20, high + 330), (.10, mist))
    return pic


def tendril(s, pic, foot, lean, high, wide, color, light=None):
    """Something that grows out of the ground and curls."""
    pts = []
    x, y, a = foot[0], foot[1], -math.pi / 2 + lean * .3
    for i in range(12):
        pts.append((x, y))
        a += lean * (.05 + .055 * i)
        x, y = x + math.cos(a) * high / 9, y + math.sin(a) * high / 9
    pic = over(pic, color, s.stroke(pts, wide, 0, (1.0, .05), .10))
    if light:
        pic = over(pic, light, s.stroke([(px - wide * .22 * (1 - i / 12), py) for i, (px, py) in enumerate(pts)], wide * .16, .5, (.4, .05)))
    return pic


# --- Iron Sovereignty

def technology(draft):
    """The Scholar of Ballistics before his own drawing: range rings, cross hairs and a gear."""
    s, fig = start("technology_advancing", draft, 71)
    look = {"paint": ALL_PAINT, "ink": "#0b1420", "rim": "#ffd08a", "shade": "#8492b4", "dark": .35, "glow": "#ff9a3c", "hairs": .18, "pattern": .35, "long": 26}
    x, y = 385, 335
    pic = s.fade([(0, "#0e2740"), (.45, "#1c4a68"), (1, "#123349")], dry=.06)
    lines = "#9cc7cf"
    for every, wide, much in ((48, .9, .28), (240, 1.8, .42)):
        for q in (s.x + 1.2 * s.noise(200, 2), s.y + 1.2 * s.noise(200, 2)):
            pic = over(pic, lines, step(wide, wide * .4, ((q + every / 2) % every - every / 2).abs()) * much)
    pic = over(pic, "#0f2e48", cog(s, x + 40, y + 10, 430, 26, 8, .1) * .9)
    pic = over(pic, "#d79a4c", s.disc(x, y, 262, 4, 1.0))
    pic = over(pic, "#eec27a", s.disc(x - 8, y - 12, 196, 4, .8) * .75)
    d, a = around(s, x, y)
    for r, w in ((292, 3.2), (352, 1.6), (430, 1.6), (520, 1.2)):
        pic = over(pic, "#f0e3c4", ring(s, x, y, r, w) * .85)
    ticks = ((torch.cos(a * 72) > .93) & (d > 292) & (d < 306)) | ((torch.cos(a * 12) > .9985) & (d > 292) & (d < 336))
    pic = over(pic, "#f0e3c4", s.shape(ticks.float(), .6, .4) * .9)
    for q in (0, math.pi / 2):  # cross hairs
        c, w = math.cos(q), math.sin(q)
        for lo, hi in ((306, 900), (-900, -306)):
            pic = over(pic, "#f0e3c4", s.poly([(x + c * lo - w, y + w * lo - c), (x + c * lo + w, y + w * lo + c), (x + c * hi + w, y + w * hi + c), (x + c * hi - w, y + w * hi - c)], .7, .6) * .8)
    pic = lay(pic, s.mist(300, 640, 1080), (.05, "#1b3a50"), (.40, "#0f2233"))
    pic = put(pic, draw(s, fig, look))
    pic = lay(pic, s.mist(240, 850, 1120), (.10, "#0f2233"), (.40, "#0a1520"))
    pic = over(pic, "#ffcf7a", drops(s, 40, (x, 760), 620, 4, -80))
    return paper(s, pic, "#e8e2c8", dark=.35)


def stim(draft):
    """The War Marshal, a heartbeat before the charge."""
    s, fig = start("stim_mania", draft, 72)
    look = {"paint": ALL_PAINT, "ink": "#1a0a12", "rim": "#ffc04a", "shade": "#9a7c98", "dark": .37, "glow": "#ff9a3c", "hairs": .20, "pattern": .35, "long": 28}
    x, y = 360, 330
    d, a = around(s, x, y)
    rays = s.hairs(torch.cos(a), torch.sin(a), 150, 1.7)
    pic = s.full("#4a0f18")
    beam = torch.cos(a * 19 + .6) + .34 * rays + .5 * s.noise(170, 3)
    pic = over(pic, "#b32a1c", step(.0, .10, beam))
    pic = over(pic, "#ea5a26", step(.02, .12, beam - .0016 * d + .55))
    pic = over(pic, "#ffb648", step(.02, .12, beam - .0042 * d + .75))
    pic = over(pic, "#ffe9a8", s.disc(x, y, 176, 9, 1.0))
    pic = over(pic, "#2a0a14", step(1.02, 1.12, rays + .0006 * d) * step(260, 420, d))  # speed
    pic = spears(s, pic, "#5a1420", 13, 560, 700, 5, 5)
    pic = lay(pic, s.mist(280, 690, 1080), (.05, "#8a2a1c"), (.40, "#3a0f1a"))
    pic = put(pic, draw(s, fig, look))
    pic = over(pic, "#ffd27a", drops(s, 90, (x + 60, y + 420), 760, 6, -40))
    pic = over(pic, "#1a0a12", drops(s, 34, (x, y + 420), 700, 6, 20))
    pic = lay(pic, s.mist(240, 870, 1120), (.10, "#3a0f1a"), (.42, "#1a0a12"))
    return paper(s, pic, "#f6dcae", dark=.40)


# --- Eldritch Pact

def spawner(draft):
    """The Brood Mother under a sick moon."""
    s, fig = start("helling_spawner", draft, 73)
    look = {"paint": ALL_PAINT, "ink": "#12081c", "rim": {1: "#c8f05a", 2: "#ff9ac0"}, "shade": "#8a74b0", "dark": .41, "glow": "#b8f03a", "core": "#f4ffc0", "hairs": .20, "pattern": .4, "long": 28}
    x, y = 400, 250
    pic = s.fade([(0, "#2a1240"), (.40, "#5a2560"), (.75, "#a04a72")], dry=.08)
    pic = over(pic, "#e8d6b0", drops(s, 90, (x, 60), 900, 2.4) * .8)
    pic = over(pic, "#d9e59a", s.disc(x, y, 292, 5, .8))
    d, _ = around(s, x, y)
    pic = lay(pic, s.noise(150, 5) - .0052 * (292 - d).clamp(max=0).abs() - 9 * (d > 288), (.22, "#b9cc78"), (.52, "#98b060"))
    smoke = warp(s.noise(420, 5, .55, sx=2.6), 70 * s.u * s.noise(220, 3), 40 * s.u * s.noise(220, 3))
    pic = lay(pic, smoke, (.42, "#6d2f6c"), (.66, "#4a1f56"))
    dice = np.random.default_rng(6)
    for bx in np.linspace(20, 950, 13):
        pic = tendril(s, pic, (bx + dice.uniform(-20, 20), 900), dice.choice((-1, 1)) * dice.uniform(.5, 1.1), dice.uniform(260, 430), dice.uniform(22, 40), "#4a1f56")
    pic = lay(pic, s.mist(260, 560, 960), (.08, "#6d2f6c"), (.40, "#3a1648"))
    for bx, lean, high, wide in ((-10, .7, 640, 74), (955, -.75, 560, 70), (840, .6, 360, 46)):
        pic = tendril(s, pic, (bx, 980), lean, high, wide, "#241030", "#7a3a80")
    pic = put(pic, draw(s, fig, look))
    pic = lay(pic, s.mist(240, 740, 980), (.08, "#3a1648"), (.38, "#1a0a26"))
    pic = over(pic, "#c8f05a", drops(s, 60, (x, 760), 620, 5, -90))
    return paper(s, pic, "#e8e0c0", .9, .40)


def germ(s, pic, x, y, r, n, body, dark, turn=0.0):
    """A ball with knobs all round, as under a microscope."""
    out = []
    for i in range(n):
        a = math.tau * i / n + turn
        c, q = math.cos(a), math.sin(a)
        w = r * .045
        out.append([(x + c * r * .9 - q * w, y + q * r * .9 + c * w), (x + c * r * 1.20 - q * w, y + q * r * 1.20 + c * w), (x + c * r * 1.20 + q * w, y + q * r * 1.20 - c * w), (x + c * r * .9 + q * w, y + q * r * .9 - c * w)])
        k = r * .10
        out.append([(x + c * r * 1.24 + math.cos(b) * k, y + q * r * 1.24 + math.sin(b) * k) for b in np.linspace(0, math.tau, 14)])
    pic = over(pic, dark, s.poly(out, 1.1, .8))
    pic = over(pic, dark, s.disc(x, y, r * 1.03, 2))
    return over(pic, body, s.disc(x, y, r * .95, 2, .6))


def virus(draft):
    """The Cult Reaper with a halo that is catching."""
    s, fig = start("the_virus", draft, 74)
    look = {"paint": ALL_PAINT, "ink": "#0d1210", "rim": "#f0f59a", "shade": "#75709c", "dark": .46, "glow": "#c8f05a", "core": "#fbffd0", "hairs": .20, "pattern": .4, "long": 28}
    x, y = 375, 285
    pic = s.fade([(0, "#1f3a34"), (.40, "#5f7a34"), (.80, "#b3a94a")], dry=.08)
    smoke = warp(s.noise(360, 6, .55, sx=1.5), 90 * s.u * s.noise(220, 3), 90 * s.u * s.noise(220, 3))
    pic = lay(pic, smoke, (.10, "#4c6a34"), (.38, "#33502f"), (.66, "#213a2c"))
    dice = np.random.default_rng(9)
    for gx, gy, r in ((800, 130, 62), (650, 60, 26), (890, 262, 34), (70, 120, 30), (60, 560, 44), (640, 560, 30), (870, 640, 58), (150, 40, 18)):
        pic = germ(s, pic, gx, gy, r, 11, "#a9bd4c", "#1b3026", dice.uniform(0, 1))
    pic = germ(s, pic, x, y, 236, 18, "#e6e48c", "#22382a", .1)
    d, _ = around(s, x, y)
    pic = lay(pic, s.noise(120, 5) - 9 * (d > 222), (.30, "#cfd06a"), (.58, "#aeb650"))
    pic = lay(pic, s.mist(280, 640, 1060), (.05, "#4c6a34"), (.40, "#1d3228"))
    pic = put(pic, draw(s, fig, look))
    pic = over(pic, "#e8f08a", drops(s, 110, (x, 520), 760, 6))
    pic = lay(pic, s.mist(240, 850, 1110), (.10, "#1d3228"), (.42, "#0d1714"))
    return paper(s, pic, "#ece6b8", .95, .42)


# --- Dragon Soul

def cloud(s, pic, cx, cy, q, dice, body="#fbeecb", line="#c06a48"):
    for _ in range(3):
        lift, ln, way = dice.uniform(-26, 34) * q, dice.uniform(150, 300) * q, dice.choice((-1, 1))
        pic = over(pic, body, s.stroke([(cx + way * t * ln, cy + lift + 10 * q * math.sin(3 * t + lift)) for t in (0, .33, .66, 1)], 34 * q, .55, (.6, .05)))
    for sx in (1, -1):
        w = dice.uniform(38, 58) * q
        pic = over(pic, body, s.disc(cx + sx * 20 * q, cy - 6 * q, w * .96, 3))
        pic = over(pic, line, s.stroke([(cx + sx * (18 * q + math.cos(t) * w * (1 - .12 * t)), cy - 8 * q - math.sin(t) * w * (1 - .12 * t)) for t in np.linspace(-.7, 5.2, 12)], 8 * q, .25, (.5, .15)))
    return pic


def wings(draft):
    """The dragon that was in the egg, on the last mountain in the morning."""
    s, fig = start("wings_and_claws", draft, 75)
    look = {"paint": ALL_PAINT, "ink": "#1c0d14", "rim": "#ffc46a", "shade": "#a35f6e", "dark": .40, "glow": "#ffd24a", "core": "#fff8d0", "shine": ("DragonGlow",), "hairs": .19, "pattern": .5, "long": 28}
    x, y = 430, 330
    pic = s.fade([(0, "#8fc4b4"), (.30, "#d5dcae"), (.62, "#f6dc9a"), (.85, "#efb872")], dry=.06)
    pic = over(pic, "#fbf0c0", s.disc(x, y, 330, 5, 1.0))
    pic = over(pic, "#f6b84a", s.disc(x + 6, y + 4, 262, 4, .9))
    dice = np.random.default_rng(3)
    for q in ((820, 170, .95), (120, 70, .8)):
        pic = cloud(s, pic, *q, dice)
    pic = ridge(s, pic, 560, "#9cc0a0", 420)
    pic = lay(pic, s.mist(280, 560, 860), (.10, "#cfe0b4"))
    pic = ridge(s, pic, 660, "#4f8f84", 330)
    pic = lay(pic, s.mist(280, 690, 960), (.15, "#8fc0a4"))
    for q in ((60, 700, 1.0), (900, 660, 1.15)):
        pic = cloud(s, pic, *q, dice)
    rock = s.poly([(20, 1100), (60, 850), (130, 812), (300, 800), (520, 806), (700, 798), (790, 826), (850, 930), (900, 1100)], 3, 3)
    pic = over(pic, "#1d3a40", rock)
    pic = over(pic, "#4f8f84", rock * step(.30, .45, s.hairs(torch.ones_like(s.x), .5 + 0 * s.x, 40) - .010 * (s.y - 800)) * .8)
    for ex, ey, r, turn in ((150, 838, 60, .3), (650, 846, 74, -.4), (320, 862, 40, .1), (760, 880, 36, .8)):  # what is left of the egg
        edge = [(ex + r * math.cos(b) * math.cos(turn) - r * .7 * math.sin(b) * math.sin(turn), ey + r * math.cos(b) * math.sin(turn) + r * .7 * math.sin(b) * math.cos(turn)) for b in np.linspace(0, math.pi, 12)]
        saw = [(edge[-1][0] + (edge[0][0] - edge[-1][0]) * t, edge[-1][1] + (edge[0][1] - edge[-1][1]) * t - (r * .30 if i % 2 else 0)) for i, t in enumerate(np.linspace(0, 1, 9))]
        m = s.poly([edge + saw], 1.2, 1.2)
        pic = over(pic, "#1c0d14", s.shape(blur(m, 2.2 * s.u) * 2.2, 1.2, .8))
        pic = over(pic, "#f3e6c8", m)
        pic = over(pic, "#c8a884", m * step(ey - r * .1, ey + r * .5, s.y + 8 * s.noise(40, 3)))
    pic = put(pic, draw(s, fig, look))
    pic = over(pic, "#e8622a", drops(s, 60, (x, y + 200), 700, 5))
    pic = over(pic, "#1c0d14", drops(s, 24, (x, y + 200), 800, 4))
    return paper(s, pic, "#f6e3b4", dark=.30)


def eye(draft):
    """The King of the Eye in a night that burns."""
    s, fig = start("the_eye_and_the_dragon_fist", draft, 76)
    look = {"paint": ALL_PAINT, "ink": "#14080f", "rim": "#ffb04a", "shade": "#a06c88", "dark": .34, "glow": "#ffb23a", "core": "#fff4c0", "shine": ("DragonGlow",), "hairs": .19, "pattern": .45, "long": 28}
    x, y = 330, 255
    d, a = around(s, x, y)
    pic = s.fade([(0, "#150e26"), (.45, "#3a1230"), (.80, "#7a1f24")], dry=.07)
    pic = over(pic, "#f0dcc0", drops(s, 120, (x, 100), 1000, 2.2) * step(420, 700, d))
    dice = np.random.default_rng(12)
    for i, (r, c, wide) in enumerate(((352, "#7a1f24", 74), (330, "#c43a1e", 52), (312, "#f08a2a", 30), (302, "#ffd06a", 13))):  # one stroke round the eye
        t0 = dice.uniform(-2.6, -2.2)
        pic = over(pic, c, s.stroke([(x + math.cos(t) * r * (1 + .03 * math.sin(3 * t + i)), y + math.sin(t) * r) for t in np.linspace(t0, t0 + 6.0, 26)], wide, .55, (.5, .1)))
    flame = warp(s.noise(170, 5, .55, sy=2.6), 60 * s.u * s.noise(120, 3), 0 * s.x) + .16 * s.hairs(.25 * s.noise(200, 2), torch.ones_like(s.x), 60, 1.1)
    up = (s.y - 560) / 360
    pic = lay(pic, flame + 1.5 * up - .35, (.10, "#a02a1c"), (.42, "#e0561f"), (.78, "#ffb23a"))
    pic = put(pic, draw(s, fig, look))
    pic = lay(pic, flame + 1.5 * (s.y - 900) / 260 - .2, (.10, "#7a1f1c"), (.45, "#2a0c16"))
    pic = over(pic, "#ffcf6a", drops(s, 120, (x, 760), 860, 5, -88))
    return paper(s, pic, "#f6dcae", dark=.40)


# --- Aether-Mech

def crane(s, x, foot, high, way, q=1.0):
    """A crane of the yard as polygons."""
    w = 13 * q
    top = foot - high
    out = [[(x - w, foot), (x + w, foot), (x + w * .6, top), (x - w * .6, top)], [(x - way * 90 * q, top + 6 * q), (x + way * 300 * q, top - 34 * q), (x + way * 300 * q, top - 24 * q), (x - way * 90 * q, top + 24 * q)], [(x - 5 * q, top), (x + 5 * q, top), (x + 2 * q, top - 74 * q), (x - 2 * q, top - 74 * q)]]
    end = (x + way * 250 * q, top - 26 * q)
    out.append([(end[0] - 1.4, end[1]), (end[0] + 1.4, end[1]), (end[0] + 1.4, end[1] + 150 * q), (end[0] - 1.4, end[1] + 150 * q)])
    out.append([(end[0] - 13 * q, end[1] + 150 * q), (end[0] + 13 * q, end[1] + 150 * q), (end[0] + 9 * q, end[1] + 174 * q), (end[0] - 9 * q, end[1] + 174 * q)])
    for tip in (300, -90):
        out.append([(x - 1.5, top - 74 * q), (x + 1.5, top - 74 * q), (x + way * tip * q + 1.5, top - (30 if tip > 0 else -8) * q), (x + way * tip * q - 1.5, top - (30 if tip > 0 else -8) * q)])
    return out


def megamech(draft):
    """The MegaMech rises over the yard it was built in."""
    s, fig = start("megamech_assembly", draft, 77)
    look = {"paint": {**ALL_PAINT, "Gold": "#d99a4a"}, "ink": "#10202a", "rim": "#fff0c0", "shade": "#8fa8b4", "dark": .38, "glow": "#7debff", "core": "#ffffff", "hairs": .17, "pattern": .3, "long": 24}
    x, y = 400, 330
    pic = s.fade([(0, "#1f5a68"), (.28, "#5a9a94"), (.55, "#e6c98a"), (.80, "#e08a4a")], dry=.07)
    pic = over(pic, "#f9ecc0", s.disc(x, y, 300, 4, .9))
    pic = over(pic, "#e2a45a", cog(s, x, y, 420, 24, 8, .12) * .95)
    pic = over(pic, "#c0683a", cog(s, x + 440, y - 270, 190, 14, 5, .2, .66) * .85)
    pic = over(pic, "#c0683a", cog(s, x - 400, y + 210, 160, 12, 5, .0, .66) * .8)
    pic = over(pic, "#a65a38", s.poly(crane(s, 800, 900, 520, -1, .8) + crane(s, 90, 900, 560, 1, .7), 1.1, .8))
    pic = lay(pic, s.mist(280, 520, 900), (.05, "#e8b070"), (.42, "#cf7a44"))
    pic = over(pic, "#5a3a3c", s.poly(crane(s, 905, 960, 600, -1, 1.0), 1.1, .8))
    dice = np.random.default_rng(12)
    out, cx = [], -20
    while cx < 990:
        q = 46 * dice.uniform(.5, 1.5)
        top = 760 - dice.uniform(-40, 90)
        out.append([(cx, 1080), (cx + q * .1, top), (cx + q * .9, top), (cx + q, 1080)])
        if dice.random() < .4:
            out.append([(cx + q * .42, top), (cx + q * .46, top - 80), (cx + q * .54, top - 80), (cx + q * .58, top)])
        cx += q * dice.uniform(.8, 1.5)
    pic = over(pic, "#8a4a38", s.poly(out, 1.2, 1.2))
    pic = lay(pic, s.mist(280, 700, 960), (.05, "#c0683a"), (.45, "#5a3a3c"))
    pic = put(pic, draw(s, fig, look))
    pic = lay(pic, s.mist(240, 780, 1010), (.05, "#7a4438"), (.35, "#2a2a34"))
    pic = over(pic, "#fff6d0", drops(s, 70, (x + 60, 500), 640, 4))
    return paper(s, pic, "#f4ecca", dark=.32)


def scrap(draft):
    """The Prime Executor takes what she needs out of the air."""
    s, fig = start("scrap_evolution", draft, 78)
    look = {"paint": {**ALL_PAINT, "Gold": "#d99a4a"}, "ink": "#07161c", "rim": "#a8f6ff", "shade": "#7fa4b4", "dark": .34, "glow": "#7debff", "core": "#ffffff", "hairs": .18, "pattern": .3, "long": 24}
    x, y = 385, 330
    d, a = around(s, x, y)
    pic = s.fade([(0, "#0b2a36"), (.50, "#15505a"), (1, "#0d2c36")], dry=.07)
    pic = over(pic, "#0a222c", cog(s, 830, 120, 250, 16, 6, .2, .7))
    pic = over(pic, "#0a222c", cog(s, -20, 560, 260, 16, 6, .0, .7))
    whirl = s.hairs(-torch.sin(a) + .35 * torch.cos(a), torch.cos(a) + .35 * torch.sin(a), 130, 1.8)
    field = 1.15 - d / 520 + .20 * whirl + .12 * s.noise(200, 3)
    pic = lay(pic, field, (.18, "#1b6a72"), (.44, "#2f9a9c"), (.68, "#7fd6cc"), (.86, "#eafbe4"))
    dice = np.random.default_rng(8)
    for i in range(46):  # scrap in the whirl
        t, r = dice.uniform(0, math.tau), dice.uniform(230, 640)
        cx, cy, q = x + math.cos(t) * r, y + math.sin(t) * r * .9, dice.uniform(5, 17) * (r / 420)
        kind = dice.integers(0, 3)
        turn = dice.uniform(0, math.tau)
        c = "#c47a4a" if dice.random() < .5 else "#07161c"
        if kind == 0:
            pic = over(pic, c, cog(s, cx, cy, q * 1.3, 8, 4, turn, .5))
        else:
            w, h = q * dice.uniform(.8, 1.6), q * (.35 if kind == 1 else .8)
            pic = over(pic, c, s.poly([(cx + u * w * math.cos(turn) - v * h * math.sin(turn), cy + u * w * math.sin(turn) + v * h * math.cos(turn)) for u, v in ((-1, -1), (1, -.8), (.8, 1), (-.9, .8))], .9, .8))
    pic = lay(pic, s.mist(260, 700, 1080), (.05, "#15505a"), (.42, "#0a222c"))
    pic = put(pic, draw(s, fig, look))
    pic = over(pic, "#d8fbff", drops(s, 90, (x, y + 100), 620, 4))
    pic = over(pic, "#ffb25a", drops(s, 50, (x, y + 100), 700, 4))
    pic = lay(pic, s.mist(240, 850, 1110), (.10, "#0a222c"), (.42, "#061318"))
    return paper(s, pic, "#dcebdc", dark=.38)


# --- The line between the two halves.

def split(draft):
    both = []
    for ground in ("#000000", "#ffffff"):
        s = Sheet(96, 2160, 5, 2.0)
        pic = s.full(ground)
        pic = over(pic, "#120d14", s.stroke([(24, -60), (23, 260), (25, 620), (24, 1140)], 26, .25, (1, .9), .30))
        pic = over(pic, "#e9c06a", s.stroke([(24, -60), (24.6, 300), (23.4, 700), (24, 1140)], 8, .75, (1, .8), .22))
        both.append(pic)
    solid = (1 - (both[1] - both[0]).mean(0, keepdim=True)).clamp(0, 1)
    return torch.cat([(both[0] / solid.clamp(min=1e-3)).clamp(0, 1), solid])


ALL = {"technology_advancing": technology, "stim_mania": stim, "helling_spawner": spawner, "the_virus": virus, "wings_and_claws": wings, "the_eye_and_the_dragon_fist": eye, "megamech_assembly": megamech, "scrap_evolution": scrap, "split": split}
