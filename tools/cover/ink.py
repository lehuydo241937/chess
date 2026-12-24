"""Second half of the cover pictures: draws them by hand, so to speak. Shadows are laid in with
a brush whose hairs follow the form, colours are few and flat, lines swell and tremble, and all
of it sits on paper. Needs torch; the masks come from render.py.
  python tools/cover/ink.py <picture>... [--draft] [--out folder]"""
import copy
import math
import os
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
CACHE = os.environ.get("CACHE") or os.path.join(ROOT, "build", "cover")
GPU = "cuda" if torch.cuda.is_available() else "cpu"
torch.set_grad_enabled(False)


# --- Tools of the trade. A mask is (h, w), a picture (3, h, w), both 0 to 1.

def hexed(c):
    """A colour like "#e2b04a" as light."""
    if not isinstance(c, str):
        return c
    return torch.tensor([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], device=GPU).view(3, 1, 1)


def step(a, b, x):
    x = ((x - a) / (b - a)).clamp(0, 1)
    return x * x * (3 - 2 * x)


def blur(x, r):
    """Gaussian blur; wide ones on a smaller picture."""
    if r < .25:
        return x
    y = x.view(-1, 1, *x.shape[-2:])
    small = max(1, int(r / 5))
    if small > 1:
        y = F.avg_pool2d(y, small, ceil_mode=True, count_include_pad=False)
    q = r / small
    n = int(math.ceil(q * 3))
    k = torch.exp(-.5 * (torch.arange(-n, n + 1, device=GPU) / q) ** 2)
    k = (k / k.sum()).to(y.dtype)
    y = F.conv2d(F.pad(y, (n, n, 0, 0), mode="replicate"), k.view(1, 1, 1, -1))
    y = F.conv2d(F.pad(y, (0, 0, n, n), mode="replicate"), k.view(1, 1, -1, 1))
    if small > 1:
        y = F.interpolate(y, scale_factor=small, mode="bilinear", align_corners=False)[..., :x.shape[-2], :x.shape[-1]]
    return y.view(x.shape)


def warp(x, dx, dy, mode="bilinear"):
    """Reads the picture at places shifted by (dx, dy) pixels."""
    h, w = x.shape[-2:]
    ys, xs = torch.meshgrid(torch.arange(h, device=GPU, dtype=torch.float32), torch.arange(w, device=GPU, dtype=torch.float32), indexing="ij")
    grid = torch.stack([(xs + dx + .5) / w * 2 - 1, (ys + dy + .5) / h * 2 - 1], -1)[None]
    return F.grid_sample(x.view(1, -1, h, w).float(), grid, mode=mode, padding_mode="border", align_corners=False).view(x.shape)


class Sheet:
    """A piece of paper with a size and its own luck. `u` is one unit: a pixel at 1080 lines."""

    def __init__(self, w, h, seed=1, u=None):
        self.w, self.h, self.u = w, h, u or min(w, h) / 1080
        self.dice = torch.Generator(GPU).manual_seed(seed)
        ys, xs = torch.meshgrid(torch.arange(h, device=GPU, dtype=torch.float32), torch.arange(w, device=GPU, dtype=torch.float32), indexing="ij")
        self.x, self.y = xs / self.u, ys / self.u  # in units
        self.W, self.H = w / self.u, h / self.u

    def grain(self):
        return torch.randn((self.h, self.w), device=GPU, generator=self.dice)

    def noise(self, size, octaves=4, rough=.5, sx=1.0, sy=1.0):
        """Soft fractal noise around 0, about -1 to 1. `size` is the width of its blots."""
        out, amp, total = torch.zeros((self.h, self.w), device=GPU), 1.0, 0.0
        for i in range(octaves):
            s = size / 2 ** i
            gw, gh = max(2, int(self.W / (s * sx)) + 3), max(2, int(self.H / (s * sy)) + 3)
            g = torch.randn((1, 1, gh, gw), device=GPU, generator=self.dice)
            out += amp * F.interpolate(g, (self.h, self.w), mode="bicubic", align_corners=True)[0, 0]
            total += amp * amp
            amp *= rough
        return (out / math.sqrt(total) * .55).clamp(-1.5, 1.5)

    def hairs(self, dx, dy, long=22, thin=.75):
        """Streaks of a dry brush along the field (dx, dy), about -1 to 1."""
        u = self.u
        n = blur(self.grain(), thin * u)
        n = n / n.std()
        size = torch.sqrt(dx * dx + dy * dy) + 1e-6
        field = torch.stack([dx / size, dy / size])
        ys, xs = torch.meshgrid(torch.arange(self.h, device=GPU, dtype=torch.float32), torch.arange(self.w, device=GPU, dtype=torch.float32), indexing="ij")

        def read(im, px, py):
            grid = torch.stack([(px + .5) / self.w * 2 - 1, (py + .5) / self.h * 2 - 1], -1)[None]
            return F.grid_sample(im[None], grid, mode="bilinear", padding_mode="reflection", align_corners=False)[0]

        def drag(n, reach, steps):
            pace = reach * u / steps
            total = n.clone()
            for sign in (1, -1):
                px, py, last = xs.clone(), ys.clone(), field
                for _ in range(steps):
                    f = read(field, px, py)
                    f = f * torch.sign((f * last).sum(0) + 1e-9)  # a line has no front
                    last = f
                    px, py = px + f[0] * pace * sign, py + f[1] * pace * sign
                    total += read(n[None], px, py)[0]
            return total
        # Long streaks are made of short ones, or they would fall apart into dots.
        short = min(long, 14 * 1.5 * thin)
        n = drag(n, short, 14)
        if long > short * 1.4:
            n = drag(n, long, max(4, int(math.ceil(long / short / .7))))
        n = n - n.mean()
        return (n / n.std() * .6).clamp(-1.6, 1.6)

    def mist(self, size, low, high, sx=2.8, dry=.13):
        """Drifting smoke, laid in with a dry brush: a field that grows from y = low to high."""
        n = self.noise(size, 5, .55, sx=sx, sy=.8)
        n = warp(n, 50 * self.u * self.noise(180, 3), 34 * self.u * self.noise(180, 3))
        way = self.noise(240, 2)
        above = step(0, -.45, (self.y - low) / (high - low))  # no wisps on faces
        return n + dry * self.hairs(torch.ones_like(n), .30 * way, 46, 1.0) * (.6 + .4 * n) + 1.6 * step(low, high, self.y) - 1.2 - 2 * above

    def tremble(self, x, much=1.2, size=26):
        """A hand is never quite still."""
        return warp(x, self.noise(size, 3) * much * self.u, self.noise(size, 3) * much * self.u)

    def shape(self, m, r=1.6, much=1.0, size=30):
        """Rounds the outline of a mask off, as a brush would, and keeps its edge crisp."""
        m = blur(m.float(), r * self.u)
        if much:
            m = self.tremble(m, much, size)
        return step(.5 - .30 / max(r, .6), .5 + .30 / max(r, .6), m)


    # --- What a brush, a pen or a pair of compasses can do. All in units; all give masks.

    def full(self, color):
        return torch.ones((3, self.h, self.w), device=GPU) * hexed(color)

    def fade(self, stops, along=None, dry=.0):
        """Colours running into each other from top to bottom: [(place, colour)]."""
        t = self.y / self.H if along is None else along
        if dry:
            t = t + dry * self.hairs(torch.ones_like(t), .05 * self.noise(300, 2), 70, .9)
        pic = self.full(stops[0][1])
        for (a, _), (b, c) in zip(stops, stops[1:]):
            pic = over(pic, c, step(a, b, t))
        return pic

    def poly(self, points, r=1.4, much=1.0):
        im = Image.new("L", (self.w, self.h))
        d = ImageDraw.Draw(im)
        for pts in points if isinstance(points[0][0], (tuple, list)) else [points]:
            d.polygon([(x * self.u, y * self.u) for x, y in pts], fill=255)
        return self.shape(torch.from_numpy(np.asarray(im).astype(np.float32) / 255).to(GPU), r, much)

    def disc(self, x, y, r, rough=3.0, dry=.0):
        """A round sun; `dry` leaves the marks of the brush in it."""
        a = torch.atan2(self.y - y, self.x - x)
        d = torch.sqrt((self.x - x) ** 2 + (self.y - y) ** 2)
        d = d + rough * self.noise(90, 4)
        if dry:
            round_ = self.hairs(-torch.sin(a), torch.cos(a), 90, 1.1)
            d = d + dry * r * (.10 * round_ * step(.55, 1.05, d / r) + .02 * round_)
        return step(r + .8, r - .8, d)

    def stroke(self, pts, wide, dry=.35, thin=(.25, .1), rough=.12):
        """One stroke of a flat brush through the points. It runs dry towards its end."""
        pts = np.array(pts, float)
        n = max(12, 9 * len(pts))
        t = np.linspace(0, len(pts) - 1.0001, n + 1)
        i, f = t.astype(int), (t % 1)[:, None]
        q = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        line = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        lo, hi = (line.min(0) - wide) * self.u, (line.max(0) + wide) * self.u
        x0, y0, x1, y1 = max(0, int(lo[0])), max(0, int(lo[1])), min(self.w, int(hi[0]) + 1), min(self.h, int(hi[1]) + 1)
        out = torch.zeros((self.h, self.w), device=GPU)
        if x1 <= x0 or y1 <= y0:
            return out
        x, y = self.x[y0:y1, x0:x1], self.y[y0:y1, x0:x1]
        best, at, side = torch.full_like(x, 1e9), torch.zeros_like(x), torch.zeros_like(x)
        for k in range(n):
            (ax, ay), (bx, by) = line[k], line[k + 1]
            dx, dy = bx - ax, by - ay
            ln = max(math.hypot(dx, dy), 1e-6)
            h = (((x - ax) * dx + (y - ay) * dy) / ln ** 2).clamp(0, 1)
            ex, ey = x - ax - h * dx, y - ay - h * dy
            far = ex * ex + ey * ey
            near = far < best
            best = torch.where(near, far, best)
            at = torch.where(near, (run[k] + h * ln) / run[-1], at)
            side = torch.where(near, torch.sign(ex * dy - ey * dx), side)
        swell = (thin[0] + (1 - thin[0]) * step(0, .22, at)) * (thin[1] + (1 - thin[1]) * step(1, .45, at))
        across = side * torch.sqrt(best) / (wide / 2 * swell)

        def grain(gw, gh):
            g = torch.randn((1, 1, gh, gw), device=GPU, generator=self.dice)
            grid = torch.stack([(across / 1.3).clamp(-1, 1), at * 2 - 1], -1)[None]
            return F.grid_sample(g, grid, mode="bicubic", padding_mode="border", align_corners=True)[0, 0]
        hair = grain(max(8, int(wide / 2.2)), 3 + int(run[-1] / 90)) + .5 * grain(max(8, int(wide / 1.1)), 4 + int(run[-1] / 40))
        soft = 1.6 / max(wide / 2, 1)
        m = step(-soft, soft, 1 - across.abs() + rough * hair * .8)
        dryness = -2.6 + dry * (2.2 * at + .9 * across.abs() ** 2 + .6)
        out[y0:y1, x0:x1] = m * step(dryness - .12, dryness + .12, hair)
        return out

    def floor(self, horizon, vx, size, turn=0.0, shift=(0, 0)):
        """A chessboard that runs to the horizon: (light squares, how near)."""
        z = 1 / (self.y - horizon).clamp(min=1e-3)
        gx, gz = (self.x - vx) * z * size, 900 * z * size
        c, q = math.cos(turn), math.sin(turn)
        a, b = gx * c - gz * q + shift[0], gx * q + gz * c + shift[1]
        far = z * 900
        m = ((torch.floor(a) + torch.floor(b)) % 2 == 0).float()
        return self.shape(m, 1.0, .8) * (self.y > horizon), far

    def letters(self, text, x, y, tall, weight=800, space=.04, middle=True):
        """Words, cut with a knife that has seen better days. `~` leaves room for the Pawn.
        Gives the mask and where the Pawn belongs: (middle, foot, height)."""
        font = ImageFont.truetype(os.path.join(ROOT, "scr", "ui", "fonts", "Cinzel.ttf"), int(tall * self.u * 1.42))
        font.set_variation_by_axes([weight])
        im = Image.new("L", (self.w, self.h))
        d = ImageDraw.Draw(im)
        gap = tall * self.u * space
        wide = [font.getlength(c) if c != "~" else tall * self.u * .86 for c in text]
        px = x * self.u - (sum(wide) + gap * (len(text) - 1)) / 2 if middle else x * self.u
        pawn = None
        for c, w in zip(text, wide):
            if c == "~":
                pawn = ((px + w / 2) / self.u, y, tall)
            else:
                d.text((px, y * self.u), c, 255, font=font, anchor="ls")
            px += w + gap
        m = torch.from_numpy(np.asarray(im).astype(np.float32) / 255).to(GPU)
        m = self.shape(m, .9, 1.1, 22)
        worn = self.hairs(torch.ones_like(m), .22 + .1 * self.noise(200, 2), 40, .9) + .8 * self.noise(140, 4)
        return m * step(-1.55, -1.25, worn), pawn


def lay(pic, field, *tones):
    """Paints the places where the field is above each threshold: (threshold, colour)."""
    for t, c in tones:
        pic = over(pic, c, step(t - .012, t + .012, field))
    return pic


def over(pic, color, mask):
    """Paints with a colour (or a picture) through a mask."""
    return pic + (hexed(color) - pic) * mask


def times(pic, color, mask):
    """Glazes: what is below shines through."""
    return pic * (1 + (hexed(color) - 1) * mask)


# --- The figures

class Figure:
    """The masks of one shot, as big as the sheet."""

    def __init__(self, name, sheet, place=None):
        d = np.load(os.path.join(CACHE, name + ".npz"))
        self.names = [str(n).strip() for n in d["names"]]
        self.s = sheet

        def get(key, how="bilinear"):
            a = torch.from_numpy(d[key].astype(np.float32)).to(GPU)
            a = a.permute(2, 0, 1) if a.dim() == 3 else a[None]
            if a.shape[-2:] != (sheet.h, sheet.w):
                a = F.interpolate(a[None], (sheet.h, sheet.w), mode=how, **({} if how == "nearest" else {"align_corners": False, "antialias": True}))[0]
            return a[0] if a.shape[0] == 1 else a
        self.what, self.who = get("what", "nearest").round().long(), get("who", "nearest").round().long()
        self.glow, self.far, self.color, self.normal = get("glow", "nearest"), get("far", "nearest"), get("color"), get("normal", "nearest")
        self.light, self.solid = get("light"), (self.what > 0).float()
        self.far = torch.where(self.what > 0, self.far, torch.full_like(self.far, 1e3))

    def only(self, *who):
        """The same shot with just some of its actors."""
        f = copy.copy(self)
        f.solid = self.solid * torch.isin(self.who, torch.tensor(who, device=GPU)).float()
        f.far = torch.where(f.solid > 0, self.far, torch.full_like(self.far, 1e3))
        f.what = torch.where(f.solid > 0, self.what, 0)
        return f

    def place(self, sheet, who, x, foot, high, turn=0.0):
        """One actor taken out of the shot and set down elsewhere, `high` units tall."""
        ys, xs = torch.where(self.who == who)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        wide = high * float(x1 - x0) / float(y1 - y0)
        c, q = math.cos(turn), math.sin(turn)
        a, b = sheet.x - x, sheet.y - foot
        grid = torch.stack([(a * c + b * q) / wide * 2, (b * c - a * q) / high * 2 + 1], -1)[None]

        def got(m, how="nearest"):
            m = m[None] if m.dim() == 2 else m
            m = (m * (self.who == who))[..., y0:y1, x0:x1].float()
            if how != "nearest":  # large pictures shrink without flicker
                k = max(1, int((y1 - y0) / (high * sheet.u)))
                m = F.avg_pool2d(m[None], k, ceil_mode=True)[0] if k > 1 else m
            m = F.grid_sample(m[None], grid, mode=how, padding_mode="zeros", align_corners=False)[0]
            return m[0] if m.shape[0] == 1 else m
        f = Figure.__new__(Figure)
        f.names, f.s = self.names, sheet
        f.what, f.who, f.glow = got(self.what).round().long(), got(self.who).round().long(), got(self.glow)
        f.solid = (f.what > 0).float()
        f.color, f.normal, f.light = got(self.color, "bilinear"), got(self.normal), got(self.light, "bilinear")
        f.far = torch.where(f.what > 0, got(self.far), torch.full((sheet.h, sheet.w), 1e3, device=GPU))
        return f

    def centre(self, name):
        """The middle of everything made of this material, in units, and its width."""
        ys, xs = torch.where((self.what == self.names.index(name) + 1) & (self.solid > 0))
        return float(xs.float().median()) / self.s.u, float(ys.float().median()) / self.s.u, float(xs.float().std()) * 3.4 / self.s.u

    def cut(self, who):
        """The outline of one actor, cropped, for shadows and lettering."""
        m = (self.who == who).float()
        ys, xs = torch.where(m > 0)
        return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def draw(sheet, fig, look):
    """The figure in ink and colour: (picture, mask). `look`:
    paint  {material: colour}, "*" for the rest
    ink    colour of the deepest shadows
    rim    colour of the light along the edges
    dark   how much of the figure lies in shadow, .3 a little, .6 most of it
    glow   colour of what shines"""
    s, u = sheet, sheet.u
    solid = fig.solid
    # Flat colours, one for each material, with rounded borders.
    table = look["paint"]
    colors = {}
    for i, n in enumerate(fig.names):
        c = table.get(n) or table.get(n.split(" ")[0]) or table["*"]
        colors.setdefault(c, []).append(i + 1)
    flat, weight = torch.zeros((3, s.h, s.w), device=GPU), torch.full((s.h, s.w), 1e-9, device=GPU)
    for c, ids in colors.items():
        m = blur(torch.isin(fig.what, torch.tensor(ids, device=GPU)).float(), 1.3 * u) ** 5
        flat += hexed(c) * m
        weight += m
    flat = flat / weight
    # Light, without the smallest bumps, and the way the brush goes: out of the shadow.
    held = blur(solid, 1.8 * u) + 1e-4
    key = blur(fig.light[0] * solid, 1.8 * u) / held
    rim = blur(fig.light[1] * solid, 1.2 * u) / held
    sky = blur(fig.light[2] * solid, 2.2 * u) / held
    broad = blur(key * .8 + sky * .4, 7 * u)
    gx = F.pad(broad[:, 2:] - broad[:, :-2], (1, 1))
    gy = F.pad(broad[2:] - broad[:-2], (0, 0, 1, 1))
    lean = 2e-4  # where nothing changes, the brush goes down to the right
    hairs = s.hairs(blur(gx, 4 * u) + lean, blur(gy, 4 * u) + lean * 1.3, look.get("long", 26))
    wild = s.noise(60, 3)
    t = look.get("dark", .42)
    much = look.get("hairs", .16)
    tone = key * .82 + sky * .22 + much * hairs * (.55 + .45 * wild) + .03 * wild
    lit = step(t - .015, t + .015, tone)             # out of the ink
    half = step(t + .22 - .02, t + .22 + .02, tone + much * .3 * hairs)
    high = step(.86 - .02, .86 + .02, key * .95 + sky * .06 + much * .5 * hairs)
    # Patterns of the surface: scales, planks, weave.
    tint = fig.color.mean(0) * solid
    own = tint / (blur(tint, 6 * u) / (blur(solid, 6 * u) + 1e-4) + .02)
    pattern = step(1.0, .62, blur(own, .5 * u)) * solid * look.get("pattern", .5)
    ink = hexed(look["ink"])
    shade = flat * hexed(look.get("shade", "#8a86a8"))
    pic = flat * .16 + ink * .84                      # the colour lives on in the ink
    pic = over(pic, shade, lit)
    pic = over(pic, flat, half)
    pic = over(pic, flat + (hexed(look.get("light", "#fff3dc")) - flat) * .42, high * look.get("high", .8))
    pic = times(pic, look["ink"], pattern * (.35 + .4 * lit))
    # Paint dries darker along its edges and never quite even.
    edge = (half - blur(half, 3.0 * u)).clamp(0, 1) + (lit - blur(lit, 3.0 * u)).clamp(0, 1)
    pic = pic * (1 - .16 * edge * lit) * (1 + .07 * s.noise(90, 5) * lit)
    # Light along the edges, in one flat colour.
    r = step(.40, .46, rim + .20 * hairs * (.5 + .5 * wild)) * (1 - half * .85)
    edge_light = look["rim"]
    if isinstance(edge_light, dict):
        edge_light = sum(hexed(c) * (fig.who == i).float() for i, c in edge_light.items())
    pic = over(pic, edge_light, r * look.get("rims", 1.0))
    # Lines: where something ends, where it is made of something else, where it folds.
    far = fig.far

    def jump(x, reach=1):
        out = torch.zeros((s.h, s.w), device=GPU)
        for dy, dx in ((0, reach), (reach, 0), (reach, reach), (reach, -reach)):
            out = torch.maximum(out, (x - torch.roll(x, (dy, dx), (0, 1))).abs())
        return out
    reach = max(1, round(u * .7))
    ends = (jump(far, reach) > .035 * far.clamp(1, 60) * .35).float()
    parts = (jump(fig.what.float(), reach) > 0).float() * solid
    nx, ny = blur(fig.normal[0], .8 * u), blur(fig.normal[1], .8 * u)
    folds = step(.55, 1.0, jump(nx, reach) + jump(ny, reach)) * solid
    swell = 1 + .55 * s.noise(110, 3)
    heavy = blur(ends, 1.25 * u) * 2.6 * swell
    fine = blur(parts, .8 * u) * 1.5 * swell + blur(folds, .7 * u) * 1.15 * swell
    line = step(.42, .62, s.tremble(torch.maximum(heavy, fine), .9, 34))
    # In the ink the same lines are scratched out again.
    scratch = step(.50, .72, s.tremble(fine, .9, 34)) * (1 - lit) * (1 - r)
    pic = over(pic, look["ink"], line * torch.maximum(lit, r) * .96)
    pic = over(pic, flat * .55 + hexed(edge_light) * .10, scratch * look.get("scratch", .55))
    # What shines by itself.
    if "glow" in look:
        lamp = (fig.glow > .25) | torch.isin(fig.what, torch.tensor([i + 1 for i, n in enumerate(fig.names) if n in look.get("shine", ())] or [999], device=GPU))
        lamp = lamp.float() * solid
        g = s.shape(lamp, 1.2, .5)
        core = step(.45, .55, blur(lamp, 3.2 * u) * .75 + .05 * hairs)
        pic = over(pic, look["glow"], g)
        pic = over(pic, look.get("core", "#fff6d8"), core * g)
    mask = s.shape(solid, 1.1, .7, 34)
    # The outline is drawn last, and it is the heaviest line.
    skin = step(.30, .55, blur(solid, 1.9 * u) * (1 - solid) * 1.5 * swell)
    whole = torch.maximum(mask, skin)
    pic = over(pic, look["ink"], (skin * (1 - mask)).clamp(0, 1))
    return pic, whole


# --- Paper

def paper(sheet, pic, tone="#f4e7cc", much=1.0, dark=.35):
    """Fibres, tooth and age. Where little paint lies, more of the paper shows."""
    s = sheet
    tooth = blur(s.grain(), .7 * s.u)
    tooth = tooth / tooth.std()
    fibre = s.hairs(torch.ones_like(tooth) + .8 * s.noise(200, 2), .35 + .9 * s.noise(200, 2), 14, .6)
    age = s.noise(420, 5)
    bright = pic.mean(0)
    pic = pic * (1 + much * (.030 * tooth + .022 * fibre) * (.45 + bright)) * (1 + .035 * much * age)
    pic = pic * (1 - .10 * much) + pic * hexed(tone) * .10 * much
    d = ((s.x / s.W - .5) ** 2 * 1.1 + (s.y / s.H - .5) ** 2 * 1.3) * 2
    return (pic * (1 - dark * step(.35, 1.25, d + .05 * age))).clamp(0, 1)


def drops(sheet, count, near, far=900, big=9.0, way=None):
    """Splatter around a point, thrown outwards. A mask."""
    s = sheet
    im = Image.new("L", (s.w, s.h))
    d = ImageDraw.Draw(im)
    rnd = np.random.default_rng(int(torch.randint(1 << 30, (1,), generator=s.dice, device=GPU)))
    for _ in range(count):
        a = rnd.uniform(0, math.tau) if way is None else math.radians(rnd.normal(way, 26))
        q = far * rnd.power(1.1) * rnd.uniform(.2, 1)
        r = big * rnd.pareto(2.2) * .35 + .7
        r = min(r, big)
        x, y = near[0] + math.cos(a) * q, near[1] + math.sin(a) * q
        long = 1 + rnd.exponential(.5)
        pts = [(x + math.cos(b) * r * long * math.cos(a) - math.sin(b) * r * math.sin(a), y + math.cos(b) * r * long * math.sin(a) + math.sin(b) * r * math.cos(a)) for b in np.linspace(0, math.tau, 18)]
        d.polygon([(px * s.u, py * s.u) for px, py in pts], fill=255)
    m = torch.from_numpy(np.asarray(im).astype(np.float32) / 255).to(GPU)
    return s.shape(m, .9, 1.0, 10)


def save(pic, path, **more):
    a = (pic.clamp(0, 1).permute(1, 2, 0).cpu().numpy() * 255 + .5).astype(np.uint8)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(a).save(path, **more)


if __name__ == "__main__":
    import decks
    import pictures
    known = {**pictures.ALL, **decks.ALL}
    args = sys.argv[1:]
    out = args[args.index("--out") + 1] if "--out" in args else os.path.join(ROOT, "art", "cover")
    for name in [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--out")]:
        t0 = time.time()
        torch.manual_seed(1)
        pic = known[name]("--draft" in args)
        see_through = pic.shape[0] == 4
        save(pic, os.path.join(out, name + (".png" if see_through else ".jpg")), **({} if see_through else {"quality": 90 if "--draft" in args else 94, "subsampling": 0}))
        print("DRAWN %s %.0fs" % (name, time.time() - t0), flush=True)
