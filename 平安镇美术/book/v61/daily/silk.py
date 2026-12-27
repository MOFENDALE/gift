"""小院用柔尾。每段在两次底色绘制前共算一次，尾绣读同一条空间曲线。"""

import sys
from pathlib import Path
from types import FunctionType

import numpy as np
from scipy.ndimage import gaussian_filter1d

sys.path.append(str(Path(__file__).resolve().parents[2] / "v53"))
import tail  # isort: skip

LENGTH, T = tail.LENGTH, tail.T


def bind(fn):
    """只替换当前 layer、front 或 paint 的尾笔，保留自选的躯干、花饰和默认参数。"""
    return FunctionType(
        fn.__code__,
        dict(fn.__globals__, tail=sys.modules[__name__]),
        fn.__name__,
        fn.__defaults__,
        fn.__closure__,
    )


def spine(p):
    """髋点平移后仍可重用。每次返回独立坐标，供转面画笔原位投影。"""
    local = getattr(p, "silk", None)
    if local is None:
        return tail.spine(p)
    return local + [*p.hip, 0.0]


brush = FunctionType(tail.brush.__code__, dict(tail.brush.__globals__, spine=spine))


# 30 Hz。由根发起，分别向松垂、反弯、上钩传递。剩余权重为原站姿。
# fmt: off
_NOTES = {
    "listen": ((0,0,0,0),(21,0,.82,0),(35,0,.61,.22),(49,0,.43,.42),
               (72,.95,0,0),(88,.59,.18,.23),(103,0,0,.87),
               (119,0,.84,0),(139,0,0,.78),(152,0,.21,.29),(167,0,0,0)),
    "knead": ((0,0,0,0),(23,0,.45,.12),(48,.62,.16,.14),(59,.61,0,.20),
              (83,.03,0,.84),(98,.07,0,.73),(117,.05,.67,.15),
              (138,0,.08,.45),(151,0,0,0)),
    "scent": ((0,0,0,0),(19,.32,.49,0),(37,.73,0,.15),(59,.07,0,.90),
              (68,0,0,.75),(84,0,0,0)),
    "intro": ((44,0,0,0),(54,0,.57,.1),(65,0,0,.49),(72,0,0,0)),
    "pet": ((0,0,0,0),(10,.05,.29,.05),(18,0,0,.42),(24,0,0,.42),
            (35,.13,.47,.20),(49,0,0,.42),(60,0,0,.42),
            (71,0,.19,.50),(82,0,0,0)),
    "run": ((0,0,0,0),(13,.52,.27,0),(19,.40,.44,.1),(30,.07,0,.77),(38,0,0,0)),
    "walk": ((0,0,0,0),(21,0,.63,.2),(36,.72,.12,.05),
             (54,.05,0,.87),(71,0,0,0)),
    "tap": ((0,0,0,0),(.20,.07,.64,0),(.40,.70,0,.13),(.68,0,0,.80),(.9,0,0,0)),
    "gift": ((0,0,0,0),(19,0,.36,.14),(43,.73,.18,0),(61,.38,.03,.55),
             (78,0,0,.86),(94,0,.49,.07),(108,0,0,0)),
}
# 趴卧时肩背压低，尾杆跟着垫面放稳，只动绣扣附近与尖端。
_REST = {
    "doze": ((97, 11, 24), (107, 8, -8)),
    "stroke": ((14, 14, 22), (40, 15, 16), (65, 13, 13)),
    "nuzzle": ((16, 13, 19), (39, 15, 32), (60, 12, -10)),
}
# fmt: on


def _smooth(x):
    u = np.clip(x, 0, 1)
    return u * u * (3 - 2 * u)


def _arc(a, b):
    return _smooth((T - a) / (b - a))


# 各段切向和纵深角。低垂时尾杆先往地面送，反卷时中段已回弹，外梢仍往外舒。
_ANGLES = np.array(
    [
        157 - 30 * _arc(0, 0.34) + 98 * _arc(0.29, 1.09),
        160 + 109 * _arc(0.02, 0.63) - 115 * _arc(0.47, 1.13),
        175 - 19 * _arc(0, 0.21) + 123 * _arc(0.08, 1) + 54 * _arc(0.56, 1.04),
    ]
)
_DEPTH = np.array([61, 60, 54])[:, None] - np.array([18, 20, 25])[:, None] * _arc(
    0.18, 1
)


def _clearance(line, hip, edge):
    # 只在外侧绒缘即将碰到小院左框时，绕尾根偏向纵深。不能裁掉梢尖或缩骨段。
    v = line[:, 32:] - line[:, :1]
    width = np.interp(
        np.arange(32, 81), [32, 46, 58, 65, 72, 80], [38, 54, 72, 77, 63, 4]
    )
    dx, dy = np.gradient(v[:, :, :2], axis=1).transpose(2, 0, 1)
    margin = width * abs(dy) / np.hypot(dx, dy)
    x = v[:, :, 0] + hip[:, 0, None] - 29 - margin
    excess = np.maximum(0, (146 - x) / v[:, :, 2]).max(axis=1)
    rotation = gaussian_filter1d(excess, 2.5)[:, None] * edge
    c, s = np.cos(rotation), np.sin(rotation)
    x, z = line[:, :, 0] + 29, line[:, :, 2]
    line[:, :, 0] = c * x + s * z - 29
    line[:, :, 2] = c * z - s * x


def prepare(lion, key, poses):
    """原位附加尾骨，原站姿与趴姿的接点由原笔直接画。"""
    n = len(poses)
    key = {"dash": "run", "passby": "walk"}.get(key, key)
    f = np.arange(n)[:, None]
    delay = {"black": 14, "white": 13, "gold": 15, "pink": 10, "jade": 9}.get(lion, 12)
    if key in ("intro", "pet", "run"):
        delay = 7
    lag = delay * (0.62 * T + 0.38 * T**2)
    clock = f - lag
    edge = _smooth(np.minimum(f, n - 1 - f) / 8)
    if key == "intro":
        edge = _smooth(np.minimum(f - 44, 79 - f) / 6)

    # 从原画取得接点。用方向求弧度，不能对两帧的像素位置直接插值，否则尾骨会缩。
    base = np.stack([tail.spine(p) for p in (poses if key == "intro" else poses[:1])])
    dx, dy, dz = np.diff(base, axis=1).transpose(2, 0, 1)
    angle = np.rad2deg(np.unwrap(np.arctan2(dy, dx), axis=1))
    depth = np.rad2deg(np.arcsin(dz / (LENGTH / len(T))))
    bend = np.zeros_like(clock)
    tilt = np.zeros_like(clock)
    if key in _REST:
        for beat, width, hook in _REST[key]:
            wave = np.maximum(0, 1 - ((clock - beat) / width) ** 2) ** 3
            bend += hook * wave * _arc(0.55, 1)
    else:
        rows = np.array(_NOTES[key], float)
        if key == "tap":
            rows[:, 0] *= n - 1
        # 对每一节独立按行波相位取姿，绣扣和鬃尖不再共用同一个转角。
        for weight, target, z, barb in zip(rows[:, 1:].T, _ANGLES, _DEPTH, (14, 32, 0)):
            w = np.interp(clock, rows[:, 0], weight)
            bend += w * (target - angle)
            tilt += w * (z - depth)
            # 深探时最后一绺仍向上挑，避免随中段垂下形成刀切的直边。
            if key != "intro":
                bend += w * barb * _arc(0.64, 1)

        # 身体向上时尾焰继续沉，回落时它还在扬。走跑把镜头平移换算回髋的速度。
        hip = np.array([p.hip for p in poses], dtype=float)
        if key in ("run", "walk"):
            hip += np.array([[p.dx, p.dy] for p in poses]) / poses[0].scale
        vel = np.gradient(gaussian_filter1d(hip, 1.7, axis=0, mode="nearest"), axis=0)
        drive = np.tanh((vel[:, 1] - 0.38 * vel[:, 0]) / 3.8)
        pulse = np.interp(clock, f[:, 0], drive)
        recoil = 8 * pulse - 4 * np.interp(clock - 6, f[:, 0], drive)
        bend += recoil * (0.35 + 0.7 * np.sin(np.pi * T))
        tilt += 0.24 * recoil
        if key in ("tap", "gift", "intro"):
            # 保留每只眼、掌原谱对应的强弱，抑制梢尖连续反向的抖动。
            accent = np.array([p.fan[-1] for p in poses])
            bend -= 16 * np.interp(f - lag * 0.5, f[:, 0], accent) * _arc(0.37, 1)

        blur = 3.25 if key in ("intro", "run") else 3.8
        bend = gaussian_filter1d(bend, blur, axis=0, mode="nearest")
        tilt = gaussian_filter1d(tilt, blur, axis=0, mode="nearest")
        if key == "pet":
            # 长按回环，靠近两处接点时停在同一个轻钩上。
            k = _smooth(np.minimum(abs(f - 24), abs(f - 60)) / 7)
            bend = k * bend + (1 - k) * 0.42 * (_ANGLES[2] - angle)
            tilt = k * tilt + (1 - k) * 0.42 * (_DEPTH[2] - depth)

    yaw = np.deg2rad(angle + bend * edge)
    elevation = np.deg2rad(depth + tilt * edge)
    planar = np.cos(elevation)
    step = np.stack((np.cos(yaw) * planar, np.sin(yaw) * planar, np.sin(elevation)), 2)
    line = np.empty((n, len(T) + 1, 3))
    line[:, 0] = [-29, 22, 0]
    line[:, 1:] = line[:, :1] + np.cumsum(step * (LENGTH / len(T)), axis=1)
    if key not in _REST and key not in ("walk", "run"):
        _clearance(line, hip, edge)
    for p, v, e in zip(poses, line, edge):
        p.silk = v if e[0] else None
    return poses
