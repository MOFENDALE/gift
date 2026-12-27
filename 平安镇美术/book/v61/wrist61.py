"""V6.1 六场。保持逐掌压力和脚印，换步用独立的卷腕相位。"""

from copy import copy
from math import pi, sin
from types import FunctionType

import numpy as np
import stage61 as stage  # 先挂上原画笔的模块路径

import body56  # isort: skip


def action(p, i):
    q = copy(p)
    q.t = int(p.modes[i])
    q.turn = abs(p.turn)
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
        0.5 + 0.5 * min(1, q.turn)
    )
    # On the turn, unfold the toes before the last downstroke so the
    # wrist arrives at the support angle even on a short diagonal step.
    if hasattr(p, "swing"):
        bend += (neutral - bend) * stage.ease(u, 0.69, 1.0)
    roll += free * (neutral + (bend - neutral) * arc**2 - roll)
    peel += free * (1 - stage.ease(u, 0.20, 0.67) - peel)
    return front, side, press, peel, reach, flip, lag, roll


_side = FunctionType(body56.legs.__code__, dict(body56.legs.__globals__, action=action))
_ink = stage.atelier60.bake.stage.limb


def facing(p, i):
    # Plantar pitch is seen as foreshortening towards camera, not as a
    # sudden reversal of wrist rotation when the opposite flank appears.
    *shape, pitch = action(p, i)
    return *shape, pitch * min(1, p.turn / 0.83)


_step = FunctionType(_ink.__code__, dict(_ink.__globals__, paw=facing))


def leg(img, p, i):
    if not hasattr(p, "swing"):
        return _side(img, p, i)
    if p.turn >= 0:
        return _step(img, p, i)

    # Only the local sleeve and paw use the opposite projection. Keep
    # the support foot, its compression and swing clock together.
    q = copy(p)
    q.turn = -p.turn
    q.sign = -1
    axis = 1280 - 1280 / img.shape[1]

    def left(pt):
        return (axis - pt[0], pt[1])

    q.chest, q.hip = left(p.chest), left(p.hip)
    q.feet = [(left(pt), h) for pt, h in p.feet[2:] + p.feet[:2]]
    for name in ("modes", "phase", "pressure"):
        setattr(q, name, getattr(p, name)[[2, 3, 0, 1]])
    _step(img[:, ::-1], q, (i + 2) % 4)


def body(img, p):
    if not hasattr(p, "swing"):
        for i in (0, 1, 2):
            leg(img, p, i)
        body56.trunk(img, p)
        leg(img, p, 3)
        return
    # The chest overlaps the hind pair in front view. Maintain volume
    # through the turn even when the two axes coincide in projection.
    near = 3 if p.turn >= 0 else 1
    far = 4 - near
    leg(img, p, far - 1)
    leg(img, p, near - 1)
    side = abs(p.turn)
    if side > 0.35:
        leg(img, p, far)
    q = copy(p)
    q.hip, q.chest = p.hip.copy(), p.chest.copy()
    facing = p.chest[0] - p.hip[0]
    canvas = img
    if facing < 0:
        canvas = img[:, ::-1]
        axis = 1280 - 1280 / img.shape[1]
        q.hip[0], q.chest[0] = axis - q.hip[0], axis - q.chest[0]
    q.turn = abs(p.turn)
    q.hip[0] = min(q.chest[0] - 6, q.hip[0])
    body56.trunk(canvas, q)
    if side <= 0.35:
        leg(img, p, far)
    elif side < 0.91:
        # Move the far sleeve out around the chest seam. Both sides of
        # this boundary contain the same foreleg in the very same pose.
        r = img.shape[1] / 1280
        x, y = p.chest
        left, top = np.maximum(0, np.int32([(x - 300) * r, (y - 210) * r]))
        tile = img[top : int((y + 290) * r), left : int((x + 300) * r)]
        covered = tile.copy()
        leg(img, p, far)
        u = (np.arange(tile.shape[1], dtype="f") + left) / r - x
        edge = (side - 0.63) * 670
        mask = np.clip((edge - u * np.sign(p.turn)) / 11 + 0.5, 0, 1)
        tile[:] = tile + (covered.astype("f") - tile) * mask[None, :, None] + 0.5
    leg(img, p, near)
