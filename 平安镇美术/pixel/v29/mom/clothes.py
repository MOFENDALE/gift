"""冬青夹袄与靛蓝裙。领口、襟线、侧缝、袖褶和靴分别随关节改变投影。"""

from math import cos, hypot, radians, sin

from v27.mom import ink
from v28.palm import hand
from v29.palm import hand as hands

from .draft import band, oval
from .pose import add, mix


def stroke(d, c, pts, w=1):
    d.line(pts, ink[c], w)


def patch(d, c, pts, border=None):
    d.polygon(pts, ink[c], ink[border] if border else None)


def motif(d, xy, code):
    for j, row in enumerate(code.split("/")):
        for i, c in enumerate(row):
            if c != ".":
                d.point(add(xy, i, j), ink[c])


def flower(d, xy, shade=False):
    a, b, c = "234" if shade else "ceg"
    for x, y in [(-2, -1), (0, -2), (2, 0), (1, 2), (-1, 1)]:
        oval(d, add(xy, x, y), 1, 1, ink[b])
        d.point(add(xy, x, y), ink[c])
    d.point(xy, ink[a])
    if not shade:
        motif(d, add(xy, -2, -1), "..w./.gba/..cg")


def boot(d, z, far):
    x, y = z.foot.sole
    s = sin(radians(z.foot.yaw))
    c = cos(radians(z.foot.yaw))
    pitch = round(z.foot.pitch * (0.35 + 0.65 * abs(s)))
    # 裤腿前后褶、后跟与鞋掌是独立的承力面。
    a = z.ankle
    patch(
        d,
        "0",
        band(
            z.knee,
            a,
            [
                (0, -9),
                (0.3, -10),
                (0.78, -8),
                (0.99, -7),
                (1, 7),
                (0.81, 7),
                (0.55, 10),
                (0, 8),
            ],
        ),
        "#",
    )
    patch(
        d,
        "1",
        band(
            z.knee, a, [(0.12, -6), (0.8, -6), (0.96, 1), (0.8, 4), (0.6, 1), (0.38, 5)]
        ),
    )
    if not far:
        stroke(
            d, "2", band(z.knee, a, [(0.46, -3), (0.76, -3), (0.83, 2), (0.85, -3)]), 2
        )
    back = (x - round(s * 4), y + min(0, pitch))
    tip = (x + round(s * 13), y - max(0, pitch))
    l, r = sorted((tip, back))
    toe = add(tip, 0, -6 if c > 0 else -4)
    patch(
        d,
        "A" if far else "B",
        [
            add(l, -4, 0),
            add(l, -5, -3),
            add(l, -3, -7),
            add(a, -6, -3),
            add(a, 5, -4),
            add(r, 4, -7),
            add(r, 5, -3),
            add(r, 4, 0),
        ],
        "#",
    )
    if c > -0.7:
        stroke(
            d, "C" if far else "F", [add(a, -3, -1), add(toe, -1, 0), add(toe, 3, 0)], 2
        )
        stroke(
            d,
            "c" if far else "g",
            [add(toe, -3, 1), add(toe, -1, -1), add(toe, 1, 1), add(toe, 3, 0)],
        )
    stroke(d, "2" if far else "E", [add(a, -4, -1), add(a, -2, -4), add(a, 3, -3)])
    stroke(
        d,
        "b" if far else "e",
        [add(l, -3, -2), add(l, 0, -1), add(r, 2, -1), add(r, 4, -2)],
    )
    stroke(d, "#", [add(l, -4, 0), add(r, 4, 0)])
    contact = tip if pitch < 0 else back
    stroke(d, "#", [add(contact, -3, 0), add(contact, 3, 0)])


def skirt(d, p):
    s = sin(radians(p.hip_angle))
    c = cos(radians(p.hip_angle))
    hip = p.pelvis
    span = abs(p.legs[1].knee[0] - p.legs[0].knee[0])
    width = round(38 + span * 0.19)
    center = mix(p.legs[0].knee, p.legs[1].knee, 0.5)[0] - round(s * 5) + p.hem
    a, b = sorted(p.legs, key=lambda z: z.knee[0])
    _x, y = p.root

    def tuck(t, k):
        xx = center + width * t
        lift = max(z.foot.lift * max(0, 1 - abs(xx - z.knee[0]) / 34) for z in (a, b))
        return (
            round(hip[0] + (center - hip[0]) * k + t * (24 + (width - 24) * k)),
            round(
                hip[1] + (y - 23 - hip[1]) * k + (4 - 6 * t * t - lift * 0.56) * k**2
            ),
        )

    # 裙褶沿髋绕身滚；承重膝顶出一小处，不能抬整片裙。
    def edge(k):
        return [tuck(i / 16, k) for i in range(-16, 17)]

    patch(d, "0", [tuck(-1, 0), tuck(1, 0)] + edge(1)[::-1], "#")
    for j in range(-3, 4):
        t = (j + s * 0.55 + c * 0.12) * 0.265
        if abs(t) > 0.89:
            continue
        patch(
            d,
            "1",
            [
                tuck(t - 0.06, 0.08),
                tuck(t + 0.04, 0.24),
                tuck(t + 0.09, 0.96),
                tuck(t - 0.1, 0.96),
            ],
        )
        patch(
            d,
            "2",
            [
                tuck(t - 0.01, 0.27),
                tuck(t + 0.03, 0.33),
                tuck(t + 0.015, 0.72),
                tuck(t + 0.08, 0.93),
                tuck(t - 0.03, 0.94),
                tuck(t - 0.07, 0.8),
            ],
        )
        stroke(
            d, "B", [tuck(t + 0.06, 0.44), tuck(t + 0.068, 0.74), tuck(t + 0.09, 0.9)]
        )
        stroke(d, "3", [tuck(t, 0.62), tuck(t - 0.02, 0.77), tuck(t + 0.03, 0.9)])
        if j % 2 == 0:
            flower(d, tuck(t, 0.81), True)
    for k, col in ((0.91, "A"), (0.94, "3"), (0.97, "c"), (1, "#")):
        stroke(d, col, edge(k))
    for t in range(-14, 15, 4):
        stroke(d, "g", [tuck(t / 16, 0.97), tuck((t + 1) / 16, 0.97)])


def jacket(d, p):
    s = sin(radians(p.chest_angle))
    c = cos(radians(p.chest_angle))
    hs = sin(radians(p.hip_angle))
    hc = cos(radians(p.hip_angle))
    # 从肩到裾依次截面，近肩下沉时与腰带反向。
    left, right = sorted([z.shoulder for z in p.legs])
    a, b = sorted([z.hip for z in p.legs])
    k = mix(*[z.knee for z in p.legs], 0.5)
    rows = [
        (p.collar, 14, round((right[1] - left[1]) * 0.4)),
        (p.upper, 23, round((right[1] - left[1]) * 0.38)),
        (p.lower, 21, -2),
        (p.waist, 18, round((b[1] - a[1]) * 0.43)),
        (p.pelvis, 24, round((b[1] - a[1]) * 0.5)),
        (mix(p.pelvis, k, 0.51), 28, -2),
        (add(mix(p.pelvis, k, 0.79), p.hem * 0.3 - 3 * hs, 0), 31, 1),
    ]

    def line(i, t):
        pt, w, dy = rows[i]
        return add(pt, t * w, dy * t + (2 - t * t * 4 if i == 6 else 0))

    def cols(t, i=0, j=7):
        return [line(u, t) for u in range(i, j)]

    def arc(i, dy=0):
        return [add(line(i, t / 10), 0, dy) for t in range(-10, 11)]

    patch(d, "C", cols(-1)[:-1] + arc(6) + cols(1)[-2::-1], "O")
    patch(
        d,
        "D",
        cols(-0.83)[:-1]
        + [add(line(6, -0.9), 0, -3), add(line(6, 0.73), 0, -3)]
        + cols(0.8)[-2::-1],
    )
    patch(d, "E", cols(-0.58, 0, 6) + cols(0.41, 0, 6)[::-1])
    patch(
        d,
        "F",
        [
            line(0, -0.33),
            line(1, -0.51),
            line(2, -0.31),
            line(2, 0.16),
            line(1, 0.42),
            line(0, 0.17),
        ],
    )
    for t in [-0.8, -0.27, 0.5, 0.75]:
        patch(
            d,
            "C",
            [
                line(3, t),
                line(4, t + 0.1),
                line(5, t + 0.05),
                add(line(6, t + 0.17), 0, -6),
                line(5, t + 0.16),
            ],
        )
        stroke(d, "F", [line(4, t - 0.05), line(5, t), add(line(6, t - 0.1), 0, -7)])
    patch(d, "B", [line(1, -0.83), line(2, -0.25), line(2, -0.71), line(3, -0.61)])
    stroke(d, "G", [line(2, -0.51), line(2, 0.09), add(line(1, 0.6), 0, 9)])
    # 丝绸的冷缘、落褶和衣褶上方的暖面。
    stroke(
        d, "G", [line(1, -0.34), add(line(1, 0.04), 0, 6), add(line(1, 0.19), 0, 6)], 2
    )
    stroke(d, "H", [line(1, -0.24), add(line(1, -0.04), 0, 3)])
    for x in [-0.81, -0.43, 0.12, 0.63]:
        patch(d, "B", [add(line(3, x), 0, 3), line(4, x + 0.09), line(4, x - 0.12)])
        stroke(
            d, "F", [add(line(3, x + 0.12), 0, 5), line(4, x + 0.09), line(5, x + 0.19)]
        )
        stroke(d, "G", [line(4, x + 0.02), add(line(5, x + 0.13), 0, -5)])
    for j in (-1, 1):
        stroke(d, "C", [line(1, 0.66 * j), line(2, 0.41 * j), line(2, 0.28 * j)])
        stroke(
            d,
            "F",
            [
                line(2, 0.56 * j),
                add(line(2, 0.29 * j), 0, 3),
                add(line(2, 0.18 * j), 0, 3),
            ],
        )
        stroke(d, "C", [add(line(2, 0.34 * j), 0, 4), add(line(3, 0.08 * j), 0, -5)])
    # 后领只见一圈折边；右衽从喉口斜向腋下，由胸深、髋深分别遮去。
    neck = p.neck
    patch(
        d,
        "Z",
        [
            line(0, -0.62),
            add(neck, -8, -7),
            add(neck, 6, -7),
            line(0, 0.64),
            line(0, s * 0.52),
        ],
        "X",
    )
    patch(d, "U", [add(neck, -2, -5), add(neck, 4, -4), line(0, 0.45), line(0, 0.1)])
    for delta in (-1, 1):
        stripe = line(0, 0.48 * delta)
        stroke(d, "G", [stripe, add(stripe, delta * 3, 4), add(stripe, delta * 2, 6)])
    pivot = add(line(0, 0.55 * s), 0, 4)
    for dy, col, w in [
        (-3, "B", 9),
        (-5, "C", 6),
        (-6, "F", 4),
        (-7, "G", 2),
        (-2, "e", 1),
    ]:
        stroke(
            d,
            col,
            [
                add(line(0, -0.93), 0, dy),
                add(pivot, 0, dy + round(4 * c)),
                add(line(0, 0.88), 0, dy),
            ],
            w,
        )
    if c > -0.32:
        path = [
            add(pivot, 0, round(3 * c)),
            line(1, 0.6 * s + 0.23 * c),
            line(2, 0.73 * s + 0.47 * c),
            line(3, 0.82 * s + 0.42 * c),
        ]
        for col, w in [("A", 5), ("e", 3), ("D", 1)]:
            stroke(d, col, path, w)
        for j in range(3):
            x, y = path[j]
            stroke(d, "c", [(x - 3, y), (x + 2, y)], 2)
            oval(d, (x - 2, y - 1), 1, 1, ink["g"])
    # 背面绣枝和云头被前臂遮挡，衣料绕侧缝显隐。
    if c < -0.2:
        b = line(1, 0.48 * s)
        stroke(d, "G", [add(b, -7, -5), add(b, -6, 1), add(b, 5, 6), add(b, 8, 13)])
        stroke(d, "e", [add(b, 8, 12), add(b, 4, 7), add(b, 5, -1)])
        for q in [(-6, -4), (6, 1), (-1, 4)]:
            flower(d, add(b, *q))
    fur = [
        add(line(0, -1), -2, -6),
        add(line(0, -0.55), -1, -6),
        add(pivot, 0, round(6 * c) - 5),
        add(line(0, 0.69), 0, -6),
        add(line(0, 1), 1, -7),
    ]
    fur = sorted(fur)
    for dy, col, w in (
        (1, "A", 13),
        (1, "q", 11),
        (0, "u", 10),
        (-2, "x", 8),
        (-3, "y", 6),
        (-3, "z", 3),
    ):
        stroke(d, col, [add(q, 0, dy) for q in fur], w)
    for k, q in enumerate(fur):
        oval(d, q, 5, 5, ink["x"])
        oval(d, add(q, 0, -2), 4, 4, ink["y"])
        oval(d, add(q, -1, -3), 3, 2, ink["z"])
        if k < 4:
            for a in (0.18, 0.6):
                q0 = mix(q, fur[k + 1], a)
                motif(d, add(q0, -1, -4), "zz../yzy./.zxy/..yx/..xv")
    if c > -0.25:
        motif(d, add(fur[2], -3, 1), "..aaa./.aeega/agPGDba/.eHGba/..Gc./..ag/...g")
    for dy, col, w in [
        (-1, "#", 9),
        (-1, "r", 7),
        (-1, "s", 4),
        (-4, "e", 1),
        (2, "c", 1),
    ]:
        stroke(d, col, arc(3, dy), w)
    buckle = line(3, hs * 0.69 + hc * 0.33)
    for direction in (-1, 1):
        q = add(buckle, 7 * direction, 0)
        stroke(d, "a", [buckle, add(q, 0, -2), add(q, 0, 3), buckle], 2)
        stroke(d, "e", [buckle, add(q, 0, -2), add(q, 0, 1)])
    tassel = add(buckle, -5 + p.hem * 0.6, 17)
    stroke(d, "a", [buckle, add(buckle, -4, 10), tassel], 3)
    stroke(d, "s", [buckle, add(buckle, -4, 10), tassel])
    motif(
        d,
        add(tassel, -2, -2),
        "..cc./.cegc/.agg./..aa./.srrs/.thts/.tsrs/srsrr/.tsr./..s..",
    )
    oval(d, buckle, 5, 5, ink["e"], ink["a"])
    oval(d, buckle, 3, 3, ink["G"], ink["B"])
    oval(d, add(buckle, -1, -1), 1, 1, ink["w"])
    for dy, col in [(0, "O"), (-1, "b"), (-2, "g"), (-3, "c"), (-5, "F")]:
        stroke(d, col, arc(6, dy))
    if hc > -0.64:
        root = line(5, 0.57 * hs - 0.29 * hc)
        stroke(
            d,
            "c",
            [
                add(root, -10, 10),
                add(root, -6, 4),
                add(root, 0, 2),
                add(root, 4, -5),
                add(root, 7, -10),
            ],
        )
        stroke(d, "e", [add(root, -6, 5), add(root, 1, 2), add(root, 9, 2)])
        stroke(d, "c", [root, add(root, -5, -6), add(root, -10, -7)])
        stroke(d, "b", [add(root, -12, 11), add(root, -7, 4), add(root, -9, -5)])
        motif(d, add(root, -9, 0), "..ee/gge./.ec./.c..")
        motif(d, add(root, -1, -9), "..GHH/.GGe./.e...")
        motif(d, add(root, 3, 4), "..ceg/.ee../.c...")
        for x, y in [(-7, -6), (5, -8), (8, 1), (-1, 1), (-8, 6)]:
            flower(d, add(root, x, y))
    else:
        stroke(d, "B", [line(4, -0.04), line(5, 0), add(line(6, 0.02), 0, -6)])
        flower(d, add(line(4, 0), 0, 4))


def fingers(im, p, i):
    w = p.legs[i].wrist
    f = p.frame
    if i == 0:
        if f < 315:
            a = hand("offer")
        elif f < 317:
            a = hands("slant")
        elif f < 320:
            a = hands("diagonal")
        else:
            a = hands("tilt")
        if f >= 393:
            # 先松指，再从下方兜住；两手保持各自的腕心和遮挡关系。
            a = a.rotate(-round(111 * min(1, (f - 393) / 30)), center=(40, 40))
    else:
        a = hands("relax") if f <= 393 else hands("tilt")
        tilt = (
            round((f - 387) * 3) if f <= 393 else min(30, -13 + round((f - 394) * 1.8))
        )
        a = a.rotate(tilt, center=(40, 40))
    im.alpha_composite(a, (w[0] - 40, w[1] - 40))


def arm(im, d, p, i, far):
    z = p.legs[i]
    s, e, w = z.shoulder, z.elbow, z.wrist
    if i == 1 or p.grip < 0:
        if (i == 0 and p.frame >= 308) or p.frame >= 388:
            fingers(im, p, i)
        else:
            palm = hand("far" if far else "relax")
            angle = max(-32, min(32, (w[0] - e[0]) * 1.2))
            if p.frame >= 385:
                angle += round((p.frame - 385) * 2.8)
            palm = palm.rotate(round(angle), center=(40, 40))
            im.alpha_composite(palm, (w[0] - 40, w[1] - 40))
    base, dark, lit, hi, shine = (
        ("C", "A", "D", "E", "c") if far else ("E", "B", "F", "G", "g")
    )
    # 肩峰丰满、腋侧收料；肘后留兜，内肘挤两道褶，袖口沿腕横切。
    patch(
        d,
        base,
        band(
            s,
            e,
            [
                (-0.24, -5),
                (-0.23, 4),
                (-0.12, 9),
                (0.26, 12),
                (0.67, 10),
                (0.89, 11),
                (1.1, 7),
                (1.09, -8),
                (0.96, -10),
                (0.81, -9),
                (0.51, -11),
                (0.26, -10),
                (0, -9),
            ],
        ),
        "O",
    )
    patch(
        d,
        dark,
        band(
            s,
            e,
            [
                (0.05, 7),
                (0.22, 11),
                (0.67, 9),
                (0.87, 10),
                (1, 8),
                (0.84, 4),
                (0.63, 7),
            ],
        ),
    )
    patch(
        d,
        lit,
        band(
            s,
            e,
            [
                (0, -8),
                (-0.18, -3),
                (-0.09, 4),
                (0.17, 6),
                (0.49, 2),
                (0.63, -3),
                (0.89, -7),
                (0.76, -7),
                (0.52, -9),
            ],
        ),
    )
    stroke(d, hi, band(s, e, [(0.04, -7), (0.21, -8), (0.36, -5), (0.51, -6)]), 2)
    stroke(d, dark, band(s, e, [(0.6, 8), (0.7, 2), (0.68, -2), (0.77, 3)]), 2)
    stroke(d, hi, band(s, e, [(0.76, -8), (0.68, -2), (0.72, 1)]))
    patch(
        d,
        base,
        band(
            e,
            w,
            [
                (0, -9),
                (0.14, -12),
                (0.38, -10),
                (0.67, -10),
                (0.86, -12),
                (1, -11),
                (1, 11),
                (0.69, 10),
                (0.21, 9),
                (0.06, 10),
                (0, 8),
            ],
        ),
    )
    stroke(
        d,
        "O",
        band(
            e,
            w,
            [
                (0, -9),
                (0.14, -12),
                (0.38, -10),
                (0.67, -10),
                (0.86, -12),
                (1, -11),
                (1, 11),
                (0.69, 10),
                (0.21, 9),
                (0.06, 10),
                (0, 8),
            ],
        ),
    )
    patch(
        d,
        dark,
        band(
            e,
            w,
            [(0, 8), (0.12, 5), (0.38, 7), (0.58, 4), (0.86, 2), (0.9, 9), (0.31, 8)],
        ),
    )
    patch(
        d,
        lit,
        band(
            e,
            w,
            [
                (0.08, -7),
                (0.13, -10),
                (0.39, -8),
                (0.56, -8),
                (0.76, -5),
                (0.62, 0),
                (0.33, 4),
                (0.34, -3),
            ],
        ),
    )
    stroke(d, dark, band(e, w, [(0, -5), (0.12, 4), (0.18, 4), (0.19, 7)]), 2)
    stroke(d, hi, band(e, w, [(0.02, -7), (0.09, -4), (0.13, 1)]))
    stroke(d, dark, band(e, w, [(0.58, -8), (0.44, -2), (0.37, 2)]))
    # 固定滚边的厚度，不能随投影短臂一起缩成手镯。
    length = max(13, hypot(w[0] - e[0], w[1] - e[1]))
    for t, c, width in [
        (0, "#", 2),
        (-2, "b", 3),
        (-3, shine, 2),
        (-5, "A", 3),
        (-7, "c", 1),
    ]:
        edge = band(
            e,
            w,
            [
                (1 + (t + bulge) / length, k)
                for k, bulge in [(-10, -1), (-6, 0), (-2, 1), (3, 1), (7, 0), (10, -1)]
            ],
        )
        stroke(d, c, edge, width)
        if t in (-2, -3):
            stroke(d, "a", edge[-2:])
            stroke(d, "c", edge[:2])
            stroke(d, "g" if not far else "e", edge[1:3])
    if not far:
        stroke(d, "G", band(s, e, [(0.08, -5), (0.2, -3), (0.25, -5)]), 2)
        stroke(d, "H", band(s, e, [(0.09, -5), (0.15, -4)]))
        stroke(d, "C", band(s, e, [(0.19, 7), (0.37, 6), (0.54, 3)]))
        stroke(d, "G", band(e, w, [(0.24, -6), (0.35, -5), (0.44, -6)]), 2)
        stroke(d, "G", band(e, w, [(0.41, 1), (0.47, 0), (0.58, -4)]))
        motif(
            d,
            add(mix(e, w, 0.56), -3, -3),
            "....ce./..eeg../.ece.../..ec.ce/..cee../.c.....",
        )
        flower(d, mix(s, e, 0.38))
        stroke(d, "e", band(s, e, [(0.29, -4), (0.46, 2), (0.47, 5)]))
