"""Render V5.6 paw studies from the live world-space drawing functions."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import score  # isort: skip
import body56

PAPER = (255, 248, 237)
RED = "#9d2d21"
INK = "#562a20"
GOLD = "#a76b32"
GREEN = "#296951"


def crop(t, leg):
    p = score.pose(t)
    if leg is None:
        im = np.full((720, 1280, 3), PAPER, np.uint8)
        for i in range(3):
            body56.legs(im, p, i)
        body56.trunk(im, p)
        body56.legs(im, p, 3)
        y, x = np.nonzero((im != PAPER).any(axis=2))
        source = Image.fromarray(im).crop(
            (int(x.min()), int(y.min()), int(x.max() + 1), int(y.max() + 1))
        )
        source.thumbnail((531, 316), Image.Resampling.LANCZOS)
        return source
    # Match the original two samples per unit before cropping the wrist window.
    im = np.full((1440, 2560, 3), PAPER, np.uint8)
    body56.legs(im, p, leg)
    x, y = np.rint(2 * p.feet[leg][0]).astype(int)
    return (
        Image.fromarray(im)
        .crop((x - 228, y - 364, x + 228, y + 38))
        .resize((440, 388), Image.Resampling.LANCZOS)
    )


def board():
    cv.setNumThreads(1)
    out = Image.new("RGB", (2400, 3260), "#f8ead5")
    d = ImageDraw.Draw(out)

    def text(x, y, label, size, col=INK, kai=False, anchor="lm"):
        font = ImageFont.truetype("simkai.ttf" if kai else "msyh.ttc", size)
        d.text((x, y), label, font=font, fill=col, anchor=anchor)

    d.rectangle((60, 60, 73, 160), fill=RED)
    text(104, 109, "金绣   掌步", 79, RED, True)
    text(704, 118, "前掌试探，后趾蹬地。四掌先后落稳，再低身行礼。", 36)
    text(2330, 118, "平安镇   /   伍·陆", 33, GOLD, anchor="rm")
    d.line((60, 190, 2340, 190), GOLD, 3)
    rows = [
        (
            "侧跑换掌",
            "近前掌",
            "趾尖最后离地，腕曲时中趾内扣，腕展开才向前送。",
            3,
            [(64, "推地"), (67, "收趾"), (71, "送掌"), (74, "初触"), (76, "压开")],
        ),
        (
            "伸掌试信",
            "近前掌",
            "先垂趾，再向外翻腕。主垫先露出暗边，三枚趾垫依次转向人。",
            3,
            [(232, "悬腕"), (237, "露垫"), (243, "翻掌"), (250, "回扣"), (261, "轻放")],
        ),
        (
            "蹬地腾起",
            "近后掌",
            "后缘收起，趾端推地。飞节折回身下，掌底短暂露出。",
            2,
            [(302, "蓄力"), (310, "提跟"), (312, "趾撑"), (318, "屈跗"), (326, "收掌")],
        ),
        (
            "落地接重",
            "四掌分看",
            "前掌先落，后掌补稳。腕毛压向两侧，肘和肩接住余重。",
            None,
            [
                (332, "远前"),
                (335, "近前"),
                (339, "远后"),
                (342, "近后"),
                (346, "近前缓冲"),
            ],
        ),
    ]
    for j, (title, which, description, leg, shots) in enumerate(rows):
        y = 224 + j * 599
        text(64, y + 45, f"{j + 1:02d}", 36, GOLD)
        text(145, y + 41, title, 54, RED, True)
        text(425, y + 44, which, 32, GOLD)
        text(736, y + 44, description, 32)
        for k, (t, tag) in enumerate(shots):
            i = leg if leg is not None else (1, 3, 0, 2, 3)[k]
            x = 60 + 460 * k
            top = y + 96
            d.rectangle((x, top, x + 439, top + 467), fill=PAPER)
            out.paste(crop(t, i), (x, top))
            cx = x + 31
            cy = top + 427
            contact = not score.pose(t).feet[i][1]
            d.ellipse(
                (cx - 8, cy - 8, cx + 8, cy + 8),
                fill=GREEN if contact else PAPER,
                outline=GREEN if contact else GOLD,
                width=3,
            )
            text(x + 56, cy, f"F{t:03d}", 30, INK)
            text(x + 411, cy, tag, 32, RED, anchor="rm")
    y = 2620
    text(64, y + 45, "05", 36, GOLD)
    text(145, y + 41, "衔信与答礼", 54, RED, True)
    text(736, y + 44, "去头看换撑。近前掌先接重，远前掌迈过，再错步低拜。", 32)
    for k, (t, tag) in enumerate(
        [(401, "近前落"), (412, "远前迈"), (478, "递信"), (522, "低拜")]
    ):
        x = 60 + k * 575
        d.rectangle((x, y + 96, x + 554, y + 509), fill=PAPER)
        part = crop(t, None)
        out.paste(
            part, (x + (555 - part.width) // 2, y + 110 + (316 - part.height) // 2)
        )
        text(x + 30, y + 467, f"F{t:03d}", 30)
        text(x + 524, y + 467, tag, 32, RED, anchor="rm")
    d.line((60, 3163, 2340, 3163), GOLD, 2)
    text(67, 3211, "实心为承重，空心为离地。各窗跟随掌底取景。", 30)
    text(
        2333,
        3211,
        "金狮迎岁    /    30 帧每秒    /    帧号从 0 起",
        29,
        GOLD,
        anchor="rm",
    )
    return out


if __name__ == "__main__":
    board().save(ROOT / "paws.jpg", quality=96, subsampling=0)
