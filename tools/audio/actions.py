"""What the pieces sound like when they do something. python tools/audio/actions.py [name ...]
scr/audio/action/<who>_<what><number>.wav, and skill_<ability>.wav for each ability.
Everybody has the same kinds of sounds, but made of what they are made of: chess pieces of
hard wood, Iron of steel and powder, the Pact of wet flesh, dragons of claws and fire,
Aether of motors and sparks."""
import os
import sys
import wave
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.signal import fftconvolve, istft, stft

import instruments as I
from instruments import SR, band, struck, time

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scr", "audio", "action")


# --- Building blocks -------------------------------------------------------

def noise(n):
    return I.rng.standard_normal(n)


def vary(f, much=.04):
    return f * (1 + I.rng.uniform(-much, much))


def mix(*parts, sec=None):
    """parts: (when, sound, how loud)"""
    n = int(SR * sec) if sec else max(int(a * SR) + len(y) for a, y, _ in parts)
    out = np.zeros(n)
    for a, y, g in parts:
        i = max(0, int(a * SR))
        y = y[:max(0, n - i)]
        out[i:i + len(y)] += g * y
    return out


def unit(y):
    return y / (np.abs(y).max() + 1e-9)


def line(sec, *points):
    """A curve through (when 0..1, value), the values on a scale of tones."""
    x = np.linspace(0, 1, int(SR * sec))
    return np.exp(np.interp(x, [p[0] for p in points], np.log([p[1] for p in points])))


def air(sec, path, wide=.6, env=None):
    """Noise around a pitch that moves. wide: in octaves."""
    n = int(SR * sec)
    f, t, z = stft(noise(n), SR, nperseg=1024, noverlap=768)
    at = np.interp(t * SR, np.arange(n), path if np.ndim(path) else np.full(n, path))
    z = z * np.exp(-.5 * (np.log2(np.maximum(f, 20)[:, None] / at[None]) / wide) ** 2)
    y = istft(z, SR, nperseg=1024, noverlap=768)[1]
    y = np.pad(y, (0, max(0, n - len(y))))[:n]
    return unit(y) * (env if env is not None else I.swell(n, .02, .05))


def whoosh(sec, low, high, peak=.62):
    """Something passes quickly."""
    x = np.linspace(0, 1, int(SR * sec))
    return air(sec, line(sec, (0, low), (peak, high), (1, low * 1.3)), .55, np.where(x < peak, (x / peak) ** 2.2, np.exp(-(x - peak) * 9)))


def fade(sec, d, rise=.002):
    x = time(sec)
    return np.exp(-x * d) * np.minimum(x / rise, 1)


def throat(sec, pitch, mouth, rough=.5, breath=.15, env=None, harsh=1.0):
    """A creature. pitch: curve. mouth: (tone at the start, at the end, loudness, width in octaves)."""
    n = len(pitch)
    wild = pitch * (1 + I.drift(n, 12, .008) + I.drift(n, 4, .02))
    p = 2 * np.pi * np.cumsum(wild) / SR
    k = np.linspace(0, 1, n)
    y = np.zeros(n)
    for h in range(1, 70):
        f = wild * h
        if f.min() > 9500:
            break
        loud = .015
        for a, b, g, w in mouth:
            loud = loud + g * np.exp(-.5 * (np.log2(f / (a * (b / a) ** k)) / w) ** 2)
        y += loud * (f < 10000) * np.sin(h * p + h * h * .7) / h ** (.55 / harsh)
    y = unit(y)
    y *= 1 + rough * (.6 * np.sin(p / 2) + .4 * np.sin(p / 3)) + rough * .35 * unit(band(noise(n), None, 60))
    wind = sum(g * air(sec, a * (b / a) ** k, w * 1.3, np.ones(n)) for a, b, g, w in mouth)
    y = unit(y) + .7 * breath * unit(wind)
    return np.tanh(1.6 * y) * (env if env is not None else I.swell(n, .03, sec * .4))


def scatter(count, sec, grain, early=1.6):
    """Many small things, more of them at the beginning."""
    return mix(*[(sec * I.rng.random() ** early, grain(), I.rng.uniform(.25, 1)) for _ in range(count)], sec=sec + .5)


def metal(f, d=1.0, crisp=.6):
    f = vary(f, .08)
    return struck([(f * q * vary(1, .01), a, k * d) for q, a, k in ((1, .8, 22), (1.51, .5, 30), (2.76, 1, 34), (4.12, .6, 48), (5.43, .4, 62), (7.9, .2, 90))], .22, .6 / d ** .5, crisp=crisp)


def thud(f, sec=.35, d=16, dirt=.5):
    x = time(sec)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * np.exp(-x * 45))) / SR) * np.exp(-x * d) + dirt * band(noise(len(x)), 60, 600) * np.exp(-x * d * 2.2) * .5


def wood(f, d=1.0):
    f = vary(f)
    return struck([(f * q, a, k * d) for q, a, k in ((1, 1, 30), (1.83, .8, 42), (3.1, .55, 60), (5.4, .35, 95), (8.7, .18, 140))], .7, .3, crisp=.55)


def squelch(sec, low=260, high=1300):
    """Wet things that are moved."""
    n = int(SR * sec)
    path = np.exp(np.interp(np.arange(n), np.linspace(0, n, max(4, int(sec * 26))), I.rng.uniform(np.log(low), np.log(high), max(4, int(sec * 26)))))
    lumps = np.clip(unit(band(noise(n), None, 26, 1)) + .35, 0, 1)
    y = air(sec, path, .28, lumps) * np.interp(np.linspace(0, 1, n), [0, .03, .5, 1], [0, 1, .6, 0])
    drops = scatter(int(5 + sec * 14), sec * .8, lambda: I.drip(I.rng.uniform(140, 620)))
    return mix((0, y, 1), (0, unit(drops), .55))


def flame(sec, rise=.05, low=90, high=700):
    n = int(SR * sec)
    k = np.linspace(0, 1, n)
    env = np.minimum(k * sec / rise, 1) * (1 - k) ** .7
    flutter = 1 + .5 * unit(band(noise(n), None, 14, 1))
    body = air(sec, line(sec, (0, low * 1.5), (.2, high), (1, low * 2)), 1.0, env * flutter)
    tongue = air(sec, line(sec, (0, 500), (.25, 2600), (1, 900)), .8, env ** 1.5 * flutter)
    sparks = scatter(int(sec * 45), sec * .85, lambda: struck([(I.rng.uniform(1500, 6000), 1, 420)], .15, .05, crisp=1.2), 1.0)
    return mix((0, body, 1), (0, tongue, .45), (0, unit(sparks), .28), sec=sec + .1)


def shot(power=1.0):
    """Powder: the crack, the blow, the roar that rolls away."""
    crack = band(noise(int(SR * .05)), 900) * fade(.05, 130, .0004)
    blow = air(.22, line(.22, (0, 1700), (1, 260)), 1.1, fade(.22, 26, .0008))
    roll = air(.7, line(.7, (0, 420), (1, 110)), .9, fade(.7, 7.5, .01))
    return mix((0, unit(crack), 1), (0, blow, .95), (0, thud(vary(72), .5, 11, .3), .9 * power), (.015, roll, .42))


def spark(sec=.25, count=9):
    n = int(SR * sec)
    y = np.zeros(n)
    for _ in range(count):
        i = int(I.rng.uniform(0, .85) * n)
        k = int(I.rng.uniform(.003, .016) * SR)
        y[i:i + k] += (band(noise(k), 2500) * I.rng.uniform(.3, 1))[:n - i]
    buzz = np.sign(np.sin(2 * np.pi * 118 * time(sec)[:n])) * band(noise(n), 1500, 7000) * .25
    return (y + buzz * (np.abs(y) > 0)) * np.linspace(1, .3, n)


def sweep(sec, *points, bright=2600, env=None):
    """The voice of a machine, sliding."""
    way = line(sec, *points)
    y = I.turn(I.one_of(300, I.low_pass(bright, 3), f"sweep {bright}"), way)
    return y * (env if env is not None else I.swell(len(way), .01, .06))


def bell(f, sec=1.0, d=1.0):
    return struck([(f, 1, 5 * d), (f * 2.0, .5, 8 * d), (f * 2.98, .28, 12 * d), (f * 4.1, .12, 18 * d)], .5, sec)


def beep(f, sec=.09):
    x = time(sec)
    return (np.sin(2 * np.pi * f * x) + .25 * np.sin(2 * np.pi * f * 3 * x)) * I.swell(len(x), .004, .03)


def crunch(count=14, sec=.22, f=700):
    return scatter(count, sec, lambda: struck([(vary(f, .5), 1, 90), (vary(f * 2.3, .5), .7, 140)], .5, .12, crisp=1.4), 1.2)


# --- What everybody can do --------------------------------------------------
# select: it is picked. go: it leaves its square. step: it arrives. swing: the blow before it lands.
# shot: it fires. hurt: it is hit. death. appear: it comes onto the board.

def chess(what):
    if what == "select":
        return mix((0, wood(640, 1.4), .7), (.03, air(.12, 1500, .7), .12))
    if what == "go":
        return air(.17, line(.17, (0, 700), (.5, 1500), (1, 900)), .8, I.swell(int(SR * .17), .03, .09))
    if what == "step":
        return mix((0, wood(235), 1), (0, thud(vary(92), .2, 26, .3), .7), (I.rng.uniform(.045, .06), wood(330, 1.4), .25))
    if what == "swing":
        return whoosh(.24, 260, vary(1300, .15))
    if what == "hurt":
        return mix((0, wood(410), 1), (0, unit(crunch(9, .10, 900)), .7), (0, thud(110, .2, 24), .6))
    if what == "death":
        return mix((0, wood(290), 1), (0, unit(crunch(20, .22, 700)), .9), (.05, thud(80, .3, 15), .7), (.22, wood(420), .35), (.31, wood(520), .22), (.38, wood(610), .14))
    return mix((0, whoosh(.3, 300, 1500, .8), .35), (.24, wood(235), 1), (.24, thud(88, .25, 22), .7))


def iron(what):
    if what == "select":  # the bolt of a rifle
        return mix((0, metal(1350, 1.8), .7), (.085, metal(1020, 1.6), 1), (.085, thud(180, .1, 40), .4))
    if what == "go":
        return mix((0, unit(scatter(6, .16, lambda: metal(I.rng.uniform(1500, 2900), 2.4, .3), 1)), .7), (0, air(.2, 520, .8), .5))
    if what == "step":
        return mix((0, thud(vary(66), .32, 17), 1), (0, metal(620, 1.5), .55), (.035, metal(1500, 2.2), .25))
    if what == "swing":
        x = time(.4)
        ring = sum(a * np.sin(2 * np.pi * vary(f, .01) * x) for f, a in ((2380, 1), (3970, .6), (6120, .35))) * np.exp(-x * 11) * np.minimum(x / .12, 1)
        return mix((0, whoosh(.24, 380, vary(2200, .15)), 1), (.05, ring, .16))
    if what == "shot":
        return mix((0, shot(), 1), (I.rng.uniform(.30, .38), metal(3100, 2.2, .2), .09), (I.rng.uniform(.43, .5), metal(3600, 2.4, .2), .05))
    if what == "hurt":
        return mix((0, metal(560, .8), 1), (0, I.anvil(vary(980), .5), .5), (0, thud(95, .25, 20), .8), (.03, unit(scatter(4, .12, lambda: metal(2400, 3, .2))), .25))
    if what == "death":
        return mix((0, metal(430, .7), 1), (0, thud(70, .4, 12), .9), (.06, unit(scatter(15, .62, lambda: metal(I.rng.uniform(500, 1900), 1.4), 1.1)), .85), (.42, thud(58, .4, 13), .8), (.10, air(.7, line(.7, (0, 5200), (1, 2600)), .6, fade(.7, 4, .04)), .28))
    return mix((0, whoosh(.26, 200, 700, .85), .4), (.22, thud(60, .4, 12), 1), (.22, metal(480), .8), (.34, metal(900, 1.6), .5), (.30, air(.5, 4600, .6, fade(.5, 6, .03)), .25))


def eldritch(what):
    if what == "select":
        return mix((0, throat(.30, line(.30, (0, vary(105)), (.4, 150), (1, 90)), ((420, 700, 1, .4), (1250, 900, .5, .3)), .9, .35), 1), (.05, squelch(.2, 300, 900), .5))
    if what == "go":
        return mix((0, squelch(.24, 380, 1700), 1), (0, unit(scatter(7, .2, I.chitin, 1)), .35))
    if what == "step":
        return mix((0, thud(vary(84), .2, 24), .7), (0, band(noise(int(SR * .1)), 150, 1500) * fade(.1, 55), .35), (.012, squelch(.18, 220, 900), .8))
    if what == "swing":
        return mix((0, whoosh(.25, 500, vary(3400, .15), .7), 1), (.02, throat(.24, line(.24, (0, 210), (1, 330)), ((800, 1300, 1, .4), (2500, 2900, .5, .3)), .8, .5), .45))
    if what == "shot":  # it spits
        spit = air(.13, line(.13, (0, 2600), (1, 700)), .6, fade(.13, 24, .004))
        return mix((0, spit, 1), (0, throat(.16, line(.16, (0, 260), (1, 120)), ((600, 420, 1, .5),), .8, .4), .8), (.05, squelch(.32, 500, 2300), .55), (.03, I.drip(vary(900, .1))[::-1], .3))
    if what == "hurt":
        return mix((0, thud(105, .2, 24), .7), (0, squelch(.26, 240, 1300), 1), (.02, throat(.28, line(.28, (0, vary(560, .1)), (.2, 700), (1, 330)), ((1100, 900, 1, .4), (2700, 2300, .7, .3)), .7, .4), .6))
    if what == "death":
        n = int(SR * 1.1)
        k = np.linspace(0, 1, n)
        cry = throat(1.1, line(1.1, (0, vary(620, .08)), (.12, 880), (.5, 470), (1, 130)), ((1500, 600, 1, .45), (3100, 1700, .7, .35)), .9, .5, np.minimum(k / .03, 1) * (1 - k) ** .8)
        return mix((0, cry, 1), (.05, throat(.9, line(.9, (0, 240), (1, 70)), ((500, 300, 1, .5),), 1.0, .4), .5), (0, squelch(.5, 200, 1200), .7), (.62, squelch(.45, 160, 800), .8), (.60, thud(70, .3, 15), .7))
    return mix((0, squelch(.55, 200, 1100), 1), (.18, throat(.42, line(.42, (0, 90), (.7, 190), (1, 150)), ((400, 900, 1, .4), (1500, 2100, .5, .3)), 1.0, .4), .75), (.36, squelch(.3, 400, 1900), .6), (.12, unit(scatter(9, .4, I.chitin, 1)), .22))


def dragon(what):
    chest = ((330, 420, 1, .5), (900, 760, .6, .35), (2300, 1900, .22, .3))
    if what == "select":
        return throat(.48, line(.48, (0, vary(74)), (.35, 98), (1, 62)), chest, .9, .35, I.swell(int(SR * .48), .08, .26))
    if what == "go":
        return mix((0, air(.26, line(.26, (0, 240), (.4, 620), (1, 200)), .8, I.swell(int(SR * .26), .05, .17)), 1), (.02, unit(scatter(5, .16, lambda: struck([(I.rng.uniform(1800, 3300), 1, 160)], .3, .08, crisp=.8), 1)), .2))
    if what == "step":
        claws = mix(*[(.012 + .017 * i, struck([(vary(1700, .15), 1, 120), (vary(3100, .15), .6, 170)], .25, .1, crisp=.9), .8) for i in range(3)])
        return mix((0, thud(vary(54), .4, 13), 1), (0, wood(160, 1.3), .4), (0, claws, .28))
    if what == "swing":  # three claws
        return mix(*[(.028 * i, whoosh(.24, 420 + 90 * i, vary(2300 + 500 * i, .08), .66), .8) for i in range(3)], (0, throat(.24, line(.24, (0, 105), (1, 150)), chest, .9, .4), .55))
    if what == "shot":  # a string is let go, an arrow of fire flies
        return mix((0, unit(I.pluck(vary(98), .4, .9, .97, .3)), .8), (0, wood(520, 1.6), .5), (.015, whoosh(.34, 600, 2500, .3), .7), (.02, flame(.5, .04, 130, 900), .95), (.02, thud(82, .3, 16, .2), .6))
    if what == "hurt":
        return mix((0, thud(76, .3, 17), 1), (0, wood(300), .6), (0, unit(crunch(6, .08, 1300)), .3), (.02, throat(.34, line(.34, (0, vary(165)), (.2, 190), (1, 92)), ((520, 400, 1, .5), (1250, 950, .7, .35), (2600, 2100, .3, .3)), .9, .4), .85))
    if what == "death":
        n = int(SR * 1.4)
        k = np.linspace(0, 1, n)
        cry = throat(1.4, line(1.4, (0, vary(150)), (.12, 205), (.55, 120), (1, 48)), ((620, 330, 1, .5), (1400, 800, .7, .35), (2900, 1700, .3, .3)), .95, .45, np.minimum(k / .05, 1) * (1 - k) ** .7)
        return mix((0, cry, 1), (.86, thud(46, .6, 9), 1), (.88, wood(140), .5), (1.0, thud(60, .4, 14), .4), (.86, unit(crunch(10, .2, 900)), .22))
    return mix((0, flame(.75, .10, 80, 620), 1), (.05, thud(52, .5, 9), .8), (.22, throat(.5, line(.5, (0, 85), (.4, 120), (1, 78)), chest, .9, .4), .7))


def aether(what):
    if what == "select":
        return mix((0, unit(I.servo(True)), .55), (.13, beep(vary(1175, .01), .06), .5), (.20, beep(1568, .09), .55))
    if what == "go":
        s = sweep(.24, (0, 210), (.6, vary(560, .1)), (1, 470), bright=2200)
        return mix((0, unit(s) * (1 + .4 * np.sin(2 * np.pi * 48 * time(.24)[:len(s)])), .7), (0, air(.2, 5200, .5), .22))
    if what == "step":
        return mix((0, thud(vary(78), .24, 21), 1), (0, unit(I.clank(vary(330))), .6), (.03, unit(I.hiss(.14)), .22), (.075, metal(1250, 2.2), .2))
    if what == "swing":  # a piston
        return mix((0, unit(I.hiss(.2)), .4), (0, sweep(.2, (0, 170), (1, vary(720, .1)), bright=1800), .3), (.02, whoosh(.24, 350, 1700, .68), .9), (.15, metal(760, 1.8), .4))
    if what == "shot":
        x = time(.34)
        beam = np.sin(2 * np.pi * np.cumsum(190 + vary(2700, .08) * np.exp(-x * 17)) / SR + 2.2 * np.exp(-x * 14) * np.sin(2 * np.pi * np.cumsum(90 + 1900 * np.exp(-x * 20)) / SR)) * fade(.34, 9, .001)
        return mix((0, beam, 1), (0, band(noise(int(SR * .06)), 2000) * fade(.06, 70, .0005), .35), (0, thud(88, .3, 17, .1), .8), (.05, spark(.22, 6), .2))
    if what == "hurt":
        return mix((0, unit(I.clank(vary(360))), 1), (0, unit(crunch(8, .09, 1100)), .5), (0, thud(100, .22, 21), .8), (.03, unit(spark(.26, 10)), .4))
    if what == "death":  # it runs down
        n = int(SR * 1.0)
        k = np.linspace(0, 1, n)
        down = unit(sweep(1.0, (0, vary(520, .06)), (.15, 560), (1, 26), bright=1900, env=np.minimum(k / .01, 1) * (1 - k) ** .5))
        return mix((0, unit(I.clank(300)), .9), (0, thud(74, .35, 14), .8), (.02, down * (1 + .5 * np.sin(2 * np.pi * np.cumsum(38 * (1 - k * .8)) / SR)), .7), (.05, unit(spark(.7, 18)), .4), (.35, unit(scatter(11, .55, lambda: metal(I.rng.uniform(600, 2300), 1.7), 1)), .6), (.95, thud(60, .3, 16), .6))
    return mix((0, sweep(.42, (0, 70), (1, 640), bright=2400), .55), (.10, metal(700, 1.7), .4), (.22, metal(900, 1.7), .45), (.34, unit(I.clank(390)), .8), (.34, thud(76, .3, 18), .7), (.44, beep(1175, .07), .35), (.52, beep(1760, .12), .4))


# --- Abilities --------------------------------------------------------------

def skill(name):
    r = I.rng
    if name == "triage":  # the needle, then warmth
        return mix((0, air(.16, 6200, .5, fade(.16, 18, .01)), .35), (.02, metal(2300, 3), .15), (.10, bell(587, .9), .7), (.22, bell(740, .9), .7), (.34, bell(880, 1.1), .8))
    if name == "railgun":
        x = time(.9)
        tear = np.sin(2 * np.pi * np.cumsum(70 + 5200 * np.exp(-x * 13)) / SR + 3 * np.exp(-x * 7) * np.sin(2 * np.pi * 173 * x)) * fade(.9, 6, .0006)
        return mix((0, shot(1.4), 1), (0, tear, .7), (.01, unit(spark(.55, 26)), .35), (.02, I.anvil(720, .9), .22), (.05, thud(44, .8, 5), .7))
    if name == "stim":
        beat = I.drum(56, .4, .15, 1.2, 6)
        return mix((0, air(.28, line(.28, (0, 7000), (1, 3600)), .5, fade(.28, 9, .01)), .6), (0, metal(1900, 2.5), .25), (.20, unit(beat), .9), (.36, unit(beat), .7), (.62, unit(beat), 1), (.78, unit(beat), .8), (.25, whoosh(.65, 200, 900, .85), .35))
    if name == "fortify":  # plates fall into place
        return mix(*[(.11 * i, metal(860 - 150 * i, .9), .75) for i in range(3)], *[(.11 * i, thud(120 - 16 * i, .25, 20), .6) for i in range(3)], (.36, thud(58, .5, 10), 1), (.36, I.anvil(610, 1.0), .55), (.40, bell(1174, .8, 1.3), .14))
    if name == "research":
        ticks = [(.055 * i + r.uniform(-.006, .006), struck([(vary(2100, .1), 1, 230), (vary(840, .1), .8, 120)], .3, .1, crisp=.9), r.uniform(.5, .9)) for i in range(9)]
        return mix(*ticks, (.52, bell(1568, 1.0), .8), (.52, bell(2093, .8), .35))
    if name == "synthesize":
        hum = sweep(.75, (0, 82), (.6, 110), (1, 164), bright=700)
        return mix((0, unit(hum), .45), (0, unit(scatter(16, .6, lambda: I.drip(r.uniform(420, 1100)), 1)), .7), (.62, bell(1319, .9), .6), (.70, bell(1760, .9), .5))
    if name == "spawn_helling":
        cry = throat(.42, line(.42, (0, 520), (.3, 980), (.7, 800), (1, 620)), ((1700, 2300, 1, .4), (3600, 3900, .6, .3)), .8, .45)
        return mix((0, squelch(.45, 250, 1200), 1), (.10, unit(crunch(8, .12, 1200)), .35), (.28, cry, .7), (.35, unit(scatter(14, .45, I.chitin, 1)), .4))
    if name == "spawn_husk":
        groan = throat(.85, line(.85, (0, 62), (.4, 92), (1, 55)), ((360, 520, 1, .5), (980, 760, .5, .35)), 1.0, .4)
        return mix((0, squelch(.7, 150, 700), 1), (.05, unit(crunch(14, .35, 420)), .5), (.22, groan, .9), (.60, thud(56, .4, 13), .8))
    if name == "spore_burst":
        return mix((0, thud(70, .4, 12, .8), 1), (0, air(.7, line(.7, (0, 420), (.2, 1500), (1, 3800)), .9, fade(.7, 5.5, .012)), .8), (.04, unit(scatter(60, .8, lambda: struck([(r.uniform(2600, 6800), 1, 300)], .3, .05), 1.3)), .3), (.02, squelch(.45, 300, 1500), .7))
    if name == "devour":
        snarl = throat(.38, line(.38, (0, 130), (.6, 240), (1, 170)), ((560, 900, 1, .45), (1900, 2400, .6, .3)), 1.0, .45)
        return mix((0, snarl, .9), (.20, unit(crunch(16, .14, 520)), 1), (.22, thud(88, .25, 18), .8), (.24, squelch(.35, 200, 1000), .8), (.52, I.drip(150)[::-1], .7), (.60, I.drip(120), .7))
    if name == "join":
        song = sum(I.choir(f, .7, "oh", 0, 5, .25, .5).mean(1) for f in (110, 164.8, 174.6))
        return mix((0, squelch(.55, 260, 1500), .9), (.10, squelch(.55, 200, 900), .7), (0, unit(song[:int(SR * 1.2)]), .55), (0, unit(scatter(24, .6, I.chitin, .8)), .35))
    if name == "blessing":
        run = [(.055 * i, unit(I.pluck(f, 1.1, .8, .996, .09)), .45) for i, f in enumerate((293.7, 349.2, 440, 523.3, 587.3, 698.5, 880))]
        return mix(*run, (.30, unit(I.temple_bell(587, 1.8)), .75), (0, air(.8, line(.8, (0, 1200), (1, 4800)), .6, I.swell(int(SR * .8), .3, .4)), .12))
    if name == "flame_line":
        return mix((0, unit(I.pluck(82, .5, .9, .97, .3)), .6), (0, whoosh(.5, 500, 2400, .25), .6), (.01, flame(.95, .04, 110, 1000), 1), (0, thud(62, .5, 9, .4), .8))
    if name == "claw_sweep":
        growl = throat(.6, line(.6, (0, 90), (.4, 165), (1, 100)), ((420, 640, 1, .5), (1200, 1500, .6, .35)), .95, .4)
        return mix(*[(.09 * i, whoosh(.32, 380, 2200 + 450 * i, .6), .9) for i in range(4)], (0, growl, .8), (.28, unit(crunch(9, .16, 1500)), .3))
    if name in ("roar", "fire_breath"):
        long_ = 1.35 if name == "roar" else 1.0
        n = int(SR * long_)
        k = np.linspace(0, 1, n)
        cry = throat(long_, line(long_, (0, 88), (.18, 168), (.55, 150), (1, 66)), ((480, 760, 1, .5), (1150, 1400, .8, .35), (2500, 2700, .35, .3)), 1.0, .5, np.minimum(k / .07, 1) * (1 - k) ** .5)
        low = throat(long_, line(long_, (0, 44), (.18, 84), (1, 36)), ((210, 300, 1, .5),), .8, .2, np.minimum(k / .07, 1) * (1 - k) ** .5)
        if name == "roar":
            return mix((0, cry, 1), (0, low, .8), (.05, thud(42, .9, 5), .5))
        return mix((0, cry, .75), (0, low, .6), (.12, flame(1.35, .12, 100, 900), 1), (.12, thud(48, .8, 6), .6))
    if name == "dragon_fist":
        return mix((0, whoosh(.26, 260, 1500, .85), .8), (.0, throat(.24, line(.24, (0, 120), (1, 215)), ((520, 800, 1, .5), (1500, 1700, .5, .35)), .8, .4), .6), (.20, unit(I.taiko(52, 1.0, 1.0)), 1), (.20, wood(200), .6), (.21, unit(I.gong(116, 1.6)), .35))
    if name == "salvage":
        bits = mix(*[(.045 * i + r.uniform(0, .03), metal(700 + 130 * i, 2, .4), .7) for i in range(11)])
        x = time(.75)
        hum = np.sin(2 * np.pi * 92 * x) * (1 + .7 * np.sin(2 * np.pi * 23 * x)) * I.swell(len(x), .1, .2)
        return mix((0, unit(bits), .9), (0, hum, .45), (.62, beep(1318, .08), .4), (.70, beep(1976, .14), .45))
    if name == "missiles":  # one of them
        x = time(.55)
        whistle = np.sin(2 * np.pi * np.cumsum(vary(1500) + 900 * x / .55 + 25 * np.sin(2 * np.pi * 31 * x)) / SR) * I.swell(len(x), .1, .3)
        return mix((0, thud(110, .2, 24, 1.0), .7), (0, air(.55, line(.55, (0, 700), (.3, 2300), (1, 1500)), .8, fade(.55, 5, .015)), 1), (.02, whistle, .13))
    if name == "rocket_dash":
        x = np.linspace(0, 1, int(SR * .8))
        env = np.minimum(x / .12, 1) * (1 - x) ** .8
        return mix((0, air(.8, line(.8, (0, 260), (.4, 1100), (1, 500)), 1.1, env * (1 + .3 * unit(band(noise(len(x)), None, 60)))), 1), (0, sweep(.8, (0, 60), (.5, 190), (1, 90), bright=900, env=env), .5), (0, thud(60, .4, 11, 1), .8))
    if name == "magnet":
        x = time(.75)
        hum = (np.sin(2 * np.pi * 86 * x) + .6 * np.sin(2 * np.pi * 172 * x) + .4 * np.sin(2 * np.pi * 259 * x)) * (.55 + .45 * np.sin(2 * np.pi * np.cumsum(9 + 26 * x / .75) / SR)) * I.swell(len(x), .05, .1)
        return mix((0, hum, .8), (0, sweep(.7, (0, 130), (1, 520), bright=1500), .3), (.66, unit(I.clank(280)), 1), (.66, thud(70, .3, 15), .8))
    if name == "assemble":
        lock = [(.17 * i, unit(I.clank(270 + 60 * i)), .8) for i in range(4)] + [(.17 * i + .06, unit(I.servo(i % 2 == 0)), .3) for i in range(4)] + [(.17 * i, thud(92 - 9 * i, .3, 17), .7) for i in range(4)]
        chord = sum(I.section(f, .75, I.low_pass(1900, 3), 4, .05, .5, 0, 0, 0, 9, name="power").mean(1) for f in (73.4, 110, 146.8, 220))
        return mix(*lock, (.72, unit(chord), .8), (.72, thud(46, .8, 6), .9), (.74, unit(spark(.4, 12)), .25))
    if name == "reconnect":
        return mix((0, unit(I.servo(True)), .5), (.20, unit(I.clank(410)), .9), (.20, thud(90, .25, 20), .7), (.24, unit(spark(.2, 7)), .3), (.38, beep(1175, .07), .4), (.47, beep(1568, .12), .45))
    # what is no ability, but has no other home
    if name == "warp":
        x = time(.5)
        shimmer = sum(np.sin(2 * np.pi * f * x * (1 + .1 * x)) * np.exp(-((x - .06 * i) / .11) ** 2) for i, f in enumerate((880, 1174, 1568, 2093, 2794)))
        return mix((0, shimmer, .3), (0, whoosh(.5, 500, 3200, .45), .9))
    if name == "stun":
        return mix((0, unit(spark(.4, 20)), .8), (0, unit(I.clank(520)), .35), (.02, sweep(.4, (0, 900), (.3, 300), (1, 90), bright=3000, env=fade(.4, 6)), .5))
    if name == "scrap":
        return unit(scatter(7, .3, lambda: metal(r.uniform(1100, 3300), 2.2, .5), 1.2))
    raise KeyError(name)


WHO = {"chess": chess, "iron": iron, "eldritch": eldritch, "dragon": dragon, "aether": aether}
#        versions, loudness in dB
WHAT = {"select": (2, -25), "go": (2, -30), "step": (3, -22), "swing": (3, -23), "shot": (3, -17), "hurt": (3, -18), "death": (2, -16.5), "appear": (2, -19)}
SKILLS = {"triage": -19, "railgun": -14.5, "stim": -18, "fortify": -17, "research": -20, "synthesize": -20, "spawn_helling": -18.5, "spawn_husk": -18, "spore_burst": -17,
          "devour": -17, "join": -18, "blessing": -19, "flame_line": -16.5, "claw_sweep": -17, "roar": -15, "fire_breath": -15, "dragon_fist": -16, "salvage": -19, "missiles": -18.5,
          "rocket_dash": -17, "magnet": -18, "assemble": -15.5, "reconnect": -18, "warp": -21, "stun": -20, "scrap": -24}


def loudness(y):
    """The loudest tenth of a second, as the ear weighs it."""
    w = band(y, 90) + .7 * band(y, 1800, 9000)
    k = int(.1 * SR)
    p = np.convolve(np.pad(w ** 2, (0, k)), np.ones(k) / k, "valid")
    return 10 * np.log10(p.max() + 1e-12)


def save(name, y, db):
    room = I.hall(.7, .8).mean(1)
    room /= np.sqrt((room ** 2).sum())
    wet = fftconvolve(np.pad(y, (0, int(.45 * SR))), room)[:len(y) + int(.45 * SR)]
    y = band(np.pad(y, (0, len(wet) - len(y))) + .16 * wet, 38)
    y *= 10 ** ((db - loudness(y)) / 20)
    over = np.abs(y) > .6
    y[over] = np.sign(y[over]) * (.6 + .34 * np.tanh((np.abs(y[over]) - .6) / .34))
    end = np.nonzero(np.abs(y) > .0022)[0][-1] + 1  # the rest is silence
    y = y[:end]
    k = min(len(y), int(.03 * SR))
    y[-k:] *= np.linspace(1, 0, k)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def make(job):
    who, what, i = job
    I.rng = np.random.default_rng(sum(ord(c) * (j + 3) for j, c in enumerate(who + what)) * 10 + i)
    if who == "skill":
        save(f"skill_{what}", skill(what), SKILLS[what])
    else:
        save(f"{who}_{what}{i + 1}", WHO[who](what), WHAT[what][1])


JOBS = [(w, a, i) for w in WHO for a in WHAT for i in range(WHAT[a][0]) if (w, a) != ("chess", "shot")] + [("skill", s, 0) for s in SKILLS]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = [j for j in JOBS if len(sys.argv) == 1 or any(a in f"{j[0]}_{j[1]}" for a in sys.argv[1:])]
    with ProcessPoolExecutor(min(12, len(jobs))) as p:
        list(p.map(make, jobs))
    print(len(jobs), "sounds of pieces")
