"""05. Each set of keys is a different body part, not a whole-frame transition."""

from functools import lru_cache
from math import sin

import cv2 as cv
import numpy as np
from paint import Sheet, head, read, rotate
from score import at, beat, smooth
from tone import warm

N = 165


@lru_cache(None)
def part(name):
    r, a, o = read(name)
    # Match side, half turn and foot paintings before exposing a hidden area.
    if name in ("thigh", "arm"):
        r = cv.LUT(
            r,
            np.interp(
                np.arange(256), [0, 20, 50, 100, 180, 255], [0, 8, 24, 60, 122, 214]
            ).astype("u1"),
        )
    elif name in ("kick", "curl", "back"):
        r = cv.LUT(
            r,
            np.interp(
                np.arange(256), [0, 20, 50, 100, 180, 255], [0, 14, 46, 114, 192, 252]
            ).astype("u1"),
        )
    r = warm(r)
    if name == "ivory":
        r = cv.transform(
            r, np.float32([[0.95, 0, 0, 3], [0, 1.08, 0, -43], [0, 0, 1.02, -40]])
        )
    else:
        # Keep C's warm ink, including the soft salmon pads. Only the violet
        # soles change hue: the surrounding red coat stays in the fur ramp.
        red, _, blue = cv.split(r.astype("f"))
        r = cv.transform(
            r, np.float32([[0.82, 0, 0, 35], [0.12, 0.80, 0, 10], [0.09, 0, 0.82, 13]])
        )
        if name in ("kick", "sole"):
            pink = np.clip((blue - 0.39 * red - 2) / 23, 0, 1) * np.clip(
                (red - 17) / 50, 0, 1
            )
            pads = (
                cv.merge((red * 0.78 + 89, red * 0.52 + 25, blue * 0.48 + 47))
                .clip(0, 255)
                .astype("u1")
            )
            r = cv.blendLinear(r, pads, 1 - pink, pink)
    return r, a, o


def sample(name, x, y):
    rgb, _, (l, t) = part(name)
    return cv.remap(
        rgb,
        (x - l).astype("f"),
        (y - t).astype("f"),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )


@lru_cache(1)
def base():
    y, x = np.mgrid[297:712, 141:621].astype("f")
    # The shoulder overlaps the lower cheek. Keep the tucked side tall, and
    # put the pressure on the contact edge, not across the entire belly.
    u = (x - 382) / 227
    v = (y - 497 + u * 18) / 172
    d = np.sqrt(u * u + v * v)
    r = np.minimum(abs(u), 1)

    grain = (
        np.sin(x * 0.54 + y * 0.9) * 0.46
        + np.sin(x * 0.31 - y * 0.48) * 0.48
        + np.sin(x * 0.13 - y * 0.25) * 0.64
    )
    dist = (d - 1) * 177 + grain
    alpha = np.uint8(255 * np.clip(0.6 - dist, 0, 1))
    tx = 385 - 120 * r + 10 * v
    ty = 277 + (v + 1) * 41 + 65 * r**2
    back = sample("back", tx, ty)
    return x, y, u, v, dist, alpha, back


def torso(s, f, strong):
    x, y, u, v, dist, alpha, red = base()
    # Sweep the ivory margin around the ribs. Stagger the near shoulder and
    # the pelvis rather than blinking from one texture to another.
    belly = smooth((f - 44) / 34)
    k = strong * (u * 0.47 + 0.5) + belly * (0.5 - u * 0.47)
    t = (u + 0.06 * (1 - k)) / (0.84 - 0.06 * (1 - k))
    z = (v + 0.09 * k - 0.25 * (1 - k)) / (0.90 - 0.22 * (1 - k))
    # The rolling thigh carries the red flank under it. The softer belly
    # fur gives at the edge, but the marks nearer the ribs barely travel.
    fold = beat(f, 62, 76, 83, 94)
    if fold:
        ridge = (y - 458 - 7.7 * (f - 74) - (x - 215) * 0.26) / 92
        sweep = (
            0.48
            * fold
            * np.maximum(0, 1 - ridge**2) ** 2
            * np.clip((396 - x) / 146, 0, 1)
        )
        t = t - sweep
    a = (t * t + z * z) ** 0.5
    if fold:
        t = t + 0.72 * sweep
    tx = 388 + t * 119
    ty = 453 + z * (111 - 47 * t * t)
    cream = sample("ivory", tx, ty)
    hairy = (
        np.sin(x * 0.43 - y * 0.88) * 0.006
        + np.sin(x * 0.63 - y * 0.65) * 0.004
        + np.sin(x * 0.17 - y * 0.11) * 0.015
        + np.sin(x * 0.14 + y * 0.09) * 0.011
    )
    edge = np.clip((1 + hairy - a) * 65, 0, 1)
    c = cv.blendLinear(red, cream, 1 - edge, edge)
    sh = 0.17 * np.maximum(0, v) ** 2 + 0.36 * np.maximum(
        0, (u * u + v * v - 0.56)
    ) * np.clip((v + 0.8), 0, 1)
    sh += 0.125 * edge * np.clip(a - 0.2, 0, 1) ** 2 + 0.12 * np.maximum(0, u) * edge
    sh += 0.18 * np.maximum(0, 1 - ((t - 0.78) ** 2 + (0.05 - z) ** 2) * 2.4)
    if fold:
        sh += 0.24 * sweep
    c = np.uint8(
        c * (1 - sh[:, :, None] * np.array([0.52, 0.94, 1.15], dtype="f")).clip(0, 1)
    )
    stroke = np.clip(dist + 3.1, 0, 1)
    c = cv.blendLinear(c, np.full_like(c, (88, 24, 18)), 1 - stroke, stroke)
    breath = sin(f * 0.107) * 3
    src = np.array(
        [
            [170, 473],
            [220, 380],
            [345, 330],
            [494, 337],
            [567, 413],
            [600, 522],
            [529, 604],
            [378, 668],
            [248, 643],
            [182, 574],
            [386, 477],
        ],
        "f",
    )
    dst = src.copy()
    dst[:, 0] += (-35 * (1 - belly) + 8 * beat(f, 65, 74, 76, 88)) * (
        1.25 - src[:, 0] / 700
    )
    dst[:, 1] += np.clip((676 - src[:, 1]) / 300, 0, 1) * (15 * (1 - strong) - breath)
    coil = beat(f, 25, 42, 43, 58)
    crest = beat(f, 43, 60, 62, 78)
    settle = beat(f, 65, 77, 79, 98)
    dst[:5, 0] -= np.array([5, 14, 21, 17, 6]) * coil
    dst[1:5, 1] += np.array([0.67, 1, 0.93, 0.48]) * (
        11 * coil - 18 * crest + 11 * settle
    )
    dst[10] += [-12 * (1 - strong) + 5 * crest, 1.3 * breath - 20 * crest + 6 * settle]
    s.paint(c, alpha, src, dst, (141, 297), pad=56)


def tail(s, f):
    x, y, angle = at(
        f,
        (0, 193, 604, 16),
        (14, 193, 604, 10),
        (22, 193, 604, 11),
        (36, 191, 605, 14),
        (51, 194, 615, 3),
        (67, 229, 619, -7),
        (83, 257, 619, -3),
        (91, 249, 619, 7),
        (108, 247, 619, 4),
        (125, 247, 619, 0),
        (139, 247, 619, 5),
        (164, 247, 619, 2),
    )
    src = np.array(
        (
            (7, 651),
            (59, 608),
            (120, 595),
            (200, 611),
            (234, 650),
            (173, 710),
            (96, 731),
            (46, 689),
        )
    )
    dst = rotate(src - (210, 636), angle) + [x, y]
    flick = at(
        f,
        (0, -4),
        (14, 6),
        (30, -8),
        (43, -22),
        (58, 2),
        (77, -3),
        (89, -27),
        (109, 3),
        (132, -12),
        (156, 0),
        (164, 1),
    )
    dst[[0, 1, 7], 1] += flick
    s.layer(part("tail"), src, dst, pad=24)


def kick(s, f):
    x, y, angle, wide = at(
        f,
        (0, 201, 495, -66, 0.75),
        (36, 201, 495, -67, 0.75),
        (45, 191, 498, -60, 0.76),
        (54, 164, 440, -23, 0.83),
        (61, 158, 379, -16, 0.90),
        (69, 182, 312, -7, 1),
        (75, 196, 308, -1, 1),
        (86, 212, 350, 4, 0.95),
        (98, 209, 346, 1, 0.95),
        (118, 208, 351, -2, 0.97),
        (129, 199, 334, -5, 1),
        (143, 207, 349, 2, 0.95),
        (164, 209, 348, 3, 0.95),
    )
    src = np.array(
        (
            (163, 320),
            (198, 293),
            (234, 324),
            (274, 381),
            (264, 420),
            (221, 536),
            (183, 477),
            (186, 402),
            (204, 350),
        )
    )
    rot = rotate((src - (204, 350)) * [wide, 1], angle)
    dst = rot + [x, y]
    dst[5] = [289 + min(0, x - 205) * 0.25, 524 + 55 * (1 - smooth((f - 47) / 26))]
    dst[4:7] = dst[4:7] * 0.7 + np.array([[276, 455], [282, 530], [218, 481]]) * 0.3
    # The first flex is in the buried knee, the foot is the last to uncurl.
    tuck = beat(f, 34, 51, 55, 71)
    dst[3:5] += [18 * tuck, -9 * tuck]
    dst[7] += [9 * tuck, -6 * tuck]
    # Flexion starts in the hock. The raised pads face out as the toes recoil.
    fold = smooth((f - 58) / 21)
    flex = beat(f, 60, 70, 74, 90) + 0.4 * beat(f, 108, 125, 129, 145)
    dst += (
        np.array(
            [
                [-18, 15],
                [-24, 9],
                [-33, 0],
                [1, -7],
                [19, 2],
                [0, 0],
                [19, 2],
                [10, 8],
                [-24, 9],
            ]
        )
        * fold
    )
    dst[[0, 1, 2, 8], 0] -= 14 * flex
    s.layer(part("kick"), src, dst, pad=39)


def thigh(s, f):
    x, y, angle = at(
        f,
        (0, 269, 668, -10),
        (37, 269, 668, -10),
        (47, 268, 674, -8),
        (54, 265, 675, -7),
        (61, 250, 662, 1),
        (69, 212, 574, 40),
        (74, 209, 544, 62),
        (79, 227, 558, 80),
        (88, 245, 603, 95),
        (99, 241, 592, 93),
        (113, 232, 589, 89),
        (127, 245, 583, 87),
        (140, 237, 591, 91),
        (164, 235, 590, 91),
    )
    src = np.array(
        (
            (90, 498),
            (122, 414),
            (208, 376),
            (270, 428),
            (236, 519),
            (197, 567),
            (259, 612),
            (274, 654),
            (225, 673),
            (163, 644),
            (112, 612),
            (118, 568),
            (158, 548),
            (219, 641),
        )
    )
    # Establish the ankle, then close the knee over it as the pads turn into view.
    k = smooth((f - 52) / 30)
    dst = rotate((src - [220, 644]) * [0.94 - 0.18 * k, 0.91 - 0.24 * k], angle) + [
        x,
        y,
    ]
    dst += (
        np.array(
            [
                [-4, 19],
                [0, 30],
                [10, 20],
                [-2, 3],
                [3, 6],
                [0, 3],
                [0, 0],
                [0, 0],
                [0, 0],
                [0, 7],
                [2, 18],
                [0, 20],
                [8, 16],
                [0, 1],
            ]
        )
        * k
    )
    load = beat(f, 45, 58, 61, 77)
    dst[:5] += [33 * load, -16 * load]
    dst[1:4] += [8 * load, -12 * load]
    hip = at(
        f,
        (0, 207, 493),
        (42, 213, 497),
        (61, 245, 520),
        (71, 243, 554),
        (77, 254, 571),
        (90, 284, 611),
        (164, 282, 605),
    )
    # Fold the hip underneath the thigh instead of planting a round cap over the flank.
    tuck = smooth((f - 58) / 17)
    bend = beat(f, 59, 67, 73, 82)
    dst[:5] += np.array([[-7, 2], [-20, 2], [-32, 8], [-18, 5], [-3, 3]]) * bend
    root = tuple(
        map(
            float,
            (1 - tuck) * np.array(hip)
            + tuck * (0.60 * dst[12] + 0.40 * dst[2] + [0, 14]),
        )
    )
    link(
        s,
        0.78 * dst[12] + 0.22 * dst[2],
        root,
        (40 - 9 * tuck, 52 + 12 * k - 27 * tuck),
        0.96,
    )
    s.layer(part("thigh"), src, dst, pad=44, depth=0.25)
    t = smooth((f - 64) / 20)
    if t:
        src = np.array(
            (
                (210, 597),
                (229, 556),
                (255, 555),
                (273, 565),
                (282, 604),
                (273, 655),
                (229, 636),
                (210, 620),
                (244, 609),
            )
        )
        off = rotate(
            (src - [247, 606]) * [0.07 + 0.83 * t, 0.68 + 0.13 * t], (angle - 84) * 0.75
        )
        dst = off + [x - 7 + 19 * t, y + 2]
        s.layer(part("sole"), src, dst, pad=16)


def link(s, elbow, shoulder, radius, tone):
    # The elbow is behind the muzzle in the original. Complete the humerus
    # from the same red pelt, and let the forearm hide the joint itself.
    ax, ay = map(float, elbow)
    bx, by = shoulder
    r, t = radius
    y, x = np.mgrid[
        min(ay, by) - 80 : max(ay, by) + 80 : 1.0,
        min(ax, bx) - 80 : max(ax, bx) + 80 : 1.0,
    ].astype("f")
    u = x - ax
    v = y - ay
    d = (bx - ax) ** 2 + (by - ay) ** 2
    along = np.clip((u * (bx - ax) + v * (by - ay)) / max(1, d), 0, 1)
    u -= along * (bx - ax)
    v -= along * (by - ay)
    a = np.sqrt(u * u + v * v) / (r + (t - r) * along)
    edge = (
        (a - 1) * r
        + 0.56 * np.sin(x * 0.47 - y * 0.91)
        + 0.54 * np.sin(x * 0.37 - y * 0.43)
    )
    alpha = np.uint8(np.clip(0.55 - edge, 0, 1) * 255)
    fur = sample("thigh", 192 + u * 0.91, 468 + v * 0.68 - 20 * along)
    fur = cv.convertScaleAbs(fur, alpha=tone)
    dark = np.clip(0.90 + 0.07 * along - 0.16 * a**3 - 0.045 * v / r, 0.1, 1)
    ink = np.clip(edge + 2.2, 0, 1) * (0.92 - 0.71 * along**2)
    # The highlight follows the joint, not a stationary screen mask.
    light = np.clip(1 - (u * 0.012) ** 2 - (v * 0.014 + 0.18) ** 2, 0, 1) ** 3
    dark += 0.06 * light
    new = cv.blendLinear(
        (fur * dark[:, :, None]).astype("u1"),
        np.full_like(fur, (95, 27, 25)),
        1 - ink,
        ink,
    )
    box = np.array([[0, 0], [x.shape[1], 0], [0, y.shape[0]], [x.shape[1], y.shape[0]]])
    s.paint(new, alpha, box, box + [x[0, 0], y[0, 0]], pad=2, depth=0.34)


def high(s, f):
    x, y, angle = at(
        f,
        (0, 469, 493, 3),
        (24, 469, 492, 6),
        (35, 463, 506, 8),
        (43, 439, 469, 24),
        (54, 399, 410, 79),
        (61, 420, 327, 116),
        (71, 505, 256, 162),
        (81, 502, 267, 170),
        (100, 497, 274, 166),
        (109, 492, 269, 161),
        (123, 501, 278, 171),
        (164, 495, 274, 168),
    )
    src = np.array(
        (
            (378, 352),
            (428, 333),
            (486, 377),
            (533, 422),
            (554, 476),
            (523, 519),
            (475, 499),
            (463, 458),
            (396, 425),
            (368, 383),
            (514, 478),
        )
    )
    k = beat(f, 36, 53, 58, 74)
    t = smooth((f - 49) / 26)
    scale = 0.93 - 0.15 * k
    offset = rotate((src - [510, 482]) * [scale - 0.1 * t, scale - 0.08 * t], angle)
    offset += np.array((-0.35, 0)) * offset[:, 1:2] * t
    dst = offset + [x, y]
    dst[:3, 1] += np.array([4, 3, 1]) * k
    dst[8:10, 0] += np.array([3, 4]) * t
    shoulder = at(
        f,
        (0, 464, 423),
        (35, 466, 422),
        (50, 480, 390),
        (66, 541, 377),
        (84, 542, 386),
        (164, 544, 386),
    )
    link(s, 0.5 * (dst[8] + dst[1]), shoulder, (42, 60), 1.04)
    s.layer(part("arm"), src, dst, pad=24, depth=0.14)


def low(f):
    x, y, angle = at(
        f,
        (0, 523, 661, 157),
        (26, 522, 662, 159),
        (37, 519, 661, 164),
        (46, 516, 653, 159),
        (57, 510, 537, 102),
        (68, 440, 455, 49),
        (79, 421, 381, 4),
        (87, 430, 393, -2),
        (103, 425, 392, 6),
        (116, 429, 386, 8),
        (137, 425, 389, 3),
        (164, 424, 387, 4),
    )
    src = np.array(
        (
            (444, 329),
            (476, 287),
            (552, 308),
            (605, 341),
            (641, 398),
            (601, 398),
            (555, 417),
            (516, 373),
            (464, 372),
            (480, 337),
        )
    )
    k = beat(f, 40, 56, 63, 77)
    dst = rotate((src - [479, 335]) * (1 - 0.02 * k), angle) + [x, y]
    slack = beat(f, 53, 65, 69, 76)
    dst[3:7] += [-9 * slack, -15 * slack]
    # Tuck the wrist over the ribcage and bring the elbow back to the shoulder.
    clear = beat(f, 55, 65, 65, 74)
    fold = smooth((f - 63) / 18)
    dst += [-52 * clear - 20 * fold, 25 * fold - 10 * clear]
    bend = beat(f, 60, 67, 70, 77)
    dst[3:7] += np.array([[2, -6], [11, -30], [6, -16], [1, -6]]) * bend
    dst[[0, 1, 8, 9]] += np.array([[10, -3], [7, -1], [7, -1], [10, -4]]) * beat(
        f, 65, 69, 72, 78
    )
    dst[2:7] += np.array([[0, 2], [-5, 13], [-10, 24], [-9, 17], [-3, 9]]) * fold
    # Withdraw the elbow from under the chin before the wrist settles back.
    dst[2:7] += np.array([[-10, 1], [-30, -1], [-24, -18], [-16, -5], [-7, 0]]) * beat(
        f, 56, 64, 65, 71
    )
    return src, dst


def frame(f, width):
    s = Sheet(width)
    k = smooth((f - 41) / 27)
    s.shade(436, 677, 614, 91, 0.27)
    s.shade(330, 671, 320, 60, 0.42)
    s.shade(254, 697 - 22 * k, 147, 33, 0.44)
    s.shade(126, 680 + 24 * k, 128, 29, 0.30)
    s.shade(675, 696, 242, 48, 0.38)
    s.shade(645, 703, 162, 28, 0.49 - 0.26 * beat(f, 17, 40, 46, 61))
    s.shade(151, 686, 210, 43, 0.14)
    s.shade(454, 703, 192, 30, 0.47 * (1 - k))
    tail(s, f)
    kick(s, f)
    torso(s, f, k)
    thigh(s, f)
    high(s, f)
    src, dst = low(f)
    shoulder = at(
        f,
        (0, 517, 590),
        (40, 508, 582),
        (54, 515, 555),
        (65, 509, 516),
        (80, 524, 464),
        (164, 518, 456),
    )
    # Bring the elbow in before the wrist curls onto the belly.
    elbow = 0.37 * dst[4] + 0.63 * dst[6]
    elbow += np.array([13, -39]) * beat(f, 58, 67, 75, 81)
    elbow += np.array([8, 26]) * beat(f, 55, 62, 66, 72)
    link(s, elbow, shoulder, (41, 63), 0.96)
    # The chin and curled forearm are clear of one another at F064–066.
    # Swap depth here, before the elbow slips behind the beard.
    if f < 64:
        head(s, f)
    s.layer(part("curl"), src, dst, pad=35, depth=0.22)
    if f >= 64:
        head(s, f)
    return s.rgb
