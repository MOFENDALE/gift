"""丹绫小袄。各帧直接在 960 × 540 整数网格画；不读旧步态、衣图或关节。"""

import sys
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw

from .base import bake, ellipse, off, pt, ribbon, roll
from .hands import wave
from .keys import at

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from v30.model import BLOOM, LEAF, TOGGLE, head, stamp
from v30.model import PAL as C


def local(a, b):
    # 纵深沿肢段，宽度向受光面；只落一次格。
    u = (b[0] - a[0]) / dist(a, b)
    v = (b[1] - a[1]) / dist(a, b)
    return lambda i, j: off(a, v * i + u * j, -u * i + v * j)


def poly(d, xy, col, pts):
    d.polygon([xy(x, y) for x, y in pts], C[col])


def line(d, xy, col, pts):
    d.line([xy(x, y) for x, y in pts], C[col])


def boot(d, z, turn, near):
    xy, t = roll(z, turn // 4 if near else 0)
    # 鞋头的肉、后跟、鞋面、鞋口分开转，不平移水平底边。
    poly(
        d,
        xy,
        "k",
        [
            (-6, -8),
            (-4, -11),
            (4, -11),
            (7, -7),
            (t - 1, -6),
            (t, -4),
            (t, -1),
            (t - 1, 0),
            (-5, 0),
            (-6, -1),
        ],
    )
    poly(
        d,
        xy,
        "r" if near else "q",
        [(-5, -7), (-3, -10), (4, -9), (7, -6), (t - 1, -5), (t - 1, -2), (-5, -2)],
    )
    poly(
        d,
        xy,
        "c" if near else "a",
        [(0, -6), (4, -8), (7, -5), (t - 2, -5), (t - 1, -3), (3, -3)],
    )
    line(d, xy, "f" if near else "g", [(-5, -2), (3, -2), (t - 2, -2)])
    line(d, xy, "y" if near else "g", [(-3, -8), (1, -6), (3, -6), (5, -8)])
    line(d, xy, "h" if near else "y", [(t - 6, -4), (t - 4, -5), (t - 3, -4)])
    d.line((xy(-5, 0), xy(t - 1, 0)), C["k"])


def leg(d, l, turn, near):
    h, k, z = l["hip"], l["knee"], l["shoe"]
    xy, _ = roll(z, turn // 4 if near else 0)
    b = xy(0, -9)
    deep, mid, soft, shine = ("e", "F", "G", "K") if near else ("A", "e", "F", "G")
    # 棉裤前膝压出一道斜折，里侧褶在腿窝；裤口收进鞋筒上。
    for a, w, width in [(h, k, 10), (k, b, 8)]:
        ribbon(
            d,
            a,
            w,
            [
                (0, -width, width),
                (0.38, -width, width),
                (1, -7 if w == k else -6, 7 if w == k else 6),
            ],
            C["k"],
        )
    ellipse(d, k, 8, 8, C["k"])
    ribbon(d, h, k, [(0, -9, 9), (0.7, -8, 8), (1, -6, 6)], C[deep])
    ellipse(d, k, 7, 7, C[deep])
    ribbon(d, k, b, [(0, -7, 7), (0.38, -7, 6), (0.75, -5, 5), (1, -5, 5)], C[deep])
    ribbon(d, h, k, [(0.06, -5, 6), (0.67, -5, 7), (0.95, -4, 6)], C[mid])
    ellipse(d, off(k, 1, -1), 5, 5, C[mid])
    ribbon(d, k, b, [(0, -4, 5), (0.33, -5, 5), (0.74, -3, 4), (0.88, 1, 4)], C[mid])
    ribbon(d, h, k, [(0.38, 5, 5), (0.82, 4, 7), (1, 4, 5)], C[soft])
    ribbon(d, k, b, [(0.2, 4, 5), (0.51, 2, 4), (0.74, 3, 3)], C[soft])
    d.line([off(k, -6, 1), off(k, -2, 3), off(k, 2, 2)], C[deep])
    d.line([off(k, 0, 4), off(k, 4, 2)], C[soft])
    d.point(off(k, 5, 0), C[shine])
    boot(d, z, turn, near)
    a = local(b, k)
    poly(d, a, "k", [(-6, -2), (6, -2), (7, 4), (-6, 3)])
    for j, col in enumerate("gTJD" if near else "gDTe"):
        line(d, a, col, [(-5, j - 1), (0, j - 1), (5, j)])
    d.point(a(-3, 1), C["f"])
    d.point(a(-2, 1), C["y"])


def fingers(im, d, l, f, near):
    w, t = l["wrist"], l["tip"]
    uv = local(w, t)
    reach = round(dist(w, t))
    waving = not near and 116 <= f <= 157
    # 手沿腕侧卷开；掌面朝外时，孩子左掌的拇指靠脸。
    if not waving:
        end = reach
        poly(
            d,
            uv,
            "X",
            [(-3, -2), (3, -2), (4, 3), (3, end - 2), (1, end), (-2, end - 1), (-4, 5)],
        )
        poly(
            d,
            uv,
            "U",
            [
                (-2, -1),
                (2, -1),
                (3, 4),
                (2, end - 2),
                (0, end - 1),
                (-2, end - 2),
                (-3, 5),
            ],
        )
        line(d, uv, "V", [(-2, 2), (-2, 5), (-1, 6)])
        line(d, uv, "Y", [(1, end - 3), (1, end - 1)])
        line(d, uv, "Z", [(3, 2), (4, 4), (4, 5)])
        d.point(uv(2, 5), C["Y"])
        return
    ellipse(d, w, 3, 3, C["X"])
    ellipse(d, w, 2, 2, C["U"])
    wave(stamp, im, w, t, f)


def cuff(im, w, e, bright):
    # 在整数格内直接判线宽，斜时也保留完整一列滚边，不用多条细斜线拼凑。
    dx, dy = e[0] - w[0], e[1] - w[1]
    scale = dist(w, e)
    px = im.load()
    bands = "qyfhDTJq" if bright else "qgyfDTDq"
    for x in range(-13, 14):
        for y in range(-13, 14):
            j = round((x * dx + y * dy) / scale)
            k = round((x * dy - y * dx) / scale)
            if abs(k) > 7 or not 1 <= j <= 8:
                continue
            col = bands[j - 1] if abs(k) < 7 else "q"
            if j == 2 and k > 1:
                col = "y" if bright else "g"
            if abs(k) <= 5 and abs(j - 5) + abs(k % 4 - 2) <= 1:
                col = "f" if bright else "y"
            if j == 5 and k in (-6, -2, 2, 6):
                col = "h" if bright else "g"
            px[w[0] + x, w[1] + y] = C[col]


def arm(im, d, l, f, near):
    s, e, w = l["shoulder"], l["elbow"], l["wrist"]
    bright = near or 103 <= f <= 161
    lo, body, lit, edge = ("a", "m", "c", "v") if bright else ("q", "r", "m", "c")
    fingers(im, d, l, f, near)
    # 落肩圆、肘内收褶，袖口蓬开；衣服主次光按画面朝向分，不跟手掌翻。
    for i, col in [(0, "q"), (1, lo)]:
        ellipse(d, s, 10 - i, 9 - i, C[col])
        ellipse(d, e, 8 - i, 8 - i, C[col])
        ribbon(
            d,
            s,
            e,
            [
                (0, -10 + i, 10 - i),
                (0.45, -10 + i, 9 - i),
                (0.9, -8 + i, 8 - i),
                (1, -8 + i, 8 - i),
            ],
            C[col],
        )
        ribbon(
            d,
            e,
            w,
            [(0, -8 + i, 8 - i), (0.45, -8 + i, 8 - i), (0.88, -7 + i, 7 - i)],
            C[col],
        )
    ellipse(d, off(s, 0, -1), 7, 6, C[body])
    ribbon(d, s, e, [(0, -6, 7), (0.46, -7, 7), (1, -5, 6)], C[body])
    ellipse(d, e, 6, 6, C[body])
    ribbon(d, e, w, [(0, -5, 6), (0.5, -7, 6), (0.8, -5, 6)], C[body])
    ellipse(d, off(s, 1, -3), 5, 3, C[lit])
    ribbon(d, s, e, [(0, 1, 6), (0.43, 2, 7), (0.75, 3, 4)], C[lit])
    ribbon(d, e, w, [(0.04, 1, 4), (0.36, 2, 6), (0.75, 3, 5)], C[lit])
    a = local(e, w)
    line(d, a, lo, [(-7, -2), (-1, 1), (4, 0)])
    line(d, a, lit, [(-5, 0), (-1, 2), (0, 2)])
    line(d, a, lo, [(-7, -4), (-5, -2), (-3, -1)])
    line(d, a, lit, [(-4, 2), (0, 3), (3, 1)])
    if near:
        x, y = off(pt(s, e, 0.2), -4, -4)
        stamp(im, x, y, "..yy...g/.yhy..fy/gyyfyfgy/..fhyfy/.yyffyy/...yyfy/...g.y")
        line(d, local(s, e), edge, [(-6, 1), (-7, 4)])
    cuff(im, w, e, bright)


# 后摆张量、前缘膝顶、后角上卷、前角上卷。与膝驱动错开，不做整片横摇。
HEM = [
    (0, 3, 3, 3, 2),
    (3, 4, 3, 4, 2),
    (7, 3, 2, 3, 1),
    (10, 1, 3, 1, 3),
    (14, 3, 2, 2, 2),
    (18, 4, 3, 4, 1),
    (21, 2, 3, 2, 1),
    (24, 1, 5, 1, 4),
    (28, 3, 3, 3, 2),
]
SETTLE = [
    (70, 3, 2, 2, 2),
    (74, 3, 3, 2, 1),
    (80, 1, 3, 1, 2),
    (86, 0, 2, 1, 1),
    (92, 1, 0, 1, 0),
    (102, 0, 0, 0, 0),
    (113, 1, 0, 0, 1),
    (124, 1, 1, 0, 2),
    (131, 0, 0, 0, 1),
    (146, 1, 1, 0, 2),
    (159, 0, 0, 1, 0),
    (167, 0, 1, 1, 0),
    (175, 0, 0, 0, 0),
]


def coat(im, d, p):
    f = p["f"]
    o = p["open"]
    hx, hy = p["hip"]
    sx, sy = p["chest"]
    neck = p["chin"]
    n = o // 3
    back, front, tuck, lift = at(HEM, f % 28) if f < 70 else at(SETTLE, f)
    # 带绒的下摆慢于胸口绕过髋，脚停后才还原。
    hem = at(
        [
            (69, 0),
            (77, 1),
            (82, 3),
            (87, 8),
            (94, 12),
            (126, 11),
            (138, 12),
            (147, 11),
            (158, 12),
        ],
        f,
    )[0]
    curl = at([(70, 0), (80, -2), (85, -3), (90, 1), (95, 0)], f)[0]
    l, r = hx - 20 - back - hem // 3 + curl, hx + 20 + front + hem // 3 + curl
    skirt = hy + 13
    # 袄的厚度来自后肩、胸肋和越过盆的弧，侧缝在转身时移到画左。
    left = [
        (sx - 7, sy - 7),
        (sx - 13 - n, sy - 4),
        (sx - 16 - n, sy + 6),
        (hx - 16 - n, hy - 12),
        (l + 3, hy + 2),
        (l, skirt - 4 - tuck),
    ]
    right = [
        (sx + 8, sy - 7),
        (sx + 14 + n, sy - 2),
        (sx + 17 + n, sy + 8),
        (hx + 16 + n, hy - 12),
        (r - 1, hy + 3),
        (r, skirt - 3 - lift),
    ]
    d.polygon(left + list(reversed(right)), C["q"])
    d.polygon(
        [off(q, 1, 0) for q in left] + [off(q, -1, 0) for q in reversed(right)], C["r"]
    )
    d.polygon(
        [
            (sx - 7, sy - 5),
            (sx + 11, sy - 4),
            (sx + 15 + n, sy + 8),
            (hx + 13 + n, hy - 12),
            (r - 4, skirt - 5),
            (l + 7, skirt - 4),
            (l + 11, hy - 5),
            (sx - 11 - n, sy + 4),
        ],
        C["m"],
    )
    d.polygon(
        [
            (sx + 3, sy - 3),
            (sx + 13 + n, sy + 1),
            (sx + 15 + n, sy + 11),
            (hx + 12 + n, hy - 12),
            (hx + 2, hy - 11),
            (sx - 1, sy + 19),
        ],
        C["c"],
    )
    d.polygon(
        [(hx - 8, hy - 8), (hx + 8, hy - 9), (r - 6, skirt - 5), (hx - 9, skirt - 3)],
        C["c"],
    )
    d.polygon([(l + 3, skirt - 4), (l + 8, hy - 6), (l + 7, skirt - 3)], C["a"])
    d.line([(l + 4, hy + 1), (l + 2, skirt - 7)], C["c"])
    d.line([(hx - 4, hy - 4), (hx - 7, skirt - 5)], C["v"])
    d.line([(hx + 7, hy - 7), (hx + 12, skirt - 5)], C["m"])
    # 侧面只看见前襟的窄线；锁扣随前胸展开。
    seam = 15 - round(o * 0.65)
    lower = 15 - round(hem * 0.65) + curl // 2
    for dx, col in [(-1, "r"), (0, "f"), (1, "y"), (2, "r")]:
        d.line(
            [
                (sx + seam + dx, sy + 4),
                (hx + (seam + lower) // 2 + dx, hy - 11),
                (hx + lower + dx + 2, skirt - 5),
            ],
            C[col],
        )
    for xx, y in [
        (sx + seam, sy + 11),
        (hx + (seam + lower) // 2, hy - 12),
        (hx + lower + 1, hy + 2),
    ]:
        if o < 4:
            stamp(im, xx - 3, y, "..gg/gyffg/.gyg")
        elif o < 8:
            stamp(im, xx - 3, y, "..gg./gyffyg/.gyyg")
        else:
            stamp(im, xx - 4, y, TOGGLE)
    # 侧面可见侧缝的梅枝；转前时随袄斜襟让到一侧。
    m = hx - 2 - round(hem * 0.65) + curl
    flowerY = hy - 3
    d.line([(m - 5, flowerY + 5), (m - 2, flowerY - 3), (m + 4, flowerY - 7)], C["g"])
    d.line([(m - 4, flowerY + 4), (m - 1, flowerY - 2)], C["y"])
    stamp(im, m - 3, flowerY - 9, BLOOM)
    stamp(im, m - 6, flowerY - 3, "..yg./gyhyf/.gyg")
    stamp(im, m + 1, flowerY - 1, LEAF)
    # 先填实绒边，再按每一列裁外弧；拉出侧襟时下摆不会翘出尖条。
    edge = [
        (l, -3 - tuck),
        (l + 7, -2 - tuck),
        (hx - 3, 0),
        (r - 7, -1 - lift),
        (r, -3 - lift),
    ]
    for x in range(l, r + 1):
        y = skirt + at(edge, x)[0]
        d.line([(x, y - 10), (x, y)], C["q"])
        for j, col in enumerate("qyfDTJgywLLwq"):
            if x in (l, r):
                col = "q"
            elif j in (8, 9) and x < l + 7:
                col = "g" if j == 8 else "w"
            elif j == 10 and x % 5 in (2, 3):
                col = "0"
            elif j == 5 and x % 7 == 4:
                col = "H"
            d.point((x, y - 10 + j), C[col])
        if x in range(l + 3, r - 2, 6):
            d.point((x, y + 2), C["w"])
    d.line([(hx - 7, hy - 12), (hx - 2, hy - 14), (hx + 3, hy - 14)], C["r"])
    d.line([(l + 7, hy + 2), (l + 11, hy - 5), (l + 11, hy - 7)], C["r"])
    d.line([(hx + 8, hy - 5), (hx + 11, hy + 1)], C["m"])
    # 围领收进颌，立领背面随肩显露。
    d.polygon(
        [
            (sx - 8, sy - 5),
            off(neck, -6, -7),
            off(neck, 6, -7),
            (sx + 7, sy),
            (sx, sy + 3),
        ],
        C["Z"],
    )
    d.polygon(
        [
            off(neck, -8, -6),
            off(neck, 6, -6),
            (sx + 6, sy - 5),
            (sx + 1, sy - 4),
            (sx - 8, sy - 7),
        ],
        C["X"],
    )
    d.line([off(neck, -5, -4), off(neck, 3, -2), off(neck, 5, -2)], C["Y"], 2)
    for j, col in enumerate("agfywLLwwr"):
        d.line(
            [
                (sx - 11 - n, sy - 10 + j + p["lean"] // 2),
                (sx - 6, sy - 8 + j),
                (sx + seam - 2, sy - 5 + j),
                (sx + 12 + n, sy - 9 + j - p["lean"] // 2),
            ],
            C[col],
        )
    stamp(im, sx + seam - 3, sy + 1, ".ygy./gfhfg/yHJTy/.TDD/.gyg")


def portrait(p):
    f = p["f"]
    mood = "rest"
    dest = None
    mix = 0
    for a, b, target in [
        (65, 72, "curious"),
        (85, 96, "warm"),
        (109, 120, "happy"),
        (139, 145, "laugh"),
        (149, 155, "happy"),
        (156, 167, "warm"),
    ]:
        if f < a:
            break
        if f < b:
            dest = target
            mix = (f - a) / (b - a)
            break
        mood = target
    blink = 0
    for start in (37, 97):
        if 0 <= f - start < 6:
            blink = [1, 2, 3, 3, 2, 1][f - start]
    # 下睑先托起，再弯成笑弧。回开时保留一拍窄眼。
    if f in (140, 141, 152, 153):
        blink = 1 if f in (140, 153) else 2
    swing = (
        at([(0, -2), (5, -1), (11, 0), (15, -2), (20, -1), (24, 0), (28, -2)], f % 28)[
            0
        ]
        if f < 70
        else at(
            [
                (70, -2),
                (76, 2),
                (85, 1),
                (93, -1),
                (100, 0),
                (115, -1),
                (127, 1),
                (138, -1),
                (146, 1),
                (157, -1),
                (166, 1),
                (173, 0),
            ],
            f,
        )[0]
    )
    face = head(
        "A",
        p["yaw"],
        mood,
        gaze=p["gaze"],
        up=0,
        blink=blink,
        swing=swing,
        to=dest,
        mix=mix,
    )
    # 远髻先从发冠后露线；鼻梁让开后再由眦到瞳逐粒显出。
    if f == 74:
        stamp(face, 70, 29, ".kkk/.pbbk/.pupbk/..pubk/....bk")
    elif f == 75:
        stamp(
            face, 70, 28, ".kkkk/.pupukk/.uubbbk/.pbbpbkk/..pkupbk/...ppkbbk/.....pbk"
        )
        stamp(face, 81, 52, ".Xk/.bk/.bX/.bX/.XV/.VV")
    elif f == 76:
        stamp(face, 79, 52, "VVkk/VVbk/VVbb/VVbb/VVbX/VVXg/VVVX/VVVV")
    elif f == 77:
        stamp(face, 79, 52, "VVkk/Vb0k/Vbkb/Vbkb/Vbkb/Vbgb/VVXg/VVbV")
    return face


def draw(p):
    im = Image.new("RGBA", (960, 540))
    d = ImageDraw.Draw(im)
    for side in ("far", "near"):
        leg(d, p[side], p["open"], side == "near")
    arm(im, d, p["far"], p["f"], False)
    coat(im, d, p)
    arm(im, d, p["near"], p["f"], True)
    im.alpha_composite(portrait(p), off(p["chin"], -64, -70))
    return im


if __name__ == "__main__":
    bake(Path(sys.argv[1]) / "step", draw)
