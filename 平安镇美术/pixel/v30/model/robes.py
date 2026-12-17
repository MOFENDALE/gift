"""B 团绒小冬衣、C 云肩百褶襦。"""

from .face import Pen
from .palette import BLOOM, LEAF, TOGGLE


def peach(im, t, lean):
    p = Pen(im, 120, 143)
    q = p.fill
    line = p.line
    k = round(t * 1.55)
    s = 1 if t < 8 else 0
    for i, c in [(0, "q"), (1, "a"), (3, "r"), (6, "m")]:
        w = 28 + s - i
        q(
            c,
            lean - 12,
            -4,
            lean + 12,
            -4,
            w - 5,
            13,
            w - 6,
            22,
            w,
            39,
            w - 1,
            46,
            w - 5,
            50,
            0,
            53,
            -w + 4,
            50,
            -w,
            45,
            -w,
            36,
            -w + 6,
            23,
            -w + 5,
            11,
        )
    q("c", -17, 6, 5, 12, 10, 23, -4, 21, -17, 22, -13, 17)
    q("c", -16, 26, -11, 28, -6, 26, 2, 28, 3, 45, -17, 43, -22, 39)
    q("r", -21, 22, -9, 25, -7, 24, 2, 25, -17, 23)
    line("a", k - 1, 10, k + 4, 17, k + 4, 40)
    line("y", k - 1, 10, k + 3, 17, k + 3, 40)
    for i in range(3):
        p.dot(k - 1, 14 + 9 * i, TOGGLE)
    for i in range(-3, 4):
        y = 4 + 4 - abs(i)
        x = i * 5 + lean
        p.oval("Y", x - 5, y - 5, 11, 10)
        p.oval("w", x - 5, y - 6, 11, 10)
        p.oval("L", x - 4, y - 7, 10, 10)
    p.dot(k - 4, 7, "...ggg/..yfHfy/.gyHJhyg/.yJHTTHf/.gyJTJgy/..gyyy/...gf")
    for x in range(-28, 29):
        e = 53 - round(4 * (abs(x) / 28) ** 2)
        for j, c in enumerate("qywwLLfyTJTDy"):
            line(c, x, e - j, x, e - j)
        if x % 7 == 0:
            p.dot(x - 1, e - 11, ".g/fhf/.f")
            p.dot(x - 1, e - 3, ".L/Lw/.y")
    # 侧身的金梅压在前幅，不落到袖影里。
    x = k - 17
    p.dot(x - 5, 32, BLOOM)
    p.dot(x + 2, 26, "y.f.f/fhghy/.yhy/yfgf/.y.y")
    p.dot(x - 5, 27, LEAF)
    line("y", x - 1, 35, x + 4, 32, x + 4, 30)


def skirt(im, t, lean):
    # 卷边裙、内藏褶和靛蓝倒影。前幅遮在最上，后片在左侧掠开。
    p = Pen(im, 120, 164)
    q = p.fill
    line = p.line
    k = round(t * 1.68)
    radius = 30 - (t == 8) * 4
    for i, c in [(0, "k"), (1, "A"), (3, "e")]:
        w = radius - i
        q(
            c,
            -18,
            -7,
            18,
            -6,
            w - 4,
            25,
            w,
            43,
            w - 8,
            46,
            3,
            45,
            -4,
            47,
            -w + 7,
            47,
            -w,
            44,
            -w + 4,
            23,
        )
    for i, x in enumerate(range(-23, 24, 6)):
        base = x + int(x / 7)
        top = round(0.62 * x)
        bottom = 44 + (i % 3)
        q("F", top, 2, base - 3, bottom, base + 3, bottom, top + 3, 2)
        q("G", top, 6, base - 2, bottom, base, bottom, base, 24)
        line("e", top + 2, 18, base + 2, 42)
        line("y", base - 2, bottom - 3, base + 2, bottom - 3)
        if i % 2 == 0:
            p.dot(base - 1, bottom - 8, ".J/JHJ/.J")
    # 垂下的交领赤绫外层
    q(
        "q",
        -18,
        -20,
        15,
        -22,
        21,
        -6,
        20,
        2,
        27,
        22,
        26,
        28,
        k + 9,
        33,
        k - 6,
        31,
        -25,
        26,
        -19,
        1,
        -22,
        -10,
    )
    q(
        "a",
        -19,
        -20,
        16,
        -21,
        20,
        -6,
        18,
        2,
        26,
        22,
        25,
        27,
        k + 9,
        32,
        k - 6,
        30,
        -24,
        25,
        -18,
        2,
    )
    q("r", -16, -17, 13, -20, 17, -5, 16, 4, 24, 25, k + 9, 30, -20, 24, -16, 5)
    q("m", -14, -17, 10, -16, 13, -3, 10, 2, k + 6, 29, -17, 23, -12, 4)
    q("c", -12, -18, 5, -16, 1, -5, -12, -6, -9, -8)
    q("c", -10, 2, 1, 8, -3, 26, -16, 23)
    # 水波斜襟，花与结不压一路直线。
    for i, c in [(2, "q"), (1, "y"), (0, "f")]:
        line(
            c,
            k + 1 + i,
            -18,
            k + 5 + i,
            -11,
            k + 3 + i,
            -4,
            k + 4 + i,
            5,
            k + 2 + i,
            11,
            k + 3 + i,
            19,
            k - 2 + i,
            26,
            k - 6 + i,
            29,
        )
        line(c, -24, 25 - i, k - 6, 30 - i, k + 9, 32 - i, 25, 27 - i)
    for x, y in [(k + 1, -10), (k, 7), (k - 2, 18)]:
        p.dot(x, y, "...g/gyhffy/.yhg.g/..g")
    for i, c in enumerate("qgDJJTg"):
        line(c, -18, -5 + i, 2, -3 + i, k + 6, -5 + i, 19, -4 + i)
    p.dot(k - 5, -5, "...ggy/..gfhhf/.yfhJJHy/ghfJTTHfy/.yyHJHfg/..gyfgg/...fy")
    b = k - 17
    line("y", b - 3, 25, b + 2, 20, b + 3, 12, b + 7, 8)
    p.dot(b, 10, BLOOM)
    p.dot(b - 4, 14, LEAF)
    p.dot(b - 5, 18, ".yf./fyhf/.gfg/y.yf")
    p.dot(b + 5, 10, ".h/yf")
    line("T", k - 2, 1, k - 5, 18)
    line("J", k - 1, 1, k - 4, 18)
    p.dot(k - 6, 15, ".fy/.HJ/.JT/.D/.y/fhy/gyg/ygy/y.y")
    # 后片披帛
    q("D", -15, -3, -20, -7, -25, 7, -24, 20, -34, 30, -31, 32, -22, 31, -18, 22)
    q("T", -17, -3, -19, -3, -22, 11, -24, 22, -31, 30, -24, 29, -19, 19)
    line("J", -18, 1, -22, 20, -26, 26)
    p.dot(-30, 26, ".yf/yhf/.y")


def mantle(im, t, lean):
    p = Pen(im, 120 + lean, 134)
    q = p.fill
    line = p.line
    k = round(t * 1.8)
    # 两重云肩，右前落梅领珠，近肩金缘翘起。
    for y, c in [(2, "q"), (1, "g"), (0, "f"), (-1, "a"), (-3, "r")]:
        q(
            c,
            -14,
            -7,
            11,
            -8,
            22,
            1,
            26,
            10 + y,
            20,
            10 + y,
            17,
            13 + y,
            12,
            11 + y,
            k,
            18 + y,
            k - 5,
            20 + y,
            k - 10,
            14 + y,
            -8,
            13 + y,
            -13,
            16 + y,
            -19,
            13 + y,
            -31,
            14 + y,
            -29,
            8,
            -25,
            2,
        )
    q("m", -18, -4, -11, -4, -2, 3, -10, 10, -20, 6, -27, 10, -24, 2)
    for y, c in [(2, "Y"), (1, "w"), (0, "L")]:
        q(c, -12, -9, 9, -9, 15, 2, k - 2, 10 + y, -10, 4 + y, -19, 4 + y, -16, -3)
    q("w", -18, 1, -12, 1, -9, 3, 2, 4, k - 2, 4, k - 2, 9, -1, 5, -12, 6)
    for px, py in [(-14, 0), (-9, 1), (-3, 3), (3, 5), (9, 4)]:
        p.dot(px, py, "..wL/Lw.L/..L")
    line("Z", -16, 5, -9, 7, k - 2, 11, 14, 4)
    p.dot(13, 6, "..y/...fy/y..f/.yg")
    p.dot(-21, 1, BLOOM)
    p.dot(-25, 6, "..f/yf")
    p.dot(
        k - 7, 8, "....g/..fygyf/.gyhfhy/gfhJJHfg/.gfJTHy/..gyyg/...gf/...y/...J/...T"
    )
    line("y", -20, 7, -11, 9, -5, 7)
