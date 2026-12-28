"""金绣转面。转角、耳动、眼睑都由姿谱给出，负向交由 stage 镜头。"""

import math
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

BOOK = Path(__file__).resolve().parents[1]
for location in (BOOK, BOOK / "v58", BOOK / "v61"):
    if str(location) not in sys.path:
        sys.path.insert(1, str(location))
import driver  # noqa: F401
import front61
import head56
import head58
from v62.portrait import crest, profile
from v62.portrait.mane import mane


def draw(img, p):
    x, y, w, roll = map(float, p.face[:4])
    if -1 <= w < 1:
        plate = front61.project(img, p)
        if w < -0.5 and plate is not None:
            crest.cap(img, p, plate)
        front61.draw(img, p, plate)
        return
    if w <= 1 or w > 2:
        head58.face(img, p)
        return
    h = w - 1
    scale = img.shape[1] / 1280
    x0, y0 = max(0, int((x - 310) * scale)), max(0, int((y - 335) * scale))
    x1, y1 = (
        min(img.shape[1], int((x + 335) * scale)),
        min(img.shape[0], int((y + 348) * scale)),
    )
    height, width = y1 - y0, x1 - x0
    if min(width, height) <= 0:
        return
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    X, Y = np.meshgrid(
        (np.arange(1, width + 3, 3, dtype="f") + x0) / scale - x,
        (np.arange(1, height + 3, 3, dtype="f") + y0) / scale - y,
    )
    u, v = 265 + X * c + Y * s, 268 + Y * c - X * s

    def full(field):
        return cv.resize(np.float32(field), (u.shape[1] * 3, u.shape[0] * 3))[
            :height, :width
        ]

    # 耳后先露朱鬃，再从须下展开奶白颈绒。根部随头走，梢端随耳动。
    dst = img[y0:y1, x0:x1]
    spread = float(head56.smooth(w, 1.02, 1.94))
    a = (u - 242) / (0.54 + 0.46 * spread) + 247
    b = (v - 265 + p.ear * np.clip((97 - a) / 94, 0, 1)) / (0.54 + 0.46 * spread) + 137
    hair = cv.remap(mane(), full(np.stack([a, b], axis=2) * 2), None, cv.INTER_LINEAR)
    dst[:] = cv.add(
        hair[:, :, :3], cv.multiply(dst, cv.merge([255 - hair[:, :, 3]] * 3), scale=1 / 255)
    )
    if w <= 1.4:
        head58.face(img, p)
        return
    side = float(head56.smooth(w, 1.4, 2))
    jaw = side * head56.smooth(v, 304, 417)
    ink = profile.paint(p, u + jaw * np.clip((416 - u) * 0.21, 0, 38), v - 9 * jaw, full)
    lift = 99 * np.clip((0.74 - h) / 0.44, 0, 1)
    m = full(
        np.stack([(u - 265) / 0.86 + 144, (v - 268) / 0.86 - 65 + lift], axis=2) * 2
    )
    collar = cv.remap(head56.old.collar(), m, None, cv.INTER_LINEAR)
    collar = cv.convertScaleAbs(collar, alpha=1 - head56.smooth(w, 1.4, 1.65))
    ink = profile.over(ink, collar)
    dst[:] = np.minimum(
        255, ink[:, :, :3] + dst * (np.float32(255 - ink[:, :, 3:]) / 255)
    )


face = draw
