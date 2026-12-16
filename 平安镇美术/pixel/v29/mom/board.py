"""图板直接取出片格，不对比图层做平滑重采样。"""

import sys
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .draft import volume
from .paint import actor
from .pose import bridge, compass, turn

HERE = Path(__file__).parent
INK = "#232639"
PEARL = "#FCEBC8"
GREEN = "#87D5C5"
QUIET = "#B9C4D7"
RED = "#FC9E78"
GOLD = "#E9C991"
W = 2256


@cache
def font(size):
    return ImageFont.truetype("msyhbd.ttc" if size >= 34 else "msyh.ttc", size)


def label(a, x, y, text, size=24, color=QUIET, anchor="lm"):
    ImageDraw.Draw(a).text((x, y), text, font=font(size), fill=color, anchor=anchor)


def header(height, title, desc, num):
    a = Image.new("RGB", (W, height), INK)
    d = ImageDraw.Draw(a)
    d.rectangle((58, 53, 70, 139), RED)
    label(a, 98, 83, title, 54, PEARL)
    label(a, 100, 145, desc, 26)
    label(
        a,
        W - 52,
        82,
        f"回灯渡    /    林晚娘     ·     {num}     /     03",
        29,
        GREEN,
        "rm",
    )
    return a


def line(a, y, text, detail):
    ImageDraw.Draw(a).line((54, y - 35, W - 54, y - 35), "#515369", 2)
    label(a, 55, y, text, 32, GREEN)
    label(a, W - 55, y, detail, 24, QUIET, "rm")


def place(a, b, x, y, zoom):
    original = b
    b = b.resize((b.width * zoom, b.height * zoom), 0)
    dx = x - b.width // 2
    assert dx >= 0 and dx + b.width <= W and y + b.height <= a.height
    a.paste(b, (dx, y), b)
    # 每格回读一个采样点，确认原粒实色无损。
    out = a.crop((dx, y, dx + b.width, y + b.height)).resize(original.size, 0)
    check = Image.new("RGB", original.size)
    check.paste(out, mask=original.getchannel("A"))
    ref = Image.new("RGB", original.size)
    ref.paste(original, mask=original.getchannel("A"))
    assert check.tobytes() == ref.tobytes()


def crop(a, p):
    x, y = p.root
    return a.crop((x - 88, y - 252, x + 88, y + 12))


def study():
    a = header(
        2090,
        "冬青袄的八个方向",
        "珊瑚线连颅、颈、上下胸、腰与盆。冷紫是远侧，杏色是近侧；金点是关节和支点。",
        "01",
    )
    line(
        a,
        224,
        "八向  /  体积与着装",
        "每向左为体积稿原粒，右为两倍着装。注意簪花、耳坠、右衽和后背绣枝。",
    )
    for i, (angle, name) in enumerate(
        zip(
            [0, 45, 90, 135, 180, -135, -90, -45],
            ["正面", "右前", "朝右", "右后", "背面", "左后", "朝左", "左前"],
        )
    ):
        x = 318 + 540 * (i % 4)
        y = 265 + 578 * (i // 4)
        p = compass(angle)
        b = actor(p, (216, 330))
        if angle == 45:
            stand = Image.new("RGBA", (240, 256))
            stand.paste(b, (120 - p.root[0], 240 - p.root[1]))
            stand.save(HERE / "stand.png")
        place(a, crop(volume(p, (216, 330)), p), x - 146, y + 252, 1)
        place(a, crop(b, p), x + 70, y, 2)
        label(a, x, y + 538, f"{i + 1:02}     {name}", 28, GOLD, "mm")
    line(
        a,
        1471,
        "听见她叫我  /  连续俯身",
        "同一脚线对齐。F064 画面右脚承重，补步后腰背才弯下。",
    )
    for i, (f, txt) in enumerate(
        zip(
            [55, 64, 76, 87, 100, 180],
            ["孩子先停", "跟落接重", "盆往后送", "肩降肘折", "俯身对看", "顺指起身"],
        )
    ):
        x = 228 + 360 * i
        p = bridge(f)
        place(a, crop(volume(p, (960, 540)), p), x, 1491, 2)
        label(a, x, 2042, f"F{f:03}   {txt}", 26, PEARL, "mm")
    a.save(HERE / "board.png")


def frame(path, folder, f):
    with Image.open(path / folder / f"{f:03}.png") as img:
        return img.copy()


def strip(a, path, y, folder, times, titles):
    for i, (f, txt) in enumerate(zip(times, titles, strict=True)):
        x = 228 + i * 360
        if folder == "mom":
            p = bridge(f)
            b = frame(path, "grip", f)
            b.alpha_composite(frame(path, folder, f))
        else:
            p = turn(f)
            b = frame(path, folder, f)
        place(a, crop(b, p), x, y, 2)
        label(a, x, y + 544, f"F{f:03}    {txt}", 26, GOLD, "mm")


def keys(path):
    a = header(
        2740,
        "牵住、放开，再等一等",
        "30 帧／秒     00:00 — 00:17     ·     取同一连续镜头。合握单独压在袖下；只显示儿童手掌，不含儿童衣身。",
        "02",
    )
    for i, (title, note, times, names) in enumerate(
        [
            (
                "过桥  /  牵住",
                "童腕先提，肩和后脚依次跟上。",
                [0, 48, 58, 65, 72, 80],
                ["起步", "前脚过桥", "手先压", "一拉", "收步", "停稳"],
            ),
            (
                "对看  /  看向她指的地方",
                "低颏时露的不是正面眼。目光先动，锁骨与胸口随后转向狮子。",
                [100, 122, 155, 166, 180, 200],
                ["低头对视", "听她说", "眼先动", "转面", "看定", "笑意"],
            ),
            (
                "让她靠近  /  守在身后",
                "孩子蹲下时只浅俯，再一手托一手，随呼吸收起。",
                [278, 307, 350, 380, 428, 480],
                ["收近", "指腹分开", "随她看", "轻俯", "两手交叠", "笑开"],
            ),
        ]
    ):
        y = 224 + i * 644
        line(a, y, title, note)
        strip(a, path, y + 30, "mom", times, names)
    line(
        a,
        2160,
        "袖下看手  /  从松开到交叠",
        "共握和松开，各取四倍原格。下排看两腕回身，近手在上。",
    )
    for i, f in enumerate([65, 292, 299, 302, 304, 307, 315, 320, 397, 411, 422, 428]):
        x = 228 + (i % 6) * 360
        y = 2204 + (i // 6) * 255
        p = bridge(f)
        u, v = p.legs[0].wrist
        b = frame(path, "grip", f)
        b.alpha_composite(frame(path, "mom", f))
        if f >= 397:
            u, v = (u + p.legs[1].wrist[0]) // 2, (v + p.legs[1].wrist[1]) // 2
        if f == 397:
            place(a, b.crop((u - 56, v - 30, u + 56, v + 36)), x, y, 3)
            label(a, x, y + 223, "F397   ×3", 22, GOLD, "mm")
            continue
        place(a, b.crop((u - 41, v - 21, u + 43, v + 29)), x, y, 4)
        label(a, x, y + 223, f"F{f:03}", 22, GOLD, "mm")
    a.save(HERE / "keys.png")


def moves(path):
    a = header(
        2430,
        "回身时，先看见她",
        "动作窗     480 × 360     /     30 帧／秒     /     8 秒     ·     以下按根节点对齐。脚的真实落点看最下方场地轨迹。",
        "03",
    )
    for j, (title, times, names) in enumerate(
        [
            (
                "从正面起步，过身向右",
                [0, 14, 31, 46, 61, 76],
                ["待机", "头先转", "朝右", "横行", "胸口转近", "斜近"],
            ),
            (
                "从正面转向背面",
                [91, 105, 119, 132, 146, 162],
                ["换撑", "看左", "转左肩", "后侧", "背向", "斜远"],
            ),
            (
                "回头，点头，侧让",
                [168, 182, 193, 204, 221, 239],
                ["回看", "肩跟", "收步", "低头", "侧让", "停稳"],
            ),
        ]
    ):
        y = 224 + j * 642
        line(a, y, title, f"原格 × 2    /    F{times[0]:03} — {times[-1]:03}")
        strip(a, path, y + 30, "momTurn", times, names)
    line(
        a,
        2150,
        "脚步落点  /  同一世界坐标",
        "横轴向右，纵轴向下。两色分别记录演员左右脚，标注为着地帧。",
    )
    d = ImageDraw.Draw(a)
    for j, color in enumerate((GREEN, RED)):
        prev = None
        for f in range(240):
            z = turn(f).legs[j].foot
            if z.lift or (z.x, z.y) == prev:
                continue

            def xy(x, y):
                return 126 + (x - 55) * 10, 2280 + (y - 300) * 2

            at = xy(z.x, z.y)
            if prev:
                d.line([xy(*prev), at], color, 2)
            x, y = at
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=color)
            label(
                a,
                x + ({61: -23, 210: -36, 178: 9, 132: -14, 105: 12}.get(f, 0)),
                y + ({210: -50, 105: 52}.get(f, -22 if not j else 26)),
                f"{f:03}",
                20,
                color,
                "mm",
            )
            prev = z.x, z.y
    a.save(HERE / "turn.png")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    study()
    keys(out)
    moves(out)
