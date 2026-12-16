"""逐格重绘对照、支撑、腕接合与换层验证。"""

import csv
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from sys import argv

from PIL import Image, ImageChops, ImageDraw
from v26.he.ink import INK

from .acting import pose
from .export import row
from .paint import frame
from .timing import RELEASE, anchors


def table(key):
    with Path(__file__).with_name(key + ".csv").open(encoding="utf8") as a:
        _, *rows = csv.reader(a)
    assert len(rows) == 360
    return rows


def mask(file):
    with Image.open(file) as im:
        return im.getchannel("A")


def check(dest):
    timeline = table("anchors")
    body = table("exposure")
    seen = set()
    digest = sha256()
    adult = dest.parent / "mom"
    joint = []
    skin = {tuple(INK[c]) for c in "XYZUVW"}
    palm = []
    last = None
    for f in range(360):
        p = pose(f)
        name = f"{f:03}.png"
        assert timeline[f] == list(map(str, [f, *anchors(f)])), f
        assert body[f] == list(map(str, row(f, p))), f
        with Image.open(dest / name) as im:
            assert im.size == (960, 540) and im.mode == "RGBA", f
            data = im.tobytes()
            assert data == frame(p).tobytes(), f
            digest.update(data)
            seen.add(sha256(data).digest())
            a = im.getchannel("A")
            if 278 <= f <= 282:
                # 只数袖口外的手部，不让移动中的衣褶混入面积。
                left, top = p.wx, p.wy
                colors = im.crop((left - 15, top - 18, left + 12, top + 2)).getcolors()
                palm.append(sum(n for n, c in colors if c in skin))
        patch = a.crop(a.getbbox())
        assert {v for _, v in patch.getcolors()} == {0, 255}, f
        seed = next(i for i, v in enumerate(patch.get_flattened_data()) if v)
        ImageDraw.floodfill(patch, (seed % patch.width, seed // patch.width), 0)
        assert not patch.getbbox(), f
        assert not (p.near[2] and p.far[2]), f
        for i, foot in enumerate((p.near, p.far)):
            x, y, h, _ = foot
            if not h:
                assert a.crop((x - 7, y, x + 11, y + 1)).getbbox(), (f, foot)
                if last and not last[i][2]:
                    assert last[i][:2] == foot[:2], f
        last = (p.near, p.far)
        if 172 <= f <= 189:
            assert abs(p.near[0] - p.far[0]) <= 39, f
        if 235 <= f <= 266:
            assert abs(p.near[0] - p.far[0]) <= 33, f
        if 205 <= f < 236:
            assert max(p.near[1], p.far[1]) <= 369, f
        if f in (70, 116):
            assert p.yaw == -4 and p.gaze == -2 and p.up >= 4, f
        if 113 <= f <= 149:
            assert not p.blink, f
        if adult.is_dir():
            if f < RELEASE:
                m = mask(adult / name)
                g = mask(adult / "grip" / name)
                both = [ImageChops.multiply(g, l).histogram()[255] for l in (a, m)]
                assert all(both), (f, both)
                joint.append(both)
            elif f in (184, 185, 259, 260):
                assert not ImageChops.multiply(a, mask(adult / name)).getbbox(), f
    assert all(0 < b - a <= 18 for a, b in pairwise(palm)), palm
    print("F278-282 palm pixels", palm)
    print("360 frames, distinct:", len(seen), digest.hexdigest())
    if joint:
        print(
            "joint:",
            len(joint),
            "kid, mom overlap min/max",
            [(min(k), max(k)) for k in zip(*joint)],
        )


if __name__ == "__main__":
    check(Path(argv[1]))
