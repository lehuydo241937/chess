"""What the pieces sound like, played on real things. python tools/audio/played.py [name ...]
scr/audio/action/<who>_<what><number>.wav, and skill_<ability>.wav for each ability.

Only recordings of instruments (recordings/, see its README) are used: cut, damped with the hand,
played faster or slower, and put into small rhythms. Nothing is computed and no echo is added.
Each side is a small group of players: chess pieces are woodblocks and a wooden box, Iron has anvils,
brake drums, a rope snare and a slapstick, the Pact scrapes and rattles, dragons bring the gongs,
cymbals and drums of an opera, Aether is wound up."""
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


# --- The players -----------------------------------------------------------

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


UP = (0, .062, .112)  # three quick strokes, the blow itself comes at about .17
MORE = (.35, .55, .85)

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


# --- What everybody can do --------------------------------------------------
# select: it is picked. go: it leaves its square. step: it arrives. swing: the strokes that lead to the blow.
# shot: it fires. hurt: it is hit. death. appear: it comes onto the board.

def chess(what, i):
    if what == "select":
        return play((0, hit(SOFT[i], .05), 1))
    if what == "go":
        return play((0, hit(pick(i, SOFT[2], SOFT[0]), .025, 1.35), 1), (.05, hit(SOFT[1], .02, 1.5), .4))
    if what == "step":  # it is put down, and rocks once
        return play((0, hit(BOX[i], .07, 1.15), .8), (0, hit(WOOD[i], .06, .62), .8), (.052, hit(SOFT[1], .03, .8), .22))
    if what == "swing":
        return play(*run([WOOD[i], WOOD[(i + 1) % 3]], UP, MORE, .035, 1.1))
    if what == "hurt":
        return play((0, hit(CLAVE[i], .05, .8), .8), (0, hit(SLAP[i], .07, 1.1), 1), (.004, hit(WOOD[3], .05, .75), .5))
    if what == "death":  # knocked over, it rolls on the board
        return play((0, hit(CLAVE[i], .05, .7), .7), (0, hit(SLAP[2], .08), 1), *drop([WOOD[i], SOFT[1], WOOD[2]], .15, .135, .74, 8, .75, .78, .04, .85))
    return play((0, hit("LogDrumLo_MedM_v3_rr1_Sum", .06, 1.2), .55), (.095, hit("LogDrumHi_MedM_v3_rr1_Sum", .06, 1.5), .6), (.19, hit(WOOD[i], .07, .7), .9), (.19, hit(BOX[i], .09), 1))


def iron(what, i):
    if what == "select":  # the bolt of a rifle
        return play((0, hit(STICK[0], .03), .7), (.075, hit(BRAKE[1], .028, 1.25), .8), (.075, hit(STICK[1], .04), .7))
    if what == "go":
        return play(*run([SNARE[2], SNARE[0]], (0, .07), (.5, .9), .035, 1.15))
    if what == "step":  # a boot
        return play((0, hit(FIELD[i], .07), 1), (0, hit(BRAKE[i], .04, .8), .4), (.034, hit(BRAKE[3], .02, 1.3), .14))
    if what == "swing":  # the ruff of a marching drum
        return play(*run(SNARE, (0, .045, .085, .122), (.35, .5, .7, .9), .03, rng.uniform(1.05, 1.2)))
    if what == "shot":
        return play((0, hit(WHIP[i], .10, .92), 1), (.001, hit(WHIP[(i + 1) % 3], .07, .6), .5), (.002, hit(FIELD[i], .13, .9), .8), *drop([ANVIL[2]], .34 + .02 * i, .075, .7, 3, .06, .7, .03, 1.7))
    if what == "hurt":
        return play((0, hit(ANVIL[i], .055, .9), .75), (0, hit(BRAKE[i], .09), .9), (0, hit(SLAP[1], .06), .6))
    if what == "death":  # the armour falls off
        return play((0, hit(BRAKE[0], .12, .85), .9), (0, hit(FIELD[2], .12), .9), *drop([BRAKE[1], ANVIL[2], BRAKE[2], BRAKE[3], "Anvil_Hit2_v2_rr1_Mid"], .16, .125, .8, 8, .6, .84, .06, pick(i, .95, 1.05)), (.62, hit(FIELD[0], .12, .85), .7))
    return play(*run(SNARE, (0, .042, .08, .115), (.3, .45, .6, .75), .03, 1.1), (.175, hit(FIELD[i], .14), 1), (.175, hit(BRAKE[i], .10, .8), .7), (.31, hit(ANVIL[1], .09, 1.15), .3))


def eldritch(what, i):
    if what == "select":  # it croaks
        return play((0, hit(CROAK[i], .16, .72, .62), 1))
    if what == "go":
        return play((0, hit(RUB[i], .07, 1.1), .8), (.06, hit(CROAK[2], .05, 1.5), .5))
    if what == "step":  # many small legs
        return play((0, hit(BOX[i], .05, 1.3), .7), (0, hit("Guiro_Hit_rr2_Mid", .04), .7), (.018, hit(SHELL[0], .02), .4), (.047, hit(SHELL[1], .02, 1.2), .28), (.071, hit(SHELL[0], .015, .9), .18))
    if what == "swing":
        return play((0, hit(CROAK[i], .13, 1.0, 1.7, fall=.014), 1), (.09, hit(SHELL[i % 2], .02), .4))
    if what == "shot":  # it spits
        return play((0, hit("claves_ff", .015, .6), .5), (.004, hit("flexatone_slap2", .15, 1.5, .8), .9), (.004, hit(SHELL[i % 2], .03, .7), .8), (.05, hit(CROAK[i], .09, 1.6, .9), .5))
    if what == "hurt":  # teeth
        return play((0, hit(TEETH[i], .15, 1.0, .9), 1), (0, hit(SLAP[i], .06, 1.2), .8), (.03, hit(CROAK[i], .08, 1.5, 1.1), .4))
    if what == "death":
        return play((0, hit(SLAP[2], .07), .8), (0, hit(TEETH[i], .60, 1.0, .55, fall=.12), 1), (.10, hit("Guiro_Fast_rr1_Mid" if i else "guiro_long2", .55, 1.15, .42, fall=.09), .9), (.72, hit(SHELL[0], .03, .6), .3), (.80, hit(BOX[2], .07, .8), .5))
    return play((0, hit(RUB[0], .08, .8), .5), (.05, hit("guiro_long2", .26, .6, 1.3), .9), (.20, hit(RUB[1], .08), .5), (.34, hit(TEETH[i], .13, 1.1), .9), (.34, hit(BOX[i], .07), .7))


def dragon(what, i):
    if what == "select":
        return play((0, hit("gong_2_mp" if i else "gong_2_f", .11, 1.5, 1.58, fall=.04), .8), (0, hit(SMALL[i], .05), .7))
    if what == "go":
        return play(*run([RIM[i], RIM[1 - i]], (0, .065), (.5, .9), .03, 1.1))
    if what == "step":  # heavy, and the claws
        return play((0, hit(FRAME[i], .11, .85), 1), (0, hit(TOM[2], .05, .7), .5), (.02, hit(RIM[0], .015, 1.5), .16), (.038, hit(RIM[1], .015, 1.7), .13))
    if what == "swing":
        return play(*run([TOM[i], TOM[(i + 1) % 3]], UP, MORE, .045, 1.25))
    if what == "shot":  # a string, an arrow of fire
        return play((0, hit("TomH_rimFLS_rr2_Mid", .04, 1.2), .8), (.012, hit(CLASH[i], .13, 1.35, 1.1, fall=.05), .8), (0, hit(FRAME[0], .08, 1.2), .7))
    if what == "hurt":  # the cymbals of the opera, caught at once
        return play((0, hit(CLASH[i], .085, 1.05, fall=.025), 1), (0, hit(TOM[i], .08), .9))
    if what == "death":
        return play((0, hit("gong_f" if i else "gong_fff", .75, 1.12, .94, fall=.14), 1), (0, hit(CLASH[2], .12, .9, fall=.04), .6), *drop([TOM[0], TOM[1], TOM[2]], .24, .15, .76, 7, .7, .86, .05, .9), (.86, hit(FRAME[2], .16, .75), .8))
    return play(*run([TOM[0], TOM[1]], (0, .12, .21, .275, .322), (.35, .45, .55, .65, .8), .045, 1.1), (.38, hit(CLASH[i], .14, fall=.05), .9), (.38, hit("gong_2_f", .22, 1.2, 1.26, fall=.07), .6), (.38, hit(FRAME[2], .12, .9), .8))


def aether(what, i):
    if what == "select":
        return play((0, hit(CRANK[i], .05, 1.2), .6), (.075, hit(TINE[pick(i, "B4_k15", "F#4_k14")], .09, 1.5), .8))
    if what == "go":
        return play((0, hit(WINDING, .13, .9, 1.35, start=.6 + .4 * i, rise=.02), 1))
    if what == "step":
        return play((0, hit(COW[i], .045, .62), .9), (0, hit(BOX[i], .06), .8), (.055, hit(CRANK[i], .022, 1.2), .3))
    if what == "swing":  # wound up quickly
        return play((0, hit(WINDING, .14, 1.0, 1.9, start=1.3 + .5 * i, rise=.09, fall=.012), 1), (.10, hit(COW[1], .02, 1.5), .4))
    if what == "shot":  # a spring is let go
        return play((0, hit("slapstick_quiet_rr1", .04, 1.2), .8), (.003, hit(TINE[pick(i, "D#3_k9", "F#3_k10", "C#3_k7")], .20, 2.6, 1.2, fall=.05), 1), (.003, hit(AGOGO[1], .04, 1.2), .3))
    if what == "hurt":
        return play((0, hit(COW[i], .075, .85), 1), (0, hit(SLAP[i], .05, 1.2), .7), (.03, hit(AGOGO[i], .05, 1.1), .3), (.055, hit(CRANK[0], .03), .22))
    if what == "death":  # it runs down, and the parts fall
        return play((0, hit(COW[2], .09, .75), 1), (0, hit(SLAP[2], .06), .7), (.06, hit(WHEELS, .72, 1.9, .55, start=1.0 + i, fall=.03), .8), *drop([AGOGO[0], COW[1], AGOGO[1], COW[0], AGOGO[3]], .40, .12, .78, 7, .5, .82, .05), (.90, hit(COW[3], .06, .55), .5))
    return play((0, hit(WINDING, .28, .7, 1.5, start=2.0 + i, rise=.05, fall=.02), .7), (.31, hit(COW[i], .08, .7), 1), (.31, hit(BOX[0], .08), .7), (.40, hit(TINE["F#3_k10"], .10, 1.5), .5), (.48, hit(TINE["B3_k12"], .16, 1.5), .6))


# --- Abilities --------------------------------------------------------------

def tines(names, at, step, loud=.7, hold=.25, speed=1.5):
    return [(at + step * i, hit(TINE[n], hold, speed, fall=.09), loud) for i, n in enumerate(names)]


def skill(name):
    r = rng
    if name == "triage":  # the little bell of a doctor
        return play((0, hit(STICK[0], .03), .4), (.05, hit(TING[0], .10, 1.0, fall=.05), .5), (.17, hit(TING[1], .22, 1.12, fall=.08), .6), *tines(["B3_k12", "D#4_k13"], .05, .12, .6))
    if name == "railgun":
        return play((0, hit(WHIP[0], .12, .8), 1), (.003, hit(WHIP[1], .14, .5), .7), (0, hit("Cajon_hit1_fff_rr2", .12, .8), 1), (.002, hit(FIELD[2], .22, .75), .9), (.004, hit("Anvil_Hit1_v3_rr1_Mid", .34, .8, .7, fall=.10), .35), *drop([ANVIL[2], BRAKE[3]], .42, .09, .75, 4, .10, .75, .03, 1.5))
    if name == "stim":  # a heart, faster and faster
        beats = [t for a in (0, .30, .55, .76) for t in (a, a + .10 - a * .04)]
        return play(*run([BOX[0], BOX[1]], beats, [.75, .5, .85, .55, .95, .6, 1, .7], .07, .9), (0, hit("slapstick_quiet_rr2", .02, 1.6), .4), *run(SHELL, (.30, .55, .76), (.2, .3, .4), .03))
    if name == "fortify":  # plates fall into place
        return play(*[(.12 * i, hit(BRAKE[i], .06, 1.15 - .15 * i), .6 + .1 * i) for i in range(3)], *[(.12 * i, hit(FIELD[i], .06, 1.1 - .1 * i), .5) for i in range(3)], (.40, hit(ANVIL[1], .22, .72, fall=.07), .8), (.40, hit(FIELD[2], .16, .8), 1))
    if name == "research":  # a typewriter, and its bell
        t = np.cumsum([0, .062, .055, .10, .05, .058, .052, .11, .055, .05])
        return play(*[(a, hit(pick(int(r.integers(4)), *STICK, "slapstick_quiet_rr1", CLAVE[2]), .02, r.uniform(1.1, 1.5)), r.uniform(.45, .8)) for a in t], (t[-1] + .11, hit(TING[1], .32, 1.0, fall=.10), .7))
    if name == "synthesize":  # it boils over
        t = np.sort(.55 * r.random(13) ** .7)
        return play(*[(a, hit(pick(int(r.integers(5)), *SOFT, "LogDrumHi_MedM_v3_rr1_Sum", WOOD[0]), .03, r.uniform(1.0, 1.4) + a, r.uniform(1.6, 2.2) + a), .35 + .6 * a) for a in t], (.62, hit(TING[0], .12, 1.2, fall=.05), .5), *tines(["F#3_k10", "B3_k12"], .62, .07, .6))
    if name == "spawn_helling":
        return play((0, hit(RUB[0], .07, .8), .6), (.05, hit("guiro_long2", .20, .8, 1.6), .8), (.26, hit(TEETH[1], .08, 1.4), .7), (.30, hit("flexatone_slap2", .20, 1.3, 1.9, fall=.05), .8), *run(SHELL, (.40, .445, .485, .53), (.4, .3, .35, .2), .015, 1.2))
    if name == "spawn_husk":  # heavy bones get up
        return play((0, hit("guiro_long2", .55, .50, .38, fall=.08), .9), (.12, hit(TEETH[2], .50, .62, .5, fall=.10), .9), *run(["LogDrumLo_MedM_v3_rr1_Sum", WOOD[2]], (.05, .21, .33), (.4, .4, .5), .05, .7), (.66, hit(BOX[0], .11, .75), 1), (.66, hit(TEETH[0], .06, .8), .5))
    if name == "spore_burst":
        rain = np.sort(.55 * r.random(16) ** 1.6) + .02
        return play((0, hit(SLAP[2], .08, .85), 1), (0, hit(TEETH[0], .12, 1.2), .7), *[(a, hit(pick(int(r.integers(4)), *SHELL, *RUB[:2]), .03, r.uniform(.8, 1.4)), .7 * (1 - a)) for a in rain])
    if name == "devour":  # the bite comes at .2
        return play((0, hit(CROAK[0], .17, .7, 1.5), .7), (.20, hit(SLAP[2], .07), 1), (.20, hit(TEETH[0], .09, .9), 1), *[(t, hit(TEETH[1 + k % 2], .05, .85), .55 - .1 * k) for k, t in enumerate((.36, .49, .61))], *[(t + .02, hit(SHELL[k % 2], .03, .6), .5 - .1 * k) for k, t in enumerate((.36, .49, .61))], (.76, hit("LogDrumLo_MedM_v3_rr1_Sum", .10, 1.5, .7), .7))
    if name == "join":  # they become one, singing
        return play((0, hit("flexatone2", .55, .55, .8, start=.7, rise=.12, fall=.10), .6), (.05, hit("flexatone_long", .50, .8, .55, start=2.2, rise=.15, fall=.10), .5), *[(.05 * k, hit(pick(k, *RUB), .05, 1.2 - .04 * k), .35 + .03 * k) for k in range(10)], (.56, hit(TEETH[1], .12, .9), .8), (.56, hit(BOX[0], .08), .7))
    if name == "blessing":  # wooden fish and a temple gong
        return play(*run(["LogDrumHi_MedM_v3_rr1_Sum"], (0, .13, .23), (.5, .6, .75), .07, 1.6), (.34, hit("gong_2_mp", .75, 1.0, fall=.22), .9), (.34, hit(SMALL[0], .07), .5))
    if name == "flame_line":
        return play((0, hit("TomH_rimFLS_rr2_Mid", .04, 1.1), .8), (0, hit(TOM[0], .10, .8), .8), (.01, hit("cymbal_crash2_f1", .36, 1.3, .8, fall=.10), .9), (.01, hit("gong_scrape_mf", .30, 1.3, fall=.08), .5))
    if name == "claw_sweep":
        return play(*[(.075 * i, hit(CLASH[i % 3], .05, .95 + .14 * i, fall=.018), .7 + .1 * i) for i in range(4)], *[(.075 * i, hit(TOM[i % 3], .05, .9 + .12 * i), .7) for i in range(4)])
    if name == "roar":  # everybody at once
        return play((0, hit("gong_fff", .85, .8, .72, fall=.18), 1), (0, hit(CLASH[1], .55, .75, fall=.16), .7), (0, hit(FRAME[2], .20, .7), 1), *run(TOM, np.linspace(.09, .62, 10), np.linspace(.6, .2, 10), .05, .85))
    if name == "fire_breath":
        return play((0, hit("gong_scrape_mf", .90, .95, .75, rise=.05, fall=.16), 1), (.08, hit(CLASH[2], .70, 1.1, .85, rise=.10, fall=.16), .8), (0, hit(TOM[2], .14, .7), .8), *run(TOM, np.linspace(.12, .80, 14), np.linspace(.45, .15, 14), .04, 1.0))
    if name == "dragon_fist":  # the fist lands at .2
        return play(*run([TOM[0], TOM[1]], (0, .075, .140), (.4, .55, .8), .045, 1.2), (.20, hit("Cajon_hit1_fff_rr1", .13, .8), 1), (.20, hit(FRAME[2], .20, .8), 1), (.20, hit(CLASH[0], .10, .9, fall=.03), .8), (.20, hit("gong_f", .40, 1.1, 1.02, fall=.12), .7))
    if name == "salvage":  # a hand goes through a box of parts
        t = np.cumsum(r.uniform(.03, .085, 10))
        return play(*[(a - t[0], hit(pick(int(r.integers(8)), *COW, *AGOGO), .04, r.uniform(.9, 1.5)), r.uniform(.4, .8)) for a in t], (.68, hit(CRANK[0], .10), .8), (.80, hit(COW[0], .06, .8), .8))
    if name == "missiles":  # one of them, a firework on a string
        return play((0, hit("slapstick_quiet_rr1", .04, .9), 1), (0, hit(SNARE[0], .05, 1.3), .6), (.01, hit(WINDING, .26, 1.1, 2.3, start=3.0, rise=.01, fall=.05), .55))
    if name == "rocket_dash":
        return play((0, hit(SLAP[2], .08, .9), .9), (.01, hit(WINDING, .50, .8, 2.0, start=2.4, rise=.02, fall=.03), .8), *run(SNARE, np.linspace(.03, .50, 11), np.linspace(.2, .6, 11), .03, 1.2), (.56, hit(COW[2], .09, .75), .9), (.56, hit(BOX[0], .08), .8))
    if name == "magnet":  # it pulls, and iron meets iron
        t = [0, .15, .28, .39, .48, .55, .605]
        return play(*[(a, hit(TINE["C#3_k7"], .05, .9 + .08 * i, 1.1 + .1 * i), .45 + .06 * i) for i, a in enumerate(t)], (.66, hit(COW[2], .12, .65), 1), (.66, hit("Anvil_Hit2_v3_rr1_Mid", .08, .75), .6), (.66, hit(BOX[2], .09, .8), .8))
    if name == "assemble":
        parts = [(.17 * i, hit(n, .055, s), .8) for i, (n, s) in enumerate(((COW[0], .8), (BRAKE[1], .9), (COW[1], .75), (BRAKE[0], .75)))]
        turns = [(.17 * i + .075, hit(CRANK[i % 3], .05, 1.1), .45) for i in range(4)]
        return play(*parts, *turns, (.72, hit(COW[2], .16, .6), .9), (.72, hit(BRAKE[2], .16, .7), .8), (.72, hit(FRAME[2], .20, .8), 1), *tines(["B2_k8", "F#3_k10", "B3_k12"], .72, .012, .6, .45, 1.0))
    if name == "reconnect":
        return play((0, hit(CRANK[1], .10, 1.1), .6), (.20, hit(COW[0], .06, .8), 1), (.20, hit(SLAP[0], .05), .5), *tines(["F#3_k10", "B3_k12"], .36, .09, .6, .16))
    # what is no ability, but has no other home
    if name == "warp":  # one goes up, one comes down
        high, low = "LogDrumHi_MedM_v3_rr1_Sum", "LogDrumLo_MedM_v3_rr1_Sum"
        return play((0, hit(low, .10, 1.0, 2.0), .8), (.13, hit(high, .10, 2.0, 1.0), .8), (.27, hit(WOOD[0], .05, .8), .7), (.27, hit(BOX[1], .06), .6))
    if name == "stun":  # it sees stars
        return play((0, hit(COW[1], .05, 1.0), .8), (.02, hit("flexatone_fast", .42, .95, 1.1, start=1.0, fall=.10), .8))
    if name == "scrap":
        return play(*drop([AGOGO[1], COW[1], AGOGO[3], COW[0]], 0, .10, .74, 6, .8, .8, .035, 1.2))
    raise KeyError(name)


WHO = {"chess": chess, "iron": iron, "eldritch": eldritch, "dragon": dragon, "aether": aether}
#        versions, loudness in dB
WHAT = {"select": (2, -25), "go": (2, -29), "step": (3, -22), "swing": (3, -24), "shot": (3, -18), "hurt": (3, -18.5), "death": (2, -17.5), "appear": (2, -19.5)}
SKILLS = {"triage": -20, "railgun": -16, "stim": -19, "fortify": -17.5, "research": -21, "synthesize": -21, "spawn_helling": -19.5, "spawn_husk": -18.5, "spore_burst": -18,
          "devour": -18, "join": -19.5, "blessing": -19.5, "flame_line": -17.5, "claw_sweep": -17.5, "roar": -16, "fire_breath": -16.5, "dragon_fist": -16.5, "salvage": -20, "missiles": -20,
          "rocket_dash": -18, "magnet": -18.5, "assemble": -17, "reconnect": -19, "warp": -21, "stun": -21, "scrap": -24}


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


def make(job):
    global rng
    who, what, i = job
    rng = np.random.default_rng(sum(ord(c) * (j + 3) for j, c in enumerate(who + what)) * 10 + i)
    if who == "skill":
        save(f"skill_{what}", skill(what), SKILLS[what])
    else:
        save(f"{who}_{what}{i + 1}", WHO[who](what, i), WHAT[what][1])
    return sorted(_kept)


JOBS = [(w, a, i) for w in WHO for a in WHAT for i in range(WHAT[a][0]) if (w, a) != ("chess", "shot")] + [("skill", s, 0) for s in SKILLS]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = [j for j in JOBS if len(sys.argv) == 1 or any(a in f"{j[0]}_{j[1]}" for a in sys.argv[1:])]
    with ProcessPoolExecutor(min(8, len(jobs))) as p:
        used = set().union(*p.map(make, jobs))
    print(len(jobs), "sounds from", len(used), "recordings")
    if "USED" in os.environ:
        with open(os.environ["USED"], "w") as f:
            f.write("\n".join(sorted(used)))
