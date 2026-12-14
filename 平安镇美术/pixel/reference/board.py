"""V2.1 底片。只读旧图集；半开矩形，原点左上，绝不从成片反推像素。"""

import json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
actor = here.parents[1] / "actor"
frames = [
    json.loads(f)
    for f in re.findall(r"null|\[\d+,\d+,-?\d+,-?\d+\]", (actor / "motion.js").read_text(encoding="utf8"))
]
assert len(frames) == 360


def old(f):
    page, n, dx, dy = frames[f]
    x, y = n % 10 * 192, n // 10 * 192
    with Image.open(actor / f"lion{page}.png") as im:
        return im.crop((x, y, x + 192, y + 192)).convert("RGBA")


def text(im, x, y, s, n=24, color="#ffe3af"):
    ImageDraw.Draw(im).text((x, y), s, font=ImageFont.truetype("msyh.ttc", n), fill=color)


if __name__ == "__main__":
    im = Image.new("RGB", (1700, 1050), "#18233a")
    text(im, 40, 24, "雪夜归狮   /   旧片原格", 40)
    text(im, 1165, 46, "V2.1     30 帧 / 秒     192 × 192   →   2×")
    for i, (f, s) in enumerate([(217, "探球"), (238, "前掌接地"), (260, "抬头"), (324, "望门")]):
        x = 36 + 410 * i
        a = old(f)
        bounds = a.getbbox()
        a.save(here / f"A{f}.png")
        a = a.resize((384, 384), 0)
        im.paste(a, (x, 144), a)
        text(im, x + 4, 117, f"F{f}    {f / 30:.2f}s     {s}", 27)
        text(
            im,
            x + 4,
            553,
            f"墨迹  {bounds[2] - bounds[0]} × {bounds[3] - bounds[1]}    横移  {frames[f][2]:+d}",
            21,
            "#a1c7ca",
        )
        shot = Image.open(here / f"F{f}.png")
        assert shot.size == (800, 450)
        im.paste(shot.resize((400, 225), Image.Resampling.BOX), (x, 609))
    text(
        im,
        40,
        880,
        "辨认它，先看白眉下的棕眼、蓬起的两腮和短掌。低头时额镜压近鼻梁，接重时肩先沉，尾尖还在上面。",
        26,
    )
    text(
        im,
        40,
        942,
        "上排是透明演员原格整数倍；下排是原画布缩览。原片 F260 还在转头，不能当作标准正脸。",
        23,
        "#a1c7ca",
    )
    im.save(here / "board.png")
