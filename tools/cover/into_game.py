"""Puts the finished pictures of art/cover and art/decks into the game, in the sizes it needs.

    python tools/cover/into_game.py
"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DECKS = ("technology_advancing", "stim_mania", "helling_spawner", "the_virus", "wings_and_claws", "the_eye_and_the_dragon_fist", "megamech_assembly", "scrap_evolution")


def put(name, size, to, kind="cover", **how):
    os.makedirs(os.path.join(ROOT, "scr", "ui", kind), exist_ok=True)
    path = os.path.join(ROOT, "scr", "ui", kind, to)
    im = Image.open(os.path.join(ROOT, "art", kind, name)).resize(size, Image.LANCZOS)
    im.save(path, **how)
    print("%-34s %5d kB" % (to, os.path.getsize(path) // 1024))


for n in DECKS:
    put(n + ".jpg", (1600, 1800), n + ".webp", "decks", quality=92, method=6)
put("split.png", (96, 2160), "split.png", "decks")
for n in ("war", "iron", "eldritch", "dragon", "aether"):
    put(n + ".jpg", (2560, 1440), n + ".webp", quality=93, method=6)
put("splash.jpg", (1920, 1080), "splash.png")
put("logo.png", (1700, 940), "logo.png")
put("icon.png", (256, 256), "icon.png")
