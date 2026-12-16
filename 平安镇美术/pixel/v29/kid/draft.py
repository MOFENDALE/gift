"""叠骨的基础体块，近暖远冷；橙线串联脊柱、重心侧髋与支撑腿。"""

from PIL import Image, ImageDraw

from .acting import track
from .timing import RELEASE

DARK = "#302e47"
GOLD = "#ffd27a"


def draft(p):
    im = Image.new("RGBA", (240, 256))
    d = ImageDraw.Draw(im)

    def dot(a, r, h, c, edge=None):
        x, y = a
        d.ellipse((120 + x - r, y - h, 120 + x + r, y + h), c, edge)

    def line(seq, c=DARK, n=1):
        d.line([(120 + x, y) for x, y in seq], c, n)

    def mass(a, b, r, w, color):
        for i in range(21):
            x, y, size = track(i, [(0, *a, r), (20, *b, w)])
            dot((x, y), size, size, color)

    def limb(path, rs, side):
        cols = (
            ("#c0b0d6", "#f3d2c1", "#bea2d0")
            if side < 0
            else ("#636da5", "#aba4cf", "#9783bb")
        )
        for a, b, r, w, col in zip(path, path[1:], rs, rs[1:], cols):
            mass(a, b, r, w, col)
        line(path)
        for a in path:
            dot(a, 2, 2, GOLD, DARK)

    loaded = []
    for side in (1, -1):
        hip, k, (x, y) = p.joint(side)
        _, _, lift, shape = p.far if side > 0 else p.near
        ankle = (x, y - 9)
        toe = (x + 10, y - 5 * (shape == "heel") - 1)
        heel = (x - 5, y - 5 * (shape == "toe") - 3 * (shape == "roll") - 1)
        d.polygon(
            [
                (120 + u, v)
                for u, v in [
                    (heel[0] - 1, heel[1]),
                    (x - 5, y - 9),
                    (x + 1, y - 11),
                    (x + 10, toe[1] - 5),
                    toe,
                    heel,
                ]
            ],
            "#9582ab" if side > 0 else "#c5b2d5",
            DARK,
        )
        limb([hip, k, ankle], [9, 7, 5], side)
        line([ankle, heel, toe])
        dot(toe, 1, 1, GOLD)
        if not lift:
            loaded.append([hip, k, ankle])
            line(
                [
                    (heel[0] if shape not in ("toe", "roll") else x + 3, y),
                    (x + 2 if shape == "heel" else toe[0], y),
                ],
                GOLD,
                2,
            )

    def arm(side):
        s = p.shoulder(side)
        blade = (round((p.chest + s[0]) * 0.5), s[1] + 3)
        elbow, wrist = (p.pull, p.left) if side < 0 else (p.elbow, p.wrist)
        pts = [s, elbow, wrist]
        if side > 0 or p.f >= RELEASE:
            tip = (
                track(
                    p.f,
                    [
                        (0, 0, 9),
                        (125, 0, 9),
                        (136, 10, 0),
                        (145, 16, -4),
                        (195, 16, -4),
                        (218, 0, 8),
                        (352, 0, 8),
                        (383, 15, 3),
                        (399, 16, 2),
                        (461, 16, 2),
                        (483, 0, 8),
                    ],
                )
                if side > 0
                else (7, 8)
                if 366 <= p.f <= 470
                else (-3, 8)
            )
            pts.append(
                p.tip if side > 0 and p.tip else (wrist[0] + tip[0], wrist[1] + tip[1])
            )
        mass(blade, s, 6, 7, "#9984a9")
        limb(pts, [7, 6, 4, 3], side)
        line([blade, s])
        dot(blade, 2, 2, "#9ed1ff")

    arm(1)
    hip = (p.hip, 178 + p.drop)
    waist = (round(0.66 * p.hip + 0.34 * p.chest), 164 + p.drop)
    lower = (round(0.3 * p.hip + 0.7 * p.chest), 154 + p.drop)
    upper = (p.chest, 145 + p.drop)
    neck = (p.chest, 132 + p.drop)
    collar = (p.chest, 138 + p.drop)
    head = (p.hx, 113 + p.hy)
    mass(hip, waist, 14, 11, "#5195a9")
    mass(waist, lower, 11, 13, "#75b8bf")
    mass(lower, upper, 13, 14, "#98d4ce")
    mass(upper, collar, 14, 10, "#a8e0df")
    mass(collar, head, 6, 6, "#efa08b")
    for a, b in [(waist, 10), (lower, 12), (hip, 13)]:
        x, y = a
        line([(x - b, y), (x + p.twist, y + 3), (x + b, y)], DARK)
    arm(-1)
    line([p.shoulder(-1), collar, p.shoulder(1)], "#98d9ee", 2)
    line([p.joint(-1)[0], p.joint(1)[0]])
    dot(head, 21, 21, "#efad98", DARK)
    cx, cy = head
    eye = (cx + 2 * p.yaw, cy + 5 - p.up)
    line([(cx - 15, eye[1] + p.up), (cx + 15, eye[1] - p.up)], DARK)
    line([(cx + p.yaw, cy - 19), eye, (cx + 2 * p.yaw, cy + 19)])
    dot(eye, 2, 2, GOLD)
    support = min(loaded, key=lambda a: abs(a[-1][0] - p.hip))
    spine = [head, neck, collar, upper, lower, waist, hip]
    line(spine + support, "#fa7552", 2)
    for a in spine[1:]:
        dot(a, 2, 2, GOLD, DARK)
    return im
