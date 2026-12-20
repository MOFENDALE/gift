"""Bias the long cloud along the sternum, roll the hem around the ribs."""

from functools import cache

import cv2 as cv
import numpy as np
import robe
from fur import ease
from motion import turns
from score import beat
from silk49 import panel


@cache
def loom():
    y, x = np.mgrid[316:688:0.625, 86:562:0.625].astype("f")
    return x, y


def drape(s, f, src, dst, alpha):
    x, y = loom()
    chest, hip = turns(f)
    lag = beat(f, 53, 75, 77, 98) - beat(f, 195, 225, 228, 245)
    bend = beat(f, 107, 122, 126, 139)
    t = (x - 334) / 184
    q = ease((t + 1) / 2)
    fold = hip + (chest - hip) * q
    # Seam shifts inwards as the shoulder rises. The far side is foreshortened
    # through a greater angle than the section over the breastbone.
    seam = 500 - 85 * fold + 17 * t * t - 22 * t - 9 * lag + 6 * bend * (1 - q)
    bias = (y - seam) / 216
    h = 1.0 - 0.13 * bias**2
    u = (x - 332 + 9 * bias - 12 * lag * bias - 7 * bend * (1 - q)) / (0.535 * h)
    z = bias * (1 + (0.27 - 0.17 * fold) * bias * bias)
    U = 320 + u * (1 + 0.076 * (u / 320) ** 2)
    V = 76 + z * 409 + 23 * (u / 330) ** 2 + 11 * np.sin(0.011 * u + 1) * bias
    width = cv.distanceTransform(np.uint8(alpha > 127), cv.DIST_L2, 5)
    margin = cv.remap(width, x - 50, y - 300, cv.INTER_LINEAR)
    keep = ease((margin - 2) / 2)
    rgb, mask = panel()
    a = cv.remap(mask, U, V, cv.INTER_LINEAR) * keep
    im = cv.remap(rgb, U, V, cv.INTER_CUBIC)
    light = (
        1
        - 0.18 * (u / 350) ** 2
        - 0.21 * ease((y - 547) / 102)
        - 0.22 * ease((118 - V) / 68)
    )
    plane = (src - [86, 316]) * 1.6
    s.paint(
        np.uint8(np.clip(im * light[..., None], 0, 255)),
        np.uint8(a),
        plane,
        dst,
        pad=61,
        depth=0.33,
    )

    # Project the old, original gold-edged cover together with the ivory nap.
    tx = (x - 348) / 0.87 + 392 + 83 * fold
    tx = np.where(tx < 317, 317 + (tx - 317) * 0.59, tx)
    tx = np.minimum(tx, 430 + 0.34 * (tx - 430)).clip(152, 530)
    ty = 959 + (y - seam) / (0.69 - 0.086 * fold)
    ty = np.maximum(ty + 14 - 0.00028 * (tx - 400) ** 2, 798 + 0.34 * (tx - 366))
    ty += (
        42 * ease((ty - 841) / 87) * (1 - fold)
        - 10 * ease((ty - 955) / 57) * fold
        + 24 * ease((x - 464) / 58)
    )
    cloth = cv.remap(robe.a.C, tx, ty, cv.INTER_CUBIC)
    edge = cv.remap(robe.film.CLOTH, tx, ty, cv.INTER_LINEAR)
    neck = (x > 340) & (y < seam - 24) & (cloth[..., 2] > 171)
    cloth[neck | ((x > 357) & (y < seam - 78) & (tx > 414))] = (171, 48, 29)
    edge = np.uint8(edge * ease((ty - 812) / 30 + ease((388 - tx) / 50)))
    s.paint(
        cloth,
        np.uint8(edge * keep * ease((533 - x) / 27)),
        plane,
        dst,
        pad=61,
        depth=0.22,
    )
