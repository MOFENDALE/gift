"""局部贝塞尔勾线、随造型转向的罩色。与 V51 工作台共用 M L Q C Z 坐标习惯。"""

import re
from math import cos, radians, sin

import aggdraw
import numpy as np
from PIL import Image

from .brush import _color


class Pen:
    def __init__(self, image, matrix=None):
        self.image = image
        self.m = np.eye(3) if matrix is None else matrix

    def at(self, x, y, s=1, a=0, h=None):
        c, b = cos(radians(a)), sin(radians(a))
        h = s if h is None else h
        return Pen(
            self.image,
            self.m @ np.array([[s * c, -b * h, x], [s * b, c * h, y], [0, 0, 1]]),
        )

    def path(self, d, fill=None, width=0, ink="68222D", alpha=1):
        # 只为当前笔触开透明层。底色和轮廓都写入透明度，供同一画笔叠在影片上。
        m = self.m
        points = (
            np.array(re.findall(r"-?\d+\.?\d*", d), float).reshape(-1, 2) @ m[:2, :2].T
            + m[:2, 2]
        )
        pad = 3 + width * np.abs(m[:2, :2]).max()
        x, y = np.maximum(0, np.floor(points.min(0) - pad).astype(int))
        r, b = np.minimum(self.image.size, np.ceil(points.max(0) + pad).astype(int))
        if r <= x or b <= y:
            return
        size = (int(r - x), int(b - y))
        sym = aggdraw.Symbol(d)
        trans = (m[0, 0], m[0, 1], m[0, 2] - x, m[1, 0], m[1, 1], m[1, 2] - y)

        def sweep(stroke=False):
            mask = Image.new("L", size)
            ctx = aggdraw.Draw(mask)
            ctx.settransform(trans)
            if stroke:
                ctx.symbol((0, 0), sym, aggdraw.Pen("white", width))
            else:
                ctx.symbol((0, 0), sym, None, aggdraw.Brush("white"))
            ctx.flush()
            return mask if alpha == 1 else mask.point(lambda v: v * alpha)

        def add(pigment, mask):
            if isinstance(pigment, str):
                patch = Image.new("RGB", size, "#" + pigment)
            else:
                cx, cy, rx, ry, *colors = pigment
                inv = np.linalg.inv(m)
                u, v = np.meshgrid(
                    np.arange(x, r, dtype="f"), np.arange(y, b, dtype="f")
                )
                rr = np.hypot(
                    (inv[0, 0] * u + inv[0, 1] * v + inv[0, 2] - cx) / rx,
                    (inv[1, 0] * u + inv[1, 1] * v + inv[1, 2] - cy) / ry,
                )
                val = np.stack(
                    [
                        np.interp(rr, np.linspace(0, 1, len(colors)), ch)
                        for ch in zip(*map(_color, colors))
                    ],
                    axis=2,
                )
                patch = Image.fromarray(np.uint8(val))
            if self.image.mode == "RGBA":
                patch.putalpha(mask)
                self.image.alpha_composite(patch, (int(x), int(y)))
            else:
                self.image.paste(patch, (int(x), int(y)), mask)

        if fill:
            add(fill, sweep())
        if width:
            add(ink, sweep(True))

    def line(self, d, c, width=2, alpha=1):
        self.path(d, None, width, c, alpha)

    def oval(self, x, y, w, h, fill, width=0, ink="68222D", alpha=1):
        p = self.at(x, y)
        a, b = w * 0.552285, h * 0.552285
        d = f"M{w} 0 C{w} {b} {a} {h} 0 {h} C{-a} {h} {-w} {b} {-w} 0 C{-w} {-b} {-a} {-h} 0 {-h} C{a} {-h} {w} {-b} {w} 0Z"
        p.path(d, fill, width, ink, alpha)

    def bead(self, x, y, r, c="F1962D", ink="873325"):
        self.oval(
            x,
            y,
            r,
            r,
            (-r * 0.35, -r * 0.6, 1.55 * r, 1.55 * r, "FFFFC9", c, ink),
            0.12 * r,
            ink,
        )
        self.oval(x - r * 0.27, y - r * 0.42, r * 0.31, r * 0.17, "FFFCE4", alpha=0.9)
