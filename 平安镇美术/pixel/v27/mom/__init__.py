"""晚娘 · 冬青衫。服料、滚边和绣鞋沿用同角色 V2.6 原画。"""

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

src = str(Path(__file__).resolve().parents[2] / "v26")
if src not in sys.path:
    sys.path.append(src)
from lin.cloth import Paper
from lin.cloth import ink as ink
from lin.pose import bodice, boot, pieces, segment
from palm import hand

from .face import CUT, face


def sleeve(b, arm, near, style):
    if callable(arm):
        arm(b)
        return
    sh, el, wr, key = arm
    if key is not None:
        if isinstance(key, Image.Image):
            p = key
        else:
            p = hand(key)
            if (key == "relax" and not near) or (key == "far" and near):
                p = p.transpose(0)
            if key in ("relax", "far") and style != "A":
                w, h = (86, 76) if style == "B" else (90, 72)
                p = p.resize((w, h), 0)
        b.paste(p, wr[0] - p.width // 2, wr[1] - p.height // 2)
    cap, cuff = pieces(near)
    segment(b, cap, sh, el, 7, 40)
    segment(b, cuff, el, wr, 8, 50)


@lru_cache(64)
def dress(style, chest):
    n, h, sh, waist, hips, edge, w = CUT[style]
    form = chest if chest in ("front", "back", "side") else "three"
    if chest == "rear":
        form = "back"
    layer = Paper()
    layer.im.paste(bodice(form))
    if chest in ("between", "edge", "side"):
        # 斜襟缠到胁下，金花从一整枝转到仅余两瓣，窄袖遮住近侧。
        if chest == "side":
            layer.patch(-5, 152, "EEFFEE/EEFFEE/EEFFEE/EEFFEE/EEFFEE")
            layer.stitch("c", 0, 162, 5, 155, 8, 144)
            layer.stitch("e", 4, 155, 7, 151, 8, 148)
            layer.patch(3, 152, "..cc/.cegc/..ea/.cg/..c")
            layer.patch(6, 144, "..g/.cec/cgeg/.ca")
            layer.patch(1, 158, "..g/.cec/cgec/.ea")
        if chest == "edge":
            for y in range(118, 163):
                layer.stitch("D", -13, y, -8, y)
            layer.stitch("E", -11, 132, -12, 145, -13, 155)
            layer.stitch("c", -6, 157, -3, 151, -2, 146)
        if chest == "between":
            layer.stitch("G", -7, 124, -4, 121, 1, 120)
    cloth = np.asarray(layer.im)
    ys = np.arange(222)
    levels = [0, n + h - 13, n + h - 2, sh, waist, hips, edge, 221]
    srcy = np.rint(np.interp(ys, levels, [0, 33, 47, 61, 106, 130, 169, 221])).astype(
        int
    )
    widths = np.interp(ys, levels, [1, w, w, w, w - 0.03, w + 0.02, w, 1.03])
    cols = np.rint((np.arange(-54, 54) / widths[:, None]) + 120).astype(int)
    # 领口、盘扣、袄花、下裥分区移动；中间相不拿整件衣服一起挤扁。
    turn = {"half": -2, "between": 3, "edge": 5, "rear": -4}.get(chest, 0)
    if turn:
        xf = cols - 120
        factor = np.interp(
            srcy,
            [46, 52, 64, 73, 98, 108, 120, 154, 174, 198, 221],
            [0, 0.1, 0.9, 1, 1, 0.45, 0.7, 1, 0.15, -0.56, -0.8],
        )
        if chest == "half":
            factor[srcy > 108] = 0
        amount = turn * factor[:, None]
        border = np.clip((abs(xf) - 14) / 10, 0, 1)
        cols = cols - np.rint(
            amount * (1 - border)
            + np.sign(xf) * border * (srcy[:, None] < 100) * (-int(turn > 0))
        ).astype(int)
    out = cloth[srcy[:, None], cols]
    if chest in ("between", "edge"):
        side = dress(style, "side")
        edge = chest == "edge"
        # 领巾远瓣没入肩内，近瓣的暖边长到锁骨。
        y, x = np.mgrid[:222, :108]
        sel = (y > h + n - 12) & (y < sh + 8) & (x > 54 + (4 if edge else 9))
        sel |= (y >= sh + 8) & (y < waist - 4) & (x > 54 + (9 if edge else 15))
        sel |= (y > hips + 36) & (x > 54 + (-8 if edge else 9))
        out[sel] = side[sel]
    return out


Y, X = np.mgrid[:232, -54:54]


def robe(b, cloth, sh, waist, hips, edge, dx, turn, shift, hip, hem, stride, drop):
    ys = np.arange(232)
    bend = np.interp(
        ys,
        [0, sh - 9, sh + 12, waist, hips, edge, 221],
        [dx, dx, dx + turn, shift + hip, shift + hip, shift + hem * 0.27, shift + hem],
    )
    # 跨步时摆腿挑边，承担重量的一侧提髋，裥宽随髋压紧。
    if hip or stride:
        weight = np.interp(ys, [sh, waist, hips, edge, 221], [0, 1, 0.86, 0.35, 0])[
            :, None
        ]
        sweep = np.clip((Y - hips) / (221 - hips), 0, 1)
        lift = np.maximum(0, X * stride / 100) * sweep**2 + weight * X * hip / 32
        y = np.rint(Y + lift).astype(int).clip(0, 221)
        x = (
            np.rint(
                54
                + X
                - stride * sweep * 0.36 * np.clip(1 - abs(X) / 36, 0, 1)
                + weight * hip * X / 38
            )
            .astype(int)
            .clip(0, 107)
        )
        cloth = cloth[y, x].copy()
        cloth[Y + lift > 221.5] = 0
    j, i = np.nonzero(cloth[:, :, 3])
    xc = i - 54 + 120 + np.rint(bend[j]).astype(int)
    canvas = np.zeros((256, 240, 4), np.uint8)
    canvas[j + drop, xc] = cloth[j, i]
    b.im.alpha_composite(Image.fromarray(canvas))


def render(
    view="three",
    mood="calm",
    chest="three",
    lean=0,
    drop=0,
    shift=0,
    hem=0,
    near=None,
    far=None,
    feet=None,
    blink=0,
    gaze=0,
    swing=0,
    nod=0,
    turn=0,
    lock=0,
    hip=0,
    stride=0,
    style="B",
):
    b = Paper()
    _n, _h, sh, waist, hips, edge, w = CUT[style]
    if feet is None:
        foot = {"A": 13, "B": 14, "C": 15}[style]
        feet = [(foot, 235, 0), (-foot, 239, 0)]
    if callable(feet):
        feet(b)
    elif feet:
        for i, (x, y, tilt) in enumerate(feet):
            boot(
                b, x, y, not i, tilt, chest in ("front", "back") and i, chest == "back"
            )
    dx = lean + shift
    sx = round(19 * w)
    if far is None:
        far = (
            (sx + dx, sh + drop),
            (sx + 9 + shift, sh + 33 + drop),
            (sx + 12 + shift, waist + 23 + drop),
            "far",
        )
    if near is None:
        near = (
            (-sx + dx, sh - 1 + drop),
            (-sx - 6 + shift, sh + 34 + drop),
            (-sx - 7 + shift, waist + 27 + drop),
            "relax",
        )
    sleeve(b, far, False, style)
    cloth = dress(style, chest)
    robe(b, cloth, sh, waist, hips, edge, dx, turn, shift, hip, hem, stride, drop)
    sleeve(b, near, True, style)
    mirror = view.startswith("left-")
    a = face(
        style,
        view,
        mood,
        blink,
        gaze,
        -swing if mirror else swing,
        nod,
        -lock if mirror else lock,
    )
    if mirror:
        a = a.transpose(0)
    b.paste(a, dx - a.width // 2, drop)
    return b.im


def stand(style="B"):
    return render(style=style)
