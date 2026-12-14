"""斜俯构图：先开水与路，再排屋面。概念比例，非白模施工图。"""

import town as p
from town import (
    Image,
    np,
    blend,
    rgb,
    ell,
    box,
    ln,
    pl,
    home,
    steps,
    bridge,
    tree,
    leaves,
    eave,
    temple,
    lightpass,
    tower,
    lamp,
    person,
    boat,
    festoon,
    glow,
    sin,
    cos,
    OUT,
)


def lane(u, v, w, stone):
    r = p.r
    ln([u, v], p.ink, w + 4)
    ln([u, v], stone, w)
    x, y = u
    dx, dy = v[0] - x, v[1] - y
    for i in range(40):
        t = r.random()
        box(
            x + dx * t + r.uniform(-2, 2),
            y + dy * t + r.uniform(-2, 2),
            r.randint(1, 4),
            1,
            blend(stone, p.cap, 0.42),
        )


def compound(x, y, w, h, kind):
    # 深屋坡、一面受光山墙、屋后对脊；远处不描每片瓦。
    r = p.r
    roof = blend(p.roof, p.cap, r.uniform(0.02, 0.19))
    ink = p.ink
    v = 1 if x < 400 else -1
    z = y - h
    u = x - w / 2
    a = x + w / 2
    d = w * 0.214
    if kind == 'pine':
        ell(x, y, w * 0.52, w * 0.15, blend(p.ink, p.foliage, 0.21))
        tree(x, y, w * 0.9, p.sc == 'A')
        return
    pl(
        [(u - 2, y), (u + d, y - d), (a + d + 5, y - d), (a + 7, y + 3), (u, y + 4)],
        blend(ink, '223840', 0.52),
    )
    box(u, y - h, w, h, blend(p.wall, ink, 0.14 if p.night else 0.2))
    pl([(a, z), (a + d, z - d * 0.66), (a + d, y - d * 0.66), (a, y)], blend(p.wall, ink, 0.54))
    for j in (-1, 0, 1):
        px = x + j * w * 0.315
        box(px - 0.105 * w, z + 1, 0.21 * w, h * 0.85, ink)
        box(px - 0.088 * w, z + 2, 0.18 * w, h * 0.63, p.wood)
        if r.random() < 0.59:
            c = p.paper if p.night else '805047'
            box(px - 0.076 * w, z + 2, 0.15 * w, h * 0.48, c)
            box(px, z + 1, 1, h * 0.5, p.wood)
            if p.night:
                glow(px, z + h * 0.43, w * 0.38, 'ff7c18', 0.37)
    if h > w * 0.46:
        box(u, y - h * 0.47, w, 2, ink)
        box(u, y - h * 0.47, w, 1, p.cap)
    pl(
        [(u - 2, z), (u + d, z - w * 0.4), (a + d, z - w * 0.4), (a + d + 3, z - w * 0.20), (a + 2, z + 2)],
        ink,
    )
    pl([(u - 1, z), (u + d, z - w * 0.38), (a + d, z - w * 0.38), (a + 2, z - 1)], roof)
    for j in range(int(w / 3) + 1):
        f = j / (int(w / 3) + 1)
        px = u - 2 + (w + 4) * f
        ln([(px, z), (px + d, z - w * 0.36)], blend(roof, p.cap, r.uniform(0.21, 0.69)))
    ln([(u - 3, z - 1), (u + w * 0.34, z + 1), (a + 4, z - 1)], ink, 2)
    ln(
        [(u + d - 3, z - w * 0.41), (u + d + w * 0.4, z - w * 0.38), (a + d + 3, z - w * 0.42)],
        p.cap,
        max(1, w * 0.048),
    )
    if p.sc == 'A' and r.random() < 0.65:
        ln(
            [(a + 2, z + 1), (a + d * 0.5, z - 8), (a + d * 0.9, z - w * 0.4), (a + d + 3, z - w * 0.4)],
            p.wall,
            3,
        )
    if kind == 'shop':
        lamp(x + v * w * 0.43, z + h * 0.55, w * 0.078)


def aerial(code):
    p.start(code, 'night' if code in 'CEF' else 'mist' if code == 'A' else 'day', 'spring', 773 + ord(code))
    r = p.r
    night = p.night
    soil = blend(p.ink, p.cap, 0.38) if night else blend('657469', '9c8673', 0.5)
    stones = blend(soil, p.wall, 0.37 if night else 0.62)
    bank = blend(p.water, '95ffe0', 0.11)
    box(0, 0, 800, 450, soil)
    for k in range(3500):
        x = r.randint(-10, 800)
        y = r.randint(-10, 450)
        box(x, y, r.randrange(2, 11), 1, blend(soil, p.ink, r.random() * 0.32))

    # A 分汊，B 峡谷，C 街轴，D 龙舟开阔水道，E 洄潭，F 河西缓埠、河东高台。
    def center(y):
        return dict(
            A=406 + 74 * sin(y / 89),
            B=352 + 133 * sin(y / 76 + 0.6),
            C=65 + 26 * sin(y / 93),
            D=365 + 0.19 * y,
            E=395 + 29 * cos(y / 91),
            F=354 + 36 * sin(y / 85 + 1),
        )[code]

    def radius(y):
        return dict(
            A=44 + 0.08 * y,
            B=15 + 0.069 * y,
            C=35,
            D=54 + 0.10 * y,
            E=80 + 116 * max(0, 1 - ((y - 232) / 155) ** 2) ** 0.5,
            F=34 + 0.105 * y,
        )[code]

    def offset(x, y):
        return abs(x - center(y)) - radius(y)

    def branch(x):
        return 163 + x * 0.19 + 29 * cos(x * 0.013)

    def island(x, y):
        return ((x - 398) / 109) ** 2 + ((y - 231) / 52) ** 2

    def river(x, y):
        return (
            offset(x, y) < 0
            or (code == 'A' and abs(y - branch(x)) < 22)
            or (code == 'C' and abs(x - 732) < 39)
        )

    def high(x, y):
        return (code in 'BF' and y < 121 and (x < 260 or x > 517)) or (code == 'B' and offset(x, y) > 119)

    def plaza(x, y):
        if code == 'C':
            return abs(x - 400) < 81 + y * 0.097
        if code == 'D':
            return 488 < x < 723 and 118 < y < 337
        if code == 'F':
            return 443 < x < 618 and 65 < y < 282 or 114 < x < 253 and 201 < y < 284
        return False

    # 几何遮罩共用一个地面坐标，避免断堤和穿水房屋。
    yy, xx = np.mgrid[:450, :800]
    d = (
        abs(xx - np.array([center(y) for y in range(450)])[:, None])
        - np.array([radius(y) for y in range(450)])[:, None]
    )
    if code == 'A':
        d = np.minimum(d, abs(yy - 163 - xx * 0.19 - 29 * np.cos(xx * 0.013)) - 22)
    if code == 'C':
        d = np.minimum(d, abs(xx - 732) - 39)
    if code == 'E':
        d = np.maximum(d, 47 * (1 - island(xx, yy)))
    a = np.array(p.im)
    waves = np.random.default_rng(312).uniform(-1, 1, (450, 800))
    for z, c in [(13, stones), (5, p.ink), (2, p.cap), (0.0, p.ink), (-2, bank), (-5, p.water)]:
        a[d < z] = rgb(c)
    k = (5 * np.sin(yy * 1.62) + 6 * waves + 12 * np.sin(xx / 84 + yy / 57)).astype('i')
    water = d < -4
    a[water] = np.clip(a[water] + k[water, None], 0, 255)
    p.setim(Image.fromarray(a))
    for i in range(2050):
        x = r.randrange(800)
        y = r.randrange(450)
        if d[y, x] < -8:
            box(x, y, r.uniform(1, 9), 1, blend(bank, 'b9ebf2', r.uniform(0.02, 0.45)))
    if code in 'BF':
        for side in [-1, 1]:
            for y in range(21, 442, 61 if code == 'B' else 79):
                x = center(y) + side * (radius(y) + 200)
                if code == 'F' and y > 100:
                    continue
                for j in range(24):
                    u = x + r.uniform(-133, 130)
                    v = y + 0.12 * abs(u - x) + r.uniform(-8, 12)
                    if offset(u, v) > 77:
                        pl(
                            [(u - 32, v - 57), (u + 31, v - 52), (u + 16, v + 12), (u - 14, v + 12)],
                            blend(p.ink, p.cap, r.uniform(0.21, 0.54)),
                        )
                        leaves(u, v - 23, r.uniform(27, 64), r.uniform(10, 23), p.foliage, 0.7)
    if code == 'C':
        pl([(332, 0), (468, 0), (544, 450), (256, 450)], stones)
        for y in range(6, 445, 7):
            ln([(334 - y * 0.17, y), (466 + y * 0.17, y)], blend(stones, soil, 0.49))
        for x in (379, 421):
            lane((x, 0), (x, 450), 6, soil)
        lane((50, 282), (735, 282), 31, stones)
    if code == 'D':
        box(495, 125, 217, 223, stones)
        for j in range(19):
            ln([(496, 141 + j * 11), (712, 141 + j * 11)], blend(stones, p.ink, 0.19))
    if code == 'F':
        lane((85, 245), (286, 245), 22, stones)
        lane((401, 245), (674, 245), 22, stones)
        lane((525, 120), (554, 250), 31, stones)
    for y in range(14, 483, 33):
        x = -r.randint(0, 35)
        while x < 825:
            w = r.randrange(28, 54)
            x += w + 3
            z = y + r.uniform(-7, 5)
            if min(offset(x, q) for q in (z, z - 14)) < w * 0.69 + 12:
                continue
            if code == 'A' and abs(z - branch(x)) < 52:
                continue
            if code == 'C' and abs(x - 732) < 79 or plaza(x, z):
                continue
            if code == 'B' and offset(x, z) > 133 and r.random() < 0.69:
                continue
            if code == 'F' and 224 < z < 266 or code in 'BF' and z < 86 and x < 229:
                continue
            typ = (
                'pine'
                if r.random() < 0.24 or high(x, z) and r.random() < 0.7
                else 'shop'
                if offset(x, z) < 90 or code == 'C'
                else 'house'
            )
            compound(x, z, w, r.uniform(0.28, 0.62) * w, typ)
    for y in range(15, 451, 27):
        for sign in (-1, 1):
            x = center(y) + (radius(y) + 8) * sign
            if not river(x, y):
                if r.random() < 0.65:
                    person(x, y, 10)
                if y % 3 == 0:
                    ln([(x, y), (x, y - 13)], p.ink)
                    lamp(x, y - 9, 2.5)
                if night:
                    for i in range(7):
                        box(x - sign * r.uniform(15, 28), y + r.random() * 20, r.uniform(1, 11), 1, 'e68541')
    if code == 'A':
        for x in [124, 637]:
            z = branch(x)
            pl([(x - 12, z - 32), (x + 14, z - 32), (x + 26, z + 34), (x, z + 34)], p.roof)
            for j in range(11):
                ln([(x - 11 + j, z - 30 + 6 * j), (x + 15 + j, z - 30 + 6 * j)], p.cap, 2)
        for y in (116, 323):
            bridge(center(y), y, 2 * radius(y) + 48)
        for x in [99, 290, 551, 727]:
            tree(x, branch(x) - 25, 55, True)
        for x in [222, 502]:
            boat(x, branch(x), 42)
        temple(616, 138, 85, 3)
    if code == 'B':
        temple(131, 119, 112, 3)
        temple(176, 133, 62, 2)
        steps(152, 128, 23, 71)
        pl([(185, 79), (213, 53), (246, 66), (267, 42), (302, 73), (278, 167), (232, 159)], '455167')
        for x in [215, 237, 254, 272, 287]:
            leaves(x, 72, 26, 25, '33594f')
            ln([(x, 72), (x - 3, 129), (x + 5, 149)], '656778', 3)
        lane((251, 175), (center(187) - 5, 187), 11, bank)
        for x in [234, 251]:
            for i in range(12):
                ln([(x + i, 75), (x + 8 + i, 127), (x + 2 + i, 180)], blend('53839a', 'e6f4ff', r.random()))
            leaves(x, 178, 23, 13, '8dbbc3')
        for y in (122, 308):
            bridge(center(y), y, 2 * radius(y) + 49, True, True)
        for x in [50, 90, 125, 674, 728]:
            tree(x, 345, 75)
    if code == 'C':
        temple(401, 132, 198, 2)
        box(381, 94, 39, 38, p.ink)
        ell(400, 94, 19, 19, p.ink)
        for j in range(127):
            y = r.randint(143, 449)
            person(400 + r.uniform(-1, 1) * (0.21 * y + 31), y, r.randint(7, 15))
        for y in (162, 230, 306, 394):
            dx = 71 + y * 0.16
            festoon(400 - dx, y - 27, 400 + dx, y - 27, 19, 14, 4)
            for x in [400 - dx, 400 + dx]:
                temple(x, y, 58 + y * 0.046, 2)
        for x in [164, 624]:
            tower(x, 313, 0.72)
    if code == 'D':
        for x in (538, 610, 679):
            compound(x, 146, 66, 31, 'shop')
        eave(609, 122, 241, 65, 0.09, True)
        steps(609, 145, 150, 19)
        for i in range(16):
            x = 553 + i % 4 * 42
            y = 206 + i // 4 * 31
            ell(x, y, 8, 3, p.ink)
            box(x - 4, y - 16, 8, 16, p.wood)
            ell(x, y - 16, 5, 3, p.paper)
        for x in [503, 713, 195]:
            tree(x, 312, 122)
        for j in range(2):
            x = 378 + j * 56
            y = 246 - j * 84
            pl([(x - 10, y - 76), (x + 9, y - 59), (x + 15, y + 72), (x, y + 81)], p.ink)
            for i in range(10):
                person(x + i - 2, y - 49 + 12 * i, 14, 'ce2424')
                ln([(x + i, y - 57 + 12 * i), (x + i - 13, y - 43 + 12 * i)], 'ca752b', 2)
    if code == 'E':
        for x in (236, 558):
            bridge(x, 249, 136, True, True)
        temple(616, 185, 56, 3)
        for i in range(63):
            a = i / 10
            x = 398 + sin(a) * 133
            y = 231 + cos(a) * 88
            if abs(y - 240) > 34 and r.random() < 0.7:
                ell(x, y, 3, 1, 'fcdd77')
                glow(x, y, 17, '39e2be', 0.53)
        lightpass()
        tree(393, 241, 207, False, '35798a', True)
    if code == 'F':
        temple(161, 99, 81, 3)
        temple(207, 107, 41, 2)
        tree(136, 138, 49)
        steps(518, 165, 31, 56)
        tower(514, 170, 0.85)
        x = center(245)
        bridge(x, 252, 2 * radius(245) + 41)
        home(173, 248, 93, 1, -1, True)
        tree(224, 236, 59)
        home(581, 246, 102, 1, 1, True, True)
        p.wheel(422, 214, 17)
        for j in range(12):
            person(435 + 11 * j, r.randint(241, 254), 11)
        for j in range(5):
            box(x - 99, 286 + j * 4, 38, 3, p.cap)
        boat(x - 22, 315, 49)
    if code != 'C':
        for y in (52, 398):
            boat(center(y), y, 41)
    lightpass()
    p.air(0, 156, '8eb0cd' if night else 'd9eff6', 0.38)
    if code in 'BF':
        for i in range(7):
            x = r.choice([50, 729])
            y = r.uniform(5, 111)
            w = r.uniform(31, 96)
            for k in range(8):
                box(x + r.uniform(-90, 12), y + r.uniform(-3, 2), w * r.random(), 1, blend(p.cap, soil, 0.32))
    return p.finish(0.58)


if __name__ == '__main__':
    import sys

    for c in sys.argv[1] if len(sys.argv) > 1 else 'ABCDEF':
        aerial(c).save(OUT / f'{c}-aerial.png')
