"""沿岸生活和同一座桥的物候色稿。用固定机位、相同窗洞，单独画季相和小摊。"""

from town import (
    W,
    H,
    OUT,
    ROOT,
    Image,
    np,
    Random,
    sin,
    cos,
    blend,
    pl,
    ln,
    dot,
    ell,
    box,
    glow,
    lightpass,
    rgb,
    air,
    temple,
    home,
    tower,
    tree,
    leaves,
    lamp,
    festoon,
    bridge,
    eave,
    boat,
    reflected,
    shinewater,
    person,
    wheel,
    steps,
    burst,
    sprinkle,
    peakworld,
    finish,
)
import town as p
import json
from neighbors import neighbor, audience, theater


def wallside(x, y, w, h, upper=True, openbay=False, side=1):
    def X(q):
        return x + q * w * side

    def Y(q):
        return y - h * q

    def rect(a, b, z, d, c):
        box(min(X(a), X(a + z)), Y(b + d), z * w, d * h, c)

    dark = '25192d' if p.night else '492937'
    beam = '673137' if p.night else '8e462b'
    rail = 'ad5440' if p.night else 'a55332'
    brass = 'ffc466' if p.night else 'd6a05a'
    bay = blend(p.wall, p.ink, 0.29)
    rect(0, 0, 1, 1, bay)
    for n in range(200):
        a = p.r.uniform(0.005, 0.93)
        b = p.r.uniform(0.04, 0.98)
        rect(a, b, p.r.random() * 0.052, p.r.random() * 0.014, blend(bay, p.wall, p.r.uniform(0.03, 0.74)))
    for i in range(5):
        rect(0, i * 0.021, 1, 0.021, p.roof)
        for j in range(9):
            rect(
                (j + i % 2 * 0.49) * 0.103,
                i * 0.021 + 0.002,
                0.098,
                0.015,
                blend(p.roof, p.cap, p.r.random() * 0.50),
            )
    for a in [0.01, 0.34, 0.665, 0.981]:
        rect(a - 0.016, 0.045, 0.037, 0.897, dark)
        rect(a - 0.007, 0.046, 0.021, 0.89, beam)
        rect(a + 0.007, 0.048, 0.009, 0.846, rail)
        rect(a - 0.018, 0.011, 0.046, 0.058, p.roof)
        rect(a - 0.021, 0.066, 0.05, 0.014, p.cap)
        rect(a - 0.055, 0.823, 0.116, 0.053, brass)
        rect(a - 0.061, 0.831, 0.125, 0.036, rail)
    for j in range(3):
        a = 0.046 + j * 0.322
        rect(a, 0.147, 0.263, 0.625, dark)
        if j == 1 and openbay:
            continue
        col = blend(p.paper, p.lit, p.r.uniform(0.16, 0.60)) if (p.night or p.phaseof == 'dusk') else '608189'
        for i in range(6):
            px = a + 0.011 + i * 0.041
            rect(px, 0.29, 0.032, 0.437, beam)
            rect(px, 0.306, 0.03, 0.412, col)
            rect(px, 0.559, 0.03, 0.15, blend(col, beam, 0.41))
            for z in [0.356, 0.371, 0.573, 0.638, 0.693]:
                rect(px, z, 0.036, 0.01, dark)
            rect(px + 0.013, 0.57, 0.007, 0.15, dark)
            rect(px, 0.18, 0.027, 0.08, beam)
        rect(a - 0.011, 0.255, 0.288, 0.031, beam)
        rect(a - 0.026, 0.273, 0.317, 0.013, rail)
        rect(a, 0.72, 0.272, 0.023, rail)
        if upper:
            for b in [0.12, 0.282]:
                rect(a - 0.012, b, 0.289, 0.014, brass)
            for k in range(7):
                rect(a + k * 0.04, 0.135, 0.014, 0.16, rail)
        if p.night:
            glow(X(a + 0.124), Y(0.462), w * 0.35, 'ff6c27', 0.245)
    for y1, col in [(0.80, beam), (0.813, brass), (0.89, beam), (0.922, dark), (0.95, beam), (0.972, rail)]:
        rect(-0.04, y1, 1.08, 0.021, col)
    for j in range(17):
        a = 0.053 * j + 0.067
        rect(a, 0.895, 0.034, 0.048, dark)
        rect(a + 0.007, 0.899, 0.019, 0.029, rail)
    for a in (0.025, 0.98) if upper else (0.05, 0.65):
        ln([(X(a), Y(0.924)), (X(a), Y(0.772))], beam, 2)
        lamp(X(a), Y(0.709), w * 0.054)
    for j in range(3):
        rect(-0.034, -0.023 - j * 0.026, 1.067, 0.024, p.cap if j % 2 == 0 else p.roof)
    if not upper and not openbay:
        for ax in [0.33, 0.66]:
            rect(ax - 0.02, 0.16, 0.049, 0.578, 'a42424')
            rect(ax - 0.016, 0.166, 0.009, 0.57, 'da4b2b')
            for j in range(6):
                z = Y(0.22 + 0.082 * j)
                cx = X(ax)
                ln([(cx - 3, z), (cx, z - 3), (cx + 3, z - 1), (cx, z + 3), (cx - 3, z)], brass)
    eave(x + w * side * 0.5, Y(1), w * 1.18, h * 0.51, 0.085, False)
    for j in range(13):
        a = X((j - 1) / 10)
        box(a, Y(1) + 2, 7, 7, dark)
        box(a + 1, Y(1) + 4, 5, 3, rail)


def arch_house(x, y, w):
    a = w * 0.50
    ink = p.ink
    for i in (-1, 1):
        px = x + i * w * 0.358
        wallside(px - w * 0.112, y, w * 0.226, w * 0.32, False)
        ln([(x + i * 0.47 * w, y), (x + i * 0.47 * w, y - 0.49 * w)], ink, w * 0.013)
    wallside(x - a * 0.51, y, w * 0.51, w * 0.36, False, True)
    for side in [-1, 1]:
        px = x + side * 0.46 * w
        pl(
            [
                (px, y - w * 0.13),
                (px + side * w * 0.09, y - w * 0.18),
                (px + side * w * 0.09, y - 0.51 * w),
                (px + side * w * 0.05, y - w * 0.65),
                (px + side * w * 0.02, y - w * 0.61),
                (px, y - 0.53 * w),
            ],
            p.wall,
        )
        ln(
            [
                (px, y - 0.51 * w),
                (px + side * w * 0.03, y - w * 0.60),
                (px + side * w * 0.061, y - 0.62 * w),
                (px + side * w * 0.085, y - 0.54 * w),
            ],
            p.cap,
            w * 0.025,
        )
        ln(
            [
                (px, y - 0.51 * w),
                (px + side * w * 0.03, y - w * 0.60),
                (px + side * w * 0.061, y - 0.62 * w),
                (px + side * w * 0.085, y - 0.54 * w),
            ],
            ink,
            w * 0.013,
        )
    eave(x, y - w * 0.37, w * 1.04, 0.22 * w, 0.115, True)
    for side in [-1, 1]:
        pts = [
            (x, y - w * 0.60),
            (x + side * w * 0.22, y - w * 0.60),
            (x + side * w * 0.39, y - w * 0.66),
            (x + side * w * 0.35, y - w * 0.60),
        ]
        ln(pts, '23383f', 7)
        ln(pts, '60b7a6', 4)
        ln([(xx, yy - 2) for xx, yy in pts], 'fcc663', 1)
    for k in (-1, 0, 1):
        ell(x + k * 12, y - 0.622 * w, 4, 4, 'e24523')
    box(x - w * 0.091, y - w * 0.38, w * 0.182, w * 0.064, 'e4a452')
    box(x - w * 0.091 + 2, y - w * 0.38 + 2, w * 0.182 - 4, w * 0.064 - 4, '303132')
    # 嵌菱镜与双金眼的会馆纹章。
    for a in [-1, 1]:
        lamp(x + w * 0.22 * a, y - w * 0.278, w * 0.036)
        ell(x + 18 * a, y - w * 0.347, 5, 5, 'bd3525')
        ell(x + 18 * a, y - w * 0.347, 3, 3, 'ffd272')
    z = y - w * 0.347
    ln([(x - 6, z), (x, z - 8), (x + 6, z), (x, z + 8), (x - 6, z)], 'f8aa47', 2)


def trunk(x, y, scale, blossom=None):
    # 老枝上长短枝簇，不给每个枝头同样多的花。
    r = Random(113)
    bark = '2a1e35' if p.night else '45333b'
    sun = '854347' if p.night else '8c5946'

    def twig(x, y, l, a, n):
        t = x + cos(a) * l
        u = y + sin(a) * l
        if n >= 0:
            ln([(x, y), (t, u)], bark, max(1, n**1.72 * scale))
            if n >= 2:
                ln([(x, y - 1), (t, u - 2)], sun, max(1, n**1.28 * 0.31 * scale))
            if n > 1 and p.snow:
                ln(
                    [(x, y - n**1.72 * scale * 0.56), (t, u - n**1.72 * scale * 0.56)],
                    '9abfdb',
                    n**1.5 * scale * 0.36,
                )
        if n <= 1:
            if blossom:
                for j in range(r.randrange(3, 13)):
                    a0 = t + r.uniform(-13, 13) * scale
                    b0 = u + r.uniform(-8, 8) * scale
                    rad = r.choice([1, 2, 3, 4]) * scale
                    ell(a0, b0, rad * 1.41, rad, blend(blossom, bark, 0.46))
                    ell(a0 + 0.52, b0 - 0.5, rad, rad * 0.78, blossom)
                    if j % 2 == 0:
                        box(a0, b0 - 1, 2, 2, blend(blossom, 'fff5c5', 0.63))
            elif n == 0:
                leaves(t, u, 10 * scale, r.uniform(5, 14) * scale, p.foliage, 0.89)
        if n > 0:
            twig(t, u, l * r.uniform(0.54, 0.88), a + r.uniform(-0.44, 0.41), n - 1)
            twig(t, u, l * r.uniform(0.47, 0.74), a + r.choice([-1, 1]) * r.uniform(0.54, 1.19), n - 1)

    for angle in (-2.12, -1.53, -1.24, -0.88, -0.43):
        twig(x, y, scale * r.uniform(56, 87), angle, 5)


def stone(y, cold=False):
    # 沿单一消失点排石板，让灯照到的面泛光，不在低频地面铺一张高频纹理。
    flag = blend(p.roof, p.cap, 0.28 if p.night else 0.72)
    box(0, y, W, H - y, flag)
    i = 0
    r = Random(6)
    while y < H:
        h = 5 + i * 2
        w = 39 + i * 8
        x = -(i % 2) * 0.42 * w
        while x < W:
            z = w * r.uniform(0.7, 1.3)
            sl = (x - 396) * h / 370
            c = blend(flag, p.ink, r.uniform(0.05, 0.31))
            pl([(x, y + 1), (x + z - 2, y + 1), (x + z + sl - 2, y + h), (x + sl, y + h)], c)
            ln([(x + sl, y + h), (x + sl + z - 3, y + h)], blend(c, p.cap, 0.44))
            for j in range(4):
                box(
                    x + r.uniform(0, z) + sl * 0.6,
                    y + r.randint(2, h),
                    r.uniform(3, 17),
                    1,
                    blend(c, p.cap, 0.24),
                )
            x += z
        y += h
        i += 1
    if cold:
        for j in range(160):
            y = r.randrange(323, 450)
            x = r.choice([r.uniform(-20, 222), r.uniform(594, 820)])
            ell(x, y, r.uniform(4, 59), r.uniform(1, 6), blend('accde5', flag, r.uniform(0.13, 0.75)))


def fruit(x, y, scale=1, boxcolor='a34f2e', color='fa8d21'):
    s = scale
    for a, b, c in [(0, 25, p.ink), (1, 21, boxcolor), (4, 15, '48222f')]:
        box(x - 19 * s, y - s * b, 39 * s, 3 * s, c)
    pl([(x - 17 * s, y - 14 * s), (x + 17 * s, y - 14 * s), (x + 15 * s, y), (x - 15 * s, y)], boxcolor)
    for i in range(-4, 5):
        box(x + i * 3.5 * s, y - 12 * s, 1, s * 11, 'ec9143')
    for i in range(11):
        a = x + (i % 4) * 8 * s - 13 * s
        b = y - s * (16 + (i // 4) * 5)
        ell(a, b, 4 * s, 4 * s, '963821')
        ell(a, b - 1, 3 * s, 3 * s, color)
        box(a - 1, b - 2, 2, 1, 'ffeb82')
    for i in [-1, 1]:
        ln([(x + i * s, y - 25 * s), (x + 8 * s * i, y - 31 * s), (x + i * 4 * s, y - 25 * s)], '5a8041', 3)


def dumpling(x, y, s):
    neighbor(x + 3, y - 11 * s, s * 61, 'cook', 'd87034')
    for a in [-1, 1]:
        box(x + s * 42 * a, y - 81 * s, 4 * s, 82 * s, '57313a')
        box(x + 42 * s * a, y - 81 * s, s, 82 * s, 'fab66b')
    box(x - 46 * s, y - 35 * s, 96 * s, 33 * s, '733535')
    box(x - 51 * s, y - 38 * s, 105 * s, 5 * s, 'd58548')
    box(x - 49 * s, y - 34 * s, 100 * s, 3 * s, '361e30')
    for i in range(10):
        box(x + (i * 9 - 42) * s, y - 26 * s, 6 * s, 22 * s, 'ae4927')
    for i in [-1, 0, 1]:
        a = x + i * 24 * s
        ell(a, y - 41 * s, 11 * s, 5 * s, 'd98949')
        ell(a, y - 45 * s, 10 * s, 4 * s, '823827')
        for j in range(4):
            ell(a + (j - 1.5) * 4 * s, y - 46 * s, 3 * s, 3 * s, 'ffdd9d')
    for j in range(9):
        a = x + (j - 4.5) * 12 * s
        c = 'd02e23' if j % 2 == 1 else 'fba548'
        pl([(a, y - s * 78), (a + 12 * s, y - s * 78), (a + 12 * s, y - s * 88), (a + 4 * s, y - s * 88)], c)
        ell(a + 6 * s, y - s * 78, 6 * s, 5 * s, c)
    for a in (-1, 1):
        lamp(x + 46 * s * a, y - 64 * s, 7 * s)
    for j in range(15):
        z = j / 15
        box(x - 27 * s + sin(z * 7) * 4 * s, y - (51 + 19 * z) * s, 10 * s * (1 - z) + 2, 1, 'edc5a1')


def sticks(x, y):
    ln([(x, y), (x + 4, y - 71)], '683631', 4)
    for i in range(-4, 5):
        ln([(x + 3, y - 57), (x + 3 + i * 6, y - 93 + abs(i) * 4)], 'e19f55', 2)
        for j in range(5):
            a = x + 3 + i * 6 - i * j * 0.41
            z = y - 101 + j * 6 + abs(i) * 4
            ell(a, z, 3, 3, '8a1928')
            ell(a + 0.5, z - 1, 2.6, 2.6, 'eb3624')
            box(a, z - 2, 1, 1, 'feeca1')
    fruit(x, y, 1.3)


def drum(x, y, s):
    for k in (-1, 1):
        ln([(x + k * s * 0.52, y), (x - k * s * 0.46, y - s * 0.72)], p.ink, s * 0.12)
    ell(x, y - s * 0.65, s * 0.66, s * 0.55, '73182e')
    ell(x, y - s * 0.72, s * 0.59, s * 0.50, 'c32c23')
    ell(x, y - s * 0.99, s * 0.59, s * 0.22, 'f79b55')
    ell(x, y - s * 1.03, s * 0.55, s * 0.19, 'ffe7a9')
    for j in range(-4, 5):
        ell(x + s * j * 0.129, y - s * (0.78 + 0.006 * j * j), 1.7, 1.7, 'fdd681')
    ln([(x - s * 0.47, y - s * 1.07), (x + s * 0.39, y - s * 1.0)], p.wood, 3)


def cat(x, y):
    ln([(x - 5, y), (x - 20, y - 3), (x - 29, y - 1), (x - 35, y - 5)], 'a95025', 5)
    ell(x, y - 7, 15, 8, 'aa5127')
    ell(x, y - 8, 14, 7, 'f09b38')
    for i in range(3):
        ln([(x + i * 6 - 10, y - 13), (x + i * 6 - 6, y - 9)], '984126', 2)
    ell(x + 13, y - 9, 8, 7, 'ffc358')
    pl(
        [
            (x + 6, y - 11),
            (x + 6, y - 19),
            (x + 12, y - 14),
            (x + 15, y - 14),
            (x + 20, y - 20),
            (x + 20, y - 10),
        ],
        'ea842b',
    )
    ln([(x + 10, y - 10), (x + 12, y - 9), (x + 14, y - 10)], '5b292b')
    dot(x + 18, y - 10, p.ink)
    box(x + 8, y - 3, 10, 2, 'fee6ae')


def parasol(x, y, w=26):
    ln([(x + 2, y + 18), (x - 1, y - 5)], p.ink, 2)
    for j in range(10):
        dx = (j / 5 - 1) * w
        dx2 = dx + w * 0.2
        pl(
            [
                (x - 1, y - 5),
                (x + dx, y + w * 0.47 - abs(dx) * 0.25),
                (x + dx2, y + w * 0.47 - abs(dx2) * 0.25),
            ],
            ['b02b2e', 'ec4433', 'ee6644', 'ca2f33'][j % 4],
        )
    box(x - 2, y - 7, 3, 3, '76402e')


def quay(y, h):
    box(0, y, 800, h, p.roof)
    for i in range(7):
        for j in range(19):
            x = j * 49 - (i % 2) * 21
            box(x, y + i * 5, 48, 4, blend(p.cap, p.roof, p.r.uniform(0.2, 0.89)))
    box(0, y - 3, W, 5, p.cap)
    for x in range(10, 800, 47):
        box(x, y - 13, 6, 15, p.roof)
        box(x + 1, y - 15, 3, 14, p.cap)
        box(x - 1, y - 15, 8, 3, p.cap)
        if x % 3 == 1:
            ln([(x + 2, y - 15), (x + 2, y - 35)], p.ink, 2)
            lamp(x + 2, y - 33, 4)
    box(0, y - 10, 800, 2, p.cap)


def tint_actor(pic, pos, scale, lit=False):
    w, h = round(pic.width * scale), round(pic.height * scale)
    pic = pic.resize((w, h), Image.Resampling.LANCZOS)
    c = np.asarray(pic).copy()
    c[:, :, :3] = np.uint8(c[:, :, :3] * ([0.94, 0.81, 0.83] if p.night else [1, 0.97, 0.93]))
    layer = Image.fromarray(c)
    x, y = pos
    ell(x, y, round(w * 0.34), round(w * 0.041), blend(p.ink, p.roof, 0.4))
    p.im.paste(layer, (round(x - w / 2), round(y - h)), layer)


def cast(x, y, s, kid=True):
    if kid:
        b = Image.open(ROOT / 'people/tug.png').convert('RGBA')
        n = 39
        a = n % 8 * 160
        z = n // 8 * 192
        tint_actor(b.crop((a, z, a + 160, z + 192)), (x, y), s)
    j = json.loads(
        (ROOT / 'actor/motion.js')
        .read_text(encoding='utf-8-sig')
        .split('frames:')[1]
        .split('}')[0]
        .strip()
        .rstrip(',')
    )[180]
    b = Image.open(ROOT / f'actor/lion{j[0]}.png').convert('RGBA')
    a = j[1] % 10 * 192
    z = j[1] // 10 * 192
    tint_actor(b.crop((a, z, a + 192, z + 192)), (x + 260 * s if kid else x, y + 3), s * 0.91)


def street(code='F', phase='night', season='winter', *, empty_shop=False):
    p.start(code, phase, season, 2199)
    snow = p.snow
    night = p.night
    peakworld()
    p.r.seed(876)
    p.farbank(41 if code in 'BEF' else 14)
    p.r.seed(329)
    box(0, 245, 800, 205, p.roof)
    if code in 'AEF':
        for i in range(13):
            x = 64 * i
            home(x, 252, 53, 2, 1 if x < 400 else -1, i == 8, True)
        if code == 'E':
            tree(509, 232, 219, False, '356f78' if night else 'df6b81', True)
        if code == 'F':
            p.r.seed(526)
            tower(519, 213, 0.84)
            steps(519, 215, 19, 37)
        if code == 'A':
            tree(422, 245, 132, True)
            temple(249, 230, 55, 4)
        p.r.seed(24)
        lightpass()
        air(208, 149, '7aabd4' if night else 'f5d9af', 0.18)
        quay(251, 35)
        lightpass()
        shinewater(278, 450, lambda y: 420, lambda y: 400)
        if night:
            for x in (51, 213, 403, 506, 575, 659, 709, 787):
                reflected(x, 278, 78)
        bridge(385 if code != 'A' else 435, 309, 202)
        boat(256 if code != 'A' else 292, 338, 65)
        if code == 'E':
            for j in range(32):
                x = p.r.randrange(20, 721)
                y = p.r.randrange(312, 389)
                ell(x, y, 4, 2, 'f7af52')
                dot(x, y - 2, 'fff4b2')
                glow(x, y, 10, '13d7da', 0.9)
        if code == 'A':
            boat(375, 402, 117)
            boat(198, 429, 85)
            wallside(619, 302, 225, 119)
            wallside(619, 424, 225, 117, False, True)
            tree(19, 406, 275, True)
            p.r.seed(67)
            pl([(0, 395), (59, 393), (136, 432), (175, 450), (0, 450)], p.roof)
            pl([(0, 389), (52, 393), (114, 411), (132, 424), (0, 436)], p.cap)
            for j in range(5):
                ln([(0, 416 + j * 8), (144 + 15 * j, 423 + j * 8)], p.ink, 2)
            for j in range(6):
                ln([(6 * j - 10, 379), (12 * j, 401), (7 + j * 15, 405)], '302e37', 3)
            for i in range(6):
                box(560 + i * 8, 342 + 15 * i, 250, 18, p.roof)
                box(560 + i * 8, 342 + 15 * i, 250, 3, p.cap)
            neighbor(601, 344, 70, 'guest', 'a0433a', True)
            parasol(600, 277, 41)
            cast(709, 413, 0.46, False)
            cat(672, 292)
            for i in range(326):
                x = p.r.randrange(800)
                y = p.r.randrange(448)
                ln([(x, y), (x - 2, y + 5)], blend(p.im.getpixel((x, y)), 'd8fdfd', 0.28))
                if y > 316 and x < 550 and i % 4 == 2:
                    g = p.g
                    g.arc((x - 5, y - 1, x + 5, y + 1), 3, 172, fill=rgb('bde1d7'))
        else:
            p.r.seed(64)
            stone(352, snow)
            box(0, 351, W, 5, p.cap)
            for ix in range(0, 800, 84):
                box(ix, 321, 9, 33, p.roof)
                box(ix + 1, 322, 3, 30, p.cap)
                box(ix - 2, 319, 13, 6, blend(p.cap, 'eee3ca', 0.4))
                box(ix - 1, 322, 11, 3, p.roof)
            box(0, 330, 800, 4, p.roof)
            box(0, 329, 800, 1, p.cap)
            wallside(-53, 212, 217, 143)
            wallside(-52, 362, 215, 150, False, True)
            if code == 'F':
                if season in ('winter', 'spring'):
                    trunk(727, 174, 1.31, 'ad2f41' if snow else 'ffabb2')
                else:
                    if empty_shop:
                        p.r.seed(3209)
                    tree(764, 249, 250, False, 'cb852a' if season == 'fall' else '518339')
                p.r.seed(712)
                wallside(672, 209, 187, 121)
                wallside(672, 338, 187, 128, False)
                wheel(636, 283, 30)
                p.r.seed(88)
                if season == 'winter':
                    sticks(165, 405)
                    fruit(741, 403, 1.42)
                    fruit(792, 411, 1.56, 'ae502d', 'f66822')
                if season == 'summer':
                    for j in range(31):
                        x = p.r.randrange(464, 642)
                        y = p.r.randrange(295, 327)
                        ell(x, y, 8, 2, '39794c')
                        ln([(x, y), (x - 1, y - 13)], '466d42')
                        ell(x, y - 13, 3, 3, 'f3879b')
                        ell(x + 2, y - 15, 2, 3, 'ffb5ba')
                    for a, b in [(567, 255), (604, 263)]:
                        ln([(a - 4, b - 1), (a + 3, b + 1)], '9b3b28', 2)
                        for i in [-1, 1]:
                            ln([(a, b), (a + 6 * i, b - 4)], 'f5e5ab')
                if season == 'fall':
                    fruit(604, 396, 1.12)
                    fruit(658, 409, 1.46, '833728', 'cf672f')
                    fruit(739, 404, 1.71, '954726', 'f99e2d')
                    for i in range(16):
                        x = p.r.randint(514, 697)
                        y = p.r.randint(287, 323)
                        box(x, y, 4, 3, 'ffdf89')
                        glow(x, y, 16, 'ff6421', 0.65)
                    for k in range(19):
                        x = p.r.randrange(681, 748)
                        h = p.r.randrange(13, 46)
                        ln([(x, 331), (x - 7, 331 - h)], '925431')
                        ln([(x - 7, 331 - h), (x - 14, 324 - h)], 'ffe2ac', 2)
                if season == 'spring':
                    neighbor(601, 372, 73, 'guest', '466b85', True)
                    parasol(600, 303, 38)
                    for x, y in [(280, 71), (263, 61), (356, 68)]:
                        ln([(x - 6, y - 3), (x, y), (x + 6, y - 5)], p.ink, 2)
                    for j in range(84):
                        x = p.r.randrange(800)
                        y = p.r.randrange(382, 450)
                        box(x, y, p.r.randint(2, 20), 1, p.cap)
            if code == 'E':
                trunk(770, 365, 1.51, '418379')
                p.lanternsky(8)
                for j in range(6):
                    ln([(754 + j * 6, 351), (755 + j * 9, 365), (698 + j * 20, 380 - j)], p.ink, 6)
                for j in range(8):
                    lamp(675 + 13 * j, 363 + 5 * sin(j * 1.2), 4)
            if empty_shop:  # 留出西头铺面给竹作坊，收光统一放在近景之后。
                lightpass()
                return p.im
            dumpling(55, 395, 1.63)
            cat(114, 219)
            if season == 'summer':
                for i in range(110):
                    x = p.r.randint(96, 309)
                    y = p.r.randint(356, 395)
                    ell(x, y, p.r.randrange(2, 22), 2, '557274')
                neighbor(184, 382, 91, 'fan', '2b7479')
                neighbor(268, 394, 64, 'guest', 'b75438')
                cast(426, 391, 0.55, False)
            elif season == 'spring':
                neighbor(249, 393, 93, 'guest', '7f4e79')
                parasol(253, 302, 54)
                cast(426, 397, 0.54, False)
            else:
                cast(278, 395, 0.58)
                if season == 'winter' and phase != 'night':
                    neighbor(618, 394, 83, 'bamboo', '665780', True)
                    cat(528, 395)
                if season == 'fall':
                    neighbor(530, 387, 80, 'bamboo', '816943')
            if phase == 'mist':
                for i in range(386):
                    x = p.r.randrange(W)
                    y = p.r.randrange(H)
                    ln([(x, y), (x - 2, y + 6)], blend(p.im.getpixel((x, y)), 'c3e7e6', 0.28))
            if code == 'F' and season == 'winter':
                if phase in ('night', 'dusk'):
                    burst(363, 74, 43, 'ffad54')
                festoon(662, 152, 805, 105, 33, 5, 9)
    if code == 'D':
        stone(282)
        arch_house(413, 304, 372)
        tree(92, 343, 282)
        tree(773, 328, 197)
        steps(415, 308, 225, 33)
        for x in [275, 557]:
            box(x - 3, 226, 6, 98, p.wood)
            pl([(x, 228), (x + 38, 231), (x + 34, 290), (x + 17, 278), (x, 289)], 'b22b23')
            ln(
                [(x + 5, 232), (x + 30, 236), (x + 27, 276), (x + 10, 266), (x + 4, 272), (x + 5, 232)],
                'ffaa48',
                2,
            )
        neighbor(565, 382, 110, 'drum', 'b61e28')
        drum(638, 389, 68)
        drum(130, 378, 58)
        cast(269, 399, 0.66)
        fruit(722, 404, 2)
    if code == 'B':
        stone(253, True)
        steps(399, 223, 126, 153)
        temple(414, 214, 133, 3)
        wallside(15, 293, 235, 143)
        wallside(42, 398, 190, 102, False, True)
        wallside(570, 326, 209, 160, False)
        tree(654, 344, 143)
        for x1, x2, y in [(220, 564, 158), (417, 786, 119)]:
            festoon(x1, y, x2, y - 66, 49, 10, 6)
        dumpling(112, 404, 1.56)
        sticks(218, 392)
        fruit(723, 383, 1.7)
        person(416, 308, 36, '314b74', True)
        cast(342, 417, 0.61)
        cat(651, 388)
    if code == 'C':
        stone(261)
        theater()
        steps(395, 290, 214, 30)
        for x in [52, 716]:
            dumpling(x, 351, 1.92)
        for i, x in enumerate([140, 175, 222, 249, 279, 319, 381, 407, 473, 505, 547, 577, 601, 628]):
            audience(
                x,
                332 + 12 * cos(i * 1.3),
                p.r.randint(39, 61),
                p.r.choice(['c84833', '53629a', 'ae5341', '348082']),
                i,
            )
        for x, y, h in [(-50, 47, 63), (-56, 71, 80), (355, 70, 60)]:
            festoon(x, y, x + 510, y - 52, h, 12, 12)
        neighbor(556, 414, 102, 'drum', 'b34a36')
        drum(631, 422, 60)
        cast(198, 410, 0.65)
        sticks(101, 386)
        burst(643, 99, 61, 'ff9342')
    if snow:
        sprinkle(334)
    return finish(0.82)


if __name__ == '__main__':
    import sys

    for code in sys.argv[1] if len(sys.argv) > 1 else 'ABCDEF':
        street(code, dict(A='mist', B='dusk', C='night', D='day', E='night', F='night')[code]).save(
            OUT / (code + '-street.png')
        )
    if len(sys.argv) == 1 or 'F' in sys.argv[1]:
        for phase, season in [
            ('mist', 'spring'),
            ('day', 'summer'),
            ('night', 'fall'),
            ('dawn', 'winter'),
            ('day', 'winter'),
            ('dusk', 'winter'),
        ]:
            street('F', phase, season).save(OUT / (season + '-' + phase + '.png'))
