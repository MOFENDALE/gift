"""同一脚线、同一镜头。缩放始终读全 192 格；不用包围盒校准动作。"""

import csv
import sys
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent
sys.path.insert(1, str(root.parent))
from reference.board import frames, old, text
from v26.stage import floor, original, person, shadow


def sprite(im, percent=130):
    assert im.size == (192, 192)
    w = round(192 * percent / 100)
    return im.resize((w, w), 0)


def lineup(percent=130, all_three=False):
    a = floor()
    for file, x, y in [("mom/B", 323, 390), ("kid/B", 426, 407)] + (
        [("elder/stand", 779, 383)] if all_three else []
    ):
        person(a, Image.open(root / (file + ".png")), x, y)
    p = sprite(original("stand"), percent)
    x, y = (601 if all_three else 591), 397
    shadow(a, x, y, round(71 * percent / 100))
    a.paste(p, (x - p.width // 2, y - round(190 * p.width / 192)), p)
    return a


def board():
    a = Image.new("RGB", (1840, 1300), "#242339")
    text(a, 54, 30, "衣暖人间   /   头身试装", 42)
    text(a, 970, 55, "同一镜头   ·   身高不含髻量头身，画面保留发饰   ·   2×", 24)
    for j, (title, files) in enumerate(
        [
            ("林晚娘   /   240", ["../v26/lin/B", "mom/A", "mom/B", "mom/C"]),
            ("阿禾   /   154", ["../v26/he/stand", "kid/A", "kid/B", "kid/C"]),
            ("沈阿婆   /   222", ["../v26/shen/stand", "elder/stand"]),
        ]
    ):
        for i, file in enumerate(files):
            p = Image.open(root / (file + ".png"))
            p = p.crop(p.getbbox())
            p = p.resize((p.width * 2, p.height * 2), 0)
            x = (153 + 300 * i) if j < 2 else 1380 + i * 286
            y = [633, 1155, 873][j]
            a.paste(p, (x - p.width // 2, y - p.height), p)
            text(
                a,
                x - 95,
                y + 23,
                (
                    ["V2.6   6.5", "A   5.5", "B   5.0", "C   4.5"],
                    ["V2.6   4.35", "A   3.2", "B   3.5", "C   3.8"],
                    ["V2.6", "V2.7   4.29"],
                )[j][i],
                28,
            )
        text(a, [55, 55, 1300][j], [104, 766, 297][j], title, 25, "#94d5c4")
    a.save(root / "ratios.png")
    a = Image.new("RGB", (1920, 1620), "#242339")
    for i, n in enumerate([100, 120, 130, 140, 150]):
        p = sprite(original("stand"), n)
        b = p.getbbox()
        x, y = i % 2 * 960, i // 2 * 540
        a.paste(lineup(n), (x, y))
        text(a, x + 48, y + 463, f"{n}%     /     F180   ·   {b[3] - b[1]} px", 29)
    text(a, 1030, 1220, "醒狮有多高？", 46)
    text(a, 1030, 1320, "不换站姿，不改原图。人狮均以地面为锚。", 29)
    text(
        a,
        1030,
        1380,
        "林晚娘 240   /   阿禾 154   /   狮子按原格等比放大",
        26,
        "#94d5c4",
    )
    a.save(root / "sizes.png")
    lineup(all_three=True).save(root / "world.png")


def index():
    names = {
        0: "空",
        90: "走入",
        160: "收步",
        180: "站定",
        192: "看球",
        207: "抬掌",
        220: "蓄势",
        229: "蹬出",
        238: "触地",
        243: "压肩",
        252: "转面",
        265: "闭眼",
        275: "听声",
        282: "回头",
        296: "歪头",
        317: "仰望",
        335: "眨眼",
        345: "收势",
    }
    with (root / "lion/original.csv").open("w", encoding="utf8", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["frame", "event", "page", "cell", "dx", "dy", "hold"])
        for i, d in enumerate(frames):
            w.writerow(
                [
                    i,
                    names[max(f for f in names if f <= i)],
                    *(d or [""] * 4),
                    int(bool(d and d == frames[i - 1])),
                ]
            )
    assert (
        sum(bool(d) for d in frames) == 270
        and len({tuple(d[:2]) for d in frames if d}) == 200
    )
    a = Image.new("RGB", (1360, 936), "#242339")
    for i, f in enumerate(list(names)[1:] + [359]):
        p = old(f)
        x, y = 17 + i % 6 * 224, 12 + i // 6 * 296
        a.paste(p, (x, y), p)
        text(a, x + 7, y + 218, f"F{f}   " + names.get(f, "停"), 22)
    a.save(root / "lion/original.png")


if __name__ == "__main__":
    board()
    index()
