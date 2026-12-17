"""重新绘制并与三条序列、鞋底与可见触点逐格比对。传 --lion 另验同期狮子。"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from .export import FILE, NAMES, frames
from .ink import PAL


def check_hem(im, row):
    f = row["frame"]
    skin = {PAL[k] for k in "XYZUVW"}
    if 153 <= f <= 159:
        assert not any(
            c in skin for _, c in im.crop((368, 321, 433, 339)).getcolors()
        ), f
    if not 55 <= f <= 148:
        return
    x, y = row["palmX"], row["palmY"]
    pix = im.load()
    fingers = [
        (i, j)
        for j in range(y, y + 17)
        for i in range(x - 12, x + 7)
        if pix[i, j] in skin
    ]
    edge = [
        (i, j)
        for j in range(y - 10, y + 18)
        for i in range(x + 7, x + 48)
        if pix[i, j] == PAL["L"]
    ]
    assert min(i for i, j in edge) - max(i for i, j in fingers) > 4, f
    assert max(j for i, j in fingers) > max(j for i, j in edge) + 2, f


def check_pose(a, m, r, prev):
    f = r["frame"]
    x, y, right, bottom = a.getbbox()
    if f == 0:
        assert bottom - y == 154
    assert bottom == max(r["nearY"] - r["nearLift"], r["farY"] - r["farLift"]) + 1, f
    mask = a.getchannel("A").crop((x, y, right, bottom))
    ImageDraw.floodfill(mask, (r["chestX"] - x, r["chestY"] - y), 127)
    assert mask.getextrema()[1] == 127, ("split", f)
    box = m.getbbox()
    v = m.crop(box)
    assert (
        Image.composite(a.crop(box), v, v.getchannel("A")).tobytes() == v.tobytes()
    ), f
    for foot in ("near", "far"):
        off = -5 if foot == "far" and r["farPitch"] < 0 else 11
        lift = foot + "Lift"
        axis = foot + "X"
        assert a.getpixel((r[axis] + off, r[foot + "Y"] - r[lift]))[3], (f, foot)
        if prev and not r[lift] and not prev[lift]:
            assert r[axis] == prev[axis], (f, foot)
    for name in ("upper", "lower"):
        if prev:
            assert abs(r[name] - prev[name]) < 1.4, (f, name)
        if 90 <= f <= 146:
            assert 24 <= r[name] <= 27, (f, name)
    check_hem(a, r)


def check_touch(root, a, m, r, lion):
    f = r["frame"]
    x, y = int(lion["x"]) - 125, int(lion["y"]) - 247
    assert int(lion["frame"]) == f
    mask = (
        Image.open(root / "nuzzle" / f"{f:03}.png")
        .getchannel("A")
        .resize((250, 250), Image.Resampling.NEAREST)
    )

    def overlap(im):
        return ImageChops.multiply(
            mask, im.crop((x, y, x + 250, y + 250)).getchannel("A")
        )

    hit = overlap(a)
    assert bool(hit.getbbox()) == (90 <= f <= 146), ("contact", f)
    assert hit.tobytes() == overlap(m).tobytes(), ("sleeve", f)
    if hit.getbbox():
        _, top, _, end = hit.getbbox()
        assert y + top <= int(lion["cheekBottom"]) and y + end > int(
            lion["cheekTop"]
        ), f
        if f in (90, 102, 120, 134, 146):
            print(f, "overlap", sum(hit.histogram()[1:]), "tipX", r["tipX"])


def check(root, with_lion):
    with FILE.open(encoding="utf8") as file:
        table = list(csv.DictReader(file))
    assert len(table) == 180
    if with_lion:
        with (FILE.parents[1] / "lion/nuzzle.csv").open(encoding="utf8") as file:
            lion = list(csv.DictReader(file))
    prev = None
    digest = {key: sha256() for key in NAMES}
    different = set()
    for r, seq in frames():
        f = r["frame"]
        assert {k: str(v) for k, v in r.items()} == table[f], f
        for key, image in zip(NAMES, seq):
            with Image.open(root / key / f"{f:03}.png") as p:
                raw = p.tobytes()
                assert (
                    p.mode == "RGBA" and p.size == (960, 540) and raw == image.tobytes()
                ), (f, key)
                assert not sum(p.getchannel("A").histogram()[1:255]), (f, key)
                digest[key].update(raw)
                if key == "invite":
                    different.add(sha256(raw).digest())
        a, _, m = seq
        check_pose(a, m, r, prev)
        if with_lion:
            check_touch(root, a, m, r, lion[f])
        prev = r
    print(len(different), "distinct")
    for key in NAMES:
        print(key, digest[key].hexdigest())


if __name__ == "__main__":
    check(Path(sys.argv[1]), "--lion" in sys.argv)
