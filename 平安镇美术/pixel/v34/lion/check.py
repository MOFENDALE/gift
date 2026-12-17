"""全量解码，核对结心、足印和点灯触点；可输出逐格原寸图。"""

import argparse
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PAWS = {"near": 189, "far": 180, "hind": 189, "back": 181}


def verify(folder, sheets):
    with (HERE / "track.csv").open(encoding="utf8") as src:
        rows = list(csv.DictReader(src))
    assert len(rows) == 480
    digest, unique, plant = sha256(), set(), {}
    rects = []
    for f, row in enumerate(rows):
        with Image.open(folder / f"{f:03}.png") as im:
            assert im.mode == "RGBA" and im.size == (192, 192)
            a = np.asarray(im)
            digest.update(a)
            unique.add(sha256(a).digest())
            solid = a[:, :, 3] > 0
            assert set(np.unique(a[:, :, 3])) == {0, 255}
            box = im.getbbox()
            assert min(box[:2]) > 0 and max(box[2:]) < 192, (f, box)
            rects.append(box)
            if sheets:
                if f % 60 == 0:
                    sheet = Image.new("RGB", (1920, 1152), "#233247")
                    draw = ImageDraw.Draw(sheet)
                x, y = f % 10 * 192, f % 60 // 10 * 192
                sheet.paste(im, (x, y), im)
                draw.text((x + 4, y + 4), str(f))
                if f % 60 == 59:
                    sheet.save(sheets / f"{f - 59:03}.png")
        assert int(row["frame"]) == f
        root, rise = int(row["root"]), int(row["rise"])
        if f <= 90:
            assert root == 0
        elif f >= 202:
            assert root == -200
        else:
            assert 0 <= int(rows[f - 1]["root"]) - root <= 3
        for key, y in PAWS.items():
            if row[key] == "":
                assert row[key + "Y"] == "" and int(row[key + "Lift"]) > 0
                plant.pop(key, None)
            else:
                x = int(row[key])
                assert int(row[key + "Lift"]) == 0 and int(row[key + "Y"]) == y
                assert (
                    solid[y, x + 96] and plant.setdefault(key, root + x) == root + x
                ), (f, key)
        assert (not plant) == (260 <= f < 282) == (rise > 0)
        x, y = int(row["knotX"]), int(row["knotY"])
        r, g, b = a[y, x, :3]
        assert r > 240 and g > 192 and b > 110, (f, "knot", x, y, r, g, b)
        assert solid[166, 13] == (402 <= f <= 404), (f, "tap")
        if f < 251 or f >= 287:
            assert ("near" in plant or "far" in plant) and (
                "hind" in plant or "back" in plant
            )
        if f >= 476:
            assert float(row["lid"]) == 0
    assert len(unique) == 480
    print("distinct", len(unique), "RGBA", digest.hexdigest())
    print("bounds (exclusive)", np.min(rects, axis=0)[:2], np.max(rects, axis=0)[2:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--sheets", type=Path)
    args = parser.parse_args()
    if args.sheets:
        assert not args.sheets.resolve().is_relative_to(HERE.parents[3])
        args.sheets.mkdir(exist_ok=True, parents=True)
    verify(args.folder, args.sheets)
