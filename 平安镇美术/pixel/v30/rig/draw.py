"""A · 阿禾。原生像素坐标变形，袖沿在手腕之前；不旋转整条胳膊。"""

from functools import lru_cache
from math import hypot

import numpy as np
from hand import hand
from model import BLOOM, CUFF, PAL, head, stamp
from model.figure import coat, leg
from PIL import Image

SIZE = (240, 256)


def paper():
    return Image.new("RGBA", SIZE)


@lru_cache(None)
def fabric(turn):
    a = paper()
    coat(a, turn, 0)
    return np.asarray(a)


@lru_cache(None)
def pants(far):
    a = paper()
    leg(a, "A", 132 if far else 108, 234 if far else 239, 2 if far else 3, far, far)
    return np.asarray(a)


def trousers(p, side):
    far = side == "far"
    hip, knee, foot = [p[side + k] for k in ("Hip", "Knee", "Foot")]
    ax, ay = foot
    kx, ky = knee
    # 动的只有髋裤与膝褶。靠踝下端的绣边和整双鞋逐粒固定。
    y = np.arange(170, ay + 1)
    levels = [hip[1], ky, ay - 18, ay - 15]
    dx = np.rint(
        np.interp(
            y,
            levels,
            [hip[0] - ax - (2 if far else 3), kx - ax - (2 if far else 3), 0, 0],
        )
    ).astype(int)
    dy = np.rint(np.interp(y, levels, [p["hip"][1] - 181, ky - ay + 33, 0, 0])).astype(
        int
    )
    x = np.arange(ax - 20, ax + 20)
    data = pants(far)[(y - dy)[:, None], x - dx[:, None]]
    a = paper()
    a.paste(Image.fromarray(data), (int(x[0]), int(y[0])))
    return a


def jacket(p):
    x, y = np.meshgrid(np.arange(76, 172), np.arange(110, 210))
    cx, cy = p["chest"]
    hx, hy = p["hip"]
    wx, wy = p["waist"]
    roll = p["rise"]
    dx = np.interp(
        y, [cy, wy, hy, hy + 11], [cx - 120, wx - 120, hx - 120, hx - 120 + p["hem"]]
    )
    dy = np.interp(y, [cy, wy, hy], [cy - 139, wy - 155, hy - 181])
    # 领尖随抬肩，裾边随膝前探，身侧褶单独挤出；腰线不与肩一起斜。
    u = x - 120 - dx
    dy -= roll * np.clip((u + 3) / 19, 0, 1) * np.clip((wy - y) / 17, 0, 1)
    dy -= (
        np.clip((y - wy) / 33, 0, 1) * np.clip((u + 14) / 28, 0, 1) * (hy - 181) * 0.42
    )
    dx -= np.clip((p["turn"] - 4) * 0.042, 0, 0.1) * u * np.clip((hy - y) / 25, 0, 1)
    src = fabric(p["turn"])[np.rint(y - dy).astype(int), np.rint(x - dx).astype(int)]
    a = paper()
    a.paste(Image.fromarray(src), (76, 110))
    return a


@lru_cache(384)
def sleeve(first, second, near):
    """肘局部坐标。内弯手肘的两块布共一条轮廓，前袖盖住上臂的里褶。"""
    sx, sy = first
    wx, wy = second
    a, b = hypot(sx, sy), hypot(wx, wy)
    y, x = np.mgrid[-32:33, -32:33]
    # 肩、肘、袖根三处有不同的布量。袖身亮带向上，不跟着手心翻。
    s = (sx * x + sy * y) / a
    v = (sy * x - sx * y) / a
    t = (wx * x + wy * y) / b
    u = (wy * x - wx * y) / b
    shoulder = np.hypot(s - np.clip(s, 0, a), v)
    h = np.interp(s, [0, 4, 8, 14, a], [8.4, 8.7, 8, 8.8, 9.2]) - shoulder
    h -= 0 if near else 0.55
    rim = t - b + 0.021 * u * u
    lo = np.interp(t, [0, 5, 9, b - 6, b], [8.3, 8.1, 7.7, 8.8, 8.4]) - np.hypot(
        u, np.minimum(t, 0)
    )
    lo = np.minimum(lo, 1.55 - rim)
    depth = np.maximum(h, lo)
    front = (lo > h) | ((lo > 1.4) & (t >= 0))
    # 高光在折肘两侧断开，内挤处保留一长一短褶。
    key = np.where(front, (wy - 0.45 * wx) / b * u, (sy - 0.45 * sx) / a * v)
    tone = np.array(list("arammmcccmmrrraaa" if near else "aaarrmmmmmrrrrraa"))[
        np.rint(key + 8).astype(int).clip(0, 16)
    ]
    tone[(s > 5) & (s < 13) & (v < -3) & (v > -5) & ~front] = "m"
    if not near:
        # 远袖翻平后，明暗按上臂法线分面，不让肘褶横切肩袖。
        stripe = v + (s - 10) ** 2 * 0.024
        tone[(stripe > 2) & (stripe < 5) & (s > 5) & (s < a - 2) & ~front] = "m"
        tone[(stripe < -3) & (s > 3) & ~front] = "r"
        tone[(abs(stripe + 2) < 1) & (s > 4) & (s < 13) & ~front] = "r"
        tone[(abs(stripe - 3) < 1.3) & (s > 8) & (s < a - 3) & ~front] = "c"
    tone[(abs(s - v * 0.34 - 1) < 1.1) & (abs(v) < 4) & (t < 3)] = "r" if near else "a"
    tone[(abs(s - v * 0.34 - 3) < 0.8) & (v < 3) & (v > -5) & (t < 1)] = (
        "c" if near else "m"
    )
    tone[(abs(t - 0.28 * u - 3) < 1.1) & (abs(u) < 4) & front] = "r" if near else "a"
    tone[(abs(t + 0.35 * u - 7) < 0.85) & (abs(u) < 5) & front] = "c" if near else "m"
    tone[(rim > -9) & (rim <= 1.55) & (lo > 0)] = "D"
    cuff = (rim >= -7.8) & (rim < -0.6) & (lo > 0)
    row = np.rint(-rim - 1).astype(int).clip(0, 6)
    col = np.rint(u + 5.5).astype(int).clip(0, 11)
    edge = np.array([list(line.replace(".", "T")) for line in CUFF.split("/")])[
        row, col
    ]
    tone[cuff] = edge[cuff]
    tone[(rim >= -0.6) & (rim <= 0.5) & (lo > 0)] = "y"
    tone[depth < 1.1] = "q"
    pixels = np.zeros((*x.shape, 4), np.uint8)
    for c in np.unique(tone):
        pixels[(tone == c) & (depth > 0)] = PAL[c]
    im = Image.fromarray(pixels).copy()
    if near:
        stamp(im, 32 + sx - 4, 32 + sy - 3, BLOOM)
    return im


def arm(p, side):
    near = side == "near"
    x, y = p[side + "Elbow"]
    sx, sy = p[side + "Shoulder"]
    wx, wy = p[side + "Wrist"]
    cloth = paper()
    cloth.paste(sleeve((sx - x, sy - y), (wx - x, wy - y), near), (x - 32, y - 32))
    palm = paper()
    palm.paste(hand(p["idle" if near else "hand"]), (wx - 24, wy - 24))
    return palm, cloth


def draw(p):
    face = paper()
    hx, hy = p["head"]
    face.paste(
        head(
            "A",
            *[p[k] for k in ("yaw", "mood", "gaze", "up", "blink", "swing", "tilt")],
            to=p["to"],
            mix=p["mix"],
        ),
        (hx - 64, hy - 66),
    )
    a = trousers(p, "far")
    a.alpha_composite(trousers(p, "near"))
    far, shade = arm(p, "far")
    near, light = arm(p, "near")
    coat = jacket(p)
    for item in (far, shade, coat, near, light, face):
        a.alpha_composite(item)
    return a, (far, shade, coat, near, light, face)
