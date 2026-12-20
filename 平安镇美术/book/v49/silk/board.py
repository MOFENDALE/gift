"""Build a same-camera wardrobe proof from the delivered films and silk."""

import sys
from pathlib import Path

import cv2 as cv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
OLD = HERE.parent / "v48"
RED = "#922c20"
INK = "#4c2720"
GOLD = "#bd8740"
PAPER = "#fff9ef"


def decode(clip, frame):
    cap = cv.VideoCapture(str(clip))
    try:
        assert cap.set(cv.CAP_PROP_POS_FRAMES, frame)
        ok, bgr = cap.read()
        assert ok and cap.get(cv.CAP_PROP_POS_FRAMES) == frame + 1
        return Image.fromarray(bgr[..., ::-1])
    finally:
        cap.release()


def board(folder):
    page = Image.new("RGB", (2520, 2480), PAPER)
    d = ImageDraw.Draw(page)

    def label(x, y, txt, size=36, color=INK, anchor="lm", font="msyh.ttc"):
        face = ImageFont.truetype("C:/Windows/Fonts/" + font, size)
        assert d.textbbox((x, y), txt, font=face, anchor=anchor)[2] < page.width
        d.text((x, y), txt, font=face, fill=color, anchor=anchor)

    def line(y):
        d.line((80, y, 2440, y), GOLD, 2)

    label(72, 100, "金绣 · 云纹腹绸", 94, RED, font="simkai.ttf")
    label(2435, 103, "平安镇　 /　 V4.9", 41, RED, "rm", "msyhbd.ttc")
    label(
        84,
        198,
        "双卷从胸前斜向腹侧，金线随绸面转暗。抬头时看上襟如何接住肩背，下摆如何贴着肚皮。",
        38,
    )
    line(264)
    xs = [460, 1260, 2060]
    for x, title, clip in zip(
        xs,
        ["旧稿　V4.8 C", "新稿　V4.9", "卸衣　V4.9"],
        [OLD / "rest-C.mp4", folder / "rest.mp4", folder / "free.mp4"],
    ):
        label(x, 332, title, 44, RED, "mm", "msyhbd.ttc")
        for f, y, box, h in [
            (52, 390, (219, 217, 1059, 847), 570),
            (119, 1084, (413, 605, 663, 775), 510),
        ]:
            pic = (
                decode(clip, f)
                .crop(box)
                .resize((760 if f == 52 else 750, h), Image.Resampling.LANCZOS)
            )
            page.paste(pic, (x - pic.width // 2, y))
    label(86, 1016, "↑　F052　趴卧", 38, RED)
    label(2434, 1016, "F119　抬头后的肩腹局部　↓　3×", 34, RED, "rm")
    line(1648)
    for x, title, path in zip(
        xs[:2],
        ["旧稿 · 莲瓣尖襟", "新稿 · 双卷弧摆"],
        [OLD / "stitch/C.png", HERE / "silk/silk.png"],
    ):
        label(x, 1721, title, 42, RED, "mm", "msyhbd.ttc")
        with Image.open(path) as cloth:
            page.paste(cloth, (x - 320, 1790), cloth)
    label(860, 2400, "平展原尺寸　 /　 左尾右胸　 /　 640 × 560", 34, INK, "mm")
    label(xs[2], 1721, "接缝与落褶", 42, RED, "mm", "msyhbd.ttc")
    pic = decode(folder / "rest.mp4", 119).crop((406, 597, 651, 777))
    page.paste(pic.resize((735, 540), Image.Resampling.LANCZOS), (1693, 1788))
    for x, y, n in [(1904, 1918, 1), (2350, 2028, 2), (2062, 2276, 3)]:
        d.ellipse((x - 25, y - 25, x + 25, y + 25), fill=PAPER, outline=RED, width=3)
        label(x, y - 1, str(n), 29, RED, "mm", "msyhbd.ttc")
    label(2060, 2400, "① 叠入背披　 ② 让开前肘　 ③ 弧边收底", 33, INK, "mm")
    return page


if __name__ == "__main__":
    root = Path(sys.argv[1])
    board(root).save(root / "silk.jpg", quality=96, subsampling=0)
