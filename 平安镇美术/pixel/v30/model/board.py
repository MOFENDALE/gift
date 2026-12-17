"""从原格直接排版，每个放大区与原格重合；不对描边二次修图。"""

from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from .face import MOODS, head
from .figure import POSES, ROOT, picture
from .palette import PAL, RAMPS

GOLD = "#ffcf89"
JADE = "#82e1cc"
TYPE = "#ffedd6"
MUTED = "#a9bad2"
BG = "#15192b"
CARD = "#29334b"
RAIL = "#212941"
BASE = "#3b4662"


@lru_cache(None)
def font(size, bold):
    return ImageFont.truetype("msyhbd.ttc" if bold else "msyh.ttc", size)


def txt(im, x, y, string, n=26, c=TYPE, b=False, align="lm"):
    d = ImageDraw.Draw(im)
    f = font(n, b)
    box = d.textbbox((x, y), string, font=f, anchor=align)
    assert box[0] >= 0 and box[2] < im.width and box[3] < im.height, string
    d.text((x, y), string, font=f, fill=c, anchor=align)


def bar(im, x, y, w, h, color):
    ImageDraw.Draw(im).rectangle((x, y, x + w - 1, y + h - 1), color)


def header(w, h, index, title, sub):
    im = Image.new("RGB", (w, h), BG)
    bar(im, 54, 41, 8, 117, GOLD)
    txt(
        im,
        88,
        57,
        "平 安 镇    /    人 物 原 画     +     阿 禾    0" + index,
        22,
        JADE,
        True,
    )
    txt(im, 84, 122, title, 57, TYPE, True)
    txt(im, w - 62, 128, sub, 26, MUTED, align="rm")
    bar(im, 54, 190, w - 108, 2, BASE)
    return im


def put(page, src, x, y, z=1, ink=None):
    if ink:
        a = Image.new("RGBA", src.size, ink)
        a.putalpha(src.getchannel("A"))
        src = a
    if z > 1:
        src = src.resize((src.width * z, src.height * z), Image.Resampling.NEAREST)
    page.paste(src, (x - src.width // 2, y - src.height // 2), src)


def figures():
    im = header(
        2628,
        2688,
        "1",
        "桥边的小客人   /   三案七姿",
        "同高 154 粒     ·     上排 3×     /     下排原寸与实色剪影",
    )
    raw = Image.new("RGBA", (240 * 7, 256 * 3))
    for i, t in enumerate(
        ("正面", "右前 3/4", "右侧", "放松站立", "招招手", "笑起来", "看见醒狮")
    ):
        txt(
            im,
            234 + 360 * i,
            234,
            f"0{i + 1}     {t}",
            28,
            GOLD if i == 3 else TYPE,
            True,
            "mm",
        )
    for j, (s, name, note) in enumerate(
        zip(
            "ABC",
            ("红梅小袄", "团绒冬衣", "云肩珠穗"),
            (
                "斜襟三扣，袖间留空，膝脚前后错开",
                "缩肩圆领，双髻高耸，短袖下露出小手",
                "双串步摇、梅瓣披肩、玉带和靛色褶裙",
            ),
        )
    ):
        y = 277 + 786 * j
        txt(im, 65, y + 29, s + "    " + name, 32, JADE, True)
        txt(im, 375, y + 29, note, 24, MUTED)
        for i, t in enumerate(POSES):
            cell = picture(s, t)
            assert cell.getbbox()[1::2] == (86, 240), (s, t)
            assert {c for _, c in cell.getcolors()} <= set(PAL.values()) | {
                (0, 0, 0, 0)
            }, (s, t)
            alpha = cell.getchannel("A")
            ImageDraw.floodfill(alpha, (120, 125), 0)
            assert not alpha.getbbox(), (s, t, alpha.getbbox())
            raw.paste(cell, (240 * i, 256 * j))
            if t == "rest":
                cell.save(ROOT / f"{s}.png")
            x = 54 + 360 * i
            bar(im, x, y + 69, 352, 510, CARD if i != 3 else "#35415c")
            bar(im, x, y + 582, 352, 181, RAIL)
            bar(im, x + 16, y + 555, 320, 1, BASE)
            bar(im, x + 175, y + 603, 1, 140, BASE)
            if i == 3:
                bar(im, x, y + 69, 352, 4, GOLD)
            frame = cell.crop((68, 83, 184, 243))
            put(im, frame, x + 176, y + 324, 3)
            put(im, frame, x + 87, y + 672)
            put(im, frame, x + 261, y + 672, ink="#ffe8c1")
    raw.save(ROOT / "poses.png")
    im.save(ROOT / "board.png")


def faces():
    im = header(
        2628,
        2486,
        "2",
        "眼神先到，笑意随后",
        "八种表情    /    九档转面    /    眼睑、视线和唇形",
    )
    poses = Image.new("RGBA", (8 * 128, 3 * 128))
    opts = ((0, 0), (2, 1), (2, 0), (1, 1), (-1, -1), (1, 0), (1, 0), (0, 0))
    for j, s in enumerate("ABC"):
        y = 305 + 313 * j
        for i, (m, title) in enumerate(
            zip(
                MOODS,
                ("自然", "好奇", "专注", "惊喜", "胆怯", "暖笑", "开心", "闭眼笑"),
            )
        ):
            x = 54 + i * 315
            if j == 0:
                txt(im, x + 154, 247, f"0{i + 1}    {title}", 29, TYPE, True, "mm")
            h = head(s, 4, m, *opts[i])
            poses.paste(h, (128 * i, 128 * j))
            bar(im, x, y, 307, 303, CARD if (i + j) % 2 == 0 else RAIL)
            txt(im, x + 22, y + 30, s, 24, GOLD, True)
            put(im, h.crop((26, 16, 102, 86)), x + 154, y + 152, 4)
    poses.save(ROOT / "moods.png")
    txt(im, 56, 1300, "A   /   从正面到右侧", 35, JADE, True)
    txt(
        im,
        555,
        1300,
        "耳向后收，鼻尖伸出。yaw 7 保留一线远睫，再交给侧面轮廓。",
        24,
        MUTED,
    )
    for t in range(9):
        x = 54 + 280 * t
        bar(im, x, 1350, 272, 276, CARD)
        put(im, head("A", t).crop((32, 17, 96, 76)), x + 136, 1477, 4)
        txt(im, x + 136, 1598, "yaw   " + str(t), 22, GOLD, True, "mm")
    txt(im, 56, 1693, "A   /   表演分解", 35, JADE, True)
    series = [
        ("眨眼", [{"blink": i} for i in [0, 1, 2, 3, 2, 1, 0]]),
        (
            "追看",
            [
                {"gaze": u, "up": v}
                for u, v in [(-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
            ],
        ),
        (
            "由怯转笑",
            [
                {"mood": "shy", "to": "happy", "mix": f}
                for f in (0, 0.24, 0.39, 0.48, 0.74, 0.9, 1)
            ],
        ),
    ]
    for j, (name, group) in enumerate(series):
        y = 1750 + j * 222
        txt(im, 61, y + 104, name, 29, TYPE, True)
        for i, kw in enumerate(group):
            x = 259 + 330 * i
            bar(im, x, y, 322, 210, RAIL)
            h = head("A", **kw).crop((30, 15, 98, 79))
            put(im, h, x + 161, y + 107, 3)
    im.save(ROOT / "expressions.png")


def swatches():
    im = header(
        2080,
        1530,
        "3",
        "绣线与衣片",
        "共用色表   /   38 色    ·    服装原格特写 4× 与 5×",
    )
    for j, (name, (keys, _)) in enumerate(
        zip(("墨发", "肤", "腮口", "丹绫", "金", "玉", "裤", "绒"), RAMPS.items())
    ):
        y = 250 + j * 146
        txt(im, 55, y + 47, name, 28, JADE, True)
        for i, k in enumerate(keys):
            x = 153 + 155 * i
            bar(im, x, y, 144, 79, PAL[k])
            txt(
                im, x + 2, y + 105, k + "  " + bytes(PAL[k][:3]).hex().upper(), 22, TYPE
            )
    for i, (name, box) in enumerate(
        [
            ("A   绣枝与盘扣", (77, 131, 163, 197)),
            ("B   绒领、袖口与靴面", (70, 137, 168, 241)),
            ("C   云肩与侧襟", (79, 126, 162, 214)),
        ]
    ):
        x = 1120 + (i % 2) * 463
        y = 243 + (i // 2) * 593
        txt(im, x, y, name, 25, GOLD, True)
        bar(im, x, y + 41, 445, 530, CARD)
        put(im, picture("ABC"[i]).crop(box), x + 221, y + 300, 5 if i != 1 else 4)
    txt(im, 1583, 836, "C   梅簪与流苏", 25, GOLD, True)
    bar(im, 1583, 877, 445, 530, CARD)
    put(im, picture("C").crop((76, 82, 151, 143)), 1804, 1136, 5)
    im.save(ROOT / "palette.png")


if __name__ == "__main__":
    figures()
    faces()
    swatches()
