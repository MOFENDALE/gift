"""复核成狮与可选的 B、C 实绘层；检查板只放工作根。"""

import argparse
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
INDEX = ((np.arange(250) + 0.5) * 192 / 250).astype(int)
PAWS = ("near", "far", "hind", "back")


def verify(work, key, touch, sheets):
    with (HERE / f"{key}.csv").open(encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 180
    digest, unique, planted = sha256(), set(), {}
    counts = {"B": [], "C": []} if touch and key == "nuzzle" else {}
    for f, row in enumerate(rows):
        file = f"{f:03}.png"
        x, y = int(row["x"]), int(row["y"])
        assert int(row["frame"]) == f and y == 372
        with Image.open(work / key / file) as im:
            assert im.mode == "RGBA" and im.size == (192, 192)
            a = np.asarray(im)
            assert set(np.unique(a[:, :, 3])) == {0, 255}
            left, top, right, bottom = im.getbbox()
            assert min(left, top) > 0 and max(right, bottom) < 192
            digest.update(a)
            unique.add(sha256(a).digest())
            if sheets:
                if f % 60 == 0:
                    sheet = Image.new("RGB", (1920, 1152), "#253046")
                    draw = ImageDraw.Draw(sheet)
                u, v = f % 10 * 192, f % 60 // 10 * 192
                sheet.paste(im, (u, v), im)
                draw.text((u + 4, v + 4), str(f), fill="#cee0dc")
                if f % 60 == 59:
                    sheet.save(work / "lionRef" / f"{key}-{f - 59:03}.png")
        solid = a[INDEX[:, None], INDEX, 3] > 0
        x0, y0 = x - 125, y - 247
        for k in PAWS:
            px, py, lift = (int(row[k + suffix]) for suffix in ("X", "Y", "Lift"))
            if lift:
                assert key != "watch" and lift > 0
                planted.pop(k, None)
            else:
                assert planted.setdefault(k, (px, py)) == (px, py), (key, f, k)
                assert solid[py - 1 - y0, px - x0], (key, f, k)
        assert "near" in planted or "hind" in planted
        if key == "watch":
            assert x == 665 and np.flatnonzero(solid.any(axis=0))[-1] + x0 < 790
            if f >= 120:
                lid = float(row["lid"])
                assert (lid > 0) == (143 <= f <= 149) and (lid == 6) == (f == 146)
            continue
        cx, cy = int(row["cheekX"]), int(row["cheekY"])
        assert np.flatnonzero(solid[cy - y0])[0] + x0 == cx
        if 90 <= f <= 146:
            assert 463 <= cx <= 468 and 288 <= cy <= 290 and "near" in planted
            if f in (90, 146):
                assert (cx, cy) == (468, 288)
        box = (x0, y0, x0 + 250, y0 + 250)
        for route, hits in counts.items():
            with (
                Image.open(work / f"touch{route}" / file) as actor,
                Image.open(work / f"palm{route}" / file) as palm,
            ):
                hit = solid & (np.asarray(actor.crop(box))[:, :, 3] > 0)
                skin = np.asarray(palm.crop(box))[:, :, 3] > 0
                assert not np.any(hit & ~skin), ("非手掌相交", route, f)
                assert np.any(hit) == (90 <= f <= 146), ("接触时段", route, f)
                hits.append(int(hit.sum()))
    print(key, len(unique), digest.hexdigest())
    for route, hits in counts.items():
        print(
            route,
            min(hits[90:147]),
            max(hits),
            [hits[i] for i in (89, 90, 102, 120, 134, 146, 147)],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--touch", action="store_true")
    parser.add_argument("--sheets", action="store_true")
    args = parser.parse_args()
    if args.sheets:
        assert not args.work.resolve().is_relative_to(HERE.parents[3])
        (args.work / "lionRef").mkdir(exist_ok=True)
    for key in ("nuzzle", "watch"):
        verify(args.work, key, args.touch, args.sheets)
