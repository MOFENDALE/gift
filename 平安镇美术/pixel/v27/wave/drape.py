"""冬青衫动褶：肘内收三道，袖边迟于腕，裙下两膝轮流顶起裥边。"""

from functools import lru_cache

import numpy as np
from fingers import palm
from lin.cloth import Paper, ink
from lin.pose import pieces, segment
from PIL import Image

# 落袖有回摆。挤褶、垂边、袖口绕腕露出的花心位置单独计时。
FOLD = [
    (0, 0, 0, 0),
    (21, 0, -1, 0),
    (32, 0, 1, 0),
    (45, 0, -1, 0),
    (55, 0, 1, 0),
    (60, 0, 0, 0),
    (66, 0, -1, 0),
    (72, 1, -2, 0),
    (76, 2, -3, 0),
    (81, 3, -2, 1),
    (84, 4, -1, 3),
    (88, 4, 0, 4),
    (95, 3, -1, 4),
    (103, 4, -1, 4),
    (110, 4, 0, 4),
    (117, 3, -1, 2),
    (122, 2, -2, 1),
    (126, 1, -2, 0),
    (132, 0, 1, 0),
    (139, 0, -1, 0),
    (145, 0, 0, 0),
]


@lru_cache(None)
def panel(bend, sag, roll):
    # 局部 x 正向朝肘窝。袖轴只定穿插位置，肘窝、布脊和袖贴按受力相位改画。
    _, plain = pieces(False)
    p = Paper(31, 53)
    p.paste(plain, -15, 0)
    if bend:
        p.stitch("A", -7, 9, -1, 7, 6, 9 + bend, 9, 10 + bend)
        p.stitch("D", -5, 10, -1, 9, 5, 10 + bend)
        p.stitch("B", 8, 9 + bend, 3, 11 + bend, -4, 13 + bend)
        p.stitch("E", 8, 10 + bend, 4, 12 + bend, 0, 13 + bend)
        p.stitch("A", 7, 11 + bend, 4, 14 + bend, 0, 15 + bend)
        p.stitch("C", -7, 10, -8, 16, -6, 20 + bend)
        p.stitch("E", -7, 12, -7, 16, -5, 20 + bend)
        p.stitch("D", -8, 19, -3, 23 + bend, -2, 27 + bend)
        if bend >= 3:
            p.patch(2, 17, "..DBAAAAB/.DEEDECA/DEEGFDC/..DCCB")
            p.stitch("F", 3, 20, 6, 18, 8, 18)
            p.stitch("B", 7, 22, 6, 25, 3, 28)
        # 替换袖上半朵花；上举后花移入暗面，底襟露出亮沿。
        p.patch(-3 + roll, 36, "..a../.cbc./cegec/.cec./..c..")
        p.stitch("e", -10, 47, -7, 48, -3, 49, 0, 49)
        p.stitch("C", -10, 49, -3, 51, 4, 51, 10, 49)
    # 将布脊顺向错开，袖边在急抬时下垂，回落时领先。保持肘点与腕根。
    cloth = Image.new("RGBA", (31, 53))
    for j in range(53):
        dx = round(sag * min(1, max(0, (j - 6) / 24)))
        cloth.paste(p.im.crop((0, j, 31, j + 1)), (dx, j))
    return cloth


def raised(arm, fold):
    sh, el, wr, key = arm

    def draw(b):
        b.paste(palm(key), wr[0] - 40, wr[1] - 40)
        segment(b, pieces(False)[0], sh, el, 7, 40)
        segment(b, panel(*fold), el, wr, 8, 50 + fold[0] // 2)

    return draw


# 先左后右局部顶裥，着地后余波过裙中线，摆梢错开。幅度为下缘提起的原粒。
PLEAT = [
    (0, 0, 0, 0),
    (16, 0, 0, 0),
    (21, 2, 0, 0),
    (27, 6, 0, -1),
    (31, 3, 0, -1),
    (35, -1, 0, 2),
    (41, 0, 2, 1),
    (46, 0, 5, 0),
    (51, 1, 6, -2),
    (56, 0, 1, 0),
    (59, 0, -1, 1),
    (65, 0, 0, 0),
    (75, 0, 1, 0),
    (81, 0, 0, 1),
    (89, 0, 0, 0),
    (121, 0, 0, 0),
    (129, 1, 0, -1),
    (137, 0, 0, 0),
]


def pleat(layer, lifts, drop, hem):
    left, right, ripple = lifts
    if not any(lifts):
        return
    # 裙边上方不动；按裤腿在布下的压点改变金边轮廓和裥亮暗。只在裥裙高度工作。
    top = 178 + drop
    roi = (54, top, 186, top + 49)
    cloth = np.array(layer.crop(roi))
    v, u = np.indices(cloth.shape[:2])
    x = u - 66 - hem
    profile = np.interp(
        x,
        [-60, -43, -33, -24, -16, -5, 4, 15, 26, 34, 43, 60],
        [
            0,
            0,
            left * 0.6,
            left,
            left * 0.6,
            ripple,
            ripple * 0.5,
            right * 0.4,
            right,
            right * 0.7,
            0,
            0,
        ],
    )
    pull = v / 42
    src = np.rint(v + profile * pull).clip(0, len(cloth) - 1).astype(int)
    cloth = cloth[src, u]
    if max(left, right) >= 3:
        ridge = x + 24 if left > right else x - 26
        highlight = (
            (ridge >= -2) & (ridge < 1) & (v > 11) & (v < 30) & (cloth[:, :, 3] > 0)
        )
        for a, b in [("2", "3"), ("1", "2"), ("3", "4")]:
            m = highlight & (cloth[:, :, 0] == ink[a][0])
            cloth[m] = ink[b]
            highlight[m] = False
    layer.paste(Image.fromarray(cloth), roi)
