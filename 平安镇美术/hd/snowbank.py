"""临水收边。桥台接岸，树下的渡口比绣楼暗一层。"""

from river import *


def kitten(p, x, y, s, lift=1):
    d = ImageDraw.Draw(p)

    def pt(a, b):
        return x + a * s, y + b * s

    def e(a, b, r, h, c):
        oval(d, *pt(a, b), r * s, h * s, c)

    def l(ps, c, w):
        line(d, [pt(*q) for q in ps], c, w * s)

    def tri(ps, c):
        d.polygon([pt(*q) for q in ps], c)

    e(0, 0, 133, 17, "#151a34")
    for r, c in [(31, "#2b1730"), (25, "#a04922"), (15, "#d67e38")]:
        line(d, path([pt(-60, -28), pt(-150, -20), pt(-144, 51), pt(-54, 37)]), c, r * s)
    e(-52, 37, 16, 14, "#f5d599")
    for xx, yy in [(-126, 0), (-133, 19), (-106, 35), (-83, 39)]:
        l([(xx, yy - 10), (xx + 3, yy + 11)], "#713026", 8)
    e(-14, -30, 88, 43, "#421c28")
    e(-13, -32, 86, 39, "#d5732c")
    e(-8, -43, 76, 29, "#f8a440")
    for xx in (-61, -36, -14, 6):
        l([(xx, -65), (xx - 5, -52), (xx + 3, -40)], "#9c4026", 9)
    for dx in (15, 44):
        e(dx, -10, 29, 15, "#ce6726")
        e(dx + 24, -5, 17, 10, "#fff1cc")
    y += (1 - lift) * 30 * s
    for dx in (39, 87):
        tri([(dx - 13, -75), (dx - 18, -122), (dx + 22, -95)], "#472034")
        tri([(dx - 10, -72), (dx - 14, -115), (dx + 20, -93)], "#e48339")
        tri([(dx - 8, -82), (dx - 9, -106), (dx + 9, -94)], "#ee9781")
    e(66, -65, 47, 42, "#461e30")
    e(67, -67, 44, 38, "#ffad4c")
    e(78, -51, 35, 22, "#fff0c4")
    e(105, -51, 12, 9, "#fff0c4")
    for a in (73, 101):
        e(a, -69, 7, 1 + 9 * lift, "#182039")
        if lift > 0.4:
            e(a + 2, -69 - 5 * lift, 2, 3, "#fbffe7")
    for a in (54, 66, 79):
        l([(a, -101), (a + 4, -87)], "#af4224", 5)
    e(93, -57, 5, 3, "#9a4639")
    for j in range(3):
        l([(70, -52 + j * 2), (34, -59 + 9 * j)], "#fff0ca", 1.5)
        l([(106, -52 + j * 2), (136, -59 + 8 * j)], "#fff0ca", 1.5)


def bridgehead(p, bx, by, bs):
    d = ImageDraw.Draw(p)
    for sign in (-1, 1):
        x = bx + sign * bs * 772
        w = abs(bx - x)
        if sign == -1:
            xx = 0
            ww = max(0, x + 3 * bs)
        else:
            xx = x - 3 * bs
            ww = max(0, W - xx)
        if ww <= 1:
            continue
        blocks(d, xx, by - 88 * bs, ww, 90 * bs, 26 * bs, 0.16)
        box(d, xx, by - 97 * bs, ww, 12 * bs, "#909fb5")
        box(d, xx, by - 93 * bs, ww, 6 * bs, "#465474")
        for k in range(3):
            a = x + sign * bs * (130 + 97 * k)
            line(d, [(a, by - 93 * bs), (a, by - 221 * bs)], "#2a1c32", 6 * bs)
            lamp(d, a, by - 198 * bs, 18 * bs)
            light(p, a, by - 198 * bs, 93 * bs, "#ff7626", 0.57)
        house(p, x + sign * bs * 442, by - bs * 95, 380 * bs, 2, 4 if sign == 1 else 1, -sign * 0.21, 0.53)


def remnants(p, tx, ty, ts):
    # Stair landings and tree crowns cover changes in grade. Leave the centre of the lamp clear.
    d = ImageDraw.Draw(p)
    for i in range(45):
        xx = ri(0, W)
        yy = round(1110 - 184 * abs(xx - 1620) / 2130 + u(-29, 18))
        if abs(xx - tx) > 156 * ts:
            crown(d, xx, yy, u(43, 138))
    for xx, yy in [(5, 865), (935, 975), (3061, 943), (3285, 958), (3665, 951)]:
        if abs(xx - tx) > 405 * ts:
            tree(d, xx, yy, u(120, 198))
    for j in range(37):
        xx = ri(0, W)
        yy = ri(731, 986)
        if abs(xx - tx) < 210:
            continue
        for k in range(ri(3, 7)):
            a = xx + ri(-42, 42)
            b = yy + ri(-12, 12)
            oval(d, a, b, 2, 4, "#ffa863")
            light(p, a, b, ri(9, 29), "#ff7520", 0.47)


def lantern_bells(p, wind=0, scale=1):
    # Small crests and reeded ribs on the near lanterns contrast with plain household lamps.
    d = ImageDraw.Draw(p)
    for x, y, r in [(84, 254, 104), (342, 172, 82), (572, 105, 56)]:
        x, y, r = x * scale, y * scale, r * scale
        anchor = x
        x += wind * r
        line(d, [(anchor, 0), (x, y - r)], "#301626", r * 0.081)
        lamp(d, x, y, r)
        for j in range(5):
            h = (0.48 - 0.22 * j) * r
            w = 0.341 * r
            l = path(
                [
                    (x - w, y + h),
                    (x - w * 0.1, y + h - w * 0.21),
                    (x + w * 0.1, y + h + w * 0.21),
                    (x + w, y + h),
                ]
            )
            line(d, l, "#ffa23e", 1)
        flower(d, x, y, r * 0.28, "#ed6929", "#ffb345")
        light(p, x, y, r * 3.1, "#ff4618", 0.41)
