"""金绣的固定地面足谱。双向均用行进方向为正轴的 1280 × 720 局部坐标。"""

import sys
from copy import deepcopy
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1] / "v58"))
from drive import BASE, bell, ease, local, project  # isort: skip

__all__ = ["clips", "local", "pose", "project"]

STRIDE = 96
ROUTES = {
    "meet": (51, "stand", "front"),
    "home": (54, "front", "stand"),
    "right": (69, "front", "right"),
    "center": (63, "right", "front"),
    "glanceR": (72, "right", "right"),
    "walk": (54, "right", "east"),
    "run": (33, "right", "east"),
    "brake": (70, "east", "front"),
}
LEFT = {
    "turn": "right",
    "square": "center",
    "glanceL": "glanceR",
    "passby": "walk",
    "dash": "run",
    "halt": "brake",
}
LSTATE = {"front": "front", "right": "left", "east": "west"}
clips = ROUTES | {
    key: (ROUTES[k][0], *[LSTATE[s] for s in ROUTES[k][1:]]) for key, k in LEFT.items()
}

# 远后、远前、近后、近前。正侧两姿的四掌中心都在 (640,604.5)。
_FRONT = ((732, 566), (726, 643), (548, 566), (554, 643))
_SIDE = ((537, 576), (829, 575), (449, 633), (745, 634))
_STAND = tuple(tuple(pt) for pt, _ in BASE.feet)
_MARKS = {"stand": _STAND, "front": _FRONT, "right": _SIDE, "east": _SIDE}

# 出脚、着地、离地高度和中间落点。每掌最后一步锁到指定终姿。
# 先开内侧走廊，再让另一对脚绕轴。手写中继落点，不能从转角直接推承重脚。
# fmt: off
_PIVOT = (
    ((20,34,35,620,544),(47,60,28)),
    ((5,15,40,805,610),(31,43,39)),
    ((9,19,32,477,595),(35,46,36)),
    ((16,30,48,666,662),(44,56,44)),
)
_CLOSE = (
    ((9,21,32,631,548),(35,48,35)),
    ((21,31,36,797,608),(46,55,33)),
    ((23,33,35,474,594),(49,57,28)),
    ((6,19,43,653,661),(33,45,46)),
)
_BEATS = {
    "right":_PIVOT, "center":_CLOSE,
    "brake":tuple(tuple((a+6,b+6,*rest) for a,b,*rest in moves) for moves in _CLOSE),
    "meet":(
        ((6,16,38,634,567),(27,37,35)),
        ((17,28,40),),
        ((17,27,36,459,602),(37,45,27)),
        ((5,16,40,609,666),(28,39,34)),
    ),
    "home":(
        ((5,15,34,636,562),(27,37,36)),
        ((18,29,38),),
        ((16,26,30,462,604),(38,48,37)),
        ((6,17,34,608,663),(29,40,41)),
    ),
    "walk":(((3,15,36),),((14,27,44),),((23,36,39),),((35,47,49),)),
    "run":(((14,24,46),),((4,14,60),),((5,15,49),),((15,25,65),)),
    "glanceR":((),(),(),()),
}
# fmt: on


def _feet(frames, key, start, stop):
    # 每段以当前站位为原点。上一段走完的 96 由播放器接住，刹车不重置位置。
    for i, moves in enumerate(_BEATS[key]):
        at = np.array(_MARKS[start][i], float)
        land = None
        for a, b, height, *target in (*moves, (len(frames) - 1, None, 0)):
            for f in range(0 if land is None else land, a + 1):
                p = frames[f]
                p.floors[i] = local(p, at)
                push = 0 if b is None else ease(1 - (a - f) / min(4, a))
                press = 0 if land is None else ease(1 - (f - land) / 5)
                p.contact[i] = [push, press]
                p.feet[i] = (p.floors[i].copy(), 0.0)
            if b is None:
                break
            goal = (
                np.array(target, float)
                if target
                else project(frames[-1], _MARKS[stop][i])
            )
            for f in range(a + 1, b):
                p = frames[f]
                phase = (f - a) / (b - a)
                rise = np.sin(np.pi * phase) ** 1.45
                pivot = at + (goal - at) * ease(phase)
                p.floors[i] = local(p, pivot)
                p.phase[i] = phase
                pt = p.floors[i].copy()
                pt[1] -= height * rise
                p.feet[i] = (pt, rise * min(1, height / 46))
            land, at = b, goal


def _body(key, f, n):
    p = deepcopy(BASE)
    p.scale, p.dx, p.dy = 1.0, 0.0, 0.0
    p.contact = np.zeros((4, 2))
    p.floors = np.empty((4, 2))
    p.airy = 0.0
    if key in ("walk", "run", "glanceR"):
        _travel(p, key, f, n)
    else:
        _pivot(p, key, f, n)
    return p


def _pivot(p, key, f, n):
    # 顾盼由目光引出，依次转头、开肩、换胯。正视时保留旧稿六粒胸髋轴距。
    headstart, headend, armstart, armend, hipstart, hipend = {
        "right": (4, 49, 8, 53, 12, 58),
        "center": (3, 44, 7, 49, 11, 55),
        "brake": (10, 48, 14, 55, 17, 61),
        "meet": (2, 32, 5, 39, 8, 43),
        "home": (3, 35, 7, 42, 10, 47),
    }[key]
    out = key in ("right", "home")
    oblique = key in ("meet", "home")

    def turn(a, b):
        q = ease((f - a) / (b - a))
        return q if out else 1 - q

    h, s, r = turn(headstart, headend), turn(armstart, armend), turn(hipstart, hipend)
    p.yaw = p.turn = (0.58 * s + 0.42 * r) * (1 if oblique else 2)
    if oblique:
        p.hip[:] = 636 - 233 * r, 406 + 27 * r
        p.chest[:] = 642 + 9 * s, 445
        p.face[:3] = 640 + 58 * h, 297 + 4 * h, h
    else:
        p.hip[:] = 636 - 150 * r, 406 + 27 * r
        p.chest[:] = 642 + 147 * s, 445
        p.face[:3] = 640 + 147 * s + 92 * h, 297 + 4 * h, 2 * h
    glance = bell(f, 0, 6, headend)
    p.face[4] = (0.72 if out else -0.78) * glance
    p.face[3] = (3.6 if out else -3.1) * bell(f, headstart, armend * 0.54, hipend)
    p.ear += 9 * bell(f, 1, 6, 16) - 5 * bell(f, 10, 18, 32)
    p.lid = bell(f, n - 14, n - 11, n - 7) * 0.94
    if key == "brake":
        # 先用两前掌刹住，胸低之后鼻才压到最低，髋向前跟上。
        p.load += 0.37 * bell(f, 0, 5, 14)
        p.chest += np.array([12, 21]) * bell(f, 0, 5, 15)
        p.hip += np.array([21, 6]) * bell(f, 0, 8, 20)
        p.face[:2] += np.array([14, 29]) * bell(f, 0, 7, 18)


def _travel(p, key, f, n):
    watch = key == "glanceR"
    fast = key == "run"
    if watch:
        head = bell(f, 5, 30, 64)
        body = bell(f, 11, 37, 66)
        p.lid = bell(f, 35, 38, 42)
        p.face[4] = -0.95 * bell(f, 1, 7, 42) + 0.66 * bell(f, 43, 52, 66)
        p.ear += 13 * bell(f, 0, 5, 15) - 6 * bell(f, 30, 39, 57)
    else:
        p.dx = STRIDE * ease((f - 1) / (n - 5))
        head = bell(f, 6, 15, 28) if fast else bell(f, 10, 28, 48)
        body = bell(f, 8, 18, 30) if fast else bell(f, 14, 32, 50)
        p.ear += 11 * bell(f, 0, 4, 15) - 7 * body
        p.face[4] = (
            0.47 * bell(f, 0, 3, 9)
            - 0.79 * bell(f, 4, 9, n - 7)
            + 0.67 * bell(f, n - 14, n - 8, n - 1)
        )
        p.lid = bell(f, n - 12, n - 10, n - 7) * 0.83
    p.yaw = p.turn = 2 - 0.16 * body
    p.chest[:] = 789 - 14 * body, 445 + 5 * body
    p.hip[:] = 486 + 5 * body, 433 - 4 * body
    p.face[:3] = (
        879 - (87 if watch else 67) * head,
        301 - 11 * head,
        2 - (1.22 if watch else 0.95) * head,
    )
    p.face[3] = -5.2 * head + 3 * bell(f, n - 17, n - 9, n - 1)
    if fast:
        for t in (3, 13):
            p.chest[1] += 10 * bell(f, t - 3, t + 1, t + 5) - 22 * bell(
                f, t + 1, t + 6, t + 11
            )
            p.hip[1] += 8 * bell(f, t - 2, t + 2, t + 6) - 19 * bell(
                f, t + 2, t + 7, t + 12
            )
            p.face[1] += 8 * bell(f, t - 2, t + 2, t + 6) - 13 * bell(
                f, t + 2, t + 7, t + 12
            )


def _weight(p):
    p.ground[:] = p.floors[:, 1]
    side = min(1, p.turn)
    press = 0.0
    for i, (_, lift) in enumerate(p.feet):
        push, land = p.contact[i]
        fore = i % 2
        joint = p.chest if fore else p.hip
        cross = 1 if i < 2 else -1
        impulse = 4 * land * (1 - land)
        press = max(press, impulse)
        # 抬掌前向支撑侧送重。侧身时近远的差别更多表现在肩胛高低。
        joint[0] -= cross * (1 - 0.60 * side) * (4 * push + 11 * lift)
        move = 8 * impulse - 3 * push + cross * (4 + side) * lift
        joint[1] += move
        if fore:
            p.face[1] += 0.4 * move
            p.face[3] -= 2.2 * cross * lift
        p.hem += cross * lift * (4 if fore else -3)
    p.hip[0] = min(p.hip[0], p.chest[0] - 6)
    p.root[:] = p.hip - [25, 12]
    p.load += 0.27 * press


@lru_cache(None)
def plan(key):
    n, start, stop = ROUTES[key]
    frames = [_body(key, f, n) for f in range(n)]
    _feet(frames, key, start, stop)
    for p in frames:
        _weight(p)
    return frames


def pose(key, f):
    """返回独立姿态。左行仍取正向局部坐标，再按 sign 投影。"""
    p = deepcopy(plan(LEFT.get(key, key))[f])
    p.sign = -1 if key in LEFT else 1
    return p
