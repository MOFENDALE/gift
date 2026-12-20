"""Depth-sorted chest, haunch, four supports and gilt mantle."""

import cv2 as cv
import numpy as np

from .coat import cape
from .ink import INK, PAPER, blend, leg, plume
from .motion import floor, fw, point


def shade(im, x, y, w, h, amount):
    l, t = round(x - w), round(y - h)
    dst = im[t : round(y + h), l : round(x + w)]
    v, u = np.ogrid[t : t + dst.shape[0], l : l + dst.shape[1]]
    alpha = np.maximum(0, 1 - ((u - x) / w) ** 2 - ((v - y) / h) ** 2) ** 2
    blend(dst, np.full_like(dst, (131, 54, 30)), alpha * amount)


def torso(im, p):
    c = point(p.chest, 275 - p.dc)
    h = point(p.hip, 264 - p.dh)
    m = (h + c) / 2
    bw = 196 + abs(c[0] - h[0]) / 2
    bh = 146 + abs(c[1] - h[1]) * 0.33
    angle = np.degrees(
        np.arctan((c[1] - h[1]) * (c[0] - h[0]) / max((c[0] - h[0]) ** 2, 185**2))
    )
    # Union the ribcage and haunch before inking. A second belly outline
    # through the axilla would draw a false crease as the shoulder rotates.
    l, t = np.floor(m - [427, 263]).astype(int)
    y, x = np.indices((526, 854), "f")
    mask = np.zeros_like(y, "uint8")
    for center, w, r, alpha in (
        (m, bw, bh + 12, angle),
        (c, 161, 157, 0),
        (h, 163, 146, 0),
    ):
        pt = tuple(np.rint(center - [l, t]).astype(int))
        cv.ellipse(mask, pt, (round(w), round(r)), alpha, 0, 360, 255, -1, cv.LINE_AA)
    k = np.clip(1 - ((x - 436) / 256) ** 2 - ((y - 355) / 91) ** 2, 0, 1)
    rgb = np.uint8(np.array([140, 25, 17]) + k[..., None] * [66, 17, 7])
    dst = im[t : t + 526, l : l + 854]
    blend(
        dst,
        np.full_like(dst, INK),
        cv.dilate(mask, np.ones((9, 9), "uint8")).astype("f") / 255,
    )
    blend(dst, rgb, mask.astype("f") / 255)


def body(p):
    im = np.full((1080, 1920, 3), PAPER, np.uint8)
    c = (p.chest + p.hip) / 2
    shade(im, c[0], floor(c), 620, 145, 0.20)
    for pos, _, lift, _ in p.feet:
        shade(im, pos[0], floor(pos) - 5, 115, 24 + lift * 0.15, 0.55 / (1 + lift / 35))
    order = sorted(range(4), key=lambda i: p.feet[i][0][1])

    def paint(i):
        height = p.feet[i][0][1] - (p.chest if i < 2 else p.hip)[1]
        depth = 0.5 + np.clip(height / 230, -0.5, 0.5)
        leg(im, p, i, 0.79 + 0.21 * depth)

    far = [i for i in order if p.feet[i][0][1] < (p.chest if i < 2 else p.hip)[1] - 92]
    for i in far:
        paint(i)
    torso(im, p)
    if not 94 <= p.f <= 150:
        plume(im, p)
    for i in order:
        if i not in far:
            paint(i)
    cape(im, p)
    cape(im, p, True)
    if 94 <= p.f <= 150:
        plume(im, p)
    return im


def foreground(im, p):
    if fw(p.ca)[1] < 0:
        cape(im, p, front=True)
        cape(im, p, True, front=True)
        if 94 <= p.f <= 150:
            plume(im, p)
