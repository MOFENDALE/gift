"""玄雷转侧时，将暖口底色漫出的上须收回墨青。"""

from math import cos, radians, sin

import cv2 as cv
import numpy as np


def repair(rgba, base, p):
    """base 为同格金绣。只在玄雷的须内补色，保留原透明度。"""
    x, y, yaw, roll = map(float, p.face[:4])
    # 本轮步谱的斜站头心 x=698。以局部头心控制入笔，走跑位移另算。
    t = min(1.0, (x - 698) / 76)
    if t <= 0:
        return rgba
    side = p.sign
    cx = 480 + side * (x + p.dx - 640) * 0.75
    cy = y * 0.75
    c, s = cos(radians(roll)), sin(radians(roll))
    # 960 宽，按颌心和转角截取鼻下。远须随正侧过渡绕到鼻尖内缘。
    jaw = np.interp(yaw, [0, 1, 1.5, 1.8, 2], [0, 47, 78, 87, 96])
    mid = round(cx + side * (jaw + 23))
    h, w = base.shape[:2]
    roi = np.s_[
        max(0, int(cy) - 4) : min(h, int(cy) + 110),
        max(0, mid - 109) : min(w, mid + 109),
    ]
    dy, dx = np.ogrid[roi]
    dx = np.float32(dx - cx) * side
    dy = np.float32(dy - cy)
    u, v = dx * c + dy * s, dy * c - dx * s

    # 沿用 V6.1 ornaments61._beard 的鼻下连通判据。中间角的反卷较细，
    # 从金绣原图中分掉唇下牙弧，再扩回两粒短绒。
    r, g, b, a = cv.split(base[roi])
    fur = (a > 164) & (r > 167) & (g > 117) & (b > 71) & (v > 10) & (v < 91)
    core = cv.erode(
        fur.astype("uint8"), cv.getStructuringElement(cv.MORPH_ELLIPSE, (5, 5))
    )
    _, labels = cv.connectedComponents(core)
    root = np.interp(yaw, [0, 1, 1.4, 1.6, 1.8, 2], [3, 41, 79, 104, 127, 132])
    seeds = np.unique(labels[(abs(u - root) < 20) & (v > 29) & (v < 45)])
    hair = np.isin(labels, seeds[seeds > 0]).astype("uint8")
    hair = cv.dilate(hair, cv.getStructuringElement(cv.MORPH_ELLIPSE, (7, 7)))

    # 原有金卷和深色翘梢不动。用底稿毛束的亮暗做顺毛高光。
    dst = rgba[roi][:, :, :3]
    red, green, blue = cv.split(dst.astype("f"))
    mask = hair * np.clip((u - jaw + 71) / 12, 0, 1)
    mask *= np.clip((40 + blue - green) / 12, 0, 1) * np.clip(
        (red - blue + 37) / 20, 0, 1
    )
    mask *= np.clip((green - 85) / 39, 0, 1) * (t * t * (3 - 2 * t))
    light = np.clip((g.astype("f") - 150) / 105, 0, 1)
    sheen = np.clip((b.astype("f") - 212) / 31, 0, 1)
    ink = np.float32([29, 24, 45]) + light[:, :, None] * np.float32([66, 68, 82])
    ink += 42 * sheen[:, :, None]
    dst[:] = dst + (np.minimum(ink, dst) - dst) * mask[:, :, None] + 0.5
    return rgba
