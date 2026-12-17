"""逐张读取完整像素原画，按摄影表停格。禁止从临时合片帧反推姿态。"""

import argparse
import csv
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT, COLS = 240, 256, 10


def check(im, f):
    assert im.mode == "RGBA" and im.size == (WIDTH, HEIGHT), f
    mask = im.getchannel("A")
    assert sum(mask.histogram()[1:-1]) == 0, f
    x, y, r, b = mask.getbbox()
    assert x >= 64 and y >= 76 and r <= 200 and b == 240, f
    assert mask.getpixel((108, 239)) == mask.getpixel((132, 234)) == 255, f
    ImageDraw.floodfill(mask, (108, 239), 0)
    assert not mask.getbbox(), f"F{f:03} 剪影断开"


def board(rows, film):
    page = Image.new("RGB", (2220, 4140), "#151f32")
    d = ImageDraw.Draw(page)
    gold, jade = "#ffdda3", "#8bdfce"

    def text(x, y, line, size, color=gold):
        d.text((x, y), line, font=ImageFont.truetype("msyh.ttc", size), fill=color)

    def take(f, x, y, box, scale):
        tile = film[f].crop(box)
        if scale > 1:
            tile = tile.resize(
                (tile.width * scale, tile.height * scale), Image.Resampling.NEAREST
            )
        d.rectangle((x, y, x + tile.width - 1, y + tile.height - 1), "#29344b")
        page.paste(tile, (x, y), tile)

    text(32, 20, "回灯渡    /    阿禾听狮", 46)
    text(
        32,
        96,
        f"逐帧原画    ·    {len({r['first'] for r in rows})} 张全身画   /   165 格   /   30 fps       1:1 原粒，固定脚线。金色标新画，青色标沿用。",
        26,
        jade,
    )
    for f, row in enumerate(rows):
        x, y = 32 + f % 15 * 144, 164 + f // 15 * 200
        take(f, x, y, (64, 76, 200, 246), 1)
        first = int(row["first"])
        text(
            x + 5,
            y + 170,
            f"{f:03}    " + ("× " + row["hold"] if f == first else f"← {first:03}"),
            17,
            gold if f == first else jade,
        )
    text(32, 2378, "换重与接袖    /    左肩先出，腕走弧，拇指从食指一侧翻出来", 32)
    text(32, 2437, "2:1    听声、前探与收势。腕边深线把手从金滚边中分开。", 23, jade)
    for i, f in enumerate(
        (0, 21, 31, 52, 60, 65, 72, 76, 81, 86, 92, 96, 106, 110, 143, 164)
    ):
        x, y = 32 + i % 8 * 270, 2490 + i // 8 * 364
        take(f, x, y, (68, 78, 200, 244), 2)
        text(x + 4, y + 334, f"{f:03}   {rows[f]['action']}", 18)
    text(
        32,
        3232,
        "4:1    抬掌 076–087    /    回落 125–136    ·    每行十二个连续时格，不抽停格。",
        25,
        jade,
    )
    for j, start in enumerate((76, 125)):
        for i in range(12):
            f = start + i
            x, y = 32 + i * 180, 3294 + 416 * j
            take(f, x, y, (150, 103, 194, 197), 4)
            text(x + 4, y + 379, f"{f:03}   {rows[f]['action']}", 19)
    return page


def build(output):
    with (ROOT / "exposure.csv").open(encoding="utf8") as fp:
        rows = list(csv.DictReader(fp))
    assert len(rows) == 165
    film = []
    drawings = []
    signature = hashlib.sha256()
    while len(film) < len(rows):
        first = len(film)
        row = rows[first]
        count = int(row["hold"])
        assert int(row["cell"]) == len(drawings) and int(row["first"]) == first
        assert 0 < count <= len(rows) - first
        with Image.open(ROOT / f"original/{first:03}.png") as im:
            check(im, first)
            drawings.append(im.copy())
        for f in range(first, first + count):
            assert rows[f] == {**row, "frame": str(f)}, f
            film.append(drawings[-1])
            signature.update(film[-1].tobytes())
    assert len(drawings) == len({im.tobytes() for im in drawings})
    assert len(list((ROOT / "original").glob("*.png"))) == len(drawings)
    assert len({im.crop((0, 224, 240, 240)).tobytes() for im in drawings}) == 1
    atlas = Image.new(
        "RGBA", (COLS * WIDTH, ((len(drawings) + COLS - 1) // COLS) * HEIGHT)
    )
    for i, im in enumerate(drawings):
        atlas.paste(im, (i % COLS * WIDTH, i // COLS * HEIGHT))
    atlas.save(ROOT / "atlas.png")
    with Image.open(ROOT / "atlas.png") as saved:
        for i, im in enumerate(drawings):
            x, y = i % COLS * WIDTH, i // COLS * HEIGHT
            assert saved.crop((x, y, x + WIDTH, y + HEIGHT)).tobytes() == im.tobytes()
    board(rows, film).save(ROOT / "board.png")
    if output:
        output.mkdir(parents=True, exist_ok=True)
        for f, im in enumerate(film):
            path = output / f"{f:03}.png"
            im.save(path)
            with Image.open(path) as saved:
                assert saved.tobytes() == im.tobytes(), f
    print(
        len(drawings),
        "drawings,",
        len(film),
        "frames, SHA256(RGBA)",
        signature.hexdigest(),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output", nargs="?", type=Path, help="可选：项目外的 cels 临时目录"
    )
    args = parser.parse_args()
    if args.output and args.output.resolve().is_relative_to(ROOT.parents[3]):
        parser.error("请在仓库外输出序列")
    build(args.output)
