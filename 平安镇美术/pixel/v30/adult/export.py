"""原片与统一对齐对照；从 v30 目录单独执行。"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageDraw
from v29.mom import paint
from v29.mom.export import row, verify

from . import HERE, PIXEL
from .solve import bridge, old, snap

SIZE = (960, 540)


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        w = csv.DictWriter(out, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def save(folder, f, img, check):
    path = folder / f"{f:03}.png"
    if not check:
        folder.mkdir(exist_ok=True)
        img.save(path, compress_level=2)
    with Image.open(path) as a:
        assert (
            a.mode == "RGBA" and a.size == img.size and a.tobytes() == img.tobytes()
        ), path
        assert not any(a.getchannel("A").histogram()[1:255]), path


def connected(a, p):
    x, y, r, b = a.getbbox()
    alpha = a.crop((x, y, r, b)).getchannel("A")
    ImageDraw.floodfill(alpha, (p.upper[0] - x, p.upper[1] - y), 0)
    assert alpha.getbbox() is None, p.frame


def reference(root, check=False):
    sig = sha256()
    with (PIXEL / "v29/mom/exposure.csv").open() as file:
        data = list(csv.DictReader(file))
    for f in range(510):
        p = old.bridge(f)
        assert data[f] == {k: str(v) for k, v in row(p).items()}, f
        a = paint.actor(p, SIZE)
        sig.update(a.tobytes())
        save(root / "momOld", f, a, check)
    assert (
        sig.hexdigest()
        == "d99702f325dc50348a55da867acab77db19990b683e6c087f9f0b5c6bdd89bba"
    )
    print("momOld", sig.hexdigest(), flush=True)


def corrected(root, check=False):
    from .layers import actor

    sig = sha256()
    grip = sha256()
    data = []
    prior = None
    for f in range(510):
        p = snap(bridge(f))
        orig = old.bridge(f)
        assert [l.foot for l in p.legs] == [l.foot for l in orig.legs]
        assert (p.mood, p.gaze, p.lid, p.grip, p.head_angle, p.pitch) == (
            orig.mood,
            orig.gaze,
            orig.lid,
            orig.grip,
            orig.head_angle,
            orig.pitch,
        )
        a = actor(p, SIZE)
        g = paint.link(p, SIZE)
        verify(p, {"mom": a, "grip": g}, prior)
        prior = p
        connected(a, p)
        save(root / "mom", f, a, check)
        save(root / "grip", f, g, check)
        sig.update(a.tobytes())
        grip.update(g.tobytes())
        data.append(row(p))
    assert (
        grip.hexdigest()
        == "508981f844c727e8f93355043e63f0923c7ce1b6f7cb40d83f3eab9aceac095a"
    )
    table = HERE / "exposure.csv"
    if not check:
        write_table(table, data)
    with table.open() as file:
        assert list(csv.DictReader(file)) == [
            {k: str(v) for k, v in d.items()} for d in data
        ]
    print("mom", sig.hexdigest(), "grip", grip.hexdigest(), flush=True)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(parents=True, exist_ok=True)
    what = sys.argv[2] if len(sys.argv) > 2 else "both"
    assert what in ("old", "new", "both", "check")
    if what != "new":
        reference(root, what == "check")
    if what != "old":
        corrected(root, what == "check")
