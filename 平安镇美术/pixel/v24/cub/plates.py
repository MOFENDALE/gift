"""原格直接出板。字与框独立于原画，头稿保留透明单层。"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from face import Brush, face
from draw import draw, clean

HERE = Path(__file__).resolve().parent
INK = "#261827"
PAPER = "#ffedce"
GOLD = "#ffbf6c"
COOL = "#8cd6ce"
SKY = "#455867"


def text(im, xy, t, n=26, c=PAPER):
    font = ImageFont.truetype("msyhbd.ttc" if n > 25 else "msyh.ttc", n)
    ImageDraw.Draw(im).text(xy, t, c, font, anchor="lm")


def panel(w, h, title, desc):
    im = Image.new("RGB", (w, h), INK)
    text(im, (58, 56), title, 43)
    text(im, (58, 114), desc, 24, COOL)
    text(im, (w - 326, 58), "平安镇   /   回灯渡   2.4", 24, GOLD)
    return im


def paste(im, sprite, x, y, k=1):
    if k != 1:
        sprite = sprite.resize((sprite.width * k, sprite.height * k), Image.Resampling.NEAREST)
    im.paste(sprite, (x, y), sprite)


def head(**kw):
    b = Brush()
    face(b, x=232, y=230, **kw)
    return clean(b.im)


STATES = [
    ("睁眼", "亮瞳望左，长束先挑", {}),
    ("轻眯", "瞳仍完整，绒压在眼上", dict(lid=0.16, lash=0.1, gap=0.27, tilt=-3)),
    ("半闭", "帘过珠心，硬睫侧薄", dict(lid=0.49, lash=0.40, gap=0.19, tilt=2)),
    ("自然眨", "瞳已没，外侧见下圈", dict(lid=0.77, lash=0.67, gap=0.23)),
    ("闭眼", "绒根挤实，长梢伏下", dict(lid=1, lash=1, gap=0.08)),
    ("笑眼", "颊托下圈，睫尖外扫", dict(lid=1, lash=1, gap=0.81, smile=1, rise=7, sway=-4, tilt=5)),
    ("偷看", "眼珠先行，头还未抬", dict(lid=0.38, lash=0.21, gx=-8, gy=3, gap=0.04, rise=-5, tilt=-6)),
    ("受惊", "提耳竖眉，颌刚松开", dict(lid=-0.08, lash=-0.09, gap=0.59, gx=-3, gy=-4, rise=13, brow=-8, tilt=7)),
    ("落地压帘", "眉低而梢晚落，颌收", dict(lid=0.91, lash=0.64, gap=0.01, rise=-7, brow=6, tilt=-10, sway=-5)),
    ("歪头观察", "偏头仍朝左上看", dict(lid=0.01, lash=0, gx=-8, gy=0, tilt=15, rise=6, brow=-4, gap=0.27, turn=-4)),
]

BLINK = [
    (0, 0),
    (0.07, 0.02),
    (0.23, 0.13),
    (0.50, 0.38),
    (0.78, 0.59),
    (0.95, 0.82),
    (1, 0.98),
    (1, 1),
    (1, 1),
    (0.86, 0.96),
    (0.60, 0.80),
    (0.34, 0.55),
    (0.12, 0.32),
    (-0.03, 0.03),
    (0, 0),
]
MOUTHS = [
    ("自然微张", [0.31, 0.33, 0.35, 0.36, 0.34, 0.32]),
    ("呼吸", [0.17, 0.26, 0.35, 0.39, 0.32, 0.20]),
    ("轻叩", [0.46, 0.36, 0.12, 0, 0.16, 0.28]),
    ("兴奋快叩", [0.7, 0.09, 0.81, 0.03, 0.63, 0.31]),
    ("缓慢张开", [0, 0.08, 0.19, 0.33, 0.52, 0.71]),
    ("开心大张", [0.35, 0.54, 0.79, 1, 0.96, 0.84]),
    ("采青咬合", [0.63, 0.86, 0.58, 0.24, 0.06, 0.06]),
    ("短合", [0.24, 0.13, 0, 0, 0.06, 0.18]),
    ("放松", [0.53, 0.39, 0.32, 0.26, 0.23, 0.25]),
]


def studies():
    draw().save(HERE / "stand.png")
    sheet = panel(
        1872,
        2052,
        "眼里的灯   /   红金小狮 · 十态",
        "斜脸原画   ·   眼珠固定直径，绒帘随眼弧转，睫根和梢分相。    右下抽六相，另见翻帘全谱。",
    )
    raw = Image.new("RGBA", (5 * 300, 2 * 340))
    for i, (name, note, kw) in enumerate(STATES):
        x, y = 36 + i % 3 * 604, 164 + i // 3 * 470
        sprite = head(**kw).crop((99, 60, 399, 400))
        a, b, c, d = sprite.getbbox()
        assert 0 < a < c < 300 and 0 < b < d < 340, name
        raw.paste(sprite, (300 * (i % 5), 340 * (i // 5)))
        sheet.paste(SKY, (x, y, x + 590, y + 452))
        paste(sheet, sprite, x + 139, y)
        text(sheet, (x + 29, y + 375), f"{i + 1:02d}   {name}", 29, GOLD)
        text(sheet, (x + 29, y + 420), note, 22)
    text(sheet, (677, 1645), "整帘到位   /   中段向下压，颊下长毛让位", 30, GOLD)
    for i, t in enumerate((0, 3, 7, 9, 11, 14)):
        x = 681 + 190 * i
        a, h = BLINK[t]
        paste(sheet, head(lid=a, lash=h).crop((250, 151, 344, 289)), x, 1686, 2)
        text(sheet, (x + 63, 1992), f"{t:02d}", 21, COOL)
    sheet.save(HERE / "states.png")
    raw.save(HERE / "heads.png")
    sheet = panel(
        1950,
        1432,
        "翻帘   /   睫根走弧，梢尖晚半拍",
        "近眼 · 两倍整数取样    00 挑起    03 过瞳    04 下圈    06–08 挤实    10–12 翻回    13 过冲    14 定",
    )
    for i, (a, h) in enumerate(BLINK):
        x, y = 44 + i % 5 * 376, 166 + i // 5 * 415
        sheet.paste(SKY, (x, y, x + 355, y + 340))
        paste(sheet, head(lid=a, lash=h).crop((226, 140, 394, 310)), x + 10, y, 2)
        text(sheet, (x + 9, y + 373), f"{i:02d}    帘 {a:5.2f}       睫 {h:5.2f}", 23, GOLD)
    sheet.save(HERE / "eyes.png")
    sheet = panel(1976, 2150, "叩口   /   牙、舌与两瓣白绒", "每行六个动作节点，不等时。短合先藏舌齿，快叩两次；采青仅演咬合，未放道具。")
    for i, (name, gs) in enumerate(MOUTHS):
        y = 170 + i * 217
        text(sheet, (42, y + 53), f"{i + 1:02d}", 21, COOL)
        text(sheet, (42, y + 105), name, 25, GOLD)
        for j, gap in enumerate(gs):
            x = 207 + j * 288
            sheet.paste(SKY, (x, y, x + 280, y + 202))
            paste(sheet, head(gap=gap, sway=-gap * 4).crop((88, 212, 368, 414)), x, y)
    sheet.save(HERE / "mouth.png")


def keys():
    from motion import OUT

    sheet = panel(
        2080,
        2816,
        "迎灯   /   从玩球到拜年",
        "两台戏，原格 480 × 480，无地影。前三排是桥上，后两排是门口。门镜保留左向原稿，未施加世界位移。",
    )
    cues = [
        (36, "前掌轻推"),
        (96, "扣住去势"),
        (150, "耳先动"),
        (157, "看见她了"),
        (174, "抬头看定"),
        (200, "歪头听"),
        (215, "远前先落"),
        (239, "侧脑找人"),
        (266, "抬头回应"),
        (278, "近掌收拢"),
        (294, "闭眼小拜"),
        (311, "笑开定住"),
        (25, "听门动"),
        (56, "抬眼"),
        (68, "仰起"),
        (102, "学招呼"),
        (128, "探出远掌"),
        (136, "换近掌"),
        (143, "站定"),
        (179, "回礼"),
    ]
    for i, (f, name) in enumerate(cues):
        door = i >= 12
        folder = "cubdoor" if door else "cub"
        x, y = 40 + i % 4 * 504, 160 + i // 4 * 526
        sheet.paste(SKY if not door else "#4d4248", (x, y, x + 492, y + 514))
        with Image.open(OUT / folder / f"{f:03}.png") as a:
            paste(sheet, a, x + 6, y + 10)
        text(sheet, (x + 18, y + 32), f"{'门' if door else '桥'}   {f:03}     {name}", 24, GOLD if door else COOL)
    sheet.save(HERE / "keys.png")
    sheet = panel(
        1870, 1780, "绒与金   /   三档同姿", "上 · 各自原格落在同一底线     中 · 近眼局部对齐等高     下 · 对齐同一画幅，观察掌绒与闭帘"
    )
    for j, n in enumerate([240, 360, 480]):
        folder = "cub" if n == 480 else f"cub{n}"
        x = 44 + 600 * j
        sheet.paste(SKY, (x, 164, x + 584, 1740))
        text(sheet, (x + 36, 210), f"F096    /    {n} × {n}", 26, GOLD)
        with Image.open(OUT / folder / "096.png") as a:
            paste(sheet, a, x + 292 - n // 2, 724 - round(n * 476 / 480))
            sample = a.crop(tuple(round(q * n / 480) for q in (112, 188, 288, 316)))
            paste(sheet, sample, x + 28, 770, 1440 // n)
        text(sheet, (x + 36, 1212), "F106    /    回掌眨眼", 24, GOLD)
        with Image.open(OUT / folder / "106.png") as a:
            paste(sheet, a.resize((480, 480), Image.Resampling.NEAREST), x + 52, 1240)
    sheet.save(HERE / "density.png")
    sheet = panel(
        2100,
        764,
        "认一认   /   从旧狮到新狮",
        "按地面基准对齐。左为 V2.1 旧稿，仅在此板作近邻放大；右为 V2.4 原格。比身份，不是完全相同的姿势。",
    )
    for j, (old, new) in enumerate([(217, 96), (324, 266)]):
        x = 44 + j * 1020
        sheet.paste(SKY, (x, 170, x + 994, 720))
        text(sheet, (x + 30, 204), f"V2.1     /     F{old}", 24, GOLD)
        text(sheet, (x + 538, 204), f"V2.4     /     F{new:03}", 24, COOL)
        with Image.open(HERE.parents[1] / "reference" / f"A{old}.png") as a:
            paste(sheet, a.convert("RGBA").resize((480, 480), Image.Resampling.NEAREST), x + 12, 231)
        with Image.open(OUT / "cub" / f"{new:03}.png") as a:
            paste(sheet, a, x + 504, 230)
    sheet.save(HERE / "identity.png")


if __name__ == "__main__":
    studies()
    keys()
