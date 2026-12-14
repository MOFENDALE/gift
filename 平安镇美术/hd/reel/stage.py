"""Two locked camera layouts for the river, shop and doorway. No enlargement of the poster or actors."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lanterns import *


def ease(f, a, b):
    t = min(1, max(0, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def prepare(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for key in ("A", "V", "C"):
        p = make_scene(key, moving=True)
        rng.seed(782)
        if key == "A":
            vista(p, moving=True)
        if key == "C":
            granite(p, 1566, 1566, 505)
            promenade(p)
        p = glow(p, 0.64)
        p.save(folder / f"{key}.png", compress_level=1)
        print("clean plate", key, flush=True)


def street(base, tall):
    if tall:
        im = Image.new("RGB", (1208, 2088))
        im.paste(base.crop((764, 562, 1972, 2150)))
        granite(im, 1075, 863, 186)
        d = ImageDraw.Draw(im)
        for x in range(850, 1300, 140):
            y = round(1075 - 212 * x / 1208)
            box(d, x, y - 85, 21, 92, "#27223a")
            box(d, x - 3, y - 86, 27, 6, "#c8dde8")
        line(d, [(853, 873), (1208, 811)], "#3c3042", 20)
        line(d, [(853, 863), (1208, 801)], "#a1bfd3", 4)
    else:
        im = base.crop((0, 998, 2260, 2258))
        im.paste(base.crop((0, 998, 2036, 2160)), (224, 0))
        granite(im, 596, 552, 199)
    im = Image.blend(im.filter(ImageFilter.GaussianBlur(1.4)), Image.new("RGB", im.size, "#152442"), 0.19)
    shop = Image.open(ROOT / "shops/left.png").convert("RGBA")
    # Preserve the street beneath the moving counter. Its alpha is applied exactly once.
    shop.paste((0, 0, 0, 0), (0, 1000, 816, 2020))
    im.paste(shop, (0, -800 if tall else -900), shop)
    return im


def plate(source, frames, f, tall):
    patch = frames("shops", f, (816, 1020))
    im = source.copy()
    im.paste(patch, (0, 200 if tall else 100), patch)
    person = frames("pair", f, (1617, 1897))
    k = ease(f, 8, 113)
    if tall:
        actor(im, "family", 749, 1937, 787, source=person, shadow=0.37)
        x, y = 13 + 83 * k, 46 + 72 * k
        return im.resize((1080, 1920), Image.Resampling.LANCZOS, (x, y, x + 1107, y + 1968))
    actor(im, "family", 1480, 1138, 867, source=person, shadow=0.37)
    x, y = 4 + 125 * k, 85 + 38 * k
    return im.resize((1920, 1080), Image.Resampling.LANCZOS, (x, y, x + 2016, y + 1134))


def burst(im, f, x, y, r):
    if not 0 <= f < 36:
        return 0
    t = f / 36
    a = (1 - t * t) ** 2
    light(im, x, y, 1.8 * r, "#ff9e6b", a * 0.34)
    q = Random(119)
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(153):
        theta = 2.39996 * i
        length = r * q.uniform(0.33, 1)
        gold = mix("#ff5335", "#fffdd3", q.random())
        spread = (1 - (1 - t) ** 3.4) * length

        def trail(s):
            return x + cos(theta) * s * spread, y + sin(theta) * s * spread * 0.94 + r * 0.36 * t * t * s

        line(d, [trail(0.25), trail(1)], (*gold, round(41 * a)), 2)
        for z in range(5):
            k = 1 - q.random() * 0.61
            line(d, [trail(k - 0.022), trail(k)], (*gold, round(211 * k * a)), q.choice((1, 2, 4)))
        oval(d, *trail(1), 2, 2, (*mix(gold, "#fff4ce", 0.6), round(255 * a)))
    light(im, x, y, 0.4 * r, "#ffe1a2", 1.7 * (1 - t) ** 5)
    return a


def open_sky(p):
    # The first move starts above the eaves. Paint extra sky instead of stretching the picture.
    sky = grad((W, 390), [(0, "#040922"), (389, "#090f31")])
    d = ImageDraw.Draw(sky, "RGBA")
    q = Random(124)
    for i in range(534):
        oval(d, q.randrange(W), q.randrange(390), 1, 1, (200, 226, 248, q.randrange(30, 127)))
    canvas = Image.new("RGB", (W, H + 390))
    canvas.paste(sky)
    canvas.paste(p, (0, 390))
    return canvas


def river(source, f, tall):
    p = source.copy()
    t = ease(f, -18, 136)
    y0 = 390 + (1604 if tall else 1700)
    # Shear the exposed water, not the piers or the quay. Opposite strokes shear out of phase.
    l, r = (1200, 2600) if tall else (870, 2840)
    band = source.crop((l, y0, r, H + 390))
    mesh = []
    for row in range(0, band.height, 4):
        z = min(row + 4, band.height)
        dx = min(1, row / 60) * (3.6 * sin(row * 0.091 - f * 0.115) + 1.5 * sin(row * 0.43 + f * 0.24))
        mesh.append(
            ((7, row, r - l - 7, z), (7 + dx, row, 7 + dx, z, r - l - 7 + dx, z, r - l - 7 + dx, row))
        )
    p.paste(
        band.transform(band.size, Image.Transform.MESH, mesh, Image.Resampling.BILINEAR).crop(
            (7, 0, r - l - 7, band.height)
        ),
        (l + 7, y0),
    )
    rng.seed(391)
    phase = (f - 27) * tau / 40
    x = (1552 if tall else 1390) + 4.25 * f - 4 * sin(phase)
    y = 390 + (1785 if tall else 1899) + f * 0.24 + 2.7 * sin(phase + 0.4)
    boat(p, x, y, 0.91 if tall else 1.10, cos(phase), max(0, -sin(phase)))
    a = burst(p, f - 86, 1640 if tall else 1423, 390 + 348, 149 if tall else 184)
    if a:
        light(p, 1510, 390 + 1970, 289, "#ef7a40", 0.24 * a, 145)
        light(p, 1640, 1360, 795, "#e48d60", 0.08 * a)
    if tall:
        x, y = 1153 + 75 * t, 1 + 536 * t
        return p.resize((1080, 1920), Image.Resampling.LANCZOS, (x, y, x + 1107, y + 1968))
    kitten(p, 267, 1796 + 390, 1.09, ease(f, 57, 82))
    x, y = 4 + 53 * t, 41 + 496 * t
    return p.resize((1920, 1080), Image.Resampling.LANCZOS, (x, y, x + 3552, y + 1998))


def flakes(p, f, count):
    w, h = p.size
    d = ImageDraw.Draw(p, "RGBA")
    q = Random(2321)
    for i in range(count):
        size = q.choices((1, 2, 3, 5), (59, 28, 10, 3))[0]
        v = (1.05 + size * 0.66) * q.uniform(0.74, 1.24)
        x = (q.randrange(w + 16) - v * f * 0.29 + size * 3 * sin(f * 0.031 + i)) % (w + 16) - 8
        y = (q.randrange(h + 16) + f * v) % (h + 16) - 8
        line(d, [(x, y), (x - 0.33 * size, y + v)], (220, 239, 255, q.randrange(58, 177)), size)


def kick(p, f, projected):
    # Basis: near edge of F238 pad and two 10 cm axes through the shot camera.
    x, y, ax, ay, bx, by = projected
    if y > p.height + 50 or x < -155:
        return
    d = ImageDraw.Draw(p, "RGBA")
    q = Random(784)
    press = ease(f, 333, 338)
    for i in range(189):
        a = q.uniform(-1.3, 1.15)
        b = q.uniform(-0.12, 1.15) + 0.25 * sin(a * 6)
        r = q.uniform(1.2, 5.4)
        if i < 104:
            a *= 0.84
            b = b * 0.63 - 0.22
        elif i >= 124:
            a *= 2.3
            b += 0.5 + q.random() * 0.94
            r *= 0.64
        px = x + a * (ax - x) + b * (bx - x)
        py = y + a * (ay - y) + b * (by - y)
        strength = q.randrange(48, 131) * (1 - 0.52 * press if a < 0.42 and b < 0.36 else 1)
        oval(d, px, py, r, r * 0.47, (213, 219, 229, int(strength)))
    for i in range(29):
        q = Random(301 + i)
        t = (f - 334 - q.uniform(0, 2)) / q.uniform(9, 16)
        if 0 < t < 1:
            vx = q.uniform(-141, -48) if i % 3 else q.uniform(66, 125)
            vy = q.uniform(16, 48)
            size = q.uniform(0.9, 2.3)
            oval(
                d,
                x + vx * (0.35 + t),
                y + q.uniform(-3, 10) - 4 * vy * t * (1 - t),
                size,
                size * 0.73,
                (233, 245, 255, int(173 * (1 - t))),
            )


def doorway(tall):
    w, h = (1080, 1920) if tall else (1920, 1080)
    rng.seed(367)
    p = grad((w, h), [(0, "#37172b"), (393, "#85402c"), (h, "#251629")])
    d = ImageDraw.Draw(p)
    x, y, ch = (-1, 407, 1093) if tall else (250, -19, 1260)
    post = x + round(212 * ch / 1824)
    for i in range(10):
        a = i * 224 - 30
        pane(d, a, 236 if tall else 184, 196, 837 if tall else 634, True, 2 if i % 2 else 1)
        box(d, a - 12, 0, 22, h, "#3c1d2c")
        box(d, a - 1, 0, 7, h, "#b15233")
    for yy in (118, 186, 1082, 1115, 1260):
        box(d, 0, yy, w, 32, "#361a2b")
        box(d, 0, yy + 2, w, 6, "#ac512a")
    for a in range(-80, w + 142, 71):
        line(d, [(a, 0), (a + 62, 118)], "#572637", 32)
        line(d, [(a - 15, 0), (a + 47, 118)], "#b46735", 6)
    p = Image.blend(p, Image.new("RGB", p.size, "#32142a"), 0.39)
    light(p, post + 254, 418, 660, "#ffc885", 0.48)
    d = ImageDraw.Draw(p)
    lx, ly, r = (793, 266, 124) if tall else (1640, 202, 121)
    line(d, [(lx, 0), (lx, ly)], "#2f0e22", 9)
    lamp(d, lx, ly, r, True, True)
    light(p, lx, ly, 462, "#ff962b", 0.79)
    # The grip stays on the lit arris. Wood grain lives on the post, not over the hand.
    p = p.filter(ImageFilter.GaussianBlur(8))
    d = ImageDraw.Draw(p)
    box(d, 0, 0, post, h, "#231529")
    for offset, c in [
        (205, "#441b2d"),
        (174, "#7c2b28"),
        (96, "#943c2b"),
        (57, "#b0532a"),
        (22, "#562034"),
        (9, "#ec8742"),
    ]:
        box(d, post - offset, 0, offset, h, c)
    for _ in range(530):
        a, b = ri(post - 202, post - 9), ri(-40, h)
        line(
            ImageDraw.Draw(p, "RGBA"),
            [(a, b), (a + ri(-1, 2), b + ri(7, 175))],
            (47, 10, 19, ri(10, 49)),
            ri(1, 5),
        )
    if not tall:
        plum(p, -44, -20, 0.35)
    light(p, post + 91, 577, 610, "#ff6b22", 0.22)
    if tall:
        # A table full of tangerines masks the half-length cut just below the apron knot.
        overlay = layer((w, h))
        d = ImageDraw.Draw(overlay)
        for yy, c in [
            (1480, "#4d1e2a"),
            (1487, "#efb064"),
            (1498, "#9f4631"),
            (1538, "#8b352a"),
            (1750, "#421826"),
            (1765, "#af5333"),
            (1780, "#512032"),
        ]:
            box(d, 0, yy, w, h - yy, c)
        for i in range(367):
            a, b = ri(-100, 1080), ri(1508, 1748)
            line(
                d,
                [(a, b), (a + ri(10, 260), b + ri(-2, 2))],
                pick(["#a64f30", "#7a342c", "#71302b"]),
                ri(1, 3),
            )
        oval(d, 576, 1705, 563, 46, "#4c1b27")
        oval(d, 544, 1612, 481, 108, "#371423")
        oval(d, 540, 1591, 484, 97, "#ec9950")
        oval(d, 540, 1586, 458, 85, "#732d27")
        for j, (a, b, r) in enumerate(
            [
                (654, 1490, 114),
                (480, 1499, 104),
                (570, 1399, 105),
                (801, 1536, 94),
                (290, 1556, 117),
                (572, 1546, 113),
                (410, 1579, 88),
                (710, 1580, 92),
            ]
        ):
            for k, c in [
                (1, "#7c2a24"),
                (0.96, "#ca3f17"),
                (0.86, "#e95618"),
                (0.71, "#f6801b"),
                (0.52, "#ff9e29"),
            ]:
                oval(d, a + r * (k - 1) * 0.42, b + r * (k - 1) * 0.57, r * k, r * k * 0.89, c)
            for i in range(144):
                ang = u(0, tau)
                rad = u(0, 0.86) * r
                oval(
                    d,
                    a + cos(ang) * rad,
                    b + 0.85 * sin(ang) * rad,
                    u(1, 3),
                    1.4,
                    pick(["#e78225", "#ed6019", "#ffb63c"]),
                )
            line(d, [(a - 19, b - 0.74 * r), (a - 31, b - 0.98 * r)], "#6a3622", 7)
            for sign in (1, -1):
                if j % 3 == 2 and sign == 1:
                    continue
                leaf = path(
                    [
                        (a - 25, b - 0.94 * r),
                        (a - 20 + sign * 45, b - 1.37 * r),
                        (a + sign * 74, b - 1.35 * r),
                        (a + sign * 87, b - 1.19 * r),
                    ]
                )
                d.polygon(leaf + [(a + sign * 45, b - 0.92 * r)], "#245345")
                line(d, leaf, "#99ae54", 3)
        for i in range(7):
            d.arc(
                (61, 1489 + 9 * i, 1023, 1697 + 9 * i), 0, 180, ["#ffe080", "#d58038", "#70362a"][i % 3], 10
            )
        table = overlay.crop((0, 1200, w, h)).filter(ImageFilter.GaussianBlur(3))
    return p, (x, y, ch), table if tall else None


def welcome(pose, source, f):
    p, (x, y, h), table = pose
    a = source.resize((round(1800 * h / 1824), h), Image.Resampling.LANCZOS)
    im = p.copy()
    im.paste(a, (x, y), a)
    if table:
        im.paste(table, (0, 1200), table)
    light(im, x + h * 0.52, y + h * 0.26, round(h * 0.42), "#ffa246", 0.11 + 0.02 * sin(f * 0.22))
    return im


def outside(p, tall):
    rng.seed(219)
    w, h = (1080, 1920) if tall else (1920, 1080)
    im = p.crop((1390, 0, 2470, 1920) if tall else (886, 199, 2806, 1279))
    im = Image.blend(im, Image.new("RGB", im.size, "#071630"), 0.23)
    d = ImageDraw.Draw(im)
    horizon = 1420 if tall else 753
    for x in range(-130, w + 226, 237):
        line(d, [(x, horizon), (x, horizon - 249)], "#171830", 43)
        box(d, x - 33, horizon - 273, 66, 42, "#331c2a")
        oval(d, x - 1, horizon - 273, 35, 8, "#accee4")
        lamp(d, x, horizon - 211, 37)
        light(im, x, horizon - 211, 145, "#ff7224", 0.55)
    for y in (horizon - 149, horizon - 30):
        box(d, 0, y, w, 36, "#261b2b")
        box(d, 0, y, w, 7, "#799aba")
    im = im.filter(ImageFilter.GaussianBlur(6.5))
    granite(im, horizon, horizon + 24, 790)
    light(im, 206, horizon + 238, 736, "#fd863d", 0.54, 278)
    return im


def reply(source, icon, f, tall):
    im = source.copy()
    a = burst(im, f - 509, 865 if tall else 1210, 177 if tall else 128, 157 if tall else 137)
    x, y, h = (533, 1746, 887) if tall else (1050, 1005, 918)
    warm = ease(f, 468, 501)
    # The paw, muzzle, mirror and eye catch different fractions of the two sources.
    light(icon, 815, 1482, 530, "#ffaa4c", 0.30 * warm)
    light(icon, 182, 719, 810, "#ff8e39", 0.19 * warm)
    light(icon, 572, 574, 132, "#ffc376", 0.26 * warm)
    if a:
        light(im, im.width * 0.77, y - 68, 595, "#ffb889", 0.20 * a, 142)
        for u0, v0, rad, power in [
            (878, 287, 410, 0.33),
            (413, 408, 205, 0.37),
            (600, 530, 115, 0.73),
            (1430, 485, 271, 0.23),
        ]:
            light(icon, u0, v0, rad, "#ffbb83", a * power)
    actor(im, "lion", x, y, h, source=icon, shadow=0.34)
    return im


if __name__ == "__main__":
    prepare(Path(sys.argv[1]) / "clean")
