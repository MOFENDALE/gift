"""鞋轴始终记在地上。换重后才起后跟，反走先收趾。"""

from math import pi, sin

from v26.he.legs import FLAT, HEEL, ROLL, TOE

from .body import leg

# 每次离地、着地、世界鞋轴、鞋底、离地量。收脚短步和长步分开。
NEAR = [
    (-1, 0, 281, 391, 0),
    (1, 14, 319, 391, 11),
    (29, 42, 357, 391, 11),
    (57, 70, 395, 391, 11),
    (85, 98, 434, 391, 12),
    (111, 116, 441, 391, 5),
    (264, 272, 428, 390, 7),
    (283, 291, 368, 387, 11),
    (300, 307, 326, 383, 9),
    (324, 332, 310, 383, 7),
    (342, 350, 265, 383, 10),
    (359, 366, 270, 400, 8),
    (378, 389, 289, 400, 8),
]
FAR = [
    (-1, 0, 300, 387, 0),
    (15, 28, 338, 387, 11),
    (43, 56, 376, 387, 11),
    (71, 84, 414, 387, 11),
    (99, 110, 465, 387, 13),
    (273, 282, 395, 382, 11),
    (292, 299, 349, 378, 10),
    (308, 315, 346, 378, 4),
    (333, 341, 284, 378, 10),
    (351, 358, 285, 387, 6),
    (367, 377, 309, 395, 10),
]
SHOES = {"flat": FLAT, "toe": TOE, "roll": ROLL, "heel": HEEL}


def foot(f, steps):
    px, py = steps[0][2:4]
    for start, end, x, y, h in steps[1:]:
        if f <= start:
            break
        if f < end:
            r = (f - start) / (end - start)
            t = r * r * (3 - 2 * r)
            lift = round(h * sin(pi * r))
            shape = (
                "toe"
                if r < 0.34
                else "roll"
                if r < 0.62
                else "flat"
                if r < 0.85
                else "heel"
            )
            if x < px:
                shape = {"toe": "heel", "heel": "toe"}.get(shape, shape)
            return (
                round(px + t * (x - px)),
                round(py + t * (y - py)) - lift,
                lift,
                shape,
            )
        px, py = x, y
    return px, py, 0, "flat"


def trousers(im, x, y, hip, bob, feet):
    for far, (fx, fy, lift, shape) in enumerate(feet):
        u, v = fx - x, fy - y + 240
        h = hip + (-8 if far else 8)
        k = round(h * 0.50 + u * 0.50) + 2 + round(lift * 0.65)
        ky = min(v - 19, 206 + bob - lift // 2)
        im.alpha_composite(leg((h, 181 + bob), (k, ky), (u, v), SHOES[shape], not far))
