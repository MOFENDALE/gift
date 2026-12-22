"""Chase the tuft, glance back and gather the hind feet before shuffling home."""

from copy import deepcopy
from functools import lru_cache
from types import FunctionType

import numpy as np

from driver import body56, head56, produce, shadow, stand, tail
from stage import limb

from chart import key  # isort: skip

clips = {"chase": (252, "stand", "stand")}

# Longitudinal order: far hind, far fore, near hind, near fore.
# Timings include the last loaded frame and first flat frame.
STEPS = (
    ((184, 196, 635, 597, 49), (210, 222, 533, 604, 38)),
    ((175, 187, 900, 600, 36), (200, 212, 761, 597, 39)),
    ((171, 183, 542, 640, 39), (197, 209, 389, 635, 51)),
    ((188, 199, 753, 642, 52), (213, 226, 661, 643, 41)),
)


def home(f, p, base_hem):
    # Look up to the viewer, gather at the haunch and step backwards.
    x, y, c, d, p.load, p.hem = key(
        f,
        (161, 689, 442, 870, 463, 0.09, 0),
        (167, 686, 446, 875, 456, 0.18, -1),
        (172, 677, 454, 866, 467, 0.51, 2),
        (180, 629, 426, 835, 438, 0.08, -4),
        (186, 594, 445, 803, 454, 0.42, 4),
        (192, 561, 416, 773, 432, 0.06, -2),
        (198, 529, 442, 751, 459, 0.42, 5),
        (205, 477, 411, 712, 427, 0.04, -5),
        (212, 438, 439, 677, 451, 0.36, 3),
        (218, 410, 420, 650, 436, 0.14, -2),
        (224, 398, 442, 641, 455, 0.38, 5),
        (229, 398, 435, 642, 459, 0.37, -3),
        (237, 404, 431, 654, 441, 0.07, 2),
        (244, 403, 434, 651, 447, 0.11, 0),
        (251, 403, 433, 651, 445, 0.08, base_hem),
    )
    p.hip[:] = (x, y)
    p.chest[:] = (c, d)
    p.root[:] = (x - 25, y - 12)
    dx, dy, yaw, tilt, jaw = key(
        f,
        (161, 15, -132, -1, -11, 0.75),
        (166, 19, -139, -0.87, -8, 0.54),
        (173, 35, -152, -0.14, 1, 0.35),
        (179, 42, -156, 0.18, 7, 0.48),
        (188, 33, -135, 0.32, 5, 0.82),
        (198, 30, -138, 0.19, -3, 0.72),
        (207, 32, -140, 0.31, 4, 0.86),
        (217, 36, -144, 0.42, 1, 0.71),
        (226, 31, -135, 0.56, -3, 0.6),
        (232, 41, -140, 0.81, -4, 0.82),
        (239, 50, -150, 1, 2, 0.98),
        (246, 47, -143, 1, 0, 0.91),
        (251, 47, -144, 1, 0, 0.91),
    )
    gx, gy, p.lid, p.ear = key(
        f,
        (161, -0.62, 0, 0, 0),
        (165, 0.49, -0.28, 0, 8),
        (170, 0.14, -0.22, 0.04, 12),
        (175, 0, 0, 0, -3),
        (184, -0.18, 0.11, 0, 5),
        (193, -0.31, 0.39, 0, -2),
        (204, -0.2, 0.23, 0, 5),
        (215, 0.13, 0, 0, 1),
        (223, 0.56, -0.13, 0, -5),
        (228, 0.43, -0.1, 1, -3),
        (230, 0.32, -0.1, 0.95, -2),
        (235, 0.16, 0, 0, 4),
        (241, 0, 0, 0, -2),
        (251, 0, 0, 0, 0),
    )
    p.face[:] = (c + dx, d + dy, yaw, tilt, gx, gy, jaw)
    p.fan = np.array(
        [
            key(
                f - delay,
                (161, 0),
                (171, -0.65),
                (182, 0.64),
                (193, -0.18),
                (204, 0.52),
                (216, -0.22),
                (226, 0.44),
                (238, -0.16),
                (246, 0),
            )[0]
            for delay in (0, 1, 2, 4, 5)
        ]
    )
    p.wag = p.fan[0]
    for i, steps in enumerate(STEPS):
        src = p.feet[i][0]
        for a, b, x, y, h in steps:
            if f <= a:
                break
            u = min(1, (f - a) / (b - a))
            z = np.sin(np.pi * u) ** 1.55 if u < 1 else 0.0
            src = src + (np.array((x, y)) - src) * (u * u * (3 - 2 * u))
            p.feet[i] = (src - np.array((0, h * z)), z)


@lru_cache(1)
def plan():
    frames = []
    base_hem = stand().hem
    for f in range(clips["chase"][0]):
        p = produce.pose("chase", min(f, 161))
        p.frame = f
        p.t = 0
        p.turn = p.yaw = 1.0
        p.phase = np.zeros(4)
        p.contact = np.zeros((4, 2))
        if f < 162:
            # Tuck the chin through the crest. The upper ear used to leave
            # the stage at F101-103. Keep the full flight and every toe axis.
            if 93 < f < 111:
                p.face[1] += 18 * np.sin(np.pi * (f - 93) / 18) ** 2
            p.load, p.hem = key(
                f,
                (0, 0.08, base_hem),
                (39, 0.15, 4),
                (68, 0.42, -9),
                (82, 0.28, 0),
                (91, 0.93, -7),
                (99, 0, 18),
                (107, 0.01, -8),
                (114, 0.9, -12),
                (121, 0.76, 9),
                (128, 0.21, 0),
                (147, 0.11, 6),
                (161, 0.09, 0),
            )
        else:
            p.f = 0
            home(f, p, base_hem)
        p.ground = np.array([pt[1] for pt, z in p.feet])
        frames.append(p)
    for i in range(4):
        a = 0
        for b, p in enumerate(frames):
            if p.feet[i][1]:
                continue
            if b - a > 1:
                for t in range(a + 1, b):
                    u = (t - a) / (b - a)
                    q = frames[t]
                    q.phase[i] = u
                    q.ground[i] = frames[a].ground[i] + (
                        p.ground[i] - frames[a].ground[i]
                    ) * u * u * (3 - 2 * u)
                for j in range(4):
                    frames[a - j].contact[i, 0] = 1 - j / 4
                    frames[b + j].contact[i, 1] = 1 - j / 4
            a = b
    return frames


def pose(name, f):
    if not 0 <= f < clips[name][0]:
        raise IndexError(f)
    return deepcopy(plan()[f])


def plume(img, p):
    # Retain the actual spatial bend of the final chased tuft through the glance.
    if not 161 < p.frame < 179:
        tail.brush(img, p)
        return

    def unwind(q):
        last = plan()[161]
        t = np.clip(
            (p.frame - 161 - 4 * np.linspace(0, 1, len(tail.T) + 1)[:, None]) / 13, 0, 1
        )
        old = tail.spine(last)
        old[:, :2] += q.hip - last.hip
        return old + (tail.spine(q) - old) * (t * t * (3 - 2 * t))

    fn = tail.brush
    FunctionType(fn.__code__, dict(fn.__globals__, spine=unwind))(img, p)


def layer(img, p, lab=False):
    airy = min(z for xy, z in p.feet)
    shadow(
        img,
        (p.hip[0] + p.chest[0]) / 2,
        609,
        308 - 60 * airy,
        45 - 12 * airy,
        0.17 - 0.07 * airy,
    )
    for i, (pt, h) in enumerate(p.feet):
        shadow(img, pt[0], p.ground[i], 72 + 17 * h, 13 + 16 * h, 0.38 - 0.32 * h)
    if 54 <= p.frame <= 126:
        end = tail.spine(p)[57:, :2]
        weight = np.clip((end[:, 1].max() - 526) / 108, 0, 1)
        shadow(img, end[:, 0].mean(), 674, 93, 12 + 24 * (1 - weight), 0.24 * weight**2)
    close = 58 <= p.frame <= 124
    if not close:
        plume(img, p)
    for i in (0, 2, 1):
        limb(img, p, i)
    if close:
        plume(img, p)
    body56.trunk(img, p)
    limb(img, p, 3)
    if not lab:
        head56.face(img, p)
    return img
