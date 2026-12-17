"""手稿原格、试袖、动作和触颊让力。只读同版 A 稿和调色，不借旧片。"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model.palette import CUFF, PAL

from hand import DOTS, INK, hand

BG, PAPER, DARK = "#191f33", "#29334a", "#21293f"
PEACH, CREAM, JADE = "#f6bd80", "#fff0d2", "#96dace"

# 图集与动作板共用行列次序，不能用字典插入顺序。
ROWS = (
    ("松与紧", "rest half far loose fist hide"),
    ("提腕", "lift level rise slant edge side"),
    ("翻掌", "root turn wave nudge out sway"),
    ("招回", "in curl fold fan fall droop"),
    ("触颊", "test open reach touch stroke give"),
    ("让与收", "rub ease back retreat clasp shy"),
)
TEN = (
    ("自然垂", "rest", "指尖错开，拇根留圆"),
    ("半握", "half", "小指先蜷，露出指腹"),
    ("张开", "open", "指缝分开，手背朝人"),
    ("正招", "wave", "左手掌心，拇指靠脸"),
    ("侧招", "side", "叠指，留掌缘的厚度"),
    ("伸触", "reach", "掌向下，先停在毛外"),
    ("抚摸", "stroke", "指腹贴合，末节微垂"),
    ("收回", "back", "中指稍慢，向内勾起"),
    ("身前双手", "shy", "近手压远指，腕分开"),
    ("藏袖", "hide", "袖沿压过掌根，露拳尖"),
)


def label(page, x, y, text, size=26, color=CREAM, title=False):
    font = ImageFont.truetype("simkai.ttf" if title else "msyh.ttc", size)
    d = ImageDraw.Draw(page)
    assert x + d.textlength(text, font=font) < page.width, text
    d.text((x, y), text, font=font, fill=color, anchor="lm")


def put(page, im, x, y, scale=1):
    w, h = im.size
    pic = im.resize((w * scale, h * scale), Image.Resampling.NEAREST)
    page.paste(pic, (x - w * scale // 2, y - h * scale // 2), pic)


def kit(key):
    # 仅为版面试装：先袖底暗弧，再腕，最后近缘及青金绣带。手像素不转、不缩。
    a = Image.new("RGBA", (64, 48))
    cx = 41 if key == "shy" else 32
    axis = {
        "rest": (0, 1),
        "half": (0, 1),
        "hide": (0, 1),
        "wave": (0, -1),
        "side": (0, -1),
        "shy": (-1, 0),
    }.get(key, (1, 0))
    arms = [(cx, *axis)]
    if key == "shy":
        arms.append((cx - 17, 1, 0))
    for x, dx, dy in arms:
        for u in range(-8, 9):
            for v in range(-13, 4):
                if v <= 1 - (u * u // 20):
                    a.putpixel(
                        (x + dx * v - dy * u, 24 + dy * v + dx * u),
                        PAL["k" if abs(u) < 7 else "q"],
                    )
    a.alpha_composite(hand(key), (cx - 24, 0))
    band = CUFF.split("/")
    for x, dx, dy in arms:
        for u in range(-8, 9):
            lip = (1 if key == "hide" else -1) - u * u // 20
            for v in range(-14, lip + 1):
                if abs(u) == 8 or v == lip:
                    c = "q"
                elif lip - 7 <= v < lip:
                    c = band[lip - 1 - v][u + 6] if -6 <= u < 6 else "g"
                    if c == ".":
                        c = "T"
                else:
                    c = "acmmrrra"[(u + 7) // 2]
                a.putpixel((x + dx * v - dy * u, 24 + dy * v + dx * u), PAL[c])
    return a


def tableau():
    a = Image.open(HERE.parent / "model" / "A.png").convert("RGBA")
    page = Image.new("RGB", (2260, 1900), BG)
    d = ImageDraw.Draw(page)
    label(page, 54, 80, "阿禾的小手", 68, PEACH, True)
    label(page, 510, 85, "丹绫袄    /    童手十式    ·    青金袖口试装", 32)
    label(page, 1750, 85, "原粒 48 × 48     腕心 (24, 24)", 27, JADE)
    d.rectangle((52, 158, 2208, 561), fill=DARK)
    cut = a.crop((64, 82, 174, 244))
    put(page, cut, 150, 354)
    put(page, cut, 365, 354, 2)
    label(page, 87, 507, "A 稿原寸", 25, JADE)
    for x, wx, wy, t in [
        (706, 87, 172, "近腕   (87, 172)"),
        (1086, 154, 176, "远腕   (154, 176)"),
    ]:
        put(page, a.crop((wx - 18, wy - 15, wx + 18, wy + 17)), x, 335, 9)
        label(page, x - 104, 515, t, 26, JADE)
    label(page, 1338, 226, "袖口要能看出手从哪里伸出来", 37, PEACH, True)
    label(page, 1338, 300, "上图取 A 稿双腕。画左的手在袄前，画右的手在袄后。", 27)
    label(page, 1338, 359, "下图套同色袖带：先露衬里，再贴手，最后压近侧滚边。", 27)
    label(page, 1338, 418, "正招举的是阿禾的左手，拇指朝画左，小指朝外。", 27)
    label(
        page,
        1338,
        493,
        "试袖 10 倍      /      裸手 5 倍      /      原寸 1 倍",
        26,
        JADE,
    )
    for i, (title, key, note) in enumerate(TEN):
        x, y = 52 + 434 * (i % 5), 596 + (i // 5) * 618
        d.rectangle((x, y, x + 420, y + 603), fill=PAPER if i % 2 == 0 else DARK)
        label(page, x + 30, y + 51, f"{i + 1:02}  {title}", 33, PEACH)
        label(page, x + 32, y + 101, note, 25)
        body = kit(key)
        body = body.crop(body.getbbox())
        put(page, body, x + 210, y + 300, 9 if key == "shy" else 10)
        d.line((x + 34, y + 476, x + 386, y + 476), "#495268")
        im = hand(key)
        im = im.crop(im.getbbox())
        put(page, im, x + 95, y + 538, 5)
        put(page, im, x + 200, y + 538)
        label(page, x + 256, y + 539, key, 25, JADE)
    label(
        page,
        60,
        1858,
        "双手放在胸前时，两腕横向错开 17 粒。双袖同窗用 9 倍。手稿本身没有袖子、投影或背景。",
        26,
        JADE,
    )
    page.save(HERE / "board.png")


def sequence():
    sheet = Image.new("RGBA", (288, 288))
    page = Image.new("RGB", (2260, 2310), BG)
    d = ImageDraw.Draw(page)
    label(page, 54, 75, "挥手与轻抚", 64, PEACH, True)
    label(page, 480, 80, "三十六张原画    /    按图集行列排布，不是逐帧时长", 31)
    label(page, 1770, 82, "左下原寸   ·   腕心对齐 7 倍", 25, JADE)
    assert {k for _, row in ROWS for k in row.split()} == DOTS.keys()
    for i, (title, row) in enumerate(ROWS):
        y = 152 + i * 269
        label(page, 42, y + 73, f"0{i + 1}", 25, JADE)
        label(page, 42, y + 128, title, 33, PEACH, True)
        for j, key in enumerate(row.split()):
            x = 197 + j * 338
            im = hand(key)
            sheet.paste(im, (48 * j, 48 * i))
            d.rectangle(
                (x, y, x + 326, y + 256), fill=PAPER if (i + j) % 2 == 0 else DARK
            )
            put(page, im, x + 171, y + 123, 7)
            put(page, im, x + 47, y + 216)
            label(page, x + 216, y + 226, key, 24, JADE)
    label(page, 46, 1831, "让力", 37, PEACH, True)
    label(page, 198, 1829, "同一束颊绒先靠过来，腕后让，手背抬高；回落时指端才收。", 30)
    label(page, 1610, 1830, "示意接触    /    固定窗口 6 倍", 25, JADE)
    for j, (key, dx, dy, fur_x, fur_y) in enumerate(
        [
            ("reach", 0, 0, 18, 0),
            ("touch", 0, 0, 15, 0),
            ("stroke", 0, 0, 14, 1),
            ("give", -1, -1, 12, 0),
            ("rub", -2, -2, 10, -3),
            ("ease", -1, -1, 14, -2),
        ]
    ):
        x = 197 + j * 338
        d.rectangle((x, 1894, x + 326, 2220), fill=DARK)
        a = kit(key)
        b = ImageDraw.Draw(a)
        u = 32 + fur_x - dx
        v = 24 + fur_y - dy
        before = a.copy()
        # 颊边两绺，不用整片遮住指尖。与腕分开定位，只有绒尖压到指腹上。
        for color, offset in [("b", 0), ("u", 1), ("w", 2), ("L", 4)]:
            z = u + offset
            b.polygon(
                [
                    (z + 13, v - 17),
                    (z + 6, v - 10),
                    (z + 9, v - 11),
                    (z + 3, v - 6),
                    (z + 5, v - 6),
                    (z + 1, v - 2),
                    (z, v),
                    (z + 2, v),
                    (z + 1, v + 2),
                    (z + 1, v + 4),
                    (z + 5, v + 3),
                    (z + 4, v + 8),
                    (z + 13, v + 11),
                    (63, v + 15),
                    (63, v - 20),
                ],
                PAL[color],
            )
        # 贴上到让力四档，绒边确实遮到一小段；其余两档必须分开。
        overlap = sum(
            1
            for y0 in range(48)
            for x0 in range(64)
            if before.getpixel((x0, y0)) in INK.values()
            and a.getpixel((x0, y0)) != before.getpixel((x0, y0))
        )
        assert 0 < overlap <= 12 if 1 <= j <= 4 else not overlap, (key, overlap)
        put(page, a.crop((8 - dx, 4 - dy, 58 - dx, 44 - dy)), x + 163, 2025, 6)
        label(page, x + 27, 2180, key, 25, JADE)
        label(page, x + 175, 2180, f"腕 {dx:+} , {dy:+}", 23)
    label(
        page,
        50,
        2262,
        "上表从左向右查键。招手起落用不同过平稿，掌缘转薄时仍保留指节的厚度。",
        26,
        JADE,
    )
    page.save(HERE / "motion.png")
    sheet.save(HERE / "atlas.png")


def check():
    assert list(INK.values()) == [PAL[k] for k in "XYZUVW"]
    atlas = Image.open(HERE / "atlas.png")
    for i, (_, row) in enumerate(ROWS):
        for j, key in enumerate(row.split()):
            a = hand(key)
            m = a.getchannel("A")
            bg = m.copy()
            x = 48 * j
            y = 48 * i
            assert atlas.crop((x, y, x + 48, y + 48)).tobytes() == a.tobytes(), key
            assert m.getpixel((24, 24)) and len(m.getcolors()) == 2, key
            if key in ("clasp", "shy"):
                assert m.getpixel((7, 24))
            ImageDraw.floodfill(m, (24, 24), 0)
            ImageDraw.floodfill(bg, (0, 0), 255)
            assert not m.getbbox() and bg.getextrema() == (255, 255), key
    for key, x, ys in [
        ("reach", 15, (-1, 0)),
        ("touch", 15, (0, 1)),
        ("stroke", 15, (0, 1, 2)),
        ("give", 15, (0, 1)),
        ("rub", 14, (-2, -1)),
        ("ease", 14, (-2, -1, 0)),
    ]:
        a = hand(key)
        assert (
            a.getbbox()[2] == 25 + x
            and tuple(y - 24 for y in range(48) if a.getpixel((24 + x, y))[3]) == ys
        ), key
    model = Image.open(HERE.parent / "model" / "A.png").convert("RGBA")
    for key, x, y in [("rest", 154, 176), ("far", 87, 172)]:
        sample = hand(key)
        for v in range(25, 48):
            for u in range(48):
                px = sample.getpixel((u, v))
                if px[3]:
                    assert model.getpixel((x + u - 24, y + v - 24)) == px, (key, u, v)
    a = hand("wave")
    assert (
        a.getpixel((16, 17))[3]
        and not a.getpixel((20, 17))[3]
        and a.getpixel((29, 17))[3]
    )
    print("36 hands, 2 wrists, 6 contacts and atlas checked")


if __name__ == "__main__":
    tableau()
    sequence()
    check()
