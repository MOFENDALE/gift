"""同一场谱对照换步前后腕跳。python -B audit/wrists.py [--csv 库外表路径]

按 960×540 量相邻两格的掌底轴、腕轴及腕相对趾的位移，角差取绝对值。
两格均为普通笔且仅一格接地才算步边界。另逐掌检查着地、专用笔和承重轴。
首轮 342 个边界，角差峰值 24.40°→5.78°，相对位移峰值 22.20→8.55 px。
"""

import argparse
import csv
import sys
from copy import copy
from pathlib import Path
from types import FunctionType

import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render61
import stage61 as stage
import wrist61

cv.setNumThreads(1)


def previous(p, i):
    """修复前 render61.action。沿用本场谱的逐掌压力，不能直接读 V5.6 时码。"""
    q = copy(p)
    q.turn = abs(p.turn)
    original = wrist61.body56.action
    q.t = int(p.modes[i])
    return FunctionType(
        original.__code__,
        dict(original.__globals__, pressure=lambda t, j: p.pressure[j]),
    )(q, i)


def wrist_offset(p, i, state):
    """照 body56.legs 的腕轴几何，用实绘掌底轮廓还原腕相对趾的位置。"""
    front, angle, press, fold, _, flip, _, theta = state
    lift = p.feet[i][1]
    side = min(1, abs(p.turn))
    sizes = (0.84, 0.89, 0.94, 1.0)
    depth = (0.04, 0.06, -0.06, -0.05)
    reflected = p.turn < 0
    sign = -1 if reflected else 1
    j = (i + 2) % 4 if reflected else i
    edge = stage.ease(side, 0.06 + 0.04 * j, 0.69 + 0.04 * j) if reflected else 1
    size = sizes[j] * edge + sizes[i] * (1 - edge)
    if hasattr(p, "swing"):
        size += (1 - side) * (depth[j] * edge + depth[i] * (1 - edge))
    size += (1 - side) * (0.04 if front else -0.04)
    w = size * (1 + 0.048 * press - 0.05 * lift)
    h = size * (1 - 0.11 * press - 0.047 * flip)
    _, tx, ty = wrist61.body56.paw(*state[:-1])
    c, s = np.cos(theta), np.sin(theta)
    floor = (ty * h * c - tx * w * s).max()
    shift = (22 * angle - 2 - 5 * fold) * w * (1 - lift) ** 2 * (2 * edge - 1)
    offset = np.array([-shift, 0.55 - floor])
    offset -= np.array([s, c]) * h * (79 + 10 * flip)
    offset -= np.array([c, -s]) * w * angle * 10 * (1 - flip)
    return offset * [sign, 1] * p.scale * 0.75


def check_sole(p, i, canvas):
    # 移到纸内再画，免得上桩前反投影到工作纸外。比例和手足相对位置不变。
    q = copy(p)
    shift = np.array([640, 440]) - p.feet[i][0]
    q.hip, q.chest = p.hip + shift, p.chest + shift
    q.feet = [(pt + shift, lift) for pt, lift in p.feet]
    canvas.fill(0)
    render61.leg(canvas, q, i)
    rows = np.flatnonzero((canvas[:, :, 0] > 28).any(axis=1))
    return abs(rows[-1] - 440)


def inspect(lion):
    poses, _ = stage.build(lion)
    feet = np.array(
        [[(*stage.screen(p, xy), lift) for xy, lift in p.feet] for p in poses]
    )
    planted = feet[:, :, 2] == 0
    fixed = planted[1:] & planted[:-1]
    step = np.diff(feet[:, :, :2], axis=0)
    drift = np.linalg.norm(step[fixed], axis=1).max()
    assert drift < 1e-8, (lion, drift)

    states = np.empty((len(poses), 4, 2, 8))
    for f, p in enumerate(poses):
        for i in range(4):
            a, b = previous(p, i), render61.action(p, i)
            assert a[:3] == b[:3] and a[4:7] == b[4:7], (lion, f, i)
            if planted[f, i] or p.modes[i]:
                assert a == b, (lion, f, i)
            states[f, i] = a, b
        if hasattr(p, "swing"):
            states[f, :, :, -1] *= min(1, abs(p.turn) / 0.83)
    assert np.isfinite(states).all()
    modes = np.array([p.modes for p in poses])
    ordinary = (modes[1:] == 0) & (modes[:-1] == 0)
    edge = ordinary & (planted[1:] != planted[:-1])
    sign = np.array([-1 if p.turn < 0 else 1 for p in poses])
    angles = np.abs(
        np.rad2deg(np.diff(states[:, :, :, -1] * sign[:, None, None], axis=0))
    )
    # 不能把突变推迟一格藏在摆动中段。
    assert angles[ordinary, 1].max() < 13, lion
    canvas = np.empty((480, 1280, 3), np.uint8)
    rows = []
    for f, i in zip(*np.nonzero(edge)):
        toe = step[f, i] * 0.75
        old, new = angles[f, i]
        row = {
            "lion": lion,
            "start": f,
            "end": f + 1,
            "foot": i,
            "phase": "lift" if planted[f, i] else "land",
            "toe_px": np.linalg.norm(toe),
            "old_deg": old,
            "new_deg": new,
        }
        for version, key in enumerate(("old", "new")):
            a, b = (
                wrist_offset(poses[t], i, states[t, i, version]) for t in (f, f + 1)
            )
            row[key + "_relative_px"] = np.linalg.norm(b - a)
            row[key + "_wrist_px"] = np.linalg.norm(toe + b - a)
        row["sole_error"] = max(check_sole(poses[t], i, canvas) for t in (f, f + 1))
        assert row["sole_error"] <= 1, row
        assert new < 6 and row["new_relative_px"] < 9, row
        rows.append(row)
    assert np.array_equal(
        feet, [[(*stage.screen(p, xy), lift) for xy, lift in p.feet] for p in poses]
    )
    print(
        lion,
        "frames",
        len(poses),
        "planted",
        planted.sum(),
        "drift",
        f"{drift:.2e}",
        end=" ",
    )
    report(rows)
    return rows


def report(rows):
    print("edges", len(rows), end=" ")
    for metric in ("deg", "relative_px", "wrist_px"):
        prev, curr = (max(r[k + metric] for r in rows) for k in ("old_", "new_"))
        print(f"{metric} {prev:.3f}->{curr:.3f}", end=" ")
        if metric != "wrist_px":
            assert curr < prev
    print("sole_error", max(r["sole_error"] for r in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="逐步前后数据，默认不落盘")
    args = parser.parse_args()
    assert render61.action is wrist61.action and render61.leg is wrist61.leg
    rows = [row for lion in stage.CAST for row in inspect(lion)]
    print("all", end=" ")
    report(rows)
    if args.csv:
        with args.csv.open("w", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
