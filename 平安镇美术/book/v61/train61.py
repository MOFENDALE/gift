"""送福时从髋到焰梢的传力。沿用原画的笔触、髋部锚点和 80 节等长尾骨。"""

from types import FunctionType

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d

import stage61

import tail  # isort: skip

# 各狮尾梢的回弹时间、惯性强度、收住的拍点、挑梢重音（发力格、半宽、方向与力度）。
# 正值展开向后，负值回钩。只在具体的动作上给劲，静段不叠循环。
# fmt: off
_CUES = {
    "red": (4.1, 1.0, (118, 123), (
        (11, 7, -.55), (62, 9, .43), (144, 9, -.62), (157, 7, .55),
        (194, 8, -.46), (215, 8, .63), (238, 10, -.51), (283, 9, .52), (341, 10, -.38))),
    "black": (4.8, .79, (142, 145), (
        (7, 6, -.53), (41, 9, .45), (96, 7, -.54), (102, 7, .43),
        (124, 9, -.61), (162, 9, .46), (198, 10, -.64), (206, 7, .58), (285, 10, .48))),
    "gold": (5.6, .91, (112, 120), (
        (22, 10, .48), (47, 11, -.57), (72, 12, .56), (128, 11, -.61),
        (153, 13, .55), (213, 11, .48), (260, 10, -.54),
        (294, 14, .63), (313, 12, -.55), (353, 14, .49), (375, 12, -.61))),
    "white": (5.0, 1.08, (116, 122), (
        (13, 7, -.49), (43, 8, .44), (91, 11, -.63), (134, 10, -.57),
        (154, 10, .49), (172, 10, -.64), (204, 9, .67), (224, 8, -.41),
        (270, 10, .49), (289, 8, -.55), (332, 11, -.64))),
    "jade": (3.9, .82, (187, 193), (
        (21, 8, -.39), (53, 8, -.48), (81, 7, -.56), (94, 8, .61),
        (111, 8, -.58), (144, 8, .37), (159, 10, -.66), (226, 10, .58),
        (249, 8, -.51), (271, 9, .56), (317, 11, -.58), (363, 9, .65))),
    "pink": (3.4, 1.0, (178, 188), (
        (40, 7, -.64), (55, 7, .52), (75, 7, -.73), (99, 8, .53),
        (113, 8, -.58), (133, 8, .68), (151, 7, -.38), (195, 7, -.64),
        (205, 6, .83), (213, 7, -.52), (243, 10, -.64), (264, 8, .6),
        (308, 8, .59), (326, 7, -.54), (391, 9, -.58), (431, 12, .62))),
}
# fmt: on


def prepare(id, data, samples):
    """供 stage61.build 在出谱前调用。仅存局部角量，平移画布仍从当前髋点起笔。"""
    delay, gain, stop, cues = _CUES[id]
    # 两种采样共用整拍上的髋部历史。半格在同一条曲线上取样，迟滞单位都是 1/30 秒。
    poses = data[::samples]
    clock = np.arange(len(data)) / samples
    times = np.arange(len(poses))
    hip = np.array([stage61.screen(p, p.hip) for p in poses])
    scale = np.array([p.scale for p in poses])
    side = np.array([getattr(p, "swing", 1.0) for p in poses])
    wag = np.array([p.wag for p in poses])
    t = times[:, None] - delay * np.array([0, 0.19, 0.46, 0.72, 1.0])

    def curve(values, at):
        return CubicSpline(times, values)(np.clip(at, 0, times[-1]))

    # 后蹬、提髋时焰梢暂时落后；沉下时它还在上挑。滤去单帧脚印对髋轴的扰动。
    speed = np.gradient(gaussian_filter1d(hip, 2.0, axis=0, mode="nearest"), axis=0)
    force = np.tanh((0.38 * side * speed[:, 0] - speed[:, 1]) / (9 * scale))
    recoil = curve(force, t) - 0.55 * curve(force, t - 6)
    fan = curve(wag, times[:, None] - [0, 2, 4, 7, 10])
    fan += gain * recoil * [0.44, 0.48, 0.44, 0.29, 0.19]
    flick = np.zeros_like(t)
    for beat, width, amplitude in cues:
        u = (t - beat) / width
        flick += amplitude * (
            np.maximum(0, 1 - u * u) ** 3
            - 0.37 * np.maximum(0, 1 - (u - 0.93) ** 2) ** 3
        )
    fan += flick * [0.06, 0.16, 0.38, 0.84, 1.18]
    controls = gaussian_filter1d(
        np.column_stack((fan, wag)), 2.15, axis=0, mode="nearest"
    )

    # 留出察看、屏息的静拍。保持相对髋的姿势，起止处软接回原来的角度。
    a, b = stop
    hold = np.clip(1 - np.maximum(a - clock, clock - b) / 7, 0, 1)
    hold = hold * hold * (3 - 2 * hold)
    angles = curve(controls, clock)
    angles += hold[:, None] * (controls[(a + b) // 2] - angles)
    # 转身从根到梢分次过背。根点本身仍按 p.swing 锚定在原髋轴。
    sway = gaussian_filter1d(side, 2.25, mode="nearest")
    spread = np.clip(curve(sway, clock[:, None] - [0, delay * 0.75]), -1.0, 1.0)
    for p, values, arc in zip(data, angles, spread):
        p.fan = values[:5]
        p.wag = float(values[5])
        if hasattr(p, "swing"):
            p.plume = arc


def spine(p):
    """返回与 tail.spine 相同的 81 个世界坐标，深度从尾根起算。"""
    # 手造姿没有滞后谱时，正向保留原笔，转到左侧的过程中再摆到另一面。
    s = getattr(p, "swing", 1 + 2 * min(0, getattr(p, "turn", 0)))
    q = tail.spine(p)
    a, b = getattr(p, "plume", (s, s))
    if s == a == b == 1:
        return q
    if s == a == b == -1:
        q[:, 0] = p.hip[0] - (q[:, 0] - p.hip[0])
        return q

    # 绕到身后时根段趋向纵深，焰梢仍向上。用余下的骨长恢复深度。
    length = tail.LENGTH / len(tail.T)
    dx, dy = np.diff(q[:, :2], axis=0).T
    yaw = a + (b - a) * tail.T
    dx *= yaw
    rise = -length * (0.19 + 0.30 * tail.T)
    dy += (rise - dy) * (1 - yaw * yaw)
    dz = np.sqrt(length**2 - dx**2 - dy**2)
    q[0, 0] = p.hip[0] - 29 * s
    q[1:, 0] = q[0, 0] + np.cumsum(dx)
    q[1:, 1] = q[0, 1] + np.cumsum(dy)
    q[1:, 2] = np.cumsum(dz)
    return q


# 原笔沿投影后的切线重新展开毛束，保留横截面的厚度。遮挡由后画的披身和四足完成。
brush = FunctionType(tail.brush.__code__, dict(tail.brush.__globals__, spine=spine))
