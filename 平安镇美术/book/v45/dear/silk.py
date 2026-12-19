"""08 · 紫带梅信。局部原画坐标 1:1 对应 C，耳侧悬扣、短里带、长面带各自活动。"""

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw
from render import ease, turn
from score import at, beat, pose


def present(f):
    p = pose(210)
    p.x, p.y, p.s = 883, 1011, 0.836
    p.breath = math.sin((f + 5) * math.pi / 38)
    p.ear = 0.8 * beat(f, 7, 13, 15, 24) + 0.51 * beat(f, 113, 120, 121, 131)
    p.farEar = 0.64 * beat(f, 3, 9, 11, 18) + 0.27 * beat(f, 107, 113, 115, 128)
    p.blink = max(
        beat(f, 32, 36, 37, 43),
        0.2 * beat(f, 52, 66, 76, 83),
        beat(f, 120, 127, 135, 143),
        0.2 * beat(f, 165, 174, 176, 184),
    )
    p.gx, p.gy = at(
        f,
        (0, -5, -5),
        (8, -4, -5),
        (14, 9, 6),
        (22, 6, 10),
        (38, 5, 9),
        (73, 8, 9),
        (90, 9, 10),
        (104, 9, 5),
        (114, 4, 4),
        (121, -5, -8),
        (167, -6, -8),
        (182, -5, -5),
    )
    p.smile = at(
        f,
        (0, 0.72),
        (12, 0.71),
        (29, 0.44),
        (50, 0.2),
        (78, 0.32),
        (99, 0.47),
        (109, 0.53),
        (123, 0.89),
        (133, 0.98),
        (152, 1),
        (179, 0.88),
        (194, 0.87),
    )
    p.nx, p.ny, p.roll, p.cx, p.cy = at(
        f,
        (0, -11, -2, -2, 0, 0),
        (12, -10, 1, -2, 0, 0),
        (22, 10, -14, -5, 4, -4),
        (42, 18, 22, 5, 6, 12),
        (62, 27, 58, 10, 9, 22),
        (74, 14, 60, 9, -10, 23),
        (85, 1, 54, 6, -26, 16),
        (95, -2, 42, 4.5, -28, 10),
        (103, 9, 29, 6, -27, 4),
        (112, 6, 35, 5, -16, 14),
        (119, -4, 12, 1, -3, 11),
        (131, -19, -33, -6, 5, -14),
        (144, -14, -13, -3, 7, 6),
        (157, -11, -21, -1, 4, 0),
        (176, -8, -11, 0.9, 1, -2),
        (194, -11, -14, 0.2, 0, 0),
    )
    p.hx, p.hy = at(
        f,
        (0, 0, 0),
        (52, 3, 5),
        (75, -6, 5),
        (91, -9, -3),
        (115, 0, 5),
        (135, 3, -3),
        (153, 0, 0),
    )
    p.tail = at(
        f,
        (0, -3),
        (14, -1),
        (29, 15),
        (50, -6),
        (69, 1),
        (80, -6),
        (99, -1),
        (115, -12),
        (131, 13),
        (144, -8),
        (156, 12),
        (176, -7),
        (193, 3),
    )
    x, up, pitch, p.offer = at(
        f,
        (74, 1005, 0, 0, 0),
        (81, 997, 41, 15, 0.12),
        (87, 1017, 86, 13, 0.28),
        (93, 1064, 118, 1, 0.52),
        (98, 1101, 137, -6, 0.68),
        (102, 1106, 133, -5, 0.68),
        (110, 1076, 93, 9, 0.4),
        (115, 1035, 51, 11, 0.19),
        (121, 1005, 0, 0, 0),
    )
    p.feet["far"] = [x, 1150, up, pitch]
    # Mounted on the far ear disc, behind the temple and clear of the whisker.
    q = math.radians(p.roll)
    p.tug = at(
        f,
        (0, 18),
        (9, 10),
        (17, -9),
        (32, 6),
        (52, -4),
        (63, 3),
        (78, 0),
        (99, 0),
        (108, 14),
        (120, -7),
        (134, 4),
        (146, -3),
        (162, 2),
        (180, 0),
    )
    dx = 453 + p.tug
    dy = 129 - 0.37 * p.tug
    p.pin = (
        775 + p.nx + dx * math.cos(q) - dy * math.sin(q),
        550 + p.ny - 4 * p.breath + dx * math.sin(q) + dy * math.cos(q),
    )
    p.time = f
    return p


def swing(f):
    return at(
        f,
        (0, 51),
        (5, 45),
        (13, 13),
        (21, -17),
        (24, -16),
        (37, 17),
        (54, -10),
        (71, 6),
        (86, -6),
        (92, -6),
        (98, 6),
        (106, 28),
        (109, 27),
        (124, -8),
        (138, 12),
        (154, -4),
        (168, 6),
        (183, 0),
        (194, 2),
    )


@lru_cache(None)
def textile(part):
    # A fixed noise field woven into the ink, never a new screen grain per frame.
    k = 3
    cx, cy = (174, 310) if part == "pin" else (72, 100)
    im = Image.new("RGBA", ((cx + 72) * k, (cy + 356) * k))
    d = ImageDraw.Draw(im)

    def line(points, color, w):
        d.line(
            [((x + cx) * k, (y + cy) * k) for x, y in points],
            fill=color,
            width=round(k * w),
            joint="curve",
        )

    def dot(x, y, r, color):
        d.ellipse(
            ((x + cx - r) * k, (y + cy - r) * k, (x + cx + r) * k, (y + cy + r) * k),
            color,
        )

    def plum(x, y, r, colors):
        for i in range(5):
            a = i * math.pi * 0.4 - 0.91
            u, v = x + 0.61 * r * math.cos(a), y + 0.61 * r * math.sin(a)
            dot(u, v, 0.54 * r, colors[0])
            dot(u, v - 0.02 * r, 0.445 * r, colors[1])
            dot(u - 0.09 * r, v - 0.14 * r, 0.29 * r, colors[2])
            line([(x, y), (u, v)], colors[0], max(1, r * 0.062))
        dot(x, y, 0.29 * r, "#9f332a")
        dot(x - 1, y - 1, 0.19 * r, "#ffd361")
        dot(x - 2, y - 2, 0.072 * r, "#fff5d5")

    fleck = ("#a15b3f", "#ffcc63", "#ffefa1")
    if part == "pin":
        # A bronze ear disc is visible in profile behind the temple, above the whisker.
        for x, y, r, c in [
            (-136, -219, 72, "#5f2019"),
            (-137, -219, 68, "#d89163"),
            (-140, -225, 65, "#ffeac1"),
            (-125, -220, 58, "#712819"),
            (-125, -220, 54, "#d56c2c"),
            (-123, -226, 48, "#f4a13d"),
            (-122, -232, 40, "#ffd673"),
            (-112, -234, 27, "#843d23"),
            (-112, -236, 24, "#d67525"),
            (-109, -242, 19, "#ffe6a4"),
        ]:
            dot(x, y, r, c)
        path = [
            (-87, -226),
            (-64, -209),
            (-42, -181),
            (-28, -157),
            (-16, -126),
            (-8, -96),
            (-4, -68),
            (-2, -40),
            (0, -22),
        ]
        for w, c in [(20, "#4c1917"), (13, "#bc4d20"), (8, "#ffc559"), (3, "#fff4b0")]:
            line(path, c, w)
        for x, y in path[1:-1]:
            line([(x - 6, y + 5), (x + 5, y - 3)], "#8a371f", 3)
            line([(x - 5, y + 8), (x + 6, y)], "#ffe699", 2)
        for x, y, r in [(-70, -213, 17), (-8, -97, 15), (-3, -68, 12)]:
            dot(x, y, r, "#521521")
            dot(x, y - 1, r - 3, "#623442")
            dot(x + 1, y - 3, r - 5, "#e95739")
            dot(x - 2, y - 6, 3, "#ffd986")
        for x, y in [(-15, -40), (16, -39)]:
            dot(x, y, 17, "#6c2030")
            dot(x, y, 13, "#b73234")
            dot(x, y, 8, "#fb8064")
            dot(x, y, 6, "#732527")
        for r, c in [
            (32, "#581924"),
            (28, "#d4792e"),
            (25, "#ffe99e"),
            (21, "#792937"),
            (18, "#343939"),
            (14, "#35867a"),
        ]:
            dot(1, -1, r, c)
        plum(1, -1, 17, ("#873037", "#f48c65", "#ffe6b5"))
        dot(0, 30, 13, "#5b201c")
        dot(-1, 29, 10, "#42a698")
        dot(-4, 25, 4, "#ffeeb2")
    else:
        back = part == "back"
        # Gilt double selvedge, plum branch, gathered root and split hem.
        y, x = np.mgrid[-100 : 356 : 1 / k, -72 : 72 : 1 / k]
        w = 26 + 24 * ease(y / 95) + 2 * np.sin(y * 0.039)
        bottom = 316 + np.abs(x) * 0.66 - 14
        edge = np.minimum.reduce((w - abs(x), bottom - y, y + 5))
        val = (
            np.sin(x * 0.095 + y * 0.016)
            + 0.36 * np.sin(x * 0.23 - y * 0.026)
            + 0.58 * np.cos(y * 0.06 + x * 0.014)
        ) * 0.44
        rgb = np.array([112, 42, 98] if back else [151, 66, 138]) + val[..., None] * [
            51,
            37,
            39,
        ]
        # Dark pleats fan out from under the bead, then relax across the embroidery.
        fold = (1 - ease((y - 18) / 145)) * (
            np.sin((x + 0.08 * y) * 0.32) * 0.38 - 0.32
        )
        rgb += fold[..., None] * [56, 44, 54]
        for b, c in [
            (10, [99, 36, 72]),
            (8, [255, 179, 76]),
            (6, [254, 227, 145]),
            (4, [170, 77, 45]),
            (3, [81, 24, 40]),
        ]:
            rgb[edge < b] = c
        for v in range(24, 294, 9):
            for x0 in (-1, 1):
                j = x0 * (15 + 24 * ease(v / 95) + 2 * math.sin(v * 0.039))
                line([(j, v), (j + x0 * 1.4, v + 4)], "#ffc57b", 1)
        base = Image.fromarray(
            np.uint8(np.dstack((np.clip(rgb, 0, 255), 255 * (edge > 0))))
        )
        im = Image.alpha_composite(base, im)
        d = ImageDraw.Draw(im)
        branch = [(-27, 284), (-12, 248), (-6, 221), (15, 190), (19, 166), (26, 141)]
        line(branch, "#7c2948", 6)
        line(branch, "#e7884c", 4)
        line([(a - 1, b) for a, b in branch], "#ffce77", 1.7)
        line([(-8, 232), (-25, 205), (-25, 187)], "#ffac75", 2)
        line([(-10, 246), (17, 237), (25, 215)], "#ffba64", 2)
        plum(-10, 183, 18, fleck)
        plum(14, 234, 14, ("#a54d49", "#f7a88b", "#ffeed0"))
        plum(13, 134, 10, fleck)
        for x, y, r in [
            (-15, 97, 3),
            (4, 64, 2),
            (16, 210, 3),
            (-18, 277, 3),
            (19, 268, 2),
            (-24, 213, 4),
            (-20, 151, 3),
        ]:
            dot(x, y, r, "#ffce71")
    data = np.asarray(im)
    y, x = np.indices(data.shape[:2], dtype=np.float32)
    fibre = 3.8 * np.sin(2.02 * x + 0.5 * np.cos(y * 0.1)) + np.random.default_rng(
        45
    ).normal(0, 4.1, x.shape)
    rgb = np.clip(data[:, :, :3] + fibre[..., None], 0, 255).astype("uint8")
    out = np.asarray(
        Image.fromarray(np.dstack((rgb, data[:, :, 3]))).resize(
            (im.width // k, im.height // k), Image.Resampling.LANCZOS
        )
    )
    return out[:, :, :3].copy(), out[:, :, 3].copy()


def gift(stage):
    p = stage.p
    X, Y = p.pin
    for part, delta, delay, sz in [
        ("back", 14, 4, 0.78),
        ("face", 0, 0, 1),
        ("pin", 0, 0, 1),
    ]:
        a = -p.roll if part == "pin" else swing(p.time - delay) + delta
        lag = 0 if part == "pin" else swing(p.time - delay - 4) - swing(p.time - delay)

        def wrap(x, y, a=a, lag=lag, sz=sz, part=part):
            u, v = turn((x - X) / sz, (y - Y) / sz, -a)
            if part == "pin":
                # A light tug reaches the knot before the long end reverses.
                fixed = p.tug * (1 - ease((v + 214) / 173))
                return u + 174 + fixed, v + 310 - 0.37 * fixed
            h = ease(v / 327)
            if part == "face" and 88 < p.time < 132:
                # The toe holds the left edge; the ridge crosses the embroidered face.
                f = p.time
                fold = beat(f, 88, 95, 98, 106) * ease((u + 22) / 62)
                u -= 12 * fold * ease(1 - ((v + 0.24 * u - 186) / 86) ** 2)
                # Swing the split hem about the crease, not about the clasp.
                cut = at(f, (88, 284), (93, 260), (97, 232), (102, 207))
                free = ease((v - cut) / 80)
                drag = (a - swing(f - 3)) * beat(f, 90, 96, 111, 132)
                lag *= 1 - ease(1.1 - ((v - 158) / 95) ** 2) * beat(
                    f, 101, 106, 111, 121
                )
                u, t = turn(u, v - 192, 1.65 * drag * free)
                v = t + 192
            u -= h * lag * 2.0 + np.sin(v * 0.023 + 0.025 * a) * h * 8
            if part == "face":
                press = beat(p.time, 88, 94, 96, 102) * ease(
                    1.1 - ((v - 224) / 111) ** 2
                )
                u -= press * 10
                u *= 1 + 0.06 * press
            u *= 1 + 0.076 * np.sin(v * 0.041 + a * 0.052)
            return u + 72, v + 100

        box = (
            (X - 254, Y - 350, X + 117, Y + 64)
            if part == "pin"
            else (X - 226, Y - 112, X + 415, Y + 368)
        )
        stage.paint(*textile(part), box, wrap)
