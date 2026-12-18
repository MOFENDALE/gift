"""Print the transparent master plates on warm fibre paper. Input: draw.cjs output folder."""

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

art = Path(__file__).parent / "art"
source = Path(sys.argv[1])
rng = np.random.default_rng(17)
random.seed(17)
size = 2048


def pulp(n, strength):
    base = rng.normal(0, 1, (n, n)).astype("float32") * 2.3
    for zoom, level in [(3, 2.9), (10, 2.2), (26, 1.7), (102, 2.4)]:
        a = rng.normal(0, level, (n // zoom, n // zoom)).astype("float32")
        base += np.asarray(Image.fromarray(a).resize((n, n), Image.Resampling.BICUBIC))
    return base * strength


# One wash and a deckled fibre pass at full scale; not an animated noise layer.
def paint_master(file):
    plate = (
        Image.open(file).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    )
    alpha = plate.getchannel("A")
    base = np.array(plate.convert("RGB"), dtype="float32")
    soft = np.asarray(
        plate.convert("RGB").filter(ImageFilter.GaussianBlur(6)), dtype="float32"
    )
    pigment = pulp(size, 0.98)[:, :, None]
    base = 0.91 * base + 0.09 * soft
    base += pigment * np.array([0.88, 1, 1.16], dtype="float32")
    base = np.clip(base, 0, 255).astype("uint8")
    base[np.array(alpha) == 0] = 0
    out = Image.fromarray(base)
    out.putalpha(alpha)
    out.save(art / file.name, compress_level=6)
    return out


def font(n):
    return ImageFont.truetype("C:/Windows/Fonts/simkai.ttf", n)


def paper():
    n = 2160
    p = Image.new("RGB", (n, n), "#fbefd5")
    g = ImageDraw.Draw(p)
    for i in range(823, 0, -1):
        f = i / 823
        a = (int(243 - 2 * f), int(207 - 36 * f), int(136 - 35 * f))
        g.ellipse((1080 - i, 1045 - i, 1080 + i, 1045 + i), a)
    g.ellipse((242, 207, 1918, 1883), outline="#c7894a", width=3)
    g.ellipse((302, 267, 1858, 1823), outline="#ffe7b0", width=3)
    for j in range(120):
        a = j * math.pi / 60
        x, y = 1080 + 804 * math.cos(a), 1045 + 804 * math.sin(a)
        g.ellipse((x - 3, y - 3, x + 3, y + 3), fill="#ffe6a7")
    # Horizontal cloud banks, opening towards the portrait.
    for flip in (False, True):
        layer = Image.new("RGBA", p.size)
        q = ImageDraw.Draw(layer)
        for x, y, z in [
            (100, 700, 1.2),
            (32, 762, 0.58),
            (146, 1276, 1),
            (450, 369, 0.7),
            (185, 1232, 0.55),
        ]:
            for dx, dy, r in [(0, 0, 41), (55, -12, 52), (125, 0, 35), (176, 0, 27)]:
                q.ellipse(
                    (x + (dx - r) * z, y + (dy - r) * z, x + (dx + r) * z, y + 20 * z),
                    "#ffeac6",
                    "#c99b53",
                    3,
                )
            q.rounded_rectangle(
                (x - 40 * z, y, x + 380 * z, y + 20 * z), 10, "#ffeac6", "#c99b53", 3
            )
            q.line((x - 52 * z, y + 34 * z, x + 253 * z, y + 34 * z), "#d59e46", 4)
        if flip:
            layer = layer.transpose(Image.Transpose.FLIP_LEFT_RIGHT).crop(
                (0, -180, 2160, 1980)
            )
        p.paste(layer, (0, 0), layer)
    for i in range(190):
        x, y = random.randint(90, 2070), random.randint(85, 2020)
        if not (400 < x < 1790):
            r = random.choice([2, 3, 5, 8, 14])
            g.polygon(
                [(x - r, y), (x, y - r * 1.65), (x + r, y), (x, y + r * 1.65)],
                random.choice(["#db9749", "#e9b257", "#e5bf75"]),
            )
    for x, y, r in [
        (90, 1650, 38),
        (214, 1592, 24),
        (106, 495, 22),
        (1888, 520, 39),
        (1971, 437, 18),
        (1795, 380, 15),
    ]:
        for j in range(5):
            a = j * math.pi * 0.4
            xx, yy = x + r * math.sin(a), y + r * math.cos(a)
            g.ellipse(
                (xx - 0.72 * r, yy - 0.72 * r, xx + 0.72 * r, yy + 0.72 * r),
                fill="#df6a57",
                outline="#bb4537",
                width=2,
            )
        g.ellipse((x - r / 2, y - r / 2, x + r / 2, y + r / 2), fill="#ffda89")
    for inset, w in [(38, 5), (52, 2)]:
        g.rectangle((inset, inset, n - inset, n - inset), outline="#c38d49", width=w)
    for x0, y0, h, k in [
        (38, 38, 1, 1),
        (2122, 38, -1, 1),
        (38, 2122, 1, -1),
        (2122, 2122, -1, -1),
    ]:
        for dx, dy in [(0, 62), (62, 0), (62, 62)]:
            x, y = x0 + h * dx, y0 + k * dy
            g.line(
                [
                    (x, y),
                    (x + 62 * h, y),
                    (x + 62 * h, y + 62 * k),
                    (x, y + 62 * k),
                    (x, y),
                ],
                fill="#b17b41",
                width=5,
            )
    out = np.array(p, dtype="float32") + pulp(n, 1.45)[:, :, None]
    return Image.fromarray(np.clip(out, 0, 255).astype("uint8"))


base = paper()
texture = np.clip(
    np.array([250, 240, 219]) + pulp(640, 0.72)[:, :, None], 0, 255
).astype("uint8")
Image.fromarray(texture).save(art / "paper.webp", quality=91)
for name in ["A", "B", "C", "black", "gold", "white", "jade", "pink"]:
    sprite = paint_master(source / (name + ".png"))
    sprite.resize((368, 368)).save(art / (name + ".webp"), quality=93)
    if len(name) > 1:
        continue
    page = base.copy()
    pen = ImageDraw.Draw(page)
    pen.text(
        (1080, 138),
        "平 安 镇  ·  岁 时 灵 兽 录",
        font=font(52),
        fill="#863c2a",
        anchor="mm",
    )
    pen.ellipse((280, 1652, 1880, 1846), fill="#edc386")
    pen.ellipse((427, 1683, 1717, 1823), fill="#d99e5c")
    page.paste(
        (small := sprite.resize((1756, 1756), Image.Resampling.LANCZOS)),
        (202, 135),
        small,
    )
    pen.text((1080, 1924), "红 金 醒 狮", font=font(112), fill="#692521", anchor="mm")
    pen.text(
        (1080, 2032),
        {
            "A": "一  ·  绒 球 报 喜",
            "B": "二  ·  岁 岁 相 伴",
            "C": "三  ·  描 金 醒 瑞",
        }[name],
        font=font(50),
        fill="#a23727",
        anchor="mm",
    )
    page.save(art / f"{name}-print.jpg", quality=95, subsampling=0)
