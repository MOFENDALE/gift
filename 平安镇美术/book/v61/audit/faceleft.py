"""有符号转面验收。python -B audit/faceleft.py，独立于六场动作谱。"""

import sys
from pathlib import Path
from types import SimpleNamespace

import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.turns import head, jump
from render61 import front61, portrait

cv.setNumThreads(1)


def eyes(w):
    """固定视线，沿两张原画实测的瞳光轨迹找四粒高光，排除耳钱和眼白。"""
    mask = cv.inRange(head(w), (229, 215, 199), (255, 255, 255))
    _, _, stats, centers = cv.connectedComponentsWithStats(mask)
    front = np.array([[405, 245], [421, 246], [549, 244], [563, 247]])
    left = np.array([[373, 234], [387, 234], [514, 244], [536, 243]])
    want = front + abs(w) * (left - front) - (280, 85)
    distance = np.linalg.norm(centers[:, None, :] - want, axis=2)
    picked = np.argmin(distance, axis=0)
    area = stats[picked, cv.CC_STAT_AREA]
    assert len(set(picked)) == 4 and distance.min(axis=0).max() < 6, (w, picked)
    assert np.all((area > 8) & (area < 230)), (w, area)
    return area.min()


def knot():
    """在二维坐标色板上读回收颌位移，分别核对红结位置和画笔实际受力中心。"""
    y, x = np.indices((720, 1280), dtype=np.uint16)
    rgba = np.zeros((720, 1280, 4), dtype=np.uint8)
    rgba[:, :, 0], rgba[:, :, 1], rgba[:, :, 3] = x % 256, y % 256, 255
    image = np.empty((720, 1280, 3), np.uint8)
    errors = []
    for w, roll in ((-1, 12), (-0.58, -9), (-0.04, 6), (0, -7), (0.72, 11)):
        face = np.array([640, 360, w, roll, -0.7, 0.15, 0.8])
        p = SimpleNamespace(face=face.copy(), grip=1.0)
        c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll))
        rot = np.array([[c, -s], [s, c]])
        at = face[:2] + rot @ [68 * w, 73 - 2 * abs(w)]
        np.testing.assert_allclose(front61.bite(p), at, rtol=0, atol=1e-9)
        if w >= 0:
            assert front61.bite(p) == front61.head56.bite(p)
        portrait(image, p, (0, 0, rgba))
        assert np.array_equal(p.face, face)
        # 牙床最深处在唇线下约 24 格。满衔收颌 25 格，方向跟真实 roll。
        i, j = np.rint(at + rot @ [-18 * w, 24]).astype(int)
        moved = (image[j, i, :2].astype(float) - [i, j] + 128) % 256 - 128
        errors.append(np.linalg.norm(moved - rot @ [0, 25]))
        assert errors[-1] < 1, (w, roll, moved)
    return max(errors)


if __name__ == "__main__":
    # 正面沿用原笔。左右投影从两侧逼近时，同一采样网格必须给出同色。
    center = head(0)
    assert np.array_equal(center, head(0, old=True))
    assert np.array_equal(head(1e-9), head(-1e-9))
    assert cv.absdiff(center, head(-1e-9)).max() <= 1
    yaws = (0, -0.27, -0.38, -0.40, -0.44, -0.50, -0.52, -0.54, -0.67)
    drift = [jump(w) for w in yaws]
    drift.extend(jump(0, lid=lid) for lid in (0.5, 1.0))
    assert max(drift) < 30, drift
    print(
        "pixels over 40 / min glint area / max clamp error",
        max(drift),
        min(eyes(w) for w in (*yaws, -1)),
        knot(),
    )
