"""四板取自母版、透明片和握组；局部触摸仅铺狮子底图，不加合成前景毛。"""

import csv
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from mom.board import GOLD, GREEN, INK, PEARL, RED, W, label, line, place

from .acting import cheeks, pose
from .timing import RELEASE
from .turn import arrange

HERE = Path(__file__).parent


def header(n, h, title, sub):
    a = Image.new("RGB", (W, h), INK)
    ImageDraw.Draw(a).rectangle((58, 53, 70, 139), RED)
    label(a, 98, 83, title, 54, PEARL)
    label(a, 100, 145, sub, 26)
    label(
        a,
        W - 52,
        82,
        f"回灯渡    /    阿禾     ·     0{n}     /     04",
        29,
        GREEN,
        "rm",
    )
    return a


def read(work, key, f):
    with Image.open(work / key / f"{f:03}.png") as a:
        return a.copy()


def cell(a, b, y, i, caption, z=2, n=6):
    x = W * (2 * i + 1) // (2 * n)
    place(a, b, x, y, z)
    label(a, x, y + b.height * z + 24, caption, 25, GOLD, "mm")


def angles(work):
    a = header(
        1,
        2650,
        "两朵梅花，跟着阿禾转",
        "上两排为同一身量的八向站姿  ·  下两排取八秒试演，保留行进中的肩线、鞋尖与偏头。",
    )
    with Image.open(HERE / "turns.png") as raw:
        for j in range(2):
            y = 237 + j * 665
            line(
                a,
                y,
                ["01    /    朝右转身", "02    /    从身后绕回"][j],
                "一格 240 × 256    ·    原粒取窗  3×",
            )
            for i in range(4):
                x = 240 * i + 120
                top = j * 256 + 74
                b = raw.crop((x - 72, top, x + 72, top + 178))
                cell(
                    a,
                    b,
                    y + 36,
                    i,
                    ["正面", "右前", "右侧", "右后", "背面", "左后", "左侧", "左前"][
                        4 * j + i
                    ],
                    3,
                    4,
                )
    for j, (title, fs, notes) in enumerate(
        [
            (
                "03    /    眼先走，鞋尖跟上",
                [0, 30, 60, 91, 105, 109],
                "待机 横走 斜近 换脚 侧望 掩颊",
            ),
            (
                "04    /    让开一步",
                [120, 140, 152, 170, 206, 223],
                "左后 背向 回头 斜远 低头 侧让",
            ),
        ]
    ):
        y = 1574 + j * 530
        line(a, y, title, "30 fps    ·    480 × 360    ·    原粒取窗  2×")
        for i, (f, desc) in enumerate(zip(fs, notes.split())):
            p = arrange(f)
            x = p.x
            y0 = p.y
            b = read(work, "kidTurn", f).crop((x - 89, y0 - 174, x + 89, y0 + 24))
            cell(a, b, y + 34, i, f"F{f:03}   {desc}")
    a.save(HERE / "board.png")


BEATS = [
    (
        "碎步与急停",
        "目光先探出去，承重足留在原地；先刹住，再拉高合握。",
        [0, 12, 38, 41, 55, 66],
        "起步 过脚 趋近 发现 刹步 拉起",
    ),
    (
        "侧望与指向",
        "先向母亲仰视，再沿桥面转回。食指落定后屈肘，抬起的肩慢慢下来。",
        [100, 126, 145, 174, 193, 200],
        "仰望 转正 指远 屈肘 收指 笑开",
    ),
    (
        "退半步，再靠近",
        "低头找球，缩肩靠紧。松开后，先迈很小的一步。",
        [257, 278, 307, 318, 327, 347],
        "低看 躲近 松开 试步 摆臂 停稳",
    ),
    (
        "把手等在那儿",
        "髋向后，膝向前。一只手扶膝，一只手顺着狮颊的方向让。",
        [365, 390, 415, 430, 445, 486],
        "下蹲 停掌 让力 轻抚 再贴 望母",
    ),
]


def bridge(work, base):
    a = (
        header(
            2,
            2290,
            "半蹲前，先找稳两只脚",
            "近暖远冷，蓝线串过锁骨与肩胛；橘线从头颈穿过胸、腰、骨盆，接近支撑侧。金线标着地。",
        )
        if base
        else header(
            3,
            2290,
            "从牵手到伸手",
            "与体块板逐格同窗  ·  F308 以前带共握，不含母亲身体。接触段单看阿禾，不铺狮子。",
        )
    )
    for j, (title, desc, fs, notes) in enumerate(BEATS):
        y = 236 + j * 515
        line(a, y, f"0{j + 1}    /    {title}", desc)
        for i, (f, cn) in enumerate(zip(fs, notes.split())):
            p = pose(f)
            im = read(work, "baseKid" if base else "kid", f)
            if not base and f < RELEASE:
                im = Image.alpha_composite(read(work, "grip", f), im)
            b = im.crop((p.x - 89, p.y - 174, p.x + 89, p.y + 10))
            assert b.getbbox()[0] > 0 and b.getbbox()[2] < b.width, (f, b.getbbox())
            cell(a, b, y + 38, i, f"F{f:03}   {cn}")
    a.save(HERE / ("body.png" if base else "keys.png"))


def details(work):
    a = header(
        4,
        2130,
        "指腹让了一点，笑意就出来了",
        "演员原片取样  ·  末两行以狮子为底，未压前景绒束。掌下小字标示手腕的场景横坐标。",
    )
    with (HERE.parent / "lion/track.csv").open(encoding="utf8") as file:
        lion = list(csv.DictReader(file))
    targets = cheeks()
    index = ((np.arange(250) + 0.5) * 192 / 250).astype(int)
    for j, (title, desc, fs, notes) in enumerate(
        [
            (
                "六种心情",
                "瞳、睑与嘴角    ·    5×",
                [41, 145, 100, 281, 393, 430],
                "好奇 兴奋 期待 害羞 鼓勇 开心",
            ),
            (
                "先抬肘，后开指",
                "从握到指，再把指头收回掌心    ·    4×",
                [129, 136, 145, 174, 184, 200],
                "握拳 露指 指远 退肘 卷回 收拢",
            ),
            (
                "第一回，等它靠过来",
                "探一下，往回缩，等脸颊自己贴上来    ·    5×",
                [381, 385, 390, 399, 407, 415],
                "探 犹豫 等 初触 迎 让",
            ),
            (
                "第二回，顺毛再离开",
                "从指腹滑向掌侧，掌根随力退，肘跟着收    ·    5×",
                [430, 437, 443, 449, 461, 468],
                "轻抚 迎 让 顺毛 松开 离开",
            ),
        ]
    ):
        y = 236 + j * 475
        line(a, y, f"0{j + 1}    /    {title}", desc)
        for i, (f, cn) in enumerate(zip(fs, notes.split())):
            p = pose(f, targets)
            im = read(work, "kid", f)
            caption = f"F{f:03}   {cn}"
            if j == 0:
                x = p.x + p.hx
                y0 = p.y - 240 + p.hy + 114
                b = im.crop((x - 34, y0 - 32, x + 34, y0 + 32))
            elif j == 1:
                x = p.x + p.wrist[0]
                y0 = p.y - 240 + p.wrist[1]
                b = im.crop((x - 52, y0 - 36, x + 33, y0 + 44))
            else:
                row = lion[f]
                mat = Image.new("RGBA", im.size)
                mat.paste(
                    Image.fromarray(
                        np.asarray(read(work, "lion", f))[index[:, None], index]
                    ),
                    (int(row["x"]) - 125, int(row["y"]) - 247),
                )
                b = Image.alpha_composite(mat, im).crop((544, 286, 612, 350))
                caption += f"   x{p.x + p.wrist[0]}"
            cell(a, b, y + 36, i, caption, 4 if j == 1 else 5)
    a.save(HERE / "expressions.png")


if __name__ == "__main__":
    work = Path(sys.argv[1])
    angles(work)
    bridge(work, True)
    bridge(work, False)
    details(work)
