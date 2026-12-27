"""专场远鬓与玄雷髭须。原饰件按原尺寸入画，随转头从眉绒后遮入。"""

from math import cos, radians, sin
from types import FunctionType, SimpleNamespace

import cv2 as cv
import numpy as np
from seams import eyes
from seams.brush import paint, plate, smooth, stamp


def _local(q, u, v):
    x, y, _, roll = q.face[:4]
    a = radians(roll)
    s = float(q.scale)
    return (
        480 + s * ((x - 640) * 0.75 + u * cos(a) - v * sin(a)),
        270 + s * ((y - 360) * 0.75 + u * sin(a) + v * cos(a)),
    )


def _patch(q, x, y, radius):
    s = float(q.scale)
    a = radians(q.face[3])
    left = max(0, int(x - radius * s) - 2)
    t = max(0, int(y - radius * s) - 2)
    r = min(960, int(x + radius * s) + 3)
    b = min(540, int(y + radius * s) + 3)
    dx = (np.arange(left, r, dtype="f") - float(x)) / s
    dy = (np.arange(t, b, dtype="f")[:, None] - float(y)) / s
    return np.s_[t:b, left:r], dx * cos(a) + dy * sin(a), dy * cos(a) - dx * sin(a)


def _temple(rgb, q, lion, tex):
    # 角度越大，远耳越靠外。按眉骨弧切走内下沿，宝珠与花瓣保持原比例。
    t = float(q.face[2])
    scale = float(q.scale)
    lift = getattr(q, "ear", 0)
    turn = smooth(t, 0.27, 1)
    x, y = _local(q, 104 - 8 * t + 25 * turn, -94 - 6 * t - 0.18 * lift)
    box, u, v = _patch(q, x, y, 51)
    # 只在遮挡边缘留一个屏幕像素的抗锯齿。
    edge = (
        0.64 * u - v - 0.008 * u * u - (t - 0.75) * 114 - 290 * max(t - 0.755, 0) ** 2
    )
    visible = np.clip(edge * scale + 0.5, 0, 1)[:, :, None]
    win = rgb[box]
    prev = win.copy()
    pin = eyes.embroidery.pin if lion == "pink" else stamp
    pin(
        rgb,
        tex,
        x,
        y,
        -93 * 0.72 * scale,
        94 * 0.72 * scale,
        q.face[3] + 7 + 0.38 * lift,
    )
    win[:] = prev + (win.astype("f") - prev) * visible + 0.5


def _beard(src, q):
    # 旧画笔的暖口椭圆盖住了须下沿。只取鼻下连通的奶绒，不给牙列着墨。
    t = float(q.face[2])
    x, y = _local(q, 15, 45)
    box, u, v = _patch(q, x, y, 184)
    u += 15
    v += 45
    r, g, b, a = cv.split(src[box])
    flax = (a > 170) & (r > 185) & (g > 149) & (b > 109) & (v > 10) & (v < 91)
    # 先断开嘴角贴到上须的细牙弧，再把连通的须片扩回毛边。
    d = round(q.scale * 5)
    core = cv.erode(
        flax.astype("uint8"),
        cv.getStructuringElement(cv.MORPH_ELLIPSE, (d * 2 + 1, d * 2 + 1)),
    )
    _, labels = cv.connectedComponents(core)
    bridge = np.interp(t, [0, 1, 1.4, 1.6, 1.8, 2], [3, 41, 79, 104, 127, 132])
    picks = np.unique(labels[(abs(u - bridge) < 20) & (v > 29) & (v < 45)])
    hair = np.isin(labels, picks[picks != 0]).astype("uint8")
    hair = cv.dilate(
        hair, cv.getStructuringElement(cv.MORPH_ELLIPSE, (d * 2 + 5, d * 2 + 5))
    )
    mask = (
        hair
        * np.clip((g.astype("f") - 82) / 50, 0, 1)
        * np.clip((b.astype("f") - 49) / 50, 0, 1)
    )
    ramp = np.clip((g.astype("f") - 150) / 105, 0, 1)
    ink = np.float32([39, 34, 55]) + ramp[:, :, None] * np.float32([66, 68, 82])
    return box, cv.GaussianBlur(mask, (3, 3), 0.48)[:, :, None], ink


def costume(alpha, q, id):
    """Same in-place RGBA contract as seams.eyes.costume, for shows only."""
    t = float(q.face[2])
    black = id == "black"
    if id == "red" or not (0.27 < t < 1 or black):
        return eyes.costume(alpha, q, id)
    original = eyes.embroidery.pin if id == "pink" else stamp
    crown = plate(id, "crown")
    beard = plate(id, "moustache") if black else None
    if black:
        box, mask, ink = _beard(alpha, q)

    def place(rgb, tex, x, y, w, h, rot, opacity=1.0, curve=0.0, head=None):
        if tex is crown and 0.27 < t < 1:
            if w > 0:
                original(rgb, tex, x, y, w, h, rot, opacity)
                _temple(rgb, q, id, tex)
            return
        if black and tex is beard:
            if w < 0:
                return
            win = rgb[box]
            win[:] = win + (np.minimum(ink, win) - win) * mask + 0.5
            strokes = win.copy()
            left, top = box[1].start, box[0].start
            k = smooth(t, 1.14, 1.88)
            # 将翘梢沿口鼻伸展，远侧金纹随须根越过鼻后。
            root = np.interp(t, [0, 1, 1.5, 2], [0, 37, 82, 111])
            u = smooth(t, 0, 1)
            a, b = _local(q, root + 70 - 15 * u, 49 - 12 * u)
            angle = radians(q.face[3])
            shift = 8 * k * q.scale
            stamp(
                strokes,
                tex,
                x + shift * cos(angle) - left,
                y + shift * sin(angle) - top,
                w + 19 * k * q.scale,
                h,
                rot - 4 * k,
            )
            stamp(
                strokes,
                tex,
                a - left,
                b - top,
                -(149 - 52 * u) * q.scale,
                h,
                q.face[3] - 3 + 24 * k,
            )
            win[:] = win + (strokes.astype("f") - win) * mask + 0.5
            return
        original(rgb, tex, x, y, w, h, rot, opacity, curve, head)

    # 每次调用只替换本地贴花笔。保留两次染瞳、桃花滤采样和旧画笔的其余层次。
    brush = FunctionType(paint.__code__, dict(paint.__globals__, stamp=place))
    old = eyes.costume
    run = FunctionType(
        old.__code__,
        dict(old.__globals__, repaint=brush, embroidery=SimpleNamespace(paint=brush)),
    )
    return run(alpha, q, id)
