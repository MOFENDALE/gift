"""跟随原画露出的虹膜，保留画好的睫、眼白和鼻珠。"""

from copy import copy
from math import cos, radians, sin

import cv2 as cv
import numpy as np

from .brush import repaint, smooth

import embroidery  # isort: skip


def costume(alpha, q, id):
    """给 render61.raw 的 960×540 RGBA 工作图原位上色。"""
    if id == "red":
        return alpha
    brush = embroidery.paint if id == "pink" else repaint
    if q.lid >= 0.91:
        return brush(alpha, q, id, "festival")
    return _iris(alpha, q, id, brush, "festival")


def daily(alpha, q, id, key, brush):
    """睁眼沿用日常接点稿。眼帘下压时，只给露出的琥珀瞳上色。"""
    if id == "red" or not 0 < q.lid < 0.91:
        return brush(alpha, q, id, key)
    opening = smooth(q.lid, 0, 0.17)
    if opening < 1:
        awake = brush(alpha.copy(), q, id, key)
    _iris(alpha, q, id, brush, key)
    if opening < 1:
        cv.addWeighted(alpha, opening, awake, 1 - opening, 0, dst=alpha)
    return alpha


def _iris(alpha, q, id, brush, key):
    # V60 只在两处染瞳时读取 lid。用同一张已画好眼帘的脸分别取底色和瞳色，
    # 露多少由实际画面决定，避免眼睛尚未闭严时又变回金色。
    base = alpha.copy()
    pose = copy(q)
    x, y, w, roll = map(float, q.face[:4])
    scale = float(getattr(q, "scale", 1))
    cx, cy = 480 + (x - 640) * scale * 0.75, 270 + (y - 360) * scale * 0.75
    if key != "festival":
        # 左跑的摄影机反向，脸的原画坐标仍是朝右的。
        sign = getattr(q, "sign", 1)
        cx = 480 + sign * (cx - 480 + 0.75 * getattr(q, "dx", 0))
        cy += 0.75 * getattr(q, "dy", 0)
        w, roll = w * sign, roll * sign
    radius = int(192 * scale) + 3
    left, top = max(0, int(cx) - radius), max(0, int(cy) - radius)
    eye = np.s_[top : int(cy) + radius, left : int(cx) + radius, :3]
    r, g, b = cv.split(alpha[eye].astype("f"))
    # 金绣原瞳下沿为琥珀色。蓝通道排除亮绒和高光，色差排除酒红睫线及黑瞳。
    glaze = (
        np.clip((108 - b) / 42, 0, 1)
        * np.clip((r - g - 16) / 26, 0, 1)
        * np.clip((g - b - 8) / 32, 0, 1)
    )

    # 两颗鼻珠与虹膜同色。按鼻珠外缘实量值在随头滚转的坐标上让出鼻梁。
    yaw = [0, 1, 1.4, 1.7, 2]
    near = np.interp(abs(w), yaw, [-44, -10, 32, 65, 86])
    far = np.interp(abs(w), yaw, [49, 84, 105, 116, 120])
    angle = radians(roll)
    u = (np.arange(r.shape[1], dtype="f") + left - cx) * cos(angle)
    v = (np.arange(r.shape[0], dtype="f") + top - cy) * sin(angle)
    lateral = (u + v[:, None]) * (1 if w >= 0 else -1) / scale
    glaze *= np.clip(np.maximum(near - lateral, lateral - far) / 4, 0, 1)
    pose.lid = 1.0
    brush(base, pose, id, key)
    pose.lid = 0.0
    brush(alpha, pose, id, key)
    alpha[eye] = (
        base[eye] + (alpha[eye].astype("f") - base[eye]) * glaze[:, :, None] + 0.5
    )
    return alpha
