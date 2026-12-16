"""从 pixel/v26 执行 python -B -m portrait.board。"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import ANGLES, MOUTH, POSES, TOP, head

OUT = Path(__file__).parent
INK, JADE, GOLD, ROSE = "#271f30", "#15504e", "#ffda89", "#953f39"
PAPER, CLAY = "#f9f1df", "#e8d7bc"


def text(page, x, y, title, size=32, color=INK, align="mm", face="msyh.ttc"):
    ImageDraw.Draw(page).text(
        (x, y), title, fill=color, font=ImageFont.truetype(face, size), anchor=align
    )


def sheet(index, title, note, h):
    page = Image.new("RGB", (2240, h), PAPER)
    page.paste(JADE, (0, 0, 2240, 202))
    text(page, 80, 78, title, 78, PAPER, "lm", "simkai.ttf")
    text(page, 80, 156, note, 31, PAPER, "lm")
    text(page, 2160, 78, "平安镇  /  林晚娘", 38, GOLD, "rm")
    text(page, 2160, 154, f"V2.6    ·    头部原画     {index} / 02", 30, PAPER, "rm")
    return page


def rule(page, y, label):
    page.paste(CLAY, (80, y, 2160, y + 2))
    text(page, 80, y + 54, label, 36, JADE, "lm")


def portrait(page, cx, baseline, scale, **args):
    im = head(**args)
    target = (cx - 48 * scale, baseline - 70 * scale)
    a = im.resize((96 * scale, 96 * scale), Image.Resampling.NEAREST)
    page.paste(a, target, a)


def angles():
    page = sheet(
        "01",
        "绾青丝  ·  海棠金簪",
        "正面到右侧依次转头。每排共用颏线，髻高另计；原稿不含颈与衣领。",
        2120,
    )
    labels = ["正面", "半转", "右斜", "近侧", "右侧", "低看", "背面"]
    for j, (view, label) in enumerate(zip(ANGLES, labels)):
        x, y = 340 + 520 * (j % 4), 663 + 560 * (j // 4)
        portrait(page, x, y, 8, view=view)
        text(page, x, y + 105, f"{j + 1:02}   {label}   /   {view}", 32, ROSE)
    page.paste(CLAY, (1650, 858, 2160, 1374))
    text(page, 1905, 931, "原粒   1×", 34, JADE)
    for i, view in enumerate(ANGLES):
        portrait(page, 1718 + i * 63, 1056, 1, view=view)
    for i, view in enumerate(("front", "three", "side")):
        portrait(page, 1771 + i * 134, 1232, 2, view=view)
    text(page, 1905, 1318, "正面  /  右斜  /  右侧    2×", 27)
    rule(page, 1424, "右斜同姿   /   头身三案与精度试验   ·   6×")
    for i, (n, label) in enumerate(zip((41, 35, 33, 23, 47), ("A", "B", "C", "小档", "大档"))):
        x = 288 + i * 416
        portrait(page, x, 1940, 6, size=n)
        text(page, x, 2045, f"{label}    {n} 格    髻顶 {TOP[n]}", 31, ROSE)
    page.save(OUT / "board.png")


def expressions():
    page = sheet(
        "02",
        "眉眼传意  ·  唇角应声",
        "B 稿 35 格，先认右斜八式，再看原粒、眨眼与耳坠。放大均为原格整倍显示。",
        2460,
    )
    labels = ["平静", "微笑", "开怀", "惊喜", "好奇", "温柔", "专注", "合眼"]
    for j, (mood, label) in enumerate(zip(MOUTH, labels)):
        x, y = 340 + 520 * (j % 4), 644 + 536 * (j // 4)
        portrait(page, x, y, 8, mood=mood)
        text(page, x, y + 100, label + "   /   " + mood, 35, ROSE)
    for i, mood in enumerate(MOUTH):
        portrait(page, 210 + i * 260, 1400, 1, mood=mood)
    rule(page, 1450, "朝哪里看   /   正面四种视线与低头回应   ·   5×")
    for i, label in enumerate(("左看", "平视", "右看", "垂眼", "低看孩子")):
        x = 288 + i * 416
        portrait(
            page,
            x,
            1814,
            5,
            view="down" if i == 4 else "front",
            gaze=(-1, 0, 1, 2, 2)[i],
            mood="warm" if i == 4 else "calm",
        )
        text(page, x, 1888, label, 32)
    rule(page, 1950, "转向时眨眼   /   睑合再开，耳坠后摆   ·   5×")
    for i, view in enumerate(("front", "half", "three", "between", "side")):
        x = 288 + i * 416
        blink, swing = (0, 1, 2, 1, 0)[i], (0, -1, -2, 1, 0)[i]
        portrait(page, x, 2310, 5, view=view, blink=blink, swing=swing)
        text(page, x, 2388, f"眨眼  {blink}     坠  {swing:+}", 30)
    page.save(OUT / "expressions.png")


def check():
    profile = head("between").getchannel("A")
    assert profile.getpixel((63, 58)) and not profile.getpixel((61, 64))
    for size, top in TOP.items():
        for view in POSES:
            a = head(view, size=size).getchannel("A")
            assert a.getbbox()[1] == top and not any(a.histogram()[1:-1])
            assert a.crop((46, 69, 62, 70)).getbbox(), (view, size)
            ImageDraw.floodfill(a, (48, 55), 0)
            assert not a.getbbox(), (view, size, "detached ornament")
        assert len({head(mood=m, size=size).tobytes() for m in MOUTH}) == 8
        assert len({head(blink=b, size=size).tobytes() for b in (0, 1, 2)}) == 3
        assert len({head(gaze=g, size=size).tobytes() for g in (-1, 0, 1, 2)}) == 4


if __name__ == "__main__":
    check()
    head().save(OUT / "stand.png")
    angles()
    expressions()
