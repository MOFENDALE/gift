"""阿禾 · 领襟、摆线和两腿都沿本张姿态画。只有头部、字绣、小手取 model A。"""

import sys
from functools import lru_cache
from math import hypot
from pathlib import Path

from PIL import Image, ImageDraw

from .keys import SIZE, pt, sample

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from v30.hand import hand
from v30.model import BLOOM, LEAF, PAL, TOGGLE, head, stamp

sys.path.pop(0)


def mix(s, e, t):
    return tuple(round(a * (1 - t) + b * t) for a, b in zip(s, e))


def edge(s, e, profile):
    x, y = s
    dx = e[0] - x
    dy = e[1] - y
    n = hypot(dx, dy)
    return [
        (round(x + t * dx + r * dy / n), round(y + t * dy - r * dx / n))
        for t, r in profile
    ]


def poly(im, c, pts, border=None):
    ImageDraw.Draw(im).polygon(pts, PAL[c], PAL[border] if border else None)


def stroke(im, c, pts, w=1):
    ImageDraw.Draw(im).line(pts, PAL[c], w)


def oval(im, c, z, rx, ry):
    ImageDraw.Draw(im).ellipse((pt(z, -rx, -ry), pt(z, rx, ry)), PAL[c])


def boots(im, foot, angle, near):
    # 提跟时趾定，脚跟落下才压平鞋底。
    def loc(u, v):
        return pt(
            foot,
            u,
            v + round(angle * (u - 11) / 17)
            if angle >= 0
            else v + round(angle * (u + 6) / 17),
        )

    def coords(*points):
        return [loc(*q) for q in points]

    poly(
        im,
        "q",
        coords(
            (-7, -11),
            (3, -10),
            (5, -8),
            (11, -6),
            (13, -3),
            (12, -1),
            (11, 0),
            (-5, 0),
            (-8, -2),
        ),
        "k",
    )
    poly(im, "r", coords((-6, -8), (1, -9), (9, -5), (10, -3), (-5, -3)))
    stroke(im, "y" if near else "g", coords((-6, -3), (-4, -2), (11, -2)))
    stroke(im, "f", coords((3, -2), (9, -2)))
    stamp(im, *loc(-3, -10), "..amvma/.mmcfca/mcfhfyc/rcyfccr/arr..rr")


def trousers(im, p, near):
    # 裤筒随蹬地在胫前拉开，膝窝处留小折；裆部由袄摆遮。
    h = pt(p.hip, -7 if near else 7, -1)
    k = p.knee if near else p.farKnee
    toe = pt(p.near, 0, -p.step) if near else pt(p.far, 0, -p.lift)
    angle = p.heel if near else p.pitch
    foot = pt(toe, 1, -10 - max(0, angle))

    def up(*args):
        return edge(h, k, args)

    def low(*args):
        return edge(k, foot, args)

    shade, light, high = ("e", "F", "G") if near else ("A", "e", "F")
    outline = (
        up((0, -12), (0.45, -12), (0.88, -10))
        + low(
            (0.16, -10),
            (0.34, -8),
            (0.7, -9),
            (1, -7),
            (1, 6),
            (0.53, 9),
            (0.21, 10),
            (0.01, 10),
        )
        + up((0.83, 10), (0.63, 12), (0, 12))
    )
    poly(im, shade, outline, "k")
    poly(
        im,
        light,
        up((0.04, -9), (0.53, -9), (0.95, -5))
        + low((0.5, -6), (0.85, -4), (0.89, 1), (0.37, 6), (0.01, 7))
        + up((0.6, 6), (0.1, 3)),
    )
    poly(im, high, up((0.4, -5), (0.96, -1), (0.91, 5), (0.71, 6), (0.55, -1)))
    poly(im, shade, [pt(k, -8, -3), pt(k, 2, -1), pt(k, 6, 3), pt(k, -3, 0)])
    stroke(im, high, low((0.09, -4), (0.3, -2), (0.64, -3)))
    stroke(im, shade, low((0.55, 6), (0.74, 0), (0.78, -4)))
    for y, c in [(-4, "A"), (-3, "T"), (-1, "y"), (0, "q")]:
        stroke(im, c, [pt(foot, -7, y), pt(foot, 6, y)], 2)
    stamp(im, *pt(foot, -5, -4), "JTTTJTTTJH/THTyfyHTTT/JDTTyTDTJT")
    boots(im, toe, angle, near)


def coat(im, p):
    # 四个断面独立。背面让开远手，裾前半在抬膝上鼓起；收势裾稍后摆回。
    h, w, c, n = p.hip, p.waist, p.chest, p.neck
    twist, bias, pend = sample(
        [
            (0, 0, 0, 0),
            (19, 0.37, 2, -1),
            (31, 0.6, 6, -2),
            (42, 0.83, 9, -3),
            (55, 1, 9, -3),
            (64, 0.88, 8, -1),
            (79, 0.97, 8, -2),
            (102, 1, 8, -1),
            (121, 0.94, 7, -3),
            (137, 0.93, 9, -1),
            (152, 0.76, 7, -2),
            (164, 0.42, 4, 2),
            (171, 0, 1, 2),
            (179, 0.1, 0, 0),
        ],
        p.frame,
    )
    hem = pt(h, round(pend), 14)

    def rim(t, dy=0):
        return pt(
            hem,
            round(t * (28 - 3 * twist) - min(0, t) * 5 * twist),
            round(
                -4 * t * t
                + abs(t) * bias * 0.08
                + max(0, t) * bias * 0.34
                - max(0, t) * p.lift * 0.85
            )
            + dy,
        )

    def row(dy, lo=-12, hi=12):
        return [rim(t / 12, dy) for t in range(lo, hi + 1)]

    back = [
        pt(h, -23 + round(twist * 4), 2),
        pt(w, -20, 4),
        pt(c, -20, 6),
        pt(c, -17, -4),
        pt(n, -10, 1),
    ]
    front = [pt(n, 13, 4), pt(c, 19, -3), pt(c, 20, 5), pt(w, 17, 4), pt(h, 23, 3)]
    poly(im, "a", back + front + row(-4)[::-1], "q")
    poly(
        im,
        "r",
        [
            pt(h, -20, 4),
            pt(w, -17),
            pt(c, -17, 7),
            pt(c, -14, -2),
            pt(n, -6, 4),
            pt(c, 15, -5),
            pt(c, 14, 4),
            pt(w, 12, 6),
            pt(h, 18, 2),
        ]
        + row(-5, -10, 9)[::-1],
    )
    poly(
        im,
        "m",
        [
            pt(h, -13, 1),
            pt(w, -12),
            pt(c, -10, -4),
            pt(c, 9, -3),
            pt(c, 13, 3),
            pt(w, 9, 7),
            pt(h, 13, 1),
        ]
        + row(-6, -6, 6)[::-1],
    )
    poly(
        im, "c", [pt(c, -12, 2), pt(c, 3, -6), pt(c, 8, 4), pt(w, 7, -4), pt(w, -4, -2)]
    )
    poly(im, "r", [pt(w, -14, 2), pt(w, 7, 1), pt(w, -7, 6), pt(h, -3, -2)])
    stroke(im, "c", [pt(w, -8, 4), pt(w, 0, 3), pt(w, 7, 6)])
    stroke(im, "a", [pt(h, -21, 4), pt(h, -15, -1), pt(h, -9, -4)])
    stroke(im, "c", [pt(h, -13, 3), pt(h, -1, -1), pt(h, 7, -6)])
    off = round(5 * twist)
    # 斜襟从喉下走到靠远侧的三粒盘扣。
    seam = [
        pt(n, 1, 9),
        pt(c, 10 + off, 1),
        pt(w, 10 + off, 1),
        pt(h, 12 + off),
        rim(0.49 + twist * 0.22, -7),
    ]
    for colour, width in [("a", 4), ("y", 2), ("f", 1)]:
        stroke(im, colour, seam, width)
    for point in seam[1:4]:
        stamp(im, *pt(point, -5, -1), TOGGLE)
    branch = pt(h, -10 + off, -5)
    stroke(im, "g", [pt(branch, -8, 8), branch, pt(branch, 2, -4), pt(branch, 6, -8)])
    stamp(im, *pt(branch, -6, -2), LEAF)
    stamp(im, *pt(branch, 0, -10), BLOOM)
    stamp(im, *pt(branch, -9, 1), BLOOM)
    for y0, y1, c0 in [
        (-13, 1, "q"),
        (-12, 0, "d"),
        (-12, -1, "w"),
        (-12, -2, "L"),
        (-12, -5, "g"),
        (-12, -6, "y"),
        (-12, -7, "T"),
        (-12, -10, "g"),
        (-12, -11, "f"),
    ]:
        poly(im, c0, row(y0) + row(y1)[::-1])
    for j in range(-10, 11, 3):
        stamp(im, *rim(j / 12, -10), "fy/yh/.y")
    # 白领绒下方留一段金扣和玉心。
    collar = [pt(n, -15, 4), pt(n, -6, 7), pt(n, 3 + off, 10), pt(n, 12, 7)]
    for colour, width in [("q", 10), ("w", 8), ("L", 6)]:
        stroke(im, colour, collar, width)
    for i in range(6):
        dot = pt(n, -12 + 4 * i, 3 + i // 2 + int(i > 2))
        oval(im, "w", pt(dot, 0, 3), 4, 4)
        oval(im, "L", dot, 4, 4)
        stroke(im, "d", [pt(dot, -3, 5), pt(dot, -1, 7)])
    stamp(im, *pt(collar[2], -3, -2), "..ggy/.fyfyy/gyJHTyg/.gfJyg/..yy")


def sleeve(im, p, near):
    if near:
        s, e, w = p.shoulder, p.elbow, p.wrist
        tint, light, mid, dark = "v", "c", "m", "r"
    else:
        s, e, w = p.back, p.free, p.palm
        tint, light, mid, dark = "m", "r", "r", "a"

    def upper(*args):
        return edge(s, e, args)

    def lower(*args):
        return edge(e, w, args)

    # 上臂内缘收紧，肘弯处的棉絮堆向外侧；袖口略张，腕从里面探出。
    poly(
        im,
        dark,
        upper(
            (-0.32, -4),
            (-0.34, 3),
            (-0.12, 8),
            (0.25, 10),
            (0.67, 9),
            (1, 7),
            (1.18, 4),
            (1.18, -6),
            (0.82, -9),
            (0.48, -9),
            (0.27, -10),
            (-0.13, -8),
        ),
        "q",
    )
    poly(
        im,
        mid,
        upper(
            (-0.24, -4),
            (-0.29, 3),
            (-0.05, 7),
            (0.38, 8),
            (0.77, 7),
            (0.98, 4),
            (0.72, -4),
            (0.4, -8),
            (0.03, -7),
        ),
    )
    poly(
        im,
        light,
        upper((-0.24, 2), (-0.02, 6), (0.5, 5), (0.69, 1), (0.38, -2), (0.02, -4)),
    )
    stroke(im, tint, upper((-0.18, 3), (-0.03, 6), (0.23, 7), (0.34, 6)))
    poly(
        im,
        dark,
        lower(
            (-0.18, -5),
            (-0.16, 5),
            (0.09, 8),
            (0.48, 7),
            (0.88, 8),
            (0.98, 7),
            (0.98, -7),
            (0.82, -8),
            (0.3, -7),
            (0.13, -9),
        ),
        "q",
    )
    oval(im, dark, e, 7, 7)
    poly(
        im,
        mid,
        lower(
            (-0.17, 2),
            (0.07, 6),
            (0.33, 5),
            (0.9, 7),
            (0.9, -6),
            (0.12, -5),
            (-0.17, -1),
        ),
    )
    poly(
        im,
        light,
        lower(
            (-0.07, 1), (0.11, 5), (0.4, 4), (0.8, 5), (0.6, -1), (0.32, -3), (0.25, 2)
        ),
    )
    stroke(im, dark, lower((0.03, 6), (0.26, 1), (0.28, -4)))
    stroke(im, tint, lower((0.13, 6), (0.28, 4), (0.52, 4)))
    stroke(im, "a", upper((0.53, -7), (0.68, -2), (0.71, 4)))
    if near:
        stamp(im, *pt(mix(s, e, 0.18), -3, -4), BLOOM)
        stroke(im, "c", upper((0.36, 0), (0.56, 4), (0.66, 4)))
    # 滚边由袖轴的法向落点，不随上臂变形。
    n = hypot(w[0] - e[0], w[1] - e[1])

    def cuff(k):
        return lower(
            *[
                (1 + (k + v) / n, r)
                for r, v in [(-8, -1), (-6, 0), (-1, 1), (5, 0), (8, -1)]
            ]
        )

    poly(im, "T", cuff(-7) + cuff(0)[::-1], "q")
    for k, col in [
        (-6, "g"),
        (-5, "y"),
        (-4, "D"),
        (-3, "T"),
        (-2, "J"),
        (-1, "y"),
        (0, "g"),
    ]:
        stroke(im, col, cuff(k))
    stroke(im, "f", cuff(-1)[1:-1])
    stroke(im, "H", cuff(-2)[1:3])
    stamp(im, *pt(cuff(-4)[2], -2, -1), ".y./yhy/.f.")


def at(f, keys):
    return next(k for start, k in reversed(keys) if f >= start)


def face(p):
    f = p.frame
    moods = [
        (0, "rest"),
        (12, "curious"),
        (26, "rest"),
        (43, "curious"),
        (60, "shy"),
        (74, "curious"),
        (94, "surprise"),
        (111, "happy"),
        (122, "curious"),
        (137, "laugh"),
        (148, "happy"),
        (159, "curious"),
        (169, "laugh"),
        (178, "happy"),
    ]
    brow = at(f, moods)
    finish = brow
    alpha = 0
    for end, k in moods[1:]:
        if end - 8 < f < end:
            finish = k
            alpha = (f + 8 - end) / 8
    # 手先停，目光从掌心移回眼睛。小髻的红珠比身子晚到两三格。
    yaw, tilt = map(
        round,
        sample(
            [
                (0, 5, 0),
                (8, 5, 0),
                (16, 6, 2),
                (25, 6, 6),
                (38, 7, 3),
                (45, 7, 0),
                (54, 8, 2),
                (62, 7, 5),
                (73, 7, 1),
                (83, 8, -3),
                (90, 8, -2),
                (100, 7, 3),
                (107, 7, 5),
                (114, 7, 0),
                (121, 8, -5),
                (127, 8, -5),
                (136, 7, 4),
                (142, 7, 3),
                (149, 7, -1),
                (159, 6, 6),
                (170, 4, -4),
                (179, 5, -2),
            ],
            f,
        ),
    )
    up = at(
        f,
        [
            (0, 0),
            (6, 1),
            (14, -1),
            (20, -2),
            (29, 0),
            (37, 1),
            (51, 0),
            (57, -2),
            (69, 0),
            (71, 2),
            (86, 1),
            (92, -1),
            (95, -2),
            (110, -1),
            (115, 1),
            (121, 2),
            (132, 0),
            (152, -2),
            (160, 0),
            (165, 2),
            (176, 1),
        ],
    )
    blink = max(0, 3 - min(abs(f - k) for k in (19, 63, 103, 158)))
    # 先提口角和下睑，留一拍半睑再弯成笑眼。
    if f in (163, 164):
        brow, alpha, blink = "happy", 0.4, f - 163
    swing = round(
        sample(
            [
                (0, 0),
                (13, 0),
                (20, -2),
                (27, 1),
                (34, -2),
                (39, 2),
                (48, 0),
                (56, -1),
                (62, 2),
                (67, 0),
                (86, -1),
                (94, -1),
                (102, 2),
                (109, 0),
                (117, -2),
                (124, 2),
                (130, 0),
                (136, 1),
                (149, -1),
                (156, -2),
                (166, 2),
                (174, -1),
                (179, 0),
            ],
            f,
        )[0]
    )
    gaze = at(
        f,
        [
            (0, 1),
            (5, 2),
            (16, 1),
            (28, 2),
            (57, 1),
            (69, 2),
            (94, 1),
            (112, 2),
            (155, 1),
            (164, 2),
        ],
    )
    drawing = head(
        "A",
        yaw=yaw,
        mood=brow,
        gaze=gaze,
        up=up,
        blink=blink,
        swing=swing,
        tilt=tilt,
        to=finish,
        mix=alpha,
    )

    if f == 164:
        # 笑起来时下睑先拱起；内眦仍留一点眼白，下一格才合拢。
        stamp(drawing, 62, 54, "VVVkkkkVVV/VkkbbbbkkV/bkLLbbbkXk/VVYYVYVVVV/VVVVVVVVVV")
        stamp(drawing, 78, 54, "VVkkV/Vkbbk/kbbbk/VYYVV/VVVVV/VVVVV")
    return drawing


def pose_hand(f):
    name = at(
        f,
        [
            (0, "rest"),
            (11, "half"),
            (16, "lift"),
            (23, "test"),
            (29, "level"),
            (34, "test"),
            (43, "reach"),
            (49, "open"),
            (57, "reach"),
            (90, "touch"),
            (94, "stroke"),
            (99, "give"),
            (109, "rub"),
            (126, "give"),
            (131, "stroke"),
            (136, "rub"),
            (141, "ease"),
            (148, "back"),
            (153, "retreat"),
            (162, "fist"),
        ],
    )
    angle = round(
        sample(
            [
                (0, 12),
                (10, 12),
                (15, 18),
                (16, -14),
                (21, 10),
                (23, 0),
                (29, 12),
                (35, 5),
                (50, 18),
                (55, 20),
                (62, 14),
                (74, 18),
                (90, 18),
                (102, 15),
                (119, 27),
                (125, 26),
                (135, 16),
                (146, 18),
                (155, 24),
                (161, 33),
                (162, 132),
                (168, 150),
                (179, 138),
            ],
            f,
        )[0]
    )
    return name, angle


@lru_cache(None)
def palm(name, angle):
    return hand(name).rotate(angle, center=(24, 24))


def layers(p):
    a = Image.new("RGBA", SIZE)
    trousers(a, p, False)
    trousers(a, p, True)
    q = round(
        sample(
            [
                (0, 8),
                (16, 0),
                (30, -14),
                (46, -14),
                (60, 0),
                (76, 9),
                (100, 2),
                (123, 7),
                (146, 1),
                (160, 11),
                (171, 3),
                (179, -2),
            ],
            p.frame,
        )[0]
    )
    # 远臂经过身后时，四指收进小拳，避免从裾下伸出。
    key = at(
        p.frame,
        [
            (0, "far"),
            (17, "loose"),
            (18, "fist"),
            (19, "hide"),
            (33, "fist"),
            (34, "loose"),
            (35, "far"),
            (149, "loose"),
            (150, "fist"),
            (151, "hide"),
            (161, "fist"),
            (162, "loose"),
            (163, "far"),
        ],
    )
    a.alpha_composite(palm(key, q), pt(p.palm, -24, -24))
    sleeve(a, p, False)
    coat(a, p)
    hand_layer = Image.new("RGBA", SIZE)
    hand_layer.alpha_composite(palm(*pose_hand(p.frame)), pt(p.wrist, -24, -24))
    front = Image.new("RGBA", SIZE)
    sleeve(front, p, True)
    front.alpha_composite(face(p), pt(p.neck, -64, -66))
    hand_layer.paste((0, 0, 0, 0), (0, 0, *SIZE), front)
    a.alpha_composite(hand_layer)
    a.alpha_composite(front)
    return a, hand_layer


def render(p):
    return layers(p)[0]
