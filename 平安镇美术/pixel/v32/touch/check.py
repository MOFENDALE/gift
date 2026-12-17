"""回读四层，对照重绘、掌缘与下盘；--lion 时同一头狮验两次。"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageDraw

from .export import HERE, frames

sys.path.insert(0, str(HERE.parents[1]))
from v31.invite.check import check_touch

sys.path.pop(0)


def table(path):
    with path.open(encoding="utf8") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 180, path
    return rows


def check(root, take, lion):
    key = "touch" + take
    rows = table(HERE / (key + ".csv"))
    prev = None
    digest = {key: sha256(), "palm" + take: sha256()}
    distinct = set()
    for r, a, m in frames(take):
        f = r["frame"]
        assert rows[f] == {k: str(v) for k, v in r.items()}, (key, f)
        for name, im in zip(digest, (a, m)):
            with Image.open(root / name / f"{f:03}.png") as png:
                raw = png.tobytes()
                assert (
                    png.size == (960, 540)
                    and png.mode == "RGBA"
                    and raw == im.tobytes()
                ), (name, f)
                assert not sum(png.getchannel("A").histogram()[1:255]), (name, f)
                digest[name].update(raw)
                if name == key:
                    distinct.add(sha256(raw).digest())
        box = a.getbbox()
        left, top, _, bottom = box
        assert bottom == 373 and (f or bottom - top == 154), (key, f, box)
        mask = a.crop(box).getchannel("A")
        ImageDraw.floodfill(mask, (r["chestX"] - left, r["chestY"] - top), 127)
        assert mask.getextrema()[1] == 127, (key, "split", f)
        box = m.getbbox()
        palm = m.crop(box)
        assert (
            Image.composite(a.crop(box), palm, palm.getchannel("A")).tobytes()
            == palm.tobytes()
        ), (key, "palm", f)
        legs = a.crop((360, 337, 450, 373)).tobytes()
        if not f:
            standing = legs
        assert standing == legs and not r["nearLift"] and not r["farLift"], (
            key,
            "step",
            f,
        )
        for foot in ("near", "far"):
            assert a.getpixel((r[foot + "X"] + 11, r[foot + "Y"]))[3], (key, foot, f)
        if prev:
            for segment in ("upper", "lower", "otherUpper", "otherLower"):
                assert abs(r[segment] - prev[segment]) < 1.4, (key, segment, f)
        if lion:
            check_touch(root, a, m, r, lion[f])
        prev = r
    print(key, len(distinct), "distinct")
    for name, d in digest.items():
        print(name, d.hexdigest())


if __name__ == "__main__":
    lion = table(HERE.parent / "lion/nuzzle.csv") if "--lion" in sys.argv else None
    for take in "BC":
        check(Path(sys.argv[1]), take, lion)
