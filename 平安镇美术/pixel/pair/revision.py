"""Read both bakes without changing either. The normal bake needs no old frames."""

from PIL import Image, ImageDraw
import json
from board import HERE, panel, label, show, GOLD, SLATE


def revision():
    im = panel(2200, "娘，快看   /   两只手的距离", "V2.3    →    V2.3.1      ·      同帧、同窗、最近邻")
    # 使用画册的无损演员层，异机不必恢复两个版本的临时 PNG。
    film = HERE.parent / "film"

    def load(path):
        return json.loads(path.read_text("utf8").strip().split("=", 1)[1].rstrip(";"))

    versions = [
        (load(film / "v23/map.js")["pair"][1], Image.open(film / "v23/pair-actor.webp"), "原稿", SLATE),
        (load(film / "pair.js")["layers"][1], Image.open(film / "pair-actor.webp"), "改稿", GOLD),
    ]

    def actor(ids, atlas, f):
        x, y = ids[f] % 10 * 480, ids[f] // 10 * 270
        return atlas.crop((x, y, x + 480, y + 270))

    for i, f in enumerate((61, 106)):
        for j, (ids, atlas, name, color) in enumerate(versions):
            x = 58 + 520 * (2 * i + j)
            label(im, x, 182, f"F{f:03}    {name}", 30, color)
            with actor(ids, atlas, f) as pic:
                show(im, pic.crop((100, 64, 335, 235)), x, 225, 2)
    ImageDraw.Draw(im).rectangle((0, 606, 2160, 1400), "#19293d")
    for y, title, frames, step, k in [
        (664, "牵手   /   压住、回扣、袖口让出下颔", (48, 55, 61, 74, 87), 408, 6),
        (1458, "指向   /   先送肘、再展指，指端放松仍朝右上", (93, 94, 96, 98, 100, 102, 106, 115), 255, 5),
    ]:
        label(im, 72, y, title, 33, GOLD)
        label(im, 2088, y, f"上排原稿   /   下排改稿     ·     {k} 倍", 27, SLATE, "rm")
        for i, f in enumerate(frames):
            x = 68 + i * step
            label(im, x + step // 2, y + 67, f"F{f:03}", 26, SLATE, "mm")
            left = 253 if f <= 96 else 257 if f == 98 else 266
            box = (175, 154, 241, 203) if f < 90 else (left, 152, left + 49, 211)
            for j, (ids, atlas, _, _) in enumerate(versions):
                with actor(ids, atlas, f) as pic:
                    show(im, pic.crop(box), x, y + 103 + j * 316, k)
    im.save(HERE / "revision.png")


if __name__ == "__main__":
    revision()
