"""Land tiles (2x2x2 blocks with their top at z=2), the rocks they float on, and landmarks."""
import random

import eldritch
from hero import *


def block(k, top="TileTop", inset=.0):
    k.box((1.98, 1.98, 1.80), (0, 0, .90), "TileSide", bevel=.05)
    k.box((1.98 - inset, 1.98 - inset, .22), (0, 0, 1.89), top, bevel=.05)


def plain(k):
    block(k)


def iron(k):
    block(k)
    for sx in (1, -1):
        k.box((.10, 1.80, .03), (sx * .84, 0, 2.0), "IronMain", bevel=0)
        k.box((1.80, .10, .03), (0, sx * .84, 2.0), "IronMain", bevel=0)
        for sy in (1, -1):
            k.cyl(.07, .05, .05, (sx * .84, sy * .84, 2.0), "IronAccent", seg=6)
    k.box((1.99, 1.99, .10), (0, 0, 1.55), "IronAccent", bevel=.02)


def creep(k, level):
    block(k)
    rnd = random.Random(level * 7)
    for i in range(7 + level * 4):
        a, d = rnd.random() * math.tau, .45 + rnd.random() * .46
        x, y = math.cos(a) * d, math.sin(a) * d
        r = .10 + rnd.random() * .13
        k.ball(r, (max(-.9, min(.9, x)), max(-.9, min(.9, y)), 1.98), "Slime", 0, (1.4, 1.2, .28))
    for i in range(3 + level):
        a = rnd.random() * math.tau
        pts = [(math.cos(a + t * .5) * (.25 + t * .32) * (1 if t < 2.2 else .98), math.sin(a + t * .5) * (.25 + t * .32), 2.005) for t in (0, .8, 1.5, 2.1)]
        k.tube(pts, [.05, .045, .035, .01], "EldAccent", 5)
    for sx in (1, -1):
        k.tube([(sx * .98, -.4, 1.95), (sx * 1.0, -.3, 1.5), (sx * .99, -.45, 1.0)], [.09, .06, .01], "Slime")
        k.tube([(.35 * sx, sx * .98, 1.95), (.3 * sx, sx * 1.0, 1.4)], [.08, .01], "Slime")
    if level > 1:
        for sx, sy in ((.8, .8), (-.82, -.76), (-.78, .84)):
            k.ball(.10, (sx, sy, 2.05), "EldGlow", 1)


def roost(k):
    block(k)
    k.ring(.80, .05, (0, 0, 1.995), "DragonAccent", seg=16, h=.03)
    for i in range(4):
        a = math.tau * i / 4 + math.pi / 4
        k.box((.20, .20, .03), (math.cos(a) * 1.10, math.sin(a) * 1.10, 2.0), "DragonAccent", (0, 0, 0), 0)
    k.box((1.99, 1.99, .10), (0, 0, 1.62), "DragonMain", bevel=.02)
    k.box((2.0, 2.0, .04), (0, 0, 1.52), "DragonAccent", bevel=0)


def scrapyard(k):
    block(k)
    for r, m in ((.86, "AetherMain"),):
        k.ring(r, .06, (0, 0, 1.995), m, seg=12, h=.03)
    for i in range(4):
        a = math.tau * i / 4
        k.box((.30, .05, .03), (math.cos(a) * .72, math.sin(a) * .72, 1.995), "AetherAccent", (0, 0, math.degrees(a)), 0)
    k.box((1.99, 1.99, .07), (0, 0, 1.58), "AetherGlow", bevel=.01)


def island(w, d, seed):
    def fn(k):
        rnd = random.Random(seed)
        nx, ny = int(w / 2), int(d / 2)
        grid = {}
        for i in range(nx + 1):
            for j in range(ny + 1):
                u, v = i / nx * 2 - 1, j / ny * 2 - 1
                edge = max(abs(u), abs(v))
                z = -(1 - edge ** 2.2) * (min(w, d) * .55) * (.65 + rnd.random() * .6) - .15
                grid[i, j] = k.bm.verts.new((u * w / 2 * (.985 if edge > .99 else 1) + (rnd.random() - .5) * .5 * (edge < .99), v * d / 2 * (.985 if edge > .99 else 1) + (rnd.random() - .5) * .5 * (edge < .99), min(z, -.15)))
        rim = {}
        for (i, j), v in grid.items():
            if i in (0, nx) or j in (0, ny):
                rim[i, j] = k.bm.verts.new((v.co.x, v.co.y, 0))
        for i in range(nx):
            for j in range(ny):
                a, b, c, e = grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]
                k.bm.faces.new((a, c, b))
                k.bm.faces.new((a, e, c))
        for i in range(nx):
            for j in (0, ny):
                k.bm.faces.new((grid[i, j], grid[i + 1, j], rim[i + 1, j], rim[i, j]))
        for j in range(ny):
            for i in (0, nx):
                k.bm.faces.new((grid[i, j], grid[i, j + 1], rim[i, j + 1], rim[i, j]))
        k._finish(list(grid.values()) + list(rim.values()), "Rock", (0, 0, 0), (0, 0, 0))
    return fn


def footing(k):
    k.lathe([(.10, -2.6), (.7, -1.5), (1.25, -.5), (1.3, 0)], "Rock", seg=7)


def mark_iron(k):
    footing(k)
    k.box((1.3, 1.1, .9), (0, 0, .45), "IronMain", bevel=.08)
    k.box((1.4, 1.2, .16), (0, 0, .92), "IronAccent", bevel=.03)
    for x, h in ((-.34, 2.4), (.30, 1.8)):
        k.cyl(.26, .20, h, (x, 0, .9), "Dark", seg=8)
        k.ring(.23, .07, (x, 0, .9 + h * .7), "IronAccent", seg=8, h=.12)
        k.cyl(.15, .15, .05, (x, 0, .9 + h), "IronGlow", seg=8)
    k.box((.44, .08, .34), (0, -.56, .48), "IronGlow", bevel=.02)


def mark_eldritch(k):
    footing(k)
    k.tube([(0, .1, 0), (.12, .16, 1.0), (-.10, .02, 2.1), (.14, -.26, 3.0)], [.50, .36, .25, .03], "EldMain", 7)
    for i in range(6):
        eldritch.tentacle(k, math.tau * i / 6, .30, .10, .85, .13, "EldAccent" if i % 2 else "Slime")
    eldritch.eye(k, (.02, -.30, 1.35), .26)
    for x, z in ((-.30, .7), (.34, .85), (.10, 2.0)):
        k.ball(.12, (x, -.22, z), "EldGlow", 1)


def mark_dragon(k):
    footing(k)
    for sx in (1, -1):
        k.cyl(.17, .14, 2.6, (sx * .72, 0, 0), "DragonMain", seg=8)
        k.cyl(.24, .22, .22, (sx * .72, 0, 0), "Dark", seg=8)
    k.box((1.9, .20, .20), (0, 0, 2.05), "DragonMain", bevel=.03)
    k.box((2.4, .32, .18), (0, 0, 2.60), "DragonMain", bevel=.04)
    k.box((2.6, .38, .08), (0, 0, 2.72), "DragonAccent", bevel=.02)
    for sx in (1, -1):
        k.tube([(sx * 1.25, 0, 2.66), (sx * 1.42, 0, 2.74), (sx * 1.50, 0, 2.94)], [.10, .07, .01], "DragonAccent")
    k.ball(.17, (0, 0, 1.72), "DragonGlow", 1, (1, 1, 1.2))
    k.box((.03, .03, .14), (0, 0, 1.95), "Dark", bevel=0)


def mark_aether(k):
    footing(k)
    k.cyl(.62, .50, .36, mat="AetherMain", seg=8)
    k.gear(.80, .16, (0, 0, .12), "AetherAccent", (90, 0, 0), 12)
    k.cyl(.26, .16, 1.9, (0, 0, .3), "Dark", seg=8)
    for i in range(5):
        k.ring(.40 - i * .045, .09, (0, 0, .70 + i * .32), "AetherMain", seg=10, h=.10)
    k.ball(.34, (0, 0, 2.45), "AetherGlow", 1)
    k.ring(.50, .05, (0, 0, 2.45), "Gold", (60, 20, 0), 14)


ALL = {"tile_plain": plain, "tile_iron": iron, "tile_eldritch": lambda k: creep(k, 1), "tile_eldritch2": lambda k: creep(k, 2), "tile_dragon": roost, "tile_aether": scrapyard,
       "mark_iron": mark_iron, "mark_eldritch": mark_eldritch, "mark_dragon": mark_dragon, "mark_aether": mark_aether,
       "island_half": island(16, 8, 3), "island_full": island(16, 16, 5)}
