"""Place unfiltered, unscaled crops from the two landscape negatives side by side."""

from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SHOTS = [(305, 576, 221, "回头"), (301, 589, 222, "循声"), (185, 498, 160, "低眼"), (238, 292, 209, "落掌")]
W, H = 640, 595


def compare(track):
    page = Image.new("RGB", (2 * W + 66, 122 + len(SHOTS) * (H + 51)), "#191922")
    pen = ImageDraw.Draw(page)
    title = ImageFont.truetype("msyhbd.ttc", 29)
    text = ImageFont.truetype("msyh.ttc", 19)
    pen.text((25, 19), "雪夜归狮  /  转头认人", "#ffe6be", title)
    pen.text((1320, 29), "V2     ·     1920 × 1080     /     1 : 1 局部", "#bdb9bb", text, anchor="ra")
    for x, label in [(24, "原横镜"), (W + 42, "狮头二修")]:
        pen.text((x, 73), label, "#fff5ea", text)
        pen.line((x, 108, x + W - 1, 108), "#9b6643", 2)
    for i, (f, left, top, description) in enumerate(SHOTS):
        y = 115 + i * (H + 51)
        pen.text((24, y), f"成片 F{f + 96}     /     骨架 F{f}     ·     {description}", "#fbc47f", text)
        for folder, x in [(track, 24), (HERE, W + 42)]:
            with Image.open(folder / f"{f:03}.png") as image:
                assert image.size == (1920, 1080) and image.mode == "RGB"
                page.paste(image.crop((left, top, left + W, top + H)), (x, y + 34))
    page.save(HERE / "compare.png")


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
