"""原格动态稿。x 以 120 为中线，y 由画纸顶向下。"""

from math import hypot

from PIL import Image
from v26.he.ink import INK, bands, paper, stamp
from v26.he.sleeves import BEND, CURL, EXTEND, FIST, HALF, POINT, STRAIGHT
from v27.kid.body import jacket
from v27.kid.body import leg as boot
from v27.kid.gait import SHOES
from v27.kid.head import face
from v27.kid.sleeves import BENT, SIDE, TURN, UNFOLD, WAVE
from v27.kid.sleeves import HALF as OPEN

from palm.contact import grip

from .timing import track

REST = ".XYZYY/XUVVUY/YVVVVUX/YVVVVUY/YUVUUZX/XUUZUZY/.YZUZUY/.YZYZY/..YXX"
FINGERS = [
    (REST, -4, -1),
    (FIST, -3, -3),
    (CURL, -2, -5),
    (BEND, -2, -6),
    (HALF, -1, -7),
    (EXTEND, -1, -7),
    (STRAIGHT, -1, -7),
    (POINT, -1, -7),
]


def leg(im, p, foot, side, dress):
    x, y, h, shape = foot
    x -= p.x
    y += 240 - p.y
    hx = p.hip + side * (7 + p.twist // 2)
    hy = 176 + p.drop + side * p.slope // 2
    k = round((hx + x) * 0.5 + 2 + h * 0.75 + max(0, p.drop) * 0.7)
    j = min(y - 23, 205 + p.drop - h // 2)
    if 170 <= p.f <= 278:
        # 蹲退时，旧稿把提脚量直接加在膝前，裤口只剩七行承接。
        # 从实际裤口反算胫段，近脚落向画左时收膝，远脚抬起时折入纵深。
        cuff = y - 15
        projected = hy + round((cuff - hy) * 0.49)
        bend = 2 + round(0.28 * p.drop + 0.25 * h)
        reach = round((cuff - projected - 1) * 0.63)
        knee = x + max(-reach, min(reach, round((hx - x) * 0.4) + bend))
        # 由站相入屈膝、挥掌时回站相，各用四拍衔接。
        k, j = track(
            p.f,
            [(169, k, j), (173, knee, projected), (275, knee, projected), (279, k, j)],
        )
    if dress:
        im.alpha_composite(
            boot((hx, hy), (k, max(j, hy + 3)), (x, y), SHOES[shape], side > 0)
        )
        return
    bands(
        im,
        f"""O{"B" if side > 0 else "D"}O
{hy} {hx - 9} {hx - 8} {hx + 9} {hx + 10}
{j - 3} {k - 9} {k - 8} {k + 9} {k + 10}
{j + 1} {k - 8} {k - 7} {k + 8} {k + 9}
{y - 10} {x - 7} {x - 6} {x + 6} {x + 7}
{y - 6} {x - 6} {x - 5} {x + 5} {x + 6}""",
    )
    shoe = SHOES[shape]
    stamp(im, x - 8, y - len(shoe.split()) + 1, shoe)


def coat(im, p):
    # 襟扣相对胸口偏移，腰两侧随髋，下摆的金水脚迟一拍。
    fabric = jacket("B", p.twist - 1).load()
    out = im.load()
    for j in range(122, 204):
        dx, roll = track(
            j,
            [
                (123, p.chest, 0),
                (139, p.chest, p.slope),
                (159, round(0.4 * p.hip + 0.6 * p.chest), 0),
                (178, p.hip, -p.slope),
                (197, p.hip - round(0.55 * p.bead), -p.slope),
            ],
        )
        for i in range(-28, 28):
            c = fabric[i + 120, j - round(roll * i / 25)]
            if c[-1]:
                out[120 + dx + i, j + p.drop] = c


def torso(im, p):
    for j in range(124, 193):
        dx, r = track(
            j,
            [
                (124, p.chest, 6),
                (131, p.chest, 6),
                (134, p.chest, 13),
                (139, p.chest, 18),
                (145, p.chest, 19),
                (162, round((p.chest + p.hip) / 2), 15),
                (180, p.hip, 20),
                (187, p.hip, 20),
            ],
        )
        seam = round((185 - j) * p.twist / 26) + 5
        for i in range(-r, r + 1):
            c = "U" if j < 132 else "a" if abs(i) == r else "y" if i == seam else "t"
            # 仅在下摆收掉错高，不让偏肩把腰身拉开细缝。
            edge = 187 - round(p.slope * i / 18) - abs(i) // 12
            if j >= 181 and j >= edge:
                c = "a"
            if j <= edge:
                im.putpixel((120 + dx + i, j + p.drop), tuple(INK[c]))


# 肘侧拱起，后臂压暗。绣面由里到外接青窄条、金线和三排短绒。
CUFF = (
    "oeeddKKNKKNNKdKdeo",
    "ledKKNKNKNNKNKKdeo",
    "oeedKKKNKKNNKdddeo",
    "loeeeddKdeKdddeeol",
    "qgyyyfffyfyyffyygq",
    "TGJJGGGJyyJGGJJGGT",
    "TGJJHJJyffyJJHJGGT",
    "TGJGGGJTyyTJGGGJGT",
    "qggyyyyffffyyyyggq",
)
FOLD = (
    "rcctttvvvttttcca",
    "arrccctttvvvttcr",
    "rrraarrccccctttr",
    "cttcccrraaarrrrc",
    "rrctttttvvvttttt",
)
STITCH = (
    ".....g....",
    "..g.yfg...",
    "..ygyg.g..",
    "...gyyyfg.",
    ".gyfyggg..",
    "..gg.gy...",
    "......g..g",
    "......ggg.",
    ".......g..",
)
DIM = str.maketrans("hvtcrKNdeHJfy", "vtcraedeoJGyg")


def sleeve(im, s, e, w, near, fold=False, dress=False):
    # 沿袖长落原粒：肩峰先窄后圆，过肘窝收一道，腕根压进滚边。
    sx, sy = s
    ex, ey = e
    wx, wy = w
    ax, ay = ex - sx, ey - sy
    bx, by = wx - ex, wy - ey
    a, b = hypot(ax, ay), hypot(bx, by)
    tx, ty = bx / b, by / b
    for i in range(min(sx, ex, wx) - 13, max(sx, ex, wx) + 14):
        for j in range(min(sy, ey, wy) - 13, max(sy, ey, wy) + 14):
            u = (i - wx) * tx + (j - wy) * ty
            if u > 0 and not fold:
                continue
            v = (i - wx) * ty - (j - wy) * tx
            h = ((i - sx) * ax + (j - sy) * ay) / a
            d = ((i - sx) * ay - (j - sy) * ax) / a
            # 滚边外缘、内折及腋下压暗，不把肘窝画成铰链。
            width = 6.4 + min(2, -u * 0.14)
            shoulder = 8.2 - max(0, -h - 1) * 0.72 - max(0, h - a) * 0.65
            if h < -6 or h > a + 5:
                shoulder = 0
            width -= max(0, -b - u) * 0.65
            if u < -b - 5 or u > 0:
                width = 0
            inside = max(width - abs(v), shoulder - abs(d))
            if dress:
                # 肘峰往两侧落短褶；折臂时让袖筒覆盖腋下，不裁去整个上袖。
                edge = 8.9 + 0.6 * min(1, -u / 8) - max(0, -b - u) * 0.55
                if u < -b - 6 or u > 0:
                    edge = 0
                cap = 10.4 - max(0, -h - 1) * 0.96 - max(0, h - a) * 0.66
                if h < -8 or h > a + 6 or (a < 5 and h < 0):
                    cap = 0
                arm = cap - abs(d)
                fore = edge - abs(v)
                inside = max(arm, fore)
                if inside <= 0:
                    continue
                cross = v if fore > arm else d
                light = cross * (1 if near else -1)
                ridge = round(10 + light + min(2, max(-2, (h - 8) * 0.22)))
                c = "arrcctttvvvtttcccrraa"[max(0, min(20, ridge))]
                if h < 6 and ridge in (9, 10, 11):
                    c = "h"
                if fore > arm:
                    c = "arrccctttvvtttccrrraa"[max(0, min(20, round(11 + light)))]
                ix, iy = round(d + 4), round(h - 2)
                if (
                    near
                    and 0 <= ix < 10
                    and 0 <= iy < len(STITCH)
                    and STITCH[iy][ix] != "."
                ):
                    c = STITCH[iy][ix]
                if inside < 1.05:
                    c = "m"
                elif inside < 2.1:
                    c = "a"
                elif -9.1 < u <= 0 and fore > 0:
                    c = CUFF[min(8, int(-u))][max(0, min(17, round(8.5 + v)))]
                elif -4 < h - a + 0.21 * d < 1 and abs(d) < 8:
                    c = FOLD[int(h - a + 0.21 * d + 4)][min(15, int(d + 8))]
                elif -12 < u < -9 and abs(v) < 4 and int(-u) == 10:
                    c = "g"
                if not near:
                    c = c.translate(DIM)
                im.putpixel((i + 120, j), tuple(INK[c]))
                continue
            if inside <= 0:
                continue
            c = "v" if near else "c"
            if inside < 1 or -0.85 < u <= 0:
                c = "m"
            elif -4 < u <= 0:
                c = "K" if near else "e"
            im.putpixel((i + 120, j), tuple(INK[c]))


# 并指转掌，拇指先从画右冒出，食中指从同一剪影错开；回摆不收成尖拳。
PEEK = """
.....XY
...XYUVYXY
...YVUVVVY
..XUVVVUVY
..YUVVUVVYX
..YUVVUVVUY
..XVVVVVVUY
XYXVVVVVVUY
YUZVVVVVVUY
.YUVVVUUYX
..YUVVUUY
...XUUVUY
....YZZYX"""
SPREAD = """
.....XY
..XY.YVYXX
..YVYUVYVY
..YVUVVVUY
..YVUVVUVYXX
..XUUVVUVUVY
..XVVVVUVVUY
XYXVVVVVVUY
YUUVVVVVVUY
XUVUVVVVVUY
.YUVVVUUYX
..YUVVUUY
...XUUVUY
....YZZYX"""


def released(im, p):
    f = p.f
    x, y = p.wx - p.x, 240 + p.wy - p.y
    if f <= 172:
        im.alpha_composite(grip(7, "child"), (x + 62, y - 56))
    elif f <= 174:
        stamp(im, x - 8, y - 6, UNFOLD)
    elif f < 274:
        stamp(im, x - 5, y - 7, FIST)
    elif f >= 322:
        dx, dy = track(f, [(322, -7, -5), (324, -7, -4), (326, -7, -2), (329, -6, -1)])
        stamp(im, x + dx, y + dy, FIST if f <= 325 else REST)
    elif f <= 275 or f >= 320:
        stamp(im, x - 8, y - 7, UNFOLD)
    elif f <= 277 or f >= 318:
        stamp(im, x - 8, y - 10, TURN)
    else:
        if f in (278, 317):
            dots = SIDE
        elif f in (279, 316):
            dots = OPEN
        elif f in (280, 315):
            dots = PEEK
        elif f in (281, 289, 293, 303, 307, 314):
            dots = SPREAD
        elif f in (290, 292, 304, 306):
            dots = PEEK
        elif f in (291, 305):
            dots = BENT
        else:
            dots = WAVE
        angle = track(
            f,
            [
                (278, -3),
                (282, 0),
                (285, 3),
                (290, -5),
                (293, -6),
                (298, 3),
                (300, 4),
                (305, -5),
                (307, -6),
                (312, 3),
                (315, 3),
                (317, -2),
            ],
        )[0]
        rows = dots.strip().splitlines()
        for j, row in enumerate(rows):
            stamp(
                im,
                x - 6 + round(angle * (len(rows) - j) / len(rows)),
                y - len(rows) + j + 2,
                row[::-1],
            )


def draw(p, dress=True):
    im = paper()
    leg(im, p, p.far, 1, dress)
    leg(im, p, p.near, -1, dress)
    fingers, x, y = FINGERS[p.finger]
    arm = paper()
    stamp(arm, p.wrist[0] + x, p.wrist[1] + y, fingers)
    sleeve(
        arm,
        (p.chest + 14, 141 + p.drop + p.slope),
        p.elbow,
        p.wrist,
        False,
        p.f >= 150,
        dress,
    )
    im.alpha_composite(arm)
    if dress:
        coat(im, p)
    else:
        torso(im, p)
    if 160 <= p.f <= 267:
        # 小拳贴胸，不藏在远臂与躯干之间。
        ax, ay = p.wrist
        ex, ey = p.elbow
        stamp(im, ax - 4, ay - 7, FIST)
        sleeve(im, (ex, ey - 3), (ex, ey), (ax, ay), False, True, dress)
    if p.f >= 170:
        released(im, p)
    sleeve(
        im,
        (p.chest - 14, 141 + p.drop - p.slope),
        p.pull,
        (p.wx - p.x, 240 + p.wy - p.y),
        True,
        p.f >= 170,
        dress,
    )
    head = face(
        "B", p.yaw, p.mood, p.blink, p.gaze if p.yaw >= 0 else -p.gaze, p.up, p.bead
    )
    if p.yaw == -4 and p.gaze == -2 and p.up >= 4 and not p.blink:
        # 颏抬起后，近眼瞳在左上睑内，外下角露白；远眼随鼻梁压窄。
        head = face("B", p.yaw, p.mood, 0, 1, 0, p.bead).transpose(0)
        y = 116 - int(p.mood == "see")
        stamp(
            head,
            -7,
            y + 1,
            ".bkkkkkkkbX/.bLLLLkLLkk/..LLLLkLkkk/..ULLLkIIIk/...ULLIiiiI/....ZUiYi",
        )
        stamp(head, 10, y + 1, ".bkkkkkb/bLLLkLkk/LLLLkkIk/LLLLkIIk/ULLLIiiI/.UZZiYY")
        tilted = paper()
        for i in range(83, 157):
            offset = round(max(-1, min(1, (i - 116) / 19)) * p.up)
            tilted.paste(head.crop((i, 84, i + 1, 144)), (i, 84 - offset))
        head = tilted.transpose(0)
    im.alpha_composite(head, (p.hx, p.hy))
    return im


def frame(p, dress=True):
    im = Image.new("RGBA", (960, 540))
    im.paste(draw(p, dress), (p.x - 120, p.y - 240))
    return im
