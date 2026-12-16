"""原狮 O，按原姿势在 384 工作格内落笔，不从成片、旧 B 或 C 取色。"""

import sys
from math import atan2, cos, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from . import thread

# 与 V2.8 共用原狮套准口径；不把旧 fine 注册为顶层包。
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from v28.fine import _anchors, _brush, _lock, _wing

sys.path.pop(0)


def _center(pt, color, radius):
    # V28 的最密色块在同票时会换边；在局部沿材质收拢两次，不直接把笔钉在色块格心。
    x, y = pt
    x0, y0 = max(0, round(x / 2) - 14), max(0, round(y / 2) - 14)
    v, u = color[y0 : y0 + 28, x0 : x0 + 28].nonzero()
    u, v = 2 * (u + x0) + 0.5, 2 * (v + y0) + 0.5
    for _ in range(2):
        w = np.clip((radius**2 - (u - x) ** 2 - (v - y) ** 2) / 185, 0, 1)
        x, y = np.average([u, v], axis=1, weights=w)
    return x, y


def locate(im):
    """只看本格。不用上一格的位移猜下一格，也不依赖动作表。"""
    marks = _anchors(im)
    if not all(marks):
        raise ValueError("需要未镜像的原狮；未找到全部六个笔位")
    mirror, cap, knot, tail, near, hind = marks
    r, g, b, _ = np.asarray(im, dtype=np.int16).transpose(2, 0, 1)
    cap = _center(cap, (r > 159) & (g < 130) & (r > g + 96), 18)
    tail = _center(tail, (r > 218) & (g > 172) & (b > 153), 22)
    foot = (r > 210) & (g > 130) & (b < 164) & (r > b + 78)
    near = _center(near, foot, 24)
    hind = _center(hind, foot & (2 * np.arange(192)[:, None] + 0.5 > hind[1] - 11), 23)
    x, y = knot
    # 大摆幅下两翼在竖向交叠。先在原扣附近找杏色内芯，再按两片亮缎的连线定角。
    x0, y0 = round(x / 2) - 18, round(y / 2) - 18
    r, g, b = (ch[y0 : y0 + 36, x0 : x0 + 36] for ch in (r, g, b))
    v, u = np.mgrid[y0 : y0 + 36, x0 : x0 + 36] * 2 + 0.5
    core = ((u - x) ** 2 + (v - y) ** 2 < 81) & (r >= 239) & (g > 180) & (b > 115)
    if not core.any():
        raise ValueError("未找到菱扣内芯")
    x, y = np.average([u[core], v[core]], axis=1, weights=g[core] - 168)
    angle = _wing(im, knot)
    for _ in range(2):
        side = (u - x) * cos(angle) + (v - y) * sin(angle)
        h = (v - y) * cos(angle) - (u - x) * sin(angle)
        # 翼边缓收权重，避免旋转时进出一粒亮点带歪整道褶。
        w = ((g > r + 36) & (b > g * 0.56)) * np.maximum(0, g - 106)
        w = (
            w
            * np.clip((4 - h) / 6, 0, 1)
            * np.clip((17 + h) / 5, 0, 1)
            * np.clip((abs(side) - 6) / 4, 0, 1)
            * np.clip((30 - abs(side)) / 6, 0, 1)
        )
        if not w[side < 0].any() or not w[side > 0].any():
            raise ValueError("未找到两翼亮缎")
        left, right = [np.average([u[m], v[m]], axis=1, weights=w[m]) for m in (side < 0, side > 0)]
        dx, dy = right - left
        angle = atan2(dy, dx)
    return (mirror, cap, (x, y), tail, near, hind), angle


def refine(im192):
    """只接未镜像、无背景的 V2.1 斜面狮；返回新的 384×384 RGBA。"""
    if im192.size != (192, 192) or im192.mode != "RGBA":
        raise ValueError("需要原狮 RGBA 192×192")
    out = im192.resize((384, 384), Image.Resampling.NEAREST)
    if not im192.getbbox():
        return out
    (mirror, cap, knot, tail, near, hind), angle = locate(im192)
    turn = atan2(cap[0] - mirror[0], mirror[1] - cap[1]) - 0.15
    # 烘焙台的结心绕胯轴分两次旋转；解回未转的衣片，避免被面跟着缎翼滑动。
    a = angle * 0.42 / 0.77
    hip = (knot[0] + 10.67 * sin(a) - 18.4 * sin(angle), knot[1] + 10.67 * (1 - cos(a)) + 18.4 * (cos(angle) - 1))
    # 保护整圈边缘母格。眼、帘、睫沿用旧禁区，另锁鼻球、两腮、须至颌底。
    edge = im192.getchannel("A").filter(ImageFilter.MinFilter(3)).point(lambda v: 255 if v == 255 else 0)
    lock = edge.resize(out.size, 0)
    mask = _brush(ImageDraw.Draw(lock), mirror, turn)
    _lock(mask)
    mask(0, -101, 19, 108, 19, 106, 80, 77, 108, 52, 148, 15, 175, -25, 180, -60, 151, -97, 95, fill=True)
    # 保留延迟吊珠的扫幅，防止衣上的金线划到铃上。
    _brush(ImageDraw.Draw(lock), knot, angle)(0, -12, 16, 12, 16, 16, 54, -16, 54, fill=True)
    patch = Image.new("RGBA", out.size)
    draw = ImageDraw.Draw(patch)
    head = _brush(draw, mirror, turn)
    bow = _brush(draw, knot, angle)
    waist = _brush(draw, hip)
    feet = [(_brush(draw, near), False), (_brush(draw, hind), True)]
    r, g, b, _ = np.asarray(im192, dtype=np.int16).transpose(2, 0, 1)

    def sew(material=None):
        amount = ImageChops.darker(lock, patch.getchannel("A"))
        if material is not None:
            clip = Image.fromarray(material).convert("L").resize(out.size, 0)
            amount = ImageChops.darker(clip, amount)
        out.paste(patch.convert("RGB"), mask=amount)
        patch.paste((0, 0, 0, 0), (0, 0, 384, 384))

    thread.collar(_brush(draw, (mirror[0] + 10 * cos(turn), mirror[1] + 10 * sin(turn)), turn))
    thread.hem(waist)
    thread.tail(_brush(draw, tail, atan2(tail[0] - hip[0], hip[1] - tail[1]) - 0.8))
    for p, rear in feet:
        thread.fleece(p, rear)
    sew((r > 195) & (g > 144) & (b > 132) & (r - b < 112))
    thread.coat(waist)
    for p, rear in feet:
        thread.cuff(p, rear)
    sew((r > 135) & (g < 196) & (r > b + 67) & (r > g + 40))
    for p, rear in feet:
        thread.toes(p, rear)
    sew((r > 180) & (r > b + 69) & (g > 111))
    thread.silk(bow)
    sew((g > r + 22) & (b > r + 14))
    thread.clasp(bow)
    sew((r > 152) & (r > b + 46) & (g > 75))
    thread.pom(_brush(draw, cap, turn))
    thread.mount(head)
    sew((r > 125) & (r > g + 24) & (r > b + 52))
    thread.crown(head)
    sew()
    return out
