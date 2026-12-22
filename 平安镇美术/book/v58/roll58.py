"""金绣侧卧、露腹及两种触摸。画面为 1280 × 720 设计坐标。"""

import numpy as np

import driver
import rest58

from chart import key as at  # isort: skip
from rolls.under import coat, limb, ribs

clips = {
    "snuggle": (60, "down", "side"),
    "bellyup": (72, "side", "belly"),
    "curlback": (72, "belly", "side"),
    "lieback": (60, "side", "down"),
    "siderub": (48, "side", "side"),
    "bellyrub": (60, "belly", "belly"),
}


def ease(f, a, b):
    t = np.clip((f - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def anchors(p):
    from catalog import track

    # Start on exactly the pins used by settle. The lower bell is on the
    # pillow side, the cloth fastening rolls out of sight with the saddle.
    a, b, c = track("settle", p)[4]
    if p.d:
        x, y, _, r = p.face[:4]
        co, si = np.cos(np.radians(r)), np.sin(np.radians(r))
        near = [
            x - 166 * co - 12 * si,
            y - 166 * si + 12 * co,
            27,
            0.49,
            1 - ease(p.up, 0.12, 0.28),
        ]
        tilt = ease(p.d, 0, 0.48)
        a = [float(v + (w - v) * tilt) for v, w in zip(a, near)]
        b[4] = 0.0
        target = [
            p.hip[0] + 82,
            p.hip[1] - 57 - 75 * p.up,
            -7,
            0.74,
            1 - ease(p.up, 0.01, 0.19),
        ]
        c = [float(v + (w - v) * p.d) for v, w in zip(c, target)]
    p.slots = [a, b, c]
    return p


def pose(key, f):
    n = clips[key][0]
    if not 0 <= f < n:
        raise IndexError((key, f))
    p = rest58.resting("down")
    # Keep the V56 walk clock parked, including the last frames of lieback.
    p.t = 0
    p.local = f
    p.mood = "pet"
    p.d = 0.0
    p.up = 0.0
    t = 59
    if key == "snuggle":
        t = f
    if key == "lieback":
        t = at(f, (2, 59), (15, 38), (29, 26), (43, 14), (56, 0))[0]
    p.d = d = ease(t, 6, 44)
    if t <= 2:
        return anchors(p)
    p.face[:] = at(
        t,
        (2, *p.face),
        (13, 773, 406, 1, 9, -0.32, 0.15, 0.11),
        (23, 790, 403, 1, 22, -0.42, 0.2, 0.16),
        (41, 815, 448, 1, 51, -0.26, 0.28, 0.05),
        (53, 815, 442, 1, 49, -0.24, 0.16, 0.05),
    )
    p.nest = at(t, (2, 1), (13, 0), (31, 0.15), (41, 0.92), (54, 0.74))[0]
    p.lid = at(t, (2, 0), (14, 0.15), (30, 0.42), (38, 1), (43, 1), (54, 0.18))[0]
    p.ear = at(t, (2, -6), (13, 3), (24, -9), (40, -14), (46, -4), (55, -7))[0]
    hip = ease(t, 17, 45)
    p.hip += hip * np.array([19, -29])
    p.chest += d * np.array([15, -14])
    p.load -= 0.36 * d
    p.fan += np.array([1.5, 2.2, 3.9, 4.45, 4.38]) * [
        ease(t, j, j + 28) for j in (19, 21, 23, 25, 27)
    ]
    p.wag = p.fan[0]
    p.fold = hip
    p.ankles = []
    p.hinges = []
    for i, (x, y, angle, flip, turn, dx, dy) in enumerate(
        [
            (546, 613, -9, 0.1, ease(t, 12, 26), 4, 12),
            (975, 617, 9, 0, ease(t, 7, 20), 16, 20),
            (484, 641, 34, 0.37, ease(t, 27, 43), -8, 5),
            (707, 644, 23, 0.01, ease(t, 20, 33), -14, 9),
        ]
    ):
        foot = p.feet[i][0]
        foot += turn * ([x, y] - foot)
        foot[1] -= (13, 22, 16, 21)[i] * np.sin(np.pi * turn) ** 2
        p.ankles.append([*foot, angle * turn, flip * turn, turn * dx, turn * dy])
    if key == "lieback":
        # Return by pushing off the low wrist, head rises after the pelvis.
        rx, ry, r, p.lid = at(
            f,
            (2, 0, 0, 0, 0.18),
            (13, 4, -16, -7, 0.09),
            (28, -16, -24, -9, 0.06),
            (38, -20, 3, -3, 0.14),
            (49, -2, 4, 0, 0.81),
            (55, 0, 0, 0, 0),
        )
        p.face[[0, 1, 3]] += (rx, ry, r)
        p.hip[1] -= 13 * np.sin(np.pi * hip)
        p.fan[2:] -= 0.34 * np.sin(d * np.pi)
    if key == "siderub":
        cheek(p, f)
    if key == "bellyup":
        roll(p, f)
    if key == "curlback":
        t = at(f, (2, 71), (14, 51), (28, 36), (45, 24), (59, 12), (70, 0))[0]
        roll(p, t)
        return_side(p, f)
    if key == "bellyrub":
        roll(p, 71)
        tickle(p, f)
    for i, ankle in enumerate(p.ankles):
        p.feet[i][0][:] = ankle[:2]
    return anchors(p)


def cheek(p, f):
    x, y, r, p.lid, jaw = at(
        f,
        (2, 0, 0, 0, 0.18, 0.05),
        (9, 1, -6, -3, 0.08, 0.09),
        (18, -15, -15, -9, 0.94, 0.2),
        (26, -25, -4, -4, 1, 0.24),
        (31, -20, 6, 2, 1, 0.16),
        (39, -3, 1, 1, 0.49, 0.08),
        (46, 0, 0, 0, 0.18, 0.05),
    )
    p.face[[0, 1, 3]] += (x, y, r)
    p.face[6] = jaw
    p.nest, p.ear, tip = at(
        f,
        (4, 0.74, -7, 0),
        (17, 0.41, -18, 0),
        (24, 0.84, -16, -0.18),
        (32, 1, 1, -0.39),
        (40, 0.74, -8, 0.04),
        (47, 0.74, -7, 0),
    )
    p.fan[3:] += tip
    p.chest[1] += y * 0.47
    p.ankles[3][2] += 9 * (ease(f, 12, 26) - ease(f, 30, 45))


def return_side(p, f):
    x, y, r, p.lid = at(
        f,
        (3, 0, 0, 0, 1),
        (15, 8, 0, 2, 0.83),
        (26, 11, 4, 4, 0.37),
        (41, -15, 12, 7, 0.11),
        (53, -21, -7, 3, 0.06),
        (62, -4, -9, -1, 0.43),
        (69, 0, 0, 0, 0.18),
    )
    p.face[[0, 1, 3]] += (x, y, r)
    draw = ease(f, 5, 22) - ease(f, 23, 42)
    p.hip += np.array([13, 14]) * draw
    p.ankles[2][0] += 67 * draw
    p.ankles[2][1] -= 28 * draw
    p.ankles[0][1] += 51 * draw
    p.ankles[0][2] += 19 * draw
    reach = ease(f, 23, 41) - ease(f, 48, 61)
    p.ankles[3][0] += 45 * reach
    p.ankles[3][2] -= 20 * reach
    p.fan[3:] -= 0.41 * reach


def tickle(p, f):
    press = ease(f, 6, 19) - ease(f, 23, 43)
    kick = ease(f, 14, 26) - ease(f, 26, 42)
    p.chest[1] += 11 * press
    p.hip[1] += 9 * press
    x, r, p.lid, jaw = at(
        f,
        (0, 0, 0, 1, 0.05),
        (12, -3, 0, 0.36, 0.12),
        (23, -15, 5, 0.98, 0.26),
        (35, -8, 2, 1, 0.13),
        (53, 0, 0, 1, 0.05),
    )
    p.face[0] += x
    p.face[3] += r
    p.face[6] = jaw
    p.ear -= 9 * kick
    p.ankles[0][0] += 31 * press
    p.ankles[0][1] += 30 * press
    p.ankles[1][2] -= 15 * kick
    p.ankles[2][0] += 51 * press - 84 * kick
    p.ankles[2][1] -= 62 * kick
    p.ankles[2][2] -= 25 * kick
    p.ankles[3][1] += 28 * press
    p.ankles[3][2] += 21 * press
    p.fan[3:] += 0.34 * (ease(f, 24, 38) - ease(f, 38, 56))


def roll(p, t):
    p.up = ease(t, 8, 60)
    p.face[:] = at(
        t,
        (4, *p.face),
        (17, 821, 382, 1, 36, -0.25, -0.28, 0.21),
        (28, 823, 377, 1, 49, -0.23, -0.4, 0.3),
        (43, 840, 444, 1, 90, -0.13, 0.05, 0.17),
        (50, 839, 422, 1, 84, 0.02, 0.11, 0.08),
        (66, 835, 426, 1, 82, -0.06, 0.08, 0.05),
    )
    p.lid = at(t, (4, 0.18), (17, 0), (27, 0.1), (39, 1), (46, 1), (55, 0.38), (66, 1))[
        0
    ]
    p.nest = at(t, (5, 0.74), (17, 0), (36, 0), (43, 0.95), (56, 0.42))[0]
    p.ear = at(t, (6, -7), (25, 2), (44, -18), (52, 0), (65, -5))[0]
    h = ease(t, 21, 53)
    p.hip += h * np.array([7, -31])
    p.chest += ease(t, 11, 43) * np.array([-42, -57])
    p.fan += np.array([-0.45, 0.21, 0.7, 0.15, 0.2]) * [
        ease(t, j, j + 30) for j in (22, 25, 28, 31, 34)
    ]
    p.wag = p.fan[0]
    p.hinges = [
        (
            *at(
                t,
                (9, 45, 109),
                (22, 26, 101),
                (31, -107, 114),
                (44, -158, 160),
                (60, -151, 163),
            ),
            ease(t, 10, 23),
        ),
        (
            *at(
                t,
                (9, 67, 185),
                (16, 73, 169),
                (24, 102, 108),
                (34, 155, 121),
                (52, 176, 146),
            ),
            ease(t, 11, 20),
        ),
        (
            *at(t, (9, 7, 98), (24, 12, 102), (38, -72, 128), (56, -119, 162)),
            ease(t, 13, 28),
        ),
        (
            *at(
                t,
                (9, 1, 99),
                (18, -19, 101),
                (30, -73, 107),
                (40, -161, 110),
                (55, -198, 115),
            ),
            ease(t, 12, 27),
        ),
    ]
    for i, (x, y, deg, pad, start, end) in enumerate(
        [
            (303, 203, -126, 0.99, 18, 48),
            (580, 225, 163, 1, 11, 44),
            (253, 411, -69, 0.96, 24, 56),
            (612, 409, 121, 0.04, 13, 46),
        ]
    ):
        k = ease(t, start, end)
        arc = np.sin(np.pi * k)
        a, b, r, m = p.ankles[i][:4]
        x = a * (1 - k) + x * k + arc * (-58, -44, -38, -29)[i]
        y = b * (1 - k) + y * k - arc * (26, 31, 6, 2)[i]
        p.ankles[i][:4] = x, y, r * (1 - k) + deg * k, m + (pad - m) * k
        p.feet[i][0][:] = x, y


def layer(img, p, lab=False):
    if not p.d:
        return rest58.layer(img, p, lab)
    driver.shadow(
        img,
        (p.hip[0] + p.chest[0]) / 2,
        609 + 17 * p.fold,
        308,
        45,
        0.17 + 0.06 * p.fold,
    )
    for i, (x, y, *_) in enumerate(p.ankles):
        driver.shadow(
            img,
            x - 37 * p.d,
            p.ground[i] + p.d * (7, 15, 6, 3)[i],
            72,
            13,
            0.38 * (1 - p.up),
        )
    driver.shadow(img, 245, 625, 106, 22, 0.21 * p.fold)
    driver.shadow(img, p.face[0] + 56, 619, 106, 16, 0.25 * p.nest)
    driver.tail.brush(img, p)
    for i in (0, 1):
        limb(img, p, i)
    ribs(img, p)
    limb(img, p, 2)
    coat(img, p)
    limb(img, p, 3)
    if not lab:
        rest58.head(img, p)
    return img
