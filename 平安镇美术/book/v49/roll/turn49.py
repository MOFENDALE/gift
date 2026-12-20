"""V4.9 金绣翻身。F000..164 与上版同拍，回身另排。"""

from copy import copy
from functools import cache
from math import sin

import cv2 as cv
import numpy as np
import studio
from brush import Wash, blend
from motion import FAR, LOWER, NEAR, UPPER, turns
from paint import HEAD, Sheet, face, rotate
from paws import leg
from score import at, beat

N = 270


def head(s, f):
    # fmt: off
    x,y,angle=at(f,(0,660,494,59),(14,660,494,59),(31,665,472,48),(40,671,460,45),(55,685,470,69),
        (69,683,503,95),(75,683,491,91),(85,681,498,86),(99,680,494,85),(117,672,494,82),
        (129,658,499,87),(134,658,496,87),(152,677,493,81),(171,675,496,83),(185,687,498,89),
        (201,691,481,94),(213,694,452,71),(228,677,468,47),(240,665,502,59),
        (247,664,493,57),(258,669,495,61),(269,670,496,62))
    mouth=at(f,(0,.04),(29,.08),(47,.16),(68,.33),(73,.08),(99,.02),(123,.31),(144,.18),(169,.10),(188,.04),(211,.19),(225,.07),(248,.02),(269,0))
    eyes=at(f,(0,.22),(18,.11),(31,.02),(40,.08),(47,1),(55,1),(65,.33),(71,.98),(74,1),(85,.42),(100,.55),(110,.61),(124,.47),(132,.84),(139,1),(145,1),(158,.5),(175,.56),(185,.12),(201,.04),(215,.16),(230,.24),(238,1),(247,1),(261,.7),(269,.74))
    dx,dy=at(f,(0,-7,4),(17,-7,4),(23,-9,-6),(51,-8,-6),(80,-6,0),(114,1,4),(132,4,6),(163,-4,4),(183,4,8),(207,6,8),(237,-5,4),(269,-6,3))
    # fmt: on
    # Unweight the inner corners as the lids settle. Fold into an upward
    # crescent only after the last highlight has disappeared.
    rest = beat(f, 58, 85, 176, 198)
    eyes = eyes * (1 - 0.16 * rest) + rest * 0.16 * beat(f, 119, 135, 144, 157)
    art = np.array(face(mouth, eyes, dx, dy))
    for cx, cy, rx, ry in [(620, 482, 106, 102), (1027, 469, 64, 89)]:
        y0, x0 = cy - ry, cx - rx
        v, u = np.mgrid[y0 : cy + ry, x0 : cx + rx].astype("f")
        t = (u - cx) / rx
        weight = np.clip(1 - t * t, 0, 1) ** 1.5
        center = cy - 72 + 97 * eyes
        # Smooth the eyelid and lift its lash; leave the brow, nose and
        # round amber reflection at their original size.
        inner = t if cx < 900 else -t
        release = rest * inner * 0.29 * (1 - eyes)
        rise = ry * (0.35 * eyes**2 + 0.17 * rest + release) * weight
        line = center - rise
        delta = rise * np.clip(
            np.minimum(
                (v - y0) / (line - y0), (y0 + 2 * ry - v) / (y0 + 2 * ry - line)
            ),
            0,
            1,
        )
        art[y0 : cy + ry, x0 : cx + rx] = cv.remap(art, u, v + delta, cv.INTER_CUBIC)
    src = np.float32(
        [
            (354, 265),
            (411, 136),
            (465, 388),
            (770, 154),
            (834, 94),
            (1035, 92),
            (1118, 246),
            (419, 519),
            (643, 479),
            (825, 363),
            (1008, 452),
            (871, 524),
            (506, 667),
            (1145, 632),
            (829, 779),
            (1078, 778),
            (696, 846),
            (879, 991),
        ]
    )
    xy = src - [765, 515]
    ear = (
        beat(f, 15, 19, 20, 27) + beat(f, 72, 78, 80, 89) + beat(f, 174, 178, 179, 186)
    )
    xy[1] += [-41 * ear, 27 * ear]
    xy[5] += [-29 * ear, 18 * ear]
    turn = beat(f, 29, 58, 66, 89) - beat(f, 185, 211, 226, 246)
    xy[7:12, 0] -= np.array([10, 20, 23, 16, 32]) * turn
    xy[3:5, 0] -= 31 * turn
    xy[17, 0] += (
        33 * beat(f, 48, 63, 66, 74)
        - 17 * beat(f, 70, 75, 76, 85)
        - 32 * beat(f, 201, 221, 229, 241)
    )
    xy[17, 1] -= 118 * (1 - mouth)
    xy[14, 1] -= 53 * (1 - mouth)
    xy = rotate(xy, angle) * 0.51
    xy[5, 1] = min(xy[5, 1], 674 - y)
    xy[13, 1] = min(xy[13, 1], 696 - y)
    s.paint(art, HEAD, src, xy + [x, y], pad=85, depth=0.34)


def tail(s, f):
    _, b = turns(f)
    src = np.float32(
        [
            (7, 651),
            (59, 608),
            (120, 595),
            (200, 611),
            (234, 650),
            (173, 710),
            (96, 731),
            (46, 689),
        ]
    )
    bend = at(
        f,
        (0, 1),
        (23, -5),
        (39, 9),
        (54, 7),
        (81, -5),
        (92, 8),
        (110, 2),
        (140, -2),
        (161, 3),
        (178, 2),
        (198, 12),
        (221, -3),
        (243, 8),
        (269, 3),
    )
    dst = rotate((src - [210, 636]) * [0.94, 0.86], bend) + [200 + 23 * b, 603 + 20 * b]
    flick = (
        beat(f, 37, 49, 50, 63)
        + beat(f, 87, 95, 96, 108)
        + beat(f, 199, 205, 207, 216)
        + beat(f, 240, 246, 247, 265)
    )
    dst[[0, 1, 7], 1] -= np.array([35, 15, 10]) * flick
    s.layer(studio.roll.part("tail"), src, dst, pad=36)


@cache
def trunk():
    contour = "88 550/75 490 107 422 158 404/148 404/202 379 237 402 273 394/261 392/309 403 364 357 425 356/411 353/458 337 509 347 546 374/606 424 604 554 555 611/560 606/538 642 511 654 471 658/482 660/447 677 410 673 376 670/382 675/348 671 323 656 295 654/302 658/253 646 239 671 198 665/203 669/158 668 93 624 88 550"
    m = studio.mask(contour, (730, 650))[300:710, 50:620]
    y, x = np.mgrid[300:710, 50:620].astype("f")
    t = (x - 100) * 0.64
    v = (y - 410 + 0.13 * (x - 150)) * 0.38
    im = studio.warm_base(t, v)
    w = Wash(im, t, v)
    for stroke in (
        "13 34/28 13 49 13 69 12/47 20 36 31 35 38/41 33/37 51 28 61 24 66/32 60/20 87 9 69 13 34",
        "83 43/109 45 125 30 148 32/140 34 137 38 133 41/160 35 169 41 199 33/181 41 145 44 124 52/132 46/108 54 92 54 83 43",
        "103 62/140 68 171 55 215 60/200 63 195 61 184 65/193 65/170 71 136 77 103 62",
        "101 18/122 24 159 -6 191 7/167 7 153 19 125 22/129 18",
        "183 86/209 84 214 80 240 80/224 84 204 93 183 86",
    ):
        w.dab("ff9659", 0.32, stroke, 1.1)
    w.dab(
        "a1261d",
        0.56,
        "15 60/67 95 111 70 140 82/123 82/152 87 165 94 197 87/183 94/226 96 255 86 270 70/279 140/26 140",
        1.5,
    )
    blend(
        im,
        "851c18",
        0.49 * np.clip((v - 63) / 47, 0, 1) + 0.32 * np.clip((36 - t) / 34, 0, 1),
    )
    blend(im, "821912", 0.4 * np.clip((t - 205) / 77, 0, 1))
    return studio.ink_edge(im, m), m


def body(s, f):
    chest, hip = turns(f)
    rise = beat(f, 29, 51, 54, 70) + beat(f, 192, 214, 218, 241)
    recoil = (
        beat(f, 61, 70, 71, 79)
        + 0.42 * beat(f, 77, 84, 85, 92)
        + 0.8 * beat(f, 229, 239, 240, 247)
    )
    breath = 4.4 * sin(0.101 * f + 0.3)
    src = np.float32(
        [
            (91, 528),
            (145, 419),
            (224, 397),
            (296, 399),
            (414, 354),
            (542, 375),
            (580, 524),
            (525, 636),
            (402, 671),
            (300, 656),
            (186, 663),
            (130, 632),
            (235, 521),
            (442, 494),
        ]
    )
    dst = src.copy()
    x, y = src.T
    q = np.clip((x - 154) / 330, 0, 1)
    k = hip + (chest - hip) * q
    dst[:, 0] += (
        41 * (1 - q) + 13 * k + 14 * rise * q - 14 * rise * (1 - q) + 7 * recoil
    )
    dst[:, 1] += np.clip((678 - y) / 235, 0, 1) * (
        19 * (1 - k) - 30 * rise + 19 * recoil - breath * (0.4 + 0.6 * q)
    )
    dst[9, 1] -= 16 * (1 - hip)
    dst[7:11, 1] += np.array([10, 13, 7, 9]) + 10 * recoil
    dst[3, 1] += 6 * hip
    dst[12, 1] += 42 * hip
    dst[13, 1] += 36 * chest - 8 * rise
    s.paint(*trunk(), src, dst, (50, 300), pad=70)
    return src, dst


def frames(f, modes=(False, True), width=1920):
    from drape import drape

    s = Sheet(width)
    a, b = turns(f)
    s.shade(428, 679, 611, 88, 0.26)
    s.shade(335, 672, 340, 56, 0.45)
    s.shade(173, 681, 175, 35, 0.36)
    s.shade(38, 687, 143, 36, 0.26)
    s.shade(
        666,
        700,
        212,
        44,
        0.45 - 0.24 * (beat(f, 20, 39, 49, 66) + beat(f, 198, 213, 218, 239)),
    )
    s.shade(482, 703, 166, 34, 0.46 * (1 - a))
    s.shade(243, 697, 147, 42, 0.31 * (1 - b))
    tail(s, f)
    leg(s, f, FAR, True).show(s)
    src, dst = body(s, f)
    near = leg(s, f, NEAR)
    far = leg(s, f, UPPER, True)
    lower = leg(s, f, LOWER)
    for dressed in modes:
        sheet = copy(s)
        sheet.rgb = s.rgb.copy()
        if dressed:
            drape(sheet, f, src, dst, trunk()[1])
        near.show(sheet)
        far.show(sheet, dressed=dressed)
        lower.show(sheet)
        head(sheet, f)
        lower.show(sheet, over=True)
        yield sheet.rgb


def frame(f, dressed=False, width=1920):
    return next(frames(f, (dressed,), width))
