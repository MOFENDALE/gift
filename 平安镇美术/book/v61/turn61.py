"""在两张同名点画稿上分别转动耳、眉、眼窝、下颌，侧面另画将隐的远眼与口鼻。"""

from functools import cache

import cv2 as cv
import numpy as np
from v58.portrait import angle
from v60.art.brush import palette

from scenery.brush import paper

smooth = angle.smooth


@cache
def throat(lion):
    """下颌到胸绒的背光面。颏尖两侧收进披领内。"""

    def paint():
        p = paper(-120, -90, 62, 95)
        ink = palette(lion)
        p.path(
            "M-111 -12 Q-114 -71 -80 -81 Q-11 -78 38 -43 Q62 20 50 60 "
            "L46 53 Q45 76 35 83 L32 74 Q20 87 3 89 L5 82 "
            "Q-48 74 -68 49 Q-94 41 -103 6 L-107 11Z",
            (-9, 75, 98, 122, ink["main"], ink["deep"], ink["ink"]),
            2,
            ink["ink"],
        )
        p.path(
            "M-65 -38 Q-48 -3 -26 22 L-28 9 Q-15 24 1 33 Q-30 -7 -31 -49Z",
            ink["ink"],
            alpha=0.32,
        )
        return p

    return paint


# Glints, not pupil centres. Near and far have different light order.
# The final pair is the reflected view, unused during the six performances.
GLINTS = (
    (423, 285, 325, 287, 524, 284),
    (388, 284, 301, 286, 546, 289),
    (619, 269, 524, 284, 325, 287),
    (641, 270, 546, 289, 301, 286),
)


def mix(first, last, t):
    return np.uint8(first + (last.astype("f") - first) * t[:, :, None] + 0.5)


def seam(first, last, weight):
    """Project the two ink contours onto a single moving edge before changing material."""
    weight = np.float32(weight)
    if weight.max() == 0:
        return first
    if weight.min() == 1:
        return last

    def distance(img):
        matte = cv.threshold(img[:, :, 3], 127, 1, cv.THRESH_BINARY)[1]
        return cv.distanceTransform(matte, cv.DIST_L2, 5) - cv.distanceTransform(
            1 - matte, cv.DIST_L2, 5
        )

    a, b = distance(first), distance(last)
    edge = a + weight * (b - a)
    h, w = edge.shape
    x = np.arange(w, dtype="f")
    y = np.arange(h, dtype="f")[:, None]

    def register(ink, dist):
        dx = cv.Sobel(dist, cv.CV_32F, 1, 0, scale=0.125)
        dy = cv.Sobel(dist, cv.CV_32F, 0, 1, scale=0.125)
        move = (edge - dist) * (1 - smooth(abs(edge), 2, 18))
        move /= np.maximum(cv.magnitude(dx, dy), 1)
        return cv.remap(ink, x + move * dx, y + move * dy, cv.INTER_LINEAR)

    return mix(register(first, a), register(last, b), weight)


def front(w, u, v, first, last):
    # Far ear and eye follow the near temple. The underjaw turns last.
    phase = 0.39 + 0.15 * smooth(u, 390, 565)
    phase += 0.12 * (1 - smooth(v, 145, 230))
    teeth = smooth(v, 380, 430) * (1 - smooth(v, 477, 525))
    phase += (0.71 - phase) * smooth(v, 353, 456)
    phase += teeth * 0.085 * (smooth(u, 414, 591) - 0.5)
    spread = 0.114 - 0.069 * teeth
    t = smooth(abs(w), phase - spread, phase + spread)
    h, width = first.shape[:2]
    return seam(first, last, cv.resize(t, (u.shape[1] * 3, u.shape[0] * 3))[:h, :width])


def profile(p, u, v, shift, full, paint):
    h = float(p.face[2] - 1)
    a, b = u + shift[:, :, 0], v + shift[:, :, 1]
    phase = 0.574 + 0.098 * smooth(a, 135, 345) + 0.045 * smooth(b, 305, 391)
    weight = full(smooth(h, phase - 0.106, phase + 0.106))
    ink = seam(paint(False), paint(True), weight)
    if h <= 0.475 or h >= 0.90:
        return ink

    # Work on the far side of the facial median. Keep the actual jaw opening.
    x, y = full(u), full(v)
    yaw = smooth(h, 0.49, 0.90)
    draw = ink.copy()

    def lay(src, left, top, edge, sy=None):
        layer = cv.remap(
            src, (x - left) * 2, ((y if sy is None else sy) - top) * 2, cv.INTER_LINEAR
        )
        coverage = smooth(edge, 0, 1)[:, :, None]
        draw[:] = np.minimum(
            255,
            draw * (1 - coverage * (layer[:, :, 3:] / 255.0)) + layer * coverage + 0.5,
        )

    rim = 334 + 17 * yaw + 0.62 * (y - 80).clip(0, 72)
    browline = 387 + 25 * yaw + 0.19 * (y - 151)
    cut = np.maximum.reduce(
        [
            np.minimum.reduce([x - rim, 142 - y, y - 65 - 1.7 * (354 - x).clip(0, 20)]),
            np.minimum.reduce([x - browline, 277 - y, y - 130]),
            np.minimum.reduce([y - 237, 296 - y, x - 419]),
            np.minimum(y - 287, x - 351 - 1.17 * (354 - y).clip(0, 76)),
        ]
    )
    draw[:] = np.uint8(draw * (1 - smooth(cut, -1, 1)[:, :, None]) + 0.5)
    lay(angle.fringe(h, fold=True), 288, 42, np.minimum((x - rim + 6) / 6, y - 61))
    lay(angle.brow(h, float(p.face[4]), p.lid), 288, 96, (x - browline + 9) / 9)
    lay(angle.muzzle(h), 288, 193, x - 370 - 29 * yaw)
    jaw = y + (0.88 - float(p.face[6])) * 43 * smooth(y, 355, 407)
    lay(
        angle.chin(h),
        223,
        260,
        np.minimum((x - 286) / 51, (y - 370 + 0.52 * (x - 314)) / 2),
        jaw,
    )
    lay(angle.whisker(h), 251, 230, (x - 307) / 40)
    # The eye has to be behind the muzzle by the time the far cheek turns.
    at = 0.55 + 0.04 * smooth(y, 241, 380)
    width = 0.045 + 0.024 * (1 - smooth(y, 125, 168))
    tip = smooth(x, 372, 422) * smooth(y, 210, 250) * (1 - smooth(y, 306, 337))
    at -= 0.028 * tip
    chin = smooth(y, 334, 367)
    end = 0.84 + chin * (smooth(x, 330, 423) - 0.5) * 0.052
    band = 0.06 - 0.028 * (chin + tip)
    t = smooth(h, at - width, at + width) * (1 - smooth(h, end - band, end + band))
    return seam(ink, draw, t)
