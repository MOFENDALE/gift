"""平安灯楼 • 守水尺的两间小值房、透空悬灯；平安桥 • 单孔分券。"""

from timber import *


def blocks(d, x, y, w, h, piece=30, shade=0.0):
    y1 = y + h
    row = 0
    while y < y1:
        hh = min(y1 - y, piece * u(0.62, 1.18))
        xx = x
        while xx < x + w:
            ww = min(x + w - xx, piece * u(1.13, 2.92))
            c = mix("#101a30", "#516888", u(0.21, 0.78) * (1 - shade))
            box(d, xx, y, ww, hh, c)
            line(
                d,
                [(xx, y + hh - 1), (xx + ww - 1, y + hh - 1), (xx + ww - 1, y)],
                "#131a32",
                max(1, hh * 0.084),
            )
            line(d, [(xx + 2, y + 1), (xx + ww * 0.82, y + 1)], mix(c, "#92aac7", 0.22), hh * 0.087)
            for i in range(int(ww * hh * 0.009)):
                bx, by = xx + u(0.06, 0.76) * ww, y + hh * u(0.12, 0.89)
                box(d, bx, by, ww * u(0.012, 0.17), 1 + hh * u(0, 0.1), mix(c, pick([INK, "#677494"]), 0.36))
            xx += ww
        y += hh
        row += 1


def flower(d, x, y, r, ink, fill):
    for i in range(5):
        a = i * tau / 5 - 1.57
        xx, yy = x + cos(a) * r * 0.6, y + sin(a) * r * 0.6
        oval(d, xx, yy, r * 0.43, r * 0.43, ink)
        oval(d, xx, yy, r * 0.32, r * 0.32, fill)
    oval(d, x, y, r * 0.24, r * 0.24, GOLD)


def tower(img, x, y, s):
    # y 为水边基脚。大灯在两道穿枋之间，仅灯框实、中心透空。
    d = ImageDraw.Draw(img)

    def pt(a, b):
        return x + a * s, y - b * s

    def l(coords, c, t=1):
        line(d, [pt(a, b) for a, b in coords], c, t * s)

    def rect(a, b, w, h, c):
        box(d, *pt(a, b + h), w * s, h * s, c)

    def dot(a, b, w, h, c):
        oval(d, *pt(a, b), w * s, h * s, c)

    def beam(a, b, w, h):
        for p, t, c in [
            (0, 1, INK),
            (0.084, 0.811, "#782534"),
            (0.13, 0.32, "#c64b2d"),
            (0.18, 0.044, "#f69a52"),
        ]:
            rect(a + p * w, b, t * w, h, c)
        for off in (3, h - 8):
            rect(a, b + off, w, 4, "#daa157")

    def floor(a, b, w, h, n):
        rect(a - w * 0.5, b, w, h, "#501829")
        step = w / n
        for j in range(n):
            f = a - 0.5 * w + step * j
            pane(d, *pt(f + 3, b + h - 4), (step - 6) * s, (h - 13) * s, True, 1)
            beam(f - 4, b, 9, h)
        beam(a + w * 0.5 - 4, b, 9, h)
        for k in (0, h):
            rect(a - w * 0.57, b + k - 4, w * 1.14, 10, "#542535")
            rect(a - w * 0.57, b + k - 2, w * 1.14, 2, "#f7983c")

    blocks(d, *pt(-486, 113), 972 * s, 114 * s, 23 * s)
    for i in range(5):
        rect(-500 + i * 3, 88 + i * 6, 1000 - i * 6, 6, pick(["#475777", "#2b405f", "#28374f", "#8597ad"]))
    for j in range(15):
        rect(-127 + j * 2, j * 8, 254 - j * 4, 8, "#222135")
        rect(-127 + j * 2, j * 8 + 6, 254 - j * 4, 2, "#b4b9c2")
    for sign in (-1, 1):
        a = sign * 312
        floor(a, 127, 221, 125, 5)
        brackets(d, *pt(a, 241), 100 * s, 32 * s, 5)
        roof(d, *pt(a, 260), 166 * s, 84 * s, 2, 0, 0.49)
        rail(d, x + (a - 134) * s, x + (a + 134) * s, y - 126 * s, 30 * s, 6, 0, True)
        for q in (-1, 1):
            lamp(d, *pt(a + q * 125, 229), 13 * s)
            light(img, *pt(a + q * 125, 229), 76 * s, "#ff6f21", 0.72)
        for j in range(3):
            xx = sign * (476 - 7 * j)
            l([(xx, 120), (xx, 226 - j * 8)], "#241e36", 3)
            l(
                [
                    (xx, 209 - j * 8),
                    (xx + sign * 31, 190 - j * 8),
                    (xx + sign * 15, 189 - j * 8),
                    (xx + sign * 17, 146 - j * 8),
                    (xx, 160 - j * 8),
                ],
                pick(["#a82a21", "#c04e29", "#e07b31"]),
                6,
            )
    floor(0, 123, 340, 149, 7)
    for sign in (-1, 1):
        for j in (125, 157):
            beam(sign * j - 9, 119, 20, 561)
        for j in range(7):
            b = 367 + j * 40
            l([(sign * 128, b), (sign * 155, b + 17), (sign * 128, b + 40)], "#d67a42", 3)
            dot(sign * 139, b + 18, 3, 3, GOLD)
        l([(sign * 155, 539), (sign * 85, 632), (sign * 45, 632)], "#652332", 16)
        l([(sign * 155, 539), (sign * 85, 632), (sign * 45, 632)], "#f7a454", 3)
    for b in (323, 619):
        rect(-183, b, 366, 25, "#782638")
        rect(-171, b + 4, 342, 14, "#0d3843")
        for j in range(-8, 9):
            a = j * 20
            l([(a - 10, b + 11), (a, b + 18), (a + 10, b + 11), (a, b + 4), (a - 10, b + 11)], "#df9646", 1.7)
            dot(a, b + 11, 2, 2, "#f9c76f")
        for j in (0, 23):
            l([(-183, b + j), (183, b + j)], GOLD, 2)
    for b, h, w in [(268, 91, 264), (675, 112, 247)]:
        brackets(d, *pt(0, b - 16), w * s * 0.73, 48 * s, 9)
        roof(d, *pt(0, b), w * s, h * s, 2, 0, 0.42)
        for sign in (-1, 1):
            for j in range(3):
                xx = sign * (w - 14 - j * 21)
                yy = b - j * 12 - 7
                lamp(d, *pt(xx, yy), s * (13 - j * 2), True, j == 1)
                light(img, *pt(xx, yy), s * 52, "#ff7529", 0.74)
    rail(d, x - 205 * s, x + 205 * s, y - 124 * s, 36 * s, 10, 0, True)
    for sign in (-1, 1):
        for q in (120, 177):
            beam(sign * q - 8, 348, 15, 269)
        for j in range(5):
            a = sign * (120 - j * 10)
            l([(a, 606), (a, 625 - 12 * j), (a - sign * 36, 625 - 12 * j)], "#b8603a", 3)
    floor(0, 770, 249, 82, 6)
    brackets(d, *pt(0, 843), 136 * s, 31 * s, 7)
    rail(d, x - 159 * s, x + 159 * s, y - 765 * s, 27 * s, 8, 0, True)
    roof(d, *pt(0, 866), 203 * s, 125 * s, 2, 0, 0.015)
    for sign in (-1, 1):
        lamp(d, *pt(178 * sign, 863), s * 11)
        l([(sign * 2, 986), (sign * 135, 866)], "#ca905a", 1)
    beam(-9, 983, 18, 30)
    for j, r in enumerate([23, 17, 13, 9, 7, 4]):
        dot(0, 990 + 13 * j, r, r * 0.74, "#512735")
        dot(-r * 0.13, 993 + 13 * j, r * 0.87, r * 0.67, "#e89944")
        dot(-r * 0.4, 994 + 13 * j, r * 0.38, r * 0.43, "#fff3ab")
    l([(0, 1059), (0, 1089)], "#ffd57e", 3)
    light(img, *pt(0, 1005), s * 60, "#ffab54", 0.63)
    # The silk ties go to the beam, not to open sky.
    l([(0, 617), (0, 579)], "#522638", 7)
    l([(-2, 617), (-2, 579)], GOLD, 2)
    for sign in (-1, 1):
        l([(sign * 100, 610), (sign * 78, 558), (sign * 40, 536)], "#bd5628", 3)
        l([(sign * 79, 484), (sign * 79, 408), (sign * 72, 372)], "#fd872e", 6)
        for j in range(6):
            dot(sign * 79, 450 - j * 9, 3, 3, GOLD)
    for r, w, c in [
        (107, 13, "#733029"),
        (106, 6, "#fca13b"),
        (91, 19, "#ff8b19"),
        (92, 10, "#ffe57d"),
        (89, 4, "#fffbd4"),
        (75, 5, "#d85f23"),
        (70, 3, "#ffc05c"),
        (59, 2, "#ffc262"),
    ]:
        l([(0, 482 + r), (r * 0.81, 482), (0, 482 - r), (-r * 0.81, 482), (0, 482 + r)], c, w)
    for a, b in ((0, 587), (83, 482), (-83, 482), (0, 378)):
        flower(d, *pt(a, b), 12 * s, "#782833", "#f28d30")
    for j in range(-3, 4):
        l([(j * 2, 376), (j * 3, 347 + abs(j) * 2)], "#ffb234", 1.6)
    light(img, *pt(0, 482), s * 246, "#ff9524", 0.32)
    light(img, *pt(0, 482), s * 380, "#ff4311", 0.23)


def parapet(img, x, y, s, far=False):
    d = ImageDraw.Draw(img)

    def ground(i):
        return (x + i * s, y - s * (355 - 231 * (i / 790) ** 2))

    col = (
        ["#121932", "#495674", "#96abc5", "#d7e9ee"]
        if not far
        else ["#0e152e", "#30334e", "#56617a", "#92a0b6"]
    )
    for j in range(-7, 7):
        a, b = j * 111, (j + 1) * 111
        for k, c, t in (
            (28, col[0], 14),
            (27, col[1], 7),
            (76, col[0], 18),
            (78, col[2], 10),
            (81, col[3], 3),
        ):
            line(d, [(xx, yy - k * s) for xx, yy in (ground(a), ground(b))], c, t * s)
        for k in (26, 85):
            xx, yy = ground(a + k)
            line(d, [(xx, yy - 27 * s), (xx, yy - 74 * s)], col[1], 6 * s)
        xx, yy = ground(a + 55)
        for t, c in [(9, col[0]), (5, col[1])]:
            line(
                d,
                [
                    (xx, yy - 32 * s),
                    (xx + 18 * s, yy - 51 * s),
                    (xx, yy - 71 * s),
                    (xx - 18 * s, yy - 51 * s),
                    (xx, yy - 32 * s),
                ],
                c,
                t * s,
            )
    for j in range(-7, 8):
        xx, yy = ground(j * 111)
        for r, h, b, c in (
            (14, 8, 0, 0),
            (10, 96, 5, 1),
            (6, 88, 6, 0),
            (4, 88, 6, 1),
            (13, 10, 92, 2),
            (15, 6, 101, 0),
            (13, 3, 106, 3),
        ):
            box(d, xx - s * r, yy - s * (b + h), s * r * 2, h * s, col[c])
        box(d, xx - 9 * s, yy - 93 * s, 3 * s, 91 * s, col[2])
        oval(d, xx, yy - 115 * s, 9 * s, 10 * s, col[1])
        oval(d, xx - 2 * s, yy - 119 * s, 7 * s, 5 * s, col[3])
        if not far and abs(j) in (4, 7):
            line(d, [(xx, yy - 99 * s), (xx, yy - 257 * s)], "#281c2f", 10 * s)
            line(d, [(xx - 3 * s, yy - 99 * s), (xx - 3 * s, yy - 257 * s)], "#c16936", 2 * s)
            lamp(d, xx, yy - 216 * s, 32 * s, False, True)
            roof(d, xx, yy - 246 * s, 43 * s, 23 * s, 1, 0, 0.16)
            light(img, xx, yy - 214 * s, 147 * s, "#ff9237", 0.87)


def bridge(img, x, y, s):
    d = ImageDraw.Draw(img)

    def g(i):
        return 355 - 231 * (i / 790) ** 2

    def pt(a, b):
        return x + a * s, y - b * s

    def edge(r, h):
        return [pt(r * cos(i * pi / 112), h * sin(i * pi / 112)) for i in range(113)]

    d.polygon([pt(i, g(i) + 43) for i in range(-790, 791, 10)] + edge(406, 207), INK)
    d.polygon([pt(i, g(i)) for i in range(-790, 791, 10)] + edge(417, 238), "#304463")
    for j in range(12):
        height = 29 * j
        for sign in (-1, 1):
            i = 420 * sqrt(max(0, 1 - (height / 242) ** 2))
            end = min(790, 790 * sqrt(max(0, (347 - height) / 231)))
            while i < end:
                w = min(end - i, ri(49, 99))
                if w > 3:
                    h = max(1, min(29, g(i + w) - height))
                    xx, yy = pt(sign * i if sign > 0 else -i - w, height + h)
                    blocks(d, xx, yy, s * w, s * h, 36 * s, 0.19)
                i += w

    def arc(a, r, h):
        return pt(r * cos(a), h * sin(a))

    for j in range(39):
        a = j * pi / 39
        b = a + pi / 39
        c = mix("#344057", "#a2afc3", u(0.13, 0.75))
        ps = [arc(a, 395, 219), arc(a, 471, 283), arc(b, 471, 283), arc(b, 395, 219)]
        d.polygon(ps, c, INK, width=max(1, round(2 * s)))
        line(d, ps[1:3], mix(c, ICE, 0.47), 4 * s)
        line(d, ps[:2], mix(c, ICE, 0.36), 2 * s)
        for i in range(10):
            t = u(0.09, 0.89)
            k = u(a + 0.01, b - 0.015)
            line(
                d,
                [arc(k, 401 + 61 * t, 225 + 52 * t), arc(k + 0.014, 401 + 61 * t, 225 + 52 * t)],
                mix(c, INK, 0.19),
                2 * s,
            )
    for r, h, c, k in (
        (391, 216, "#192038", 7),
        (396, 220, "#7989aa", 3),
        (477, 285, "#0f1831", 10),
        (479, 289, "#667e9a", 6),
        (481, 293, "#adbdc9", 2),
    ):
        line(d, edge(r, h), c, k * s)
    for sign in (-1, 1):
        xx, yy = pt(sign * 536, 117)
        for r, c in ((45, INK), (41, "#677894"), (35, "#233250")):
            oval(d, xx, yy, r * s, r * s, c)
        flower(d, xx, yy, s * 29, "#75879b", "#364364")
    for j, c, t in [(0, INK, 31), (6, "#5b7193", 19), (12, "#bfd1df", 10), (17, "#e0e6e9", 4)]:
        line(d, [pt(i, g(i) + j) for i in range(-790, 791, 5)], c, t * s)
    for sx in (-1, 1):
        for j in range(9):
            a = 766 + j * 16
            xx, yy = pt(sx * a if sx == 1 else -a - 39, 141 - j * 9)
            box(d, xx, yy, 39 * s, 22 * s, "#23253b")
            box(d, xx, yy, 39 * s, 4 * s, "#9cabc1")
    parapet(img, x, y - 47 * s, s, True)
