"""Registration sheets made from decoded masters, no pose editing here."""

from pathlib import Path

import cv2 as cv
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
PAPER = "#fff8ed"
INK = "#4c241b"
RED = "#9e2721"


def panel(name, title, subtitle, rows):
    image = Image.new("RGB", (2520, len(rows) * 435 + 240), "#f5e3c5")
    d = ImageDraw.Draw(image)

    def txt(x, y, s, size, color=INK):
        d.text(
            (x, y),
            s,
            font=ImageFont.truetype("simkai.ttf" if size > 44 else "msyh.ttc", size),
            fill=color,
            anchor="lm",
        )

    txt(78, 86, title, 72, RED)
    txt(1300, 92, subtitle, 33)
    d.line((78, 169, 2442, 169), fill="#b56f3f", width=3)
    for i, (label, key, poses) in enumerate(rows):
        y = 211 + i * 435
        txt(78, y + 24, label, 39, RED)
        for j, item in enumerate(poses):
            k, f = item if isinstance(item, tuple) else (key, item)
            path = ROOT / ("lab" if name == "steps" else "hd") / (k + ".mp4")
            cap = cv.VideoCapture(str(path))
            cap.set(cv.CAP_PROP_POS_FRAMES, f)
            ok, bgr = cap.read()
            cap.release()
            assert ok, (path, f)
            rgb = cv.cvtColor(bgr, cv.COLOR_BGR2RGB)
            tile = Image.fromarray(rgb)
            if name == "steps" and i != 4:
                tile = tile.crop((0, 90, tile.width, tile.height))
            tile.thumbnail((574, 324), Image.Resampling.LANCZOS)
            x = 78 + j * 597
            d.rectangle((x, y + 64, x + 574, y + 386), fill=PAPER)
            image.paste(
                tile, (x + (574 - tile.width) // 2, y + 64 + (324 - tile.height) // 2)
            )
            txt(x + 327, y + 27, f"{k}   {f:03d}", 25)
    image.save(ROOT / (name + ".jpg"), quality=95, subsampling=0)


if __name__ == "__main__":
    panel(
        "directions",
        "金绣   ·   回眸与八方",
        "同一镜头比例     从耳、角与肩领辨方向",
        [
            ("正面至左斜后", "turn", [0, 27, 68, ("lantern", 41)]),
            ("背面至右斜前", "away", [119, 55, 0, ("home", 53)]),
            ("听见桥下的水声", "lantern", [7, 22, 60, 86]),
            ("去而复返", "back", [8, 27, 47, 73]),
            ("急停后找人", "halt", [2, 14, 34, 57]),
            ("回到面前", "approach", [0, 35, 73, 101]),
        ],
    )
    panel(
        "steps",
        "金绣   ·   谁在接重",
        "去头观察    足端位置取自原片，不另行对齐",
        [
            ("向右小跑", "run", [5, 9, 12, 16]),
            ("左行换撑", "passby", [12, 24, 38, 53]),
            ("蹬跳与落地", "hop", [14, 26, 32, 37]),
            ("腕先趾后", "probe", [5, 12, 19, 28]),
            ("翻身露腹", "bellyup", [7, 24, 46, 67]),
            ("趴低再伸展", "stretch", [5, 25, 58, 96]),
        ],
    )
