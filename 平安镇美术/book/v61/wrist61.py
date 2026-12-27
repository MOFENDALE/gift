"""V6.1 六场。保持逐掌压力和脚印，换步用独立的卷腕相位。"""

from copy import copy
from math import pi, sin
from types import FunctionType

import stage61 as stage  # 先挂上原画笔的模块路径

import body56  # isort: skip


def action(p, i):
    q = copy(p)
    q.t = int(p.modes[i])
    fn = body56.action
    base = FunctionType(
        fn.__code__, dict(fn.__globals__, pressure=lambda t, j: p.pressure[j])
    )(q, i)
    lift = p.feet[i][1]
    if q.t or not lift:
        return base

    # 离地首拍已经可能提到半程。趾尖先推走，腕角从末蹬渐入，
    # 在复踏前展开，避免用提掌高度同时驱动腕的转速。
    u = p.phase[i]
    front, side, press, peel, reach, flip, lag, roll = base
    arc = sin(pi * u)
    # 探桩有一次中途触面。按实提高度收卷，贴平后再起腕。
    free = stage.ease(lift, 0, min(1, 1.47 * arc))
    neutral = -0.125 + 0.19 * stage.ease(u, 0, 1)
    bend = ((u - 0.46) * 1.95 + (0.14 if front else -0.21)) * (
        0.5 + 0.5 * min(1, p.turn)
    )
    roll += free * (neutral + (bend - neutral) * arc**2 - roll)
    peel += free * (1 - stage.ease(u, 0.20, 0.67) - peel)
    return front, side, press, peel, reach, flip, lag, roll


leg = FunctionType(body56.legs.__code__, dict(body56.legs.__globals__, action=action))
