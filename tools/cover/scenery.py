"""Things that only stand on the cover pictures."""
import aether
import eldritch
from hero import *

THEMES = {"eye": "eldritch", "engine": "aether"}


def eye(k):
    """An eye as big as a house, 2 wide, that looks along -Y out of torn flesh."""
    k.voxel, k.budget = .010, 4000
    k.ball(1, (0, 0, 0), "Eye")
    with k.fine():
        k.ball(.56, (0, -.56, 0), "EldGlow", s=(1, .86, 1))
        k.ball(.50, (0, -.76, 0), "Dark", s=(.20, .70, .92))
    dice = random.Random(4)
    for up in (1, -1):
        for layer in range(3):  # folds of the lids, one behind the other
            q, deep = 1.06 + layer * .17, -.40 + layer * .22
            open_ = (.60 if up > 0 else .52) + layer * .16
            pts = [(math.cos(a) * q * 1.12, deep - .52 * math.sin(a), up * math.sin(a) * q * open_ - .05) for a in (math.pi * i / 16 for i in range(17))]
            k.tube(pts, [(.05 + .15 * math.sin(math.pi * i / 16)) * (1 + .12 * math.sin(i * 2.3 + layer)) for i in range(17)], ("EldMain", "EldFlesh", "EldMain")[layer], 18)
        for i in range(9):  # lashes of bone
            a = math.pi * (i + .9) / 10.8
            p = Vector((math.cos(a) * 1.16, -.42 - .52 * math.sin(a), up * math.sin(a) * .70 - .05))
            eldritch.spike(k, p, (math.cos(a) * .8, -.55, up * (.4 + math.sin(a))), .34 + .16 * math.sin(a) + dice.uniform(0, .08), .055, "Bone")
    for i in range(22):  # roots that hold it
        a = math.tau * i / 22 + dice.uniform(-.1, .1)
        c, s = math.cos(a), math.sin(a)
        w = dice.uniform(-.5, .5)
        k.tube([(c * .9, .25, s * .8), (c * 1.5, .15, s * 1.15), (c * 2.0 - s * w * .4, .35, s * 1.55 + c * w * .4), (c * 2.6 - s * w, .7, s * 2.0 + c * w)], [.24, .20, .13, .02], ("EldMain", "EldDeep", "EldFlesh")[i % 3], 16)


ALL = {"eye": eye}
