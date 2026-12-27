"""在 v61 目录执行 python -B audit/plume.py [gold white]。只验尾笔，不重烘整狮。"""

import sys
from copy import copy
from pathlib import Path
from types import SimpleNamespace

import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage61 as stage
import train61

import tail  # isort: skip


def sweep():
    """固定髋与尾梢卷度，单独验收过零、反向和原笔回接。"""
    p = SimpleNamespace(hip=np.array([640.0, 410.0]), turn=0, f=0, wag=0.6)
    old = tail.spine(p)
    original = np.zeros((720, 1280, 3), np.uint8)
    tail.brush(original, p)
    for q in (p, SimpleNamespace(**vars(p), swing=1)):
        assert np.array_equal(old, train61.spine(q))
        img = np.zeros_like(original)
        train61.brush(img, q)
        assert np.array_equal(img, original)

    for wag in (-0.9, 0.6, 2.3):
        p.wag = wag
        manual = copy(p)
        lines = []
        for s in np.linspace(1, -1, 81):
            q = copy(p)
            q.swing = s
            manual.turn = (s - 1) / 2
            lines.append(train61.spine(q))
            np.testing.assert_allclose(train61.spine(manual), lines[-1], atol=1e-10)
        xyz = np.array(lines)
        np.testing.assert_allclose(
            np.linalg.norm(np.diff(xyz, axis=1), axis=2), tail.LENGTH / 80
        )
        np.testing.assert_allclose(xyz[0, :, 0] + xyz[-1, :, 0], 2 * p.hip[0])
        np.testing.assert_allclose(xyz[0, :, 1:], xyz[-1, :, 1:])
        # 匀速横摆时每节的横坐标都应连续，展笔法线也不能突然反号。
        np.testing.assert_allclose(np.diff(xyz[:, :, 0], n=2, axis=0), 0, atol=1e-9)
        normals = np.array([tail.profile(q) for q in xyz])
        assert (np.sum(normals[1:] * normals[:-1], axis=2) > 0).all()


def inspect(lion):
    frames, _ = stage.build(lion)
    points, edges = [], []
    for f, p in enumerate(frames):
        s = getattr(p, "swing", 1)
        assert -1 <= s <= 1, (lion, f, s)
        if f and hasattr(p, "swing") and not hasattr(frames[f - 1], "swing"):
            assert s == 1, (lion, "pivot", f, s)
        line = train61.spine(p)
        np.testing.assert_allclose(line[0], [p.hip[0] - 29 * s, p.hip[1] + 22, 0])
        np.testing.assert_allclose(
            np.linalg.norm(np.diff(line, axis=0), axis=1), tail.LENGTH / 80, atol=1e-10
        )
        points.append(stage.screen(p, line[:, :2]))

        # 按 render61.raw 的 1280 工作纸移入画布。单通道实画含墨线和毛尖。
        off = np.rint([640 - (p.hip[0] + p.face[0]) / 2, 248])
        q = copy(p)
        q.hip = p.hip + off
        height = max(980, round(max(v[1] for v, _ in p.feet) + off[1] + 45))
        ink = np.zeros((height, 1280), np.uint8)
        train61.brush(ink, q)
        x, y, w, h = cv.boundingRect(ink)
        assert x > 0 and y > 0 and x + w < 1280 and y + h < height, (
            lion,
            f,
            x,
            y,
            w,
            h,
        )
        edges.append(stage.screen(p, np.array([[x, y], [x + w - 1, y + h - 1]]) - off))

    boxes = np.array(edges)
    lo, hi = boxes[:, 0].min(axis=0), boxes[:, 1].max(axis=0)
    margin = 69 if lion in ("gold", "white") else 93
    assert (lo > [margin, 0]).all() and (hi < [1280 - margin, 720]).all(), (
        lion,
        lo,
        hi,
    )
    speed = np.linalg.norm(np.diff(points, axis=0), axis=2)
    f, joint = np.unravel_index(speed.argmax(), speed.shape)
    print(
        lion,
        len(frames),
        "edges",
        lo.round(1),
        hi.round(1),
        "x frames",
        boxes[:, 0, 0].argmin(),
        boxes[:, 1, 0].argmax(),
        "peak",
        round(speed[f, joint], 2),
        "joint",
        joint,
        "at",
        f + 1,
        flush=True,
    )


if __name__ == "__main__":
    cv.setNumThreads(1)
    sweep()
    for name in sys.argv[1:] or stage.CAST:
        inspect(name)
