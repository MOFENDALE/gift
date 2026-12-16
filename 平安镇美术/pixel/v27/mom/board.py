"""对照板由原格取样；字体只绘字，不重采样角色。"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import render, stand
from .action import frame

HERE = Path(__file__).resolve().parent
PAPER = "#232738"
LINE = "#536076"
SEA = "#84dcc9"
IVORY = "#fff0cc"
GOLD = "#ffba77"
FAINT = "#c7cddd"


def text(im, x, y, msg, size=32, color=IVORY, anchor="lm"):
    font = ImageFont.truetype("msyhbd.ttc" if size >= 40 else "msyh.ttc", size)
    ImageDraw.Draw(im).text((x, y), msg, font=font, fill=color, anchor=anchor)


def base(h, title, subtitle):
    im = Image.new("RGB", (2200, h), PAPER)
    text(im, 70, 74, title, 58)
    text(im, 2130, 72, "平安镇     /     V2.7     ·     冬青袄", 32, GOLD, "rm")
    text(im, 72, 154, subtitle, 32, FAINT)
    return im


def title(im, y, key, name, unit):
    ImageDraw.Draw(im).line((72, y, 2128, y), LINE, 2)
    text(im, 72, y + 56, key, 34, GOLD)
    text(im, 162, y + 56, name, 40, SEA)
    text(im, 2128, y + 56, unit, 28, FAINT, "rm")


def put(im, source, x, y, scale, caption):
    a = source.resize((source.width * scale, source.height * scale), 0)
    im.paste(a, (x - a.width // 2, y), a)
    text(im, x, y + a.height + 36, caption, 29, IVORY, "mm")


def model():
    im = base(
        2810,
        "林晚娘   /   簪花与冬衣",
        "同姿同高 240 格，髻另计。肩宽、领高、颏线、手掌、腰节与裙长随头身调整。",
    )
    title(
        im,
        223,
        "01",
        "三案并排     ·     选 B 入戏",
        "站姿原格 × 3     /     鞋底下缘对齐",
    )
    for j, (s, caption) in enumerate(
        zip(
            "ABC",
            [
                "5.5 头身    髻 14  /  颅 41",
                "5 头身    髻 15  /  颅 45",
                "4.5 头身    髻 15  /  颅 50",
            ],
        )
    ):
        x = 430 + j * 670
        put(im, stand(s).crop((58, 0, 182, 240)), x, 352, 3, f"{s}     {caption}")
        ImageDraw.Draw(im).line((x - 204, 1073, x + 204, 1073), LINE, 2)
    title(
        im,
        1192,
        "02",
        "转面      /      簪根、眼角、耳珠与衣领",
        "B 稿取窗 × 5     /     侧后与背向为造型试稿",
    )
    angles = [
        "front",
        "bias",
        "half",
        "oblique",
        "three",
        "between",
        "edge",
        "side",
        "rear",
        "back",
    ]
    for j, v in enumerate(angles):
        chest = (
            v if v not in ("bias", "oblique") else ("front" if v == "bias" else "three")
        )
        a = render(v, chest=chest)
        put(
            im,
            a.crop((78, 0, 156, 89)),
            272 + (j % 5) * 414,
            1303 + (j // 5) * 532,
            5,
            (
                "正面",
                "前偏",
                "半转",
                "斜转",
                "右斜",
                "近侧",
                "侧缘",
                "侧面",
                "侧后",
                "背面",
            )[j],
        )
    title(im, 2387, "03", "眼先转，鼻尖过颊，肩领稍后收窄", "桥镜原格 × 3")
    for j, f in enumerate([159, 169, 172, 175, 179, 184, 189, 193]):
        a, _, r = frame(f)
        x = r[1]
        y = r[2] - 240
        put(im, a.crop((x - 35, y, x + 35, y + 79)), 190 + 260 * j, 2496, 3, f"F{f:03}")
    im.save(HERE / "board.png")


def pair(work, f):
    a, g, r = frame(f)
    with Image.open(work / "kid" / f"{f:03}.png") as k:
        for layer in (k, a) if 270 <= f < 354 else (a, k):
            g.alpha_composite(layer)
    return g, r


def keys(work):
    im = base(
        3970,
        "林晚娘   /   回望阿禾",
        "桥镜  16 秒   ·   30 帧 / 秒   ·   采用母女两层和合握原格，不叠加地影。",
    )
    title(
        im,
        222,
        "01",
        "牵走、停住、接住一拉",
        "母女同窗 × 2     /     F116 童停，F126 母收近脚",
    )
    names = [
        "牵走",
        "先看见",
        "收半步",
        "牵高",
        "抬头喊",
        "指向",
        "转看",
        "定睛",
        "松握",
        "藏身",
        "让开",
        "从左探出",
        "换层",
        "挥手",
        "同望",
        "低笑",
    ]
    for j, f in enumerate(
        [14, 90, 116, 128, 145, 169, 184, 212, 260, 306, 333, 345, 354, 378, 395, 433]
    ):
        if j == 8:
            title(
                im,
                1545,
                "02",
                "放手、错身，笑意落回来",
                "F270–353 阿禾在后，F354 起在前",
            )
        a, r = pair(work, f)
        x = r[1] + (71 if f < 270 else -32)
        l, t, rr, b = a.getbbox()
        assert x - 130 < l and rr < x + 130 and t >= 127 and b <= 409
        put(
            im,
            a.crop((x - 130, 127, x + 130, 397 + (12 if f >= 354 else 0))),
            310 + (j % 4) * 525,
            337 + (j // 4) * 600 + (j // 8) * 125,
            2,
            f"F{f:03}    {names[j]}",
        )
    title(
        im,
        2895,
        "03",
        "松拇、抽指、掌分开",
        "合握细部 × 4     /     F263 起各画自己的手",
    )
    for j, f in enumerate([257, 258, 259, 260, 261, 262, 263, 265]):
        a, _ = pair(work, f)
        put(im, a.crop((367, 266, 427, 312)), 191 + j * 260, 3006, 4, f"F{f:03}")
    title(
        im,
        3278,
        "04",
        "反摆、过脚与护手",
        "左四格看肩、髋、足；右四格看两手的先后    /    × 2",
    )
    for j, f in enumerate((3, 8, 17, 22, 295, 302, 317, 341)):
        a, r = pair(work, f)
        x = r[1] + (14 if j in (4, 5) else -8 if j == 7 else 0)
        put(im, a.crop((x - 64, 146, x + 64, 398)), 192 + j * 260, 3379, 2, f"F{f:03}")
    im.save(HERE / "keys.png")


if __name__ == "__main__":
    model()
    keys(Path(sys.argv[1]))
