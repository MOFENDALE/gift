"""共用两端原画的材料坐标。"""

from functools import lru_cache
from math import pi, sin

import cv2 as cv
import front61
import head56
import numpy as np
from scipy.interpolate import RBFInterpolator
from v56.head.turn56 import LANDMARKS

from .muzzle import crown, key

# 同向旋转的高光、耳钱凸缘、耳廓和颌底。远眼和鼻翼另在前景收放。
MARKS = np.vstack(
    (
        LANDMARKS,
        [
            (275, 230, 339, 226),
            (247, 229, 319, 229),
            (244, 257, 320, 252),
            (281, 256, 351, 256),
            (238, 248, 313, 242),
            (288, 241, 357, 236),
            (257, 266, 331, 263),
            (265, 215, 336, 217),
            (218, 211, 293, 208),
            (224, 273, 307, 274),
            (195, 240, 273, 237),
            (209, 278, 290, 271),
            (270, 285, 345, 281),
            (273, 282, 347, 277),
            (291, 262, 362, 259),
            (308, 241, 376, 240),
            (83, 162, 113, 160),
            (78, 145, 111, 144),
            (130, 215, 168, 217),
            (119, 227, 162, 226),
            (102, 273, 143, 268),
            (118, 302, 170, 298),
            (103, 262, 160, 259),
            (144, 270, 205, 268),
            (135, 241, 194, 235),
            (119, 241, 169, 233),
            (114, 292, 173, 285),
            (115, 262, 174, 260),
            (105, 270, 163, 272),
            (114, 276, 171, 272),
            (141, 325, 189, 331),
            (148, 343, 202, 349),
            (154, 372, 218, 359),
            (207, 382, 262, 377),
            (235, 387, 280, 386),
            (210, 330, 300, 322),
            (186, 325, 256, 310),
            (248, 386, 292, 390),
            (307, 411, 371, 405),
            (327, 412, 377, 406),
            (352, 411, 397, 405),
            (372, 404, 410, 403),
            (286, 417, 349, 417),
            (288, 426, 339, 422),
            (259, 402, 310, 395),
            (352, 430, 390, 428),
            (371, 449, 378, 451),
        ],
    )
)


@lru_cache(13)
def grid(j):
    t = j / 12
    a, b = MARKS[:, :2], MARKS[:, 2:]
    dst = a + (b - a) * t
    x, y = a.T

    # 眉与瞳弧向前绕，后耳朝角根退，鼻尖先于颌尖。
    def hill(x0, y0, w, h):
        return np.exp(-(((x - x0) / w) ** 2 + ((y - y0) / h) ** 2))

    dst[:, 0] += sin(pi * t) * (
        6 * hill(270, 219, 145, 115)
        + 8 * hill(349, 277, 86, 74)
        - 8 * hill(403, 85, 55, 63)
    )
    dst[:, 1] += sin(pi * t) * (3 * hill(363, 302, 91, 85))
    strength = 28 + 230 * hill(404, 243, 57, 122)
    fit = RBFInterpolator(dst, np.column_stack((a - dst, b - dst)), smoothing=strength)
    v, u = np.mgrid[-40:580:6, -40:580:6]
    return np.float32(fit(np.column_stack((u.ravel(), v.ravel()))).reshape(*v.shape, 4))


ease = head56.smooth


def over(top, back):
    return cv.add(
        top, cv.multiply(back, cv.merge([255 - top[:, :, 3]] * 4), scale=1 / 255)
    )


def paint(p, u, v, full):
    t = min(1.0, (float(p.face[2]) - 1.4) / 0.6)
    i = min(11, int(12 * t))
    phase = t * 12 - i
    field = cv.addWeighted(grid(i), 1 - phase, grid(i + 1), phase, 0.0)
    shift = cv.remap(field, (u + 40) / 6, (v + 40) / 6, cv.INTER_CUBIC)

    def surface(side):
        j = 2 * side
        U = 475 + (u + shift[:, :, j] - 265) / 0.86
        V = 325 + (v + shift[:, :, j + 1] - 268) / 0.86
        mesh = cv.remap(
            head56.old.grid(1.0 if side else 0.4),
            U / 6,
            V / 6,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REPLICATE,
        )
        U += mesh[:, :, j]
        V += mesh[:, :, j + 1]
        tex = head56.texture(p, 1 if side else 0.4, U, V, side)
        ink = cv.remap(tex, full(np.stack((U, V), axis=2) * 2), None, cv.INTER_LINEAR)
        np.minimum(ink[:, :, :3], ink[:, :, 3:], out=ink[:, :, :3])
        return ink

    if t == 1:
        return surface(True)
    a, b = surface(False), surface(True)
    x, y = u + shift[:, :, 0], v + shift[:, :, 1]
    phase = 0.255 + 0.32 * ease(x, 140, 338) + 0.035 * ease(y, 175, 260)
    width = 0.051 - 0.020 * ease(x, 117, 197)
    near = (1 - ease(abs(x - 251), 43, 73)) * (1 - ease(abs(y - 237), 38, 63))
    phase += near * (0.54 - phase)
    width += near * (0.108 - width)
    eye = near * (1 - ease(abs(y - 236), 24, 45))
    # 两个镜内的同一对瞳光使用统一材质，一起转入，不交叉叠印。
    width = width + eye * (0.037 - width)
    ink = front61.rim(a, b, full(ease(t, phase - width, phase + width)))
    cap = cv.remap(
        crown(t, p),
        full(np.stack([u - 212, v - 22], axis=2) * 2),
        None,
        cv.INTER_LINEAR,
    )
    # 眉头前移时露出角根，角后只留一层耳廓。
    hard = ease(u, 211 + 21 * t, 219 + 23 * t) * (
        1 - ease(v, 100, 110 + 24 * ease(u, 316, 370))
    )
    crest = ease(v, 40, 110)
    cover = ease(t, 0.159 + 0.017 * crest, 0.191 + 0.026 * crest) * (
        1 - ease(t, 0.799 + 0.052 * crest, 0.826 + 0.047 * crest)
    )
    top = over(cap, np.uint8(ink * (1 - full(hard)[:, :, None]) + 0.5))
    dx = 240 + 26 * t
    bottom = 129 - 7 * t + 10 * ease(u, 325, 355) - 10 * ease(dx + 56 - u, 0, 53)
    patch = ease(u, dx - 16, dx + 4) * (1 - ease(v, bottom + 1, bottom + 7))
    ink = front61.mix(ink, top, full(patch * cover))
    # 只在远侧的背后留出纸面。牙弧到颏绒、近须到鼻珠均由新稿覆盖。
    left = ease(t, 0.034, 0.108)
    across = ease(u, 356, 420) * (1 - ease(v, 192, 235))
    lip = ease(v, 309, 356)
    # 按额镜、远眶、鼻翼、须、齿弧、颏绒的深度分别交笔。
    chip = ease(v, 348, 389)
    phase = (
        0.797
        + 0.048 * lip
        - 0.036 * across
        + 0.055 * chip
        + 0.018 * ease(u, 353, 410)
        + 0.032 * ease(v, 407, 449)
    )
    k = left * (1 - ease(t, phase - 0.011, phase + 0.010))
    tip = 402 + 13 * t
    trim = ease(u, tip - 5, tip + 1) * ease(v, 125, 138)
    trim = np.maximum(trim, ease(u, 397 + 14 * t, 413 + 15 * t) * ease(v, 226, 246))
    trim = np.maximum(trim, ease(u, 389, 397) * ease(v, 300, 312))
    trim = np.maximum(trim, ease(u, 351 + 15 * t, 362 + 15 * t) * ease(v, 385, 410))
    trim = np.maximum(
        trim,
        (1 - ease(u, 106 + 54 * t, 108 + 54 * t))
        * ease(v, 244, 259)
        * (1 - ease(v, 282, 310))
        * ease(t, 0.12, 0.22)
        * (1 - ease(t, 0.235, 0.30)),
    )
    ax = 256 + 48 * t
    part = cv.remap(
        key(t, p), full(np.stack([u - 40, v - 28], axis=2) * 2), None, cv.INTER_LINEAR
    )
    part[:, :, :3] = np.minimum(part[:, :, :3], part[:, :, 3:])
    target = over(part, np.uint8(ink * (1 - full(trim)[:, :, None]) + 0.5))
    strength = k * np.maximum.reduce(
        [
            ease(u, ax - 10, ax + 30) * ease(v, 293, 325),
            ease(u, 267 + 70 * t, 294 + 70 * t) * ease(v, 207, 221),
            ease(u, 299 + 63 * t, 316 + 50 * t) * ease(v, 124, 142),
        ]
    )
    strength *= 1 - (1 - ease(u, 305 + 15 * t, 331 + 20 * t)) * ease(v, 423, 434)
    medal = (1 - ease(abs(u - 132 - 51 * t), 42, 49)) * (1 - ease(abs(v - 265), 44, 55))
    strength = np.maximum(
        strength, medal * ease(t, 0.128, 0.202) * (1 - ease(t, 0.805, 0.843))
    )
    return front61.rim(ink, target, full(strength))
