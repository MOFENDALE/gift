"""Assemble inspection sheets from the two encoded masters."""

from pathlib import Path

import cv2 as cv
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PAPER = "#fff8ed"
RED = "#a12b21"
INK = "#51251b"
GOLD = "#c08b47"


def board(file, title, h, sub):
    im = Image.new("RGB", (2400, h), "#f8ead5")
    d = ImageDraw.Draw(im)

    def text(x, y, label, size=35, col=INK, kai=False):
        font = ImageFont.truetype("simkai.ttf" if kai else "msyh.ttc", size)
        d.text((x, y), label, font=font, fill=col, anchor="lm")

    d.rectangle((60, 65, 73, 159), fill=RED)
    text(104, 109, title, 76, RED, True)
    text(913, 119, sub, 33)
    text(2070, 117, "平安镇  /  伍·伍", 33, GOLD)
    d.line((60, 195, 2340, 195), GOLD, 3)

    def save():
        im.save(ROOT / file, quality=96, subsampling=0)

    return im, d, text, save


def read(name, wanted):
    video = cv.VideoCapture(str(ROOT / name))
    frames = {}
    for i in range(600):
        ok, frame = video.read()
        assert ok
        if i in wanted:
            frames[i] = Image.fromarray(cv.cvtColor(frame, cv.COLOR_BGR2RGB))
    assert not video.read()[0]
    video.release()
    return frames


def steps():
    rows = [
        ("自然走近", "前掌接重，后掌跟进", 379, 410, 441),
        ("碎步小跑", "收腕、蹬趾、换肩", 63, 76, 93),
        ("单掌探福", "后坐、探趾、收回", 224, 243, 251),
        ("左右转身", "侧向、迎面、再右转", 97, 142, 216),
        ("压低蓄势", "臀后收，胸腹下沉", 280, 294, 302),
        ("后掌扬身", "前趾离地，后掌推送", 305, 309, 312),
        ("腾跃取信", "收膝、抬胸、展掌", 315, 322, 330),
        ("四掌落地", "前掌先接，后掌补稳", 332, 339, 346),
        ("错步拜年", "前掌送出，髋部留后", 497, 522, 542),
    ]
    frames = read("lab.mp4", {f for line in rows for f in line[2:]})
    im, _, text, save = board(
        "steps.jpg", "步法九试", 3450, "上排远掌，下排近掌   ·   绿为支撑，橙为离地"
    )
    for i, (title, caption, *ids) in enumerate(rows):
        y = 225 + i * 355
        ImageDraw.Draw(im).rectangle((60, y, 2340, y + 337), fill=PAPER)
        text(94, y + 80, f"{i + 1:02d}   /   三姿", 30, GOLD)
        text(94, y + 166, title, 54, RED, True)
        text(94, y + 242, caption, 29)
        for j, f in enumerate(ids):
            x = 470 + j * 620
            im.paste(frames[f].resize((588, 331), Image.Resampling.LANCZOS), (x, y + 3))
            text(x + 10, y + 38, f"F{f:03d}", 25)
    save()


def story():
    poses = [
        (12, "循声"),
        (36, "认人"),
        (75, "出狮"),
        (125, "回正"),
        (151, "沉肩"),
        (165, "亮相"),
        (216, "见信"),
        (243, "探掌"),
        (302, "伏身"),
        (312, "蹬地"),
        (322, "取福"),
        (346, "缓冲"),
        (397, "送来"),
        (478, "放信"),
        (522, "拜年"),
        (579, "展福"),
    ]
    details = [
        (74, "侧向提腕", (392, 277, 821, 535)),
        (243, "前趾试探", (605, 163, 1078, 447)),
        (312, "后趾末蹬", (444, 270, 910, 550)),
        (322, "张口衔结", (685, 110, 1045, 326)),
        (332, "远前先着地", (564, 300, 1064, 600)),
        (346, "四足承重", (540, 300, 1040, 600)),
        (478, "送结至地", (602, 353, 1102, 653)),
        (522, "胸沉髋留", (338, 299, 968, 677)),
    ]
    frames = read("greet.mp4", {f for f, _ in poses} | {a[0] for a in details})
    im, _, text, save = board(
        "keys.jpg",
        "金狮迎岁，衔福入门",
        2110,
        "除夕一封信   ·   八幕十六姿   /   每秒三十格",
    )
    for i, (f, name) in enumerate(poses):
        x, y = 60 + (i % 4) * 575, 238 + i // 4 * 464
        pic = frames[f]
        im.paste(pic.resize((556, 313), Image.Resampling.LANCZOS), (x, y))
        text(x + 13, y + 374, f"F{f:03d}", 33, GOLD)
        text(x + 147, y + 372, name, 52, RED, True)
    save()
    im, _, text, save = board(
        "detail.jpg",
        "掌、颌与受力",
        3400,
        "从成片截取同一帧局部   ·   点按画册逐帧复查",
    )
    for i, (f, name, (l, t, r, b)) in enumerate(details):
        x, y = 60 + i % 2 * 1154, 228 + i // 2 * 788
        patch = frames[f].crop(tuple(round(v * 1.5) for v in (l, t, r, b)))
        im.paste(patch.resize((1126, 676), Image.Resampling.LANCZOS), (x, y))
        text(x + 9, y + 724, f"F{f:03d}", 35, GOLD)
        text(x + 170, y + 724, name, 48, RED, True)
    save()


if __name__ == "__main__":
    steps()
    story()
