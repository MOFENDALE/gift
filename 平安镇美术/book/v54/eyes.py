"""金绣的眉睫。由 V53 原转面器投影，在两张原画上各自合眼。"""

import sys
from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np

sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "v53"))
import movie  # isort: skip  # noqa: F401
import face53

BOX = (
    (306, 165, 460, 357),
    (685, 146, 599, 333),
    (225, 176, 354, 351),
    (598, 174, 486, 349),
)
# 从外眦到鼻侧。各眼的眼框走线不同，尤其斜面的鼻卷压在远眼上。
LIMITS = (
    "M1 40 Q124 2 149 84 L143 132 Q139 145 130 155 Q107 176 78 176 Q27 171 21 125 Q17 103 14 95 L7 112Z",
    "M4 39 Q93 7 148 96 L146 115 Q132 121 144 148 Q116 178 67 178 Q4 171 10 117Z",
    "M4 33 Q96 5 149 100 L146 144 Q126 176 75 178 Q26 173 20 111 L10 95 L4 109Z",
    "M4 33 Q104 6 149 107 L148 140 Q126 177 70 177 Q14 173 12 110Z",
)
# 闭合时外梢、弧心、内眦的高度。
CLOSE = {
    "blink": (142, 161, 144),
    "pet": (150, 148, 151),
    "impact": (133, 149, 156),
    "thanks": (146, 155, 148),
}
_mode = ContextVar("lion_lash", default=None)
_old = face53.expression


def face(img, p):
    tok = _mode.set(getattr(p, "mood", "blink"))
    try:
        face53.face(img, p)
    finally:
        _mode.reset(tok)


def expression(n, gx, gy, lid):
    mood = _mode.get()
    if mood is None or lid <= 0:
        return _old(n, gx, gy, lid)
    tex = _old(n, gx, gy, 0) if lid < 0.94 else _old(n, 0, 0, 0)
    for i in (0, 1) if n == "01" else (2, 3):
        x, y, r, b = BOX[i]
        patch = tex[2 * y : 2 * b, 2 * min(x, r) : 2 * max(x, r), :3]
        if 0.15 < lid < 0.95:
            # 高光随上帘的投影收掉，金色小光稍后熄。
            dx, dy = (15, 9) if i == 1 else (17, 10)
            ex, ey, ew, eh, *_ = face53.EYES[i]
            y0, x0 = (ey - y) * 2, (ex - min(x, r)) * 2
            ir = face53.eye_layers(i)[2]
            matte = cv.warpAffine(
                ir,
                np.float32([[1, 0, gx * dx * 2], [0, 1, gy * dy * 2]]),
                (ew * 2, eh * 2),
            )
            sub = patch[y0:, x0:]
            hh, ww = sub.shape[:2]
            matte = matte[:hh, :ww]
            sub = sub[: matte.shape[0], : matte.shape[1]]
            white = np.clip((np.float32(sub[:, :, 2]) - 130) / 75, 0, 1)
            gain = matte * white * np.clip((lid - 0.19) * 3.6, 0, 1)
            sub[:] = np.uint8(sub + gain[:, :, None] * (np.float32([63, 10, 13]) - sub))
        layer = feather(i, float(lid), mood)
        patch[:] = np.uint8(
            np.minimum(255, layer[:, :, :3] + patch * (1 - layer[:, :, 3:4]) + 0.5)
        )
    return tex


face53.expression = expression


@lru_cache(4)
def mask(i):
    d = face53.desk(np.zeros((360, 300, 3), np.uint8))
    d.paint(LIMITS[i], "ffffff")
    return np.float32(np.asarray(d.image)[:, :, 0:1]) / 255


@lru_cache(72)
def feather(i, lid, mood):
    h = min(lid * 1.07, 1)
    x, y, r, b = BOX[i]
    d = face53.desk(np.zeros((360, 300, 4), np.uint8))
    brush = d.paint
    outer, arc, inner = CLOSE[mood]
    l = (73 if i == 0 else 76) * (1 - h) + outer * h
    m = (66 if i == 0 else 70) * (1 - h) + arc * h
    n = (116 if i != 1 else 121) * (1 - h) + inner * h
    c = (4 * m - l - n) / 2
    side = (0.5 - h) * 16
    tip = 7 if i != 1 else 11
    # 接着原白眉的轮廓向下放。下缘只有一条墨线，外梢分叉。
    edge = (
        f"M{tip} {l - 4} Q19 {l + 5} 34 {l + 2} C60 {m + side - 2} 98 {c - 4} 144 {n}"
    )
    brush(
        "M21 113 Q58 74 142 115 L150 184 L18 184Z",
        (70, 185, 150, 60, "ffedcf", "d69e78"),
        np.clip((h - 0.76) / 0.21, 0, 1),
    )
    brush(
        edge + f" C94 {c + 20} 59 {m + side + 20} 29 {l + 21}Z",
        "591017",
        0.27 * (1 - h),
    )
    brush(
        edge
        + f" Q145 67 102 54 Q80 46 62 47 L69 52 Q35 41 5 54 Q14 {l - 23} {tip} {l - 4}Z",
        (57, 61, 100, 116, "fff9df", "dda278"),
    )
    brush(
        f"M8 54 Q45 57 83 {m - 29} L73 {m - 36} Q116 {m - 31} 139 {n - 19} Q120 {m - 26} 95 {m - 12} L98 {m - 18} Q75 {m - 9} 52 {l - 14} L63 {l - 11} Q37 {l + 1} 14 {l - 14} Q42 {l - 11} 43 {l - 25} Q24 {l - 21} 8 54Z",
        (61, 55, 85, 103, "fffdf3", "fff1cd"),
        min(1, h * 1.75),
    )
    brush(
        f"M44 45 Q95 57 109 {m - 27} Q91 {m - 42} 80 {m - 39} L87 {m - 30} Q58 {m - 50} 31 {m - 28} Q56 {m - 46} 64 {m - 47} Q50 59 44 45Z",
        "fffdf1",
        h * 0.95,
    )
    brush(
        f"M23 {l - 13} Q50 {l} 75 {m - 18} Q60 {m - 4} 41 {l - 8} L45 {l - 5} Q29 {l - 5} 23 {l - 13}Z",
        "ffedcc",
        h,
    )
    brush(
        edge
        + f" C100 {c + 11} 57 {m + side + 10} 37 {l + 13} Q25 {l + 16} 16 {l + 11} Q26 {l + 11} 29 {l + 8} Q15 {l + 9} {tip} {l - 4}Z",
        (75, m, 65, 20, "71151a", "400810"),
    )
    if i in (0, 2):
        # 眼框只收帘面，挑出的两笔压在眶外的绒上。
        d = face53.desk(np.uint8(np.asarray(d.image) * mask(i)))
        d.paint(
            f"M4 {l - 8} Q15 {l + 4} 34 {l + 2} L46 {l + 6} Q16 {l + 17} 4 {l - 8}Z",
            "581017",
        )
        d.paint(
            f"M13 {l + 15} Q21 {l + 12} 24 {l + 4} L43 {l + 8} Q24 {l + 21} 13 {l + 15}Z",
            "581017",
        )
    layer = np.float32(np.asarray(d.image))
    layer[:, :, 3] /= 255
    layer *= (1 if i in (0, 2) else mask(i)) * min(1, h * 6)
    layer = cv.resize(layer, (abs(r - x) * 2, (b - y) * 2), interpolation=cv.INTER_AREA)
    return layer if x < r else layer[:, ::-1]
