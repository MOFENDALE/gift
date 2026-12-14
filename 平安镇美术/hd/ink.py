"""回灯渡 · 原幅绘景工具。坐标单位是交付像素；不读 V2.1 位图。"""

from functools import lru_cache
from math import cos, exp, pi, sin, sqrt, tau
from random import Random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageColor

ROOT = Path(__file__).resolve().parent
W, H = 3840, 2160
rng = Random(19)
u, pick, ri = rng.uniform, rng.choice, rng.randint


@lru_cache(None)
def rgb(c):
    return ImageColor.getrgb(c) if isinstance(c, str) else c


def mix(a, b, f):
    f = max(0, min(1, f))
    return tuple(round(i + (j - i) * f) for i, j in zip(rgb(a), rgb(b)))


def noise(w, h, sx, sy, seed):
    data = np.random.default_rng(seed).standard_normal(
        (max(2, round(h / sy)), max(2, round(w / sx))), dtype=np.float32
    )
    return np.asarray(Image.fromarray(data).resize((w, h), Image.Resampling.BICUBIC))


def layer(size=(W, H)):
    return Image.new("RGBA", size)


def grad(size, stops):
    w, h = size
    a = np.array([rgb(c) for _, c in stops])
    y = [j for j, _ in stops]
    return Image.fromarray(
        np.stack([np.interp(np.arange(h), y, c) for c in a.T], axis=1).astype("uint8")[:, None, :]
    ).resize(size)


def line(d, pts, c, w=1):
    d.line(pts, c, max(1, round(w)), joint="curve")


def oval(d, x, y, w, h, c):
    d.ellipse((x - w, y - h, x + w, y + h), c)


def box(d, x, y, w, h, c):
    d.rectangle((x, y, x + max(0, w - 1), y + max(0, h - 1)), c)


def path(pts, steps=32):
    a, b, c, e = pts
    return [
        tuple(
            (1 - t) ** 3 * i + 3 * (1 - t) ** 2 * t * j + 3 * t * t * (1 - t) * k + t**3 * l
            for i, j, k, l in zip(a, b, c, e)
        )
        for t in (n / steps for n in range(steps + 1))
    ]


@lru_cache(12)
def halo(w, h):
    y, x = np.ogrid[-1 : 1 : complex(h), -1 : 1 : complex(w)]
    return Image.fromarray((255 * np.maximum(0, 1 - np.sqrt(x * x + y * y)) ** 2.5).astype("uint8"))


def light(img, x, y, r, c=(255, 133, 38), power=0.6, ry=None):
    # Add only to the colour channels; a lamp in the cutout never expands the silhouette.
    w, h = max(4, round(r) * 2), max(4, round(ry or r) * 2)
    a, b = round(x - w / 2), round(y - h / 2)
    if a + w <= 0 or b + h <= 0 or a >= img.width or b >= img.height:
        return
    cut = img.crop((a, b, a + w, b + h))
    add = Image.new(
        img.mode,
        cut.size,
        tuple(int(min(255, t * power)) for t in rgb(c)) + ((0,) if img.mode == "RGBA" else ()),
    )
    img.paste(ImageChops.add(cut, add), (a, b), halo(w, h))


def glow(img, strength=1):
    """Bloom only on already bright areas: retain ink joints, do not soften the original."""
    s = img.resize((img.width // 3, img.height // 3), Image.Resampling.BOX).convert("RGB")
    mask = ImageChops.subtract(s.getchannel(0), s.getchannel(2)).point(lambda p: min(255, p * 1.35))
    mask = ImageChops.multiply(mask, s.getchannel(0).point(lambda p: max(0, (p - 157) * 2.6)))
    s = Image.composite(s, Image.new("RGB", s.size), mask)
    for radius, amount in ((4, 0.27), (18, 0.38), (51, 0.47)):
        veil = s.filter(ImageFilter.GaussianBlur(radius)).point(lambda p: p * amount * strength)
        img = ImageChops.screen(img, veil.resize(img.size, Image.Resampling.BILINEAR))
    return img


def snow(img, seed, n):
    draw = ImageDraw.Draw(img, "RGBA")
    q = Random(seed)
    for i in range(n):
        x, y = q.randrange(img.width), q.randrange(img.height)
        r = q.choices([1, 2, 3, 4, 7], [34, 32, 22, 11, 1])[0]
        a = q.randint(50, 181)
        line(draw, [(x, y), (x - r * 0.5, y + r)], (221, 241, 255, a), r)
        if r > 3:
            oval(draw, x, y, r, r, (209, 239, 255, 34))


def fireworks(img, x, y, r, color):
    light(img, x, y, 1.62 * r, color, 0.46)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(175):
        a = i * 2.39996 + u(-0.04, 0.04)
        length = r * (0.21 + 0.8 * sqrt(u(0, 1)))
        k = u(0.1, 0.35)
        b = u(0.35, 0.98)
        c = mix(color, "#fff8cd", u(0.05, 0.79))

        def at(t):
            return x + cos(a) * t * length, y + sin(a) * t * length * 0.94 + k * r * t * t

        pts = [at(t / 30) for t in range(2, 31)]
        line(d, pts, (*color, ri(26, 77)), 1)
        for j in range(ri(9, 24)):
            t = u(0.1, 1)
            xx, yy = at(t)
            size = ri(1, 3)
            line(d, [(xx, yy), at(t + u(0.003, 0.037))], (*c, int(b * 210 * t)), size)
        xx, yy = at(1)
        oval(d, xx, yy, ri(1, 3), ri(1, 3), (*c, 232))
    light(img, x, y, 0.28 * r, "#ffb255", 0.98)
    for i in range(45):
        a = u(0, tau)
        t = u(0.16, 1.19) * r
        xx, yy = x + cos(a) * t, y + sin(a) * t
        light(img, xx, yy, ri(9, 31), color, 0.58)
        box(d, xx, yy, 3, 4, "#fffed7")


def pine(d, x, y, r, base, tip):
    line(d, [(x, y), (x - r * 0.05, y - r * 0.75)], base, 1 + r * 0.031)
    for j in range(6):
        h = y - r + j * r * 0.119
        w = r * (0.047 + 0.034 * j)
        for sign in (-1, 1):
            far = x + sign * w * u(0.68, 1.27)
            d.polygon(
                [
                    (x - r * 0.03, h),
                    (far, h + w * 0.85),
                    (far - sign * w * 0.39, h + w * 0.8),
                    (x, h + w * 0.97),
                ],
                pick([base, base, tip]),
            )
            line(d, [(x, h), (far, h + w * 0.85)], tip)


def ridge(img, keys, base, light_side, seed, trees=0):
    """Paint cliff planes along ridgelines; a shared edge, not isolated triangular peaks."""
    width = img.width
    h = min(img.height, int(max(k[1] for k in keys)) + 410)
    x = np.arange(width, dtype=np.float32)
    crest = np.interp(x, *zip(*keys))
    for j, s in enumerate((135, 51, 23, 9, 4)):
        crest += noise(width, 1, s, 1, seed + j)[0] * s**0.7 * 0.78
    y = np.arange(h, dtype=np.float32)[:, None]
    depth = y - crest
    slant = np.clip((np.roll(crest, -8) - np.roll(crest, 8)) / 23, -1, 1).astype("f")
    veins = noise(width, h, 31, 151, seed + 9) * 0.18 + noise(width, h, 11, 63, seed + 12) * 0.075
    # Slivers of snow run down and outwards, not vertically through the whole range.
    s = np.clip(np.arange(width) - np.maximum(depth, 0) * 0.35 + veins * 45, 0, width - 1).astype("int32")
    v = np.clip(
        0.28
        + slant[s] * 0.23
        + veins
        + np.maximum(0, 1 - depth / 220) * 0.19
        + noise(width, h, 155, 150, seed + 4) * 0.1,
        0,
        1,
    )
    v = (v * 14).astype("uint8") / np.float32(14)
    c = Image.fromarray(
        np.stack([i + v * (j - i) for i, j in zip(rgb(base), rgb(light_side))], axis=2).astype("uint8")
    )
    img.paste(c, (0, 0), Image.fromarray((depth >= 0).astype("uint8") * 255))
    if trees:
        d = ImageDraw.Draw(img)
        for x in range(0, width, 2):
            pine(d, x, crest[x] + 4, u(0.28, 1.5) * trees, base, mix(base, light_side, 0.25))


def mist(img, keys, seed, width, color, amount):
    w = img.width
    x = np.arange(w)
    y = np.interp(x, *zip(*keys))
    top = int(min(y) - width * 2)
    h = int(max(y) - top + width * 2)
    g = (
        noise(w, h, 380, 42, seed) * 0.32
        + noise(w, h, 145, 16, seed + 1) * 0.16
        + noise(w, h, 65, 7, seed + 2) * 0.06
    )
    alpha = np.clip(
        np.exp(-(((np.arange(top, top + h)[:, None] - y) / width) ** 2)) * (0.82 + g) * amount, 0, 1
    )
    img.paste(rgb(color), (0, top, w, top + h), Image.fromarray((alpha * 255).astype("uint8")))


def sky(flares):
    rng.seed(708)
    p = grad(
        (W, H),
        [
            (0, "#090f31"),
            (210, "#182f60"),
            (480, "#32609a"),
            (700, "#669fbc"),
            (900, "#fcc2a1"),
            (1400, "#51619c"),
        ],
    )
    light(p, 1340, 610, 1480, "#ef8082", 0.51, 740)
    mist(p, [(0, 280), (2000, 173), (W, 40)], 9, 70, "#988acc", 0.13)
    mist(p, [(0, 495), (1780, 410), (W, 440)], 21, 55, "#f4abb6", 0.29)
    d = ImageDraw.Draw(p, "RGBA")
    for i in range(1000):
        x = ri(0, W)
        y = ri(0, 650)
        k = pick([1, 1, 1, 1, 2, 2, 3])
        oval(d, x, y, k, k, (211, 242, 255, ri(20, 171)))
    for f in flares:
        fireworks(p, *f)
    ridge(
        p,
        [
            (0, 380),
            (320, 187),
            (625, 487),
            (805, 307),
            (1050, 502),
            (1330, 419),
            (1460, 611),
            (1510, 648),
            (1640, 588),
            (1840, 621),
            (2175, 387),
            (2305, 412),
            (2530, 369),
            (2670, 436),
            (2980, 306),
            (3240, 429),
            (3550, 134),
            (3780, 294),
            (W, 260),
        ],
        "#364877",
        "#91aada",
        333,
    )
    mist(p, [(0, 413), (1600, 702), (3450, 320), (W, 535)], 12, 117, "#ffc9be", 0.53)
    ridge(
        p,
        [
            (0, 202),
            (285, 328),
            (530, 517),
            (915, 495),
            (1030, 626),
            (1250, 662),
            (1640, 803),
            (1760, 678),
            (2010, 580),
            (2200, 672),
            (2500, 541),
            (3080, 355),
            (3110, 359),
            (3210, 236),
            (3270, 224),
            (3380, 377),
            (3570, 420),
            (W, 107),
        ],
        "#213562",
        "#6697c4",
        388,
        10,
    )
    mist(p, [(0, 580), (1310, 748), (2050, 717), (2870, 620), (W, 408)], 16, 98, "#f7c3b5", 0.59)
    ridge(
        p,
        [
            (0, 255),
            (430, 571),
            (590, 511),
            (671, 485),
            (834, 514),
            (923, 707),
            (1240, 818),
            (1550, 900),
            (1870, 785),
            (2010, 606),
            (2310, 640),
            (2830, 530),
            (3040, 639),
            (3300, 555),
            (3650, 327),
            (W, 324),
        ],
        "#102443",
        "#426290",
        870,
        23,
    )
    return p
