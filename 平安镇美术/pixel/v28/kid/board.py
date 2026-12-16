"""基础动作与表演板。原格取样，不改变实际曝光与衣饰。"""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from palm import grip

from .acting import pose
from .paint import draw

BASE = [
    (
        "换重",
        [
            (0, "近跟落"),
            (2, "沉髋"),
            (5, "摆过"),
            (9, "伸远脚"),
            (10, "远跟落"),
            (15, "近膝提"),
        ],
    ),
    (
        "刹步",
        [
            (38, "眼先到"),
            (41, "近脚落"),
            (47, "扑前"),
            (50, "远跟接"),
            (53, "屈膝"),
            (57, "收近脚"),
        ],
    ),
    (
        "牵拉",
        [
            (60, "回眼"),
            (62, "下压"),
            (66, "提腕"),
            (70, "喊人"),
            (73, "收肘"),
            (81, "放松"),
        ],
    ),
    (
        "侧退",
        [
            (172, "移重"),
            (180, "后撤"),
            (189, "进深"),
            (198, "后排"),
            (215, "并步"),
            (239, "换支撑"),
        ],
    ),
]
PLAY = [
    (
        "指给她看",
        [
            (85, "送肩"),
            (90, "曲腕"),
            (93, "分指"),
            (96, "展指节"),
            (100, "探到"),
            (102, "回稳"),
        ],
    ),
    (
        "确认",
        [
            (106, "眼回"),
            (110, "转面"),
            (116, "看母亲"),
            (124, "先移瞳"),
            (130, "再望狮"),
            (141, "等回应"),
        ],
    ),
    (
        "藏与探",
        [
            (154, "迟疑"),
            (165, "松拇"),
            (170, "分开"),
            (222, "蹲藏"),
            (245, "探脸"),
            (262, "收后膝"),
        ],
    ),
    (
        "回礼",
        [
            (273, "起手"),
            (280, "半开掌"),
            (292, "摆出"),
            (299, "回掌"),
            (322, "收指"),
            (341, "笑出声"),
        ],
    ),
]


@lru_cache(None)
def font(n):
    return ImageFont.truetype("msyhbd.ttc", n)


def plate(dressed):
    im = Image.new("RGB", (2160, 2112), "#172337")
    d = ImageDraw.Draw(im)
    ivory = "#fff2d2"
    green = "#7ddac2"
    gold = "#ffbd70"

    def text(x, y, t, n=24, color=ivory):
        d.text((x, y), t, font=font(n), anchor="lm", fill=color)

    text(
        62,
        68,
        "阿禾   /   " + ("看见了，就指给娘看" if dressed else "先站稳，再拉住她"),
        45,
    )
    text(
        1592,
        68,
        "平安镇     ·     V2.8     /     30 FPS     /     02"
        if dressed
        else "平安镇     ·     V2.8     /     30 FPS     /     01",
        24,
        green,
    )
    text(
        62,
        133,
        "演员原格 ×2    /    保留合握；藏身段撤去母亲前景，单看阿禾的表演。"
        if dressed
        else "动作平色稿 ×2    /    同脚锚对齐；横线标实际接地的鞋底，浅青为近脚、金色为远脚。",
        24,
        "#bbcce0",
    )
    for r, (title, items) in enumerate(PLAY if dressed else BASE):
        y = 185 + 468 * r
        d.line((62, y, 2098, y), fill="#445474", width=2)
        text(62, y + 32, f"0{r + 1}     {title}", 26, gold)
        for col, (f, label) in enumerate(items):
            x = 60 + 342 * col
            p = pose(f)
            layer = Image.new("RGBA", (240, 256))
            if f < 170:
                stage = next(
                    k
                    for n, k in [
                        (169, 7),
                        (168, 6),
                        (167, 5),
                        (166, 4),
                        (165, 3),
                        (160, 0),
                        (154, 1),
                        (99, 0),
                        (81, 1),
                        (65, 2),
                        (54, 1),
                        (0, 0),
                    ]
                    if n <= f
                )
                layer.alpha_composite(grip(stage), (p.wx - p.x + 62, p.wy - p.y + 184))
            layer.alpha_composite(draw(p, dressed))
            raw = layer.crop((37, 72, 203, 248)).resize((332, 352), 0)
            d.rectangle((x, y + 59, x + 331, y + 410), fill="#2d3b52")
            im.paste(raw, (x, y + 59), raw)
            if not dressed:
                for foot, c in [(p.near, green), (p.far, gold)]:
                    a, b, h, shape = foot
                    if h:
                        continue
                    xx = (
                        x
                        + 166
                        + 2 * (a - p.x + {"heel": -3, "toe": 5, "flat": 2}[shape])
                    )
                    yy = y + 397 + 2 * (b - p.y)
                    d.line((xx - 6, yy, xx + 6, yy), c, 3)
            text(x + 16, y + 439, f"F{f:03}", 21, green)
            text(x + 110, y + 439, label, 24)
    im.save(Path(__file__).with_name("board.png" if dressed else "body.png"))


if __name__ == "__main__":
    plate(False)
    plate(True)
