"""独立解码两套导出，按支撑、掌与轮廓重验。"""

import csv
import hashlib
import sys
from itertools import pairwise
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw

from .base import HERE, draft, off, record
from .keys import BODY, FAR, GAIT, NEAR, REST, SOLE, STOP, TRAVEL, pose
from .paint import HEM, SETTLE, C, coat, draw, fingers, portrait


def check_motion(poses):
    for track in (BODY, TRAVEL, REST, STOP, NEAR, FAR, GAIT, SOLE, HEM, SETTLE):
        assert all(a[0] < b[0] for a, b in pairwise(track))
    with (HERE / "step.csv").open() as fh:
        for p, row in zip(poses, csv.DictReader(fh), strict=True):
            assert {k: int(v) for k, v in row.items()} == record(p), p["f"]
    assert poses[0]["x"] == 275 and poses[-1]["x"] == 465
    land = []
    for p in poses:
        f = p["f"]
        prev = poses[f - 1]
        assert min(p[s]["shoe"].lift for s in ("near", "far")) == 0
        if f:
            assert 0 <= p["x"] - prev["x"] <= 4
        for s in ("near", "far"):
            a = p[s]
            z = a["shoe"]
            last = prev[s]["shoe"]
            if z.lift == 0:
                if not f or last.lift:
                    land.append((f, s, z.x))
                else:
                    assert z.x == last.x, (s, f)
            for j, k in [("shoulder", "elbow"), ("elbow", "wrist")]:
                assert 18 <= dist(a[j], a[k]) <= 23, (s, f, j)
    assert land == [
        (0, "near", 293),
        (0, "far", 256),
        (14, "far", 330),
        (28, "near", 367),
        (42, "far", 404),
        (56, "near", 441),
        (70, "far", 476),
        (84, "near", 454),
    ], land


def clearance(p, near):
    side = p["near" if near else "far"]
    f = p["f"]

    def layer():
        return Image.new("RGBA", (960, 540))

    palm = layer()
    fingers(palm, ImageDraw.Draw(palm), side, f, near)
    border = layer()
    if near:
        coat(border, ImageDraw.Draw(border), p)
    else:
        border.alpha_composite(portrait(p), off(p["chin"], -64, -70))
    left, top, right, bottom = palm.getbbox()
    # 采用整个掌区的横向净距下界，不依赖手指实际露色宽度。
    b = border.crop((0, top, 960, bottom)).getbbox()
    gap = None if not b else b[0] - right if near else left - b[2]
    sleeve = draw(p)
    if not near:
        # 腕心七粒方窗要有实心肤色块，防止半握与抬掌间只剩一根细线。
        wx, wy = side["wrist"]
        skin = {C[c] for c in "XYZUVW"}
        wrist = {
            (x, y)
            for x in range(wx - 3, wx + 4)
            for y in range(wy - 3, wy + 4)
            if sleeve.getpixel((x, y)) in skin
        }
        assert len(wrist) >= 25 and any(
            all((x + i, y + j) in wrist for i in range(3) for j in range(3))
            for x, y in wrist
        ), f
    visible = sum(
        palm.getpixel((x, y))[3] and sleeve.getpixel((x, y)) == palm.getpixel((x, y))
        for x in range(left, right)
        for y in range(top, bottom)
    )
    if not near and (131 <= f <= 135 or 145 <= f <= 150):
        assert visible >= 150, f
    return gap, visible


def verify(dest, paint, poses):
    sha = hashlib.sha256()
    unique = set()
    heights = []
    for p in poses:
        f = p["f"]
        im = Image.open(dest / f"{f:03}.png")
        assert im.mode == "RGBA" and im.size == (960, 540)
        data = im.tobytes()
        sha.update(data)
        unique.add(hashlib.sha256(data).digest())
        assert data == paint(p).tobytes(), f
        mask = im.getchannel("A")
        box = mask.getbbox()
        left, top, right, bottom = box
        assert 0 < left < right < 960 and 0 < top < bottom < 540
        heights.append(bottom - top)
        assert not any(mask.histogram()[1:255]), f
        for s in ("near", "far"):
            z = p[s]["shoe"]
            y = z.y - z.lift
            assert mask.crop((z.x - 9, y, z.x + 13, y + 1)).getbbox(), (f, s)
        assert bottom - 1 == max(
            p[s]["shoe"].y - p[s]["shoe"].lift for s in ("near", "far")
        )
        cut = mask.crop(box)
        ImageDraw.floodfill(cut, off(p["hip"], -left, -top), 0)
        assert not cut.getbbox(), (f, cut.getbbox())
    assert heights[-1] == 154
    print(
        dest.name, len(unique), min(heights), max(heights), heights[-1], sha.hexdigest()
    )


def check(root):
    poses = [pose(i) for i in range(180)]
    check_motion(poses)
    for near, seq, min_gap in [(True, range(94, 180), 2), (False, range(116, 158), 5)]:
        readings = [(*clearance(poses[f], near), f) for f in seq]
        gap = min((g, f) for g, _, f in readings if g is not None)
        area = min((a, f) for _, a, f in readings)
        assert gap[0] >= min_gap and area[0] >= 56, (near, gap, area)
        print("near" if near else "far", "gap/frame", gap, "exposed/frame", area)
    verify(root / "step", draw, poses)
    verify(root / "stepBase", draft, poses)


if __name__ == "__main__":
    check(Path(sys.argv[1]))
