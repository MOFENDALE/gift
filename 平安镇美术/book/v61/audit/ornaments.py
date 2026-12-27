"""python -B audit/ornaments.py 库外目录

以当前 render61 双底合身稿对照两支上色笔。每对左为 seams.eyes，右为
render61 实用笔。只除去头部滚转和镜头倍率，不改头向。窗内单位为 960 画幅像素。
"""

import sys
from copy import copy
from pathlib import Path
from types import FunctionType, SimpleNamespace

import cv2 as cv
import numpy as np
from windows import paper

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render61 as film
from ornaments61 import _temple, plate
from seams import eyes

cv.setNumThreads(1)
RAW = FunctionType(
    film.raw.__code__, dict(film.raw.__globals__, costume=lambda *_: None)
)
START = {"black": 23, "gold": 287, "white": 186, "jade": 25, "pink": 57}


def sweep(lion):
    """只投远冠，宽高在正面到小斜角不变，转侧后不留细线。"""
    q = SimpleNamespace(scale=1, ear=0)
    canvas = np.zeros((540, 960, 3), np.uint8)
    spans = []
    for angle in np.linspace(0.27, 1, 74):
        q.face = (640, 360, angle, 0)
        canvas.fill(0)
        _temple(canvas, q, lion, plate(lion, "crown"))
        mask = cv.inRange(canvas, (0, 0, 0), (7, 7, 7))
        lit = cv.bitwise_not(mask)
        spans.append((cv.countNonZero(lit), *cv.boundingRect(lit)[2:]))
    area, width, height = np.array(spans).T
    assert area[0] > 1000 and not area[-2:].any(), lion
    assert max(np.ptp(a[:14]) for a in (width, height)) <= 2, lion
    assert np.diff(area).max() < area[0] * 0.01, lion


def pair(lion, f):
    p = copy(film.stage.pose(lion, f))
    p.ankles = [(0, 0, 0, film.action(p, i)[5]) for i in range(4)]
    clean = RAW(lion, f, 1280, False)
    was = eyes.costume(clean.copy(), p, lion)
    now = clean.copy()
    painted = film.costume(now, p, lion)
    assert painted is now
    assert np.array_equal(clean[:, :, 3], now[:, :, 3]), (lion, f)
    if lion == "red" or (lion != "black" and not 0.27 < p.face[2] < 1):
        assert np.array_equal(was, now), (lion, f)
    return p, was, now


def window(lion, f, box):
    p, was, now = pair(lion, f)
    x, y, w, h = box
    center = film.stage.screen(p, p.face[:2]) * 0.75
    mat = cv.getRotationMatrix2D(tuple(center), float(p.face[3]), 1 / float(p.scale))
    mat[:, 2] -= center + (x, y)
    views = [cv.warpAffine(paper(im), mat, (w, h)) for im in (was, now)]
    # 拦截只改了单独画笔、合片仍用旧贴花的情况。
    if 0.45 < p.face[2] < 0.8:
        assert np.count_nonzero(cv.absdiff(*views).max(axis=2) > 24) > 30, (lion, f)
    if lion == "black" and 40 <= f <= 47:
        # 须腹和下排白牙各取一个内窗。避开嘴角、颏绒和抗锯齿边缘。
        light = [cv.inRange(im, (216, 191, 162), (255, 255, 255)) for im in views]
        tuft, teeth = [
            [cv.countNonZero(im[a - y : b - y, c - x : d - x]) for im in light]
            for a, b, c, d in [(24, 61, 57, 125), (76, 103, 54, 118)]
        ]
        assert tuft[0] > 250 and tuft[1] < tuft[0] * 0.1, (f, tuft)
        assert teeth[0] > 150 and abs(teeth[0] - teeth[1]) < 0.05 * teeth[0], (f, teeth)
        print(f, "tuft", *tuft, "teeth", *teeth)
    result = np.full((h + 20, 2 * w, 3), (39, 31, 34), np.uint8)
    result[20:] = np.hstack(views)
    cv.putText(
        result,
        f"{lion} F{f:03}   {p.face[2]:.2f}    old / new",
        (5, 14),
        cv.FONT_HERSHEY_SIMPLEX,
        0.42,
        (255, 232, 190),
        1,
        cv.LINE_AA,
    )
    return result


def save(path, panels, columns):
    rows = [np.hstack(panels[i : i + columns]) for i in range(0, len(panels), columns)]
    cv.imencode(".png", np.vstack(rows)[:, :, ::-1])[1].tofile(str(path))


def check(folder):
    assert not folder.resolve().is_relative_to(film.stage.ROOT.parents[2])
    folder.mkdir(parents=True, exist_ok=True)
    pair("red", 25)
    pair("white", 201)
    crowns = []
    for lion, start in START.items():
        sweep(lion)
        for f in range(start, start + 6):
            crowns.append(window(lion, f, (45, -158, 147, 113)))
    save(folder / "crowns.png", crowns, 3)
    frames = [*range(39, 49), 51, 53, 67, 74, 240, 338]
    save(
        folder / "beard.png",
        [window("black", f, (-135, -6, 319, 112)) for f in frames],
        2,
    )
    print(
        "OK", len(START) * 74, "angles,", len(crowns) + len(frames) + 2, "full frames"
    )


if __name__ == "__main__":
    check(Path(sys.argv[1]))
