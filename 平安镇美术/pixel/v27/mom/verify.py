"""核实三稿、曝光、原幅解码和实握。用法见 README。"""

import csv
import hashlib
import sys
from pathlib import Path

from kid.timing import RELEASE
from PIL import Image, ImageChops, ImageDraw

from . import stand
from .action import FIELDS, frame

HERE = Path(__file__).resolve().parent


def connected(a, xy):
    alpha = a.getchannel("A")
    assert alpha.getpixel(xy) == 255
    ImageDraw.floodfill(alpha, xy, 0)
    return alpha.getbbox() is None


def verify(work):
    for style in "ABC":
        with Image.open(HERE / (style + ".png")) as im:
            assert im.size == (240, 256) and im.getbbox()[1::2] == (0, 240)
            assert im.tobytes() == stand(style).tobytes()
            assert (
                im.getchannel("A").getcolors()
                and len(im.getchannel("A").getcolors()) == 2
            )
    with (HERE / "exposure.csv").open() as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        assert len(rows) == 480 and reader.fieldnames == FIELDS
    hashes = [hashlib.sha256(), hashlib.sha256()]
    cels = [set(), set()]
    prev = set()
    moves = []
    for f, r in enumerate(rows):
        body, grip, row = frame(f)
        assert [str(item) for item in row] == list(r.values())
        spot = set()
        x, y = int(r["x"]), int(r["y"])
        for side in ("near", "far"):
            px, py, lift = [int(r[side + k]) for k in ("X", "Y", "Lift")]
            if not lift:
                assert body.getpixel((px, py))[3] == 255, (f, side)
                spot.add((side, px, py))
            if f:
                moves.append(abs(px - int(rows[f - 1][side + "X"])))
        assert spot and (not f or prev & spot), f
        prev = spot

        for i, layer in enumerate((body, grip)):
            path = work / "mom"
            if i:
                path = path / "grip"
            with Image.open(path / f"{f:03}.png") as im:
                assert im.mode == "RGBA" and im.size == (960, 540)
                assert im.tobytes() == layer.tobytes(), (f, i)
                data = im.tobytes()
                hashes[i].update(data)
                cels[i].add(hashlib.md5(data).digest())
                assert {k for n, k in im.getchannel("A").getcolors()} <= {0, 255}
        assert connected(
            body.crop(body.getbbox()),
            (x - body.getbbox()[0], y - 140 - body.getbbox()[1]),
        ), f
        assert bool(grip.getbbox()) == (f < RELEASE)
        if f < RELEASE:
            assert [
                int(r["childX"]) - int(r["wristX"]),
                int(r["childY"]) - int(r["wristY"]),
            ] == [18, 16]
            with Image.open(work / "kid" / f"{f:03}.png") as kid:
                # 桥镜从后往前的真实盖法；握在两只袖下，不能隔空。
                combined = grip.copy()
                for layer in [body, kid]:
                    combined.alpha_composite(layer)
                a, b, c, d = combined.getbbox()
                assert connected(combined.crop((a, b, c, d)), (x - a, y - 140 - b)), f
        elif 350 <= f <= 355:
            with Image.open(work / "kid" / f"{f:03}.png") as kid:
                assert not ImageChops.multiply(
                    kid.getchannel("A"), body.getchannel("A")
                ).getbbox(), f
    print("max stride per frame:", max(moves))
    for bank, digest in zip(cels, hashes):
        print("unique:", len(bank), digest.hexdigest())


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
