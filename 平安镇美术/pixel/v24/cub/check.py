"""只读核对交付的角色层、足迹和色表；不碰合成图。"""

from hashlib import sha256
import csv
from PIL import Image, ImageDraw
from face import C
from draw import draw
from motion import OUT, HERE, main, door, PARAM


def check(name, frames, size):
    palette = {(*rgb, 255) for rgb in C} | {(0, 0, 0, 0)}
    pixels = sha256()
    distinct = set()
    colors = set()
    csvpath = HERE / ("door.csv" if name == "cubdoor" else "main.csv")
    with csvpath.open() as src:
        rows = list(csv.reader(src))[1:]
    last = {}
    assert len(rows) == (180 if name == "cubdoor" else 312)
    for f in frames:
        pose, root = door(f) if name == "cubdoor" else (main(f), 0)
        assert list(map(float, rows[f])) == [f, root, *[round(pose[p], 2) for p in PARAM], *[v for foot in pose["feet"] for v in foot]]
        with Image.open(OUT / name / f"{f:03}.png") as im:
            assert im.size == (size, size) and im.mode == "RGBA"
            a = im.getchannel("A")
            left, top, right, bottom = a.getbbox()
            assert 0 < left < right < size and 0 < top < bottom == round(size * 476 / 480)
            colors.update(rgb for _, rgb in im.getcolors())
            assert colors <= palette
            data = im.tobytes()
            assert data == draw(size=size, **pose).tobytes(), (name, f)
            pixels.update(data)
            distinct.add(sha256(data).digest())
            planted = {}
            for i, (x, y, lift) in enumerate(pose["feet"]):
                if lift:
                    continue
                planted[i] = x + root, y
                if i in last:
                    assert last[i] == planted[i], (name, f, i, last[i], planted[i])
                if i >= 2:
                    assert a.getpixel((round(x * size / 480), round(y * size / 480) - 1)), (name, f, i)
            assert planted.keys() & {0, 2} and planted.keys() & {1, 3} and planted.keys() & {2, 3}
            last = planted
            ImageDraw.floodfill(a, (round(size * 0.45), round(size * 0.55)), 0)
            assert not a.getbbox(), (name, f, a.histogram()[255], a.getbbox())
    print(name, len(frames), len(distinct), len(colors) - 1, pixels.hexdigest(), flush=True)


if __name__ == "__main__":
    check("cub240", range(96, 120), 240)
    check("cub360", range(96, 120), 360)
    check("cubdoor", range(180), 480)
    check("cub", range(312), 480)
