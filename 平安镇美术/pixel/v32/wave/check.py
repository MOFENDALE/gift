"""从原 RGBA、世界足谱及独立掌区核对两次招呼。"""

import csv
import sys
from hashlib import sha256
from math import dist
from pathlib import Path

from paint import HERE, PAL, draw, expression, off, palm, row, state
from PIL import Image, ImageDraw


def inspect_hand(p, im):
    hand = Image.new("RGBA", im.size)
    palm(hand, ImageDraw.Draw(hand), p)
    left, top, right, bottom = hand.getbbox()
    visible = sum(
        hand.getpixel((x, y))[3] and im.getpixel((x, y)) == hand.getpixel((x, y))
        for x in range(left, right)
        for y in range(top, bottom)
    )
    # 只比较手和头同高的扫描线；手位于画右，不把袖口计为手。
    face = expression(p).getchannel("A")
    ox, oy = off(p["chin"], -64, -70)
    gaps = []
    for y in range(max(top, oy), min(bottom, oy + face.height)):
        h = hand.crop((left, y, right, y + 1)).getbbox()
        a = face.crop((0, y - oy, face.width, y - oy + 1)).getbbox()
        if h and a:
            gaps.append(left + h[0] - ox - a[2])
    wx, wy = p["far"]["wrist"]
    skin = {PAL[k] for k in "XYZUVW"}
    pixels = {
        (x, y)
        for x in range(wx - 3, wx + 4)
        for y in range(wy - 3, wy + 4)
        if im.getpixel((x, y)) in skin
    }
    assert any(
        all((x + i, y + j) in pixels for i in range(3) for j in range(3))
        for x, y in pixels
    ), p["frame"]
    return min(gaps, default=960), visible, len(pixels)


def check(root, variant, reference):
    name = "wave" + variant
    with (HERE / (name + ".csv")).open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 90 and list(rows[0])[:9] == list(reference[0])[:9]
    sha = sha256()
    unique = set()
    hands = []
    for f, entry in enumerate(rows):
        p = state(variant, f)
        arm = p["far"]
        assert entry == {k: str(v) for k, v in row(p).items()}, f
        assert list(entry.values())[1:9] == list(reference[f + 90].values())[1:9], f
        for k, q in [("shoulder", "elbow"), ("elbow", "wrist")]:
            assert 18 <= dist(arm[k], arm[q]) <= 22, (f, k, arm)
        with Image.open(root / name / f"{f:03}.png") as im:
            assert im.size == (960, 540) and im.mode == "RGBA"
            data = im.tobytes()
            sha.update(data)
            unique.add(sha256(data).digest())
            assert data == draw(p).tobytes(), f
            mask = im.getchannel("A")
            box = mask.getbbox()
            assert box[3] == 372 and not any(mask.histogram()[1:255]), f
            crop = mask.crop(box)
            ImageDraw.floodfill(crop, off(p["hip"], -box[0], -box[1]), 0)
            assert not crop.getbbox(), (f, crop.getbbox())
            still = (
                im.crop((416, 272, 454, 330)).tobytes()
                + im.crop((415, 330, 536, 375)).tobytes()
            )
            if f == 0:
                anchor = still
            assert still == anchor, f
            gap, area, wrist = inspect_hand(p, im)
            assert gap >= 5 and area >= 60 and wrist >= 25, (f, gap, area, wrist)
            if variant == "C" and f in (37, 61):
                assert area >= 105, f
            if variant == "C" and 46 <= f <= 51:
                # 拇根旁的缺口至少连续两行，两侧都必须有手，防止又变成握拳。
                x, y = arm["wrist"]
                for dy in (-7, -6):
                    assert [mask.getpixel((x + i, y + dy)) for i in (-6, -4, -3)] == [
                        255,
                        0,
                        255,
                    ], f
            hands.append((gap, area, wrist, f))
    for i, key in enumerate(("掌脸净距", "露掌面积", "腕心肤色")):
        print(name, key, min((a[i], a[-1]) for a in hands), "(值,帧号)")
    print(name, len(unique), "different frames; RGBA SHA256", sha.hexdigest())


if __name__ == "__main__":
    with (HERE.parents[1] / "v31/step/step.csv").open(newline="") as file:
        step = list(csv.DictReader(file))
    for v in "BC":
        check(Path(sys.argv[1]), v, step)
