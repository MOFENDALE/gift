"""材料在本地坐标以二倍落笔，投影前后都用直通 RGBA，仅滤色时预乘。"""

from functools import cache

import cv2 as cv
import numpy as np
from PIL import Image
from v60.art.pen import Pen


def paper(x0, y0, x1, y1):
    return Pen(Image.new("RGBA", (2 * (x1 - x0), 2 * (y1 - y0)))).at(
        -2 * x0, -2 * y0, 2
    )


@cache
def plate(draw):
    p = draw()
    w, h = p.image.size
    tile = p.image.convert("RGBa").resize((w // 2, h // 2), Image.Resampling.LANCZOS)
    return np.asarray(tile), p.m[:2, 2] / 2


def stamp(img, draw, x, y, angle=0, scale=1, *, height=None, opacity=1, front=False):
    """锚点留在原笔的 (0,0)。动作参数只影响这一帧，不进入印版缓存。"""
    if opacity <= 0 or not scale or height == 0:
        return
    tile, origin = plate(draw)
    h, w = tile.shape[:2]
    r = img.shape[1] / 1280
    m = cv.getRotationMatrix2D((0, 0), -angle, r)
    m[:, :2] *= (scale, scale if height is None else height)
    m[:, 2] = np.array([x, y]) * r - m[:, :2] @ origin
    bounds = m @ ((0, w, w, 0), (0, 0, h, h), (1, 1, 1, 1))
    left, top = np.maximum(0, np.floor(bounds.min(1) - 2).astype(int))
    right, bottom = np.minimum(img.shape[1::-1], np.ceil(bounds.max(1) + 2).astype(int))
    if left >= right or top >= bottom:
        return
    m[:, 2] -= left, top
    layer = cv.warpAffine(tile, m, (right - left, bottom - top))
    layer = cv.cvtColor(layer, cv.COLOR_mRGBA2RGBA)
    if opacity < 1:
        layer[..., 3] = np.rint(layer[..., 3] * opacity)
    dest = img[top:bottom, left:right]
    old, add = Image.fromarray(dest), Image.fromarray(layer)
    dest[:] = (
        Image.alpha_composite(old, add) if front else Image.alpha_composite(add, old)
    )


def rise(t, start, stop):
    u = max(0.0, min(1.0, (t - start) / (stop - start)))
    return u * u * (3 - 2 * u)


def cord(img, top, tip, sag=0, opacity=1, *, over=None):
    """受力时顺直，松绳时朝拉走的一侧弯。"""
    x1, y1 = top
    x2, y2 = tip
    r = img.shape[1] / 1280
    x = max(0, int((min(x1, x2) - abs(sag) - 6) * r))
    y = max(0, int((min(y1, y2) - 6) * r))
    w = min(img.shape[1], int((max(x1, x2) + abs(sag) + 6) * r)) - x
    h = min(img.shape[0], int((max(y1, y2) + 6) * r)) - y
    if min(w, h) <= 0:
        return
    piece = Image.new("RGBA", (w, h))
    p = Pen(piece).at(-x, -y, r)
    d = f"M{x1:.2f} {y1:.2f} Q{(x1 + x2) / 2 + sag:.2f} {(y1 + y2) / 2:.2f} {x2:.2f} {y2:.2f}"
    p.line(d, "782328", 5.8, opacity)
    p.line(d, "FFBE47", 2.9, opacity)
    dest = img[y : y + h, x : x + w]
    base = Image.fromarray(dest)
    behind = Image.alpha_composite(piece, base)
    if over is None:
        dest[:] = behind
    else:
        # 前景的一段绳越过颊须，绳根仍从悬青背后穿出。
        mask = Image.fromarray(over[y : y + h, x : x + w])
        dest[:] = Image.composite(Image.alpha_composite(base, piece), behind, mask)
