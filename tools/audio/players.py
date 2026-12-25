"""The players: what every sound of the pieces and of the match is made with.

Only recordings of instruments (recordings/, see its README) are used: cut, damped with the hand,
played faster or slower, and put into small rhythms. Nothing is computed and no echo is added.
Each side is a small group of players: plain chess pieces are woodblocks and a wooden box, Iron has
anvils, brake drums, a rope snare and a slapstick, the Pact scrapes and rattles, dragons bring the
gongs, cymbals and drums of an opera, Aether is wound up."""
import os
import sys
import wave
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.environ.get("RECORDINGS", os.path.join(HERE, "recordings"))
OUT = os.environ.get("OUT", os.path.join(HERE, "..", "..", "scr", "audio", "action"))
SR = 44100
rng = np.random.default_rng(1)
_kept = {}


def seed(name, i):
    """The same sound comes out every time, whichever others are made with it."""
    global rng
    rng = np.random.default_rng(sum(ord(c) * (j + 3) for j, c in enumerate(name)) * 10 + i)


def rec(name):
    if name not in _kept:
        with wave.open(os.path.join(IN, name + ".wav")) as w:
            _kept[name] = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
    return _kept[name]


def hit(name, hold=.09, speed=1.0, to=None, start=0.0, fall=None, rise=0.0):
    """One stroke. After `hold` seconds a hand lies on the instrument. speed: 1 as recorded, slower is
    lower. to: the speed at the end. start: from where in the recording."""
    y = rec(name)[int(start * SR):]
    fall = fall or max(.012, hold * .22)
    n = int((hold + 6 * fall) * SR)
    speed *= rng.uniform(.985, 1.015)
    way = np.cumsum(np.geomspace(speed, speed if to is None else to, n)) - speed
    way = way[way < len(y) - 2]
    y = map_coordinates(y, [way], order=3, mode="constant")
    t = np.arange(len(y)) / SR
    env = np.where(t < hold, 1, np.exp(-(t - hold) / fall))
    if rise or start:
        env = env * np.minimum(t / max(rise, .003), 1)
    y = y * env
    return y / (np.abs(y).max() + 1e-9)


def play(*notes):
    """(when, stroke, how loud). Nobody plays exactly on time or equally loud."""
    notes = [(max(0, t + (rng.uniform(-.004, .004) if t else 0)), y, g * rng.uniform(.88, 1.1)) for t, y, g in notes]
    out = np.zeros(max(int(t * SR) + len(y) for t, y, _ in notes) + 1)
    for t, y, g in notes:
        i = int(t * SR)
        out[i:i + len(y)] += g * y
    return out


def drop(names, at=0.0, gap=.13, ratio=.72, count=7, loud=.8, less=.76, hold=.05, speed=1.0):
    """Something falls and bounces until it lies still."""
    notes = []
    for i in range(count):
        notes.append((at, hit(names[i % len(names)], hold, speed * rng.uniform(.93, 1.08)), loud * less ** i))
        at += gap * ratio ** i * rng.uniform(.93, 1.07)
    return notes


def run(names, times, louds, hold=.05, speed=1.0):
    return [(t, hit(names[i % len(names)], hold, speed), g) for i, (t, g) in enumerate(zip(times, louds))]


def pick(i, *names):
    return names[i % len(names)]


WOOD = ["wood_click_f_rr1", "wood_click_f_rr2", "wood_click3_vl2", "wood_click_ff"]
SOFT = ["wood_click_pp_rr1", "wood_click_mp", "wood_click_pp_rr3"]
CLAVE = ["Claves1_Hit_v3_rr1_Mid", "claves_mf_3", "claves_mf_2"]
BOX = ["Cajon_hit3_mp_rr1", "Cajon_hit3_mp_rr2", "Cajon_hit2_mp_rr1"]
SLAP = ["Cajon_hit1_f_rr1", "Cajon_hit1_f_rr2", "Cajon_hit1_fff_rr1"]
ANVIL = ["Anvil_Hit3_v3_rr1_Mid", "Anvil_Hit2_v3_rr1_Mid", "Anvil_Hit3_v2_rr1_Mid"]
BRAKE = ["BrakeDrum1_Hammer_v3_rr1_Mid", "BrakeDrum2_Hammer3_v3_rr1_Mid", "BrakeDrum1_Susp_v3_rr1_Mid", "BrakeDrum2_Hammer1_v2_rr1_Mid"]
WHIP = ["slapstick_rr1", "slapstick_rr2", "slapstick_rr3"]
SNARE = ["RopeSnare_hi_sn_Main_vl4_rr1", "RopeSnare_hi_sn_Main_vl4_rr2", "RopeSnare_hi_sn_Main_vl3_rr1"]
FIELD = ["RopeSnare_low_sn_Main_vl3_rr1", "RopeSnare_low_sn_Main_vl3_rr3", "RopeSnare_low_tsn_Main_vl4_rr1"]
STICK = ["RopeSnare_stick_Main_vl1_rr2", "RopeSnare_sidestick_Main_vl2_rr1"]
CROAK = ["guiro_short5", "guiro_short2", "guiro_short4", "guiro_short"]
TEETH = ["vibraslap_rr1", "vibraslap_rr4", "vibraslap_rr3"]
SHELL = ["Cabasa1_Hit_rr1_Mid", "Cabasa1_Hit_rr2_Mid"]
RUB = ["Cabasa1_Rub_v2_rr1_Mid", "Cabasa1_Rub_v2_rr2_Mid", "Cabasa1_Rub_v1_rr2_Mid"]
FRAME = ["HDrumL_HitMuted_v3_rr1_Sum", "HDrumL_HitMuted_v3_rr2_Sum", "HDrumL_Hit_v3_rr2_Sum"]
SMALL = ["HDrumS_HitMuted_v3_rr1_Sum", "HDrumS_HitMuted_v3_rr2_Sum"]
TOM = ["TomH_HitS_v4_rr1_Mid", "TomH_HitS_v4_rr2_Mid", "TomH_HitM_v4_rr1_Mid"]
RIM = ["TomH_rimS_v4_rr1_Mid", "TomH_rimS_v4_rr2_Mid"]
CLASH = ["cymbal_crash2_fff2", "cymbal_crash2_fff1", "cymbal_crash2_f1"]
CRANK = ["Ratchet1_Crank_rr1_Mid", "Ratchet2_Crank_v1_rr1_Mid", "Ratchet1_Crank_rr3_Mid"]
COW = ["Cowbell2_Muted_v3_rr1_Mid", "Cowbell1_Muted_v3_rr1_Mid", "Cowbell2_Normal_v3_rr1_Mid", "Cowbell1_Normal_v3_rr1_Mid"]
AGOGO = ["agogoBell3_ff_1", "Agogo_High_v3_rr1_Mid", "agogoBell3_ff_3", "agogoBell2_mf_1"]
WINDING = "Ratchet1_Fast_rr1_Mid"
WHEELS = "Ratchet1_Slow_rr1_Mid"
TINE = {n: f"Mbira6_Normal_MainSpirit_{n}_vl3_rr2" for n in ("B2_k8", "C#3_k7", "D#3_k9", "F#3_k10", "G#3_k11", "B3_k12", "D#4_k13", "F#4_k14", "B4_k15")}
TING = ["triangle1_hit_mp_muted2", "triangle1_hit_mp_muted3"]


# --- Into a file -------------------------------------------------------------

def band(y, low, high=None):
    return sosfilt(butter(2, low if high is None else (low, high), "high" if high is None else "band", fs=SR, output="sos"), y)


def loudness(y):
    """The loudest tenth of a second, as the ear weighs it."""
    w = band(y, 90) + .7 * band(y, 1800, 9000)
    k = int(.1 * SR)
    p = np.convolve(np.pad(w ** 2, (0, k)), np.ones(k) / k, "valid")
    return 10 * np.log10(p.max() + 1e-12)


def save(name, y, db):
    """As loud as the others, but never pressed flat: a stroke keeps its edge."""
    y = band(y, 45)
    y *= min(10 ** ((db - loudness(y)) / 20), .92 / np.abs(y).max())
    y = y[:np.nonzero(np.abs(y) > .0015)[0][-1] + 1]
    k = min(len(y), int(.01 * SR))
    y[-k:] *= np.linspace(1, 0, k)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def all_of(make, jobs):
    """Makes all sounds, or those whose name has one of the words of the command line in it. make(job) gives name, sound, loudness."""
    os.makedirs(OUT, exist_ok=True)
    jobs = [j for j in jobs if len(sys.argv) == 1 or any(a in "_".join(map(str, j)) for a in sys.argv[1:])]
    with ProcessPoolExecutor(min(8, len(jobs))) as p:
        used = set().union(*p.map(_one, [make] * len(jobs), jobs, chunksize=4))
    print(len(jobs), "sounds from", len(used), "recordings")
    if "USED" in os.environ:
        with open(os.environ["USED"], "a") as f:
            f.write("".join(n + "\n" for n in sorted(used)))


def _one(make, job):
    save(*make(job))
    return sorted(_kept)
