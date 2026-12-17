"""回灯渡 · 一笼春。物件按960的桥面坐标定位，场景绘在双精度层。"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from town import ROOT, h


def dress(p, day):
    h.rng.seed(330)
    d = ImageDraw.Draw(p, "RGBA")
    ink = "#2a192c"
    brass = "#cc7840"
    gold = "#ffdb88"
    wine = "#a32f23"

    def line(points, c, w=1):
        d.line(
            [(round(2 * x), round(2 * y)) for x, y in points],
            c,
            round(2 * w),
            joint="curve",
        )

    def oval(x, y, w, r, c):
        h.oval(d, 2 * x, 2 * y, 2 * w, 2 * r, c)

    def ring(x, y, w, r, c, t=1):
        d.ellipse(
            ((x - w) * 2, (y - r) * 2, (x + w) * 2, (y + r) * 2),
            outline=c,
            width=round(t * 2),
        )

    # 门下弧洞和探爪能推开的短帘；踏板宽过一只兔子的后足。
    for x, y in [(66, 445), (886, 449)]:
        for r, c in [(21, ink), (19, brass), (17, "#60222b"), (15, "#211628")]:
            oval(x, y - 7, r, r, c)
            line([(x - r, y - 4), (x + r, y - 4)], c, 10)
        for j in (-8, -3, 2, 7):
            line([(x + j, y - 16), (x + j * 1.3, y - 8 + (j + 8) % 3)], "#1f6569", 6)
            line([(x + j * 0.7, y - 17), (x + j * 1.2, y - 9)], gold, 0.7)
        line([(x - 15, y - 16), (x + 15, y - 16)], brass, 2)
        for off, c in [(4, ink), (2, "#855146"), (0, "#f0ac60")]:
            line([(x - 24, y + off), (x + 24, y + off)], c, 2)
    # 屋檐的落脚横枝、盘草巢。
    for x, y, sign in [(108, 113, 1)]:
        line([(x, y + 17), (x + sign * 30, y), (x, y)], ink, 5)
        line([(x - 12, y), (x + 40, y)], "#542a2a", 6)
        line([(x - 12, y - 3), (x + 40, y - 3)], "#de934c", 1)
        oval(x, y - 6, 19, 5, ink)
        oval(x, y - 8, 16, 3, "#a4502e")
        for j in range(28):
            ox = h.ri(-12, 12)
            oy = h.ri(-6, -2)
            line(
                [(x + ox - 7, y + oy - 3), (x + ox, y + oy), (x + ox + 6, y + oy - 2)],
                h.pick([gold, "#9e4930", "#e58d3f"]),
                1,
            )
    # 石埠的水纹，点着浮灯；步痕从水边走到铺下。
    for x, y in [(413, 355), (445, 343), (492, 350)]:
        ring(x, y + 1, 13, 2, "#f9cc976a")
        oval(x, y, 6, 1.6, wine)
        oval(x, y - 2, 4, 2, gold)
        oval(x, y - 5, 1, 3, "#ffeba5")
        h.light(p, x * 2, y * 2, 28, "#ff7825", 0.43)
    for i in range(7):
        x = 124 + i * 17
        y = 511 - i * 5 + (i % 2) * 10
        c = "#edceaa8c" if not day else "#62504698"
        oval(x, y, 4, 2, c)
        for a, b in ((0, -4), (4, -3), (6, 0)):
            oval(x + a, y + b, 1.4, 1, c)
    # 低出糕台，短腿、漆边、青瓷盘、桂花糕。
    x = 166
    y = 461
    oval(x, y + 6, 48, 8, "#15132ab0")
    for i in (-29, 29):
        line([(x + i, y), (x + i, y - 21)], ink, 7)
        line([(x + i - 1, y), (x + i - 1, y - 20)], "#933728", 4)
    for j, c in [(0, ink), (-2, wine), (-5, brass), (-6, "#57252b")]:
        oval(x, y - 14 + j, 45, 10, c)
    ring(x, y - 21, 44, 10, gold)
    oval(x, y - 21, 32, 7, "#34878b")
    ring(x, y - 21, 31, 7, "#a9e2d1")
    for xx, yy in [
        (x - 9, y - 25),
        (x + 9, y - 25),
        (x - 17, y - 19),
        (x, y - 19),
        (x + 17, y - 19),
        (x, y - 29),
    ]:
        for off, c in [(0, "#703225"), (-1, "#cc6f2d"), (-5, "#ffe7a5")]:
            oval(xx, yy + off, 8, 3, c)
        for i in (-3, 0, 3):
            oval(xx + i, yy - 5 + (i == 0), 1, 1, brass)
    # 送行的灯；提环足够让狐狸用嘴衔走。
    x = 585
    y = 473
    oval(x, y + 27, 33, 5, "#130e229b")
    h.lamp(d, x * 2, y * 2, 42, False)
    ring(x, y - 31, 10, 11, ink, 3)
    ring(x, y - 31, 10, 11, gold, 1)
    # A folded greeting hangs from the loop, not a human-height handle.
    line(
        [(x + 2, y - 41), (x + 14, y - 40), (x + 21, y - 22), (x + 29, y - 16)], ink, 3
    )
    line(
        [(x + 2, y - 42), (x + 14, y - 41), (x + 21, y - 23), (x + 29, y - 17)],
        "#ef4724",
        1.6,
    )
    for yy in range(4):
        line([(x + 27 + yy, y - 19), (x + 31 + yy, y - 9)], wine, 1)
    oval(x + 28, y - 18, 3, 3, ink)
    oval(x + 28, y - 18, 2, 2, gold)
    for t, c in [(0, ink), (-2, brass), (-3, gold)]:
        oval(x, y + 25 + t, 14, 3, c)
    h.light(p, x * 2, y * 2, 155, "#ff7c1a", 0.18 if day else 0.53)
    for x, y in ((82, 450), (142, 461), (37, 468), (848, 494), (914, 483)):
        oval(x, y, 2, 1, "#f3d8a89b")
        oval(x + 3, y - 2, 1, 1, "#eeb1909b")
    # baked seals, round like the rabbit's own moon stamp
    for i in range(46):
        x = h.ri(0, 959)
        y = h.ri(451, 539)
        line(
            [(x, y), (x + 2, y + 1), (x + 5, y)],
            h.pick(["#bb3436", "#fb7d63", "#fabc6a", "#891d32"]),
            1.4,
        )

    if not day:
        h.light(p, 535, 909, 265, "#f17b32", 0.21, 125)
        h.light(p, 1430, 909, 300, "#ff8820", 0.18, 135)
    return p


def cast(key):
    if key == "lion":
        im = Image.open(ROOT.parent / "v25/O/tilt.png").resize((250, 250), 0)
        return im.crop(im.getbbox())
    return Image.open(ROOT / "sprites" / f"{key}.png")


def place(im, key, x, ground, scale, day):
    piece = cast(key)
    w, height = piece.size
    left = x - w // 2
    top = ground - height
    shadow = Image.new("L", im.size)
    d = ImageDraw.Draw(shadow)
    for y in range(height - 1, height - 22, -1):
        for j in range(w):
            if piece.getpixel((j, y))[3]:
                px = (left + j + (height - y) * (0.6 if day else -0.45)) * scale
                py = (ground - (height - y) * 0.31) * scale
                h.oval(d, px, py, 4 * scale, 3 * scale, 170)
    im.paste(
        "#201b31" if not day else "#443342",
        (0, 0, *im.size),
        shadow.filter(ImageFilter.GaussianBlur(3 * scale)),
    )
    # Color on the facing edges only, keep the original lion pixels untouched.
    if not day and key != "lion":
        h.light(
            piece,
            0 if key in ("ember", "mist") else w,
            height * 0.66,
            w * 0.78,
            "#ff8124",
            0.24,
        )
    piece = piece.resize((w * scale, height * scale), 0)
    im.paste(piece, (left * scale, top * scale), piece)


def scene(plate, day, rabbit, fox, scale=1):
    p = (
        plate.copy()
        if scale == 2
        else plate.resize((960, 540), Image.Resampling.LANCZOS)
    )
    for k, x, y in [(rabbit, 298, 487), (fox, 687, 497), ("lion", 462, 514)]:
        place(p, k, x, y, scale, day)
    return p


if __name__ == "__main__":
    u = Path(sys.argv[1])
    cast("lion").save(ROOT / "sprites/lion.png")
    for name in ["night", "day"]:
        day = name == "day"
        p = dress(Image.open(u / (name + ".png")).convert("RGB"), day)
        scene(p, day, "pearl", "ember", 2).save(ROOT / (name + ".png"))
        scene(p, day, "pearl", "ember").save(ROOT / (name + "-play.png"))
        if not day:
            scene(p, day, "sweet", "mist").save(ROOT / "other.png")
