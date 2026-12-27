"""运动复核。位移是工作纸上的逐格差，承重只比较上一格与本格都落地的脚。"""

import sys
from itertools import combinations
from pathlib import Path

import cv2 as cv
import numpy as np

from stage61 import CAST, build, info, screen, tracks

from tail import spine  # isort: skip
from finish61 import proof  # isort: skip


def peak(delta):
    d = np.linalg.norm(delta, axis=-1)
    return f"{d.max():.2f}@{d.argmax() + 1}"


def inspect(id):
    a = CAST[id]
    frames, prints = build(id)
    n = len(frames)
    assert len(prints) > 10
    assert a["n"] == n and (a["body"][-1][0], a["face"][-1][0]) == (n - 1, n - 1)
    data = [info(id, f) for f in range(n)]
    feet = np.array([d["feet"] for d in data])
    bearing = feet[:, :, 2] == 0
    stable = bearing[:-1] & bearing[1:]
    drift = np.linalg.norm(np.diff(feet[:, :, :2], axis=0), axis=-1)[stable].max()
    assert drift < 1e-8
    air = np.flatnonzero(~bearing.any(axis=1))
    expected = [
        f
        for kick, moves, _ in a["air"]
        for f in range(kick + 1, min(v[2] for v in moves))
    ]
    assert np.array_equal(air, expected)
    if id == "black":
        for f in [101, 127]:
            assert np.linalg.norm(feet[f, 3, :2] - [712, 551]) <= 1
    if id == "jade":
        for f in [112, 185]:
            assert bearing[f].all()
    head = np.array([d["face"][:2] for d in data])
    body = np.array([[*screen(p, p.chest), *screen(p, p.hip)] for p in frames])
    tip = np.array([screen(p, spine(p)[-1, :2]) for p in frames])
    show = tracks(id)
    assert (
        show["appear"]
        < show["catch"]
        < show["endLine"]
        < show["drop"]
        < show["open"]
        < n
    )
    tr = np.array([v[4] for v in show["track"]])
    vis = np.abs(np.diff(tr[:, :, 4], axis=0))
    assert vis.max() <= 0.210001
    idx = np.unravel_index(vis.argmax(), vis.shape)
    print(
        id,
        n,
        int(bearing.sum()),
        len(air),
        "drift",
        f"{drift:.2e}",
        "head/v",
        peak(np.diff(head, axis=0)),
        "a",
        peak(np.diff(head, n=2, axis=0)),
        "body",
        peak(np.diff(body, axis=0)),
        "tip",
        peak(np.diff(tip, axis=0)),
        "slots",
        round(float(vis.max()), 2),
        int(idx[0] + 1),
        flush=True,
    )
    return np.hstack((head, body, feet[:, :, :2].reshape(n, -1)))


def review(id, base):
    last = None
    bounds = []
    delta = []
    areas = []
    for f, pixels in proof(id, base):
        alpha = cv.extractChannel(pixels, 3)
        mask = cv.threshold(alpha, 100, 255, cv.THRESH_BINARY)[1]
        x, y, w, h = cv.boundingRect(mask)
        bounds.append((x, y, 960 - x - w, 540 - y - h))
        areas.append(cv.countNonZero(mask) / build(id)[0][f].scale ** 2)
        cur = cv.resize(
            cv.cvtColor(pixels, cv.COLOR_RGBA2mRGBA),
            (320, 180),
            interpolation=cv.INTER_AREA,
        )
        if last is not None:
            delta.append(cv.norm(cur, last, cv.NORM_L1) / cur.size)
        last = cur
    bounds = np.array(bounds)
    ratio = np.abs(np.diff(np.log(areas)))
    print(
        id,
        "net",
        bounds.min(0),
        bounds.argmin(0),
        "area",
        round(float(ratio.max()), 3),
        ratio.argmax() + 1,
        "alpha/draw",
        np.argsort(delta)[-5:] + 1,
        "holds",
        np.count_nonzero(np.array(delta) < 0.005),
        flush=True,
    )
    assert np.all(bounds > 1)
    assert np.all(np.asarray(delta) >= 0.005)


if __name__ == "__main__":
    assert len(CAST) == 6
    traces = {id: inspect(id) for id in CAST}
    for a, b in combinations(traces.values(), 2):
        assert not np.any(
            np.all(
                np.isclose(a[: min(len(a), len(b))], b[: min(len(a), len(b))]), axis=1
            )
        )
    if len(sys.argv) > 1:
        for id in sys.argv[2:] or CAST:
            review(id, Path(sys.argv[1]))
