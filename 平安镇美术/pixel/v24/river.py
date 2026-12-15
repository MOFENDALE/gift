"""回灯渡。复用老街远岸和石阶，中景至地面重新排；近灯、河光按整数格曝光。"""

from functools import lru_cache
from math import sin, pi
from pathlib import Path
from random import Random
import numpy as np
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
film = root.parents[1] / "film"
size = (960, 540)


def tint(im, x, y, rx, ry, rgb):
    box = (max(0, x - rx), max(0, y - ry), min(im.width, x + rx + 1), min(im.height, y + ry + 1))
    yy, xx = np.ogrid[box[1] : box[3], box[0] : box[2]]
    t = np.maximum(0, 1 - ((xx - x) / rx) ** 2 - ((yy - y) / ry) ** 2) ** 2
    a = np.asarray(im.crop(box))
    im.paste(Image.fromarray(np.clip(a + np.round(t[..., None] * rgb), 0, 255).astype("uint8")), box)


@lru_cache(None)
def plate(porch):
    rng = Random(95)
    src = Image.open(film / ("porch.png" if porch else "bridge.png")).convert("RGB")
    if porch:
        src = src.crop((96, 0, 896, 450))
    im = src.resize(size, 0)
    im = Image.blend(im, Image.new("RGB", size, "#141934"), 0.20)
    if porch:
        tint(im, 267, 58, 238, 338, (35, 12, 2))
        return im
    # Lower the handrail below the shared hand. Rebuild the river instead of cloning posts.
    d = ImageDraw.Draw(im)
    for y in range(307, 394):
        d.line((0, y, 960, y), fill=(32 - (y - 307) // 9, 54 - (y - 307) // 6, 91 - (y - 307) // 4))
    for j in range(345):
        x = rng.randrange(960)
        y = rng.randrange(308, 389)
        d.line((x, y, x + rng.randint(4, 40), y), rng.choice(["#223960", "#203455", "#233e66", "#2e4670"]))
    for x in [57, 184, 260, 354, 448, 537, 639, 716, 845, 917]:
        for j in range(16):
            y = 310 + j * 4
            t = x + rng.randint(-9, 9)
            d.line(
                (t - rng.randint(2, 12), y, t + rng.randint(2, 9), y),
                rng.choice(["#4b4765", "#674e61", "#83555c", "#5d485a"]),
            )
    # Behind the outstretched hand: continuous low rail, no post at x610.
    d.rectangle((0, 373, 959, 384), "#131a32")
    d.rectangle((0, 371, 959, 374), "#516787")
    d.line((0, 375, 959, 375), "#394668")
    for x in [23, 207, 667, 840, 935]:
        d.rectangle((x - 11, 341, x + 11, 397), "#11192e")
        d.rectangle((x - 9, 342, x - 4, 390), "#344665")
        d.rectangle((x - 16, 340, x + 16, 347), "#283451")
        d.rectangle((x - 16, 338, x + 16, 341), "#627396")
        d.polygon(
            [(x - 14, 338), (x - 10, 335), (x - 3, 335), (x + 1, 333), (x + 10, 334), (x + 14, 338)],
            "#8093ae",
        )
        d.line((x - 11, 394, x + 14, 394), "#26344f", 3)
    # Stone joins, old snow and a pair of worn ochre tracks in the light.
    for y in [410, 442, 480, 520]:
        for _ in range(13):
            x = rng.randrange(960)
            d.line((x, y, x + rng.randint(4, 54), y), "#344566")
    for x, y in [(31, 468), (922, 435), (799, 512), (101, 501), (507, 498), (352, 411)]:
        for j in range(12):
            t = x + rng.randint(-52, 52)
            h = y + rng.randrange(-6, 6)
            v = rng.randint(2, 13)
            d.polygon(
                [(t - v, h), (t - 2, h - 1), (t + v, h), (t + v - 2, h + 1), (t - v + 1, h + 1)],
                rng.choice(["#516688", "#465f81", "#374d73"]),
            )
    for x in (34, 902):
        tint(im, x, 423, 262, 162, (51, 17, 1))
    tint(im, 531, 159, 205, 157, (30, 12, 1))
    for x, y in [(64, 57), (873, 57), (193, 25), (782, 16)]:
        tint(im, x, y, 135, 128, (54, 15, 1))
    return im


def lamp(d, x, y, k, dx, pulse):
    # Ribbed silk, gilt bamboo rims and a knotted fringe. The ceiling end does not travel.
    def p(a, b):
        return x + round(a * k) + round(dx * (1 + b / 110)), y + round(b * k)

    def poly(pts, c):
        d.polygon([p(a, b) for a, b in pts], c)

    def line(pts, c, n=1):
        d.line([p(a, b) for a, b in pts], c, max(1, round(n * k)))

    def band(w, t, b, c):
        poly([(-w, t), (w, t), (w, b), (-w, b)], c)

    d.line((x, 0, *p(0, -41)), "#3c2134", 3)
    d.line((x + 1, 0, *p(1, -41)), "#d57540")
    for r, c in [
        (34, "#6b2330"),
        (32, "#bf3328"),
        (27, "#eb4823"),
        (19, "#fa6e29"),
        (11, ("#ffa13a", "#ffad43", "#ffb548")[pulse]),
    ]:
        poly(
            [
                (round(u * r), v)
                for u, v in [
                    (-0.48, -36),
                    (0.48, -36),
                    (0.81, -26),
                    (1, -13),
                    (1, 11),
                    (0.82, 25),
                    (0.46, 34),
                    (-0.46, 34),
                    (-0.82, 25),
                    (-1, 11),
                    (-1, -13),
                    (-0.81, -26),
                ]
            ],
            c,
        )
    for s in (-1, 1):
        for a, c in [(14, "#b83c24"), (26, "#e77930")]:
            line(
                [(s * a // 2, -34), (s * (a - 2), -18), (s * a, 0), (s * (a - 2), 17), (s * a // 2, 32)], c, 2
            )
    for j in (-1, 1):
        line([(-31, j * 18), (-15, j * 21), (16, j * 21), (30, j * 18)], "#ffb342")
    for yy in (-40, 32):
        band(16, yy, yy + 7, "#602335")
        band(15, yy + 1, yy + 2, "#ffb944")
        band(13, yy + 5, yy + 6, "#b75329")
    poly([(0, -12), (9, 0), (0, 12), (-9, 0)], "#ffe093")
    poly([(0, -8), (6, 0), (0, 8), (-6, 0)], "#f6852e")
    band(2, -2, 2, "#fff09c")
    band(2, 40, 52, "#fda639")
    poly([(0, 44), (5, 49), (0, 54), (-5, 49)], "#ab2e22")
    band(4, 53, 56, "#f8a635")
    for j in range(-4, 5, 2):
        line([(j, 56), (round(1.4 * j) + dx, 74 - abs(j) + j % 3)], "#de4627" if j % 4 else "#f17b23", 2)


def river(f, porch=False):
    im = plate(porch).copy()
    d = ImageDraw.Draw(im)
    t = (f // 3) * pi / 19
    if porch:
        for x, y in [(268, 68), (784, 88)]:
            d.line((x, y, x + round(2 * sin(t)), y + 36), "#f18738", 2)
        return im
    for j, (x, y, k) in enumerate([(64, 57, 1.08), (873, 57, 1.05), (193, 25, 0.56), (782, 16, 0.50)]):
        lamp(d, x, y, k, round(4 * sin(t * 0.67 + j * 2)), round(1 + sin(t + j)))
    for j, x in enumerate([57, 184, 260, 354, 448, 537, 639, 716, 845, 917]):
        for i in range(5):
            u = x + round(7 * sin(t + j + 2 * i))
            y = 311 + 9 * i + (j * 3 + i) % 5
            d.line((u - 6, y, u + round(7 + 4 * sin(j + t + i)), y), ["#ae6556", "#644762", "#86565f"][i % 3])
    for j, (x, y) in enumerate([(147, 258), (386, 267), (684, 241), (812, 243)]):
        d.rectangle((x, y, x + 3, y + 6), ["#6e5057", "#846055", "#ac7252"][round(1 + sin(t * 0.5 + j * 2))])
    return im
