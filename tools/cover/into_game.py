"""Puts the finished pictures of art/cover into the game, in the sizes it needs.

    python tools/cover/into_game.py
"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART, GAME = os.path.join(ROOT, "art", "cover"), os.path.join(ROOT, "scr", "ui", "cover")


def put(name, size, to, **how):
    im = Image.open(os.path.join(ART, name)).resize(size, Image.LANCZOS)
    im.save(os.path.join(GAME, to), **how)
    print("%-14s %5d kB" % (to, os.path.getsize(os.path.join(GAME, to)) // 1024))


os.makedirs(GAME, exist_ok=True)
for n in ("war", "iron", "eldritch", "dragon", "aether"):
    put(n + ".jpg", (2560, 1440), n + ".webp", quality=93, method=6)
put("splash.jpg", (1920, 1080), "splash.png")
put("logo.png", (1700, 940), "logo.png")
put("icon.png", (256, 256), "icon.png")
