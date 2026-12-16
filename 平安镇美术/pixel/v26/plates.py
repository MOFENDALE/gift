import sys
from pathlib import Path

from lin import stand
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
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


if __name__ == "__main__":
    ratios()
