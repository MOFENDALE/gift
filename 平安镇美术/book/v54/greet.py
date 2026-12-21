"""金绣向收信人拜年。30 fps, 1280×720 before the centred perspective pass."""

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1] / "v53"))
import life
from chart import key

COUNT = 300
CENTRE = np.array([640.0, 360.0])
# Far hind, far fore, near hind, near fore. Lift, land, fraction of travel,
# height off the floor and independent amount of wrist flexion.
# fmt: off
STEPS = (
    ((31, 45, .28, 25, .51), (69, 83, 1., 30, .53)),
    ((40, 55, .59, 37, .55), (79, 94, 1., 38, .58)),
    ((50, 64, .59, 32, .56), (89, 102, 1., 23, .44)),
    ((59, 75, .68, 42, .63), (98, 112, 1., 26, .46)),
)
TRAVEL = ((0, 0), (29, 0), (39, .055), (56, .285), (78, .61), (97, .88), (112, 1))
# Offset in the 01 drawing. Pelvis and sternum have distinct contact beats.
TORSO = (
    (0,0,0,0,0), (15,-1,-2,2,-5), (25,-3,0,0,-2), (32,-6,5,-3,6),
    (39,0,-5,1,1), (46,4,4,6,-7), (49,3,6,5,-6), (57,-3,-6,-3,7),
    (65,-4,4,-5,-6), (68,-3,6,-4,-8), (77,2,-6,4,8),
    (85,5,5,6,-6), (88,4,6,4,-8), (96,-2,-5,-1,7),
    (103,-1,3,-4,-4), (106,1,5,-3,-5), (115,6,2,4,7), (122,0,0,1,1),
    (132,-5,2,-3,-9), (140,-7,4,-2,-5), (150,-10,15,6,26),
    (161,-7,29,14,55), (167,-5,31,15,60), (176,-6,28,14,57),
    (187,-6,5,4,13), (195,-3,-4,2,-10), (201,-1,2,3,-7),
    (210,1,1,4,-1), (222,0,-2,4,-5), (236,-2,2,2,4),
    (250,0,0,0,0), (265,1,-2,2,-5), (287,0,1,0,1), (299,0,0,0,0),
)
# Offset, tilt and jaw. The chin settles after the forepaws and after the bow.
HEAD = (
    (0,0,4,1,.68), (9,0,4,1,.68), (18,3,-9,-3.5,.54),
    (25,2,-8,-4,.85), (33,-1,7,1,.96), (41,5,3,2,.96),
    (49,9,-9,3,.88), (59,1,7,-1,.97), (69,-3,-8,-3,.93),
    (79,7,9,1,.98), (89,10,-9,3,.9), (98,3,7,.3,.94),
    (108,0,-5,-2,.95), (117,10,10,.5,.85), (124,8,2,.4,.66),
    (134,-3,-16,-3,.55), (140,-2,-14,-2,.52), (149,6,14,2,.43),
    (161,26,75,9,.32), (169,34,90,11,.3), (176,33,88,10.5,.33),
    (184,24,55,6,.57), (193,9,-5,-2,.95), (198,4,-19,-5,1),
    (205,3,-11,-4,1), (214,8,-3,-2,.96), (223,10,-9,-4.5,1),
    (238,5,6,1,.95), (252,0,0,0,.91), (268,1,-3,0,.89),
    (289,0,1,0,.91), (299,0,0,0,.91),
)
EYES = (
    (0,.46,.34), (7,.46,.34), (12,-.17,-.16), (24,-.15,-.12),
    (31,-.12,.06), (74,-.12,.06), (79,-.15,-.1), (114,-.15,-.1),
    (122,-.19,-.17), (139,-.19,-.17), (148,-.12,.54), (157,0,.76),
    (172,0,.76), (183,-.12,-.22), (203,-.15,-.17), (215,-.12,-.08),
    (241,-.12,-.08), (250,0,0), (299,0,0),
)
EAR = (
    (0,0), (4,0), (8,12), (13,1), (18,6), (24,3), (31,-3), (37,5),
    (47,-2), (53,4), (60,-2), (70,1), (77,-3), (84,3), (94,-1),
    (110,1), (118,-6), (123,3), (127,0), (134,7), (145,4), (153,-2),
    (166,-8), (177,-7), (189,2), (197,10), (204,1), (209,5),
    (219,1), (229,-4), (239,2), (246,0), (269,0), (273,5), (280,0),
)
LID = (
    (0,0), (12,0), (15,1), (16,1), (21,0),
    (113,0), (117,1), (118,1), (123,0),
    (153,0), (158,.23), (165,1), (174,1), (179,.62), (186,0),
    (211,0), (217,1), (224,1), (231,0),
    (261,0), (264,1), (266,1), (272,0),
)
WAG = (
    (0,0), (7,0), (21,.18), (31,-.12), (45,.24), (63,-.14),
    (83,.3), (99,-.17), (116,.27), (126,.06), (140,.32),
    (160,-.19), (175,-.13), (194,.54), (207,-.12), (223,.44),
    (240,-.04), (254,.08), (274,.04), (291,0),
)
# fmt: on


def _step(f, i, stand, scale):
    # Land in screen space and invert the camera for each supporting paw.
    origin = CENTRE + 0.84 * (stand - [96, 30] - CENTRE)
    ground = origin
    h = lift = reach = 0.0
    for start, end, at, height, bend in STEPS[i]:
        if f <= start:
            break
        target = stand if at == 1 else origin + at * (stand - origin)
        if f >= end:
            ground = target
            continue
        u = (f - start) / (end - start)
        s = np.sin(np.pi * u)
        ground = ground + (target - ground) * (u * u * (3 - 2 * u))
        h = bend * s * s
        lift = height * s * s
        reach = (2 * u - 1) * s * s * (22 if i % 2 else 14)
        break
    x, y = CENTRE + (ground - CENTRE) / scale
    return (np.array([x + reach, y - lift]), h), y


def pose(f):
    if not 0 <= f < COUNT:
        raise IndexError(f)
    p = life.pose("idle", 0)
    t = float(key(f, *TRAVEL)[0]) if f < 112 else 1.0
    p.scale = 1.0 - 0.16 * (1 - t)
    p.feet, p.ground = map(
        list, zip(*(_step(f, i, pt, p.scale) for i, (pt, _) in enumerate(p.feet)))
    )
    p.mood = "thanks" if 211 <= f <= 231 else "blink"
    if f == COUNT - 1:
        return p
    drift = (t - 1) * np.array([96, 30])
    hx, hy, cx, cy = key(f, *TORSO)
    p.hip += drift + [hx, hy]
    p.root = p.hip + [-25, -12]
    p.chest += drift + [cx, cy]
    dx, dy, roll, jaw = key(f, *HEAD)
    p.face[:2] += drift + [dx, dy]
    p.face[3:] = [roll, *key(f, *EYES), jaw]
    p.lid = float(np.clip(key(f, *LID)[0], 0, 1))
    p.ear = key(f, *EAR)[0]
    p.fan = np.array([key(f - d, *WAG)[0] for d in (0, 1, 2, 3, 5)])
    p.wag = p.fan[0]
    p.hem = 0.35 * (key(f - 4, *TORSO)[3] - cy)
    return p


def anchor(p):
    """Ear clasp in the final 1280×720 screen, clockwise degrees from vertical."""
    x, y, a = life.anchor(p)
    return [640 + p.scale * (x - 640), 360 + p.scale * (y - 360), a]


def _check():
    poses = [pose(f) for f in range(COUNT)]
    scales = np.array([p.scale for p in poses])
    assert scales[0] == 0.84 and scales[-1] == 1 and np.all(np.diff(scales) >= 0)
    assert all(p.f == 0 and p.face[2] == 1 and 0 <= p.lid <= 1 for p in poses)
    assert all(np.max(np.abs(p.fan)) <= 1 for p in poses)
    assert np.isfinite([anchor(p) for p in poses]).all()
    contact = np.array([[h == 0 for _, h in p.feet] for p in poses])
    assert contact.sum(axis=1).min() >= 2
    assert np.all(contact[:, ::2].any(axis=1) & contact[:, 1::2].any(axis=1))
    feet = np.array([[pt for pt, _ in p.feet] for p in poses])
    assert np.array_equal(feet[:, :, 1] == np.array([p.ground for p in poses]), contact)
    screen = CENTRE + (feet - CENTRE) * scales[:, None, None]
    delta = np.linalg.norm(np.diff(screen, axis=0), axis=2)
    drift = delta[contact[1:] & contact[:-1]].max()
    assert drift < 1e-9, drift
    for i, steps in enumerate(STEPS):
        land = np.flatnonzero(contact[1:, i] & ~contact[:-1, i]) + 1
        assert list(land) == [step[1] for step in steps]
    neutral = life.pose("idle", 0)
    for k, v in vars(neutral).items():
        if k != "feet":
            np.testing.assert_array_equal(getattr(poses[-1], k), v)
    np.testing.assert_array_equal(feet[-1], [pt for pt, _ in neutral.feet])
    assert anchor(poses[-1]) == life.anchor(neutral)
    print(
        f"{COUNT} frames, {contact.sum()} planted paw samples, max drift {drift:.3g} px"
    )


if __name__ == "__main__":
    _check()
