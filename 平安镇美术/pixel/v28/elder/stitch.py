"""按臂的弯势逐排织袖，袖口法线取自肘腕，非手掌。"""

from math import hypot

import numpy as np
from PIL import Image

from cloth import INK, REST, TRIM, Paper
from motion28 import key
from palm28 import palm

# 棉袄在肩峰、上臂、肘、下臂的明暗条带及肘下窝褶。
RED = [
    '#aaabbccddddeeeeddccbbba#',
    '#aabbcddeefffeedddccbbaa#',
    '#abccddeeeddddeeedcccbba#',
    '#abcddedddddddeeeddccbaa#',
    '#abbcdddddddeeeeddcccbaa#',
    '#aacccddcdddddeddcccbbba#',
    '#abccdddeeedddddcccbbbaa#',
    '#aabbccccddddccccbbbaaaa#',
    '#abbcdddddeeeedcccbbbaaa#',
    '#abbccdddddcccccbbbaaaak#',
]
FOLD = [
    '#aabccccddddddeedcccbbaa#',
    '#abbbbbbbbbccdddddcccbaa#',
    '#aabccddddddddcccccbbbaa#',
    '#abcddddeeeeedddccbbbaaa#',
    '#abccdddcccccccccbbbaaaa#',
    '#abcddddddeeeedddddccbaa#',
    '#aabcccccddddddddccbbbaa#',
]


def palette(rows):
    assert all(len(s) == 25 for s in rows)
    return np.array([[INK[c] for c in s] for s in rows], np.uint8)


UP = palette(RED)
LOW = palette(FOLD)
GOLD = palette(TRIM)


def tube(p, a, b, near, upper):
    # 两端截面内收、外侧多留两粒。弯肘朝外鼓，袖底朝下坠。
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    L = hypot(dx, dy)
    dx /= L
    dy /= L
    u, v = min(x, b[0]) - 24, min(y, b[1]) - 24
    j, i = np.mgrid[v : max(y, b[1]) + 24, u : max(x, b[0]) + 24]
    s = (i - x) * dx + (j - y) * dy
    t = (i - x) * dy - (j - y) * dx
    if upper:
        t -= 1.8 * np.sin(np.clip(s / L, 0, 1) * np.pi) * (1 if near else -1)
        width = np.interp(
            s,
            [-10, -9, -6, -2, 5, 15, 24, 29, 32, L + 4, L + 8, L + 11],
            [3, 6, 10, 12, 13, 12, 11, 12, 13, 12, 9, 4],
        ) - (0 if near else 2)
        m = (s >= -10) & (s <= L + 11) & (np.abs(t) <= width)
        z = np.interp(s + 0.012 * t * t, [-10, -5, -2, 6, 16, 23, 26, 29, 31, 33], np.arange(10))
        fabric = UP[
            np.rint(z).astype(int), np.clip(np.rint(12 + 12 * t / np.maximum(1, width)), 0, 24).astype(int)
        ]
        fabric[(s < -9) | (s > L + 10)] = INK['#']
    else:
        t -= np.clip(s / 14, 0, 1) * np.clip((L - s) / 15, 0, 1) * (-dx) * 2
        width = np.interp(s, [-11, -9, -5, -2, 3, 6, 9, 13, 16, L], [3, 7, 10, 12, 13, 12, 13, 13, 14, 14]) - (
            0 if near else 2
        )
        s = s + 0.012 * t * t - 0.07 * t
        m = (s >= -11) & (s <= L + 1) & (np.abs(t) <= width)
        h = np.clip(np.rint(12 + 12 * t / np.maximum(1, width)), 0, 24).astype(int)
        z = np.interp(s - 0.22 * t, [-11, -7, -3, 0, 2, 6, 12], np.arange(7))
        fabric = LOW[np.rint(z).astype(int), h]
        fabric[s < -10] = INK['b']
        fabric[(s < 1) & (h == 0)] = INK['a']
        cuff = s > L - 15
        fabric[cuff] = GOLD[np.clip(np.rint(s[cuff] - (L - 15)), 0, 15).astype(int), h[cuff]]
    fabric[~m] = 0
    tile = Image.fromarray(fabric)
    p.im.paste(tile, (u, v), tile)


def arm(p, f, r, near):
    def point(k):
        if near:
            k = 'near' + k.title()
        return r[k + 'X'] - r['hip'] + 120, r[k + 'Y'] - 152

    s, e, w = map(point, ['shoulder', 'elbow', 'wrist'])
    x, y = w
    p.dots(x - 2, y - 2, 'YZZUY/YUUUY/ZUUVY/ZUUUY/YUUUY')
    if near:
        # 手背入袖，手腕可向下松垂，不随肘同步翻转。
        (angle,) = key(
            f,
            [
                (0, -5),
                (18, 1),
                (29, 6),
                (39, -9),
                (44, -18),
                (53, -3),
                (64, -17),
                (77, -10),
                (89, -18),
                (100, -30),
                (110, -51),
                (119, -60),
                (130, -54),
                (141, -62),
                (155, -41),
                (172, -29),
                (186, -18),
                (196, -25),
                (200, -27),
            ],
        )
        hand = Paper()
        hand.dots(x - 6, y - 4, REST)
        im = hand.im.rotate(angle, center=w)
        p.im.paste(im, (0, 0), im)
    else:
        r['pose'] = palm(p, x, y, f)
    tube(p, s, e, near, True)
    tube(p, e, w, near, False)
    if near:
        p.dots(s[0] - 3, s[1] + 7, '..s...s/.tu..su/.tus.t./..tsrt/...ut/.us.tuu/sr...s')
