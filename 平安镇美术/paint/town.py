"""平安镇色稿。所有笔触落到固定像素格；灯芯/薄雾/水影分别处理。"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageColor
import numpy as np
from random import Random
from math import sin, cos, pi, sqrt
from functools import lru_cache

OUT = Path(__file__).resolve().parents[1] / 'views'
ROOT = OUT.parent
W, H = 800, 450


@lru_cache(None)
def rgb(c):
    return ImageColor.getrgb('#' + c) if isinstance(c, str) else c


def blend(a, b, t):
    k = min(1, max(0, t))
    return tuple(round(x * (1 - k) + y * k) for x, y in zip(rgb(a), rgb(b)))


def lerp(pts, t):
    return float(np.interp(t, *zip(*pts)))


def fade(a, b, k):
    return a * (1 - k) + b * k


def start(scheme, phase='night', season='winter', key=7):
    global \
        r, \
        im, \
        g, \
        sc, \
        night, \
        snow, \
        ink, \
        wood, \
        light, \
        roof, \
        cap, \
        wall, \
        paper, \
        lit, \
        water, \
        foliage, \
        seasonal, \
        phaseof, \
        glows
    r = Random(key)
    sc = scheme
    seasonal = season
    phaseof = phase
    night = phase == 'night'
    snow = season == 'winter' and scheme not in 'ADE'
    im = Image.new('RGB', (W, H))
    g = ImageDraw.Draw(im)
    glows = []
    if night:
        ink, wood, light, roof, cap, wall, paper, lit, water, foliage = (
            '17172f',
            '502640',
            'c4684a',
            '26375c',
            '6a91ab',
            '6b6981',
            'ef9048',
            'ffe08b',
            '144469',
            '164350',
        )
        if sc == 'A':
            cap, wall, roof, water = '658d91', '8898aa', '1e3650', '15576a'
        if sc == 'B':
            cap, wall, roof, water = '8597be', '6d6989', '33345b', '213d6c'
        if sc == 'C':
            cap, wall, roof, water = '7d6b92', '98534e', '392b4e', '342354'
        if sc == 'D':
            cap, wall, roof, water = '599397', '8e6d67', '244751', '125665'
        if sc == 'E':
            cap, wall, roof, water, foliage = '698fa1', '79709d', '302b5a', '096570', '286580'
    else:
        ink, wood, light, roof, cap, wall, paper, lit, water, foliage = (
            '262638',
            '85432f',
            'dd8d4e',
            '344654',
            '779299',
            'ead7b2',
            'bd7747',
            'ffdf8b',
            '388a92',
            '38685e',
        )
        if phase == 'dusk':
            ink, wall, roof, cap, paper, water = '302137', 'd29679', '4c4058', '95748a', 'f29e4d', '695776'
        if phase == 'mist':
            ink, wall, roof, cap, water = '213747', 'ede7ce', '384c5a', '75949a', '5b9690'
        if phase == 'dawn':
            ink, wall, roof, cap, water = '34334d', 'e2bead', '45405f', '9e93a2', '548798'
    if season == 'fall':
        foliage = 'a04a35' if night else 'bf601f'


def setim(a):
    global im, g
    im = a
    g = ImageDraw.Draw(im)


def ln(p, c, w=1):
    g.line(p, rgb(c), max(1, round(w)), joint='curve')


def dot(x, y, c):
    g.point((x, y), rgb(c))


def pl(p, c):
    g.polygon(p, rgb(c))


def box(x, y, w, h, c):
    if w > 0 and h > 0:
        g.rectangle((int(x), int(y), int(x) + max(1, int(w)) - 1, int(y) + max(1, int(h)) - 1), rgb(c))


def ell(x, y, a, b, c):
    g.ellipse((int(x - a), int(y - b), int(x + a), int(y + b)), rgb(c))


def glow(x, y, R, c='ff812d', power=0.45, sy=1):
    glows.append((x, y, R, c, power, sy))


def lightpass():
    if not glows:
        return
    a = np.array(im, dtype=np.float32)
    z = np.zeros_like(a)
    for x, y, radius, c, p, ky in glows:
        l, u = max(0, int(x - radius)), max(0, int(y - radius * ky))
        b, v = min(W, int(x + radius + 1)), min(H, int(y + radius * ky + 1))
        if b <= l or v <= u:
            continue
        yy, xx = np.ogrid[u:v, l:b]
        m = np.clip(1 - ((xx - x) ** 2 + ((yy - y) / ky) ** 2) / radius**2, 0, 1)
        z[u:v, l:b] += np.asarray(rgb(c)) * (p * 0.62 * (m**4 + 0.2 * m**1.5))[:, :, None]
    setim(Image.fromarray(np.uint8(np.minimum(255, a + z * (1 - a / 320)))))
    glows.clear()


def air(y, rad, col, alpha, slant=0):
    a = np.asarray(im)
    k = (np.maximum(0, 1 - abs(np.arange(H)[:, None] - y + slant * np.arange(W)) / rad) ** 2 * alpha)[
        :, :, None
    ]
    setim(Image.fromarray(np.uint8(a * (1 - k) + k * rgb(col))))


def finish(boost=1):
    lightpass()
    a = np.asarray(im).astype('f')
    brightest = np.maximum(0, a[:, :, 0] * 0.82 + a[:, :, 1] * 0.18 - 155) / 95
    sh = Image.fromarray(np.uint8(a * np.clip(brightest, 0, 1)[:, :, None]))
    for rad, k in [(2, 0.14), (9, 0.23), (24, 0.17)]:
        a += (
            np.asarray(sh.filter(ImageFilter.GaussianBlur(rad)))
            * k
            * (1 - a / 300)
            * boost
            * (1 if night else 0.44)
        )
    y, x = np.ogrid[-1 : 1 : H * 1j, -1 : 1 : W * 1j]
    a *= 1 - (0.10 if night else 0.065) * ((x * x + y * y) ** 1.4)[:, :, None]
    a += np.array([2, 4, 10])
    a = np.clip(a, 0, 255)
    return Image.fromarray(a.astype('uint8'))


def sky():
    if night:
        palette = dict(
            A=('0d274b', '418697', 'f2b797'),
            B=('11143c', '505796', 'ffa879'),
            C=('210e36', '733250', 'ff7b48'),
            D=('072b3e', '366877', 'f09767'),
            E=('120e3c', '4d5898', '63d7cf'),
            F=('090e35', '235693', 'e28884'),
        )[sc]
    else:
        palette = dict(
            mist=('698c9d', 'cbd7cf', 'fff7dd'),
            dusk=('493f74', 'fa8e6b', 'ffd9a2'),
            dawn=('504982', 'f1a196', 'ffe6bb'),
            day=('3c87ad', '94d3d9', 'fff4cc'),
        )[phaseof]
    for y in range(H):
        box(
            0,
            y,
            W,
            1,
            blend(palette[0], palette[1], y / 109)
            if y < 109
            else blend(palette[1], palette[2], (y - 109) / 77),
        )
    if night:
        for i in range(340):
            x = r.randrange(W)
            y = r.randrange(152)
            dot(x, y, blend(im.getpixel((x, y)), 'fffdda', r.uniform(0.12, 0.84)))
            if i % 26 == 0:
                glow(x, y, 5, '8dc6ff', 0.34)
    x, y, R = {
        'A': (544, 88, 24),
        'B': (494, 40, 19),
        'C': (308, 88, 24),
        'D': (558, 74, 21),
        'E': (525, 35, 23),
        'F': (302, 68, 24),
    }[sc]
    if phaseof == 'dawn':
        x = 614
    if phaseof not in ('day', 'mist') and not (night and sc in 'FD' and seasonal != 'fall'):
        glow(x, y, R * 6, '8cdfff' if night else 'ff8b52', 0.36)
        glow(x, y, R * 2.3, 'ffdeb3', 0.48)
        ell(x, y, R, R, 'fcecc6' if sc != 'E' else 'aff5e6')
        lightpass()
    # 水平云带有空洞与背光，给峰线留呼吸。
    for j in range(17):
        y = r.randrange(22, 150)
        x = r.randrange(-100, 780)
        k = r.uniform(0.06, 0.22)
        w = r.randrange(25, 201)
        for t in range(20):
            l = x + r.random() * w
            h = y + r.gauss(0, 2.7)
            c = blend(im.getpixel((max(0, min(799, int(l))), int(h))), palette[-1], k)
            box(l, h, r.random() * w * 0.39, r.randint(1, 3), c)


def rough(n, sizes, rng):
    x = np.arange(n)
    v = np.zeros(n)
    for freq, amp in sizes:
        v += np.interp(x, np.linspace(0, n - 1, freq), [rng.uniform(-amp, amp) for _ in range(freq)])
    return v


def crag(pts, base, top, detail=1, scale=1):
    q = rough(W, [(29, 8), (80, 4), (181, 2), (530, 1)], r) * scale
    line = (np.interp(np.arange(W), *zip(*pts)) + q).astype(int)
    mask = Image.new('L', (W, H))
    ImageDraw.Draw(mask).polygon([(i, int(v)) for i, v in enumerate(line)] + [(W, H), (0, H)], 255)
    original = im.copy()
    bg = Image.new('RGB', (W, H), rgb(base))
    setim(bg)
    for x in range(0, W, 2):
        cy = line[x]
        east = line[min(W - 1, x + 10)] - cy
        west = line[max(0, x - 10)] - cy
        t = 0.20 + max(-0.15, min(0.7, (east - west) / 32)) + 0.1 * r.random()
        c = blend(base, top, t)
        end = cy + r.randrange(9, 65)
        dx = r.randint(-21, 9)
        pl([(x - 8, cy - 9), (x + 4, cy - 7), (x + dx, end), (x + dx - 9, end + 14)], c)
        for a in range(detail):
            z = r.uniform(0.2, 0.7)
            ln([(x - 2, cy + 1), (x + dx * z, fade(cy, end, z))], blend(c, top, r.uniform(0.05, 0.32)))
        if snow and t > 0.28 and detail:
            ln([(x - 4, cy), (x + 2, cy + 2), (x + dx * 0.32, cy + 8)], blend(top, 'adcae2', 0.27))
    setim(Image.composite(im, original, mask))
    return line


def peakworld():
    sky()
    nm = night
    soft = '82b8d7' if nm else 'f7e1d1'
    dawn = phaseof in ('dusk', 'dawn')
    lowk = {'A': 0.17, 'B': 1.13, 'C': 0.46, 'D': 0.60, 'E': 1.05, 'F': 1}[sc]
    if dawn:
        soft = 'f4a389'

    def height(ps):
        return [(x, 180 + (y - 180) * lowk) for x, y in ps]

    col = (
        {'A': '426b85', 'B': '384371', 'C': '672746', 'D': '33566b', 'E': '3d4780', 'F': '304280'}[sc]
        if nm
        else '887194'
        if dawn
        else '699899'
    )
    crag(
        height(
            [
                (0, 123),
                (102, 58),
                (135, 110),
                (175, 96),
                (266, 152),
                (346, 122),
                (411, 139),
                (465, 69),
                (486, 76),
                (510, 48),
                (547, 96),
                (616, 36),
                (661, 96),
                (753, 63),
                (800, 134),
            ]
        ),
        blend(col, soft, 0.20),
        blend(col, soft, 0.6),
        0,
        lowk,
    )
    air(140, 98, soft, 0.38)
    crag(
        height(
            [
                (0, 97),
                (38, 126),
                (70, 72),
                (94, 79),
                (125, 35),
                (135, 36),
                (152, 80),
                (177, 91),
                (225, 149),
                (279, 182),
                (333, 144),
                (353, 131),
                (384, 169),
                (421, 147),
                (452, 114),
                (489, 178),
                (512, 184),
                (576, 109),
                (617, 147),
                (667, 56),
                (713, 85),
                (756, 43),
                (800, 87),
            ]
        ),
        col,
        blend(col, soft, 0.43),
        1,
        lowk,
    )
    air(151, 68, soft, 0.45)
    middle = blend(col, ink, 0.35)
    outline = crag(
        height(
            [
                (0, 75),
                (64, 112),
                (106, 94),
                (126, 88),
                (159, 90),
                (166, 93),
                (198, 146),
                (251, 169),
                (304, 183),
                (344, 162),
                (365, 189),
                (396, 173),
                (469, 145),
                (575, 182),
                (650, 123),
                (686, 111),
                (742, 89),
                (775, 117),
                (800, 86),
            ]
        ),
        middle,
        blend(col, soft, 0.32),
        1,
        lowk,
    )
    if sc in 'BEF':
        a = int(outline[143])
        temple(143, a + 4, 32, 4)
        temple(169, int(outline[169]) + 3, 19, 2)
        for i in range(93, 209, 3):
            h = r.randrange(3, 10)
            pine(i, outline[i] + 3, h, blend(middle, ink, 0.35))
        for x in (164, 173, 189, 199, 213, 227, 235):
            box(x, outline[x] + 2, 2, 1, lit)
        if sc == 'B':
            for xx in (164, 190, 202):
                for i in range(10):
                    x = xx + i
                    y = outline[xx] + 4
                    ln(
                        [(x, y), (x + 1, y + 76 + r.randint(0, 21))],
                        blend('5187bc' if night else '80b2cb', 'd9f6ef', r.uniform(0.02, 0.74)),
                    )
    for k in range(24):
        y = r.randrange(95, 171)
        x = r.randint(-120, W)
        wid = r.randrange(20, 126)
        for j in range(7):
            h = r.randint(1, 3)
            c = blend(im.getpixel((min(799, max(x, 0)), y)), soft, r.uniform(0.06, 0.19))
            box(x + r.uniform(-11, 30), y + r.randrange(-5, 6), wid * r.random(), h, c)
    lightpass()
    air(159, 82, soft, 0.31)


def pine(x, y, h, c):
    ln([(x, y), (x, y - h)], c)
    for k in range(3):
        z = y - h + k * h * 0.24
        l = h * (k + 2) * 0.066
        pl([(x, z), (x - l, z + 0.42 * h), (x + l, z + 0.36 * h)], c)


def lamp(x, y, s=4, hot=True):
    w = s
    h = s * 1.08
    c = '771a30'
    hot = hot and (night or phaseof in ['dusk', 'dawn'])
    box(x - w * 0.18, y + h, w * 0.36, h * 0.8, 'c8372b')
    box(x - w * 0.35, y - h * 1.22, w * 0.7, max(s * 0.25, 1), ink)
    ell(x, y, w, h, c)
    ell(x, y - h * 0.07, w * 0.91, h * 0.88, 'f24224' if hot else 'cf3025')
    ell(x + 0.06 * w, y - 0.08 * h, w * 0.61, h * 0.83, 'ff8525' if hot else 'f0522a')
    if w >= 4:
        ell(x - 0.03 * w, y - h * 0.09, w * 0.32, h * 0.75, 'ffe288' if hot else 'ff8448')
        box(x - w * 0.41, y + h * 0.86, w * 0.82, max(1, h * 0.17), 'f6ad45')
        box(x - w * 0.32, y + h * 1.01, w * 0.64, 1, ink)
        if w >= 12:
            for dx in [-0.6, -0.32, 0.32, 0.6]:
                ln(
                    [
                        (x + w * dx * 0.6, y - 0.88 * h),
                        (x + w * dx, y - 0.34 * h),
                        (x + w * dx, y + 0.5 * h),
                        (x + w * dx * 0.6, y + 0.89 * h),
                    ],
                    'c23521',
                )
            box(x - w * 0.4, y - h * 1.06, w * 0.8, h * 0.16, 'f6ae4f')
            ln([(x, y + h), (x, y + h * 1.76)], 'f7b954', 2)
            for k in range(-3, 4):
                ln([(x + k * 0.5, y + h * 1.4), (x + k * 0.94 + 1, y + h * 2.04)], 'cb1d32')
    if hot:
        glow(x, y, s * 5 + 2, 'ff5721', 0.48)
        glow(x, y, s * 2.1, 'ff9d32', 0.48)


def festoon(x, y, u, v, dip, n, s):
    points = [(fade(x, u, i / n), fade(y, v, i / n) + sin(pi * i / n) * dip) for i in range(n + 1)]
    ln(points, ink)
    for px, py in points[1:-1]:
        ln([(px, py), (px, py + s * 1.6)], wood)
        lamp(px, py + s * 2.2, s)


def eave(x, y, w, h, flare=0.14, tower=False):
    # 翘角和瓦垄在同一面上，越靠两端越扬。远处只留顶线与檐影。
    t = 0.32 if tower else 0.69

    def edge(d, side):
        return (
            x + w * d * (t if side else 1) * 0.5,
            y - (h if side else 0) - w * flare * (0.20 if side else 0.53) * abs(d) ** (5 if side else 3),
        )

    n = max(10, int(w * 0.56))
    top = [edge(i / n * 2 - 1, 1) for i in range(n + 1)]
    foot = [edge(i / n * 2 - 1, 0) for i in range(n + 1)]
    pl([(q, z + max(2, w * 0.024)) for q, z in foot] + top[::-1], ink)
    pl(foot + top[::-1], roof)
    for k in range(1, 5):
        u = k / 5
        ln(
            [(fade(a, b, u), fade(c, d, u)) for (a, c), (b, d) in zip(top, foot)],
            blend(roof, ink, 0.14 + k * 0.05),
            max(1, h / 7),
        )
    for k in range(0, n, 2):
        p, q = top[k], foot[k]
        b = r.random() * 0.25
        ln([p, q], blend(roof, cap, 0.28 + b), w / 130)
        if w > 58:
            u = r.uniform(0.12, 0.62)
            ln([p, (fade(p[0], q[0], u), fade(p[1], q[1], u))], blend(roof, cap, 0.55 + b), w / 180)
            dot(q[0], q[1], cap)
            dot(q[0], q[1] + 1, ink)
    ln(top, ink, max(1, h * 0.15))
    ln([(a, b - 1) for a, b in top], cap, max(1, h * 0.09))
    ln(foot, ink, max(1, h * 0.11))
    ln([(a, b - 1) for a, b in foot], blend(cap, roof, 0.3), max(1, h * 0.04))
    for side in (-1, 1):
        a, b = edge(side, 0)
        c, d = edge(side, 1)
        ln([(a, b), (c, d)], cap, max(1, h * 0.068))
        if tower:
            ln(
                [
                    (c - side * 4, d),
                    (c + side * w * 0.036, d - w * 0.015),
                    (c + side * w * 0.04, d - w * 0.034),
                ],
                ink,
                w * 0.018,
            )
            ln([(a - side * 5, b + 1), (a, b), (a + side * w * 0.013, b - w * 0.028)], cap, w * 0.012)
            if w >= 45:
                ln([(a - side * 3, b + 1), (a - side * 3, b + 7)], wood)
                lamp(a - side * 3, b + 8, w * 0.028)
    if snow:
        ln([(a, b - 2) for a, b in top], blend('dbecf6', cap, 0.33), max(1, h * 0.09))
        for k in range(int(w * 0.25)):
            j = r.randrange(n)
            a, b = foot[j]
            box(
                a,
                b - r.randrange(1, max(2, int(h * 0.13))),
                r.randint(1, 5),
                r.choice((1, 1, 2)),
                blend(cap, 'd9ecf8', r.uniform(0.32, 0.8)),
            )


def facade(x, y, w, h, royal=False, shade=0):
    color = blend(wood if royal or sc == 'C' else wall, ink, shade)
    c = blend(color, ink, 0.68)
    box(x, y, w, h, color)
    box(x, y, w, h * 0.20, c)
    box(x, y + h * 0.83, w, h * 0.16, c)
    n = max(2, int(w / (h * 0.80)))
    ww = w / n
    for j in range(n):
        a = x + j * ww + ww * 0.17
        z = y + h * 0.24
        hot = (r.random() > 0.40 or royal) and (night or phaseof == 'dusk')
        box(a - 1, z - 1, ww * 0.72 + 2, h * 0.56 + 2, ink)
        b = blend(paper, lit, r.uniform(0.07, 0.78)) if hot else blend(roof, ink, r.uniform(0.08, 0.68))
        box(a, z, ww * 0.68, h * 0.54, b)
        box(a, z, ww * 0.68, h * 0.13, blend(b, wood, 0.54))
        box(a + ww * 0.34, z, max(1, w * 0.007), h * 0.57, wood)
        if ww > 11:
            box(a, z + h * 0.32, ww * 0.68, 1, wood)
            box(a + ww * 0.54, z, 1, h * 0.56, wood)
            box(a + ww * 0.13, z, 1, h * 0.56, wood)
            box(a, z + h * 0.56, ww * 0.72, 2, light if hot else wood)
        if hot and h > 13:
            glow(a + ww * 0.3, z + h * 0.26, ww * 1.38, 'f47727', 0.21)
    for i in range(n + 1):
        a = x + i * ww
        box(a - 1, y, max(1, w * 0.025), h, ink)
        box(a, y, w * 0.01, h, light if royal else wood)
    box(x - 1, y + h, w + 2, max(1, w * 0.04), ink)
    if royal:
        for t in (0, 0.76, 0.89):
            box(x - 2, y + h * t, w + 4, max(1, w * 0.019), light)
            box(x - 2, y + h * t - 1, w + 4, 1, 'ffc16b')
        for j in range(1, int(w), 5):
            box(x + j, y + 0.71 * h, 1, h * 0.25, light)


def temple(x, y, w, levels=3):
    for j in range(levels):
        k = w * (1 - 0.45 * j / levels)
        h = k * 0.25
        facade(x - 0.27 * k, y - h, k * 0.54, h, True)
        eave(x, y - h, k, h * 0.71, 0.20, True)
        y -= h * 1.55
    ln([(x, y), (x, y - w * 0.28)], ink, w * 0.034)
    dot(x, y - w * 0.28, lit)


def tower(x, y, s=1):
    # 菱灯透空，一盏四照。两侧廊翼托住大檐，避免层层等比的小塔。
    for side in (-1, 1):
        a = x + side * s * 54
        facade(a - 23 * s, y - 34 * s, 46 * s, 34 * s, True)
        eave(a, y - 34 * s, 66 * s, 16 * s, 0.14, True)
        for i in (-1, 1):
            lamp(a + 18 * s * i, y - 23 * s, 3.3 * s)
    facade(x - 39 * s, y - 36 * s, 78 * s, 36 * s, True)
    eave(x, y - 36 * s, 116 * s, 21 * s, 0.175, True)
    for i in (-1, 1):
        a = x + i * 25 * s
        box(a - s * 3, y - 102 * s, 6 * s, 54 * s, ink)
        box(a - s * 2, y - 102 * s, 3 * s, 54 * s, 'b03622')
        box(a - s, y - 102 * s, s, 54 * s, 'ffb941')
        for j in (67, 87):
            lamp(a - i * 4 * s, y - s * j, s * 2)
    a = x
    b = y - 78 * s
    ln([(a, b - 25 * s), (a, b + 24 * s)], 'f9b444', s * 2)
    for k, c in [(1, '752738'), (0.84, 'fc6928'), (0.70, 'ffd25c'), (0.42, ink)]:
        pl([(a, b - 21 * s * k), (a - 15 * s * k, b), (a, b + 21 * s * k), (a + 15 * s * k, b)], c)
    for i in (-1, 1):
        ln([(a + i * 3 * s, b - 17 * s), (a + i * 7 * s, b), (a + i * 3 * s, b + 17 * s)], 'f57636', s)
    glow(a, b, 67 * s, 'ff8124', 0.57)
    glow(a, b, 25 * s, 'ffdb48', 0.32)
    pl([(a, b - 8 * s), (a - 5 * s, b), (a, b + 8 * s), (a + 5 * s, b)], ink)
    for i in (-1, 1):
        ln([(a + i * 5 * s, b + 16 * s), (a + i * 5 * s, b + 26 * s)], 'f58728', 2 * s)
        ln([(a + i * 27 * s, b - 10 * s), (a + i * 15 * s, b - 20 * s)], light, 2 * s)
    facade(x - 32 * s, y - 112 * s, 64 * s, 14 * s, True)
    eave(x, y - 110 * s, 106 * s, 23 * s, 0.245, True)
    facade(x - 21 * s, y - 144 * s, 42 * s, 14 * s, True)
    eave(x, y - 144 * s, 74 * s, 22 * s, 0.23, True)
    ln([(x, y - 165 * s), (x, y - 186 * s)], ink, 2 * s)
    ell(x, y - 177 * s, 2 * s, 3 * s, lit)
    glow(x, y - 178 * s, 9 * s, 'ffaf3e')


def home(x, y, w, stories=2, orient=1, pal=False, gable=False):
    h = w * r.uniform(0.28, 0.42)
    h = max(3, h)
    d = w * 0.22
    lift = w * 0.10
    side = x + orient * w * 0.5
    for i in range(stories):
        z = y - h * (i + 1)
        facade(x - w * 0.5, z, w, h, pal, r.uniform(0, 0.27))
        a = side + orient * d
        pl(
            [(side, z), (a, z - lift), (a, z + h - lift), (side, z + h)],
            blend(wall if sc != 'C' else wood, ink, 0.54),
        )
        ln([(a, z - lift), (a, z + h - lift), (side, z + h)], ink, w * 0.023)
        for j in range(2):
            xx = side + orient * d * (j + 0.22) * 0.5
            box(xx - 1, z + h * 0.29 - lift * (j + 0.22) * 0.5, d * 0.24, h * 0.36, ink)
        if i > 0:
            eave(x, z + h, w * 1.16, h * 0.26, 0.065, pal)
            if w > 33:
                for j in [-1, 1]:
                    lamp(x + j * 0.4 * w, z + h * 0.32, w * 0.039)
    pl(
        [
            (side, z),
            (a, z - lift),
            (a - d * orient * 0.47, z - lift - h * 0.72),
            (side - orient * w * 0.3, z - h * 0.7),
        ],
        roof,
    )
    if gable and w > 26:
        a = x + w * 0.49 * orient
        k = w * 0.06
        pl(
            [
                (a, z + h),
                (a, z - 0.26 * h),
                (a + k * orient, z - 0.30 * h),
                (a + k * orient, z - 0.63 * h),
                (a + 3 * k * orient, z - 0.71 * h),
                (a + 3 * k * orient, z - 1.04 * h),
                (a + 4 * k * orient, z - 1.1 * h),
                (a + d * orient, z + h - lift),
            ],
            blend(wall, ink, 0.19),
        )
        for j in range(3):
            ln(
                [
                    (a + orient * j * k * 1.53, z - h * (0.27 + j * 0.37)),
                    (a + orient * (j * 1.53 + 1.85) * k, z - h * (0.33 + j * 0.37)),
                ],
                ink,
                w * 0.031,
            )
    eave(x, z, w * 1.22, h * 0.74, 0.16 if pal else 0.07, pal)
    if w > 26 and r.random() < 0.64:
        lamp(x - w * 0.39, y - h * 0.58, w * 0.056)


def leaves(x, y, w, h, col, bright=0.76, deep=False):
    col = rgb(col)
    shadow = blend(col, ink, 0.59)
    mid = blend(col, ink, 0.23)
    shine = blend(col, 'a0c5b1' if night else 'ffdf67', bright * 0.43)
    for j in range(max(8, int(w * 0.67))):
        t = r.uniform(-1, 1)
        px = x + w * t
        py = y - h * sqrt(1 - t * t) * r.uniform(0.09, 1)
        rad = r.uniform(0.14, 0.34) * h
        ell(px, py, rad * 1.41, rad, shadow)
        ell(px - rad * 0.16, py - rad * 0.27, rad * 1.32, rad * 0.84, mid)
        for i in range(int(4 + rad * 1.56)):
            u = r.uniform(-1, 1)
            dx = px + 1.31 * u * rad
            dy = py - r.uniform(0.17, 1.18) * rad * sqrt(1 - u * u)
            k = r.random()
            color = shine if k > 0.76 else col if k > 0.2 else shadow
            box(dx, dy, r.uniform(1, 4.5), r.uniform(1, 2.8), color)
            if snow and not deep and k > 0.76:
                box(dx, dy - 1, r.uniform(1, 4), 1, blend(cap, 'e3effb', 0.55))


def tree(x, y, h, willow=False, bloom=None, ancient=False):
    bark = blend(wood, ink, 0.56)
    foliageColor = bloom or foliage
    ln([(x, y), (x - h * 0.07, y - 0.31 * h), (x + 0.014 * h, y - 0.59 * h)], ink, h * 0.125)
    ln([(x + h * 0.022, y), (x - h * 0.042, y - 0.34 * h), (x + h * 0.038, y - 0.58 * h)], bark, h * 0.076)
    canopy = []
    for j in range(13):
        t = j / 12 * 2 - 1
        ex = x + t * h * 0.61
        ey = y - (0.56 + 0.30 * sqrt(1 - t * t) + r.uniform(-0.13, 0.14)) * h
        px = x + t * h * 0.18 + sin(j * 5) * h * 0.076
        py = y - (0.40 + r.uniform(-0.13, 0.12)) * h
        ww = h * r.uniform(0.015, 0.043)
        ln([(x - 0.036 * h, y - 0.28 * h), (px, py), (ex - 0.15 * h * t, ey + 0.19 * h), (ex, ey)], ink, ww)
        ln([(px, py), (ex - 0.15 * h * t, ey + 0.19 * h), (ex, ey)], bark, ww * 0.54)
        canopy.append((ex, ey))
    for j, (ex, ey) in enumerate(canopy):
        leaves(
            ex,
            ey + h * 0.09,
            h * r.uniform(0.11, 0.24),
            h * r.uniform(0.11, 0.24),
            blend(foliageColor, ink, r.random() * 0.36),
            0.54 if night else 0.78,
        )
        if willow:
            for k in range(10):
                ax = ex + r.uniform(-0.12, 0.12) * h
                z = r.uniform(0.18, 0.52) * h
                for l in range(int(z / 1.7)):
                    box(
                        ax + h * 0.024 * sin(l * 0.19) + l * 0.15,
                        ey + l * 1.7,
                        r.randint(1, 3),
                        2,
                        blend(foliageColor, ink, r.random() * 0.62),
                    )
        if j % 3 == 0 or (ancient and j % 2 == 1):
            length = r.uniform(0.07, 0.3) * h
            ln([(ex, ey), (ex, ey + length)], '973739')
            lamp(ex, ey + length, h * 0.022)
        if ancient:
            for k in range(8):
                ax = ex + r.uniform(-0.145, 0.145) * h
                ay = ey + r.uniform(-0.18, 0.2) * h
                dot(ax, ay, 'ffffc7')
                glow(ax, ay, r.choice((6, 9, 15)), '42e8df', 0.5)
    if ancient:
        for side in [-1, 1]:
            ln(
                [
                    (x, y - h * 0.32),
                    (x + h * 0.12 * side, y - 0.067 * h),
                    (x + side * h * 0.32, y - 0.026 * h),
                ],
                ink,
                h * 0.07,
            )
            for j in range(5):
                ln(
                    [
                        (x, y - h * (0.31 - j * 0.026)),
                        (x + h * side * (0.09 + j * 0.011), y - h * 0.055),
                        (x + side * h * r.uniform(0.15, 0.39), y),
                    ],
                    blend(ink, light, 0.22),
                )


def wheel(x, y, s):
    for radius in [1, 0.84]:
        for dr, color in [(3, ink), (1, light)]:
            g.ellipse(
                (x - s * radius, y - s * radius, x + s * radius, y + s * radius), outline=rgb(color), width=dr
            )
    for j in range(15):
        a = j * 2 * pi / 15
        dx = cos(a) * s
        dy = sin(a) * s
        ln([(x, y), (x + dx, y + dy)], wood, 2)
        ln([(x + dx - 4, y + dy - 1), (x + dx + 3, y + dy + 1)], light, 2)
    ell(x, y, s * 0.16, s * 0.16, ink)
    ell(x, y, s * 0.08, s * 0.08, light)
    ln([(x - 11, y + s + 5), (x, y), (x + 12, y + s + 4)], wood, 3)


def person(x, y, h, coat=None, hat=False, turn=False):
    coat = coat or r.choice(('9d2734', '2c8179', 'bf5029', '425f90', 'ad6955'))
    a = h / 20
    for i in (-1, 1):
        box(x + i * a - a, y - 6 * a, 2 * a, 6 * a, ink)
        box(x + i * a - 1.5 * a, y - a, 3 * a, 1.5 * a, ink)
    pl(
        [
            (x - 2 * a, y - 13 * a),
            (x + 2 * a, y - 13 * a),
            (x + 3.5 * a, y - 4 * a),
            (x - 3.5 * a, y - 4 * a),
        ],
        coat,
    )
    ln([(x - 2 * a, y - 12 * a), (x - 4 * a, y - 8 * a), (x - 3 * a, y - 6 * a)], coat, 1.7 * a)
    ln(
        [(x + 1 * a, y - 11 * a), (x + 4 * a, y - 8 * a), (x + 6 * a, y - 10 * a)],
        blend(coat, ink, 0.24),
        2 * a,
    )
    box(x - 3 * a, y - 8 * a, 6 * a, a, wood)
    ell(x, y - 15 * a, 3.6 * a, 4 * a, ink)
    if not turn:
        ell(x + a * 0.65, y - 14.37 * a, 2.62 * a, 2.38 * a, 'efb183')
        box(x + a * 2, y - 15 * a, 1, 1, ink)
    if hat:
        pl([(x - 5.5 * a, y - 16 * a), (x, y - 21 * a), (x + 5.5 * a, y - 16 * a)], 'dca053')
    else:
        ell(x - a, y - 19 * a, a * 1.7, a * 1.3, ink)


def boat(x, y, w, litup=True):
    h = w * 0.15
    for j in range(9):
        xx = r.uniform(-0.5, 0.12)
        box(x + xx * w, y + r.random() * h, 0.36 * w, 1, blend(water, ink, 0.65))
    p = [
        (x - w * 0.55, y - h * 1.2),
        (x - w * 0.39, y - h),
        (x + w * 0.42, y - h),
        (x + w * 0.56, y - h * 1.46),
        (x + w * 0.42, y - 0.18 * h),
        (x + w * 0.28, y),
        (x - w * 0.42, y),
    ]
    pl(p, ink)
    ln(p[:4], light, w * 0.028)
    ln([(x - 0.41 * w, y - 0.6 * h), (x + 0.42 * w, y - 0.6 * h)], wood, w * 0.036)
    pl(
        [
            (x - 0.25 * w, y - h),
            (x - w * 0.22, y - h * 2.16),
            (x + w * 0.12, y - h * 2.16),
            (x + w * 0.18, y - h),
        ],
        roof,
    )
    for i in range(4):
        px = x - w * (0.24 - 0.116 * i)
        ln([(px, y - h), (px + w * 0.026, y - 2.02 * h), (px + w * 0.099, y - 2.1 * h)], cap, w * 0.022)
    if w >= 32:
        ln([(x + 0.22 * w, y - 1 * h), (x + 0.22 * w, y - 2.6 * h)], wood)
        lamp(x + 0.22 * w, y - 2.11 * h, w * 0.051, litup)
        person(x - w * 0.35, y - h * 0.87, w * 0.25, 'ab5731', True)
        ln([(x - 0.32 * w, y - h * 2.31), (x - w * 0.64, y + h * 0.24)], wood, w * 0.016)


def bridge(x, y, w, lit=True, red=False):
    h = w * 0.235
    side = blend(roof, ink, 0.36) if not red else wood
    top = blend(cap, 'bbdef2', 0.36) if snow else cap

    def rim(q):
        return y - h * (1 - q * q * 0.85)

    def arch(q):
        return y + 2 - h * 0.68 * sqrt(max(0, 1 - (q / 0.58) ** 2))

    points = [i / 60 for i in range(-60, 61)]
    a = [(x + w * 0.5 * q, rim(q)) for q in points]
    b = [(x + w * 0.5 * q, arch(q)) for q in points]
    pl(a + b[::-1], side)
    ln(b, ink, w * 0.046)
    ln(b, blend(side, cap, 0.62), w * 0.027)
    for j in range(25):
        z = j * pi / 24
        px = x + cos(z) * 0.29 * w
        py = y - sin(z) * h * 0.68 + 2
        ln([(px, py), (px + 0.03 * w * cos(z), py - 0.03 * w * sin(z))], ink, w * 0.007)
    for i in range(int(w * 0.40)):
        q = r.uniform(-1, 1)
        z = r.uniform(rim(q) + 2, arch(q) - 4)
        box(x + w * q * 0.50, z, r.uniform(1, w * 0.044), w * 0.008, blend(side, cap, r.random() * 0.32))
    for k, c in [(0, ink), (0.062, top), (0.316, wood if red else side), (0.372, light if red else top)]:
        ln([(u, v - h * k) for u, v in a], c, max(1, w * 0.019))
    for j in range(15):
        q = j / 7 - 1
        u = x + q * w * 0.50
        v = rim(q)
        box(u - w * 0.012, v - h * 0.47, w * 0.023, h * 0.47, side)
        box(u - w * 0.011, v - h * 0.47, w * 0.008, h * 0.47, cap)
        box(u - w * 0.016, v - h * 0.49, w * 0.036, h * 0.054, top)
        if lit and j in (1, 5, 9, 13):
            ln([(u, v - h * 0.46), (u, v - h * 0.9)], ink, w * 0.011)
            lamp(u, v - h * 0.92, w * 0.021)
    for j in (-0.37, 0.17, 0.54):
        person(x + j * w * 0.50, rim(j) - 1, w * 0.077, turn=True)
    for side in (-1, 1):
        a = x + side * w * 0.49
        pl(
            [
                (a, y - h * 0.23),
                (a + w * 0.19 * side, y - h * 0.24),
                (a + w * 0.20 * side, y + h * 0.12),
                (a, y + h * 0.12),
            ],
            roof,
        )
        for j in range(5):
            box(a + min(0, side * w * 0.18), y - h * 0.24 + h * 0.063 * j, w * 0.18, h * 0.027, cap)


def shinewater(start, bottom, width, mid, model=None):
    src = np.array(model if model else im)
    a = src.copy()
    yy = np.arange(start, H)
    xx = np.arange(W)
    rng = np.random.default_rng(480)
    for y in yy:
        d = (y - start) / (bottom - start)
        cx = mid(y)
        rad = width(y)
        x = xx[np.abs(xx - cx) < rad]
        if not x.size:
            continue
        dist = np.clip(np.abs(x - cx) / rad, 0, 1)
        k = (1 - dist) ** 1.1
        off = np.rint(
            2.7 * sin(y * 0.47) + rng.normal(0, 1 + 2 * d, len(x)) * 0.31 + np.sin(x * 0.051 + y) * 3.9
        ).astype(int)
        ry = np.maximum(
            0,
            (start - 1 - (y - start) * (1.5 - k * 0.43) + sin(y * 0.31) * 2 + rng.uniform(-3, 3)).astype(int),
        )
        ref = src[ry, np.clip(x + off, 0, 799), :3].astype('f')
        c = ref[:, 0]
        a[y, x] = np.clip(
            np.array(rgb(water)) * (0.40 + k[:, None] * 0.47)
            + ref * (0.22 + (c / 255) ** 2 * 0.48)[:, None]
            + np.array([1, 9, 13]) * sin(y * 2.2),
            0,
            255,
        )
    setim(Image.fromarray(a))
    for j in range(int((bottom - start) * 4)):
        y = r.randint(start, bottom)
        d = r.uniform(-1, 1)
        x = mid(y) + width(y) * d
        box(
            x,
            y,
            r.uniform(1, 7) * max(0.4, (y - start) / (bottom - start) * 2),
            1,
            blend(water, r.choice(('ffb866', 'a7f4e9', ink, cap)), r.uniform(0.06, 0.39)),
        )


def reflected(x, y, R, col='ff962e', strength=1):
    for i in range(int(R * 1.4)):
        h = r.uniform(0, 1)
        px = x + r.gauss(0, (0.16 - h * 0.095) * R)
        py = y + h * R
        w = r.uniform(0.03, 0.24) * R
        c = blend(water, col, r.uniform(0.32, 1) * (1 - h * 0.66) * strength)
        box(px - w / 2, py, w, r.choice((1, 1, 1, 2)), c)
    glow(x, y + R * 0.25, R * 0.4, col, 0.24 * strength, 1.65)


def burst(x, y, R, col):
    for i in range(46):
        a = r.uniform(-pi, pi)
        l = r.uniform(0.46, 1.1)
        p = r.random() * 0.53
        for j in range(13):
            f = (j + r.random() * 0.7) / 13
            px = x + cos(a) * R * l * f
            py = y + sin(a) * R * l * f + R * 0.20 * f**3
            if f < 0.15 or r.random() < 0.24:
                continue
            dot(px, py, blend(col, 'fff7b8', p + f * 0.26))
            if j == 11:
                glow(px, py, 5, col, 0.34)
    glow(x, y, R * 2, col, 0.26)


def lanternsky(num):
    for j in range(num):
        x = r.randrange(52, 751)
        y = r.randrange(12, 143)
        s = r.uniform(0.75, 3)
        box(x, y, s * 1.7, s * 2.4, 'f77728')
        box(x + 0.3 * s, y + s * 0.55, s, 1.66 * s, 'ffdf83')
        glow(x + s, y + s, s * 6, 'ff932b', 0.58)


def sprinkle(count=260):
    for j in range(count):
        x = r.randrange(W)
        y = r.randrange(H)
        c = blend(im.getpixel((x, y)), 'e4faff', r.uniform(0.24, 0.88))
        box(x, y, r.choice([1, 1, 1, 1, 2]), r.choice([1, 1, 1, 2]), c)


def farbank(high=0):
    # 错层的沿河埠岸，纵向的巷道切开水平体量。
    for j in range(5):
        y = 191 + j * 17
        w = 16 + j * 9
        x = -w / 2
        while x < W + w:
            h = (
                y
                - abs(sin(x * 0.013 + 0.38)) * high * (1 - 0.12 * j)
                - high * 0.14 * cos(x * 0.034)
                - r.uniform(0, 15)
            )
            if j > 1 and abs(x - 365) < 15 * j and sc in 'BF':
                box(x - 0.8 * w, h, w * 1.6, 270 - h, blend(roof, ink, 0.42))
                pine(x, h + 14, w * 0.61, blend(foliage, ink, 0.54))
                leaves(x, h + 11, w * 0.78, w * 0.43, blend(foliage, roof, 0.3), 0.23, True)
            else:
                box(x - 0.76 * w, h - 1, w * 1.52, 270 - h, blend(roof, ink, 0.35))
                leaves(x, h + 4, w * 0.67, w * 0.26, blend(foliage, roof, 0.4), 0.22, True)
                if r.random() < 0.23:
                    leaves(x, h + 2, w * 0.56, w * 0.74, blend(foliage, ink, 0.18), 0.5, True)
                else:
                    home(
                        x,
                        h,
                        w * r.uniform(0.61, 1.05),
                        r.choice([1, 2, 2, 3]),
                        r.choice((1, -1)),
                        r.random() < 0.14,
                        sc in 'AD',
                    )
            x += w * r.uniform(0.68, 1.05)
        lightpass()
        air(
            y - 23,
            118,
            ('809ace' if sc in 'BF' else '7ebbc6') if night else 'fce7bf',
            0.25 if j < 3 else 0.14,
        )


def cliff(x, y, w, h):
    pl(
        [(x - w * 0.5, y - h), (x + w * 0.5, y - h), (x + w * 0.34, y), (x - w * 0.34, y)],
        blend(roof, ink, 0.31),
    )
    for j in range(int(w * 0.38)):
        px = x + r.uniform(-0.36, 0.38) * w
        py = y - h * r.uniform(0.5, 1)
        b = h * r.uniform(0.22, 0.56)
        pl(
            [(px, py), (px + w * 0.055, py - 3), (px + 3, py + b), (px - 4, py + b)],
            blend(roof, cap, r.random() * 0.45),
        )


def paving(y, h, lightness=0.5):
    for j in range(0, h, 7):
        x = -r.randrange(45)
        z = y + j
        while x < W:
            w = r.uniform(14, 60)
            c = blend(roof, cap, r.uniform(0.16, 0.54) * lightness)
            box(x, z, w - 1, 6, c)
            box(x, z, w * r.random(), 1, blend(c, cap, 0.29))
            x += w


def steps(x, y, w, h):
    for i in range(int(h / 4)):
        box(x - w * 0.5 - i * 0.6, y + i * 4, w + i * 1.2, 4, ink)
        box(x - w * 0.5 - i * 0.6, y + i * 4, w + i * 1.2, 2, cap)
        if i % 5 == 0:
            for side in (-1, 1):
                a = x + (w * 0.5 + i * 0.6) * side
                box(a, y + i * 4 - 8, 3, 10, wood)
                lamp(a + 1, y + i * 4 - 9, 2)


def compose(code, nightview=True, film=False):
    phase = (
        'night'
        if nightview
        else {'A': 'mist', 'B': 'dawn', 'C': 'dusk', 'D': 'day', 'E': 'dusk', 'F': 'dusk'}[code]
    )
    start(code, phase, 'winter' if nightview else 'spring', ord(code) * 100)
    peakworld()
    if night and code in 'CBF' and not film:
        burst(613 if code != 'B' else 337, 66, 49, 'ff9d53')
        burst(696 if code != 'B' else 270, 38, 24, 'f75460')
    if night and code in 'CE':
        lanternsky(27 if code == 'C' else 11)
    r.seed(ord(code) * 71)
    farbank({'A': 9, 'B': 78, 'C': 17, 'D': 26, 'E': 38, 'F': 46}[code])
    box(0, 258, W, 192, roof)
    if code == 'B':
        for x, z, w in [(146, 198, 165), (284, 243, 148), (553, 212, 218), (630, 269, 261)]:
            cliff(x, z + 41, w, 52)
            temple(x, z - 7, w * 0.48, 3)
            steps(x, z - 6, 16, 46)
        for k in range(10):
            ln([(188 + k, 203), (188 + k, 234), (181 + k, 266)], blend(cap, 'ccedff', r.uniform(0.14, 0.68)))
    if code == 'D':
        for u in (89, 233, 462, 625):
            home(u, 235, 119, 2, -1, False, True)
        for u in (55, 492):
            tree(u, 248, 150)
    if code == 'F':
        # 石巷从山脚连着下到水埠，不让一截台阶或灯独自悬在雾里。
        for j in range(28):
            z = 166 + 3 * j
            x = 356 + 13 * sin(j * 0.22)
            b = 11 + j * 0.8
            box(x - b * 0.5, z, b, 3, ink)
            box(x - b * 0.5, z, b, 1, blend(roof, cap, 0.6))
            if j % 6 == 0:
                for a in (-1, 1):
                    xx = x + a * b * 0.54
                    box(xx, z - 10, 2, 12, wood)
                    lamp(xx, z - 9, 1.5 + j * 0.032)
        cliff(512, 263, 205, 60)
        tower(505, 221, 0.97)
        steps(505, 220, 25, 41)
        for xx in [408, 614]:
            temple(xx, 230, 46, 2)
        wheel(277, 254, 17)
    if code == 'A':
        for x in (82, 167, 263, 445, 546, 626, 712):
            home(x, 260, 86, r.choice((1, 2)), 1, False, True)
        for x in (90, 282, 546, 639, 733):
            tree(x, 261, r.randrange(43, 96), True)
        temple(454, 226, 39, 4)
    if code == 'C':
        tower(400, 226, 1.01)
        steps(400, 227, 40, 28)
        for xx in (119, 255, 545, 681):
            temple(xx, 238, 90, 3)
        for x in (5, 235, 446, 681):
            festoon(x, 149, x + 105, 156, 26, 8, 3)
    if code == 'E':
        cliff(336, 265, 278, 63)
        tree(324, 233, 204, False, '427b84' if night else 'bd5268', True)
        steps(335, 232, 22, 33)
        temple(568, 221, 65, 3)
    lightpass()
    air(231, 98, '829bca' if night else 'f7d59e', 0.095)
    r.seed(1882)
    center = lambda y: {'A': 420, 'B': 383, 'C': 400, 'D': 361, 'E': 421, 'F': 362}[code] + (
        0 if code == 'C' else sin((y - 305) * 0.035) * 39 + sin((y - 332) * 0.021) * 22
    )
    radius = (
        lambda y: (y - 258) * ({'A': 1.37, 'B': 0.73, 'C': 1.09, 'D': 1.3, 'E': 1.45, 'F': 1.15}[code]) + 82
    )
    shinewater(257, 450, radius, center)
    if night:
        for i in (-56, -26, 21, 55):
            reflected(center(260) + i, 259, r.randrange(21, 64))
    if code == 'C':
        for j in range(9):
            z = 259 + j * 27
            wid = 43 + j * 7
            for sg in (-1, 1):
                u = 400 + sg * (98 + 31 * j)
                while -80 < u < 880:
                    home(u, z, wid, 2, -sg, j % 3 == 0)
                    u += sg * wid
        pl([(350, 247), (450, 247), (658, 450), (142, 450)], blend(roof, ink, 0.44))
        paving_mask = im.copy()
        paving(248, 202, 0.8)
        m = Image.new('L', (W, H))
        ImageDraw.Draw(m).polygon([(350, 247), (450, 247), (658, 450), (142, 450)], 255)
        setim(Image.composite(im, paving_mask, m))
        for j in range(49):
            y = 259 + j * 3.5
            person(400 + r.uniform(-1, 1) * (y - 145) * 0.44, y, 6 + (y - 255) * 0.072)
        for a in (-1, 1):
            for j in range(5):
                y = 260 + j * 42
                x = 400 + a * (y - 174) * 0.9
                temple(x, y, 55 + j * 13, 2)
                festoon(x, y - 48, x + 50 * a, y - 16, 6, 5, 3 + j * 0.6)
        for z in [250, 301, 364]:
            festoon(
                400 - (z - 179) * 0.97, z - 41, 400 + (z - 179) * 0.97, z - 41, 24, 13, 3 + (z - 230) * 0.026
            )
    else:
        for i in range(9):
            y = 265 + 27 * i
            w = 53 + i * 12
            for sg in (-1, 1):
                x = center(y) + sg * (radius(y) + w * 0.42)
                n = 0
                while -110 < x < 890:
                    if i == 0 and n > 2:
                        break
                    if (i + n) % 5 == 3:
                        tree(x, y, w * 0.87, code == 'A')
                    else:
                        home(
                            x,
                            y,
                            w * r.uniform(0.76, 1.04),
                            r.choice([1, 2, 2]),
                            -sg,
                            n % 4 == 2 and code != 'A',
                            code in 'AD',
                        )
                    if n == 0:
                        u = x - sg * w * 0.55
                        v = u - sg * 11
                        for j in range(6):
                            box(min(v, u) - 4, y - 3 + j * 2, 19, 2, ink)
                            box(min(v, u) - 4, y - 3 + j * 2, 19, 1, cap)
                        if i in (3, 5, 6):
                            person(u - 3 * sg, y - 3, w * 0.17)
                    if n == 0 and i < 6:
                        u = x - sg * w * 0.55
                        ln([(u, y), (u, y - w * 0.3)], ink, w * 0.028)
                        lamp(u, y - w * 0.3, w * 0.052)
                        if night:
                            reflected(u, y, 36 + i * 6)
                    x += sg * (w * 0.91)
                    n += 1
            lightpass()
        if code in 'AD':
            bridge(center(278), 281, 172, True)
        if code == 'D':
            for j in (0, 1):
                x = 398 + 100 * j
                y = 344 + j * 48
                boat(x, y, 134)
                pl(
                    [(x + 56, y - 10), (x + 83, y - 36), (x + 93, y - 25), (x + 79, y - 22), (x + 65, y - 5)],
                    'c44827',
                )
                for i in range(7):
                    person(x + i * 14 - 45, y - 15, 13, 'c04220')
                    ln([(x + i * 14 - 44, y - 20), (x + i * 14 - 58, y + 4)], 'd78842')
            tree(127, 357, 171)
        else:
            if code == 'B':
                bridge(351, 327, 259, True, True)
            elif code == 'E':
                bridge(425, 349, 341, True, True)
            else:
                bridge(393 if code == 'F' else 441, 346, 289 if code == 'F' else 318, True)
            for k in [] if film else [376, 421]:
                x = center(k) + (-1 if k == 376 else 1) * (0.44 * radius(k))
                boat(x, k, 26 + (k - 274) * 0.33)
                if night:
                    reflected(x + 10, k + 2, 24)
            if code == 'E':
                for j in range(43):
                    y = r.randint(361, 442)
                    x = center(y) + r.uniform(-0.76, 0.76) * radius(y)
                    box(x, y, 4, 1, 'ffdf98')
                    glow(x, y, 14, '47ffe2', 0.57)
    lightpass()
    if film:
        return finish()
    if code in 'ABF':
        for x, y in ((53, 484), (731, 478)):
            eave(x, y, 295, 94, 0.095)
            lamp(x - 83 if x > 400 else x + 94, y - 20, 10)
        if code == 'A':
            tree(27, 461, 203, True)
        if code == 'F':
            # 西端只露一道暖檐。正中的桥洞与灯楼不能被前景遮掉。
            ln([(-8, 0), (22, 17), (75, 23), (174, 2)], ink, 3)
            for a, z, k in [(16, 14, 18), (66, 22, 13), (113, 14, 10), (151, 7, 7)]:
                ln([(a, z), (a, z + 24)], wood, 2)
                lamp(a, z + 22, k)
            if night:
                sprinkle(288)
    elif code == 'E':
        for i in (-1, 1):
            leaves(400 + 376 * i, 453, 126, 118, '2e655e')
    elif code == 'D':
        temple(678, 476, 226, 2)
    else:
        festoon(-20, 287, 238, 327, 51, 6, 12)
        festoon(617, 319, 825, 258, 41, 6, 12)
    return finish()


if __name__ == '__main__':
    import sys

    OUT.mkdir(exist_ok=True)
    for code in sys.argv[1] if len(sys.argv) > 1 else 'ABCDEF':
        for nit in (True, False):
            a = compose(code, nit)
            a.save(OUT / f'{code}-{"night" if nit else "town"}.png')
