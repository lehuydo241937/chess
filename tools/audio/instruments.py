"""Instruments made of numbers: struck things, plucked and bowed strings, brass, voices, drums,
and the hall they stand in. Everything is stereo, an array of shape (samples, 2)."""
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
SIZE = 4096
rng = np.random.default_rng(7)


def hz(note):
    """'D4', 'Bb3', 'C#5' -> frequency"""
    step = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[note[0]]
    step += note.count("#") - note[1:].count("b")
    return 440.0 * 2 ** ((step + 12 * (int(note[-1]) + 1) - 69) / 12)


def time(sec):
    return np.arange(int(SR * sec)) / SR


def pan(y, where):
    """where: -1 left, 1 right"""
    a = (where + 1) * np.pi / 4
    return np.stack([y * np.cos(a), y * np.sin(a)], 1) * 1.2


def band(y, lo=None, hi=None, order=2):
    if lo:
        y = sosfilt(butter(order, lo, "high", fs=SR, output="sos"), y, axis=0)
    if hi:
        y = sosfilt(butter(order, hi, "low", fs=SR, output="sos"), y, axis=0)
    return y


# --- Things that are struck ------------------------------------------------

def struck(modes, contact, sec, soft=0.0, crisp=0.0):
    """modes: (frequency, loudness, how fast it dies). contact: milliseconds the two touch;
    the shorter, the harder and brighter."""
    x = time(sec)
    y = sum(a * np.exp(-d * x) * np.sin(2 * np.pi * f * x) for f, a, d in modes)
    n = max(3, int(contact * SR / 1000))
    push = np.hanning(n + 2)[1:-1]
    y = np.convolve(y, push / push.sum())[:len(x)]
    if crisp:  # two hard surfaces for a moment
        y += crisp * band(rng.standard_normal(len(x)), 1800, 9000) * np.exp(-x * 900)
    if soft:  # the brush of cloth
        y += soft * band(rng.standard_normal(len(x)), 150, 1100) * np.minimum(x / .004, 1) * np.exp(-x * 45)
    return y


def drum(f, sec=1.6, slap=.5, deep=1.0, tight=3.2):
    """A skin over a kettle. The pitch falls a little after the blow."""
    x = time(sec)
    y = np.zeros(len(x))
    for ratio, a, d in ((1, 1, 1), (1.59, .7, 1.7), (2.14, .5, 2.3), (2.30, .35, 2.6), (2.65, .3, 3.0), (3.16, .22, 3.8), (3.6, .15, 4.5)):
        bend = f * ratio * (1 + .16 * np.exp(-x * 26))
        y += a * (deep if ratio == 1 else 1) * np.exp(-x * tight * d) * np.sin(2 * np.pi * np.cumsum(bend) / SR + rng.uniform(0, 1))
    y += slap * band(rng.standard_normal(len(x)), 250, 3200) * np.exp(-x * 55) * 1.4
    y += slap * .35 * band(rng.standard_normal(len(x)), 90, 700) * np.exp(-x * 16)
    return y * np.minimum(x / .0015, 1)


def snare(sec=.35):
    x = time(sec)
    y = .6 * np.exp(-x * 30) * (np.sin(2 * np.pi * 186 * x) + .6 * np.sin(2 * np.pi * 331 * x))
    return y + band(rng.standard_normal(len(x)), 900, 8500) * np.exp(-x * 19) * .55


def anvil(f=1180, sec=1.6):
    modes = [(f * r * rng.uniform(.998, 1.002), a, d) for r, a, d in
             ((1, .7, 5), (1.004, .5, 5.5), (1.83, .8, 6), (2.71, .7, 8), (3.42, .45, 10), (4.57, .35, 14), (5.9, .2, 20))]
    return struck(modes, .25, sec) + .4 * struck([(310, .5, 40), (480, .4, 50)], 1, sec)


# --- Strings that are plucked ----------------------------------------------

def pluck(f, sec=3.0, bright=.55, ring=.996, at=.18):
    """A string between two bridges (Karplus-Strong). at: where along the string it is plucked."""
    n = int(SR * sec)
    whole = SR / f - 1.0  # the smoothing below delays by one sample
    d = int(whole)
    part = whole - d
    push = np.zeros(n)
    k = int(SR / f)
    burst = band(rng.uniform(-1, 1, k * 2), None, 900 + 9000 * bright)[k:]
    push[:k] = burst * np.hanning(k) ** .3
    comb = max(1, int(at * SR / f))
    push[comb:] -= .9 * push[:-comb]
    keep = ring ** (220 / max(f, 60)) if f < 220 else ring
    s = .25 * (1 - bright) + .04
    taps = np.convolve([s, 1 - 2 * s, s], [1 - part, part]) * keep
    a = np.zeros(d + len(taps))
    a[0] = 1
    a[d:] -= taps
    y = lfilter([1], a, push)
    y -= y.mean()
    return y * np.minimum(1, (n - np.arange(n)) / (.05 * SR))


# --- Instruments that hold a note ------------------------------------------

def cycle(f, loud, top=11000):
    """One turn of a wave. loud(frequency, number) says how strong each overtone is."""
    n = np.arange(SIZE) / SIZE
    y = np.zeros(SIZE)
    for k in range(1, int(min(top / f, 90)) + 1):
        y += loud(k * f, k) * np.sin(2 * np.pi * k * n + rng.uniform(0, 2 * np.pi))
    return np.append(y, y[0]) / (np.sqrt(np.mean(y ** 2)) + 1e-9)


def turn(wave, f):
    """Runs through the wave as often as f (an array) says."""
    p = (np.cumsum(f) / SR + rng.uniform()) % 1 * SIZE
    i = p.astype(int)
    return wave[i] + (wave[i + 1] - wave[i]) * (p - i)


def drift(n, speed, depth):
    """A slow, aimless movement around 0."""
    k = max(4, int(n / SR * speed) + 3)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.standard_normal(k)) * depth


def hump(f, middle, wide):
    return np.exp(-(np.log2(f / middle) / wide) ** 2)


def swell(n, rise, fall, hold=1.0, shape=1.5):
    """Up, along and down. hold: how loud it still is when it ends."""
    x = np.arange(n) / SR
    end = n / SR
    up = np.clip(x / rise, 0, 1)
    down = np.clip((end - x) / fall, 0, 1)
    return (np.sin(up * np.pi / 2) ** shape) * (np.sin(down * np.pi / 2) ** 1.5) * np.interp(x, [0, rise, end], [1, 1, hold])


def section(f, sec, loud, players, rise, fall, where, spread=.5, vibrato=12, detune=5, soft=None, scoop=0, hold=1.0):
    """Several players on one note, each a little different. soft: the overtones of a quiet note."""
    n = int(SR * (sec + fall))
    x = np.arange(n) / SR
    out = np.zeros((n, 2))
    off = rng.normal(0, detune, players)
    off -= off.mean()  # each of them is a little off, all together are not
    for p in range(players):
        late = int(rng.uniform(0, .035) * SR)
        cents = off[p] + drift(n, 3, 3) - scoop * np.exp(-x / .035)
        cents = cents + vibrato * np.clip((x - .25) / .5, 0, 1) * np.sin(2 * np.pi * (rng.uniform(4.9, 6.1) * x + drift(n, 2, .05)) + rng.uniform(0, 6))
        way = f * 2 ** (cents / 1200)
        env = swell(n, rise * rng.uniform(.85, 1.2), fall, hold) * (1 + drift(n, 4, .06))
        y = turn(cycle(f, loud), way)
        if soft is not None:
            y = y * env ** 1.6 + turn(cycle(f, soft), way) * (1 - env ** 1.6) * .8
        y = np.roll(y * env, late)
        y[:late] = 0
        out += pan(y, where + spread * (rng.uniform(-1, 1) if players > 1 else 0))
    return out / np.sqrt(players)


def body(f):
    """What the wood of a violin or cello does to a string."""
    return .35 + hump(f, 280, .5) + .8 * hump(f, 480, .4) + .6 * hump(f, 1000, .6) + .7 * hump(f, 2600, .6)


def bowed(f, sec, where=0.0, players=9, rise=.22, fall=.4, dark=1.0, **k):
    return section(f, sec, lambda h, n: body(h) / n ** (1.05 * dark) / (1 + (h / 5200) ** 3), players, rise, fall, where, **k)


def spiccato(f, where=0.0, sec=.16, players=7):
    """A short, hard stroke of the bow."""
    y = section(f, sec, lambda h, n: body(h) / n ** .85 / (1 + (h / 6000) ** 3), players, .012, .10, where, .35, 0, 6, hold=.35)
    n = int(.03 * SR)
    y[:n] += pan(band(rng.standard_normal(n), 700, 5000) * np.exp(-time(.03)[:n] * 120), where) * .5
    return y


def horn(f, sec, where=0.0, players=4, rise=.07, fall=.28, bright=1.0, **k):
    def full(h, n):
        return (.5 + hump(h, 480, .8) + .75 * bright * hump(h, 1300, .7)) / n ** .55 / (1 + (h / (2300 * bright)) ** 3)

    def quiet(h, n):
        return (.5 + hump(h, 400, .8)) / n ** 1.5 / (1 + (h / 1100) ** 3)
    return section(f, sec, full, players, rise, fall, where, .3, 5, 5, quiet, 45, **k)


VOWELS = {"ah": ((720, 1.0, .22), (1150, .7, .2), (2700, .32, .16), (3400, .2, .16)),
          "oh": ((450, 1.0, .25), (820, .65, .22), (2600, .16, .16), (3300, .1, .16)),
          "oo": ((330, 1.0, .3), (700, .3, .25), (2500, .07, .16))}


def choir(f, sec, vowel="ah", where=0.0, players=12, rise=.5, fall=.7, **k):
    form = VOWELS[vowel]
    y = section(f, sec, lambda h, n: (.03 + sum(a * hump(h, m, w) for m, a, w in form)) / n ** .75, players, rise, fall, where, .8, 18, 8, **k)
    breath = band(rng.standard_normal((len(y), 2)), 1500, 6000) * swell(len(y), rise, fall)[:, None]
    return y + breath * .02


# --- The hall --------------------------------------------------------------

def hall(sec=2.3, size=1.0):
    """What a clap in it would sound like. High tones die sooner than low ones."""
    n = int(SR * sec * 1.3)
    x = np.arange(n) / SR
    out = np.zeros((n, 2))
    for lo, hi, part in ((None, 200, .95), (200, 500, 1.05), (500, 1200, 1.0), (1200, 2800, .8), (2800, 6000, .55), (6000, 12000, .32)):
        out += band(rng.standard_normal((n, 2)), lo, hi) * np.exp(-6.9 * x / (sec * part))[:, None]
    out *= np.clip(x / (.018 * size), 0, 1)[:, None] ** 2
    for i in range(9):  # the walls nearby
        out[int(rng.uniform(.009, .07) * size * SR), i % 2] += rng.uniform(.4, 1) * 6
    return out / np.sqrt((out ** 2).sum(0).mean())


def in_hall(dry, clap, wet):
    far = np.stack([fftconvolve(dry[:, c], clap[:, c]) for c in (0, 1)], 1)
    far[:len(dry)] = dry + wet * far[:len(dry)]
    far[len(dry):] *= wet
    return far


# --- Putting it together ---------------------------------------------------

class Track:
    """Notes at their times, all with the same loudness."""

    def __init__(self, sec):
        self.y = np.zeros((int(SR * (sec + 6)), 2))

    def add(self, at, y, gain=1.0):
        if y.ndim == 1:
            y = pan(y, 0)
        i = max(0, int(at * SR))
        y = y[:len(self.y) - i]
        self.y[i:i + len(y)] += y * gain
        return self

    def level(self, db):
        """Loudness of the parts that are not silent."""
        blocks = self.y[:len(self.y) // 4410 * 4410].reshape(-1, 4410, 2)
        p = (blocks ** 2).mean((1, 2))
        loud = np.sqrt(p[p > p.max() * .01].mean())
        self.y *= 10 ** (db / 20) / (loud + 1e-12)
        return self


def master(y, db=-17.0):
    """As loud as music in a game usually is, without a peak that breaks."""
    y = band(y, 32)
    y = y + .5 * band(y, 2400, order=1)  # some air
    y = y * 10 ** (db / 20) / np.sqrt((y ** 2).mean())
    top = .5
    over = np.abs(y) > top
    y[over] = np.sign(y[over]) * (top + (.92 - top) * np.tanh((np.abs(y[over]) - top) / (.92 - top)))
    return y
