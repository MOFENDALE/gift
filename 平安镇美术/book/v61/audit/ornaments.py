"""python -B audit/ornaments.py 库外目录 [--stride]

以当前 render61 双底合身稿对照两支上色笔。每对左为 seams.eyes，右为
render61 实用笔。局部窗只除去头部滚转和镜头倍率，不改头向。单位为 960 画幅像素。
--stride 单验送福的双向上色。stride.png 为同底新旧笔，右排含跟随真尾骨的饰件。
"""

import argparse
import sys
from copy import copy
from pathlib import Path
from types import FunctionType, SimpleNamespace

import cv2 as cv
import numpy as np
from windows import paper

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render61 as film
import train61
from ornaments61 import _temple, plate
from seams import eyes

cv.setNumThreads(1)
RAW = FunctionType(
    film.raw.__code__, dict(film.raw.__globals__, costume=lambda *_: None)
)
START = {"black": 23, "gold": 287, "white": 186, "jade": 25, "pink": 57}


def sweep(lion, direction=1):
    """只投远冠，宽高在正面到小斜角不变，转侧后不留细线。"""
    q = SimpleNamespace(scale=1, ear=0)
    canvas = np.zeros((540, 960, 3), np.uint8)
    spans = []
    for angle in np.linspace(0.27, 1, 74):
        q.face = (640, 360, angle * direction, 0)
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
    if lion == "red" or (
        not hasattr(p, "swing") and lion != "black" and not 0.27 < p.face[2] < 1
    ):
        assert np.array_equal(was, now), (lion, f)
    return p, clean, was, now


def window(lion, f, box):
    p, _, was, now = pair(lion, f)
    x, y, w, h = box
    if p.face[2] < 0:
        x = -x - w
    center = film.stage.screen(p, p.face[:2]) * 0.75
    mat = cv.getRotationMatrix2D(tuple(center), float(p.face[3]), 1 / float(p.scale))
    mat[:, 2] -= center + (x, y)
    views = [cv.warpAffine(paper(im), mat, (w, h)) for im in (was, now)]
    # 拦截只改了单独画笔、合片仍用旧贴花的情况。
    if 0.45 < abs(p.face[2]) < 0.8:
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


def seam(lion, p, clean):
    """保持同一份底稿与光源，分别让头和胸在零度两侧取样。"""

    def dyed(face, turn):
        q = copy(p)
        q.face = p.face.copy()
        q.face[2] = face
        q.turn = turn
        return film.costume(clean.copy(), q, lion)

    # 用略偏左的头跨过胸向零点，避免头和身体一起翻两次掩盖错误。
    for a, b in [((-1e-8, p.turn), (0, p.turn)), ((-0.45, -1e-8), (-0.45, 0))]:
        diff = cv.absdiff(dyed(*a), dyed(*b))
        jump = np.count_nonzero(diff.max(axis=2) > 30)
        assert jump < 8, (lion, a, b, jump)
        print(lion, a[0], "jump", jump, "peak", diff.max())


def pads(folder):
    """玄雷 F264 同时看到翻起的画右前掌和它后方的腕绒。"""
    p, clean, was, now = pair("black", 264)
    x, y = np.rint(film.stage.screen(p, p.feet[1][0]) * 0.75).astype(int)
    radius = round(88 * p.scale)
    box = np.s_[y - radius : y + 5, x - radius : x + radius]
    p.ankles = [(0, 0, 0, 0)] * 4
    cold = film.costume(clean.copy(), p, "black")
    red, green, _, _ = cv.split(clean[box])
    ruff = cv.subtract(red, green) < 65
    old, new = [cv.absdiff(a[box], cold[box]).max(axis=2) > 20 for a in (was, now)]
    stains = [np.count_nonzero(k & ruff) for k in (old, new)]
    areas = cv.connectedComponentsWithStats(new.astype("uint8"))[2][1:, cv.CC_STAT_AREA]
    # 不能靠取消暖色来消除腕绒染色，三个趾垫和一个主垫都要看得见。
    assert np.count_nonzero(areas > 20) == 4 and areas.max() > 250, areas
    assert stains[0] > 100 and stains[1] < 30, stains
    save(folder / "pads.png", [paper(a[box]) for a in (was, now, cold)], 3)
    print("black 264 ruff", *stains, "pads", *sorted(areas[areas > 20]))


def stride(folder):
    pads(folder)
    panels = []
    for lion in film.stage.CAST:
        poses = film.stage.build(lion)[0]
        walk = [i for i, p in enumerate(poses) if hasattr(p, "swing")]
        if lion != "red":
            sweep(lion, -1)
        # 先选头过正面的那一拍，再看尾焰从画右露出的一拍。
        cross = min(
            walk, key=lambda i: abs(poses[i].face[2]) + 0.1 * abs(poses[i].turn)
        )
        left = min(walk, key=lambda i: poses[i].turn + poses[i].swing)
        assert poses[left].turn < 0 and poses[left].swing < 0, lion
        for f in (cross, left):
            p, clean, was, now = pair(lion, f)
            if f == cross and lion != "red":
                seam(lion, p, clean)
            if f == left and lion != "red":
                # 不能只把尾扣翻到屏幕右边。按新尾骨61号点查实色。
                point = train61.spine(p)[61, :2]
                x, y = np.rint(film.stage.screen(p, point) * 0.75).astype(int)
                r = round(42 * p.scale)
                box = np.s_[y - r : y + r, x - r : x + r]
                ink = cv.absdiff(was[box], now[box]).max(axis=2)
                changed = np.count_nonzero(ink > 20)
                assert changed > 20, (lion, f, x, y, changed)
                print(lion, f, "plume", x, y, changed)
            row = cv.resize(
                np.hstack([paper(was), paper(now)]),
                (960, 270),
                interpolation=cv.INTER_AREA,
            )
            text = f"{lion} F{f:03}   head {p.face[2]:+.2f}    body {p.turn:+.2f}    tail {p.swing:+.2f}"
            cv.putText(
                row,
                text,
                (5, 16),
                cv.FONT_HERSHEY_SIMPLEX,
                0.45,
                (39, 31, 34),
                1,
                cv.LINE_AA,
            )
            panels.append(row)
    save(folder / "stride.png", panels, 2)
    print("OK", len(START) * 74, "left angles,", len(panels) + 1, "full frames")


def check(folder):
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
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--stride", action="store_true")
    args = parser.parse_args()
    assert not args.output.resolve().is_relative_to(film.stage.ROOT.parents[2])
    args.output.mkdir(parents=True, exist_ok=True)
    (stride if args.stride else check)(args.output)
