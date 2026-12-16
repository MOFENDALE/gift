"""24 fps · 画面绝对坐标，脚锚为鞋底下一行，腕为阿禾侧。"""

import csv
from itertools import pairwise
from pathlib import Path


def track(f, keys):
    if f <= keys[0][0]:
        return keys[0][1:]
    for (a, *start), (b, *end) in pairwise(keys):
        if f <= b:
            return tuple(
                round(x + (y - x) * (f - a) / (b - a)) for x, y in zip(start, end)
            )
    return keys[-1][1:]


def anchors(f):
    """返回 x,y,wx,wy；grip0 的母腕为 wx-18,wy-16。"""
    if not 0 <= f < 120:
        raise ValueError(f)
    (x,) = track(
        f,
        [
            (0, 300),
            (10, 328),
            (20, 356),
            (30, 384),
            (40, 412),
            (44, 423),
            (46, 428),
            (48, 430),
        ],
    )
    dx, dy = track(
        f,
        [
            (0, -46, -94),
            (2, -46, -92),
            (7, -45, -96),
            (12, -46, -92),
            (17, -47, -96),
            (22, -46, -92),
            (27, -45, -96),
            (32, -46, -92),
            (37, -47, -96),
            (42, -46, -92),
            (46, -45, -95),
            (48, -46, -94),
            (50, -47, -92),
            (54, -46, -94),
            (59, -46, -94),
            (61, -47, -93),
            (64, -46, -98),
            (67, -44, -104),
            (69, -44, -105),
            (71, -44, -104),
            (76, -46, -96),
            (79, -46, -95),
            (84, -46, -97),
            (94, -45, -93),
            (99, -46, -94),
            (110, -46, -94),
            (114, -46, -95),
            (119, -46, -94),
        ],
    )
    return x, 392, x + dx, 392 + dy


if __name__ == "__main__":
    with Path(__file__).with_name("anchors.csv").open("w", newline="") as out:
        rows = csv.writer(out, lineterminator="\n")
        rows.writerow(("frame", "x", "y", "wx", "wy"))
        for f in range(120):
            x, y, wx, wy = anchors(f)
            assert -47 <= wx - x <= -44 and -105 <= wy - y <= -90
            rows.writerow((f, x, y, wx, wy))
