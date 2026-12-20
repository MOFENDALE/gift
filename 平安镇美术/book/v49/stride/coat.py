"""Wrap two gold hems around the haunches and a separate ring around the neck."""

from functools import lru_cache
from math import radians, sin

import cv2 as cv
import numpy as np
from brush import path

from .ink import INK, art, blend, fill, paste, patch, uvmap, xygrid
from .motion import beat, fw, point

PERIOD = 1800


@lru_cache(None)
def brocade(collar):
    # A flat repeat. The right4 cloud spiral sits among new pen strokes.
    w = PERIOD
    x, y = xygrid(w, 360)
    z = 2 * np.pi * x / w
    theta = z * 12
    scallop = np.sqrt(0.5 - 0.5 * np.cos(theta) + 0.024)
    bottom = 253 + scallop * 15
    m = np.zeros(x.shape, "uint8")
    red = np.clip(1 - 0.26 * y / 310 + 0.075 * np.cos(theta - 0.85), 0.7, 1)
    a = np.uint8(red[..., None] * [242, 66, 39])

    def edge(h):
        return np.column_stack((np.arange(w), h))

    def stripe(top, bot, col, ink=0):
        points = np.vstack((edge(top), edge(bot)[::-1]))
        fill(a, points, col)
        if ink:
            for yy in top, bot:
                cv.polylines(
                    a,
                    [np.rint(edge(yy) * 8).astype("i")],
                    False,
                    INK,
                    ink,
                    cv.LINE_AA,
                    shift=3,
                )

    b = bottom[0]
    x = x[0]
    teeth = (x % 75) / 75
    e = b + 43 + 9 * np.sin(z[0] * 12 + 0.6) - 15 * (teeth - 0.35) ** 2
    m[:, :] = np.uint8(np.clip(e - y + 1, 0, 1) * 255)
    stripe(b - 4, e, (229, 172, 134), 4)
    stripe(b - 3, e - 7 - 16 * np.sin(2 * np.pi * teeth) ** 4, (255, 238, 210))
    stripe(b - 2, b + 13 + 7 * np.sin(2 * np.pi * teeth), (255, 249, 226))
    # Soft scallops roll under the light. The shadow is narrower at the neck.
    f = scallop[0]
    if collar:
        stripe(0 * b, b, (214, 49, 25))
        stripe(0 * b + 45, 0 * b + 72, (255, 178, 77), 6)
    for j in range(12):
        # Cloud curls and trailing fronds. The gold wash is masked by the
        # shape of the actual spiral rather than the rectangular sample.

        def pen(stroke, h, j=j):
            p = path(stroke)
            if j % 2:
                p[:, 0] = -p[:, 0]
            fill(a, p + [75 + j * 150, h], (255, 197, 96))

        if collar:
            pen(
                "-65 31/-14 42 61 62 51 -20/44 -54 8 -40 23 -14/38 -6 38 -28 32 -23/32 -18 38 -31 35 -32/21 -45 8 -4 38 -5/71 -7 62 86 -65 31",
                153,
            )
            pen(
                "-37 18/-73 -34 -21 -75 2 -27/-2 -48 -8 -53 -20 -56/-73 -67 -59 21 -37 18",
                158,
            )
            pen("0 24/-9 -13 -49 -4 -31 -37/-29 -7 2 -37 0 24", 149)
            pen("6 31/3 8 17 -2 23 17/13 11 14 23 6 31", 149)
            pen(
                "-69 -41/-66 -14 -74 -11 -81 -10/-73 -7 -68 0 -68 14/-66 1 -62 -7 -53 -10/-67 -15 -67 -18 -69 -41",
                142,
            )
            continue
        for k, cy in enumerate((52, 143)):
            if (k + j) % 3 == 0:
                pen(
                    "-47 3/-36 -19 -1 -28 18 -11/-1 -21 -8 5 -32 -7/-32 2 -1 7 13 28/-8 11 -24 23 -47 3",
                    cy,
                )
                pen("41 17/52 -8 23 -16 23 -35/1 0 39 4 41 17", cy)
                continue
            l, t, r, d = (155, 497, 199, 536)
            cut = art("right4")[t:d, l:r]
            if j % 2:
                cut = cut[:, ::-1]
            crop = cv.resize(cut, (56, 45), interpolation=cv.INTER_CUBIC)
            y1, x1 = np.indices((45, 56))
            mask = np.clip((crop[:, :, 1].astype("f") - 96) / 43, 0, 1)
            mask *= ((y1 - 23) / 21) ** 2 + ((x1 - 28) / 24) ** 2 < 1
            block = a[cy - 22 : cy + 23, 47 + j * 150 : 103 + j * 150]
            blend(block, np.maximum(crop, np.uint8([236, 155, 62])), mask)
            pen("-44 12/-65 -15 -32 -40 -7 -29/-34 -29 -38 -12 -44 12", cy)
            pen("14 -29/30 -43 51 -31 48 -14/39 -29 28 -16 14 -29", cy)
        pen("-62 -19/-48 21 16 32 42 -13/27 19 -50 43 -62 -19", 232)
        pen("2 2/12 -31 36 -2 46 -26/45 -9 11 16 2 2", 231)
        pen("-23 3/-11 -25 -5 -6 3 -20/4 -12 -2 6 -23 3", 233)
        pen("-52 -10/-47 -19 -26 -16 -25 8/-37 -6 -50 11 -52 -10", 233)
    if not collar:
        for base in (66, 155):
            lo = base + 32 * f
            stripe(lo - 4, lo + 31, (141, 26, 15))
            stripe(lo, lo + 20, (255, 180, 67), 4)
            stripe(lo + 4, lo + 11, (255, 223, 127))
    cv.polylines(a, [edge(b).astype("i")], False, INK, 4, cv.LINE_AA)
    return np.tile(a, (1, 3, 1)), np.tile(m, (1, 3))


def cape(im, p, collar=False, front=False):
    c = point(p.chest, 281 - p.dc)
    h = point(p.hip, 263 - p.dh)
    sideways = abs(c[0] - h[0]) / 344
    rear = max(-fw(p.ca)[1], 0)
    if collar:
        a = p.ca
        center = 0.85 * c + 0.15 * h
        rx = 157 + 12 * sideways + 31 * rear
        ry = 141 + 10 * sideways - 30 * rear
        center[1] = p.y + 96 - 13 * sideways + 48 * rear
    else:
        a = p.ha
        center = 0.81 * h + 0.19 * c
        rx = 226 + 32 * sideways
        ry = (
            286
            + 12 * sideways
            - 32 * (beat(p.f, 73, 87, 96, 108) + beat(p.f, 119, 129, 138, 150))
        )
        center[1] -= 166 - 42 * rear**3
    w = int(rx + 30) * 2
    ht = 474
    left, top = np.rint(center - [w / 2, 60]).astype(int)
    xx, yy = xygrid(w // 2, ht // 2)
    xx = xx * 2 + 0.5 + left - center[0]
    yy = yy * 2 + 0.5 + top - center[1]
    # Higher, narrower rings at the ridge, skirt flares out on descent.
    t = np.clip(yy / ry, 0, 1)
    r = (
        rx * (0.86 + 0.14 * t)
        if collar
        else rx * (0.38 + 0.62 * np.sqrt(np.maximum(0, 1 - (1 - t) ** 2)))
    )
    s = xx / r
    q = np.clip(s, -1, 1)
    face = np.sqrt(1 - q * q)
    f = np.arcsin(q)
    tilt = (c[1] - h[1]) * (c[0] - h[0]) / 344**2
    y = yy - tilt * xx * 0.48
    yn = y - (68 if collar else 73) * (1 - face) * (1 - 2 * t)
    if collar:
        yn += 24 * sideways * np.sin(f * 2) * fw(a)[0] + (0.8 - face) * 40 * (1 - rear)
        yn += 14 * np.cos(3 * f) * rear
    else:
        yn -= 14 * np.sin(f * 2) * fw(a)[0]
    phase = sin(radians(p.f * 5 + 22))
    lag = sin(radians(p.f * 13))
    v = yn / ry * 309 - lag * 6 * t**2 + 18 * (1 - t) * q**2 + 8 * np.cos(f * 4) * t
    U = PERIOD * (1.5 + f / (2 * np.pi) - (a % 360 - 180) / 360 + 0.004 * phase * t)
    rgb, ma = patch(*brocade(collar), uvmap(U, v, w, ht))
    # The upper rim is opaque; the lower tufts keep their own silhouette.
    dim = 0.81 + 0.24 * face + 0.06 * q
    dim *= 1 - 0.13 * np.exp(-(((v - 12) / 41) ** 2))
    shade = cv.resize(dim, (w, ht))
    rgb = cv.multiply(rgb, cv.merge((shade, shade, shade)), dtype=cv.CV_8U)
    ma = cv.min(
        ma, np.uint8(cv.resize(np.clip((r - np.abs(xx) + 0.5), 0, 1), (w, ht)) * 255)
    )
    outline = cv.subtract(ma, cv.erode(ma, np.ones((7, 7), "uint8")))
    blend(rgb, np.full_like(rgb, INK), outline / 255.0)
    if front:
        # Roll the overlying seam across the back of the neck on the turn.
        edge = 345 - 420 * rear + fw(p.ca)[0] * xx * 0.44
        dm = cv.resize(yy + top + 60 - p.y - edge - 0.0015 * xx**2, (w, ht))
        ma = cv.min(ma, np.uint8(np.clip(dm, 0, 1) * 255))
    paste(im, (rgb, ma), left, top)
