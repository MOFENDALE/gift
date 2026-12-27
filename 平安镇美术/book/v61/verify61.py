"""运动复核。位移是工作纸上的逐格差，承重只比较上一格与本格都落地的脚。"""

import sys
from itertools import combinations
from pathlib import Path

import cv2 as cv
import numpy as np
from stage61 import CAST, build, info, screen, tracks

from train61 import spine  # isort: skip
from finish61 import proof  # isort: skip
from render61 import letter, neck  # isort: skip


def peak(delta):
    d = np.linalg.norm(delta, axis=-1)
    return f"{d.max():.2f}@{d.argmax() + 1}"


def landing(id, data, drop, opened):
    """检查画出来的纸缘，提结本身不动仍可能有一角穿地。"""
    sheet = np.zeros((540, 960, 4), np.uint8)
    for f in range(drop - 16, opened):
        sheet.fill(0)
        letter(sheet, id, f, data[f])
        x, y, w, h = cv.boundingRect(
            cv.compare(cv.extractChannel(sheet, 3), 128, cv.CMP_GT)
        )
        assert w > 0 and y + h <= 489, (id, f, x, y, w, h)
        if f == drop:
            edge = (x, w)
        if f >= drop:
            assert (x, w) == edge and y + h == 489, (id, f, x, y, w, h)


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
    # Require a real change of flank on the delivery, including a frontal
    # passage and a new footprint from each leg, even if the eyes lead.
    _, take, drop, _ = a["beats"]
    span = body[take:drop, 0] - body[take:drop, 2]
    yaw = np.array([p.face[2] for p in frames[take:drop]])
    assert span.min() < -140 and span.max() > 140 and np.min(abs(span)) < 20, id
    assert yaw.min() < -0.7 and yaw.max() > 0.7, id
    assert {i for f, _, _, i in prints if take < f <= drop} == set(range(4)), id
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
    landing(id, data, show["drop"], show["open"])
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


def connected(alpha, p):
    """剥去轮廓的细线，检查头胸之间仍有连续的实色体积。"""
    points = np.rint(0.75 * screen(p, np.array([p.chest, p.face[:2]]))).astype(int)
    x, y = np.maximum(0, points.min(axis=0) - 135)
    right, bottom = points.max(axis=0) + 135
    visible = np.uint8(alpha[y:bottom, x:right] >= 128)
    core = cv.distanceTransform(visible, cv.DIST_L2, 3) > 16
    _, labels = cv.connectedComponents(core.astype("uint8"))
    a, b = (labels[j - y, i - x] for i, j in points)
    return a == b and a > 0


def review(id, base):
    last = None
    bounds = []
    delta = []
    areas = []
    for f, pixels in proof(id, base):
        p = build(id)[0][f]
        neck(pixels, id, p)
        alpha = cv.extractChannel(pixels, 3)
        assert connected(alpha, p), (id, f, "neck")
        mask = cv.threshold(alpha, 100, 255, cv.THRESH_BINARY)[1]
        x, y, w, h = cv.boundingRect(mask)
        bounds.append((x, y, 960 - x - w, 540 - y - h))
        areas.append(cv.countNonZero(mask) / p.scale**2)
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
