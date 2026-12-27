"""金绣中间角。保留既有头心、表情和世界挂点。"""

import math

import cv2 as cv
import numpy as np

from score import produce  # noqa: F401  初始化 V55 的原画路径。

# isort: split
import head55 as old
from v56.head.turn56 import field

anchor, bite = old.anchor, old.bite


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def far_eye(h):
    # 鼻梁从外眼前掠过，眦尖、巩膜和瞳光由冠后的眶扇压住。
    k = 1 - smooth(h, 0.67, 0.917)
    x = 25 + 33 * k
    d = old.face53.desk(np.zeros((304, 160, 4), np.uint8))
    d.paint(
        f"M6 83 Q{x - 14} 92 {x - 11} 113 Q{x - 12} 128 7 141Z",
        (19, 128, 36, 23, "cf4526", "741314"),
        edge=1.6,
    )
    d.paint(
        f"M6 8 C{x + 3} 10 {x - 10} 53 {x} 79 Q{x + 5} 96 {x + 1} 102 L{x} 99 Q{x} 119 {x - 17} 115 Q13 120 4 89Z",
        (x - 14, 94, 28, 42, "fff7e7", "e7b089"),
        edge=1.6,
    )
    d.paint(f"M11 31 C{x} 1 {x + 6} 119 14 99Z", "601714", edge=1.2)
    d.paint(f"M13 41 C{x - 10} 20 {x + 9} 111 16 100Z", "ffe7c8")
    d.paint(
        f"M12 47 C{x - 15} 25 {x + 5} 109 18 99Z",
        (x - 15, 93, 14, 23, "ffae39", "71201c"),
        edge=1.3,
    )
    d.paint(f"M16 56 C{x - 15} 24 {x - 3} 107 19 91Z", "36111d")
    if k > 0.35:
        d.paint(
            f"M{x - 25} 60 Q{x - 20} 51 {x - 18} 64 Q{x - 21} 74 {x - 25} 60Z",
            "fff9eb",
            smooth(k, 0.35, 0.78),
        )
    return np.asarray(d.image.convert("RGBa"))


def tip(h):
    # 在正侧稿完全露出之前，鼻尖由正面上翘的小心形转到侧面，亮面先走。
    t = smooth(h, 0.592, 0.827)
    left = 28 + 15 * t
    x = 47 + 40 * t
    bottom = 30 + 35 * t
    d = old.face53.desk(np.zeros((170, 200, 4), np.uint8))
    d.paint(
        f"M{left} 14 Q{left + 7} 3 {left + 15} 11 C{x + 2} 8 {x + 7} 29 {bottom} 57 Q{bottom - 9} 49 {left + 2} 41 Q{left + 4} 25 {left} 14Z",
        (left + 12, 13, 25, 40, "ffad8b", "ae1614"),
        edge=2,
    )
    d.paint(
        f"M{left + 3} 15 Q{x - 8} 4 {x - 2} 28 Q{x - 6} 16 {left + 5} 18Z",
        "ffce99",
        0.87,
    )
    d.paint(
        f"M{x - 3} 34 Q{x - 12} 55 {bottom} 54 Q{bottom - 6} 35 {left + 4} 22 Q{left + 22} 35 {x - 3} 34Z",
        "921211",
        0.7,
    )
    d.paint(
        f"M{left - 31} 42 C{left - 41} 16 {left + 15} 4 {bottom} 56 Q{bottom - 9} 49 {left - 18} 50 Q{left - 27} 50 {left - 31} 42Z",
        (left - 4, 26, 23, 25, "fff1ae", "dc7927"),
        edge=2,
    )
    d.paint(
        f"M{left - 22} 36 Q{left - 20} 27 {left - 12} 27 Q{left} 27 {left - 5} 45 Q{left - 18} 50 {left - 22} 36Z",
        (left - 10, 29, 14, 14, "ed5632", "710e10"),
        edge=1.5,
    )
    return np.asarray(d.image.convert("RGBa"))


def tuft(h):
    # 远侧的一绺颏毛沿下颌斜退。嘴边与颏尖分别受力。
    t = smooth(h, 0.6, 0.91)
    x = 103 - 58 * t
    d = old.face53.desk(np.zeros((286, 192, 4), np.uint8))
    d.paint(
        f"M5 3 L{x - 9} 7 Q{x + 5} 38 {x - 4} 72 L{x - 11} 59 Q{x - 9} 85 {x - 26} 105 L{x - 27} 89 Q{x - 30} 115 3 132Z",
        (x - 12, 84, 38, 52, "fff3df", "d89370"),
        edge=2.5,
    )
    d.paint(
        f"M{x - 29} 74 Q{x - 22} 68 {x - 18} 54 Q{x - 14} 79 {x - 24} 93 L{x - 24} 87 L{x - 32} 98Z",
        "fff4dc",
    )
    return np.asarray(d.image.convert("RGBa"))


def arc(h):
    # 远嘴角先松离胡须。后槽牙藏入时，舌尖与牙床沿同一椭圆走。
    t = smooth(h, 0.604, 0.783)
    x = 132 + 12 * t
    y = 29 + 21 * t
    d = old.face53.desk(np.zeros((206, 346, 4), np.uint8))
    d.paint(
        f"M19 83 C68 96 126 85 {x - 7} 72 Q{x + 1} 66 {x - 2} 57 Q{x + 1} 45 {x - 11} 19 L{x - 18} 14 Q{x - 21} 45 100 52 L16 68Z",
        (66, 79, 82, 17, "ed6c41", "9e1e16"),
        edge=2,
    )
    d.paint(
        f"M20 72 Q48 91 {x - 17} 65 Q{x + 4} 58 {x} {y} L{x - 13} 19 Q{x - 17} 49 83 53 L17 58Z",
        (69, 60, 58, 26, "b33320", "741016"),
        edge=2,
    )
    d.paint(f"M68 79 Q111 75 {x - 8} 64 Q117 74 68 79Z", "ff9561", 0.85)
    d.paint(
        f"M24 63 Q69 85 {x - 20} 55 Q{x - 2} 47 {x - 17} 20 L{x - 22} 21 Q{x - 22} 45 94 49 Q65 57 38 48Z",
        (82, 61, 72, 37, "fffdf4", "f6bd9a"),
        edge=1.9,
    )
    d.paint("M40 49 Q36 57 33 67 L35 67 Q37 56 42 49Z", "a03624")
    d.paint("M64 53 L61 71 L63 71 Q65 56 66 53Z", "821d14")
    d.paint(
        f"M87 51 Q{92 + t * 2} 56 {91 + t * 2} 66 L{93 + t * 2} 65 Q{94 + t * 2} 57 89 50Z",
        "8b2017",
    )
    d.paint(
        f"M{x - 30} 42 Q{x - 26} 42 {x - 23} 56 Q{x - 24} 41 {x - 30} 42Z", "8d1e15"
    )
    d.paint(
        f"M{x - 21} 30 Q{x - 12} 27 {x - 11} 41 Q{x - 16} 30 {x - 21} 33Z", "8d1e15"
    )
    d.paint(
        f"M39 47 Q62 55 94 47 Q{x - 21} 42 {x - 21} 29 Q{x - 19} 50 83 52 Q62 56 39 47Z",
        "5b0b0b",
    )
    img = np.asarray(d.image.convert("RGBa"))
    v, u = np.mgrid[: img.shape[0], : img.shape[1]]
    return np.uint8(img * (smooth(u, 63, 124) * smooth(v, 43, 68))[:, :, None] + 0.5)


def near_eye(h, gx, gy):
    # 同一层内移动两枚高光与瞳心，外眼角比瞳先转，眼眶下沿留在眉绒内。
    t = smooth(h, 0.45, 0.81)
    iris = 79 + gx * (13 - 5 * t)
    cy = 71 + gy * 8
    d = old.face53.desk(np.zeros((262, 276, 4), np.uint8))
    d.paint(
        "M16 60 C17 32 41 18 65 18 C96 18 118 42 118 75 C118 126 11 131 16 60Z",
        (64, 78, 63, 72, "fffcf2", "eacbaa"),
        edge=4.5,
        ink="4b0c14",
    )
    d.paint("M16 75 Q17 9 85 21 Q32 21 16 75Z", "64161d")
    d.paint(
        f"M{iris - 38} {cy} C{iris - 37} {cy - 57} {iris + 36} {cy - 60} {iris + 38} {cy} C{iris + 37} {cy + 52} {iris - 38} {cy + 52} {iris - 38} {cy}Z",
        (iris - 3, cy + 43, 43, 54, "ffd146", "5e0b12"),
        edge=2.2,
    )
    d.paint(
        f"M{iris - 35} {cy + 11} Q{iris - 35} {cy - 50} {iris + 21} {cy - 29} Q{iris - 35} {cy - 59} {iris - 35} {cy + 11}Z",
        "fb6729",
        0.66 * (1 - t),
    )
    d.paint(
        f"M{iris - 28} {cy - 1} C{iris - 28} {cy - 41} {iris + 26} {cy - 41} {iris + 26} {cy - 1} C{iris + 28} {cy + 35} {iris - 25} {cy + 37} {iris - 28} {cy - 1}Z",
        (iris, cy + 27, 34, 35, "54121a", "2b0a14"),
    )
    for dx, dy, r, c in [
        (14, -13, 9.2, "fffdfb"),
        (-16 - 3 * t, -12 + 3 * t, 5, "fff5f0"),
        (-19 - 6 * t, 13 + 2 * t, 4.3, "ffeb92"),
        (19 - 5 * t, 11 + 7 * t, 3.6, "ffdf66"),
    ]:
        x, y = iris + dx, cy + dy
        d.paint(
            f"M{x - r} {y} C{x - r} {y - 1.34 * r} {x + r} {y - 1.34 * r} {x + r} {y} C{x + r} {y + 1.34 * r} {x - r} {y + 1.34 * r} {x - r} {y}Z",
            c,
        )
    d.paint(
        f"M5 26 C35 37 48 4 86 22 Q113 35 118 68 C99 {7 + 14 * t} 33 {2 + 26 * t} 19 76 L{13 - 3 * t} 62 L17 42 L10 43 L17 35 Q9 33 5 26Z",
        (33, 47, 67, 54, "701420", "420b10"),
    )
    return np.asarray(d.image.convert("RGBa"))


def ear_tip(h):
    # 转背露出的远耳尖，先卷掉内耳金色，再藏进角座后面。
    k = 1 - smooth(h, 0.597, 0.738)
    x = 42 + 27 * k
    y = 29 - 21 * k
    d = old.face53.desk(np.zeros((174, 226, 4), np.uint8))
    d.paint(
        f"M6 44 Q10 10 {x - 17} 24 Q{x - 4} 19 {x} {y} Q{x + 20} {y + 17} {x + 24} 39 L{x + 26} 35 Q{x + 36} 57 {x + 17} 71 L14 70Z",
        (x, 16, 42, 51, "fa6236", "841618"),
        edge=2.2,
    )
    d.paint(
        f"M{x - 6} 51 Q{x + 8} 36 {x + 5} {y + 13} Q{x + 20} 41 {x + 18} 57Z",
        "6b1111",
        0.8,
    )
    d.paint(
        f"M{x + 7} 54 Q{x + 11} 36 {x + 9} {y + 21} Q{x + 17} 42 {x + 16} 54Z",
        "ffb851",
        0.61 * k,
    )
    return np.asarray(d.image.convert("RGBa"))


def texture(p, h, u, v, side):
    gx, gy, jaw = map(float, p.face[4:])
    if side:
        tex = old.side_eye(
            gx + 0.45 * gx * (1 - smooth(h, 0.62, 0.8)), gy, p.lid, p.mood
        )
        sway = np.clip((246 - v) / 133, 0, 1) * np.clip((493 - u) / 72, 0, 1)
        u += p.ear * sway * (498 - u) / 205
        v += p.ear * sway
        j = np.clip((u - 631) / 106, -1, 1)
        top = 417 - 24 * j
        lower = 478 - 12 * j
        amount = 39
    else:
        token = old.eyes._mode.set(p.mood)
        try:
            tex = old.eyes.expression(
                "01", gx * (1 - 0.32 * smooth(h, 0.44, 0.64)), gy, p.lid
            )
        finally:
            old.eyes._mode.reset(token)
        old.temple(tex, 0.4)
        sway = np.clip((228 - v) / 133, 0, 1) * np.clip((abs(u - 475) - 87) / 77, 0, 1)
        u += p.ear * sway * (475 - u) / 205
        v += p.ear * sway
        j = np.clip((u - 550) / 114, -1, 1)
        top = 402 + 35 * abs(j) ** 1.55 - 12 * j
        lower = 485 - 9 * j
        amount = 53
    v += (
        (1 - jaw)
        * amount
        * np.clip(
            (v - top) / np.maximum(11, lower - top - (amount - 8) * (1 - jaw)), 0, 1
        )
        * (1 - 0.24 * j * j)
    )
    return tex


def face(img, p, *, lashes=None):
    x, y, w, roll = map(float, p.face[:4])
    jaw = p.face[6]
    # 仅重排开场转向与回身。未经过正侧的后续镜头及常驻保持同一画笔。
    if (
        w <= 1.4
        or w >= 2
        or getattr(p, "grip", 0)
        or getattr(p, "t", 0) >= 138
        or (p.lid > 0 and lashes is None)
    ):
        old.face(img, p)
        return
    h = w - 1
    k = img.shape[1] / 1280
    x0, y0 = max(0, int((x - 315) * k)), max(0, int((y - 330) * k))
    x1, y1 = (
        min(img.shape[1], int((x + 335) * k)),
        min(img.shape[0], int((y + 334) * k)),
    )
    height, width = y1 - y0, x1 - x0
    a = math.radians(roll)
    c, s = math.cos(a), math.sin(a)
    X, Y = np.meshgrid(
        (np.arange(1, width + 3, 3, dtype="f") + x0) / k - x,
        (np.arange(1, height + 3, 3, dtype="f") + y0) / k - y,
    )
    u, v = 265 + X * c + Y * s, 268 + Y * c - X * s
    shift = cv.remap(field(h), (u + 40) / 6, (v + 40) / 6, cv.INTER_CUBIC)

    def full(z):
        return cv.resize(z, (u.shape[1] * 3, u.shape[0] * 3))[:height, :width]

    def paint(side):
        i = 2 * side
        U, V = (
            475 + (u + shift[:, :, i] - 265) / 0.86,
            325 + (v + shift[:, :, i + 1] - 268) / 0.86,
        )
        if side:
            # 收短尚未露出须面的鼻珠，远鼻翼贴着绒缘走。
            U += (
                36
                * (1 - smooth(h, 0.65, 0.842))
                * smooth(u, 409, 452)
                * smooth(v, 231, 252)
                * (1 - smooth(v, 285, 306))
            )
        elif h > 0.566:
            t = smooth(h, 0.55, 0.65) * smooth(u, 333, 380) * (1 - smooth(v, 91, 150))
            V -= 6 * t
            U += 11 * t
        delta = cv.remap(
            old.grid(1.0 if side else 0.4),
            U / 6,
            V / 6,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REPLICATE,
        )
        U += delta[:, :, i]
        V += delta[:, :, i + 1]
        tex = texture(p, h, U, V, side)
        ink = cv.remap(tex, full(np.stack((U, V), axis=2) * 2), None, cv.INTER_LINEAR)
        np.minimum(ink[:, :, :3], ink[:, :, 3:4], out=ink[:, :, :3])
        return ink

    if hasattr(p, "profile_ink") and 0.47 < h < 0.92:
        ink = p.profile_ink(p, u, v, shift, full, paint)
    elif h <= 0.514:
        ink = paint(False)
    elif h >= 0.9:
        ink = paint(True)
    else:
        first = paint(False)
        last = paint(True)
        a, b = u + shift[:, :, 0], v + shift[:, :, 1]
        # 冠角与远耳向后收，接着是远眶，鼻翼和远侧下颌最后掩入。
        phase = 0.552 + 0.054 * smooth(a, 144, 200) + 0.055 * smooth(a, 283, 332)
        phase += 0.032 * smooth(a, 318, 360) * smooth(b, 275, 291)
        phase += 0.009 * smooth(a, 309, 375) * smooth(b, 316, 369)
        phase -= 0.021 * smooth(a, 308, 342) * (1 - smooth(b, 261, 276))

        phase = np.minimum(
            phase, 0.70 - 0.057 * smooth(a, 364, 388) * (1 - smooth(b, 333, 357))
        )
        phase = np.where(b < 172, 0.605 + 0.036 * smooth(a, 235, 284), phase)
        spread = 0.008 - 0.006 * smooth(a, 160, 194)
        spread += 0.013 * smooth(b, 279, 320) * (1 - smooth(a, 260, 353))
        near = (
            smooth(a, 168, 193)
            * (1 - smooth(a, 288, 316))
            * smooth(b, 147, 194)
            * (1 - smooth(b, 276, 303))
        )
        spread += 0.057 * near
        weight = full(smooth(h, phase - spread, phase + spread))[:, :, None]
        edge = (first[:, :, 3:] < 250) | (last[:, :, 3:] < 250)
        weight = np.where(edge, np.float32(weight >= 0.5), weight)
        ink = np.uint8(first + (last.astype("f") - first) * weight + 0.5)

    def details(part, left, top, alpha=1, above=False, near=False):
        a, b = (u + shift[:, :, 0], v + shift[:, :, 1]) if near else (u, v)
        uv = full(np.stack([a - left, b - top], axis=2).astype("f") * 2)
        patch = cv.remap(part, uv, None, cv.INTER_LINEAR)
        if alpha < 1:
            patch = cv.convertScaleAbs(patch, alpha=alpha)
        a, b = (patch, ink) if above else (ink, patch)
        ink[:] = cv.add(
            a, cv.multiply(b, cv.merge([255 - a[:, :, 3]] * 4), scale=1 / 255)
        )

    if 0.46 < h < 0.80:
        eye = near_eye(h, *p.face[4:6])
        details(
            lashes(eye, p, h, True) if lashes else eye,
            182,
            172,
            smooth(h, 0.46, 0.50) * (1 - smooth(h, 0.776, 0.8)),
            True,
            True,
        )
    if not hasattr(p, "profile_ink"):
        if 0.604 < h < 0.739:
            details(ear_tip(h), 333, 63)
        if 0.64 < h < 0.91:
            eye = far_eye(h)
            details(lashes(eye, p, h, False) if lashes else eye, 402, 150)
        if 0.64 < h < 0.802:
            details(tip(h), 379, 244, 1 - smooth(h, 0.774, 0.802), True)
        if 0.64 < h < 0.766:
            details(arc(h), 280, 340 - (0.87 - jaw) * 45, 1, True)
        if 0.68 < h < 0.875:
            details(tuft(h), 348, 352 - (1 - jaw) * 40)
    lift = 99 * np.clip((0.74 - h) / 0.44, 0, 1)
    collar_uv = full(
        np.stack(((u - 265) / 0.86 + 144, (v - 268) / 0.86 - 65 + lift), axis=2).astype(
            "f"
        )
        * 2
    )
    fur = cv.remap(old.collar(), collar_uv, None, cv.INTER_LINEAR)
    np.minimum(fur[:, :, :3], fur[:, :, 3:], out=fur[:, :, :3])
    ink = cv.add(
        ink, cv.multiply(fur, cv.merge([255 - ink[:, :, 3]] * 4), scale=1 / 255)
    )
    dst = img[y0:y1, x0:x1]
    dst[:] = np.minimum(
        255, ink[:, :, :3] + dst * np.float32(255 - ink[:, :, 3:]) / 255
    )
