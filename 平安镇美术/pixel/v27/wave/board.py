"""按原格取样排板。读回实烘图的同时核对曝光签名。"""

import csv
import hashlib
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "v26"))
from acting import wave as old

BG = "#191e31"
GOLD = "#f7be75"
PAPER = "#fff0d3"
JADE = "#87d6c3"
DUST = "#bcc0d3"
W, H, M = 2352, 3480, 72
image = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(image)


@lru_cache(None)
def font(size, name):
    return ImageFont.truetype("C:/Windows/Fonts/" + name, size)


def type_at(x, y, label, n, ink=PAPER, face="msyh.ttc", anchor="lm"):
    f = font(n, face)
    box = d.textbbox((x, y), label, font=f, anchor=anchor)
    assert 0 <= box[0] < box[2] < W and 0 <= box[1] < box[3] < H
    d.text((x, y), label, font=f, fill=ink, anchor=anchor)


def head(y, title, note):
    type_at(M, y, title, 39, GOLD, "msyhbd.ttc")
    type_at(W - M, y, note, 27, DUST, anchor="rm")
    d.line((M, y + 41, W - M, y + 41), "#555468", 2)


def panel(a, x, y, box, zoom, width, name, idx, old_row=False):
    w, h = (box[2] - box[0]) * zoom, (box[3] - box[1]) * zoom
    assert w < width and len(name) <= 11
    color = (
        ("#3e3546" if old_row else "#34354d")
        if idx % 2 == 0
        else ("#433a4b" if old_row else "#383952")
    )
    d.rectangle((x, y, x + width - 4, y + h - 1), color)
    cut = a.crop(box).resize((w, h), 0)
    image.paste(cut, (x + (width - w) // 2, y), cut)
    type_at(
        x + width // 2, y + h + 23, name, 23, DUST if old_row else PAPER, anchor="mm"
    )


def make(base):
    for rate in (30, 24):
        with (HERE / f"exposure{rate}.csv").open(encoding="utf8") as fh:
            rows = list(csv.DictReader(fh))
        if rate == 30:
            main = rows
        else:
            small = rows

    def read(f, rate=30):
        row = (main if rate == 30 else small)[f]
        with Image.open(
            base / ("wave" if rate == 30 else "wave24") / f"{f:03}.png"
        ) as a:
            assert hashlib.sha256(a.tobytes()).hexdigest() == row["sha256"]
            return a.copy()

    type_at(
        M, 53, "回灯渡     /     林晚娘     ·     冬青衫     /     动作原画", 28, JADE
    )
    type_at(M, 131, "回身招手", 83, PAPER, "simkai.ttf")
    type_at(
        W - M,
        66,
        "05.00 s     /     480 × 270     /     30 + 24 fps",
        32,
        GOLD,
        "consola.ttf",
        "rm",
    )
    type_at(
        W - M,
        132,
        "先看人，右脚转出，左脚跟上。站稳以后，才抬起左手。",
        34,
        PAPER,
        anchor="rm",
    )
    for j, (title, note, frames, labels) in enumerate(
        [
            (
                "旧稿    2.6    /    双足不动",
                "24 格每秒    ·    取旧版演员层    ·    两排按动作选姿，不是同一秒",
                [0, 19, 26, 35, 49, 95],
                ["侧脸", "转面", "换襟", "举臂", "展掌", "回斜面"],
            ),
            (
                "新稿    2.7    /    让出一步",
                "30 格每秒    ·    侧转正八档头向    ·    裙摆以下看两次落地",
                [0, 25, 46, 75, 86, 149],
                ["侧身", "换脚", "追步", "过平", "展掌", "正身收稳"],
            ),
        ]
    ):
        y = 223 + j * 641
        head(y, title, note)
        for i, (f, label) in enumerate(zip(frames, labels)):
            if j:
                a = read(f)
                box = (162, 6, 344, 261)
            else:
                a = old(f)
                box = (52, -9, 234, 246)
            panel(a, M + i * 368, y + 58, box, 2, 368, f"F{f:03}  {label}", i, not j)
    head(
        1522,
        "01    /    换撑与压膝",
        "固定裁窗  2×    ·    杏色标右脚，青色标左脚    ·    短线只在接地时出现",
    )
    for i, f in enumerate(
        (0, 19, 21, 24, 27, 30, 32, 36, 43, 45, 47, 49, 51, 53, 55, 59)
    ):
        x = M + 276 * (i % 8)
        y = 1580 + 191 * (i // 8)
        r = main[f]
        panel(read(f), x, y, (169, 196, 301, 263), 2, 276, f"F{f:03}", i)
        for side, color in (("near", GOLD), ("far", JADE)):
            if r[side + "_plant"] == "1":
                tx = x + 6 + 2 * (int(r[side + "_footX"]) - 169)
                ty = y + 5 + 2 * (int(r[side + "_footY"]) - 196)
                d.line((tx - 8, ty, tx + 9, ty), color, 3)
    head(
        1980,
        "02    /    眼先于肩",
        "追随颈根  3×    ·    先看眼白，再看远颊、耳珠和领口",
    )
    for i, f in enumerate((8, 13, 16, 19, 22, 25, 28, 33)):
        r = main[f]
        cx = int(r["rootX"]) + int(r["lean"])
        panel(
            read(f),
            M + 276 * i,
            2038,
            (cx - 44, 10, cx + 44, 92),
            3,
            276,
            f"F{f:03}  "
            + ["瞟", "回头", "露远眼", "垂睑", "换鬓", "露耳", "转正前", "正视"][i],
            i,
        )
    head(
        2387,
        "03    /    亮掌与回勾",
        "追随腕心  3×    ·    肘先抬，指尖后到    ·    左手拇指向画左，四指收一次再展开",
    )
    for i, f in enumerate(
        (73, 74, 75, 76, 77, 79, 81, 83, 86, 95, 102, 120, 121, 122, 123, 124)
    ):
        r = main[f]
        x = int(r["far_wristX"])
        y = int(r["far_wristY"])
        panel(
            read(f),
            M + 276 * (i % 8),
            2446 + 280 * (i // 8),
            (x - 30, y - 34, x + 36, y + 39),
            3,
            276,
            f"F{f:03}",
            i,
        )
    head(
        3040,
        "04    /    另一套采时",
        "24 格每秒    ·    独立时间点    ·    末排原粒  1×",
    )
    for i, f in enumerate((0, 12, 19, 26, 35, 44, 52, 61, 69, 76, 84, 119)):
        panel(read(f, 24), M + 184 * i, 3101, (159, 6, 341, 261), 1, 184, f"F{f:03}", i)
    type_at(
        M,
        3440,
        "V2.7    /    WAVE                                 LIN    ·    150  +  120",
        25,
        GOLD,
        "consola.ttf",
    )
    type_at(
        W - M,
        3440,
        "局部取自实烘透明格。地面 y = 254；帧号从 000 计。",
        24,
        DUST,
        anchor="rm",
    )
    image.save(HERE / "board.png")


if __name__ == "__main__":
    make(Path(sys.argv[1]))
