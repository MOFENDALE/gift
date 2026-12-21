"""Run from v55 with python -B body/check.py. Does not write frames."""

import sys
from copy import deepcopy
from pathlib import Path

import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import body55 as body
import score

cv.setNumThreads(1)


def draw(p, extra=0):
    img = np.zeros((720 + extra, 1280, 3), np.uint8)
    for i in range(3):
        body.legs(img, p, i)
    body.trunk(img, p)
    body.legs(img, p, 3)
    return img


def pad_check(p):
    q = deepcopy(p)
    q.hip[1] += 220
    q.chest[1] += 220
    q.face[1] += 220
    q.feet = [(pt + [0, 220], h) for pt, h in p.feet]
    q.ground = np.asarray(p.ground) + 220
    test = draw(q, 220)
    assert not np.any(test[:220]), p.t
    # Fractional texture sampling can round a channel one level differently.
    reference = draw(p)
    assert np.array_equal(test[220:, :, 0] > 28, reference[:, :, 0] > 28), p.t
    assert cv.norm(test[220:], reference, cv.NORM_INF) <= 1, p.t


def check():
    for tex in [
        body.body53.mantle(),
        body.body53.sleeve(True),
        body.body53.sleeve(False),
        body.paw(True)[0],
        body.paw(False)[0],
    ]:
        assert not (tex[:, :, 1] > tex[:, :, 0]).any()
        assert not (tex[:, :, :3] > tex[:, :, 3:]).any()
    img = np.zeros((720, 1280, 3), np.uint8)
    planted = 0
    bound = 0
    smallest = np.inf
    last = {}
    for t in range(score.N):
        p = score.pose(t)
        img.fill(0)
        body.trunk(img, p)
        torso = img[:, :, 0] > 28
        whole = torso.copy()
        for i, (pt, h) in enumerate(p.feet):
            img.fill(0)
            body.legs(img, p, i)
            part = img[:, :, 0] > 28
            assert cv.connectedComponents(np.uint8(part), connectivity=8)[0] == 2, (
                t,
                i,
                "split",
            )
            share = (part & torso).sum()
            assert share > 100, (t, i, share)
            smallest = min(smallest, share)
            whole |= part
            bottom = np.flatnonzero(part.any(axis=1))[-1]
            error = abs(bottom - pt[1])
            assert error < 1.5, (t, i, bottom, pt[1])
            bound = max(bound, error)
            if h:
                last.pop(i, None)
            else:
                planted += 1
                assert part[round(pt[1]) - 3, round(pt[0])], (t, i, "empty anchor")
                fixed = score.screen(pt, p.scale)
                if i in last:
                    assert np.linalg.norm(fixed - last[i]) < 1e-7, (t, i, "slide")
                last[i] = fixed
        assert not whole[[0, -1]].any() and not whole[:, [0, -1]].any(), t
        assert cv.connectedComponents(np.uint8(whole), connectivity=8)[0] == 2, (
            t,
            "body split",
        )
        if 312 <= t <= 342:
            pad_check(p)
    print(
        f"{score.N} poses, {planted} planted, max sole error {bound:.3f}, smallest join {smallest}, +220 OK"
    )


if __name__ == "__main__":
    check()
