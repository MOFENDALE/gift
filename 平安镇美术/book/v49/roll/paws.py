"""Articulated brush silhouettes. Coordinates are in camera units, not bone lengths."""

from functools import cache
from math import cos, radians, sin

import cv2 as cv
import numpy as np
from brush import path
from motion import joints
from score import beat


@cache
def curve(s):
    return path(s).astype("f")


class Ink:
    def __init__(self, s, points):
        margin = 100
        self.s = s
        self.neck = None

        self.l, self.t = np.maximum(
            0, np.floor(s.origin + (points.min(0) - margin) * s.s).astype(int)
        )
        w, h = np.minimum(
            s.rgb.shape[1::-1],
            np.ceil(s.origin + (points.max(0) + margin) * s.s).astype(int),
        ) - [self.l, self.t]
        self.area = s.rgb[self.t : self.t + h, self.l : self.l + w]
        self.color = np.full_like(self.area, (194, 45, 30))
        self.a = np.zeros((h, w), "u1")
        self.toes = self.a.copy()
        self.trim = self.a.copy()
        self.is_paw = False
        self.offset = s.origin - [self.l, self.t]

    def axis(self, o, u, v):
        self.o = o
        self.M = np.array([u, v])

    def draw(self, shape, col, fill=False):
        p = curve(shape) if isinstance(shape, str) else shape
        pts = np.rint(((p @ self.M + self.o) * self.s.s + self.offset) * 16).astype("i")
        if self.is_paw and fill:
            cv.fillPoly(self.toes, [pts], 255, cv.LINE_AA, shift=4)
        if col.startswith(("7", "f", "c5")):
            cv.fillPoly(
                self.trim, [pts], 255 if self.is_paw else 118, cv.LINE_AA, shift=4
            )
        if fill:
            cv.fillPoly(self.a, [pts], 255, cv.LINE_AA, shift=4)
        cv.fillPoly(self.color, [pts], bytes_color(col), cv.LINE_AA, shift=4)

    def flush(self, lum, depth):
        s = self.s.s
        a = self.a.astype("f") / 255
        # Blend the fold over the joint rather than outlining each muscle.
        soft = blur(a, 6.2 * s)
        a = np.clip(0.5 + (soft - 0.49) * 13 * s, 0, 1)
        a = np.maximum(a, self.toes.astype("f") / 255)
        self.a = np.uint8(a * 255)
        # Shared perimeter for the whole leg. No transverse outlines between bones.
        distance = cv.distanceTransform(self.a, cv.DIST_L2, 5) / s
        line = np.clip((distance - 1.65) * s, 0, 1)
        if self.neck is not None:
            shoulder, elbow, factor = self.neck
            along = elbow - shoulder
            along /= np.linalg.norm(along)
            y, x = np.ogrid[: a.shape[0], : a.shape[1]]
            c = self.offset + shoulder * s
            u = (
                (x.astype("f") - float(c[0])) * float(along[0])
                + (y.astype("f") - float(c[1])) * float(along[1])
            ) / s
            # Feather the underarm into the chest, but never expose the
            # gold binding or let the silhouette dissolve into paper.
            w = np.clip((26 - u) / 64, 0, 1)
            self.soft = 1 - 0.97 * factor * w * w * (3 - 2 * w)
            depth = depth * self.soft
            line = np.maximum(line, factor * np.clip((39 - u) / 54, 0, 1) * 0.97)
        # One source of light across the whole bent limb. Soften its root into
        # the trunk, leaving the outer rim dark where the limb meets paper.
        soft = cv.blur(cv.blur(distance, (19, 19)), (11, 11))
        normal = cv.Sobel(soft, cv.CV_32F, 0, 1) * (0.125 * s)
        hue = np.clip(0.45 + 0.35 * normal + 0.28 * np.minimum(1, soft / 31), 0, 1)
        wash = cv.blendLinear(
            np.full_like(self.area, (234, 67, 37)),
            np.full_like(self.area, (142, 27, 22)),
            hue,
            1 - hue,
        )
        brush = cv.GaussianBlur(self.color, (0, 0), max(0.35, s * 0.77))
        wash = cv.addWeighted(wash, 0.69, brush, 0.31, 0)
        # Keep drawn tufts and toe creases sharp.
        bits = self.trim.astype("f") / 255
        self.color = cv.blendLinear(self.color, wash, bits, 1 - bits)
        shade = blur(a, 4.6 * s) * depth
        # The projected toe group stays on top of the beard. Its root never
        # crosses the jaw: no depth sort of a whole leg on a single frame.
        self.m = a
        self.shade = shade
        im = cv.blendLinear(
            self.color, np.full_like(self.area, (96, 20, 15)), line, 1 - line
        )
        im = cv.convertScaleAbs(im, alpha=lum)
        self.final = im
        return self

    def show(self, s, over=False, dressed=False):
        a = self.m
        h, w = a.shape
        zone = s.rgb[self.t : self.t + h, self.l : self.l + w]
        if self.neck is not None and not dressed:
            red = cv.inRange(zone, (127, 0, 0), (255, 102, 64)).astype("f") / 255
            a = a * (1 - (1 - self.soft) * blur(red, 5 * s.s))
        if over:
            a = self.toes.astype("f") / 255 * a
        else:
            shade = self.shade * (zone[..., 2] < 224)
            cv.blendLinear(
                np.full_like(zone, (77, 14, 7)), zone, shade, 1 - shade, dst=zone
            )
        cv.blendLinear(self.final, zone, a, 1 - a, dst=zone)


def blur(a, r):
    k = 2 * int(r) + 1
    return cv.blur(cv.blur(cv.blur(a, (k, k)), (k, k)), (k, k))


@cache
def bytes_color(c):
    return tuple(bytes.fromhex(c))


def limb(art, a, b, r1, r2, thigh=False, side=1):
    vec = b - a
    length = max(1, np.linalg.norm(vec))
    along = vec / length
    cross = np.array([-along[1], along[0]])
    if side < 0:
        cross = -cross
    art.axis(a, along, cross)
    d = art.draw

    # Rounded heel, sharp inner fold and two short locks on the outer arm.
    def sweep(points):
        t = points[:, 0] * 0.01
        width = r1 + (r2 - r1) * np.clip(t, 0, 1)
        x = np.where(
            t < 0,
            t * r1 * 1.36,
            np.where(t > 1, length + (t - 1) * r2 * 1.36, length * t),
        )
        return np.column_stack((x, points[:, 1] * width * 0.01))

    def b(p, c, fill=False):
        d(sweep(curve(p)), c, fill)

    b(
        "-58 0/-58 -73 -26 -91 12 -99/6 -104/25 -103 42 -101 58 -92/52 -100/72 -96 86 -90 105 -93/147 -100 161 -41 161 0/161 65 146 99 105 96/78 93 53 100 29 98/36 104/6 100 -55 97 -58 0",
        "b42a20",
        True,
    )
    b(
        "-46 -21/-38 -79 -11 -87 19 -96/7 -99/50 -98 80 -75 100 -82/130 -82 146 -52 149 -23/129 -36 116 -18 84 -8/99 -5/78 3 63 7 42 14/65 14/46 21 31 42 7 50/-24 54 -48 33 -46 -21",
        "d83b24",
    )
    b(
        "-29 -39/-6 -84 29 -85 79 -68/63 -66/81 -64 105 -65 118 -53/85 -57 81 -50 47 -42/57 -50/30 -38 -6 -44 -24 -8/-22 -27 -17 -34 -15 -37",
        "e94c29",
    )
    b("-2 -55/19 -78 53 -63 61 -60/39 -61 12 -53 1 -42/8 -54", "fb723d")
    b(
        "33 67/56 54 86 46 112 33/96 55/120 48 143 31 151 8/146 72 117 90 94 84/85 79 51 83 28 86/50 67",
        "9b211c",
    )
    if thigh:
        b(
            "-29 -12/9 -44 43 -23 67 -37/59 -26 48 -20 33 -16/46 -17/26 -3 5 0 -11 19/-5 5/-16 6 -24 10 -31 18",
            "e34427",
        )
        b(
            "-20 -15/0 -44 34 -28 58 -49/45 -25 7 -24 -5 -9/9 -12/-10 -5 -21 2 -28 7",
            "f35931",
        )


def pad(art, center, w, h, tilt):
    u, v = art.M
    origin = art.o
    c, s = cos(tilt), sin(tilt)
    art.axis(origin + center @ art.M, (u * c + v * s) * w, (v * c - u * s) * h)
    d = art.draw
    d(
        "-1 0/-1 -1.42 .82 -1.46 1.08 -.11/1.22 .96 .1 1.23 -.59 .85/-.92 .64 -1 .36 -1 0",
        "74191c",
    )
    d(
        "-.83 -.04/-.88 -1.09 .79 -1.17 .93 -.07/1 .72 .11 .99 -.51 .71/-.73 .59 -.83 .32 -.83 -.04",
        "c5524a",
    )
    d(
        "-.78 -.01/-.86 -1.04 .73 -1.1 .88 -.1/.95 .33 .42 .49 .06 .47/-.54 .43 -.69 .19 -.78 -.01",
        "f3896e",
    )
    d("-.52 -.28/-.44 -.57 .15 -.73 .48 -.44/.04 -.47 -.11 -.27 -.36 -.14", "ffb287")
    art.axis(origin, u, v)


def paw(art, o, angle, sole, scale):
    a = radians(angle)
    u = np.array([cos(a), sin(a)]) * scale
    v = np.array([-u[1], u[0]])
    art.axis(o, u, v)
    art.is_paw = True
    d = art.draw
    d(
        "-23 0/-22 -18 -19 -32 0 -34/-4 -38/6 -37 14 -35 22 -35/38 -43 58 -38 61 -22/75 -20 77 9 65 14/66 35 39 41 25 36/6 37 -23 30 -23 0",
        "af251e",
        True,
    )
    d(
        "-20 4/-17 -27 -8 -31 14 -29/8 -34/21 -31 44 -40 55 -27/64 -20 71 -7 65 6/57 22 43 22 32 24/44 25/21 32 -2 21 -18 18/0 15",
        "cf3424",
    )
    d(
        "-9 -13/4 -27 21 -21 31 -27/24 -19/42 -22 51 -29 58 -18/54 -17 40 -13 34 -7/43 -8/34 -4 19 -3 12 0/20 -7/4 -2 -5 3 -15 0",
        "e84a2c",
    )
    d("-6 -18/2 -23 13 -24 21 -23/12 -20 6 -16 0 -11/6 -18", "ff7641")
    d("61 -24/55 -19 50 -19 40 -18/47 -17 56 -17 63 -20", "781616")
    d("65 11/62 15 52 19 44 18/52 22 62 19 66 16", "771717")
    d("26 34/39 34 58 30 61 21/57 33 44 36 26 34", "911c19")
    # The resting arch is turned under the wrist. The pads roll into view
    # from the outer edge while a full toe thickness remains behind them.
    if sole > 0.11:
        sole = min(1, (sole - 0.11) * 1.38)
        side = (1 - sole) * 23
        k = 0.035 + 0.965 * sole
        for x, y, w, h, t in [
            (19, -1, 18, 19, 0.03),
            (45, -21, 11, 9, -0.55),
            (54, -3, 11, 10, -0.1),
            (49, 17, 11, 9, 0.38),
        ]:
            pad(
                art,
                np.array([x - 3 * sole, y * k + side]),
                w * min(1, sole * 2.7),
                h * k,
                t,
            )


def leg(s, f, keys, far=False):
    points, theta, sole = joints(f, keys)
    a = Ink(s, points)
    if len(points) == 4:
        hip, knee, hock, ankle = points
        limb(a, hip, knee, 69, 55, True)
        limb(a, knee, hock, 37, 29, side=-1)
        limb(a, hock, ankle, 30, 26, side=1 if not far else -1)
        # Inner knee crease runs into the hock, tapering before it reaches the hip.
        v = knee - hock
        normal = np.array([-v[1], v[0]]) / max(np.linalg.norm(v), 1)
        a.axis(hock, v / 100, normal)
        a.draw("0 -20/21 -36 56 -34 87 -23/55 -31 27 -31 0 -20", "771717")
    else:
        shoulder, elbow, wrist = points
        ease = beat(f, 50, 68, 193, 216) if far else 0
        if ease:
            a.neck = (shoulder, elbow, ease)
        # The raised shoulder goes under the ruff, clear of the point of
        # the elbow. Extend its contour into the chest without moving joints.
        root = shoulder + np.array([23, 32]) * ease
        limb(a, root, elbow, 56 - 7 * ease, 41 + ease, True, -1)
        limb(a, elbow, wrist, 40 + 2 * ease, 30 + 6 * ease, side=-1 if far else 1)
    paw(a, points[-1], theta, sole, 1.13 if len(points) == 4 else 1.08)
    return a.flush(0.88 if far else 1, 0.28)
