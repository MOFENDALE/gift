import sys
from pathlib import Path

from PIL import Image, ImageDraw

from lin import stand

root = Path(__file__).resolve().parent
sys.path.insert(1, str(root.parent))
from reference.board import text


def paper(w, h, title, sub):
    a = Image.new("RGB", (w, h), "#1c2435")
    text(a, 42, 28, title, 34)
    text(a, 42, 86, sub, 21, "#c4c5d0")
    return a


def put(a, im, x, y, k=1):
    im = im.resize((im.width * k, im.height * k), 0)
    a.paste(im, (x - im.width // 2, y), im)


def ratios():
    a = paper(
        1200,
        950,
        "林晚娘   /   同衣，同高，同一束光",
        "三十二岁   ·   冬青夹袄，绣梅压襟。先看全身与重心，再看肩、手和脸。原格高 240，展示 3×。",
    )
    for i, style in enumerate("CBA"):
        x = 200 + i * 400
        ImageDraw.Draw(a).rectangle((x - 182, 140, x + 182, 870), "#595368")
        im = stand(style)
        assert im.getbbox()[1::2] == (0, 240), im.getbbox()
        im.save(root / "lin" / f"{style}.png")
        put(a, im, x, 146, 3)
        text(a, x - 16, 888, f"0{i + 1}", 26)
    a.save(root / "ratios.png")


def linboard():
    from lin.pose import poses

    a = paper(
        1920,
        1740,
        "林晚娘   /   青枝报春",
        "原稿 240 × 256　·　脚线固定，弯腰不补高。按 3× 查看腕根、翻袖和前后襟。",
    )
    shots = poses()
    for i, (k, p) in enumerate(shots.items()):
        assert p.getbbox()[3] == 240
        p.save(root / "lin" / f"{k}.png")
        left, _, right, _ = p.getbbox()
        center = 240 + i % 4 * 480
        x = center + (240 - left - right) * 3 // 2
        assert x + 3 * (right - 120) < center + 240, k
        y = 143 + i // 4 * 798
        put(a, p, x, y, 3)
        text(
            a,
            center - 62,
            y + 733,
            ["自然站立", "右斜", "侧身", "背向", "低看阿禾", "转身招呼", "递手", "俯身迎狮"][i],
            27,
        )
    a.save(root / "lin/board.png")
    a = paper(
        1536,
        1312,
        "肩颈与腰膝    /    从落脚看起",
        "左为受力读图，不是骨架驱动图。右取自同一套原格：毛领、盘扣、夹棉、梅枝、裙褶和布鞋。",
    )
    put(a, shots["three"], 265, 186, 4)
    d = ImageDraw.Draw(a)

    def point(x, y):
        return (265 + x * 4, 186 + y * 4)

    for pts in [
        [(0, 13), (2, 46), (0, 60), (3, 81), (0, 107), (-2, 130)],
        [(-20, 61), (19, 62), (30, 96), (32, 132)],
        [(-20, 61), (-24, 96), (-25, 136)],
        [(-14, 226), (-12, 179), (-10, 129), (9, 130), (12, 180), (12, 223)],
    ]:
        d.line([point(x, y) for x, y in pts], fill="#ffbd81", width=3)
    for x, y, k in [
        (0, 13, "颅顶"),
        (2, 46, "颏"),
        (19, 62, "肩"),
        (30, 96, "肘"),
        (32, 132, "腕"),
        (12, 180, "膝"),
        (12, 223, "踝"),
    ]:
        xx, yy = point(x, y)
        d.line((xx, yy, 488, yy), "#efae74", 2)
        d.ellipse((xx - 6, yy - 6, xx + 6, yy + 6), "#fcdb95")
        text(a, 498, yy - 15, f"{k}   {y}", 23)
    for i, (k, x, y, title) in enumerate(
        [
            ("three", 87, 34, "领与扣"),
            ("wave", 135, 18, "转腕"),
            ("offer", 132, 78, "袖口压腕"),
            ("down", 78, 97, "重叠与厚度"),
            ("three", 79, 146, "折枝"),
            ("front", 76, 175, "裥与鞋"),
        ]
    ):
        xx = 837 + i % 2 * 448
        yy = 154 + i // 2 * 376
        put(a, shots[k].crop((x, y, x + 84, y + 65)), xx, yy, 5)
        text(a, xx - 60, yy + 327, title, 22)
    a.save(root / "craft.png")
    a = paper(
        1536,
        1210,
        "原格试验    /    同高看，再放大",
        "脸、手按三档分画；袄裙来自同一底稿套格。上方等高 480，下面同样放大 4× 截取。",
    )
    for i, h in enumerate([160, 240, 320]):
        p = stand(height=h)
        assert p.getbbox()[1::2] == (0, h)
        if h != 240:
            p.save(root / "lin" / f"{h}.png")
        x = 256 + i * 512
        put(a, p.crop((0, 0, 240, h)).resize((round(240 * 480 / h), 480), 0), x, 148)
        text(a, x - 63, 644, f"{h} px", 28)
        put(a, p.crop((61, 0, 179, 71)), x, 700, 4)
        y = round(136 * h / 240)
        put(a, p.crop((61, y - 7, 179, y + 34)), x, 1034, 4)
    a.save(root / "density.png")


if __name__ == "__main__":
    ratios()
    linboard()
