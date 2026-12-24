"""Synthesises every sound in the game. python tools/audio/make_audio.py"""
import os
import wave

import numpy as np

SR = 32000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scr", "audio")
rng = np.random.default_rng(4)


def t(sec):
    return np.arange(int(SR * sec)) / SR


def env(n, a=.005, d=6.0):
    x = np.arange(n) / SR
    return np.minimum(x / a, 1) * np.exp(-x * d)


def tone(f, sec, d=6.0, harm=(1, .4, .2), a=.005):
    x = t(sec)
    f = f(x) if callable(f) else np.full_like(x, f)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(h * np.sin(ph * (i + 1)) for i, h in enumerate(harm)) * env(len(x), a, d)


def noise(sec, d=10.0, lo=0.0, hi=1.0, a=.002):
    n = int(SR * sec)
    sp = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR) / (SR / 2)
    sp[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(sp, n)
    return y / (np.abs(y).max() + 1e-9) * env(n, a, d)


def mix(*parts):
    """parts: (delay seconds, signal, gain)"""
    n = max(int(d * SR) + len(s) for d, s, _ in parts)
    y = np.zeros(n)
    for d, s, g in parts:
        i = int(d * SR)
        y[i:i + len(s)] += s * g
    return y


def save(name, y, peak=.7):
    y = y / (np.abs(y).max() + 1e-9) * peak
    k = min(len(y), int(.01 * SR))
    if name != "music":
        y[-k:] *= np.linspace(1, 0, k)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def chord(fs, sec, d, gap=.05, **k):
    return mix(*[(i * gap, tone(f, sec, d, **k), 1) for i, f in enumerate(fs)])


os.makedirs(OUT, exist_ok=True)
save("click", mix((0, tone(1300, .05, 70), .6), (0, noise(.03, 120, .3, .9), .4)), .35)
save("move", mix((0, noise(.12, 38, .01, .12), 1), (.02, tone(150, .14, 30), .8)), .6)
save("card", noise(.22, 16, .15, .6, .03), .4)
save("draw", noise(.12, 26, .25, .8, .02), .28)
save("hit", mix((0, noise(.2, 26, .02, .35), 1), (0, tone(lambda x: 210 * np.exp(-x * 14) + 60, .25, 16), 1.1)), .75)
save("shoot", mix((0, noise(.25, 20, .1, .8), .8), (0, tone(lambda x: 900 * np.exp(-x * 16) + 120, .22, 16), .8)), .55)
save("beam", mix((0, tone(lambda x: 1500 * np.exp(-x * 5) + 200, .5, 6, (1, .7, .5, .4)), 1), (0, noise(.5, 7, .2, .9), .5)), .55)
save("block", mix((0, tone(1250, .4, 13, (1, 0, .6, 0, .4)), .7), (0, tone(1870, .3, 16, (1, 0, .5)), .4), (0, noise(.05, 60, .3, .9), .6)), .5)
save("death", mix((0, tone(lambda x: 300 * np.exp(-x * 4) + 45, .7, 6, (1, .6, .4)), 1), (.03, noise(.6, 8, .0, .18), .9)), .7)
save("heal", chord((523, 659, 784, 1047), .5, 6, .06), .45)
save("shield", chord((392, 587, 880), .5, 7, .04, harm=(1, 0, .4)), .45)
save("buff", chord((440, 554, 740), .4, 8, .05), .45)
save("spawn", mix((0, noise(.35, 9, .01, .15, .08), 1), (.05, tone(lambda x: 120 + 260 * x, .35, 7), .8)), .5)
save("transform", mix((0, chord((262, 392, 523, 659, 784, 1047), .9, 3.4, .07), 1), (0, noise(.9, 4, .2, .8, .3), .35)), .65)
save("trap", mix((0, noise(.06, 60, .2, 1), 1), (.05, tone(170, .3, 14, (1, .8, .6, .5)), .9), (.05, noise(.2, 22, .1, .6), .6)), .7)
save("infect", mix(*[(i * .07, tone(lambda x, f=f: f * (1 + .25 * np.sin(x * 60)), .18, 16), 1) for i, f in enumerate((180, 240, 200, 300))]), .5)
save("land", mix((0, noise(1.2, 3, 0, .09, .25), 1.3), (0, chord((98, 147, 196, 294), 1.4, 2, .14), .8)), .7)
save("turn", mix((0, tone(392, .5, 7), .7), (.12, tone(587, .6, 6), .8)), .4)
save("tier", chord((330, 415, 494, 659), .7, 4, .09), .55)
save("roar", mix((0, tone(lambda x: 95 + 45 * np.sin(x * 9) - 25 * x, 1.1, 2.2, (1, .8, .7, .6, .5, .4), .08), 1), (0, noise(1.1, 2.6, .01, .2, .08), .9)), .75)
save("mech", mix(*[(i * .16, tone(80 + i * 22, .3, 12, (1, .8, .7, .5)), 1) for i in range(5)], (.8, chord((196, 294, 392), .8, 3, .02), 1)), .7)
save("warn", mix((0, tone(330, .22, 9, (1, .5, .4)), 1), (.2, tone(247, .4, 6, (1, .5, .4)), 1)), .5)
save("win", mix((0, chord((392, 494, 587, 784), 1.6, 1.8, .16), 1), (.7, chord((523, 659, 784, 1047), 1.8, 1.6, .02), 1)), .65)
save("lose", chord((330, 311, 262, 196), 1.6, 1.7, .3), .6)

# Music: slow plucked line over a drone in D dorian, loops cleanly after 16 bars.
beat = 60 / 72
bars = 16
total = int(SR * beat * 4 * bars)
y = np.zeros(total + SR * 6)


def put(sig, at, g):
    i = int(at * SR)
    y[i:i + len(sig)] += sig[:len(y) - i] * g


D = 146.83
sc = [0, 2, 3, 5, 7, 9, 10, 12, 14, 15, 17, 19]
roots = [0, 0, -2, -2, -4 + 0, -4, -5, -5] * 2
line = [7, None, 4, 5, None, 3, 2, None, 0, None, 2, 4, None, 5, 4, None,
        9, None, 7, 8, None, 7, 5, None, 4, None, 5, 4, 2, None, 1, None]
for b in range(bars):
    at = b * 4 * beat
    f = D / 2 * 2 ** (roots[b] / 12)
    for m, g in ((1, .20), (1.5, .11), (2, .08)):
        x = t(4 * beat + 1.2)
        e = np.minimum(x / 1.0, 1) * np.minimum((x[-1] - x) / 1.2, 1)
        put(np.sin(2 * np.pi * f * m * x + .6 * np.sin(2 * np.pi * .3 * x)) * e, at, g)
    put(tone(lambda x: 85 * np.exp(-x * 9) + 42, .6, 7, (1, .3)), at, .30)
    put(tone(lambda x: 85 * np.exp(-x * 9) + 42, .5, 9, (1, .3)), at + 2.5 * beat, .16)
    for i in range(4):
        n = line[(b * 4 + i) % len(line)]
        if n is not None:
            put(tone(D * 2 ** (sc[n] / 12), 2.2, 2.1, (1, .5, .28, .12, .06), .004), at + i * beat, .15)
            if b % 4 == 3 and i % 2 == 0:
                put(tone(D * 2 * 2 ** (sc[n] / 12), 1.6, 3, (1, .3)), at + (i + .5) * beat, .05)
y[:len(y) - total] += y[total:]
save("music", y[:total], .55)
print(len(os.listdir(OUT)), "files")
# Last, so that the noise in all other sounds stays the same.
save("tick", mix((0, tone(2100, .05, 80, (1, .3, .5)), .8), (0, noise(.02, 160, .3, .9), .5), (.012, tone(900, .06, 60), .4)), .32)
