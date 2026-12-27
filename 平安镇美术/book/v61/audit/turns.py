"""先查换稿边界，再按成片的实际转速追踪瞳光和牙缝。"""

import sys
from copy import copy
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


def profile_edge(lion, f):
    """取景回到同一个头心、角度和倍率，读远眼下沿、鼻梁、须根的外轮廓。"""
    p = ink.stage.pose(lion, f)
    alpha = ink.raw(lion, f)[:, :, 3]
    center = ink.stage.screen(p, p.face[:2]) * 0.75
    matrix = cv.getRotationMatrix2D(tuple(center), p.face[3], 1 / (0.75 * p.scale))
    matrix[:, 2] += [265, 268] - center
    face = cv.warpAffine(alpha, matrix, (500, 305))
    mask = face[220:305, 350:500] >= 128
    assert mask.any(axis=1).all() and not mask[:, -1].any(), (lion, f)
    return 499 - np.argmax(mask[:, ::-1], axis=1)


def half_steps():
    # 小角度的左右极限接得上，实际一步也可能把整片脸颊切掉。
    for lion, start in (
        ("red", 94.5),
        ("black", 42),
        ("black", 42.5),
        ("gold", 63.5),
        ("white", 166.5),
        ("jade", 141),
        ("pink", 80),
    ):
        end = start + 0.5
        delta = profile_edge(lion, end) - profile_edge(lion, start)
        step = np.abs([zone.mean() for zone in np.split(delta, [30, 61])])
        step *= ink.stage.pose(lion, end).scale * 0.75
        print(lion, start, "eye / bridge / whiskers", step.round(2))
        assert np.all(step < [5, 7.5, 6]), (lion, start, step)


def cheek():
    # 玄雷 F043、青岚 F142 的头向。外窗应露出纸底，内窗须保住眼下至鼻梁的连接。
    for lion, f in (("black", 43), ("jade", 142)):
        w = ink.stage.pose(lion, f).face[2]
        strip = head(w)[158:180]
        paint = np.abs(strip.astype(int) - [252, 236, 210]).max(axis=2) > 25
        outside, ridge = paint[:, 322:343].sum(), paint[:, 309:316].sum()
        print(lion, f, "cheek / ridge", outside, ridge)
        assert outside < 55 and ridge > 136, (lion, f, outside, ridge)


def stride(previous):
    """只换真实头向，锁住金绣 F025 的目光和下颌，避免动作盖掉笔画错位。"""
    glints, spacing = [], []
    for f in range(21, 32):
        p = copy(ink.stage.pose("red", 25))
        p.face = p.face.copy()
        p.face[:4] = 640, 360, ink.stage.pose("red", f).face[2], 0
        img = np.full((720, 1280, 3), [253, 235, 202], np.uint8)
        if previous:
            # Use the actual 3c9cfd7 projection, including its own highlight anchors.
            p.accents = ink.turn61.GLINTS
            p.turn_ink = ink.turn61.front
            p.profile_ink = ink.turn61.profile
            ink.head58.head56.face(img, p)
        else:
            ink.portrait(img, p)
        frame = img[110:568, 410:890]
        white = cv.inRange(frame, (229, 215, 199), (255, 255, 255))
        _, _, stats, centres = cv.connectedComponentsWithStats(white)
        dots = sorted(
            (x, y, s[-1])
            for (x, y), s in zip(centres, stats)
            if 180 < y < 238 and (125 < x < 200 or 331 < x < 379) and 14 < s[-1] < 400
        )
        assert len(dots) == 4, (f, dots)
        glints.append(dots)
        # 在下排牙齿的同一截面数内部墨线，排除两端的嘴角。
        row = frame[378, 205:315]
        dark = (row[:, 0] <= 226) | (row[:, 1] <= 182)
        starts = np.flatnonzero(np.diff(dark.astype(int), prepend=0) == 1)
        ends = np.flatnonzero(np.diff(dark.astype(int), append=0) == -1)
        cuts = [
            (a + b) * 0.5
            for a, b in zip(starts, ends)
            if 0 < a and b < len(row) - 1 and b - a < 7 and 7 < a < 100
        ]
        assert len(cuts) >= 3, (f, cuts)
        spacing.extend(np.diff(cuts))
    points = np.array(glints)
    step = np.linalg.norm(np.diff(points[:, :, :2], axis=0), axis=2).max()
    near = points[:, 0, 2].min()
    gap = min(spacing)
    print(
        "3c9cfd7" if previous else "new",
        "red F021-031: glint step / near light area / tooth spacing",
        step,
        near,
        gap,
    )
    if previous:
        assert near < 45 and gap < 12
    else:
        assert step < 4 and near > 55 and gap > 17


if __name__ == "__main__":
    cheek()
    half_steps()
    stride(True)
    stride(False)
    for w in (0.431, 0.493, 0.765, 1.64):
        old, new = jump(w, old=True), jump(w)
        print(w, old, "->", new)
        assert old > 100 and new < 30
    for w in (
        0,
        0.26,
        0.27,
        0.614,
        0.67,
        0.93,
        1,
        1.4,
        1.47,
        1.514,
        1.552,
        1.604,
        1.739,
        1.802,
        1.875,
        1.9,
        1.92,
    ):
        assert jump(w) < 30, w
    # A folded far eye follows the same profile as an open one.
    for w in (1.56, 1.64, 1.76, 1.84):
        for lid in (0.5, 1.0):
            assert jump(w, lid=lid) < 30, (w, lid)
    for w in (0, 1, 2):
        assert np.array_equal(head(w), head(w, old=True)), w
