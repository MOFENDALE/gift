"""牵手、空手、探指和回礼。变袖长时让绒口和手保留本身的格子。"""

from v26.he.ink import bands, paper, stamp
from v26.he.sleeves import FIST, held, reaching, rising

from .body import BORDER, sleeve
from .timing import RELEASE, track


def hanging(far, dx, dy, elbow):
    # 前臂过侧缝后绒口才跟上；缩短只落在上臂与肘褶。
    out = paper()
    src = sleeve(far)
    for y in range(135, 191 + dy):
        sy = y - dy if y >= 166 + dy else 135 + round(31 * (y - 135) / (31 + dy))
        (x,) = track(
            sy,
            [
                (135, 4 if far else 0),
                (154, elbow),
                (176, dx),
                (190, dx + round((dx - elbow) * 0.24)),
            ],
        )
        out.paste(src.crop((80, sy, 160, sy + 1)), (80 + x, y))
    return out


def point(f):
    # 先伸一指，再把臂送直；松开时逆序合拳。
    (n,) = track(
        f,
        [
            (160, 0),
            (166, 4),
            (170, 6),
            (175, 9),
            (179, 12),
            (184, 14),
            (186, 15),
            (189, 14),
            (202, 14),
            (210, 12),
            (215, 9),
            (221, 6),
            (226, 3),
            (232, 0),
        ],
    )
    return n


def free_arm(f, dx, dy):
    if 160 <= f <= 232:
        n = point(f)
        arm = rising(n) if n < 6 else reaching(n - 6)
        return arm, 0, 7 + (1 if 190 <= f <= 201 else 0)
    return hanging(True, dx, dy, round(dx * 0.55) + 2), 0, 0


# 拇指外翻，掌背收窄，指组分开。
WAVE = """
.....XY
..XY.XVY.XY
..YVYXVYYVY
..YVYUVYYVY
..YVUVVUVUYXY
..XUUVVUUVYVY
..XVVVVUVVUUY
XYXVVVVVVVUY
YUUVVVVVVVUY
XUVUVVVVVVUY
.YUUVVVVVUZY
..YUVVVVUUY
...XUUVUZY
....YUUZY
....XZZYX"""
SIDE = """
...XY
..XVVYXY
..YVUVVVY
..YVUVVVY
..YUVVVUY
..YUVVVUY
..XVVVVUY
XYXVVVVUY
YUZVVVVUY
.YUUVVUUY
..XUVVUY
...YZZY"""
HALF = """
.....XY
..XYXUUY
..YVYVVUY
..YVUVVUY
..YVUVVUY
..YVUVVUY
..XVVVVUY
XYUVVVVUY
YUZVVVVUY
YUVVVVVUY
.XUVVVUUY
..YUUVUY
...XZZY"""
BENT = """
...XYYXY
..XUVUVUY
..YVUVVVUY
..YUUVVUUY
..XZUVVVUY
XYUVVVVUUY
YUZVVVVVUY
YUVVVVVVUY
.XUVVVVUUY
..YUVVUUY
...XUZZY"""


# 斜腕先松拇根，第二拍食、中指才展开；掌根压在绒边后。
UNFOLD = """
.XXYX
XUVVUYXY
YVVYUVVUY
YUUVZVVVUY
.YZUVVVUUY
.XYUVVVUZY
..XZUVVUUUY
...XUUUUZY
....XZZZY
.....XYX"""
TURN = """
.XYX
.YVVYXY
.YVUVVVY
.XUUVVVUY
..YUVVVUY
..YUVVVUYXY
..XVVVVVUUY
...YVVVVUUY
...XUVVVUY
....YUUUZY
.....YZZY
......XX"""


def wave(f):
    # 袖上口、肘窝、掌根不共用一个角度。
    wx, wy = track(
        f,
        [
            (364, -46, 145),
            (366, -46, 131),
            (370, -37, 119),
            (372, -35, 118),
            (377, -46, 122),
            (380, -47, 123),
            (385, -36, 119),
            (387, -35, 119),
            (393, -45, 123),
            (396, -44, 124),
            (400, -40, 122),
            (404, -43, 128),
            (408, -46, 145),
        ],
    )
    ex, ey = track(
        f,
        [
            (363, -31, 152),
            (367, -34, 150),
            (373, -32, 146),
            (381, -36, 148),
            (388, -32, 145),
            (395, -36, 147),
            (400, -34, 148),
            (409, -31, 152),
        ],
    )
    im = paper()
    bands(
        im,
        f"""Omactvtcam
135 -21 -20 -20 -20 -18 -16 -14 -13 -12 -11 -10
139 {ex - 2} {ex - 1} {ex + 2} {ex + 6} -22 -20 -15 -12 -10 -9 -8
145 {ex - 8} {ex - 7} {ex - 5} {ex - 2} {ex + 4} -19 -15 -13 -12 -11 -10
151 {ex - 7} {ex - 6} {ex - 3} {ex - 1} {ex + 5} -24 -20 -18 -17 -15 -14
{ey + 9} {ex - 3} {ex - 2} {ex - 1} {ex} {ex + 2} {ex + 3} {ex + 4} {ex + 6} {ex + 7} {ex + 8} {ex + 9}""",
    )
    stamp(im, -25, 139, "....tvvv/..tvvvvv/.ctvvvv/..tttt/..rcccct/...rrr")
    ey = max(ey, wy + 12)
    bands(
        im,
        f"""Omactvtcam
{wy + 4} {wx - 10} {wx - 9} {wx - 8} {wx - 7} {wx - 4} {wx - 2} {wx + 5} {wx + 8} {wx + 9} {wx + 10} {wx + 11}
{ey - 4} {ex - 10} {ex - 9} {ex - 8} {ex - 6} {ex - 3} {ex} {ex + 3} {ex + 5} {ex + 6} {ex + 7} {ex + 8}
{ey} {ex - 9} {ex - 8} {ex - 7} {ex - 4} {ex - 1} {ex + 2} {ex + 4} {ex + 5} {ex + 6} {ex + 7} {ex + 8}
{ey + 5} {ex - 5} {ex - 4} {ex - 3} {ex} {ex + 1} {ex + 2} {ex + 3} {ex + 4} {ex + 5} {ex + 6} {ex + 7}""",
    )
    stamp(im, ex - 6, ey - 7, "...gg/..gyfy/..ygy/..g..g/...gfy/...gy/..gg")
    dots = (
        SIDE
        if f < 367 or f >= 406
        else HALF
        if f < 368 or f >= 405
        else BENT
        if f in (377, 378, 379, 393, 394, 395)
        else WAVE
    )
    slant = {364: 2, 365: 1, 407: 1, 408: 2}.get(f, 0)
    if slant:
        stamp(
            im,
            wx - (9 if slant == 2 else 8),
            wy - (7 if slant == 2 else 10),
            UNFOLD if slant == 2 else TURN,
        )
    else:
        rows = dots.strip().splitlines()
        tilt = max(-3, round((wx - ex) / 3))
        for i, row in enumerate(rows):
            stamp(
                im,
                wx - 6 + round(tilt * (len(rows) - i) / len(rows)),
                wy - len(rows) + i + 2,
                row[::-1],
            )
    if slant:
        # 斜袖绒口在上方，收掉直袖在它下方露出的旧轮廓。
        im.paste((0, 0, 0, 0), (wx + 110, wy + 4, wx + 114, wy + 9))
    for i, row in enumerate(reversed(BORDER.strip().splitlines())):
        for j, c in enumerate(row):
            if c != ".":
                u = j - 10 + round((ex - wx) * i / (ey - wy + 6))
                stamp(im, wx + u, wy + i - 1 - round(slant * u / 4), c)
    return im


def elbow(dx, dy):
    # 前臂提起时肘窝收一折，而非直接截短肘下沿。
    lift = max(0, min(4, round((140 - dy) * 0.29)))
    arm = held(dx, dy, 0)
    if lift:
        for k in range(10):
            col = -34 + k
            old = arm.crop((120 + col, 149, 121 + col, 161))
            arm.paste((0, 0, 0, 0), (120 + col, 149 - lift, 121 + col, 161))
            arm.paste(old, (120 + col, 149 - lift + round(lift * k / 10)))
        stamp(
            arm,
            -34,
            145 - lift,
            "..aarrc/.arrcct/.rccctt/mrrcctt/marrccr/maarrrc/.maacc",
        )
        stamp(arm, -32, 149 - lift, "...tcccr/..tccr/...raacc/..ccctc")
    return arm


def near_arm(f, dx, dy, sx, sy, sway):
    if f <= 266:
        ax = min(-35, dx - sx)
        arm = elbow(ax, dy - sy - 6)
        if f >= RELEASE:
            stamp(arm, ax - 6, dy - sy - 7, FIST)
        return arm, dx - ax, sy + 6
    if f in (363, 409):
        arm = elbow(-45, 144)
        stamp(arm, -50, 138, FIST)
        return arm, sx, sy + 6
    if 364 <= f <= 408:
        return wave(f), sx, sy
    if 354 <= f < 363 or 409 < f <= 418:
        (n,) = track(f, [(354, 0), (362, 6), (410, 6), (418, 0)])
        arm = rising(n) if n < 6 else reaching(0)
        return arm.transpose(0), sx, sy + 7
    if f < 270:
        arm = reaching(f == 267).transpose(0)
        return arm, 1 - (f - 267), 6 + sy + 2 * (f - 267)
    if f < 276:
        n = 275 - f
        return rising(n).transpose(0), 5 + sx, 4 + sy
    if f < 282:
        hand_x, hand_y = track(f, [(276, -28, 177), (279, -21, 179), (282, -18, 178)])
        return (
            hanging(
                False, hand_x + 19 - sx, hand_y - 178, round((hand_x + 19 - sx) * 0.6)
            ),
            sx,
            0,
        )
    dx, dy = track(
        f,
        [
            (280, -2, -1),
            (310, -4, -3),
            (339, -2, 0),
            (353, -7, -1),
            (419, -7, -2),
            (425, -1, 0),
            (435, 0, -3),
            (444, -4, -2),
            (479, -2, 0),
        ],
    )
    if f < 350:
        dx += sway
    return hanging(False, dx, dy, round(dx * 0.6)), sx, sy
