"""Study version: projected chest, pelvis, forearms and hocks; green = contact."""

import cv2 as cv
import numpy as np

from .motion import bones, fw, point, tail


def draft(p, head=False):
    a = np.full((1080, 1920, 3), (255, 249, 239), np.uint8)

    def xy(v):
        return tuple(np.rint(v).astype(int))

    def dot(v, r, c):
        cv.circle(a, xy(v), r, c, -1, cv.LINE_AA)

    def line(u, v, r, c):
        cv.line(a, xy(u), xy(v), c, r, cv.LINE_AA)

    c = point(p.chest, 281 - p.dc)
    h = point(p.hip, 263 - p.dh)
    line(c, h, 275, (148, 74, 64))
    dot(c, 170, (219, 127, 78))
    dot(h, 167, (191, 81, 49))
    line(c, h, 8, (254, 212, 114))
    for i in sorted(range(4), key=lambda i: p.feet[i][0][1]):
        q, r, s, d = bones(p, i)
        col = (43, 103, 126) if i % 2 else (179, 65, 53)
        for u, v in ((q, r), (r, s), (s, d)):
            line(u, v, 86, col)
        for u in (q, r, s):
            dot(u, 13, (251, 205, 118))
        cv.ellipse(
            a,
            xy(d - [0, 33]),
            (64, 33),
            0,
            0,
            360,
            (32, 162, 133) if p.feet[i][2] == 0 else (246, 152, 35),
            -1,
            cv.LINE_AA,
        )
    q, r = tail(p)
    line(q, r, 80, (176, 40, 32))
    dot(r, 72, (237, 72, 38))
    if head:
        pos = np.array([p.x, p.y])
        cv.ellipse(
            a, xy(pos), (325, 268), p.roll, 0, 360, (176, 72, 37), -1, cv.LINE_AA
        )
        dot(pos - [0, 287], 43, (234, 124, 54))
        for j in (-1, 1):
            e = fw(p.yaw + j * 31)
            if e[1] > 0:
                o = pos + [310 * e[0], 0]
                dot(o, 61, (255, 243, 221))
                dot(o + [27 * p.gx, 27 * p.gy], 34, (54, 27, 32))
        if fw(p.yaw)[1] > 0:
            dot(pos + [310 * fw(p.yaw)[0], 100], 36, (241, 166, 67))
        if fw(p.ca)[1] < -0.5:
            dot(c, 126, (207, 116, 54))
            dot(h, 154, (191, 81, 49))
            line(q, r, 80, (176, 40, 32))
            dot(r, 72, (237, 72, 38))
    return a
