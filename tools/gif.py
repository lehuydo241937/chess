import argparse
import os
from pathlib import Path

import numpy as np
from PIL import Image

UNCHANGED = 255


def load(folder, wide):
    out = []
    for f in sorted(folder.glob("*.png")):
        picture = Image.open(f).convert("RGB")
        picture = picture.resize((wide, wide * picture.height // picture.width), Image.LANCZOS)
        out.append(np.asarray(picture).astype(np.int16))
    return out


def calm(pictures):
    for i in range(1, len(pictures)):
        same = np.abs(pictures[i] - pictures[i - 1]).max(2) < 12
        pictures[i] = np.where(same[..., None], pictures[i - 1], pictures[i])


def palette(pictures):
    some = np.concatenate([p[::3, ::3].reshape(-1, 3) for p in pictures[::max(1, len(pictures) // 6)]])
    vivid = some[some.max(1) - some.min(1) > 80]
    some = np.concatenate([some] + [vivid] * 6)
    side = int(len(some) ** .5)
    square = Image.fromarray(some[:side * side].reshape(side, side, 3).astype(np.uint8))
    return square.quantize(UNCHANGED, method=Image.Quantize.MEDIANCUT, kmeans=2)


def main():
    p = argparse.ArgumentParser(description="Makes a small GIF from a folder of pictures written by tools/film.gd.")
    p.add_argument("folder", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("--wide", type=int, default=800)
    args = p.parse_args()
    pictures = load(args.folder, args.wide)
    times = [int(t) for t in (args.folder / "times.txt").read_text().split(",")]
    calm(pictures)
    colours = palette(pictures)
    table = (colours.getpalette()[:3 * UNCHANGED] + [0] * 768)[:768]
    frames, lengths, before = [], [], None
    for i, picture in enumerate(pictures):
        now = np.asarray(Image.fromarray(picture.astype(np.uint8)).quantize(palette=colours, dither=Image.Dither.NONE))
        length = times[i + 1] - times[i] if i + 1 < len(times) else 1500
        if before is not None and (now == before).all():
            lengths[-1] += length
            continue
        frame = Image.fromarray(now if before is None else np.where(now == before, UNCHANGED, now).astype(np.uint8), "P")
        frame.putpalette(table)
        frames.append(frame)
        lengths.append(length)
        before = now
    frames[0].save(args.target, save_all=True, append_images=frames[1:], duration=[max(20, n) for n in lengths],
                   loop=0, transparency=UNCHANGED, disposal=1, optimize=False)
    print(args.target, len(frames), "pictures,", sum(lengths) / 1000, "s,", os.path.getsize(args.target) // 1024, "KB")


if __name__ == "__main__":
    main()
