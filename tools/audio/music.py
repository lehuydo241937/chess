"""The music of the game. python tools/audio/music.py [menu iron_calm iron_battle ...] [--out folder]

Everybody has the same melody, chords, speed and length, so at any moment one version can turn
into another. A faction has two layers that are played together: `calm` always, `battle` while
there is fighting. `danger` lies above both while a King is threatened.
Four parts of eight bars: the theme, a second theme, the theme in full, a quiet part."""
import os
import subprocess
import sys
import time as clock
import wave

import numpy as np

import instruments as I
from instruments import SR, Track, hz, pan

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "build", "music")
BEAT = 60 / 80
BAR = 4 * BEAT
BARS = 32
SONG = BARS * BAR

THEME = [("D2", "D3 A3 D4 F4"), ("Bb1", "D3 Bb3 D4 F4"), ("F2", "C3 A3 C4 F4"), ("C2", "C3 G3 C4 E4"),
         ("G1", "D3 G3 Bb3 D4"), ("D2", "D3 A3 D4 F4"), ("Bb1", "D3 F3 Bb3 D4"), ("A1", "E3 A3 C#4 E4")]
SECOND = [("G1", "D3 G3 Bb3 D4"), ("C2", "E3 G3 C4 E4"), ("F2", "F3 A3 C4 F4"), ("Bb1", "D3 F3 Bb3 D4"),
          ("G1", "D3 G3 Bb3 D4"), ("E2", "E3 G3 Bb3 D4"), ("A1", "E3 A3 D4 E4"), ("A1", "E3 A3 C#4 E4")]
QUIET = [("D2", "D3 A3 D4 F4"), ("C2", "D3 A3 D4 F4"), ("Bb1", "D3 F3 Bb3 D4"), ("G1", "D3 G3 Bb3 D4"),
         ("D2", "D3 A3 D4 F4"), ("F2", "C3 A3 C4 F4"), ("Bb1", "D3 F3 Bb3 D4"), ("A1", "E3 A3 C#4 E4")]
CHORDS = [(hz(r), [hz(n) for n in c.split()]) for r, c in THEME + SECOND + THEME + QUIET]

# A leap up, a long look around, two steps down.
TUNE = [("D4", 1), ("A4", 2), ("G4", .5), ("F4", .5), ("F4", 1.5), ("E4", .5), ("D4", 2),
        ("A4", 1), ("C5", 2), ("Bb4", .5), ("A4", .5), ("G4", 3), ("E4", .5), ("F4", .5),
        ("G4", 1), ("D5", 2), ("C5", .5), ("Bb4", .5), ("A4", 1.5), ("G4", .5), ("F4", 2),
        ("D4", 1), ("F4", 1), ("Bb4", 1), ("A4", .5), ("G4", .5), ("A4", 3), ("C#4", 1)]
ANSWER = [("Bb4", 2), ("A4", 1), ("G4", 1), ("G4", 1.5), ("E4", .5), ("C5", 2),
          ("A4", 2), ("Bb4", 1), ("C5", 1), ("D5", 3), ("C5", .5), ("Bb4", .5),
          ("Bb4", 1), ("D5", 2), ("C5", .5), ("Bb4", .5), ("G4", 1), ("Bb4", 2), ("A4", .5), ("G4", .5),
          ("A4", 1), ("D5", 2), ("E5", 1), ("E5", 2), ("C#5", 2)]
ECHO = [("D4", 1), ("A4", 3), (None, 4), ("D4", 1), ("Bb4", 3), (None, 4),
        ("A4", 1), ("D5", 2), ("C5", .5), ("Bb4", .5), ("A4", 1.5), ("G4", .5), ("F4", 2),
        ("D4", 1), ("F4", 1), ("Bb4", 1), ("A4", .5), ("G4", .5), ("E4", 2), ("C#4", 2)]
PARTS = [TUNE, ANSWER, TUNE, ECHO]
assert all(sum(b for _, b in p) == 32 for p in PARTS)


def human(at, much=.007):
    return at + I.rng.normal(0, much)


def bars(parts=(0, 1, 2, 3)):
    """part, bar within it, when, root, the four notes above"""
    for b, (root, notes) in enumerate(CHORDS):
        if b // 8 in parts:
            yield b // 8, b % 8, b * BAR, root, notes


def sing(track, play, part, octave=1.0, gain=1.0, join=1.04):
    """Note by note, by a section."""
    at = part * 8 * BAR
    for note, beats in PARTS[part]:
        if note:
            track.add(human(at), play(hz(note) * octave, beats * BEAT * join), gain * (1.1 if beats >= 2 else .95))
        at += beats * BEAT


def alone(track, part, loud, where=0.0, gain=1.0, late=0.0, **k):
    """All in one breath, by a single player."""
    y = I.solo(PARTS[part], BEAT, loud, **k)
    track.add(part * 8 * BAR + late, pan(y / np.sqrt((y ** 2).mean() + 1e-12) * .1, where), gain)


def tracks(n):
    return [Track(SONG) for _ in range(n)]


def beds(low, warm, dark=1.2, parts=(0, 1, 2, 3), rise=.5):
    """Low strings on the root, others on the chord."""
    for part, bar, at, root, notes in bars(parts):
        low.add(at, I.bowed(root, BAR * 1.02, .35, 6, rise, .8, .95, spread=.25))
        for i, f in enumerate(notes[:3]):
            warm.add(at, I.bowed(f, BAR * 1.02, (-.5, .05, .5)[i], 6, rise * 1.4, .9, dark, spread=.3), .8)


def finish(parts, db):
    """parts: (track, loudness in dB, how much hall). What still sounds at the end sounds at the start again."""
    I.rng = np.random.default_rng(99)
    clap = I.hall(2.4)
    n = int(SONG * SR)
    total = np.zeros((n, 2))
    for track, loud, wet in parts:
        y = I.in_hall(track.level(loud).y, clap, wet)
        total += y[:n]
        rest = y[n:2 * n]
        total[:len(rest)] += rest
    return I.master(total, db)


# --- Menu ------------------------------------------------------------------

def menu():
    """Slow and grand: harp, low strings, voices from far away."""
    harp, low, warm, tune, high, voices, deep, far = tracks(8)
    for part, bar, at, root, notes in bars():
        up = [root * 2] + notes
        order = [0, 1, 2, 3, 4, 3, 2, 3] if bar % 2 == 0 else [0, 2, 3, 4, 4, 3, 2, 1]
        for i, k in enumerate(order):
            if part == 3 and bar < 4 and i % 2:
                continue
            f = up[k] * (2 if (part in (1, 2) or bar >= 4) and i == 4 else 1)
            harp.add(human(at + i * BEAT / 2, .010), pan(I.pluck(f, 3.4, .42 + .1 * I.rng.random()), -.35 + .12 * k), (1.1 if i == 0 else .8) * I.rng.uniform(.85, 1.1))
        if part in (1, 2) or bar >= 4:
            vowel = {0: "oo", 1: "oh", 2: "ah", 3: "oo"}[part]
            for i, f in enumerate(notes):
                voices.add(at, I.choir(f, BAR * 1.02, vowel, -.5 + .33 * i, 8, .9, 1.1), {0: .6, 1: .8, 2: 1.1, 3: .7}[part])
        if bar in (0, 4) or bar == 7:
            for b, g in ((0, .9),) if bar != 7 else ((0, .6), (2, .6), (3, .8)):
                deep.add(at + b * BEAT, pan(I.drum(73.4, 2.4, .12, 1.0, 1.9), .2), g * (1.3 if part == 2 else 1 if part else .8))
    beds(low, warm, 1.25)
    sing(tune, lambda f, s: I.bowed(f, s, -.15, 9, .16, .35, .95, spread=.35), 0, .5)
    sing(high, lambda f, s: I.bowed(f, s, -.45, 10, .2, .4, 1.0, spread=.3), 1, 1, .9)
    sing(high, lambda f, s: I.bowed(f, s, -.45, 10, .2, .4, 1.0, spread=.3), 2, 2, .8)
    sing(tune, lambda f, s: I.bowed(f, s, -.15, 9, .16, .35, .95, spread=.35), 2, 1, 1)
    sing(far, lambda f, s: I.horn(f, s * .97, .3, 3, .12, .35, .8), 2, .5, .8)
    sing(far, lambda f, s: I.horn(f, s * .97, .3, 2, .14, .4, .7), 3, .5, 1)
    return finish([(harp, -21, .35), (low, -23.5, .3), (warm, -25.5, .5), (tune, -20, .45), (high, -21.5, .55), (voices, -24.5, .8), (deep, -25, .5), (far, -23, .8)], -18)


# --- Iron Sovereignty: brass, drums, anvil ----------------------------------

def iron_calm():
    motor, low, warm, lead, war, metal, line = tracks(7)
    for part, bar, at, root, notes in bars():
        for i, up in enumerate((1, 1, 1.5, 1, 2, 1.5, 1, 1.5)):
            if part != 3 or i % 2 == 0:
                motor.add(human(at + i * BEAT / 2, .005), I.spiccato(root * 2 * up, .4), 1.2 if i == 0 else .75)
        for b, g in ((0, .8), (2.5, .4)) if part != 3 else ((0, .6),):
            war.add(human(at + b * BEAT, .004), pan(I.drum(58 if b == 0 else 74, 1.5, .5, 1.1, 3.4), .15), g)
        if bar % 2:
            metal.add(at + 3 * BEAT, pan(I.anvil(1050), .55), .5)
    beds(low, warm, 1.2)
    for part, octave, bright in ((0, .5, .8), (1, 1, .85), (2, 1, 1.0), (3, .5, .7)):
        sing(lead, lambda f, s, b=bright: I.horn(f, s * .97, -.25, 4, .08, .3, b), part, octave)
    sing(line, lambda f, s: I.bowed(f, s, .1, 8, .16, .35, 1.0), 1, .5)
    sing(line, lambda f, s: I.bowed(f, s, -.1, 9, .16, .35, 1.0), 2, 1)
    return finish([(motor, -25, .22), (low, -25, .25), (warm, -26.5, .5), (lead, -19.5, .42), (war, -22, .4), (metal, -32, .6), (line, -24, .5)], -20)


def iron_battle():
    motor, brass, stabs, war, small, metal = tracks(6)
    for part, bar, at, root, notes in bars():
        for i, (up, g) in enumerate(((1, 1.2), (1, .7), (1.5, .8), (1, .7), (2, 1.0), (1.5, .7), (1, .8), (1.5, .75))):
            motor.add(human(at + i * BEAT / 2, .005), I.spiccato(root * 2 * up, .4), g)
            motor.add(human(at + i * BEAT / 2, .005), I.spiccato(root * 4 * up, -.3), g * .8)
            if i in (3, 7) or part == 2 and i % 2:
                motor.add(human(at + (i + .5) * BEAT / 2, .005), I.spiccato(root * 4 * up, -.3), .7)
        for n in (root * 2, root * 3):
            stabs.add(at, I.horn(n, BEAT * 1.5, .35, 3, .05, .2, 1.25))
            stabs.add(at + 2 * BEAT, I.horn(n, BEAT * .8, .35, 3, .05, .2, 1.25), .85)
            if part in (1, 2):
                stabs.add(at + 3 * BEAT, I.horn(n * (9 / 8 if bar % 2 else 1), BEAT * .6, .35, 3, .05, .2, 1.25), .7)
        for b, g in ((0, 1.0), (1.5, .55), (2, .8), (3.5, .6)):
            war.add(human(at + b * BEAT, .004), pan(I.drum(58 if b in (0, 2) else 74, 1.5, .55, 1.1, 3.4), .15), g)
        for b, g in ((1, .8), (1.75, .3), (2.5, .35), (2.75, .4), (3, .9), (3.25, .3), (3.5, .45), (3.75, .5)):
            small.add(human(at + b * BEAT, .004), pan(I.snare(), -.25), g)
        if bar in (3, 7):
            for i in range(12):
                small.add(at + 2 * BEAT + i * BEAT / 6, pan(I.snare(), -.25), .1 + .05 * i)
        for b in (1, 3):
            metal.add(at + b * BEAT, pan(I.anvil(1180 if b == 1 else 1050), .55), .8 if b == 1 else 1)
    for part, octave in ((0, 1), (1, .5), (2, 1), (3, .5)):
        sing(brass, lambda f, s: I.horn(f, s * .95, -.25, 4, .06, .28, 1.35), part, octave, .9)
    return finish([(motor, -21, .22), (brass, -22, .4), (stabs, -21, .35), (war, -17.5, .35), (small, -25, .35), (metal, -28, .5)], -19)


# --- Eldritch Pact: voices, a cello that slides, things that crawl -------------

def eldritch_calm():
    drone, voices, cello, rims, heart, talk, wet, high = tracks(8)
    for part, bar, at, root, notes in bars():
        drone.add(at, I.growl(root, BAR * 1.02, .1), 1)
        if bar % 2 == 0:
            drone.add(at, I.growl(hz("D2"), BAR * 2.02, -.2, 1.5, 1.5), .5)
        vowel = "oo" if part in (0, 3) else "oh"
        for i, f in enumerate(notes[:3]):
            voices.add(at, I.choir(f * 2 ** (I.rng.normal(0, 9) / 1200), BAR * 1.05, vowel, -.6 + .6 * i, 7, 1.0, 1.4), 1 if part else .8)
        for b, g in ((0, 1), (.4, .65)):
            heart.add(human(at + b * BEAT, .012), I.drum(49, 1.0, .10, 1.2, 5), g)
        if bar % 4 == 2:  # a note that does not know where it wants to go
            x = np.arange(int(SR * BAR * 1.6)) / SR
            f = notes[3] * 2 * 2 ** ((60 * np.sin(2 * np.pi * x / (BAR * 1.6)) + 45 * x / x[-1]) / 1200)
            y = sum(I.turn(I.one_of(notes[3] * 2, lambda h, n: I.body(h) / n ** 1.2, "slide"), f * 2 ** (c / 1200)) for c in (-9, 0, 11))
            high.add(at, pan(y * I.swell(len(x), 1.6, 1.8), I.rng.uniform(-.6, .6)))
        if part in (1, 3) and bar % 2 == 0:
            y = I.whisper(BAR * 1.7)
            w = np.sin(np.arange(len(y)) / SR * .9 + bar) * .8
            talk.add(at, np.stack([y * (1 - w) / 2, y * (1 + w) / 2], 1))
        for _ in range(I.rng.integers(1, 4)):
            wet.add(at + I.rng.uniform(0, BAR), pan(I.drip(I.rng.uniform(320, 760)), I.rng.uniform(-.9, .9)), I.rng.uniform(.3, 1))
    bow = lambda h, n: I.body(h) / n ** 1.0 / (1 + (h / 3600) ** 3)
    for part, octave in ((0, .5), (1, .5), (2, 1), (3, .5)):
        alone(cello, part, bow, -.15, 1, octave=octave, glide=.22, vibrato=26, speed=4.6, dip=.25)
        at = part * 8 * BAR
        for note, beats in PARTS[part]:
            if note and beats >= 1:
                rims.add(at + (BEAT if part in (0, 3) else 0), pan(I.glass(hz(note) * 2, beats * BEAT), .45), .8)
            at += beats * BEAT
    return finish([(drone, -25, .4), (voices, -22.5, .8), (cello, -20.5, .5), (rims, -28, .9), (heart, -24, .3), (talk, -36, .8), (wet, -36, 1.0), (high, -34, .9)], -20)


def eldritch_battle():
    skins, chant, crawl, deep, teeth, wail = tracks(6)
    for part, bar, at, root, notes in bars():
        for b, f, g in ((0, 55, 1.2), (.75, 82, .5), (1.5, 62, 1.0), (2.25, 98, .5), (3, 55, 1.0), (3.5, 82, .6), (3.75, 98, .45)):
            skins.add(human(at + b * BEAT, .010), pan(I.drum(f * I.rng.uniform(.98, 1.02), 1.3, .4, 1.15, 3.8), (f - 75) / 60), g)
        for b, g in ((0, 1.1), (1.5, .9), (3, 1.0)):
            for f, w in ((root * 2, -.3), (root * 3, .3), (root * 4, 0)):
                chant.add(human(at + b * BEAT, .012), I.choir(f, BEAT * .45, "ah" if b == 0 else "oh", w, 7, .035, .25), g)
        for i in range(16):
            up = (1, 1, 2, 1, 16 / 15 * 2, 1, 2, 1)[i % 8]
            teeth.add(human(at + i * BEAT / 4, .006), I.spiccato(root * 2 * up, -.35 if i % 2 else .35, .09, 5), (1.1, .5, .75, .5)[i % 4])
        k = at + I.rng.uniform(0, .3)
        while k < at + BAR:  # runs of small feet
            for j in range(I.rng.integers(5, 14)):
                crawl.add(k + j * I.rng.uniform(.028, .045), pan(I.chitin(), I.rng.uniform(-.9, .9)), I.rng.uniform(.3, 1))
            k += I.rng.uniform(.6, 1.5)
        deep.add(at, I.growl(root * (1 if root > 50 else 2), BAR * .95, 0, .15, .4), 1.1 if bar % 2 == 0 else .8)
        if bar in (3, 7):
            for j in range(10):
                skins.add(at + 2 * BEAT + j * BEAT / 5, pan(I.drum(70 + 4 * j, .8, .5, 1, 5), -.4 + .08 * j), .2 + .07 * j)
    sing(wail, lambda f, s: I.choir(f, s, "ah", -.1, 9, .10, .4), 2, 1)
    sing(wail, lambda f, s: I.choir(f, s, "oh", -.1, 9, .12, .4), 1, .5)
    return finish([(skins, -17.5, .35), (chant, -20, .5), (crawl, -31, .4), (deep, -23, .35), (teeth, -24, .25), (wail, -23.5, .7)], -19)


# --- Dragon Soul: plucked strings, flute, big drums ----------------------------

PENTA = [hz(n) for n in ("D3", "F3", "G3", "A3", "C4", "D4", "F4", "G4", "A4", "C5", "D5", "F5", "G5", "A5")]


def dragon_calm():
    strings, wind, low, warm, bells, soft = tracks(6)
    for part, bar, at, root, notes in bars():
        up = [root * 2] + notes + [notes[1] * 2, notes[2] * 2]
        order = ((0, 2, 3, 4, 5, 4, 3, 2), (0, 3, 4, 6, 5, 4, 3, 4))[bar % 2]
        for i, k in enumerate(order):
            if part == 3 and i in (1, 3, 5):
                continue
            strings.add(human(at + i * BEAT / 2, .010), pan(I.zheng(up[k], 2.6, .75, 1 if i % 4 else None), .35 - .1 * k), (1.15 if i == 0 else .8) * I.rng.uniform(.8, 1.1))
            if part == 2 and i % 2 == 0:
                strings.add(human(at + (i + .5) * BEAT / 2, .006), pan(I.zheng(up[k] * 2 if up[k] < 330 else up[k], 1.6, .8, 1), -.3), .5)
        if bar in (3, 7):  # a hand over all strings
            run = PENTA[2:] if bar == 3 else PENTA[::-1][:12]
            for i, f in enumerate(run):
                strings.add(at + 3 * BEAT + i * BEAT / 13, pan(I.zheng(f, 1.8, .8, 1), .5 - .08 * i), .28 + .025 * i)
        if bar % 4 == 0:
            bells.add(at, pan(I.temple_bell(294), -.5), 1)
        for b, g in ((0, .8), (3, .35)):
            soft.add(human(at + b * BEAT, .006), pan(I.taiko(60, 1.6, .35), .1), g)
    beds(low, warm, 1.3, rise=.7)
    for part, octave in ((0, 2), (1, 1), (2, 2), (3, 1)):
        alone(wind, part, I.flute, -.2, 1, overtones=6, octave=octave, glide=.05, vibrato=22, speed=5.0, breath=.10, grace=.07, dip=.5)
    return finish([(strings, -20.5, .35), (wind, -21.5, .6), (low, -26, .3), (warm, -28, .5), (bells, -30, .9), (soft, -24, .45)], -20)


def dragon_battle():
    big_one, middle, sticks, fast, brass, bronze, line = tracks(7)
    for part, bar, at, root, notes in bars():
        for b, g in ((0, 1.25), (.75, .7), (1.5, .9), (2.5, .8), (3, 1.0)):
            big_one.add(human(at + b * BEAT, .005), pan(I.taiko(54, 1.7, 1.0), .05), g)
        for i in range(16):
            if i not in (0, 3, 6, 10, 12):
                middle.add(human(at + i * BEAT / 4, .006), pan(I.drum(104 + 16 * (i % 3), .7, .8, .8, 6.5), -.45 if i % 2 else .45), (.35, .2, .5, .25)[i % 4] * (1.4 if bar in (3, 7) and i > 8 else 1))
        for b in (.5, 1, 2, 2.25, 3.5, 3.75):
            sticks.add(human(at + b * BEAT, .005), pan(I.rim(), .5), I.rng.uniform(.6, 1))
        for i in range(16):
            up = (1, 1, 2, 1, 1.5, 1, 2, 1.5, 1, 1, 2, 1, 1.5, 2, 1.5, 1)[i]
            fast.add(human(at + i * BEAT / 4, .005), pan(I.pipa(root * 2 * up), -.3), (1.1, .55, .8, .6)[i % 4])
            if part == 2 and i % 2 == 0:
                fast.add(human(at + i * BEAT / 4, .005), pan(I.pipa(root * 4 * up), .3), .6)
        for n in (root * 2, root * 3):
            brass.add(at, I.horn(n, BAR * (.9 if bar % 2 else .7), .3, 3, .35, .4, 1.15), 1)
        if bar % 4 == 0:
            bronze.add(at, pan(I.gong(82 if bar == 0 else 98), -.2), 1.1 if bar == 0 else .6)
    sing(line, lambda f, s: I.bowed(f, s, -.4, 9, .10, .3, .9), 0, 1)
    sing(line, lambda f, s: I.bowed(f, s, -.4, 9, .10, .3, .9), 1, .5)
    sing(line, lambda f, s: I.bowed(f, s, -.4, 10, .10, .3, .9), 2, 2, .8)
    sing(line, lambda f, s: I.horn(f, s * .95, -.1, 4, .06, .3, 1.2), 2, .5, .9)
    sing(line, lambda f, s: I.bowed(f, s, -.4, 9, .10, .3, .9), 3, .5)
    return finish([(big_one, -20.5, .35), (middle, -22.5, .3), (sticks, -28, .35), (fast, -20.5, .25), (brass, -22.5, .4), (bronze, -27, .7), (line, -21.5, .45)], -19)


# --- Aether-Mech: machines that sing ------------------------------------------

def aether_calm():
    cloud, steps, lead, bells, tick, arms, low = tracks(7)
    for part, bar, at, root, notes in bars():
        b32 = part * 8 + bar
        open_ = .35 + .55 * (.5 - .5 * np.cos(2 * np.pi * b32 / 8))  # it opens and closes again
        for i, f in enumerate(notes):
            cloud.add(at, I.pad(f, BAR * 1.02, -.6 + .4 * i, open_ * .5), .9)
        low.add(at, I.section(root, BAR * 1.0, I.low_pass(330, 3), 3, .12, .5, 0, .2, 0, 5, name="sub"))
        up = notes + [notes[1] * 2, notes[2] * 2, notes[3] * 2]
        for i, k in enumerate((0, 2, 4, 1, 3, 5, 2, 4, 6, 3, 5, 2, 4, 1, 3, 2)):
            if part == 3 and i % 4 == 3:
                continue
            y = I.blip(up[k], open_)
            g = (1.0, .6, .75, .55)[i % 4]
            steps.add(at + i * BEAT / 4, pan(y, -.55 if i % 2 else .55), g)
            steps.add(at + (i + 3) * BEAT / 4, pan(y, .7 if i % 2 else -.7), g * .28)
        for i in range(8):
            tick.add(at + i * BEAT / 2, pan(I.struck([(1900 if i % 2 else 2500, 1, 240), (3700, .5, 330), (640, .4, 150)], .2, .08), .3 if i % 2 else -.3), .8 if i % 2 else 1)
        if bar in (1, 3, 6):
            for j, up_ in enumerate((True, False)[:1 + bar % 2]):
                arms.add(at + (3 + .5 * j) * BEAT, pan(I.servo(up_), .6), .8)
    for part, octave in ((0, 1), (1, 1), (2, 2), (3, 1)):
        alone(lead, part, I.odd, .1, 1, overtones=21, octave=octave, glide=.06, vibrato=11, speed=5.8, dip=.35)
        at = part * 8 * BAR
        for note, beats in PARTS[part]:
            if note and (part in (1, 3) or beats >= 2):
                bells.add(at, pan(I.fm(hz(note) * 2), -.4), 1 if beats >= 1 else .6)
            at += beats * BEAT
    return finish([(cloud, -23, .5), (steps, -23, .3), (lead, -23, .45), (bells, -26, .6), (tick, -36, .25), (arms, -38, .4), (low, -24, .1)], -20)


def aether_battle():
    boom, hits, air, bass, stabs, arms, line = tracks(7)
    for part, bar, at, root, notes in bars():
        for b, g in ((0, 1.1), (1, .95), (1.75, .5), (2, 1.0), (3, .95)) + (((3.5, .6), (3.75, .7)) if bar % 4 == 3 else ()):
            boom.add(at + b * BEAT, I.kick(), g)
        for b, g in ((1, 1), (3, 1)) + (((3.75, .5),) if bar % 2 else ()):
            hits.add(at + b * BEAT, pan(I.clank(430 if b == 1 else 390), .15), g)
            hits.add(at + b * BEAT, pan(I.snare(), -.1), g * .8)
        for i in range(16):
            air.add(at + i * BEAT / 4, pan(I.hiss(.20 if i % 4 == 2 else .06), -.4 if i % 2 else .4), 1 if i % 4 == 2 else .45)
            up = (1, 1, 2, 1, 1, 2, 1, 1.5, 1, 1, 2, 1, 1.5, 1, 2, 1)[i]
            bass.add(at + i * BEAT / 4, I.buzz(root * (2 if root < 50 else 1) * up), .45 if i % 4 == 0 else .9)  # it ducks under the drum
        for b, g in ((0, 1), (1.5, .85), (2.75, .7)) if part in (0, 2) else ((0, 1), (2.5, .8)):
            for i, f in enumerate(notes[1:]):
                stabs.add(at + b * BEAT, I.section(f, BEAT * .3, I.low_pass(3400, 3), 5, .008, .16, -.5 + .5 * i, .4, 0, 11, name="stab"), g)
        if bar in (3, 7):
            for j in range(8):
                arms.add(at + 2 * BEAT + j * BEAT / 4, pan(I.clank(260 + 45 * j), -.6 + .15 * j), .4 + .08 * j)
            arms.add(at + 3.5 * BEAT, pan(I.servo(True), .5), .6)
    for part, octave, g in ((0, 1, .8), (1, 1, 1), (2, 2, .8), (3, .5, 1)):
        sing(line, lambda f, s: I.section(f, s * .96, I.low_pass(2300, 3), 5, .02, .16, -.1, .6, 7, 10, name="saw lead"), part, octave, g)
    return finish([(boom, -17.5, .08), (hits, -23, .3), (air, -32, .15), (bass, -20, .08), (stabs, -24, .35), (arms, -29, .4), (line, -23, .4)], -19)


# --- Whoever's King it is ---------------------------------------------------

def danger():
    heart, shiver, pulse, low = tracks(4)
    for part, bar, at, root, notes in bars():
        for b, g in ((0, 1), (.5, .7), (2, 1), (2.5, .7)):
            heart.add(human(at + b * BEAT, .004), I.drum(52, .9, .16, 1.2, 5), g)
        for i in range(8):
            pulse.add(at + i * BEAT / 2, pan(I.struck([(1250, 1, 130), (2100, .6, 190), (300, .7, 60)], .35, .12), .5 if i % 2 else -.5), 1 if i % 2 == 0 else .7)
        more = .6 + .4 * (bar % 4) / 3
        for f, w in ((hz("A4"), -.5), (hz("Bb4"), .5), (hz("D5"), -.2), (hz("Eb5") if bar % 2 else hz("D5"), .3)):
            y = I.bowed(f, BAR * 1.02, w, 5, .5, .6, .95)
            x = np.arange(len(y)) / SR
            shiver.add(at, y * (.35 + .65 * np.abs(np.sin(np.pi * 13.3 * x + w)))[:, None], more)
        if bar % 2 == 0:
            low.add(at, I.horn(root * (2 if root < 60 else 1), BAR * 1.7, 0, 4, 2.4, 1.2, 1.1))
    return finish([(heart, -18, .2), (shiver, -23, .45), (pulse, -30, .3), (low, -23, .4)], -23)


SONGS = [menu, iron_calm, iron_battle, eldritch_calm, eldritch_battle, dragon_calm, dragon_battle, aether_calm, aether_battle, danger]


def write(name, y):
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = [a for a in sys.argv[1:] if not a.startswith("-")] or [s.__name__ for s in SONGS]
    if len(names) > 1:  # each in its own process
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        running = [subprocess.Popen([sys.executable, __file__, n], env=env) for n in names]
        sys.exit(max(p.wait() for p in running))
    song = next(s for s in SONGS if s.__name__ == names[0])
    I.rng = np.random.default_rng(sum(map(ord, names[0])))
    start = clock.time()
    write(names[0], song())
    print(names[0], "%.0f s" % (clock.time() - start))
