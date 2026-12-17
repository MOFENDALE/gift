"""《万家灯火》背景绘景，A 沿用 F-night 的三处构图坐标，B/C 改机位。"""

from snowbank import *

# 分别锁景深中的塔基、桥脚和船尾；横、竖用不同排布，不拉伸桥拱。
SHOTS = {
    "A": ((2424, 1218, 0.92), (1890, 1695, 1), (1715, 1933, 1.07)),
    "B": ((1888, 1158, 0.89), (1320, 1690, 1.33), (925, 1770, 0.94)),
    "C": ((2070, 1040, 0.79), (1930, 1450, 0.89), (1620, 1514, 0.59)),
    "V": ((2030, 1060, 0.78), (1910, 1600, 0.94), (1642, 1625, 0.65)),
}


def neighborhood(p, x, y, w, h, count, depth):
    # A hillside follows a lane, not a rectangular lot grid. Let trees interrupt each row.
    d = ImageDraw.Draw(p)
    base = pick(["#17243c", "#18243c", "#1a2940"])
    x0 = x - w / 2
    hill = [
        (x0 + w * j / 26, y - h * (0.22 + 0.8 * sin(pi * j / 26)) ** 1.25 + u(-0.1, 0.085) * h)
        for j in range(27)
    ]
    d.polygon(hill + [(x0 + w, y + h * 0.3), (x0, y + h * 0.3)], base)
    step = w / count
    for xx, yy in hill:
        if u(0, 1) < 0.6:
            crown(d, xx, yy, step * u(0.19, 0.5))
    sites = []
    for z in range(depth):
        a = 0
        while a < 1:
            span = u(0.71, 1.4) * step
            xx = x0 + a * w
            yy = y - h * sin(a * pi) * 0.76 + h * (z - (depth - 1) * 0.51) / depth + u(-0.24, 0.22) * step
            a += span / w
            sites.append((yy, xx, span, z))
    for yy, xx, span, z in sorted(sites):
        if u(0, 1) < 0.17:
            crown(d, xx, yy, span * u(0.3, 0.61))
            continue
        level = pick([1, 1, 2, 2, 2, 3])
        house(p, xx, yy, span, level, pick([0, 0, 0, 2, 2, 3, 4, 1]), u(-0.34, 0.34), u(0.26, 0.78))
        if u(0, 1) < 0.6:
            crown(d, xx + span * 0.47, yy, span * u(0.14, 0.36))


def stair(p, points):
    d = ImageDraw.Draw(p)
    for (x, y, w), (x1, y1, w1) in zip(points, points[1:]):
        steps = max(5, round((y1 - y) / 10))
        for j in range(steps + 1):
            t = j / steps
            a = x * (1 - t) + x1 * t
            b = y * (1 - t) + y1 * t
            v = w * (1 - t) + w1 * t
            box(d, a - v * 0.5, b, v, 13, "#201f36")
            box(d, a - v * 0.5, b, v, 3, "#647597")
            if j % 7 == 0:
                for i in (-1, 1):
                    l = a + i * v * 0.55
                    line(d, [(l, b), (l, b - 42)], "#392230", 4)
                    lamp(d, l, b - 39, 9, False)
                    light(p, l, b - 40, 68, "#ff761e", 0.67)


def highland(shot, moving):
    flares = {
        "A": [
            (2920, 372, 199, (255, 138, 83)),
            (2651, 172, 90, (255, 111, 110)),
            (1329, 262, 106, (244, 192, 129)),
        ],
        "B": [
            (1095, 340, 219, (255, 151, 84)),
            (858, 173, 93, (248, 111, 109)),
            (2600, 338, 136, (250, 178, 91)),
        ],
        "C": [
            (1550, 351, 241, (255, 159, 81)),
            (1119, 272, 76, (255, 115, 118)),
            (2516, 250, 129, (238, 162, 74)),
        ],
        "V": [(1510, 243, 201, (255, 142, 65)), (2245, 165, 93, (255, 132, 104))],
    }
    p = sky([] if moving else flares[shot])
    d = ImageDraw.Draw(p)
    rng.seed(17)
    temple(p, 693, 493, 0.96)
    house(p, 806, 511, 106, 1, 1, 0.12)
    if shot == "V":
        temple(p, 1286, 767, 0.91)
    mist(p, [(0, 579), (760, 553), (1710, 924), (2840, 686), (W, 500)], 167, 61, "#c4dae1", 0.51)
    mist(p, [(0, 708), (1630, 960), (W, 832)], 168, 166, "#7fb9cc", 0.49)
    neighborhood(p, 545, 909, 1610, 204, 20, 3)
    neighborhood(p, 1765, 1070, 1420, 124, 19, 3)
    neighborhood(p, 3270, 877, 2080, 258, 26, 4)
    mist(p, [(0, 753), (1320, 1061), (1760, 1210), (W, 709)], 168, 142, "#6699ba", 0.68)
    mist(p, [(0, 945), (1990, 1250), (W, 877)], 208, 180, "#a895aa", 0.5)
    for x, y, w, h, n, z in [
        (119, 1014, 842, 300, 7, 3),
        (935, 1165, 1193, 248, 9, 3),
        (2992, 1090, 1296, 295, 10, 4),
        (3630, 1007, 913, 280, 7, 4),
    ]:
        neighborhood(p, x, y, w, h, n, z)
    stair(p, [(544, 695, 30), (589, 804, 58), (557, 893, 67), (461, 1009, 90), (480, 1262, 123)])
    stair(p, [(2770, 729, 37), (2728, 860, 63), (2797, 948, 68), (2806, 1110, 110)])
    mist(
        p,
        [(0, 901), (1000, 1053), (1405, 1210), (2040, 1143), (2740, 950), (W, 820)],
        232,
        121,
        "#6294b6",
        0.6,
    )
    return p


def residence(p, side, y, limit, shift):
    d = ImageDraw.Draw(p)
    outer = 0 if side == 1 else W
    points = [(outer, y), (limit, y - 213), (limit, y - 462), (outer, y - 146)]
    d.polygon(points, "#192438")
    for j in range(7):
        line(d, [(outer, y - 30 * j), (limit, y - 213 - 23 * j)], pick(["#45607a", "#8197ab", "#2d364c"]), 4)
    for t, span, n, k in [(0.82, 240, 2, 0), (0.59, 284, 2, 2), (0.39, 317, 3, 1), (0.06, 499, 2, 3)]:
        xx = outer + (limit - outer) * t
        yy = y - 231 * t - 115
        house(p, xx, yy, span, n, k, side * (0.32 - 0.18 * t), 0.69)
        if t == 0.39:
            tree(d, xx + side * span * 0.48, yy, 283)
    # The embankment turns into a flight of wet steps instead of ending in a vertical wall.
    x = limit - side * 65
    for j in range(13):
        xx = x + j * side * 9
        if side < 0:
            xx -= 165
        yy = y - 344 + j * 12
        box(d, xx, yy, 165, 17, "#1b2033")
        box(d, xx, yy, 166, 3, "#859cb1")
    for t in (0.09, 0.17, 0.3, 0.52, 0.76):
        xx = outer + (limit - outer) * t
        yy = y - 213 * t
        line(d, [(xx, yy - 12), (xx, yy - 197)], "#191528", 12)
        line(d, [(xx + 3, yy - 12), (xx + 3, yy - 197)], "#7c4541", 3)
        lamp(d, xx, yy - 187, 26)
        light(p, xx, yy - 185, 149, "#ff6b19", 0.69)


def wheel(p, x, y, r):
    d = ImageDraw.Draw(p)
    for j in range(22):
        a = tau * j / 22
        xx = x + 0.87 * r * cos(a)
        yy = y + r * sin(a)
        line(d, [(x, y), (xx, yy)], "#321d2d", r * 0.038)
        line(d, [(xx, yy), (xx + r * 0.145, yy - r * 0.065)], "#ac5a41", r * 0.064)
    for s in (0.86, 0.93):
        d.ellipse(
            (x - 0.87 * r * s, y - r * s, x + 0.87 * r * s, y + r * s),
            outline="#30182a",
            width=round(r * 0.083),
        )
        d.ellipse(
            (x - 0.87 * r * s, y - r * s, x + 0.87 * r * s, y + r * s),
            outline="#bb7450",
            width=round(r * 0.017),
        )
    oval(d, x, y, r * 0.118, r * 0.118, "#8f4836")
    for q in (-0.34, 0.38):
        line(d, [(x, y), (x + r * q, y + r)], "#26172b", r * 0.09)


def make_scene(shot, moving=False, *, empty=False, backdrop=None):
    (tx, ty, ts), (bx, by, bs), (ox, oy, os) = SHOTS[shot]
    p = highland(shot, moving) if backdrop is None else backdrop
    d = ImageDraw.Draw(p)
    rng.seed(221)
    waterline = by - int(368 * bs)
    # Far bank turns in front of the terraces; one low house by the flight of steps.
    d.polygon(
        [
            (0, 1100),
            (905, 1162),
            (1485, 1190),
            (1960, 1164),
            (2440, 1087),
            (3110, 1023),
            (W, 950),
            (W, 1513),
            (0, 1482),
        ],
        "#182038",
    )
    remnants(p, tx, ty, ts)
    blocks(d, 0, waterline - 106, W, 108, 26)
    for xx in range(30, W, 137):
        yy = waterline - 121 - 29 * sin(xx * 0.005)
        if abs(xx - tx) > 375:
            if u(0, 1) < 0.23:
                tree(d, xx, yy, ri(100, 280))
            else:
                house(p, xx, yy, ri(143, 254), pick([1, 2, 2, 3]), ri(0, 4), u(-0.25, 0.25), 0.74)
    mist(p, [(0, 957), (1265, 1050), (tx, ty - 302), (3086, 945), (W, 865)], 101, 172, "#335374", 0.38)
    tower(p, tx, ty, ts)
    if ty < waterline:
        blocks(d, tx - 470 * ts, ty, 940 * ts, waterline - ty, 28)
    if shot == "A":
        stair(p, [(1850, 875, 57), (1830, 1004, 63), (1736, 1099, 84), (1741, 1210, 123), (1628, 1339, 154)])
    for xx in range(36, W, 80):
        if abs(tx - xx) < 112:
            continue
        yy = waterline - 99
        line(d, [(xx, yy + 5), (xx, yy - 79)], "#251934", 6)
        if xx % 240 == 36:
            lamp(d, xx, yy - 71, 16)
            light(p, xx, yy - 71, 82, "#f6681c", 0.65)
        elif not empty and u(0, 1) < 0.5:
            passer(d, xx, yy, 0.55, "guest", pick([-1, 1]))
    line(d, [(0, waterline - 142), (W, waterline - 142)], "#30172b", 8)
    line(d, [(0, waterline - 146), (W, waterline - 146)], "#bdd4db", 2)
    mist(p, [(0, 1365), (1388, waterline), (W, 1420)], 516, 109, "#6589c4", 0.28)
    water(p, waterline, [(0, waterline), (W, waterline)], 1.08, 544)
    # Both banks have different stand-off, stone landings and reflections.
    if shot == "C":
        bridgehead(p, bx, by, bs)
    else:
        for side, limit, y, shift in [(1, bx - bs * 706, by + 217, 0), (-1, bx + bs * 718, by + 245, 3)]:
            if limit < 120 or limit > W - 120:
                continue
            residence(p, side, y, limit, shift)
            if side == 1:
                wheel(p, limit - 255, y - 299, 116)
            boxr = (0, 0, round(limit + 100), H) if side == 1 else (round(limit - 100), 0, W, H)
            view = p.crop(boxr)
            water(
                view,
                y - 207,
                [(0, y if side == 1 else y - 207), (view.width, y - 207 if side == 1 else y)],
                1.35,
                721,
            )
            p.paste(view, boxr[:2])
    p = Image.blend(p, Image.new("RGB", p.size, "#1b2c51"), 0.09)
    bridge(p, bx, by, bs)
    if not empty:
        parade(p, bx, by, bs)
    parapet(p, bx, by, bs)
    # Reflect the arch only below its springing, leaving a window of distant water in the hole.
    x0 = max(0, int(bx - bs * 796))
    x1 = min(W, int(bx + bs * 796))
    q = p.crop((x0, 0, x1, H))
    water(q, by, [(0, by), (q.width, by)], 1.55, 108)
    m = np.arange(x1 - x0)
    yy = np.arange(by, H)[:, None]
    alpha = np.clip(np.minimum(m, x1 - x0 - m) / 127, 0, 1) * np.clip((by + 490 - yy) / 224, 0, 1)
    p.paste(q.crop((0, by, q.width, H)), (x0, by), Image.fromarray((alpha * 255).astype("uint8")))
    # Lit foreground boat stays above its own wake.
    if not moving and not empty:
        boat(p, ox, oy, os)
    return p


def garland(p, pts, lamps):
    d = ImageDraw.Draw(p)
    curve = path(pts, 100)
    line(d, curve, "#1b1425", 8)
    line(d, [(x, y - 3) for x, y in curve], "#886555", 2)
    for t, r in lamps:
        x, y = curve[t]
        lamp(d, x, y + 1.63 * r, r)
        light(p, x, y + 1.63 * r, 3.9 * r, "#ff5720", 0.61)


def vista(p, moving=False):
    d = ImageDraw.Draw(p)
    roof(d, 86, 2177, 700, 382, 0, -12, 0.72)
    roof(d, 3475, 2212, 783, 396, 0, 68, 0.77)
    plum(p, 3890, -18, 0.66, -1)
    if not moving:
        lantern_bells(p)
        kitten(p, 267, 1796, 1.09)
    return p


if __name__ == "__main__":
    import sys

    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:]:
        im = make_scene(name)
        im.save(target / (name + "-base.png"), compress_level=2)
        if name == "A":
            im = vista(im)
        glow(im).resize((1728, 972), Image.Resampling.LANCZOS).save(target / (name + "-base.jpg"), quality=96)
