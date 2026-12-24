"""What stands where in every cover picture. Used by render.py (models) and ink.py (drawing).

Most shots look along +Y from FAR away with a long lens, so that x and z are places in the
picture: 14.4 wide and 8.1 high around (0, 0) in WIDE ones, 6 by 9 in TALL ones.

HALF ones stand on one half of the screen where the match is set up, one for each deck. The
settings cover the middle of their right edge and the logos their foot, so whoever is on them
stands a little to the left, with everything that matters in the upper three quarters."""

WIDE, TALL, HALF = (3840, 2160), (2400, 3600), (2400, 2700)
FAR = 20


def flat(**more):
    wide = {WIDE: 14.4, TALL: 6.0, HALF: 6.4}[more.get("size", WIDE)]
    return {**dict(size=WIDE, eye=(0, -FAR, 0), look=(0, 0, 0), lens=36 * FAR / wide), **more}


def low(x, z, wide, far=8.0, eye=.35, **more):
    """A HALF one seen from below: (x, z) is the middle of the picture, `wide` what it shows there."""
    return {**dict(size=HALF, eye=(x - .5, -far, eye), look=(x, 0, z), lens=36 * far / wide), **more}


def mech(x, y, z, s, turn, **more):
    """The five parts of a MegaMech."""
    import math
    out = [dict(model="special/mech_core", at=(x, y, z), scale=s, turn=turn, **more)]
    for name, gx, gz in (("tanker", -1, 1), ("fighter", 1, 1), ("archer", 1, -1), ("supporter", -1, -1)):
        a, t = math.atan2(gx, gz), math.radians(turn)
        px, py = gx, -gz
        out.append(dict(model="special/mech_" + name, at=(x + s * (px * math.cos(t) - py * math.sin(t)), y + s * (px * math.sin(t) + py * math.cos(t)), z), scale=s, turn=turn + math.degrees(a), **more))
    return out


SHOTS = {
    "dragon": flat(key=(-.75, -.75, .85), rim=(.9, .75, .2), actors=[
        dict(model="props/serpent", id=1, scale=2.35, jaw=3, path=[
            (-.35, -2.2, .55, (0, .12, 1)), (1.3, -1.6, 1.35, (-.3, -.2, 1)), (3.3, -.4, 2.05, (0, -.1, 1)), (5.2, .8, 1.35, (.8, 0, .7)), (5.6, .9, -.45, (1, -.4, 0)),
            (4.1, .0, -1.75, (.5, -1, -.1)), (2.0, -.4, -1.55, (0, -1, .5)), (.35, -.6, -2.0, (0, -.7, 1)), (.0, -.3, -3.05, (-.6, -.8, .3)), (1.5, .3, -3.6, (0, -.7, .7)), (3.4, .8, -3.05, (-.3, -.4, 1)), (4.9, 1.0, -3.3, (0, -.2, 1))]),
        dict(model="dragon/king_fighter", id=2, move=("idle", .5), at=(-2.2, -3, -3.0), scale=.84, turn=150, hero=1.25)]),
    "eldritch": flat(key=(-.55, -.8, .75), rim=(.35, .9, .55), actors=[
        dict(model="scenery/eye", id=3, at=(2.6, 5, 1.15), scale=2.35, turn=0),
        dict(model="eldritch/king_archer", id=1, move=("skill", .5), at=(2.6, -3, -4.3), scale=1.75, turn=-12, hero=1.22),
        dict(model="props/tentacle", id=2, along="z", scale=2.4, path=[(6.6, 1, -4.6), (6.2, 1, -2.4), (6.7, 0, -.2), (5.8, -.4, 1.9), (4.6, -.6, 2.2), (4.7, -.8, 1.4)]),
        dict(model="props/tentacle", id=2, along="z", scale=2.0, path=[(-1.6, 0, -4.6), (-1.5, .4, -2.6), (-2.3, .2, -.8), (-1.7, -.4, 1.0), (-.6, -.6, 1.0), (-.8, -.7, .3)]),
        dict(model="props/tentacle", id=2, along="z", scale=1.5, path=[(.6, 1, -4.6), (.2, 1, -3.4), (.5, .6, -2.2), (-.1, .4, -1.3), (-.6, .3, -1.7)]),
        dict(model="props/tentacle", id=2, along="z", scale=1.5, path=[(5.0, 0, -4.6), (4.9, 0, -3.6), (5.4, -.6, -2.6), (5.0, -.9, -1.8), (4.4, -1, -2.1)])]),
    "iron": dict(size=WIDE, eye=(-1.6, -6.6, .45), look=(-.62, 0, 2.18), lens=37, roll=-5, key=(-.55, -1, .62), rim=(.9, .8, .25), actors=[
        dict(model="iron/king_fighter", id=1, move=("attack", .20), at=(.85, -1.2, -.15), turn=-24, hero=1.25, scale=1.12),
        dict(model="iron/pawn_fighter", id=2, move=("attack", .15), at=(3.1, .9, .2), turn=-25, hero=1.2),
        dict(model="iron/pawn_fighter", id=2, move=("idle", .5), at=(-.75, 1.4, .2), turn=-10, hero=1.2)]),
    "aether": dict(size=WIDE, eye=(-3.0, -11.5, .35), look=(-1.75, 0, 3.0), lens=30, key=(-.8, -.6, .75), rim=(.9, .7, .3), actors=
        mech(.75, 0, 0, 1.55, -24, id=1) + [dict(model="normal/pawn", id=2, at=(-2.6, -4.6, 0), scale=.62), dict(model="normal/pawn", id=2, at=(-1.75, -5.2, 0), scale=.62), dict(model="normal/pawn", id=2, at=(-.75, -4.8, 0), scale=.62)]),
    "war": flat(key=(-.6, -.8, .8), rim=(.8, .8, .4), actors=[
        dict(model="eldritch/king_archer", id=3, move=("skill", .5), at=(2.5, 3, -2.75), scale=2.25, turn=-4, hero=1.2),
        dict(model="aether/king_fighter", id=4, move=("attack", .22), at=(5.6, 1, -3.9), scale=2.2, turn=-34, hero=1.2),
        dict(model="dragon/king_fighter", id=2, move=("idle", .5), at=(-.55, .5, -4.3), scale=2.0, turn=16, hero=1.22),
        dict(model="iron/king_fighter", id=1, move=("attack", .20), at=(2.7, -3, -5.3), scale=1.95, turn=-8, hero=1.25)]),
    "dragon_tall": flat(size=TALL, key=(-.75, -.75, .85), rim=(.9, .75, .2), actors=[
        dict(model="props/serpent", id=1, scale=1.62, jaw=3, path=[
            (-.55, -2.0, .35, (0, .12, 1)), (.45, -1.5, 1.05, (-.3, -.2, 1)), (1.75, -.4, 1.45, (.2, -.1, 1)), (2.35, .4, .35, (1, -.3, .1)), (1.6, .2, -.85, (.6, -1, .1)),
            (.0, -.2, -1.05, (0, -1, .6)), (-1.35, -.3, -1.75, (-.6, -.8, .5)), (-1.15, -.1, -2.9, (-.8, -.7, -.1)), (.35, .3, -3.05, (0, -.8, .6)), (1.7, .6, -2.65, (-.2, -.4, 1)), (2.5, .7, -3.4, (.5, -.3, .8))]),
        dict(model="dragon/king_fighter", id=2, move=("idle", .5), at=(-.45, -3, -3.65), scale=.52, turn=150, hero=1.25)]),
    "eldritch_tall": flat(size=TALL, key=(-.55, -.8, .75), rim=(.35, .9, .55), actors=[
        dict(model="scenery/eye", id=3, at=(0, 5, .75), scale=1.72),
        dict(model="eldritch/king_archer", id=1, move=("skill", .5), at=(0, -3, -4.75), scale=1.5, turn=-8, hero=1.22),
        dict(model="props/tentacle", id=2, along="z", scale=1.9, path=[(2.5, 1, -4.8), (2.2, 1, -2.8), (2.6, 0, -1.0), (2.0, -.4, .8), (1.2, -.6, 1.0), (1.4, -.8, .3)]),
        dict(model="props/tentacle", id=2, along="z", scale=1.9, path=[(-2.5, 0, -4.8), (-2.1, .4, -3.0), (-2.75, .2, -1.4), (-2.3, -.4, .2), (-1.4, -.6, .4), (-1.5, -.7, -.3)]),
        dict(model="props/tentacle", id=2, along="z", scale=1.2, path=[(1.6, 0, -4.8), (1.3, 0, -3.8), (1.75, -.6, -3.0), (1.35, -.9, -2.3), (.9, -1, -2.6)])]),
    "iron_tall": dict(size=TALL, eye=(-.5, -7.6, .5), look=(.14, 0, 2.55), lens=68, roll=-4, key=(-.55, -1, .62), rim=(.9, .8, .25), actors=[
        dict(model="iron/king_fighter", id=1, move=("attack", .20), at=(-.1, -1.2, -.1), turn=-24, hero=1.25, scale=1.08),
        dict(model="iron/pawn_fighter", id=2, move=("attack", .15), at=(1.75, 1.2, .1), turn=-25, hero=1.2),
        dict(model="iron/pawn_fighter", id=2, move=("idle", .5), at=(-1.25, 1.4, .1), turn=-10, hero=1.2)]),
    "aether_tall": dict(size=TALL, eye=(-1.2, -12.5, .35), look=(.22, 0, 3.25), lens=60, key=(-.8, -.6, .75), rim=(.9, .7, .3), actors=
        mech(.05, 0, 0, 1.30, -24, id=1) + [dict(model="normal/pawn", id=2, at=(-1.35, -5.0, 0), scale=.5), dict(model="normal/pawn", id=2, at=(-.55, -5.4, 0), scale=.5), dict(model="normal/pawn", id=2, at=(.3, -5.0, 0), scale=.5)]),
    "war_tall": flat(size=TALL, key=(-.6, -.8, .8), rim=(.8, .8, .4), actors=[
        dict(model="eldritch/king_archer", id=3, move=("skill", .5), at=(0, 3, -2.6), scale=1.72, turn=-4, hero=1.2),
        dict(model="aether/king_fighter", id=4, move=("attack", .22), at=(1.85, 1, -3.4), scale=1.45, turn=-38, hero=1.2),
        dict(model="dragon/king_fighter", id=2, move=("idle", .5), at=(-1.85, .5, -3.7), scale=1.42, turn=16, hero=1.22),
        dict(model="iron/king_fighter", id=1, move=("attack", .20), at=(.05, -3, -5.3), scale=1.55, turn=-8, hero=1.25)]),
    # One for each deck: the piece it is about.
    "technology_advancing": low(.29, 1.41, 2.35, key=(-.55, -1, .62), rim=(.9, .8, .3), actors=[
        dict(model="iron/bishop_archer", id=1, move=("attack", .15), at=(0, 0, 0), turn=30, hero=1.25)]),
    "stim_mania": low(.36, 1.6, 2.55, roll=-4, key=(-.6, -1, .55), rim=(.9, .7, .2), actors=[
        dict(model="iron/queen_fighter", id=1, move=("attack", .12), at=(0, 0, 0), turn=4, hero=1.2)]),
    "helling_spawner": low(.69, 1.09, 4.2, key=(-.6, -.9, .7), rim=(.6, .9, .4), actors=[
        dict(model="eldritch/queen_supporter", id=1, move=("idle", .5), at=(0, .4, 0), turn=22),
        dict(model="special/helling", id=2, move=("idle", .3), at=(-.62, -2.3, 0), turn=30, scale=.9),
        dict(model="special/helling", id=2, move=("attack", .2), at=(.8, -2.0, 0), turn=10, scale=.9)]),
    "the_virus": low(.5, 1.43, 2.65, key=(-.55, -.9, .7), rim=(.5, .9, .4), actors=[
        dict(model="eldritch/bishop_fighter", id=1, move=("idle", .5), at=(0, 0, 0), turn=18, hero=1.25)]),
    "wings_and_claws": low(.4, 1.5, 4.6, key=(-.7, -.8, .8), rim=(.9, .75, .2), actors=[
        dict(model="special/dragon", id=1, move=("idle", .5), at=(0, .5, 0), turn=30)]),
    "the_eye_and_the_dragon_fist": low(.4, 1.52, 2.9, key=(-.6, -.9, .6), rim=(.8, .8, .3), actors=[
        dict(model="special/dragoneye", id=1, move=("idle", .5), at=(0, 0, 0), turn=16, hero=1.2)]),
    "megamech_assembly": low(.58, 1.63, 5.0, key=(-.8, -.6, .75), rim=(.9, .7, .3), actors=
        mech(0, 1.0, 0, 1.0, 24, id=1)),
    "scrap_evolution": low(.24, 1.49, 2.65, key=(-.6, -.9, .7), rim=(.8, .8, .3), actors=[
        dict(model="aether/queen_fighter", id=1, move=("idle", .5), at=(0, 0, 0), turn=20, hero=1.2),
        dict(model="special/scrap", id=2, plinth=True, at=(-.95, -.6, 1.75), scale=.55, turn=40, tilt=35),
        dict(model="special/scrap", id=2, plinth=True, at=(1.05, .5, 2.35), scale=.6, turn=200, tilt=-50),
        dict(model="special/scrap", id=2, plinth=True, at=(-.75, .6, 2.55), scale=.45, turn=120, tilt=70)]),
    # The four Kings side by side and a Pawn, for "one Pawn, four shadows".
    "cast": dict(size=(3600, 1200), eye=(5, -40, 1.5), look=(5, 0, 1.5), lens=36 * 40 / 15, key=(-.7, -.6, .7), rim=(.8, .7, .3), actors=[
        dict(model="iron/king_fighter", id=1, move=("attack", .20), at=(0, 0, 0), turn=-20, hero=1.25),
        dict(model="eldritch/king_archer", id=2, move=("skill", .5), at=(3, 0, 0), hero=1.22),
        dict(model="dragon/king_fighter", id=3, move=("idle", .5), at=(6, 0, 0), hero=1.22),
        dict(model="aether/king_fighter", id=4, move=("attack", .22), at=(9, 0, 0), turn=-15, hero=1.2),
        dict(model="normal/pawn", id=5, at=(11.5, 0, 0), scale=1.2, plinth=True)]),
}
