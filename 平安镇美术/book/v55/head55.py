"""金绣转面与衔结。所有挂点都在缩放前的 1280 × 720 工作坐标内。"""

import math
import sys
from copy import copy
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(1, str(ROOT / "v54"))
import eyes  # isort: skip
import face53
import paint
from head.side import OUTLINE, grid

paint.heads["03"] = ((498, 317), 0.91, 0, [(573, 282, 36, 44)], OUTLINE)


def _at(p, front, oblique, side):
    x, y, w, r, *_ = p.face
    h = max(0.0, min(float(w), 2.0))
    a, b, t = (front, oblique, h) if h < 1 else (oblique, side, h - 1)
    dx, dy = (i + t * (j - i) for i, j in zip(a, b))
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    return x + c * dx - s * dy, y + s * dx + c * dy


def bite(p):
    """上唇下正中，红结中心在此，结头略压住须缘。"""
    return _at(p, (0, 73), (68, 71), (145, 88))


def anchor(p):
    """近耳钱下缘梅扣，带根竖直为零，正值顺时针。"""
    x, y = _at(p, (-177, 36), (-181, 65), (-91, 60))
    return [x, y, 9 + 0.5 * p.face[3]]


def face(img, p):
    q = copy(p)
    q.face = np.array(p.face, dtype=float)
    grip = getattr(p, "grip", 0.0)
    if grip:
        q.face[6] += (0.17 - q.face[6]) * grip
    if p.face[2] <= 1:
        eyes.face(img, q)
    else:
        profile(img, q)
    if grip:
        clamp(img, q, grip)


def clamp(img, p, grip):
    ratio = img.shape[1] / 1280.0
    x, y = map(float, bite(p))
    w, r = map(float, p.face[2:4])
    a = math.radians(r)
    c, s = math.cos(a), math.sin(a)
    x0, y0 = max(0, int((x - 205) * ratio)), max(0, int((y - 70) * ratio))
    x1, y1 = (
        min(img.shape[1], int((x + 160) * ratio)),
        min(img.shape[0], int((y + 175) * ratio)),
    )
    dy, dx = np.mgrid[y0:y1, x0:x1].astype("f") / ratio
    u = (dx - x) * c + (dy - y) * s
    v = (dy - y) * c - (dx - x) * s
    # 保留上唇弧，压合下颌。衔信只用正面到斜前。
    lip = 2 + 0.29 * abs(u) - w * 0.1 * u
    dist = v - lip
    jaw = np.clip(1 - ((u + 18 * w) / 94) ** 2, 0, 1)
    lift = grip * 25 * np.clip(dist / 6, 0, 1) * np.clip((114 - dist) / 72, 0, 1) * jaw
    img[y0:y1, x0:x1] = cv.remap(
        img,
        np.float32((dx - lift * s) * ratio),
        np.float32((dy + lift * c) * ratio),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )


@lru_cache(1)
def socket():
    d = face53.desk(np.zeros((240, 240, 3), np.uint8))
    d.paint("M14 57 Q37 12 76 23 Q105 31 105 78 Q104 113 48 95 Q21 85 14 57Z", "ffffff")
    return np.asarray(d.image)[:, :, 0:1] / np.float32(255)


def side_eye(gx, gy, lid, mood):
    tex = side_plate().copy()
    patch = tex[440:680, 1000:1240, :3]
    moved = cv.warpAffine(
        patch, np.float32([[1, 0, 15 * gx], [0, 1, 18 * gy]]), (240, 240)
    )
    patch[:] = np.uint8(patch + (np.float32(moved) - patch) * socket())
    if lid > 0:
        shade = eyes.feather(0, float(lid), mood)
        sub = tex[326:678, 972:1224, :3]
        ink = cv.resize(shade, (252, 352))
        sub[:] = np.uint8(
            np.minimum(255, ink[:, :, :3] + sub * (1 - ink[:, :, 3:4]) + 0.5)
        )
    return tex


def temple(tex, h):
    # 转出耳钱后的一绺朱绒，根在外耳之后，末端被白须压住。
    if h <= 0.24:
        return
    x = 75 - min(1, (h - 0.24) / 0.42) * 39
    d = face53.desk(np.zeros((432, 298, 4), np.uint8))
    d.paint(
        f"M90 11 Q{x - 7} 63 {x} 123 Q{x - 1} 152 67 156 Q92 159 121 196 L146 121 L143 26Z",
        (77, 118, 75, 96, "ba271c", "731516"),
        edge=3,
    )
    d.paint(f"M{x + 4} 123 Q{x - 1} 84 87 35 Q{x + 13} 75 {x + 4} 123Z", "da462b", 0.8)
    im = tex[414:846, 378:676]
    im[:] = cv.add(
        im,
        cv.multiply(
            np.asarray(d.image), cv.merge([255 - im[:, :, 3]] * 4), scale=1 / 255
        ),
    )


@lru_cache(1)
def side_plate():
    plate = paint.portrait("03").copy()
    patch = plate[446:816, 636:866]
    edge = patch[:, :, 3] - cv.erode(patch[:, :, 3], np.ones((9, 9), np.uint8))
    patch[:, :, :3] = np.uint8(
        patch[:, :, :3] * (1 - edge[:, :, None] / 285.0)
        + edge[:, :, None] * np.float32([0.29, 0.06, 0.07])
    )
    return plate


def hidden(tex, h):
    # 鼻卷从远眼前掠过，最后显出一小段眶边。
    r = np.clip((0.865 - h) / 0.12, 0, 1)
    if r <= 0:
        return
    x = 38 + 24 * r
    d = face53.desk(np.zeros((300, 200, 4), np.uint8))
    d.paint(
        f"M13 11 Q{x} 7 {x - 3} 43 Q{x - 4} 65 {x + 4} 82 Q{x + 12} 107 {x - 7} 131 L8 132Z",
        "fff0d0",
        edge=2.7,
    )
    d.paint(f"M20 40 Q{x - 10} 22 {x - 6} 79 Q{x + 6} 126 29 103Z", "6d1215", edge=2)
    d.paint(f"M22 46 Q{x - 15} 43 {x - 10} 80 Q{x - 6} 123 23 100Z", "fbad42")
    d.paint(f"M24 49 Q{x - 16} 43 {x - 13} 76 Q{x - 8} 107 23 92Z", "401014")
    d.paint(
        f"M{x - 19} 67 Q{x - 13} 58 {x - 13} 70 Q{x - 19} 78 {x - 19} 67Z", "fff7e8"
    )
    im = tex[360:660, 1280:1480]
    im[:] = cv.add(
        im,
        cv.multiply(
            np.asarray(d.image), cv.merge([255 - im[:, :, 3]] * 4), scale=1 / 255
        ),
    )


@lru_cache(1)
def collar():
    d = face53.desk(np.zeros((362, 424, 4), np.uint8))
    d.paint(
        "M24 39 Q49 18 73 11 L186 18 Q188 111 194 130 Q170 122 166 110 L168 142 Q149 136 134 120 Q136 139 128 147 Q108 146 89 117 Q89 129 93 137 Q70 125 55 105 Q57 118 62 123 Q28 110 38 89 Q30 94 26 97 Q29 82 34 76 Q18 64 24 39Z",
        (98, 134, 68, 72, "ffe5c5", "a54a31"),
        edge=2.6,
    )
    d.paint(
        "M60 69 Q97 73 124 70 Q109 77 108 82 L132 83 Q128 95 129 108 L117 96 Q113 109 126 141 Q92 123 83 94 L86 118 Q65 105 60 69Z",
        (104, 105, 53, 37, "fff3d7", "e4aa85"),
    )
    d.paint(
        "M128 80 Q134 104 144 111 L143 98 Q153 106 163 132 Q142 125 128 80Z", "fff2d6"
    )
    d.paint(
        "M90 80 Q102 100 115 110 L110 93 L124 106 Q127 87 144 82 Q104 73 90 80Z",
        "b45940",
        0.32,
    )
    d.paint(
        "M22 44 Q20 56 33 74 L27 69 Q28 87 38 97 L37 90 Q47 105 61 110 Q44 87 57 67 Q44 72 22 44Z",
        (38, 86, 28, 22, "ffdcb0", "ae482f"),
    )
    return np.asarray(d.image)


def profile(img, p):
    x, y, w, r, gx, gy, jaw = map(float, p.face)
    h = min(1.0, w - 1.0)
    k = img.shape[1] / 1280.0
    x0, y0 = max(0, int((x - 310) * k)), max(0, int((y - 335) * k))
    x1, y1 = (
        min(img.shape[1], int((x + 335) * k)),
        min(img.shape[0], int((y + 348) * k)),
    )
    height, width = y1 - y0, x1 - x0
    a = math.radians(r)
    c, s = math.cos(a) / 0.86, math.sin(a) / 0.86
    X, Y = np.meshgrid(
        (np.arange(1, width + 3, 3, dtype="f") + x0) / k - x,
        (np.arange(1, height + 3, 3, dtype="f") + y0) / k - y,
    )
    u, v = 475 + X * c + Y * s, 325 + Y * c - X * s
    delta = cv.remap(
        grid(float(h)),
        np.float32(u / 6),
        np.float32(v / 6),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )

    def project(side):
        i = 2 if side else 0
        U = u + delta[:, :, i]
        V = v + delta[:, :, i + 1]
        if side:
            sway = np.clip((246 - V) / 133, 0, 1) * np.clip((493 - U) / 72, 0, 1)
            U += p.ear * sway * (498 - U) / 205
            V += p.ear * sway
            j = np.clip((U - 631) / 106, -1, 1)
            top = 417 - 24 * j
            lower = 478 - 12 * j
            amount = 39
            tex = side_eye(gx, gy, p.lid, p.mood)
            hidden(tex, h)
        else:
            ease = np.clip((h - 0.48) / 0.36, 0, 1)
            # 先把远耳折进冠后，远眼逐步变窄，鼻球沿右侧越出。
            fold = np.clip((U - 566) / 45, 0, 1) * np.clip((184 - V) / 78, 0, 1)
            V -= fold * ease * 15
            V += (
                np.clip((U - 620) / 95, 0, 1) * np.clip((199 - V) / 35, 0, 1) * 6 * ease
            )
            skin = np.clip((V - 130) / 94, 0, 1) * np.clip((341 - V) / 50, 0, 1)
            U += skin * np.maximum(U - 589, 0) * ease**2 * 0.42
            U -= (
                7
                * ease
                * np.clip((U - 475) / 75, 0, 1)
                * np.clip((653 - U) / 49, 0, 1)
                * np.clip((V - 270) / 69, 0, 1)
                * np.clip((421 - V) / 65, 0, 1)
            )
            sway = np.clip((228 - V) / 133, 0, 1) * np.clip(
                (abs(U - 475) - 87) / 77, 0, 1
            )
            U += p.ear * sway * (475 - U) / 205
            V += p.ear * sway
            j = np.clip((U - 550) / 114, -1, 1)
            top = 402 + 35 * abs(j) ** 1.55 - 12 * j
            lower = 485 - 9 * j
            amount = 53
            token = eyes._mode.set(p.mood)
            try:
                tex = eyes.expression("01", gx, gy, p.lid)
            finally:
                eyes._mode.reset(token)
            temple(tex, h)
        V += (
            (1 - jaw)
            * amount
            * np.clip(
                (V - top) / np.maximum(11, lower - top - (amount - 8) * (1 - jaw)), 0, 1
            )
            * (1 - 0.24 * j * j)
        )
        m = cv.resize(
            np.stack([U, V], axis=2).astype("f") * 2, (u.shape[1] * 3, u.shape[0] * 3)
        )
        return cv.remap(tex, m[:height, :width], None, cv.INTER_LINEAR)

    if h <= 0.65:
        ink = project(False)
    elif h >= 0.897:
        ink = project(True)
    else:
        oblique = project(False)
        side = project(True)
        # 在近耳、眉弧、颏和鼻尖之间错开，各自转入。
        a = u + delta[:, :, 0]
        b = v + delta[:, :, 1]
        phase = np.where((a < 307) & (b < 394), 0.667, 0.696)
        phase = np.where((a > 375) & (b < 150), 0.696, phase)
        phase = np.where((a > 474) & (b < 345), 0.743, phase)
        phase = np.where((b > 314) & (a > 441), 0.752, phase)
        phase = np.where((b > 392) & (a > 326), 0.752, phase)
        phase = np.where((a > 450) & (b < 329) & (b > 297), 0.752, phase)
        phase = cv.GaussianBlur(np.float32(phase), (0, 0), 2 * k)
        weight = np.clip(0.5 + (h - phase) / 0.009, 0, 1)
        weight = cv.resize(np.float32(weight), (u.shape[1] * 3, u.shape[0] * 3))[
            :height, :width, None
        ]
        contour = oblique[:, :, 3:].astype("i") + side[:, :, 3:] < 509
        weight = np.where(contour, np.rint(weight), weight)
        ink = np.uint8(oblique + (side.astype("f") - oblique) * weight + 0.5)
    if h > 0.3:
        # 领下的暖绒在颏与肩之间，先随耳根转出，最后才被髭须遮住。
        lift = 99 * np.clip((0.74 - h) / 0.44, 0, 1)
        collar_uv = cv.resize(
            np.float32(np.stack([u - 331, v - 390 + lift], axis=2) * 2),
            (u.shape[1] * 3, u.shape[0] * 3),
        )
        fur = cv.remap(collar(), collar_uv[:height, :width], None, cv.INTER_LINEAR)
        ink = cv.add(
            ink, cv.multiply(fur, cv.merge([255 - ink[:, :, 3]] * 4), scale=1 / 255)
        )
    dst = img[y0:y1, x0:x1]
    dst[:] = np.minimum(
        255, ink[:, :, :3] + dst * np.float32(255 - ink[:, :, 3:]) / 255
    )
