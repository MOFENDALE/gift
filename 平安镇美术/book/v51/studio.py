"""Local paint strokes at final size. Coordinates refer to a crop or to the earlier pencil sheet."""

from pathlib import Path

import aggdraw
import cv2
import numpy as np
from PIL import Image, ImageColor, ImageFilter

ROOT = Path(__file__).resolve().parent
ORIGINAL = ROOT.parent / "v50/art"


def rgb(c):
    return np.array(ImageColor.getrgb("#" + c), np.float32)


def clamp(x):
    return np.clip(x, 0, 1)


def remap(im, n):
    a = np.array(im, dtype="f")
    r, g, b = a.transpose(2, 0, 1)
    # Separate ink, red values, satin gold and creamy fur. Never push the paper.
    w = clamp((r - g - 38) / 70) * clamp((75 - g + b) / 32)
    y = clamp((g - b - 50) / 43) * clamp((r - 146) / 64)
    cream = clamp((g - b - 10) / 20) * clamp((b - 135) / 60)
    out = a.copy()

    def shift(mask, vals):
        for channel, amount in enumerate(vals):
            out[:, :, channel] += mask * amount

    # Preserve high values in the specular spots.
    shift(
        clamp((102 - r) / 65), {"05": (25, 6, 6), "01": (5, 7, 5), "07": (31, 9, 9)}[n]
    )
    if n == "05":
        shift(w, (1, 2, 1))
        shift(y, (0, -4, 8))
    if n == "01":
        shift(w, (2, -4, -4))
        shift(y, (1, 4, -9))
        shift(cream, (0, 4, 3))
    if n == "07":
        shift(
            w,
            (
                np.interp(r, [90, 160, 200, 220, 229, 255], [0, -13, -25, -20, -9, 0]),
                5,
                9,
            ),
        )
        shift(y, (-1, -6, 17))
        shift(cream, (0, 0, 6))
    return Image.fromarray(np.clip(out, 0, 255).astype("uint8"))


class Desk:
    def __init__(self, n):
        self.original = Image.open(ORIGINAL / (n + ".png")).convert("RGB")
        assert self.original.size == (2048, 2048)
        self.image = remap(self.original, n)
        self.origin()

    def origin(self, x=0, y=0, scale=1):
        self.s = scale
        self.dx, self.dy = x, y

    def paint(self, path, colour, alpha=1, edge=0, soft=0.42, ink="581710"):
        # Bounds use control points too, to avoid clipping the Bézier arcs.
        import re

        pt = np.array(re.findall(r"-?\d+\.?\d*", path), float).reshape(-1, 2) * self.s
        pt += [self.dx, self.dy]
        pad = 5 + soft * 4 + edge * self.s
        l, t = np.maximum(0, np.floor(pt.min(0) - pad).astype(int))
        r, b = np.minimum(2048, np.ceil(pt.max(0) + pad).astype(int))
        size = (int(r - l), int(b - t))
        mask = Image.new("L", size)
        d = aggdraw.Draw(mask)
        d.settransform((self.s, 0, self.dx - l, 0, self.s, self.dy - t))
        sym = aggdraw.Symbol(path)
        d.symbol((0, 0), sym, None, aggdraw.Brush("white"))
        d.flush()
        if isinstance(colour, str):
            patch = Image.new("RGB", size, "#" + colour)
        else:
            x, y, w, h, c1, c2 = colour
            v, u = np.mgrid[t:b, l:r].astype("f")
            dist = clamp(
                np.hypot(
                    ((u - self.dx) / self.s - x) / w, ((v - self.dy) / self.s - y) / h
                )
            )
            c = rgb(c1) + dist[:, :, None] * (rgb(c2) - rgb(c1))
            patch = Image.fromarray(np.uint8(c))

        def layer(pic, mask):
            if soft:
                mask = mask.filter(ImageFilter.GaussianBlur(soft))
            if alpha < 1:
                mask = mask.point(lambda v: v * alpha)
            self.image.paste(pic, (int(l), int(t), int(r), int(b)), mask)

        layer(patch, mask)
        if edge:
            m = Image.new("L", size)
            d = aggdraw.Draw(m)
            d.settransform((self.s, 0, self.dx - l, 0, self.s, self.dy - t))
            d.symbol((0, 0), sym, aggdraw.Pen("white", edge))
            d.flush()
            layer("#" + ink, m)

    def light(self, x, y, w, h, c, amount, kind="red", tilt=0):
        # Pigment-specific glazing; work within the selected material.
        x, y = x * self.s + self.dx, y * self.s + self.dy
        w, h = w * self.s, h * self.s
        l, t = (
            max(0, int(x - 2 * (w + abs(tilt) * h))),
            max(0, int(y - 2 * (h + abs(tilt) * w))),
        )
        box = (
            l,
            t,
            min(2048, int(x + 2 * (w + abs(tilt) * h)) + 1),
            min(2048, int(y + 2 * (h + abs(tilt) * w)) + 1),
        )
        im = np.array(self.image.crop(box), dtype="f")
        r, g, b = im.transpose(2, 0, 1)
        a = kind
        if kind == "red":
            a = (
                clamp((r - g - 67) / 55)
                * clamp((76 - g + b) / 42)
                * clamp((r - 87) / 67)
            )
        if kind == "gold":
            a = clamp((g - b - 45) / 42) * clamp((r - 150) / 65)
        if kind == "milk":
            a = clamp((r - 210) / 35) * clamp((b - 102) / 64)
        if kind == "paper":
            a = clamp((g - 178) / 54)
        if kind == "all":
            a = 1
        v, u = np.mgrid[t : box[3], l : box[2]].astype("f")
        u -= x
        v -= y
        dist = (((u + v * tilt) / w) ** 2 + ((v - u * tilt) / h) ** 2) / (
            1 + tilt * tilt
        )
        a *= np.exp(-dist * 1.75) * amount
        pic = im + a[:, :, None] * (rgb(c) - im)
        self.image.paste(Image.fromarray(np.uint8(np.clip(np.rint(pic), 0, 255))), box)

    def clean(self, paths, width=5):
        mask = np.zeros((2048, 2048), "uint8")
        for path in paths:
            poly = np.int32(np.array(path) * self.s + [self.dx, self.dy])
            cv2.polylines(mask, [poly], False, 255, round(width * self.s))
        self.image = Image.fromarray(
            cv2.inpaint(np.array(self.image), mask, 4, cv2.INPAINT_NS)
        )

    def save(self, folder, n):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        self.image.save(folder / (n + ".png"))
