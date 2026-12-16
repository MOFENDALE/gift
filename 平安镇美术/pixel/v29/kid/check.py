"""逐粒重建三层与转身；接触用与合成相同的狮子原格采样。"""

import csv
from hashlib import sha256
from pathlib import Path
from sys import argv

import numpy as np
from PIL import Image, ImageDraw

from .acting import cheeks, pose
from .draft import draft
from .export import row
from .paint import draw, frame
from .timing import RELEASE, anchors
from .turn import arrange, sheet, turn

HERE = Path(__file__).parent


def connected(a, tag):
    a = a.crop(a.getbbox())
    seed = next(i for i, c in enumerate(a.get_flattened_data()) if c)
    ImageDraw.floodfill(a, (seed % a.width, seed // a.width), 0)
    assert not a.getbbox(), (tag, a.getbbox())


def read(folder, f):
    with Image.open(folder / f"{f:03}.png") as im:
        return im.copy()


def check(work):
    with (HERE / "anchors.csv").open() as fh:
        assert list(csv.reader(fh))[1:] == [
            list(map(str, [f, *anchors(f)])) for f in range(510)
        ]
    with (HERE / "exposure.csv").open() as fh:
        rows = list(csv.reader(fh))[1:]
    assert len(rows) == 510
    with (HERE.parent / "lion/track.csv").open(encoding="utf8") as fh:
        lion = list(csv.DictReader(fh))
    targets = cheeks()
    index = ((np.arange(250) + 0.5) * 192 / 250).astype(int)
    names = ("baseKid", "kid", "kidPalm", "kidTurn")
    seen = {n: set() for n in names}
    hashes = {n: sha256() for n in names}
    overlap = []
    other = []
    held = []
    for length in (240, 510):
        last = None
        for f in range(length):
            if length == 240:
                p = arrange(f)
                layers = {"kidTurn": turn(p)}
                size = (480, 360)
            else:
                p = pose(f, targets)
                layers = dict(zip(names, (draft(p), *draw(p))))
                size = (960, 540)
                assert rows[f] == list(map(str, row(p))), f
            for name, layer in layers.items():
                a = read(work / name, f)
                assert (
                    a.mode == "RGBA"
                    and a.size == size
                    and a.tobytes() == frame(p, layer, size).tobytes()
                ), (name, f)
                hashes[name].update(a.tobytes())
                seen[name].add(sha256(a.tobytes()).digest())
                alpha = layer.getchannel("A")
                assert {v for _, v in alpha.getcolors()} <= {0, 255}, (name, f)
                if name in ("kid", "kidTurn"):
                    connected(alpha, (name, f))
                    body = a.getchannel("A")
            feet = p.near, p.far
            assert not (feet[0][2] and feet[1][2]), f
            for i, (x, y, h, *_) in enumerate(feet):
                if h:
                    continue
                assert body.crop((x - 10, y, x + 12, y + 1)).getbbox(), (length, f, i)
                if last and not last[i][2]:
                    assert last[i][:2] == (x, y), (length, f, i)
            last = feet
            if length == 240:
                continue
            if f < RELEASE and (work / "grip").is_dir():
                wx, wy = anchors(f)[2:]
                box = (wx - 12, wy - 10, wx + 10, wy + 10)
                held.append(
                    np.count_nonzero(
                        np.array(body.crop(box))
                        & np.array(read(work / "grip", f).getchannel("A").crop(box))
                    )
                )
                assert held[-1] > 0, f
            r = lion[f]
            x = int(r["x"]) - 125
            y = int(r["y"]) - 247
            box = (x, y, x + 250, y + 250)
            skin = np.asarray(a.getchannel("A").crop(box))
            mask = np.asarray(body.crop(box))
            assert not np.any(skin & ~mask), f
            original = np.asarray(read(work / "lion", f))[index[:, None], index, 3]
            count = np.count_nonzero(skin & original)
            assert bool(count) == (399 <= f <= 461), (f, count)
            if count:
                overlap.append(count)
                other.append(np.count_nonzero(mask & original) - count)
    assert (
        max(other) <= 10 and overlap[16] > 80 and overlap[31] < 70 and overlap[45] > 80
    )
    for a, b, c in [(407, 415, 421), (437, 443, 449)]:
        xs = [pose(f, targets).wrist[0] for f in (a, b, c)]
        assert xs[0] - xs[1] >= 3 and xs[2] - xs[1] >= 3, xs
    with Image.open(HERE / "turns.png") as a:
        assert a.tobytes() == sheet().tobytes()
        for i in range(8):
            x = i % 4 * 240
            y = i // 4 * 256
            connected(a.getchannel("A").crop((x, y, x + 240, y + 256)), i)
    print(
        "contacts",
        len(overlap),
        min(overlap),
        max(overlap),
        "non-palm max",
        max(other),
        "held",
        len(held),
        min(held, default=None),
    )
    for name in names:
        print(name, len(seen[name]), hashes[name].hexdigest())


if __name__ == "__main__":
    check(Path(argv[1]))
