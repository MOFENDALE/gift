"""世界关节转 240 × 256，胸、胯、围裙分别记纵深与松量。"""

import numpy as np
from PIL import Image

from cloth import Paper, apron, chest, far_leg, hem, near_leg, rocking, shifts, thread
from countenance import portrait
from motion28 import key, pose
from stitch import arm

# 重心刹住后坠下的绣边比腰结晚到。先摆开、回摆、再下垂。
SKIRT = [
    (0, 0, 0),
    (15, -2, -1),
    (25, -3, -4),
    (32, -1, -7),
    (37, 2, -3),
    (43, -2, -7),
    (49, 2, 0),
    (55, -3, -7),
    (62, 1, -4),
    (66, 0, 2),
    (69, -1, 5),
    (75, -2, -1),
    (86, -3, -5),
    (94, 1, -2),
    (102, 2, 3),
    (111, -1, 0),
    (120, -2, -4),
    (129, 1, 1),
    (139, -2, -3),
    (145, 0, 1),
    (156, 0, 0),
    (170, -2, -2),
    (181, -7, -9),
    (188, -7, -14),
    (196, -3, -7),
    (200, -2, -2),
]


def trousers(p, r, n, leg):
    dx = r[n + 'X'] - r['hip'] + (31 if n == 'far' else -3)
    kx = r[n + 'KneeX'] - r['hip'] + (18 if n == 'far' else -12)
    roll = r[n + 'Roll']
    img = rocking(leg, roll) if roll else thread(leg)
    rise = r[n + 'Y'] - 151 - img.getbbox()[3]
    shifts(
        p.im,
        img,
        [
            (148, (-12 if n == "near" else 0, rise)),
            (167, ((kx - 6) // 2, rise)),
            (178, (round(kx * 0.89), rise)),
            (185, (kx, rise)),
            (191, (round(0.84 * kx + 0.16 * dx), rise)),
            (207, (round(0.75 * dx + 0.25 * kx), rise)),
            (215, (dx, rise)),
            (244, (dx, rise)),
        ],
    )


Y, X = np.mgrid[48:220, 25:185]


def fabric(p, r):
    k = r['sink']
    bank = r['bank']
    yaw = r['yaw']
    bow = r['bow']
    lean = r['lean']
    belt, skirt = r['knot'], r['swing']

    def sample(src, u, v):
        rgba = np.asarray(src)[np.rint(v).astype(int), np.rint(u).astype(int)]
        layer = Image.fromarray(rgba)
        p.im.paste(layer, (25, 48), layer)

    fall = np.clip((Y - 130 - k) / 73, 0, 1)
    sample(thread(hem), X - 0.55 * belt * (1 - fall) - 0.25 * skirt * fall, Y - 10 - k * (1 - 0.5 * fall))
    high = np.clip((133 + k - Y) / (47 - bow), 0, 1)
    # 外肩缩进，胸前盘扣向背侧绕，弯腰时胸腹压短，胁下余量让给后背。
    mid = 117 + lean * high + belt * (1 - high)
    u = 117 + (X - mid) * (1 + 0.018 * yaw) + np.clip((142 - X + lean) / 30, 0, 1) * yaw * 0.5 * high
    v = Y - k - bow * high - (X - mid) * ((bank * 0.034 - bow * 0.029) * high + bank * 0.038 * (1 - high))
    sample(chest(), u, v)
    if bow:
        # 腰背折入腰带，转向外侧的明线要在臀缝处合拢。
        y = 129 + k
        x = 136 + belt
        for j, c in enumerate('abcba#'):
            p.silk(c, x - 11 + j, y - 6, x - 3 + j, y - 2, x + 2 + j, y + 3, x + 6 + j, y + 10, x + 10 + j, y + 22)
    drift = belt + (skirt - belt) * fall**1.6
    u = 111 + (X - 111 - drift) * (1 + 0.014 * yaw - 0.035 * fall * np.sin(3 * fall))
    v = Y - 10 - k * (1 - 0.6 * fall) - ((X - 112 - drift) / 30) * (bank * (1 - fall) - 0.22 * skirt * fall)
    sample(thread(apron), u, v)


def actor(f):
    r = {'frame': f, **pose(f)}
    r['knot'], r['swing'] = key(f, SKIRT)
    p = Paper()
    trousers(p, r, 'far', far_leg)
    trousers(p, r, 'near', near_leg)
    arm(p, f, r, False)
    fabric(p, r)
    arm(p, f, r, True)
    face = portrait(f, r)
    p.im.paste(face, (r['headX'] - r['hip'] + 11, r['headY'] - 206), face)
    r['margin'] = p.im.getbbox()[0] + r['hip'] - 120 - r['edge']
    return p.im, r
