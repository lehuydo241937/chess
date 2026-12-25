"""Samples of the new sounds, to choose from. python tools/audio/samples.py [clicks] [menu] [iron]
They go to build/sound-samples and not into the game."""
import os
import sys
import wave

import numpy as np

import instruments as I
from instruments import SR, Track, hz

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "build", "sound-samples")


def save(name, y):
    y = np.asarray(y)
    k = min(len(y), int(.02 * SR))
    y = y.copy()
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


# --- Clicks ----------------------------------------------------------------
# A piece (the small, bright tones) meets a board (the low ones).

MATTER = {
    "wood": dict(piece=((1120, 1, 120), (1980, .8, 170), (3150, .5, 240), (4600, .25, 320)),
                 board=((188, .8, 40), (292, 1, 48), (437, .8, 62), (615, .5, 75), (890, .35, 95)), contact=.4, soft=0, crisp=1.3),
    "stone": dict(piece=((2350, 1, 62), (3910, .75, 85), (5480, .5, 115), (7450, .3, 150)),
                  board=((410, .8, 75), (745, 1, 90), (1230, .7, 110)), contact=.25, soft=0, crisp=.6),
    "felt": dict(piece=((820, .8, 95), (1290, .5, 130), (2100, .2, 170)),
                 board=((178, .7, 34), (268, 1, 40), (405, .9, 50), (590, .7, 64)), contact=1.9, soft=.22, crisp=0),
}
#        pitch, board, hardness, loudness, second touch after
WAYS = {"tap": (1.0, .55, 1.0, .75, .034), "heavy": (.74, 1.5, 1.5, 1.0, .062),
        "back": (.82, .75, 1.6, .55, 0), "notch": (1.32, .16, .6, .34, 0)}


def click(matter, way, seed):
    m = MATTER[matter]
    pitch, board, hard, loud, again = WAYS[way]
    I.rng = np.random.default_rng(seed)
    r = I.rng

    def touch(gain, bright):
        p = pitch * r.uniform(.965, 1.035)
        modes = [(f * p * r.uniform(.99, 1.01), a * bright * r.uniform(.75, 1.2), d) for f, a, d in m["piece"]]
        modes += [(f * p ** .5 * r.uniform(.99, 1.01), a * board * r.uniform(.85, 1.15), d) for f, a, d in m["board"]]
        return gain * I.struck(modes, m["contact"] * hard, .32, m["soft"], m["crisp"] * bright)

    y = touch(1, 1)
    if again:  # it settles
        i = int(again * r.uniform(.85, 1.15) * SR)
        y[i:] += touch(.26, 1.3)[:len(y) - i]
    y = I.pan(y, r.uniform(-.08, .08))
    y = I.in_hall(y, small, .10)[:int(.42 * SR)]
    return y / np.abs(y).max() * loud * .7


# --- Music -----------------------------------------------------------------
# Eight bars for everybody: the same melody, chords and speed, so one version can turn into another.

BEAT = 60 / 80
BAR = 4 * BEAT
CHORDS = [("D2", "D3 A3 D4 F4"), ("Bb1", "D3 Bb3 D4 F4"), ("F2", "C3 A3 C4 F4"), ("C2", "C3 G3 C4 E4"),
          ("G1", "D3 G3 Bb3 D4"), ("D2", "D3 A3 D4 F4"), ("Bb1", "D3 F3 Bb3 D4"), ("A1", "E3 A3 C#4 E4")]
#         (note, beats) - a leap up, a long look around, two steps down
MELODY = [("D4", 1), ("A4", 2), ("G4", .5), ("F4", .5), ("F4", 1.5), ("E4", .5), ("D4", 2),
          ("A4", 1), ("C5", 2), ("Bb4", .5), ("A4", .5), ("G4", 3), ("E4", .5), ("F4", .5),
          ("G4", 1), ("D5", 2), ("C5", .5), ("Bb4", .5), ("A4", 1.5), ("G4", .5), ("F4", 2),
          ("D4", 1), ("F4", 1), ("Bb4", 1), ("A4", .5), ("G4", .5), ("A4", 3), ("C#4", 1)]
SONG = 8 * BAR


def human(at, much=.008):
    return at + I.rng.normal(0, much)


def sing(track, play, octave=1.0, first=0, last=8, join=1.04, end=("D4", 3.2)):
    at = 0.0
    for note, beats in MELODY:
        if first * 4 <= at < last * 4:
            track.add(human(at * BEAT), play(hz(note) * octave, beats * BEAT * join), 1.12 if beats >= 2 else .95)
        at += beats
    if last == 8:
        track.add(SONG, play(hz(end[0]) * octave, end[1]))


def mix(parts, clap):
    """parts: (track, loudness in dB, how much hall)"""
    total = None
    for track, db, wet in parts:
        y = I.in_hall(track.level(db).y, clap, wet)
        total = y if total is None else total + y
    n = int((SONG + 5.2) * SR)
    y = total[:n]
    y[-int(2.2 * SR):] *= np.linspace(1, 0, int(2.2 * SR))[:, None] ** 1.5
    return I.master(y)


def menu():
    """Slow and grand: harp, low strings, voices from far away."""
    I.rng = np.random.default_rng(11)
    harp, low, warm, tune, high, voices, deep = (Track(SONG) for _ in range(7))
    for bar, (root, chord) in enumerate(CHORDS + [("D2", "D3 A3 D4 F4")]):
        at = bar * BAR
        notes = [hz(root) * 2] + [hz(n) for n in chord.split()]
        last = bar == 8
        low.add(at, I.bowed(hz(root), BAR * (1.0 if last else 1.02), .35, 6, .5, .9, 1.0, spread=.25), 1)
        for i, f in enumerate(notes[1:4]):
            warm.add(at, I.bowed(f, BAR * 1.02, (-.45, .1, .45)[i], 7, .7, .9, 1.25, spread=.3), .8)
        if last:
            for i, f in enumerate(notes + [notes[1] * 4]):
                harp.add(at + i * .07, I.pan(I.pluck(f, 5, .5), -.3 + .1 * i), .9)
        else:
            order = [0, 1, 2, 3, 4, 3, 2, 3] if bar % 2 == 0 else [0, 2, 3, 4, 3 + 1, 3, 2, 1]
            for i, k in enumerate(order):
                f = notes[min(k, 4)] * (2 if bar >= 4 and i in (4,) else 1)
                harp.add(human(at + i * BEAT / 2, .010), I.pan(I.pluck(f, 3.4, .42 + .1 * I.rng.random()), -.35 + .12 * k), (1.1 if i == 0 else .8) * I.rng.uniform(.85, 1.1))
        if bar >= 3:
            for i, f in enumerate(notes[1:5]):
                voices.add(at, I.choir(f, BAR * 1.02, "oo" if bar < 5 else "oh" if bar < 7 else "ah", -.5 + .33 * i, 9, .9, 1.1), 1 if bar > 3 else .6)
    sing(tune, lambda f, s: I.bowed(f, s, -.15, 10, .16, .35, .95, spread=.35), .5)
    sing(high, lambda f, s: I.bowed(f, s, -.45, 11, .2, .4, 1.0, spread=.3), 1.0, 4)
    for at, g in ((0, .7), (4 * BAR, .9), (6 * BAR + 3 * BEAT, .5), (7 * BAR, .7), (7 * BAR + 2 * BEAT, .6), (7 * BAR + 3 * BEAT, .8), (SONG, 1.2)):
        deep.add(at, I.pan(I.drum(73.4, 2.4, .12, 1.0, 1.9), .2), g)
    return mix([(harp, -21, .35), (low, -23, .3), (warm, -25, .5), (tune, -19.5, .45), (high, -23, .55), (voices, -24, .8), (deep, -24, .5)], big)


def iron():
    """Iron Sovereignty. Four bars of a quiet board, then the fight begins."""
    I.rng = np.random.default_rng(5)
    motor, low, brass, tromb, war, small_drum, metal, hold = (Track(SONG) for _ in range(8))
    for bar, (root, chord) in enumerate(CHORDS):
        at = bar * BAR
        fight = bar >= 4
        f = hz(root) * 2
        notes = [hz(n) for n in chord.split()]
        for i, (up, g) in enumerate(((1, 1.2), (1, .7), (1.5, .8), (1, .7), (2, 1.0), (1.5, .7), (1, .8), (1.5, .75))):
            motor.add(human(at + i * BEAT / 2, .005), I.spiccato(f * up, .4), g)
            if fight:
                motor.add(human(at + i * BEAT / 2, .005), I.spiccato(f * up * 2, -.3), g * .8)
                if i in (3, 7):
                    motor.add(human(at + (i + .5) * BEAT / 2, .005), I.spiccato(f * up * 2, -.3), .7)
        low.add(at, I.bowed(hz(root), BAR * 1.02, .35, 6, .25, .5, .9, spread=.25))
        for i, n in enumerate(notes[:3]):
            hold.add(at, I.bowed(n, BAR * 1.02, (-.5, 0, .5)[i], 7, .4, .6, 1.2, spread=.25), .8)
        if fight:
            for n in (hz(root) * 2, hz(root) * 3 if root != "A1" else hz("E3")):
                tromb.add(at, I.horn(n, BEAT * 1.5, .35, 3, .05, .2, 1.25))
                tromb.add(at + 2 * BEAT, I.horn(n, BEAT * .8, .35, 3, .05, .2, 1.25), .85)
        hits = ((0, 1.0), (1.5, .55), (2, .8), (3.5, .6)) if fight else ((0, .8), (2.5, .4))
        for b, g in hits:
            war.add(human(at + b * BEAT, .004), I.pan(I.drum(58 if b in (0, 2) else 74, 1.5, .55, 1.1, 3.4), .15), g)
        if fight:
            for b, g in ((1, .8), (1.75, .3), (2.5, .35), (2.75, .4), (3, .9), (3.25, .3), (3.5, .45), (3.75, .5)):
                small_drum.add(human(at + b * BEAT, .004), I.pan(I.snare(), -.25), g)
            for b in (1, 3):
                metal.add(at + b * BEAT, I.pan(I.anvil(1180 if b == 1 else 1050), .55), .8 if b == 1 else 1)
        else:
            metal.add(at + 3 * BEAT, I.pan(I.anvil(1050), .55), .5)
    for i in range(12):  # a roll into the fight
        small_drum.add(3 * BAR + 2 * BEAT + i * BEAT / 6, I.pan(I.snare(), -.25), .12 + .055 * i)
    sing(brass, lambda f, s: I.horn(f, s * .97, -.25, 4, .08, .3, .8), .5, 0, 4)
    sing(brass, lambda f, s: I.horn(f, s * .97, -.25, 5, .06, .3, 1.35), 1.0, 4, 8, end=("D4", 2.4))
    sing(tromb, lambda f, s: I.horn(f, s * .97, .1, 3, .06, .3, 1.1), .5, 4, 8, end=("D3", 2.4))
    for f in ("D2", "A2", "D3"):
        tromb.add(SONG, I.horn(hz(f), 2.4, .3, 3, .05, .6, 1.2))
        hold.add(SONG, I.bowed(hz(f) * 2, 2.4, 0, 8, .05, .9, 1.0))
    war.add(SONG, I.drum(55, 2.4, .6, 1.2, 2.4), 1.4)
    metal.add(SONG, I.pan(I.anvil(1050, 2.4), .4), 1.1)
    return mix([(motor, -22, .22), (low, -25, .25), (hold, -27, .5), (brass, -18.5, .4), (tromb, -22, .35), (war, -18, .35), (small_drum, -26, .35), (metal, -28.5, .5)], big)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1:] or ["clicks", "menu", "iron"]
    small, big = I.hall(.28, .25), I.hall(2.4)
    if "clicks" in what:
        for matter in MATTER:
            for way in WAYS:
                for i in range(4 if way in ("tap", "notch") else 2):
                    save(f"{matter}_{way}{i + 1}", click(matter, way, 100 * (i + 1) + len(way)))
    if "menu" in what:
        save("music_menu", menu())
    if "iron" in what:
        save("music_iron", iron())
