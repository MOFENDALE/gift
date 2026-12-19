"""金绣 · 挠耳与伸腰。只读 V44 原画分层；画面坐标以 1280 母版为单位。"""

import argparse
import math
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

BOOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(BOOK / "v44"), str(BOOK / "v45")]

import cv2 as cv
import numpy as np
import plates as art
from fur import Stage
from PIL import Image
from render import ease, paw, turn
from score import at, beat, smooth
from tone import warm

cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
FRAMES = 180


def scratch(f):
    # 收身让开近腿，头向来爪歪，抬颏把耳绒下沿送到后掌。
    hx, hy, cx, cy, nx, ny, roll = at(
        f,
        (0, 0, 0, 0, 0, 0, 0, 0),
        (14, 0, 0, 1, -1, 4, -2, 1),
        (24, 4, 2, 9, -8, -8, -12, -4),
        (32, 20, 4, 33, 10, 5, 19, -6),
        (44, 38, -7, 50, 32, -28, 62, -13),
        (55, 44, -13, 42, 46, -66, 105, -21),
        (81, 42, -6, 46, 48, -68, 98, -23),
        (92, 44, -4, 48, 36, -58, 84, -19),
        (100, 48, -9, 50, 39, -72, 102, -23),
        (116, 45, -5, 48, 46, -68, 105, -22),
        (127, 28, -2, 40, 30, -33, 71, -14),
        (139, 3, 7, 9, 14, 18, 36, 3),
        (147, -3, 3, -3, -4, -7, -5, -4),
        (154, 1, -1, 0, 0, 8, -11, 2),
        (163, 0, 0, 0, 0, 1, 3, -1),
        (179, 0, 0, 0, 0, 0, 0, 0),
    )
    press = sum(
        beat(f, i - 4, i, i + 1, i + 5) for i in (55, 65, 74, 83, 100, 109, 118)
    )
    follow = sum(
        beat(f, i - 1, i + 2, i + 3, i + 6) for i in (55, 65, 74, 83, 100, 109, 118)
    )
    press *= at(
        f,
        (55, 0.88),
        (65, 1),
        (74, 0.83),
        (83, 0.96),
        (100, 0.99),
        (109, 0.9),
        (118, 0.86),
    )
    nx += 7 * press
    ny += 5 * follow - 3 * press
    roll += 1.1 * press - 0.8 * follow
    ear = (
        beat(f, 8, 12, 13, 19)
        - 0.32 * beat(f, 14, 17, 18, 23)
        + 0.31 * beat(f, 33, 48, 122, 136)
        + 0.95 * press
        - 0.25 * follow
        + 0.95 * beat(f, 139, 144, 145, 154)
        - 0.36 * beat(f, 146, 151, 152, 159)
    )
    farEar = 0.32 * beat(f, 19, 24, 26, 32) + 0.46 * beat(f, 144, 149, 150, 160)
    breath = math.sin(f * math.pi / 37)
    smile = at(
        f,
        (0, 0.85),
        (14, 0.78),
        (26, 0.15),
        (45, 0.11),
        (59, 0.29),
        (82, 0.47),
        (93, 0.23),
        (106, 0.42),
        (125, 0.35),
        (141, 0.16),
        (156, 0.83),
        (171, 0.94),
        (179, 0.86),
    )
    blink = max(
        beat(f, 14, 17, 18, 23),
        beat(f, 46, 54, 84, 96),
        0.67 * beat(f, 81, 86, 96, 102),
        beat(f, 94, 99, 122, 133),
        beat(f, 141, 144, 145, 150),
    )
    gx, gy = at(
        f,
        (0, -4, 0),
        (10, -4, 0),
        (14, -10, -7),
        (28, -10, -8),
        (43, -10, 1),
        (127, -7, 2),
        (134, -8, 5),
        (150, -3, -5),
        (174, -3, -2),
    )
    tail = at(
        f,
        (0, 1),
        (18, -6),
        (32, 3),
        (52, -19),
        (74, -12),
        (87, -21),
        (100, -15),
        (119, -20),
        (145, 9),
        (163, -5),
        (179, 0),
    )
    # 飞节朝画左展开，脚腕带着脚趾上折。位置为投影后的骨点，不用一根伸缩腿。
    heelX, heelY, wx, wy, curl = at(
        f,
        (0, 336, 960, 385.27, 1023.72, -9),
        (26, 336, 960, 385.27, 1023.72, -9),
        (32, 274, 978, 366, 993, -21),
        (38, 199, 976, 298, 951, -49),
        (43, 162, 941, 232, 864, -89),
        (47, 152, 911, 217, 819, -120),
        (51, 155, 884, 209, 745, -141),
        (55, 161, 871, 190, 702, -158),
        (76, 165, 865, 192, 704, -158),
        (84, 169, 872, 199, 701, -157),
        (91, 172, 909, 231, 806, -144),
        (95, 166, 882, 212, 762, -151),
        (100, 156, 865, 189, 699, -159),
        (118, 167, 865, 196, 704, -158),
        (123, 159, 885, 210, 752, -145),
        (128, 152, 915, 215, 810, -126),
        (134, 186, 959, 273, 894, -81),
        (139, 246, 986, 331, 964, -42),
        (143, 311, 967, 375, 1003, -21),
        (146, 336, 960, 385.27, 1023.72, -9),
        (179, 336, 960, 385.27, 1023.72, -9),
    )
    heelX += (
        62 * beat(f, 27, 46, 128, 144) + 37 * beat(f, 45, 55, 117, 132) - 12 * press
    )
    heelY -= 20 * press - 3 * follow
    wx += (
        20 * beat(f, 34, 47, 128, 143)
        - 14 * beat(f, 48, 54, 121, 127)
        + 10 * press
        - 8 * follow
    )
    wy -= 62 * press - 6 * follow
    curl += 20 * press - 3 * follow
    fold = beat(f, 26, 50, 125, 146)
    kneeX = 372 - 20 * fold + hx * 0.30 + 5 * follow
    kneeY = 911 - 21 * fold - 10 * press + 4 * follow
    return SimpleNamespace(**locals(), x=960, y=971, s=0.766, draft=True)


def stride(f, x, y, start, land, distance, lift):
    t = max(0, min(1, (f - start) / (land - start)))
    phase = smooth(t)
    return (
        x + distance * phase,
        y,
        lift * math.sin(math.pi * t) ** 1.5,
        at(t, (0, 0), (0.32, 12), (0.6, 4), (0.82, -7), (1, 0)),
    )


def stretch(f):
    hx, hy, cx, cy, nx, ny, roll = at(
        f,
        (0, 0, 0, 0, 0, 0, 0, 0),
        (13, -3, 3, -5, 2, -5, 4, 1),
        (24, -26, 10, -22, 8, 3, 8, 3),
        (39, -12, 0, 41, 18, 55, 19, 5),
        (48, 7, -14, 68, 18, 72, 36, 5),
        (57, 11, -36, 86, 52, 79, 78, 7),
        (68, 4, -84, 113, 114, 93, 137, 8),
        (83, -16, -123, 111, 156, 58, 185, 10),
        (95, -31, -164, 93, 152, 17, 206, 12),
        (110, -37, -158, 76, 150, 5, 203, 12),
        (119, -31, -149, 95, 147, 35, 191, 11),
        (130, 15, -92, 176, 134, 172, 147, 7),
        (143, 123, -38, 245, 81, 242, 84, 4),
        (155, 215, -12, 271, 25, 283, 21, 0),
        (164, 263, 5, 279, 14, 276, 9, -2),
        (172, 279, -5, 269, -4, 280, -12, -1),
        (179, 275, 0, 272, 0, 278, 0, 0),
    )
    feet = {
        "near": stride(f, 762, 1204, 47, 69, 320, 86),
        "far": stride(f, 1005, 1150, 21, 43, 304, 72),
        "hind": stride(f, 240, 1172, 128, 149, 269, 76),
        "back": stride(f, 497, 1116, 149, 168, 271, 69),
    }
    smile = at(
        f,
        (0, 0.87),
        (16, 0.29),
        (40, 0.24),
        (62, 0.27),
        (87, 0.49),
        (102, 0.96),
        (112, 0.85),
        (132, 0.2),
        (149, 0.34),
        (166, 0.81),
        (179, 0.91),
    )
    blink = max(
        beat(f, 8, 13, 15, 20), beat(f, 69, 85, 109, 133), beat(f, 152, 156, 157, 162)
    )
    gx, gy = at(
        f,
        (0, -2, 0),
        (18, 4, 7),
        (28, 6, 9),
        (48, 4, 5),
        (65, -4, 9),
        (92, -6, 6),
        (129, 5, 2),
        (151, 3, -5),
        (179, -4, -4),
    )
    ear = (
        0.46 * beat(f, 11, 17, 19, 30)
        + 0.75 * beat(f, 62, 85, 109, 136)
        - 0.2 * beat(f, 128, 140, 145, 155)
    )
    farEar = 0.55 * beat(f, 64, 80, 113, 133) + 0.31 * beat(f, 157, 161, 163, 172)
    breath = math.sin(f * math.pi / 38)
    tail = at(
        f,
        (0, -14),
        (25, -26),
        (42, 0),
        (61, 15),
        (83, 7),
        (103, -1),
        (115, 4),
        (133, 16),
        (152, -18),
        (166, 3),
        (179, -8),
    )
    return SimpleNamespace(**locals(), x=843, y=965, s=0.761, draft=True, offer=0)


@lru_cache(None)
def sit():
    rgb = np.array(Image.open(BOOK / "v42/art/sit.png").convert("RGB"))
    matte = art.silhouette(rgb)

    def cut(*line):
        return cv.min(matte, art.mask(line, matte.shape))

    tuft = cut(
        (45, 398), (176, 396), (167, 517), (157, 540), (152, 579), (150, 602), (50, 638)
    )
    coat = cut(
        (151, 600),
        (153, 574),
        (162, 538),
        (167, 520),
        (174, 507),
        (210, 445),
        (271, 408),
        (282, 387),
        (364, 367),
        (411, 423),
        (570, 463),
        (596, 548),
        (682, 624),
        (664, 770),
        (377, 767),
        (365, 681),
        (333, 674),
        (310, 648),
        (314, 639),
        (310, 631),
        (289, 627),
        (270, 620),
        (250, 638),
        (239, 635),
        (221, 627),
        (209, 635),
        (195, 640),
        (177, 642),
        (163, 633),
    )
    # Red cloth continuing behind the old beard. Keep the front and back shoes pinned.
    img = rgb.copy()
    y, x = np.mgrid[:800, :800]
    for col in range(278, 596):
        edge = int(
            np.interp(
                col,
                [
                    278,
                    289,
                    306,
                    320,
                    383,
                    397,
                    413,
                    439,
                    448,
                    472,
                    491,
                    516,
                    527,
                    546,
                    565,
                    577,
                    595,
                ],
                [
                    413,
                    418,
                    445,
                    461,
                    471,
                    522,
                    550,
                    570,
                    575,
                    589,
                    596,
                    613,
                    620,
                    593,
                    584,
                    566,
                    552,
                ],
            )
        )
        n = np.arange(363, edge)
        d = np.clip((n - edge + 84) / 84, 0, 1)
        img[363:edge, col] = np.uint8([113, 20, 17] + d[:, None] * [63, 21, 14])
    cv.polylines(
        img,
        [np.int32([(397, 459), (422, 499), (441, 534), (452, 556), (470, 579)])],
        False,
        (83, 22, 14),
        2,
        cv.LINE_AA,
    )
    # Rounded sitting haunch behind the bent leg, independent of the lower cuff.
    hip = np.zeros_like(matte)
    cv.ellipse(hip, (268, 595), (114, 88), 10, 0, 360, 255, -1, cv.LINE_AA)
    color = np.clip(1 - ((x - 254) / 142) ** 2 - ((y - 597) / 95) ** 2, 0, 1)
    rear = np.uint8([89, 19, 13] + color[..., None] * [120, 34, 19])
    cv.ellipse(rear, (268, 595), (114, 88), 10, 0, 360, (73, 18, 12), 4, cv.LINE_AA)
    # Carry the cream hem round the seated weight, instead of leaving a second foot in place.
    arc = np.int32(
        [
            (162, 625),
            (173, 631),
            (186, 633),
            (200, 632),
            (215, 625),
            (223, 619),
            (233, 627),
            (246, 631),
            (255, 627),
            (268, 616),
            (286, 625),
            (303, 629),
            (320, 626),
            (308, 637),
            (291, 642),
            (278, 642),
            (270, 640),
            (259, 649),
            (246, 654),
            (233, 652),
            (225, 647),
            (220, 644),
            (206, 652),
            (193, 654),
            (184, 652),
            (173, 645),
        ]
    )
    cv.fillPoly(img, [arc], (234, 139, 61), cv.LINE_AA)
    cv.polylines(img, [arc], True, (100, 28, 18), 2, cv.LINE_AA)
    cv.fillPoly(coat, [arc], 255, cv.LINE_AA)
    return (rgb, tuft), (img, coat), (rear, hip)


COLLAR = art.plate(
    [
        (386, 540),
        (480, 514),
        (537, 572),
        (617, 703),
        (523, 711),
        (440, 671),
        (437, 619),
        (405, 596),
    ]
)


class Cat(Stage):
    def __init__(self, clip, f, width):
        score = scratch if clip == 3 else stretch
        super().__init__(score(f), width)
        self.lag = score(max(0, f - 3))
        self.rest = 0

    def head(self):
        p = self.p

        def collar(x, y):
            u, v = turn(x - 775 - p.nx, y - 550 - p.ny + 4 * p.breath, p.roll)
            return u + 775, v + 550

        self.paint(
            art.C, COLLAR, (p.nx + 259, p.ny + 410, p.nx + 691, p.ny + 927), collar
        )
        super().head()

    def groom(self):
        p = self.p
        tuft, coat, rump = sit()
        self.shade(615, 1118, 734, 130, 0.26)
        for x, y in [(739, 1181), (965, 1103), (435, 1083)]:
            self.shade(x, y, 166, 31, 0.53)
        self.shade(411, 1158, 166, 24, 0.50 * (1 - beat(p.f, 28, 35, 138, 146)))

        def flame(x, y):
            x = x - 277 - p.hx
            y = y - 894 - p.hy
            u, v = turn(
                x, y, p.tail + ease((-y + 30) / 222) * 0.78 * (self.lag.tail - p.tail)
            )
            return 165 + u / 1.6, 551 + v / 1.6

        self.paint(*tuft, (-98, 475, 511, 1080), flame)

        def cloth(x, y):
            d = ease((x - 348) / 352)
            v = ease((1050 - y) / 262)
            return (x - v * (p.hx + (p.cx - p.hx) * d)) / 1.6, (
                y - v * (p.hy + (p.cy - p.hy) * d - 5 * p.breath)
            ) / 1.6

        self.paint(*rump, (137, 710, 800, 1170), cloth)
        self.paint(*coat, (110, 480, 1210, 1250), cloth)
        self.head()
        self.scratch_foot()
        return self.rgb

    def scratch_foot(self):
        p = self.p
        box = (-76, 307, 832, 1252)
        self.paint(*bent_leg(p), box, lambda x, y: (x, y - 496))

        def toes(x, y):
            u, v = turn(x - p.wx, y - p.wy, p.curl)
            narrow = ease((113 - v) / 82)
            w = 1.09 - narrow * (0.22 + 0.08 * p.fold) - 0.03 * p.press - 0.075 * p.fold
            u = u / w + 16 * ease((101 - v) / 115) - 10 * ease((v + 24) / 138)
            v -= 31 * p.fold * ease((40 - v) / 70)
            # Roll the crease up the instep, leaving a thin fringe and the three toe peaks.
            v = (
                v
                + 8 * ease((v - 24) / 28)
                + 20 * ease((v - 50) / 18)
                - 17 * ease((v - 67) / 75)
            )
            return 243 + u, 1052 + v

        self.paint(*toes_plate(), box, toes)

    def bow(self):
        p = self.p
        self.shade(580 + p.cx * 0.54 + p.hx * 0.46, 1152, 891, 130, 0.23)
        self.shade(641 + p.cx, 1181, 264, 39, 0.36 * beat(p.f, 53, 83, 121, 146))
        for x, y, lift, _ in p.feet.values():
            self.shade(
                x,
                y - 6,
                184 + lift * 0.27,
                33 + lift * 0.15,
                0.49 * math.exp(-lift / 42),
            )
        self.leg("back")
        self.fore("far")
        self.trunk()
        self.leg("hind")
        self.fore("near")
        self.crest()
        self.head()
        return self.rgb

    def fore(self, key):
        p = self.p
        x0, ground, lift, pitch = p.feet[key]
        y0 = ground - lift
        if key == "far":
            piece = np.asarray(paw(0))
            rgb, matte = piece[:, :, :3], piece[:, :, 3]
            pinX, pinY = 256, 450
            normal = 1005
        else:
            rgb, matte = front_leg()
            pinX, pinY = 762, 1177
            normal = 762
        dx = x0 - normal - p.cx
        reach = max(0, min(1, (dx + 80) / 300))
        angle = -math.degrees(math.atan2(dx, max(95, 267 - p.cy * 0.96 - lift * 0.77)))
        if key == "far":
            angle = max(-55, angle)
            # Left upper arm stays behind the bib. Its elbow follows the forearm, not the skull.
            a = math.radians(angle + pitch)
            ex = x0 - 46 - 111 * math.cos(a) + 120 * math.sin(a)
            ey = y0 - 76 - 111 * math.sin(a) - 120 * math.cos(a)
            sx, sy = 832 + p.cx, 836 + p.cy
            ax, ay = ex - sx, ey - sy
            d = max(1, math.hypot(ax, ay))

            def elbow(x, y):
                u = ((x - sx) * ax + (y - sy) * ay) / d
                v = ((y - sy) * ax - (x - sx) * ay) / d
                return 144 + v * 0.93, 79 + u * 174 / d

            self.paint(
                *upper(),
                (
                    min(ex, sx) - 120,
                    min(ey, sy) - 121,
                    max(ex, sx) + 120,
                    max(ey, sy) + 123,
                ),
                elbow,
            )

        def uv(x, y):
            u, v = turn(x - x0, y - y0, pitch)
            w = ease((-(v + 64) * 0.68 - (u + 28) * 0.72 + 88) / 203)
            w *= ease((-v + np.maximum(0, -u - 44)) / 56)
            u, v = turn(u + 46, v + 76, angle * w)
            u -= 46
            v -= 76
            # The pad flattens after contact; let the arc lift the cuff, not the heel.
            u /= 1 + 0.04 * reach * ease((v + 110) / 100)
            return pinX + u, pinY + v

        self.paint(rgb, matte, (x0 - 570, y0 - 530, x0 + 245, y0 + 158), uv)

    def crest(self):
        p = self.p
        flare, mantle = reach()

        def tail(x, y):
            x -= 249 + p.hx
            y -= 742 + p.hy
            u, v = turn(
                x, y, p.tail + ease((40 - y) / 320) * 0.83 * (self.lag.tail - p.tail)
            )
            return 153 + u / 1.6, 357 + v / 1.6

        self.paint(*flare, (-160, -25, 850, 1108), tail)

        def cover(x, y):
            t = ease((x - p.hx - 208) / (550 + p.cx - p.hx))
            dy = p.hy + 139 + (p.cy - p.hy - 45) * t
            dx = p.hx + (p.cx - p.hx - 23) * t
            delay = (p.hy - self.lag.hy) * (1 - t) + (p.cy - self.lag.cy) * t
            return (x - dx) / 1.6, (
                y - dy + 4 * p.breath + ease((y - dy - 770) / 115) * delay * 0.52
            ) / 1.6

        # Warm penumbra: the scalloped edge of this back panel floats clear of the ribs.
        x0, x1 = int(self.ox + 174 * self.s), int(self.ox + 960 * self.s)
        y0, y1 = int(self.oy + 708 * self.s), int(self.oy + 1209 * self.s)
        y, x = np.mgrid[y0:y1:3, x0:x1:3].astype("float32")
        u, v = cover((x - self.ox) / self.s - 7, (y - self.oy) / self.s - 20)
        shadow = cv.remap(
            mantle[1], u.astype("float32"), v.astype("float32"), cv.INTER_LINEAR
        )
        k = cv.resize(cv.GaussianBlur(shadow, (13, 13), 2.6), (x1 - x0, y1 - y0)) * (
            1 / 255.0
        )
        block = self.rgb[y0:y1, x0:x1]
        k *= ease((246 - block[:, :, 1].astype("float32")) / 25)
        block[:] = block * (1 - k[..., None] * [0.12, 0.25, 0.32])
        self.paint(*mantle, (-90, 209, 1250, 1268), cover)


@lru_cache(None)
def toes_plate():
    # Keep C's own rear toes. Fold the turned-up ankle behind its gold cuff.
    source, m = art.hind
    y, x = np.ogrid[:1280, :1280]
    r = ((x - 260) / 86) ** 2 + ((y - 1059) / 57) ** 2
    mask = cv.min(m, np.uint8((r < 1) | (y > 1059)) * 255)
    foot = source.copy()
    edge = (mask > 0) & (cv.erode(mask, np.ones((8, 8), "uint8")) < 100) & (y < 1075)
    foot[edge] = [87, 21, 16]
    return foot, mask


# The near thigh turns only a little. Its gold motif stays on that plane as the hock folds left.
def bent_leg(p):
    h, j = p.heelX, p.heelY
    k, l = p.kneeX, p.kneeY
    x0, y0 = p.wx, p.wy
    t = p.fold
    y, x = np.ogrid[496:1112, 0:544]
    m = np.zeros((len(y), x.size), np.uint8)
    ink = (85, 18, 15)
    glow = np.clip(1 - ((x - k + 4) / 156) ** 2 - ((y - l) / 144) ** 2, 0, 1)
    q = np.clip(
        ((x - h) * (x0 - h) + (y - j) * (y0 - j)) / ((x0 - h) ** 2 + (y0 - j) ** 2),
        0,
        1,
    )
    w = (x - h - (x0 - h) * q + 7 + 13 * np.sin(q * np.pi)) ** 2 + (
        y - j - (y0 - j) * q + 8
    ) ** 2
    glow = np.maximum(glow, 0.92 * np.exp(-w / (46 - 9 * q) ** 2))
    rgb = np.empty((*m.shape, 3), "uint8")
    for c, (lo, hi) in enumerate(((124, 94), (24, 31), (19, 17))):
        rgb[:, :, c] = lo + hi * glow
    surface = rgb.copy()

    def xy(pts):
        return np.rint(np.array(pts) - [0, 496]).astype("int32")

    def fill(pts):
        mask = cv.fillPoly(np.zeros_like(m), [xy(pts)], 255, cv.LINE_AA)
        cv.max(m, mask, dst=m)
        cv.copyTo(surface, mask, rgb)

    def line(pts, color=ink, w=4):
        cv.polylines(rgb, [xy(pts)], False, color, round(w), cv.LINE_AA)
        cv.polylines(m, [xy(pts)], False, 255, round(w), cv.LINE_AA)

    def curve(a, b, c, d):
        u = np.linspace(0, 1, 18)[:, None]
        v = 1 - u
        return (v**3 * a + 3 * v * v * u * b + 3 * v * u * u * c + u**3 * d).tolist()

    # One open diagonal from the hip to the hock; no circular joint cover.
    root = (484, 980)
    high = (k - 12, l - 61)
    point = (h - 42, j + 8)
    bottom = (h + 21, j + 53)
    top = curve(root, (476, 888 - 22 * t), (k + 47, l - 73), high)
    outer = curve(high, (k - 69, l - 52), (h - 35, j - 47), point)
    heel = curve(point, (h - 42, j + 46), (h - 16, j + 61), bottom)
    under = curve(bottom, (h + 72, j + 48), (405, 1016 - 15 * t), (461, 988))
    fill(top + outer + heel + under)
    line(top + outer + heel + under)
    line(
        curve((k - 55, l - 16), (k - 14, l - 55), (k + 20, l - 56), (k + 59, l - 15)),
        (246, 90, 38),
        4,
    )
    line(
        curve((k - 27, l + 44), (k - 12, l + 41), (k + 25, l + 46), (k + 44, l + 22)),
        (135, 26, 16),
        4,
    )
    line(
        curve((k - 5, l + 49), (k + 20, l + 44), (k + 42, l + 41), (k + 49, l + 18)),
        (235, 70, 31),
        3,
    )
    gold = (252, 168, 65)
    line(
        curve((k - 37, l + 6), (k - 21, l + 34), (k + 20, l + 24), (k + 34, l + 1)),
        (241, 131, 46),
        5,
    )
    theta = np.linspace(0.14, 6.4, 62)
    r = np.linspace(23, 4, len(theta))
    line(np.c_[k + r * np.cos(theta), l - 5 + r * np.sin(theta)], gold, 5)
    line(
        curve((k + 13, l + 2), (k + 33, l - 12), (k + 42, l + 3), (k + 33, l + 6)),
        gold,
        4,
    )
    line(
        curve((k - 31, l + 13), (k - 52, l - 2), (k - 30, l - 18), (k - 30, l - 6)),
        gold,
        4,
    )
    # A narrower metatarsal runs up from the projecting heel. Leave its lower contour open.
    left = curve(
        point, (h - 42, j + 32 - 97 * t), (x0 - 47, y0 + (j - y0) * 0.25), (x0 - 34, y0)
    )
    right = curve(
        (x0 + 38, y0),
        (x0 + 24, y0 + (j - y0) * 0.3),
        (h + 43, j - 79 * t + 15 * (1 - t)),
        (h + 44, j - 37 * t + 16 * (1 - t)),
    )
    split = curve(
        right[-1],
        (h + 45, j - 25 * t + 15 * (1 - t)),
        (h + 48, j - 19 * t + 15 * (1 - t)),
        (h + 49 + 10 * t, j - 15 * t + 14 * (1 - t)),
    )
    fill(left + right + split)
    line(left)
    line(right + split, (95, 18, 12), 4)
    # Turn the fur at the back of the heel. It follows the hock while the paw tips up.
    pleat = beat(p.f, 42, 51, 122, 134)
    y1 = j - 22 - 33 * pleat
    x1 = h - 22 - 20 * pleat
    if pleat > 0:
        flick = curve(
            (x1 + 12, y1 - 4),
            (x1 - 2, y1),
            (x1 - 9 * pleat, y1 + 31 * pleat),
            (x1 - 6 * pleat, y1 + 41 * pleat),
        )
        fold = curve(
            flick[-1],
            (x1, y1 + 31 * pleat),
            (x1 + 7, y1 + 27 * pleat),
            (x1 + 17, y1 + 26 * pleat),
        )
        fill(flick + fold)
        line(flick + fold[:13], (118, 24, 15), 3)

    line(
        curve(
            (h - 11, j + 4),
            (h - 15, j - 44 * t),
            (x0 - 21, y0 + (j - y0) * 0.3),
            (x0 - 20, y0),
        ),
        (223, 63, 30),
        4,
    )
    line(
        curve((h - 24, j + 19), (h - 21, j + 26), (h - 12, j + 30), (h, j + 32)),
        (235, 75, 31),
        4,
    )
    return rgb, m


@lru_cache(None)
def front_leg():
    rgb, m = art.near
    y, x = np.mgrid[:1280, :1280]
    rounded = (
        np.uint8((y > 874) | (((x - 681) / 99) ** 2 + ((y - 870) / 103) ** 2 < 1)) * 255
    )
    m = cv.min(m, rounded)
    c = rgb.copy()
    rim = (m > 0) & (cv.erode(m, np.ones((8, 8), "uint8")) < 100) & (y < 875)
    c[rim] = [87, 21, 16]
    # Same welt turns outwards at the elbow. Close the step behind the shoulder.
    for row in range(860, 941):
        right = round(
            np.interp(row, [860, 884, 904, 929, 940], [777, 779, 782, 779, 777])
        )
        m[row, right:] = 0
        c[row, right - 3 : right] = [87, 21, 16]
    arc = np.int32(
        [
            (610, 872),
            (635, 883),
            (658, 889),
            (692, 881),
            (729, 887),
            (756, 887),
            (779, 879),
        ]
    )
    cv.polylines(c, [arc], False, (138, 33, 18), 3, cv.LINE_AA)
    return c, m


@lru_cache(None)
def reach():
    rgb = warm(np.asarray(Image.open(BOOK / "v42/art/stretch3.png").convert("RGB")))
    matte = art.silhouette(rgb)

    def cut(*line):
        return cv.min(matte, art.mask(line, matte.shape))

    flare = cut((8, 78), (213, 61), (238, 333), (173, 348), (142, 378), (62, 397))
    cape = cut(
        (44, 481),
        (95, 418),
        (140, 378),
        (159, 365),
        (182, 354),
        (219, 341),
        (239, 333),
        (302, 297),
        (323, 345),
        (350, 376),
        (368, 440),
        (416, 467),
        (404, 490),
        (371, 512),
        (345, 539),
        (316, 560),
        (299, 559),
        (278, 567),
        (236, 560),
        (211, 541),
        (205, 563),
        (183, 579),
        (169, 565),
        (159, 557),
        (50, 577),
    )
    # The bottom outline belongs to the fleece; exclude old cuff and haunch ink.
    for i in range(63, 399):
        edge = int(
            np.interp(
                i,
                [
                    63,
                    77,
                    93,
                    105,
                    114,
                    127,
                    140,
                    149,
                    161,
                    171,
                    181,
                    189,
                    203,
                    216,
                    232,
                    253,
                    265,
                    287,
                    310,
                    326,
                    345,
                    360,
                    379,
                    401,
                ],
                [
                    530,
                    546,
                    558,
                    562,
                    562,
                    566,
                    563,
                    560,
                    554,
                    545,
                    537,
                    542,
                    544,
                    544,
                    553,
                    562,
                    562,
                    566,
                    563,
                    560,
                    549,
                    535,
                    516,
                    498,
                ],
            )
        )
        candidates = np.flatnonzero(rgb[edge - 9 : edge + 9, i, 1] < 78) + edge - 9
        if len(candidates):
            edge = int(candidates[np.argmin(abs(candidates - edge))]) + 1
        cape[edge:, i] = 0
    fringe = (
        (cv.erode(cape, np.ones((4, 4), np.uint8)) < 90)
        & (cape > 140)
        & (np.arange(800)[:, None] > 498)
    )
    color = rgb.copy()
    color[fringe] = np.minimum(color[fringe], [86, 26, 13])
    return (rgb, flare), (color, cape)


@lru_cache(None)
def upper():
    y, x = np.mgrid[:300, :286]
    r = np.hypot((x - 144) / 90, (y - 147) / 128)
    mask = np.uint8(r <= 1) * 255
    strength = np.clip(1 - ((x - 158) / 123) ** 2 - ((y - 85) / 145) ** 2, 0, 1)
    cloth = np.uint8([111, 22, 18] + strength[..., None] * [73, 22, 16])
    cloth[r > 0.96] = [84, 16, 13]
    return cloth, mask


def frame(clip, f, width=960):
    s = Cat(clip, f, width * 4 // 3 // 16 * 16)
    rgb = s.groom() if clip == 3 else s.bow()
    return cv.resize(rgb, (width, width * 9 // 16), interpolation=cv.INTER_AREA)


def sheet(clip, frames, out, width=512, cols=4):
    sheet = Image.new(
        "RGB", (cols * width, math.ceil(len(frames) / cols) * width * 9 // 16)
    )
    for i, f in enumerate(frames):
        im = Image.fromarray(frame(clip, f, width))
        sheet.paste(im, (i % cols * im.width, i // cols * im.height))
    sheet.save(out, quality=96)


def encode(clip, target, width):
    height = width * 9 // 16
    draft = target.with_suffix(".partial.mp4")
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-y",
        "-filter_threads",
        "1",
        "-f",
        "rawvideo",
        "-s",
        f"{width}x{height}",
        "-pix_fmt",
        "rgb24",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-g",
        "15",
        "-sc_threshold",
        "0",
        "-bf",
        "0",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(draft),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for f in range(FRAMES):
            rgb = frame(clip, f, width)
            assert rgb.shape == (height, width, 3) and rgb.dtype == np.uint8
            assert (
                min(
                    rgb[0, :, 1].min(),
                    rgb[-1, :, 1].min(),
                    rgb[:, 0, 1].min(),
                    rgb[:, -1, 1].min(),
                )
                > 236
            ), f
            pipe.stdin.write(rgb.tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise subprocess.CalledProcessError(pipe.returncode, cmd)
    draft.replace(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", choices=(3, 4), type=int)
    parser.add_argument("target", type=Path)
    parser.add_argument(
        "--full", action="store_true", help="1920×1080；默认960×540小样"
    )
    parser.add_argument("--frames", type=int, nargs="+", help="只绘制给定格号的联排")
    args = parser.parse_args()
    if args.frames:
        if any(not 0 <= f < FRAMES for f in args.frames):
            parser.error("画格范围为 0…179")
        sheet(args.clip, args.frames, args.target)
    elif args.target.suffix.lower() == ".mp4":
        encode(args.clip, args.target, 1920 if args.full else 960)
    else:
        parser.error("视频必须为 .mp4 文件")
