"""What is heard in a match besides the pieces' own doing. python tools/audio/match.py [name ...]
Into scr/audio/action/:
<who>_<what><number>.wav  what happens to a piece: healed, shielded, the shield holds, stronger, changed
<faction>_<what>.wav      a turn begins, land falls into place, the match is won or lost
<faction>_<moment>.wav    the moments of a transformation, and how it ends for each class
skill_<what>.wav          like an ability, but none
card, draw, warn, tick    the table

Everybody plays the instruments of their side, as in actions.py."""
import numpy as np

import players
from players import *

LOW, HIGH = "LogDrumLo_MedM_v3_rr1_Sum", "LogDrumHi_MedM_v3_rr1_Sum"
YARN = ["BrakeDrum1_YarnM_v2_rr1_Mid", "BrakeDrum1_YarnM_v3_rr1_Mid"]
DULL = ["RopeSnare_low_ns_Main_vl3_rr1", "RopeSnare_low_ns_Main_vl3_rr2", "RopeSnare_low_ns_Main_vl2_rr1"]
QUIET = ["RopeSnare_hi_sn_Main_vl2_rr1", "RopeSnare_hi_sn_Main_vl2_rr2", "RopeSnare_hi_sn_Main_vl3_rr1"]
SPLASH = ["cymbal_crash2_mp1", "cymbal_crash2_mp2"]
BANG = "Cajon_hit1_fff_rr2"


def climb(name, speeds, step, hold=.08, loud=(.7, .85, 1), at=0.0, fall=None):
    """The same instrument, higher or lower every time."""
    return [(at + step * i, hit(name, hold, s, fall=fall), loud[min(i, len(loud) - 1)]) for i, s in enumerate(speeds)]


def tune(notes, step, hold=.2, speed=1.5, at=0.0, loud=.8):
    """Thumb piano: names of tines, None is a rest."""
    return [(at + step * i, hit(TINE[n], hold, speed, fall=.09), loud) for i, n in enumerate(notes) if n]


def grains(names, count, long, loud=.7, power=1.0, hold=.025, low=.8, high=1.4, at=0.0):
    """Many small ones, close together at first if power is above 1, or at last if below."""
    r = players.rng
    return [(at + a, hit(names[int(r.integers(len(names)))], hold, r.uniform(low, high)), loud * r.uniform(.6, 1)) for a in np.sort(long * r.random(count) ** power)]


# --- What happens to a piece -------------------------------------------------

def heal(who, i):
    if who == "chess":
        return play(*climb(HIGH, (1.5, 1.9, 2.25) if i else (1.5, 1.7, 2.25), .085, .10))
    if who == "iron":  # soft mallets
        return play(*climb(YARN[i], (.9, 1.12, 1.35), .085, .09))
    if who == "eldritch":  # it grows shut
        return play((0, hit(CROAK[i], .13, .65, 1.35), .8), (.13, hit(RUB[2], .05, 1.1), .6), (.19, hit(HIGH, .08, 1.7, 2.1), .7))
    if who == "dragon":  # small gongs
        return play(*climb("gong_2_mp", (1.9, 2.35, 2.8) if i else (1.9, 2.8), .10, .13, fall=.06))
    return play(*tune(("F#3_k10", "B3_k12", "D#4_k13") if i else ("B3_k12", "D#4_k13", "F#4_k14"), .07, .13))


def shield(who, i):
    """Something closes in front of it."""
    if who == "chess":
        return play((0, hit(WOOD[i], .035, .8), .6), (.07, hit(BOX[i], .10, .9), 1), (.07, hit(WOOD[2], .07, .55), .8))
    if who == "iron":
        return play((0, hit(STICK[i], .03), .5), (.065, hit(BRAKE[2], .13, .8 + .06 * i), .8), (.065, hit(FIELD[i], .09, .95), 1))
    if who == "eldritch":  # a shell
        return play((0, hit(CROAK[i], .11, 1.35, .7), .8), (.12, hit(TEETH[i], .06, .8), .8), (.12, hit(BOX[2], .08, .85), .9))
    if who == "dragon":  # scale on scale
        return play(*run(RIM, (0, .032, .062, .09), (.35, .45, .55, .65), .02, 1.2), (.125, hit(SPLASH[i], .09, 1.1, fall=.03), .7), (.125, hit(FRAME[i], .10, 1.0), 1))
    return play((0, hit(CRANK[i], .05, 1.1), .6), (.085, hit(COW[2], .09, .7 + .06 * i), 1), (.085, hit(BOX[i], .07), .7))


def block(who, i):
    """And it holds: short, dry, higher than a hit."""
    if who == "chess":
        return play((0, hit(CLAVE[i], .04, 1.1), .8), (0, hit(BOX[i], .05, 1.3), .9))
    if who == "iron":
        return play((0, hit(ANVIL[i], .06, 1.25), .8), (0, hit(STICK[i], .04), .9))
    if who == "eldritch":
        return play((0, hit("claves_ff", .03, .7), .8), (0, hit(TEETH[i], .06, 1.3), .7), (0, hit(BOX[i], .05, 1.2), .7))
    if who == "dragon":
        return play((0, hit(RIM[i], .03, 1.1), 1), (0, hit(CLASH[i], .045, 1.5, fall=.015), .7))
    return play((0, hit(COW[i], .04, 1.25), .9), (.004, hit(AGOGO[i], .05, 1.2), .5), (0, hit(CLAVE[i], .03), .5))


def buff(who, i):
    """Stronger: up, and a full stop."""
    if who == "chess":
        return play(*climb(WOOD[i], (.7, .9, 1.15), .075, .05), (.15, hit(BOX[i], .08), .8))
    if who == "iron":
        return play(*run(SNARE, (0, .045, .085), (.4, .55, .75), .03, 1.1), (.13, hit(FIELD[i], .08), .9), (.13, hit(ANVIL[1], .10, 1.2 + .1 * i), .6))
    if who == "eldritch":
        return play((0, hit(CROAK[i], .15, .85, 1.7), .8), (.02, hit(TEETH[i], .13, .9, 1.35), .6), (.16, hit(SLAP[i], .05, 1.1), .7))
    if who == "dragon":
        return play(*climb(TOM[i], (1.0, 1.2, 1.45), .07, .05), (.21, hit(CLASH[i], .06, 1.2, fall=.025), .8), (.21, hit(SMALL[i], .06), .8))
    return play((0, hit(WINDING, .14, .9, 1.6, start=1.0 + .5 * i, rise=.02, fall=.012), .7), *tune(("B3_k12", "F#4_k14"), .055, .12, at=.15), (.15, hit(COW[1], .03, 1.3), .4))


def change(who, i):
    """Quickly into something else. It stands there at .42."""
    if who == "chess":
        return play(*run([WOOD[i], SOFT[1], WOOD[2]], (0, .11, .20, .27, .33), (.4, .5, .6, .7, .8), .035, 1.0), (.42, hit(LOW, .10, 1.2), .7), (.42, hit(BOX[i], .10), 1))
    if who == "iron":  # plate after plate
        return play(*[(t, hit(BRAKE[(k + i) % 4], .045, 1.25 - .1 * k), .5 + .1 * k) for k, t in enumerate((0, .12, .22, .31))], *run(STICK, (.06, .17, .27), (.5, .5, .6), .03), (.42, hit(ANVIL[1], .16, .8, fall=.05), .7), (.42, hit(FIELD[2 - i], .15, .85), 1))
    if who == "eldritch":
        return play((0, hit("guiro_long2", .36, .6, 1.5), .8), *grains(SHELL, 7, .34, .5, .6), (.42, hit(SLAP[2], .07, .9), 1), (.42, hit(TEETH[i], .13, .9), .8))
    if who == "dragon":
        return play(*run([TOM[i], TOM[1 - i]], (0, .11, .20, .28, .34), (.4, .5, .6, .7, .85), .045, 1.1), (.42, hit(CLASH[i], .12, .95, fall=.04), .9), (.42, hit("gong_2_f", .22, 1.1, fall=.07), .6), (.42, hit(FRAME[2], .12, .85), .9))
    return play((0, hit(WINDING, .38, .8, 1.8, start=.8 + i, rise=.03, fall=.02), .6), *[(t, hit(COW[k], .04, 1.1 - .12 * k), .6 + .1 * k) for k, t in enumerate((.08, .20, .31))], (.42, hit(COW[2], .11, .62), 1), (.42, hit(BOX[i], .09, .9), .9), *tune(("F#3_k10", "B3_k12"), .012, .25, 1.0, .42, .5))


# --- What a side does ----------------------------------------------------------

def turn(who):
    """Heard all the time, so it is small."""
    if who == "iron":
        return play(*run(QUIET, (0, .05, .095), (.4, .5, .6), .03, 1.05), (.15, hit(FIELD[0], .10), 1), (.34, hit(FIELD[1], .09, .92), .6))
    if who == "eldritch":
        return play((0, hit(LOW, .13, .85), .9), (.02, hit(CROAK[1], .10, .7, .6), .35), (.20, hit(HIGH, .13, .8), .8), (.205, hit(SHELL[0], .02), .3))
    if who == "dragon":
        return play((0, hit(SMALL[0], .05), .5), (.12, hit(SMALL[1], .05), .65), (.24, hit("gong_2_mp", .22, 1.25, fall=.08), .9), (.24, hit(SMALL[0], .06, .9), .6))
    return play((0, hit(CRANK[0], .05, 1.1), .6), (.09, hit(CRANK[2], .05, 1.2), .6), *tune(("F#3_k10", "B3_k12", "D#4_k13"), .07, .18, at=.18, loud=.7))


def land(who):
    """Tiles come down in waves and the last one shuts the row."""
    tiles = run(BOX, (0, .09, .17, .26, .33, .42, .49), (.35, .45, .45, .55, .55, .65, .7), .05, .85)
    if who == "iron":
        return play(*tiles, *run(BRAKE, (.04, .17, .30, .42), (.25, .3, .35, .4), .04, 1.0), *run(QUIET, np.linspace(.0, .54, 13), np.linspace(.15, .45, 13), .03), (.62, hit(FIELD[2], .18, .75), 1), (.62, hit(BRAKE[0], .16, .7, fall=.05), .7))
    if who == "eldritch":
        return play(*tiles, (.05, hit("Guiro_Med_rr1_Mid", .55, .9, .55), .6), *grains(SHELL + RUB[:2], 14, .55, .35), (.62, hit(BANG, .10, .7), 1), (.62, hit(LOW, .16, .8), .8), (.63, hit(TEETH[2], .12, .7), .5))
    if who == "dragon":
        return play(*tiles, *run(TOM, np.linspace(.03, .55, 8), np.linspace(.3, .7, 8), .05, .8), (.62, hit(FRAME[2], .20, .65), 1), (.62, hit("gong_mf", .34, .9, fall=.10), .8), (.62, hit(CLASH[2], .08, .8, fall=.04), .5))
    return play(*tiles, *run([COW[0], COW[1], BRAKE[1]], (.05, .16, .27, .38, .49), (.3, .4, .4, .5, .55), .04, .8), *run(CRANK, (.11, .22, .33, .44), (.3, .3, .35, .4), .035), (.62, hit(COW[2], .13, .58), 1), (.62, hit(BANG, .10, .8), .8), (.71, hit(CRANK[1], .07), .45))


def win(who):
    if who == "iron":  # the regiment halts
        beat = .15
        march = run([SNARE[0], SNARE[1]], [beat * k for k in (0, 2, 3, 4, 6, 7, 8)], (.8, .5, .55, .8, .5, .55, .8), .05)
        feet = run([FIELD[0], FIELD[1]], [beat * k for k in (0, 4, 8)], (.8, .8, .9), .10, .9)
        roll = run(SNARE, np.linspace(beat * 9, beat * 12 - .035, 12), np.linspace(.25, .8, 12), .03, 1.05)
        end = beat * 12
        return play(*march, *feet, *roll, (end, hit(FIELD[2], .30, .8), 1), (end, hit(SLAP[2], .10, .9), .8), (end, hit("Anvil_Hit1_v3_rr1_Mid", .60, 1.0, fall=.20), .6), (end, hit("triangle1_hit_mp", .80, 1.0, fall=.25), .35))
    if who == "eldritch":  # it laughs
        laugh = []
        for k, t in enumerate((0, .30, .56, .78, .96)):
            laugh += [(t, hit(TEETH[k % 3], .13, .85 + .1 * k, .8 + .1 * k), .6 + .08 * k), (t + .02, hit(CROAK[k % 4], .11, .8 + .13 * k, .6 + .1 * k), .7), (t, hit(LOW, .08, 1.0 + .1 * k), .6)]
        return play(*laugh, (1.12, hit("flexatone_slap2", .30, .9, 1.7, fall=.08), .6), (1.42, hit(BANG, .12, .75), 1), (1.42, hit(TEETH[2], .70, .95, .6, fall=.16), .9), (1.42, hit(LOW, .20, .75), .8))
    if who == "dragon":  # gongs and cymbals of an opera, faster and faster
        times = np.cumsum([0, .34, .28, .22, .17, .13, .10, .085, .075])
        row = [(t, hit(CLASH[k % 2], .055, 1.0 + .015 * k, fall=.03), .55 + .04 * k) for k, t in enumerate(times)]
        row += [(t, hit("gong_2_f", .10, 1.5 if k % 2 else 1.3, fall=.05), .5) for k, t in enumerate(times)]
        row += run(TOM, times, np.linspace(.5, .8, len(times)), .05, 1.1)
        end = times[-1] + .16
        return play(*row, (end, hit("gong_fff", .85, .95, .9, fall=.24), 1), (end, hit(CLASH[1], .35, .9, fall=.12), .7), (end, hit(FRAME[2], .20, .7), 1))
    # a music box
    box = tune(("B3_k12", "D#4_k13", "F#4_k14", "D#4_k13", "F#4_k14", None, "B3_k12", "F#4_k14"), .13, .17, loud=.8)
    wheel = run(CRANK, np.arange(8) * .13 + .065, [.2] * 8, .03, 1.2)
    bells = run([COW[1], COW[0]], np.arange(0, 8, 2) * .13, [.35, .3, .35, .3], .035, 1.0)
    end = 8 * .13 + .02
    return play(*box, *wheel, *bells, *[(end + .012 * k, hit(TINE[n], .70, s, fall=.22), .7) for k, (n, s) in enumerate((("B2_k8", 1.5), ("F#3_k10", 1.5), ("B3_k12", 1.5), ("F#4_k14", 1.5)))], (end, hit(COW[2], .10, .75), .7), (end, hit(BOX[0], .10), .8))


def lose(who):
    if who == "iron":  # a drum without its snares
        return play(*run(DULL, (0, .42, .84, 1.05, 1.26), (1, .85, .7, .6, .75), .16, .8), (1.26, hit(BRAKE[2], .30, .55, fall=.10), .35))
    if who == "eldritch":  # it lets go of its breath
        return play((0, hit("Guiro_Slow_rr2_Mid", 1.0, .9, .35, start=.25, fall=.14), .8), (0, hit(TEETH[0], .25, .8, .5, fall=.08), .6), (.45, hit(LOW, .16, .8), .7), (.90, hit(LOW, .20, .65), .8), (.92, hit(SHELL[0], .03, .6), .25))
    if who == "dragon":
        return play((0, hit("gong_mf", 1.05, .85, .74, fall=.24), 1), (0, hit(FRAME[2], .20, .65), .7), *climb(TOM[2], (1.0, .85, .72, .6), .27, .12, (.7, .6, .55, .6), .30))
    # it runs down
    return play((0, hit(WHEELS, 1.15, 1.6, .4, start=.8, fall=.05), .5), *[(t, hit(TINE[n], .16, 1.5 - .1 * k, 1.4 - .12 * k, fall=.08), .7) for k, (t, n) in enumerate(((0, "F#4_k14"), (.20, "D#4_k13"), (.45, "B3_k12"), (.78, "F#3_k10")))], (1.22, hit(COW[2], .10, .55), .8), (1.22, hit(BOX[2], .09, .75), .7))


# --- A transformation ----------------------------------------------------------
# The full scene takes 3.55 seconds. What comes when is in scripts/view/entrance.gd.

def scene(name, i):
    if name == "iron_open":  # a roll, and a crane
        return play(*run(QUIET, np.linspace(0, .42, 11), np.linspace(.2, .8, 11), .03), *run(CRANK, (0, .15, .30), (.35, .4, .45), .06, .8))
    if name == "iron_rivet":
        return play(*[(t, hit("slapstick_quiet_rr1", .04, .9), .8 * g) for t, g in ((0, 1), (.085, .7))], *[(t, hit(ANVIL[i], .04, 1.0 + .12 * i), .7 * g) for t, g in ((0, 1), (.085, .7))])
    if name == "iron_part":
        return play((0, hit(BRAKE[i], .05, .9), 1), (0, hit(STICK[i % 2], .03), .6), (.04, hit(BRAKE[(i + 1) % 4], .02, 1.3), .2))
    if name == "iron_plate":  # chest and weapon
        return play((0, hit(ANVIL[i], .10, .75, fall=.04), .7), (0, hit(FIELD[i], .10, .85), 1), (0, hit(SLAP[i], .06, .9), .7))
    if name == "eldritch_open":  # something creaks
        return play((0, hit("guiro_superlong", .50, .75, .55, start=.05, fall=.04), .8), (0, hit(LOW, .12, .8), .7), *grains(SHELL, 5, .45, .3))
    if name == "eldritch_crawl":
        return play(*grains(SHELL + ["Guiro_Hit_rr1_Mid", "Guiro_Hit_rr2_Mid", RUB[2]], 14, .45, .7, .7), (.05, hit(CROAK[0], .12, .6, .8), .5))
    if name == "eldritch_crack":
        return play((0, hit(SLAP[0], .05, 1.0), .9), (0, hit("claves_ff", .03, .6), .8), (.045, hit("claves_ff", .015, .8), .3), (.02, hit(CROAK[2], .06, .9), .4))
    if name == "eldritch_burst":
        return play((0, hit(SLAP[2], .10, .75), 1), (0, hit(BANG, .10, .85), .8), (0, hit(TEETH[0], .32, 1.0, .6, fall=.08), .8), (.02, hit("flexatone_slap2", .18, 1.0, .7, fall=.05), .5), *grains(SHELL + RUB[:2], 14, .50, .6, 1.6, at=.03))
    if name == "eldritch_part":
        return pick(i, play((0, hit(CROAK[1], .07, 1.1, .8), 1)), play((0, hit(BOX[1], .05, 1.2), .7), (0, hit(SHELL[0], .03), .7), (.03, hit(SHELL[1], .02), .3)),
                    play((0, hit(TEETH[1], .06, 1.1), 1), (0, hit(BOX[0], .04, 1.1), .5)), play((0, hit("Guiro_Hit_rr1_Mid", .05, .8), 1), (.035, hit(SHELL[1], .02, 1.2), .4)))
    if name == "eldritch_call":  # it hums, and a heart answers
        return play((0, hit("flexatone_long", .80, .42, .55, start=.4, rise=.12, fall=.10), .6), (0, hit(LOW, .12, .8), .9), (.13, hit(LOW, .10, .9), .6), (.50, hit(LOW, .12, .8), .9), (.63, hit(LOW, .10, .9), .6))
    if name == "eldritch_drag":  # down into the ground
        return play((0, hit(SLAP[2], .08, .75), .9), (0, hit(TEETH[2], .18, .8, .5, fall=.05), .6), (.03, hit("guiro_long2", .55, 1.0, .40, fall=.07), .9), *[(t, hit(RUB[k % 2], .05, 1.0 - .1 * k), .5) for k, t in enumerate((.10, .21, .33))], (.44, hit(LOW, .16, .7), .7))
    if name == "eldritch_rise":
        return play((0, hit("guiro_long2", .45, .5, 1.5), .8), *[(t, hit(RUB[k % 3], .04, .9 + .07 * k), .35 + .05 * k) for k, t in enumerate((0, .12, .22, .30, .37, .42))], (.48, hit(TEETH[1], .08, 1.2), .7), (.48, hit(BOX[1], .06), .6))
    if name == "dragon_open":  # the drums call it
        t = .42 * (np.linspace(0, 1, 9) ** .75)
        return play(*run(["TomH_HitS_v2_rr1_Mid", "TomH_HitS_v2_rr2_Mid", "TomH_HitS_v3_rr1_Mid"], t, np.linspace(.3, .9, 9), .04, 1.1), (0, hit("gong_2_mp", .30, 1.0, fall=.10), .7))
    if name == "dragon_flame":
        return play((0, hit(CLASH[i], .07, 1.15, fall=.03), .9), (0, hit(TOM[i], .06), .8))
    if name == "dragon_part":
        return pick(i, play((0, hit(RIM[0], .03), 1), (.03, hit(RIM[1], .02, 1.3), .4)), play((0, hit(SMALL[0], .05, 1.1), 1)),
                    play((0, hit(TOM[0], .05, 1.35), 1), (0, hit(RIM[1], .02, 1.2), .4)), play((0, hit(SPLASH[1], .04, 1.5, fall=.02), .8), (0, hit(SMALL[1], .04, 1.2), .7)))
    if name == "dragon_clash":
        return play((0, hit(CLASH[0], .18, .95, fall=.07), 1), (0, hit("gong_2_f", .26, 1.15, 1.2, fall=.08), .7), (0, hit(FRAME[2], .14, .85), .9))
    if name == "dragon_wings":  # skins as large as doors
        return play(*[(t, hit(FRAME[k % 2], .10, s), g) for k, (t, s, g) in enumerate(((0, .75, .8), (.21, .70, .9), (.40, .65, 1)))], *[(t + .10, hit(SMALL[k % 2], .03, .7), .3) for k, t in enumerate((0, .21, .40))])
    if name == "dragon_stomp":
        return play((0, hit(BANG, .13, .7), 1), (0, hit(FRAME[2], .22, .62), 1), (0, hit(TOM[2], .12, .6), .8), (.004, hit("gong_mf", .30, .8, fall=.10), .5), *run(RIM, (.05, .085, .12, .17), (.3, .25, .2, .15), .02, 1.3))
    if name == "dragon_heart":
        return play((0, hit(FRAME[i], .11, .7 + .1 * i), 1), (0, hit(LOW, .08, .7), .4))
    if name == "dragon_shell":  # an egg, or stone, gives way
        return play((0, hit(CLAVE[0], .03, .7), .8), (0, hit(SLAP[2], .08, .85), 1), (.05, hit(CLAVE[1], .03, .9), .6), (.085, hit(WOOD[3], .04, .7), .6), (0, hit(CLASH[1], .09, .9, fall=.035), .7), *drop([WOOD[0], CLAVE[2], SOFT[1]], .14, .08, .8, 7, .5, .8, .03, 1.1))
    if name == "aether_open":
        return play((0, hit(WINDING, .42, .6, 1.5, start=2.0, rise=.03, fall=.012), .8), (0, hit(COW[0], .03, 1.1), .5))
    if name == "aether_crank":
        return play((0, hit(CRANK[i], .08, .85 + .12 * i), .8), (0, hit(COW[1], .035, .9 + .12 * i), .8))
    if name == "aether_lock":
        return play((0, hit(COW[i], .05, .7 + .08 * i), .9), (0, hit(BRAKE[1], .03, 1.1), .5), (.045, hit(CRANK[i], .02, 1.3), .35))
    if name == "aether_part":
        return pick(i, play((0, hit(COW[0], .04, 1.0), 1)), play((0, hit(CRANK[1], .05, 1.2), 1), (0, hit(CLAVE[2], .02, 1.1), .5)),
                    play((0, hit(AGOGO[0], .05), .8), (0, hit(CLAVE[1], .02), .5)), play((0, hit(COW[3], .04, .8), .9), (.03, hit(AGOGO[1], .03, 1.3), .3)))
    if name == "aether_whir":
        return play((0, hit(WINDING, .32, .9, 2.1, start=1.0, rise=.03, fall=.02), .8), (.33, hit(COW[1], .03, 1.3), .6))
    raise KeyError(name)


def finish(who, role):
    """It is complete: the whole side strikes once, and then its class can be heard."""
    if who == "iron":
        full = play((0, hit(SLAP[2], .09, .85), .9), (0, hit(FIELD[2], .20, .75), 1), (0, hit("Anvil_Hit1_v3_rr1_Mid", .24, .8, fall=.08), .5))
        arrow = lambda k: hit(WHIP[k % 3], .05, 1.0 + .08 * k)
        blow = lambda k: play((0, hit(ANVIL[k], .06, .85), .7), (0, hit(BANG, .08, .95), 1))
    elif who == "eldritch":
        full = play((0, hit(SLAP[2], .09, .75), 1), (0, hit(TEETH[0], .24, .9, .65, fall=.07), .8), (0, hit(LOW, .16, .75), .8))
        arrow = lambda k: play((0, hit("claves_ff", .015, .7 + .08 * k), .7), (.003, hit(CROAK[k % 4], .05, 1.5, 1.0), .8))
        blow = lambda k: play((0, hit(SLAP[k], .07, .9), 1), (0, hit(CROAK[k], .10, 1.3, .7), .7))
    elif who == "dragon":
        full = play((0, hit(CLASH[1], .13, .9, fall=.05), .8), (0, hit("gong_f", .12, 1.0, fall=.05), .8), (0, hit(FRAME[2], .18, .72), 1))
        arrow = lambda k: play((0, hit("TomH_rimFLS_rr2_Mid", .03, 1.1 + .06 * k), 1), (.003, hit(CLASH[k % 3], .035, 1.4, fall=.015), .4))
        blow = lambda k: play((0, hit(CLASH[k], .07, .95, fall=.025), .8), (0, hit(TOM[k], .09, .85), 1))
    else:
        full = play((0, hit(COW[2], .13, .6), .9), (0, hit(BRAKE[2], .13, .7), .6), (0, hit(BANG, .11, .8), 1), *tune(("B2_k8", "F#3_k10", "B3_k12"), .012, .35, 1.0, 0, .45))
        arrow = lambda k: play((0, hit("slapstick_quiet_rr1", .03, 1.1 + .06 * k), .7), (.003, hit(AGOGO[1], .035, 1.0 + .08 * k), .6))
        blow = lambda k: play((0, hit(COW[k], .07, .75), 1), (0, hit(BANG, .08, 1.0), .8))
    if role == "supporter":
        return play((0, full, .8), (.20, heal(who, 0), .6), (.46, heal(who, 1), .5))
    if role == "archer":
        return play((0, full, .8), *[(.13 + .065 * k, arrow(k), .75) for k in range(5)])
    if role == "fighter":
        return play((0, full, .9), (.17, blow(0), .7), (.30, blow(1), .85))
    return play((0, full, .9), (.16, shield(who, 0), .75), (.36, shield(who, 1), .85))


# --- Like an ability, but none ------------------------------------------------------

def other(name):
    if name == "infect":  # it gets under the skin
        return play((0, hit(RUB[0], .06, .8), .6), *grains(SHELL, 6, .20, .55, at=.03), (.06, hit(CROAK[0], .16, .55, .85), 1), (.23, hit(TEETH[1], .05, 1.3), .5))
    if name == "convert":  # it turns its head
        return play((0, hit("flexatone_long", .45, .75, .5, start=2.2, rise=.06, fall=.06), .6), (.10, hit("guiro_long2", .36, .5, 1.3), .7), (.50, hit(TEETH[0], .16, 1.0, .8), .8), (.50, hit(BOX[0], .09, .85), 1))
    if name == "trap":  # the spring, the bar, the teeth
        return play((0, hit(WHIP[2], .06, 1.1), 1), (0, hit(CLAVE[0], .03, .8), .6), (.055, hit(CRANK[0], .05), .5), (.11, hit(BRAKE[3], .05, 1.2), .7), (.11, hit(BANG, .08, 1.0), .8), *drop([ANVIL[2], BRAKE[3]], .20, .07, .75, 4, .25, .7, .03, 1.4))
    if name == "part_lost":  # and it rolls away
        return play((0, hit(COW[2], .09, .65), 1), (0, hit(BANG, .09, .9), .8), (.02, hit("Anvil_Hit2_v3_rr1_Mid", .06, .8), .5), *drop([COW[1], AGOGO[1], COW[0], AGOGO[3]], .14, .11, .78, 7, .55, .82, .04, 1.05))
    if name == "scrap_taken":
        return play((0, hit(AGOGO[3], .04, 1.0), .7), (.075, hit(AGOGO[1], .06, 1.25), 1), (0, hit(CRANK[2], .03), .3))
    if name == "tier":  # everybody gets something new
        return play(*run(SNARE, (0, .045, .085, .12), (.35, .45, .6, .75), .03, 1.05), (.17, hit(FIELD[0], .10), 1), (.17, hit(YARN[1], .16, .9, fall=.06), .7), (.33, hit(FIELD[1], .09, 1.0), .7), (.33, hit(YARN[1], .30, 1.2, fall=.10), .8), (.33, hit(TING[1], .30, 1.0, fall=.10), .5))
    raise KeyError(name)


def table(name, i):
    if name == "card":  # it slides over the wood
        return play((0, hit(RUB[i], .055, .75 + .07 * i, rise=.012), .6), (.075, hit(SOFT[i], .025, .75), .7), (.075, hit(BOX[i], .03, 1.3), .35))
    if name == "draw":
        return play((0, hit(RUB[2 - i], .045, 1.0 + .1 * i, rise=.01), .8), (.055, hit(SOFT[0], .012, 1.2), .3))
    if name == "warn":
        return play(*climb(HIGH, (2.4, 2.4, 1.8), .13, .09, (.8, .8, 1)), *run(WOOD, (0, .13, .26), (.4, .4, .5), .03, .9))
    if name == "tick":  # tick, tock
        return play((0, hit(SOFT[0], .035, 1.12 - .14 * i), 1), (0, hit(CLAVE[2], .012, 1.0 - .12 * i), .25))
    raise KeyError(name)


SIDES = ["iron", "eldritch", "dragon", "aether"]
#        versions, loudness in dB
UNIT = {"heal": (heal, 2, -21.5), "shield": (shield, 2, -21.5), "block": (block, 2, -20), "buff": (buff, 2, -22), "change": (change, 2, -19)}
SIDE = {"turn": (turn, -21.5), "land": (land, -18.5), "win": (win, -16.5), "lose": (lose, -17.5)}
SCENE = {"iron_open": (1, -23), "iron_rivet": (3, -23), "iron_part": (4, -24), "iron_plate": (2, -20.5),
         "eldritch_open": (1, -23), "eldritch_crawl": (1, -23.5), "eldritch_crack": (2, -21), "eldritch_burst": (1, -17), "eldritch_part": (4, -24), "eldritch_call": (1, -20), "eldritch_drag": (1, -18), "eldritch_rise": (1, -20),
         "dragon_open": (1, -22.5), "dragon_flame": (2, -21), "dragon_part": (4, -24), "dragon_clash": (1, -18.5), "dragon_wings": (1, -20), "dragon_stomp": (1, -17), "dragon_heart": (2, -19.5), "dragon_shell": (1, -17.5),
         "aether_open": (1, -23), "aether_crank": (3, -22.5), "aether_lock": (3, -22), "aether_part": (4, -24), "aether_whir": (1, -22)}
ROLES = ["supporter", "archer", "fighter", "tanker"]
OTHER = {"infect": -21, "convert": -19, "trap": -17.5, "part_lost": -18, "scrap_taken": -23, "tier": -20}
TABLE = {"card": (3, -23), "draw": (2, -25), "warn": (1, -19.5), "tick": (2, -23)}

JOBS = [(w, a, i) for w in ["chess"] + SIDES for a in UNIT for i in range(UNIT[a][1])] + [(w, a, 0) for w in SIDES for a in SIDE] \
    + [("scene", n, i) for n in SCENE for i in range(SCENE[n][0])] + [(w, r, 0) for w in SIDES for r in ROLES] \
    + [("skill", n, 0) for n in OTHER] + [("table", n, i) for n in TABLE for i in range(TABLE[n][0])]


def make(job):
    who, what, i = job
    players.seed(who + what, i)
    if who == "scene":
        return f"{what}{i + 1}", scene(what, i), SCENE[what][1]
    if who == "skill":
        return f"skill_{what}", other(what), OTHER[what]
    if who == "table":
        return f"{what}{i + 1}", table(what, i), TABLE[what][1]
    if what in UNIT:
        return f"{who}_{what}{i + 1}", UNIT[what][0](who, i), UNIT[what][2]
    if what in SIDE:
        return f"{who}_{what}1", SIDE[what][0](who), SIDE[what][1]
    return f"{who}_{what}1", finish(who, what), -17


if __name__ == "__main__":
    all_of(make, JOBS)
