"""只转极小的一个角度，复现旧稿在换面边界上会跳变的线条。"""

import sys
from pathlib import Path
from types import SimpleNamespace

import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render61 as ink


def head(w, *, old=False, lid=0.0):
    p = SimpleNamespace(
        f=0,
        t=0,
        lid=lid,
        ear=0,
        mood="blink",
        grip=0,
        face=np.array([640, 360, w, 0, 0, 0, 0.90]),
    )
    img = np.full((540, 960, 3), [252, 236, 210], np.uint8)
    if old:
        ink.head58.head56.face(img, p, lashes=ink.lashes if lid else None)
    else:
        ink.portrait(img, p)
    return img[85:465, 280:680].copy()


def jump(w, **opts):
    a, b = (head(w + d, **opts) for d in (-0.0002, 0.0002))
    return np.count_nonzero(cv.absdiff(a, b).max(axis=2) > 40)


if __name__ == "__main__":
    for w in (0.431, 0.493, 0.765, 1.64):
        old, new = jump(w, old=True), jump(w)
        print(w, old, "->", new)
        assert old > 100 and new < 30
    for w in (0.26, 0.614, 0.93, 1.4, 1.514, 1.552, 1.604, 1.739, 1.802, 1.875, 1.9):
        assert jump(w) < 30, w
    # A folded far eye follows the same profile as an open one.
    for w in (1.56, 1.64, 1.76, 1.84):
        for lid in (0.5, 1.0):
            assert jump(w, lid=lid) < 30, (w, lid)
    for w in (0, 1, 2):
        assert np.array_equal(head(w), head(w, old=True)), w
