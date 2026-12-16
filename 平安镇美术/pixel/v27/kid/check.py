"""脱离合景重绘核对，若同级目录有母亲图层则另验两层交接。"""

import csv
from hashlib import sha256
from pathlib import Path
from sys import argv

from PIL import Image, ImageChops, ImageDraw

from .body import stand
from .export import HERE, frame
from .timing import RELEASE, anchors


def sheet(name):
    with (HERE / name).open() as src:
        _, *rows = csv.reader(src)
    assert len(rows) == 480
    return rows


def silhouette(a, index):
    assert set(a.get_flattened_data()) == {0, 255}, index
    mask = a.crop(a.getbbox())

    seed = next(i for i, p in enumerate(mask.get_flattened_data()) if p)
    ImageDraw.floodfill(mask, (seed % mask.width, seed // mask.width), 0)
    assert not mask.getbbox(), index


def verify(folder):
    for size in "ABC":
        with Image.open(HERE / f"{size}.png") as a:
            assert (
                a.mode == "RGBA"
                and a.size == (240, 256)
                and a.getbbox()[1::2] == (86, 240)
            )
            assert a.tobytes() == stand(size).tobytes()
            silhouette(a.getchannel("A"), size)
    unique = set()
    digest = sha256()
    path = sheet("anchors.csv")
    exposure = sheet("exposure.csv")
    before = None
    grip = []
    visible = {}
    for f in range(480):
        name = f"{f:03d}.png"
        x, y, wx, wy = anchors(f)
        assert path[f] == list(map(str, [f, x, y, wx, wy])), f
        expected, row = frame(f)
        assert exposure[f] == list(map(str, row)), f
        with Image.open(folder / name) as saved:
            assert saved.mode == "RGBA" and saved.size == (960, 540)
            data = saved.tobytes()
            assert data == expected.tobytes(), f
            digest.update(data)
            unique.add(sha256(data).digest())
            alpha = saved.getchannel("A")
        silhouette(alpha.crop(alpha.getbbox()), f)
        feet = [row[5:9], row[9:13]]
        assert any(not foot[2] for foot in feet), f
        if 290 <= f <= 300:
            # 右青鞋底 y387，童近鞋先落到裙摆后面，远鞋滞后再跟。
            assert feet[1][1] <= 367 and (feet[0][0] >= 385 or feet[0][1] <= 370), f
        if before:
            assert any(a == b and a[2] == 0 for a, b in zip(feet, before)), f
        before = feet
        for u, v, lift, _ in feet:
            if not lift:
                assert alpha.getpixel((u, v)), (f, u, v)
        mom = folder.parent / "mom"
        if f < RELEASE and (mom / "grip" / name).exists():
            with Image.open(mom / "grip" / name) as g:
                grip.append(
                    ImageChops.multiply(g.getchannel("A"), alpha).histogram()[255]
                )
        if 268 <= f <= 356 and (mom / name).exists():
            with Image.open(mom / name) as m:
                mask = m.getchannel("A")
                visible[f] = ImageChops.subtract(alpha, mask).histogram()[255]
                if f in (269, 270, 353, 354):
                    assert not ImageChops.multiply(mask, alpha).getbbox(), f
    print("480 frames", len(unique), "distinct", digest.hexdigest())
    print(
        "grip samples",
        len(grip),
        "min overlap",
        min(grip, default=None),
        "visible at F306",
        visible.get(306),
    )
    if grip:
        assert min(grip) > 0
    if 306 in visible:
        assert visible[306] < 350


if __name__ == "__main__":
    verify(Path(argv[1]))
