"""送福时的尾向。沿用原画的卷梢、髋部锚点和 80 节等长尾骨。"""

from types import FunctionType

import numpy as np
import stage61  # noqa: F401  注册共用画笔路径

import tail  # isort: skip


def spine(p):
    """返回与 tail.spine 相同的 81 个世界坐标，深度从尾根起算。"""
    # 手造姿没有滞后谱时，正向保留原笔，转到左侧的过程中再摆到另一面。
    s = getattr(p, "swing", 1 + 2 * min(0, getattr(p, "turn", 0)))
    q = tail.spine(p)
    if s == 1:
        return q
    q[:, 0] = p.hip[0] + s * (q[:, 0] - p.hip[0])
    if s == -1:
        return q

    # 绕到身后时根段趋向纵深，焰梢仍向上。用余下的骨长恢复深度。
    length = tail.LENGTH / len(tail.T)
    dx, dy = np.diff(q[:, :2], axis=0).T
    rise = -length * (0.19 + 0.30 * tail.T)
    dy += (rise - dy) * (1 - s * s)
    dz = np.sqrt(length**2 - dx**2 - dy**2)
    q[1:, 1] = q[0, 1] + np.cumsum(dy)
    q[1:, 2] = np.cumsum(dz)
    return q


# 原笔沿投影后的切线重新展开毛束，保留横截面的厚度。遮挡由后画的披身和四足完成。
brush = FunctionType(tail.brush.__code__, dict(tail.brush.__globals__, spine=spine))
