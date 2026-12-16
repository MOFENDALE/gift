"""十二式双稿、旧新同腕窗。旧图由 b1b729f 的 V28 生成器只读重画。"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

from beckon import HERE, PIX
from PIL import Image, ImageDraw
from v28.palm.board import ALT, BG, CARD, GOLD, IVORY, JADE, label, paste
from v28.wave.act import frame as old_frame
from v29.palm import POSES, hand

# 大图均按原粒画，放大图只用于手型检查；铰接与合袖请看角色层。
STUDY = [
    ("自然放松", "晚娘", "relax", "tilt", "腕垂，指节放松", "前臂斜送，指尖内收"),
    ("牵住孩子", "晚娘与阿禾", "lead", "leadClose", "大掌半包住小手", "提腕，小指扣紧"),
    (
        "小手握指",
        "晚娘与阿禾",
        "cling",
        "clingSide",
        "从虎口穿入一指",
        "换侧，指肚反搭",
    ),
    ("指向远处", "阿禾", "pointFlat", "point", "食指沿视线平伸", "抬起指腹，余指蜷"),
    (
        "向小动物伸手",
        "阿禾",
        "test",
        "reach",
        "试探，拇指留在下方",
        "伸平手背，准备接触",
    ),
    (
        "掌心向下",
        "晚娘与沈阿婆",
        "down",
        "elderSide",
        "晚娘 · 指根有起伏",
        "阿婆 · 转侧，留关节折线",
    ),
    ("掌心向上", "晚娘", "upSide", "up", "平托，留出虎口", "上翻，露出掌丘"),
    ("轻抚", "阿禾", "stroke", "smooth", "落掌，指肚先贴住", "顺毛，末节放平"),
    ("被蹭", "阿禾", "rub", "rise", "腕背被顶起", "指根跟着上抬"),
    ("收手", "阿禾", "withdraw", "tuck", "食指慢半拍", "指腹收进掌心"),
    (
        "害羞，双手近胸",
        "阿禾",
        "shy",
        "shyHold",
        "手指相碰，手腕分开",
        "低头，把指尖藏起来",
    ),
    ("扶童肩", "沈阿婆", "guide", "cup", "从侧后护住肩头", "屈指，顺着肩弧落下"),
]


def study():
    for key in POSES:
        a = hand(key)
        m = a.getchannel("A")
        v = m.copy()
        assert len(m.getcolors()) == 2 and m.getpixel((40, 40)) == 255, key
        if key.startswith(("lead", "cling")):
            assert m.getpixel((58, 56)) == 255
        if key.startswith("shy"):
            assert m.getpixel((60, 40)) == 255
        ImageDraw.floodfill(m, (40, 40), 0)
        ImageDraw.floodfill(v, (0, 0), 255)
        assert not m.getbbox() and v.getextrema() == (255, 255), key
    sheet = Image.new("RGBA", (480, 320))
    im = Image.new("RGB", (2160, 2110), BG)
    d = ImageDraw.Draw(im)
    label(im, 56, 78, "手上的分寸", 66, GOLD, True)
    label(im, 490, 84, "三代人   /   十二式双稿", 34)
    label(im, 1550, 84, "腕心原格  80 × 80     ·     局部放大  9 倍", 25, JADE)
    for i, (name, who, k1, k2, n1, n2) in enumerate(STUDY):
        x, y = 48 + 692 * (i % 3), 156 + 458 * (i // 3)
        d.rectangle((x, y, x + 675, y + 440), fill=CARD if i % 2 == 0 else ALT)
        label(im, x + 32, y + 50, f"{i + 1:02}   {name}", 34, GOLD)
        label(im, x + 440, y + 50, who, 26, JADE)
        for j, (key, note) in enumerate(((k1, n1), (k2, n2))):
            a = hand(key)
            b = a.crop(a.getbbox())
            cx = x + 174 + j * 328
            paste(im, b, cx, y + 213, 9)
            paste(im, b, cx, y + 352, 1)
            label(im, cx - 12 * len(note), y + 399, note, 24, IVORY)
            sheet.paste(a, (80 * (2 * (i % 3) + j), 80 * (i // 3)))
    label(
        im,
        54,
        2040,
        "上图看指节，下面的小图看原粒。牵手两稿以成人腕为原点，童腕向右 18、向下 16。",
        28,
        JADE,
    )
    sheet.save(HERE / "atlas.png")
    im.save(HERE / "board.png")
    with Image.open(HERE / "atlas.png") as a:
        for i, row in enumerate(STUDY):
            for j, key in enumerate(row[2:4]):
                x, y = 80 * (2 * (i % 3) + j), 80 * (i // 3)
                assert a.crop((x, y, x + 80, y + 80)).tobytes() == hand(key).tobytes()


def table(path):
    with path.open(encoding="utf8") as file:
        return list(csv.DictReader(file))


def contact(work):
    old = table(PIX / "v28/wave/exposure.csv")
    new = table(HERE / "exposure.csv")
    assert len(new) == len(old) == 150
    for before, after in zip(old, new):
        assert all(
            before[k] == after[k]
            for k in before
            if k.endswith(("X", "Y", "plant")) and not k.startswith("tip")
        )
    page = Image.new("RGB", (2192, 4610), BG)
    d = ImageDraw.Draw(page)
    label(page, 48, 74, "晚娘招手", 62, GOLD, True)
    label(page, 390, 83, "晚娘举左手，亮掌时拇指朝画左、靠鼻侧。", 31)
    label(page, 1480, 85, "同帧、同腕心   /   逐帧 4 倍   /   30 帧每秒", 25, JADE)
    notes = [
        "送肘，垂指过平",
        "手背抬起，小指侧先转出",
        "画左露拇根，打开虎口",
        "画右小指先弯，食指最后扣进",
        "指节重新展开",
        "腕回弹，掌心换向",
        "拇指收进侧影",
        "落肘后指尖过平，F121 高于腕心 2 粒",
    ]
    for i, note in enumerate(notes):
        y = 150 + i * 544
        label(page, 50, y + 25, f"{i + 1:02}    {note}", 29, GOLD)
        label(page, 34, y + 173, "旧", 27)
        label(page, 34, y + 418, "新", 27, JADE)
        for j in range(8):
            f = 64 + i * 8 + j
            x = 86 + j * 260
            a, r = old_frame(f)
            b = Image.open(work / "wave" / f"{f:03}.png")
            wx, wy = r["far_wristX"], r["far_wristY"]
            for k, (im, rows) in enumerate(((a, old), (b, new))):
                assert sha256(im.tobytes()).hexdigest() == rows[f]["sha256"], f
                # 固定相对腕窗，保留完整掌尖和袖口。
                crop = im.crop((wx - 36, wy - 27, wx + 28, wy + 33))
                top = y + 51 + 244 * k
                d.rectangle((x, top, x + 255, top + 239), fill=(CARD, ALT)[j % 2])
                paste(page, crop, x + 128, top + 120, 4)
                if f in (75, 76, 80, 86, 93, 94, 122):
                    d.line((x, top, x + 255, top), GOLD, 3)
                label(
                    page,
                    x + 178 if 64 <= f <= 71 or f >= 120 else x + 10,
                    top + 20,
                    f"F{f:03}",
                    19,
                    GOLD if k == 0 else JADE,
                )
    label(
        page,
        50,
        4554,
        "金线标出旧版复核帧。上排 V2.8，下排 V2.9；取透明角色层，未加脚影。",
        28,
        JADE,
    )
    page.save(HERE / "contact.png")


if __name__ == "__main__":
    study()
    if len(sys.argv) > 1:
        contact(Path(sys.argv[1]))
