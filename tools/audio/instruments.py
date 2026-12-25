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


_kept = {}


def one_of(f, loud, name, players=4):
    """A few waves for each note are enough for many players, and quicker."""
    if name is None:
        return cycle(f, loud)
    kept = _kept.setdefault((name, round(f, 2)), [])
    if len(kept) < players:
        kept.append(cycle(f, loud))
        return kept[-1]
    return kept[rng.integers(players)]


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


def section(f, sec, loud, players, rise, fall, where, spread=.5, vibrato=12, detune=5, soft=None, scoop=0, hold=1.0, name=None):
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
        y = turn(one_of(f, loud, name), way)
        if soft is not None:
            y = y * env ** 1.6 + turn(one_of(f, soft, name and name + " soft"), way) * (1 - env ** 1.6) * .8
        y = np.roll(y * env, late)
        y[:late] = 0
        out += pan(y, where + spread * (rng.uniform(-1, 1) if players > 1 else 0))
    return out / np.sqrt(players)


def body(f):
    """What the wood of a violin or cello does to a string."""
    return .35 + hump(f, 280, .5) + .8 * hump(f, 480, .4) + .6 * hump(f, 1000, .6) + .7 * hump(f, 2600, .6)


def bowed(f, sec, where=0.0, players=9, rise=.22, fall=.4, dark=1.0, **k):
    return section(f, sec, lambda h, n: body(h) / n ** (1.05 * dark) / (1 + (h / 5200) ** 3), players, rise, fall, where, name=f"bowed {dark}", **k)


def spiccato(f, where=0.0, sec=.16, players=7):
    """A short, hard stroke of the bow."""
    y = section(f, sec, lambda h, n: body(h) / n ** .85 / (1 + (h / 6000) ** 3), players, .012, .10, where, .35, 0, 6, hold=.35, name="spiccato")
    n = int(.03 * SR)
    y[:n] += pan(band(rng.standard_normal(n), 700, 5000) * np.exp(-time(.03)[:n] * 120), where) * .5
    return y


def horn(f, sec, where=0.0, players=4, rise=.07, fall=.28, bright=1.0, **k):
    def full(h, n):
        return (.5 + hump(h, 480, .8) + .75 * bright * hump(h, 1300, .7)) / n ** .55 / (1 + (h / (2300 * bright)) ** 3)

    def quiet(h, n):
        return (.5 + hump(h, 400, .8)) / n ** 1.5 / (1 + (h / 1100) ** 3)
    return section(f, sec, full, players, rise, fall, where, .3, 5, 5, quiet, 45, name=f"horn {bright}", **k)


VOWELS = {"ah": ((720, 1.0, .22), (1150, .7, .2), (2700, .32, .16), (3400, .2, .16)),
          "oh": ((450, 1.0, .25), (820, .65, .22), (2600, .16, .16), (3300, .1, .16)),
          "oo": ((330, 1.0, .3), (700, .3, .25), (2500, .07, .16))}


def choir(f, sec, vowel="ah", where=0.0, players=12, rise=.5, fall=.7, **k):
    form = VOWELS[vowel]
    y = section(f, sec, lambda h, n: (.03 + sum(a * hump(h, m, w) for m, a, w in form)) / n ** .75, players, rise, fall, where, .8, 18, 8, name="choir " + vowel, **k)
    breath = band(rng.standard_normal((len(y), 2)), 1500, 6000) * swell(len(y), rise, fall)[:, None]
    return y + breath * .02


def solo(notes, beat, loud, overtones=26, glide=.07, vibrato=16, speed=5.4, octave=1.0, dip=.45, breath=0.0, grace=0.0, fall=.3):
    """One player with the whole melody in one breath, from note to note without a gap.
    notes: (name or None for a rest, beats). loud(frequency, number) as in cycle()."""
    n = int(SR * (sum(b for _, b in notes) * beat + fall + .2))
    pitch, env, at = np.zeros(n), np.zeros(n), 0.0
    last = next(hz(m) for m, _ in notes if m)
    wobble = np.zeros(n)
    for name, beats in notes:
        i, j = int(at * SR), int((at + beats * beat) * SR)
        x = np.arange(j - i) / SR
        if name:
            last = hz(name)
            env[i:j] = (1 - dip * np.exp(-x / .05)) * np.interp(x, [0, beats * beat * .4, beats * beat], [.85, 1, .8])
            wobble[i:j] = np.clip((x - .18) / .4, 0, 1)
        pitch[i:j] = 1200 * np.log2(last / 55.0)
        if name and grace and beats >= 1 and rng.random() < .6:
            pitch[i:i + int(grace * SR)] += 200
        at += beats * beat
    pitch[int(at * SR):] = pitch[int(at * SR) - 1]
    k = max(3, int(glide * SR))
    pitch = np.convolve(np.pad(pitch, k, "edge"), np.hanning(k) / np.hanning(k).sum(), "same")[k:-k]
    m = int(.09 * SR)
    env = np.convolve(np.pad(env, m), np.hanning(m) / np.hanning(m).sum(), "same")[m:-m]
    x = np.arange(n) / SR
    shake = np.sin(2 * np.pi * np.cumsum(speed * (1 + drift(n, 2, .06))) / SR)
    f = 55.0 * octave * 2 ** ((pitch + vibrato * wobble * shake + drift(n, 3, 2.5)) / 1200)
    p = 2 * np.pi * np.cumsum(f) / SR
    y = sum(loud(f * h, h) * (f * h < 14000) * np.sin(h * p) for h in range(1, overtones + 1))
    y = y * env * (1 + .10 * wobble * shake)
    if breath:
        air = band(rng.standard_normal(n), 900, 7000)
        y += breath * air * env * (.5 + 1.2 * np.clip(np.gradient(env) * SR / 12, 0, 1))
    return y


def voice_of(vowel):
    return lambda h, n: (.03 + sum(a * hump(h, m, w) for m, a, w in VOWELS[vowel])) / n ** .75


# --- Eldritch ---------------------------------------------------------------

def glass(f, sec, rise=.35, fall=.8):
    """A wet finger on the rim of a glass."""
    n = int(SR * (sec + fall))
    x = np.arange(n) / SR
    y = sum(a * (np.sin(2 * np.pi * (f * q - b) * x) + np.sin(2 * np.pi * (f * q + b) * x)) for q, a, b in ((1, 1, .7), (2.004, .22, 1.3), (3.02, .10, 2.1), (4.8, .04, 2.6)))
    return y * swell(n, rise, fall)


def growl(f, sec, where=0.0, rise=.7, fall=.9):
    y = section(f, sec, voice_of("oh"), 5, rise, fall, where, .5, 6, 9, name="growl")
    rough = 1 + .55 * np.sin(2 * np.pi * np.cumsum(25 + drift(len(y), 2, 2.5)) / SR)
    return y * rough[:, None]


def whisper(sec):
    """Somebody says something, nobody can say what."""
    n = int(SR * sec)
    y, at = np.zeros(n), 0
    while at < n - SR // 5:
        k = int(rng.uniform(.07, .2) * SR)
        air = rng.standard_normal(k)
        if rng.random() < .35:
            s = band(air, 4200, 8500) * .8
        else:
            a, b = rng.uniform(450, 900), rng.uniform(1100, 2400)
            s = band(air, a * .8, a * 1.25) * 1.5 + band(air, b * .85, b * 1.18) * 1.2
        y[at:at + k] += s * np.hanning(k) * rng.uniform(.5, 1)
        at += int(k * rng.uniform(.55, 1.1)) + (int(rng.uniform(.1, .5) * SR) if rng.random() < .18 else 0)
    return y


def drip(f=520):
    x = time(.22)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * (1 - np.exp(-x * 28)))) / SR) * np.exp(-x * 24) * np.minimum(x / .003, 1)


def chitin():
    f = rng.uniform(2300, 5200)
    return struck([(f, 1, 260), (f * 1.62, .6, 330), (f * 2.3, .3, 420), (620, .4, 170)], .2, .06, crisp=1.0)


# --- Dragon -----------------------------------------------------------------

def bend(y, cents):
    """Pulls at the string after it was plucked."""
    way = np.cumsum(2 ** (cents / 1200))
    return np.interp(way - way[0], np.arange(len(y)), y, right=0)


def zheng(f, sec=2.6, bright=.85, ornament=None):
    y = pluck(f, sec, bright, .9972, .09)
    x = np.arange(len(y)) / SR
    how = ornament if ornament is not None else rng.random()
    if how < .18:
        cents = -190 * np.exp(-np.clip(x - .02, 0, None) / .05)
    elif how < .5:
        cents = 26 * np.clip((x - .15) / .3, 0, 1) * np.sin(2 * np.pi * 5.6 * x)
    else:
        return y
    return bend(y, cents)


def pipa(f):
    y = pluck(f, .5, 1.0, .985, .06)
    snap = band(rng.standard_normal(len(y)), 1800, 7000) * np.exp(-np.arange(len(y)) / SR * 260) * .35 * np.abs(y).max()
    return y + snap


def flute(h, n):
    return (0, 1.0, .5, .26, .10, .06, .03)[n] if n < 7 else 0.0


def taiko(f=56, sec=1.7, hard=1.0):
    return drum(f, sec, .55 * hard, 1.25, 3.0) + .5 * drum(f * 1.9, sec, .3 * hard, .8, 7)


def rim():
    return struck([(910, 1, 90), (1480, .8, 120), (2350, .5, 170), (380, .5, 70)], .3, .16, crisp=.8)


def gong(f=88, sec=6.0):
    x = time(sec)
    y = np.zeros(len(x))
    for i in range(34):
        q = 1 + 13 * (i / 34) ** 1.6 * rng.uniform(.94, 1.06)
        y += np.sin(2 * np.pi * f * q * x + rng.uniform(0, 6)) * np.exp(-x * (.55 + .13 * q)) * (1 - np.exp(-x * (60 / q ** 1.3))) / (1 + .22 * q)
    return y


def temple_bell(f=294, sec=5.0):
    return struck([(f * q, a, d) for q, a, d in ((.5, .6, .8), (1, 1, 1.1), (1.19, .5, 1.6), (1.5, .4, 2), (2.0, .55, 2.3), (2.72, .3, 3.4), (3.76, .18, 5), (5.1, .1, 8))], .7, sec)


# --- Aether -----------------------------------------------------------------

def low_pass(cut, steep=4):
    return lambda h, n: 1 / n / (1 + (h / cut) ** steep)


def odd(h, n):
    """Hollow, like a clarinet or a cheap toy."""
    return (n % 2 + .12) / n ** .95 / (1 + (h / 3200) ** 4)


def blip(f, bright=1.0, sec=.32):
    x = time(sec)
    way = np.full(len(x), f)
    y = turn(one_of(f, low_pass(4200), "saw"), way) * np.exp(-x * 26) * bright + turn(one_of(f, low_pass(700), "dull"), way) * np.exp(-x * 11)
    return y * np.minimum(x / .002, 1)


def pad(f, sec, where=0.0, bright=.5, rise=.8, fall=1.0):
    y = section(f, sec, low_pass(620, 2), 6, rise, fall, where, .7, 4, 9, name="pad")
    if bright > 0:
        y += bright * section(f, sec, low_pass(2600, 3), 4, rise * 1.5, fall, where, .9, 4, 12, name="pad high")
    return y


def buzz(f, sec=.17):
    """A short note of a bass machine."""
    x = time(sec)
    way = np.full(len(x), f)
    return (turn(one_of(f, low_pass(1700), "buzz"), way) * np.exp(-x * 14) + .8 * turn(one_of(f, low_pass(260), "deep"), way)) * np.minimum(x / .003, 1) * np.clip((sec - x) / .03, 0, 1)


def fm(f, sec=2.6, ratio=3.5, index=2.4):
    x = time(sec)
    return np.sin(2 * np.pi * f * x + index * np.exp(-x * 5) * np.sin(2 * np.pi * f * ratio * x)) * np.exp(-x * 2.1) * np.minimum(x / .002, 1)


def kick():
    x = time(.45)
    return np.sin(2 * np.pi * np.cumsum(50 + 130 * np.exp(-x * 34)) / SR) * np.exp(-x * 8) + .25 * band(rng.standard_normal(len(x)), 1200, 6000) * np.exp(-x * 260)


def clank(f=430):
    return struck([(f * q * rng.uniform(.99, 1.01), a, d) for q, a, d in ((1, .7, 16), (2.61, 1, 20), (5.02, .7, 28), (8.1, .4, 38))], .25, .5, crisp=.7)


def hiss(sec=.16):
    x = time(sec)
    return band(rng.standard_normal(len(x)), 4500, 13000) * np.exp(-x * 9 / sec * .5) * np.minimum(x / .004, 1)


def servo(up=True):
    x = time(.26)
    f = 380 + 520 * (x / .26 if up else 1 - x / .26)
    return turn(one_of(600, odd, "servo"), f) * swell(len(x), .03, .05) * (1 + .4 * np.sin(2 * np.pi * 62 * x))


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
    n = len(y)
    y = band(np.concatenate([y[-SR:], y]), 32)[-n:]  # it is a loop: what comes before is its end
    y = y + .5 * band(y, 2400, order=1)  # some air
    y = y * 10 ** (db / 20) / np.sqrt((y ** 2).mean())
    top = .5
    over = np.abs(y) > top
    y[over] = np.sign(y[over]) * (top + (.92 - top) * np.tanh((np.abs(y[over]) - top) / (.92 - top)))
    return y
