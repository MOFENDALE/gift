"""读入动作谱校验挂点、头部边界及纸底投影，不重烘主片。"""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import head55
from score import N, pose, produce

SAMPLES = (
    0,
    53,
    57,
    58,
    59,
    61,
    82,
    100,
    101,
    102,
    165,
    216,
    234,
    253,
    297,
    322,
    324,
    338,
    361,
    400,
    445,
    478,
    484,
    523,
    599,
)


def draw(p, bg):
    img = np.full((470, 640, 3), bg, np.uint8)
    head55.face(img, p)
    return img


def check(f):
    p = pose(f)
    b = np.array(head55.bite(p))
    t = np.array(head55.anchor(p)[:2])
    off = np.array([0, 220])
    p.face[:2] += off
    assert np.allclose(head55.bite(p), b + off)
    assert np.allclose(head55.anchor(p)[:2], t + off)
    assert 0 <= p.face[2] <= 2
    pos = p.face.copy()
    black = draw(p, 0)
    assert np.array_equal(p.face, pos)
    assert cv.countNonZero(black[:, :, 0]) > 17000
    assert not black[[0, -1]].any() and not black[:, [0, -1]].any(), f
    x, y = np.rint((b + off) / 2).astype(int)
    if 322 <= f <= 478:
        assert black[y, x, 0] > 20, f
    x, y = np.rint((t + off) / 2).astype(int)
    # 梅扣中心在耳钱下方，度量其到头部实色的距离，另由合身画面核接点。
    dy, dx = np.nonzero(black[y - 35 : y + 36, x - 35 : x + 36, 0] > 16)
    assert dx.size, f
    distance = np.hypot(dx - 35, dy - 35).min() * 2
    if f in SAMPLES:
        white = draw(p, 255)
        warm = draw(p, produce.PAPER)
        restore, _ = produce.composite(black, white)
        error = cv.absdiff(warm, restore)
        # 报出边缘单粒异常，用复合误差与影响面积共同检查整张回贴。
        count = np.count_nonzero(error.max(axis=2) > 6)
        print(
            f"F{f:03d} mean={error.mean():.6f} max={error.max():.1f} pixels>6={count}",
            flush=True,
        )
        assert error.mean() < 0.012 and count < 120, f
        if p.face[2] <= 1:
            assert error.max() < 6, f
        assert np.array_equal(black, draw(p, 0))
        if p.face[2] <= 1 and p.grip == 0:
            old = np.zeros_like(black)
            head55.eyes.face(old, p)
            assert np.array_equal(black, old)
    return f, distance


if __name__ == "__main__":
    cv.setNumThreads(1)
    stats = list(produce.stream(check, range(N)))
    print(len(stats), "frames,", len(SAMPLES), "matte checks")
    frame, maximum = max(stats, key=lambda row: row[1])
    print(f"F{frame:03d} maximum anchor distance to isolated head {maximum:.1f} px")
