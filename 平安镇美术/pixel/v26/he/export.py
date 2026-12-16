"""在 v26 运行 python -B -m he.export 输出目录；母女合握不烘入本层。"""

import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from . import anchors, child
from .legs import feet


def export(out):
    out.mkdir(parents=True, exist_ok=True)
    with Path(__file__).with_name("anchors.csv").open() as file:
        keys = list(csv.reader(file))[1:]
    assert len(keys) == 120
    prior = None
    for f in range(120):
        x, y, wx, wy = anchors(f)
        assert tuple(map(int, keys[f])) == (f, x, y, wx, wy)
        local = child(f)
        im = Image.new("RGBA", (960, 540))
        im.paste(local, (x - 120, y - 240))
        sole = {(sx, sy) for sx, sy, _ in feet(f) if sy in (388, 391)}
        assert not f or prior & sole, f
        for sx, sy in sole:
            assert im.crop((sx - 3, sy, sx + 8, sy + 1)).getbbox(), (f, sx, sy)
        prior = sole
        alpha = local.getchannel("A")
        assert set(alpha.tobytes()) == {0, 255}
        assert im.crop((wx - 1, wy - 2, wx + 4, wy + 3)).getbbox(), f
        ImageDraw.floodfill(alpha, (120, 160), 0)
        assert not alpha.getbbox(), (f, alpha.getbbox())
        path = out / f"{f:03}.png"
        im.save(path)
        with Image.open(path) as decoded:
            assert im.mode == decoded.mode and im.size == decoded.size
            assert im.tobytes() == decoded.tobytes()


if __name__ == "__main__":
    export(Path(sys.argv[1]))
