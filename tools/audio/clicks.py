"""The sounds of buttons, switches and sliders. python tools/audio/clicks.py
A button sounds like what it is drawn as: wood in the menu, and in a match the steel, flesh, lacquer
or machine of the faction. Each sound comes in a few versions, so it is never quite the same."""
import os
import wave

import numpy as np

import instruments as I
from instruments import SR

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scr", "audio")
# A piece (the small, bright tones) meets a board (the low ones): (frequency, loudness, how fast it dies)
MATTER = {
    "wood": dict(piece=((1120, 1, 120), (1980, .8, 170), (3150, .5, 240), (4600, .25, 320)),
                 board=((188, .8, 40), (292, 1, 48), (437, .8, 62), (615, .5, 75), (890, .35, 95)), contact=.4, soft=0, crisp=1.3),
    "iron": dict(piece=((1430, 1, 62), (2570, .8, 74), (4080, .6, 96), (6300, .3, 140)),
                 board=((214, .9, 46), (377, 1, 58), (655, .7, 72)), contact=.35, soft=0, crisp=.9),
    "eldritch": dict(piece=((520, .5, 95), (870, .3, 130)),
                     board=((148, .8, 34), (236, 1, 42), (371, .8, 55)), contact=2.6, soft=.5, crisp=0),
    "dragon": dict(piece=((890, 1, 78), (1610, .9, 110), (2700, .5, 170), (4150, .25, 240)),
                   board=((246, .7, 52), (418, 1, 66), (702, .7, 88)), contact=.4, soft=0, crisp=.7),
    "aether": dict(piece=((2900, .8, 150), (4650, .7, 200), (7050, .35, 260)),
                   board=((265, .9, 60), (505, .8, 78), (1180, .5, 100)), contact=.25, soft=0, crisp=.8),
}
#        pitch, board, hardness, loudness, second touch after, versions
WAYS = {"tap": (1.0, .55, 1.0, .75, .034, 4), "heavy": (.74, 1.5, 1.5, 1.0, .062, 3),
        "back": (.82, .75, 1.6, .55, 0, 3), "notch": (1.32, .16, .6, .34, 0, 4),
        "touch": (1.55, .04, 1.3, .13, 0, 5)}  # the mouse comes in: a fingertip, nothing more


def touch(m, way, seed):
    pitch, board, hard, _, again, _ = WAYS[way]
    I.rng = r = np.random.default_rng(seed)

    def once(gain, bright):
        p = pitch * r.uniform(.965, 1.035)
        modes = [(f * p * r.uniform(.99, 1.01), a * bright * r.uniform(.75, 1.2), d) for f, a, d in m["piece"]]
        modes += [(f * p ** .5 * r.uniform(.99, 1.01), a * board * r.uniform(.85, 1.15), d) for f, a, d in m["board"]]
        return gain * I.struck(modes, m["contact"] * hard, .32, m["soft"], m["crisp"] * bright)

    y = once(1, 1)
    if again:  # it settles
        i = int(again * r.uniform(.85, 1.15) * SR)
        y[i:] += once(.26, 1.3)[:len(y) - i]
    return y


def more(matter, way, y):
    """What wood and iron do not do."""
    r = I.rng
    if matter == "eldritch":  # something wet lets go
        f = {"tap": 330, "heavy": 190, "back": 260, "notch": 520, "touch": 640}[way] * r.uniform(.9, 1.12)
        d = I.drip(f)
        i = int(r.uniform(.012, .022) * SR)
        y[i:i + len(d)] += .9 * d[:len(y) - i]
    if matter == "dragon":  # lacquer with a golden ring in it
        x = I.time(len(y) / SR + .01)[:len(y)]
        f = {"tap": 2790, "heavy": 2090, "back": 2350, "notch": 3520, "touch": 3730}[way] * r.uniform(.995, 1.005)
        y += np.abs(y).max() * {"heavy": .16, "touch": .30}.get(way, .11) * (np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * 17) * np.minimum(x / .002, 1)
    if matter == "aether":  # a relay closes, and for a heavy one an arm moves
        k = int(r.uniform(.011, .015) * SR)
        y[k:] += .55 * y[:-k]
        if way == "heavy":
            s = I.servo(True)
            y[k * 3:k * 3 + len(s)] += .16 * s[:len(y) - k * 3]
    return y


def loudness(y):
    """Small speakers and ears hear little of the low tones."""
    y = y[:int(.14 * SR)]
    return np.sqrt((I.band(y, 500, 7000) ** 2).mean() + .12 * (y ** 2).mean())


def save(name, y):
    y = y[:int(.30 * SR)].copy()
    y[-400:] *= np.linspace(1, 0, 400)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "ui"), exist_ok=True)
    room = I.hall(.28, .25).mean(1)
    room /= np.sqrt((room ** 2).sum())
    count = 0
    for way, (_, _, _, loud, _, versions) in WAYS.items():
        for i in range(versions):
            wanted = None
            for matter, m in MATTER.items():
                seed = 100 * (i + 1) + len(way)
                y = more(matter, way, touch(m, way, seed))
                y = y + .10 * I.fftconvolve(y, room)[:len(y)]
                if wanted is None:
                    y *= loud * .7 / np.abs(y).max()
                    wanted = loudness(y)
                else:  # as loud as the wooden one
                    y *= min(wanted / loudness(y), .85 / np.abs(y).max())
                save(f"ui/{matter}_{way}{i + 1}", y)
                count += 1
    # The clock in the last seconds of a turn.
    I.rng = np.random.default_rng(3)
    y = I.struck([(1480, 1, 90), (2390, .7, 130), (3900, .4, 200), (410, .8, 55), (690, .5, 70)], .3, .3, crisp=.8)
    save("tick", (y + .12 * I.fftconvolve(y, room)[:len(y)]) * .5 / np.abs(y).max())
    print(count, "sounds of buttons")
