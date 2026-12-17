"""两板直接读透明导出；保持世界窗、像素倍率、轨道三者可核对。"""

import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from v29.mom.board import GOLD, GREEN, INK, PEARL, QUIET, RED, W, label, line, place

from . import HERE


def page(title, sub, height):
    a = Image.new("RGB", (W, height), INK)
    label(a, 54, 74, title, 51, PEARL)
    label(a, 55, 145, sub, 27)
    label(a, W - 53, 78, "回灯渡   /   林晚娘      V3.0", 29, GREEN, "rm")
    return a


def text(a, x, y, word, color=QUIET):
    label(a, x, y, word, 24, color, "mm")


def read(root, k, f):
    with Image.open(root / k / f"{f:03}.png") as im:
        return im.convert("RGBA")


def data(stem):
    with (HERE / (stem + ".csv")).open() as fp:
        return list(csv.DictReader(fp))


def compare(root):
    a = page(
        "落格之前   /   一次低头的七帧",
        "同一世界窗 · 头肩局部 3×   /   不跟头裁切，不做跨帧平滑。图下为头心世界横坐标（原格）。",
        1950,
    )
    records = data("compare")
    raw = data("float")
    for i, (k, caption, detail, color) in enumerate(
        [
            ("momOld", "01    原稿", "腰 → 胸 → 颈逐节取整；F252 跨过换面门槛。", RED),
            ("mom", "02    修订", "连续求解后各关节独立落格；斜侧看向阿禾。", GREEN),
        ]
    ):
        y = 234 + 434 * i
        line(a, y, caption, detail)
        for j, f in enumerate(range(249, 256)):
            x = 197 + 310 * j
            b = read(root, k, f).crop((312, 160, 410, 254))
            place(a, b, x, y + 42, 3)
            text(
                a,
                x,
                y + 357,
                f"F{f}     ·     " + records[i * 510 + f]["skullX"],
                color,
            )
    line(
        a,
        1102,
        "03    传递路径",
        "横向同标尺   /   红：旧格    绿：新格    金：新稿落格前",
    )
    d = ImageDraw.Draw(a)
    for i, (key, caption) in enumerate(
        [("waistX", "腰"), ("collarX", "锁骨"), ("skullX", "头心")]
    ):
        x = 65 + 728 * i
        label(a, x, 1172, caption, 28, PEARL)
        series = [
            [float(r[key]) for r in rows[249:256]]
            for rows in (records, records[510:], raw)
        ]
        base = max(map(max, series))
        for n in range(4):
            y = 1230 + n * 54
            d.line((x + 70, y, x + 652, y), "#41465B")
            text(a, x + 30, y, str(int(base) - n))
        for vs, col in zip(series, (RED, GREEN, GOLD)):
            pts = [
                (x + 84 + 91 * j, round(1230 + (base - v) * 54))
                for j, v in enumerate(vs)
            ]
            d.line(pts, col, 4 if col != GOLD else 2)
            for xx, yy in pts:
                d.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), col)
        for j in range(7):
            text(a, x + 84 + 91 * j, 1440, str(j + 249))
    line(
        a,
        1542,
        "04    全段复查",
        "510 帧   /   相邻两步方向相反的次数，含主动换向；不作审美评分。",
    )
    stats = data("audit")
    for i, (name, caption) in enumerate(
        [
            ("collarX", "锁骨 X"),
            ("skullX", "头心 X"),
            ("skullY", "头心 Y"),
            ("eyeX", "近眼 X"),
            ("nearshoulderX", "近肩 X"),
            ("nearwristX", "近腕 X"),
            ("nearCuffX", "近袖 X"),
            ("buckleX", "腰扣 X"),
        ]
    ):
        x = 62 + i % 4 * 545
        y = 1635 + i // 4 * 104
        old, new = [r["turns"] for r in stats if r["track"] == name]
        label(a, x, y, caption, 27, PEARL)
        label(a, x + 200, y, f"{old}  →  {new}", 34, GREEN)
    label(
        a,
        61,
        1875,
        "近眼按字模定位。转向换面、呼吸、抬脚与袖缘仍有局部回挑；对应帧见 audit.csv。",
        26,
        GOLD,
    )
    return a


def greeting(root):
    a = page(
        "看见阿禾   /   半步招呼",
        "独立表演   ·   5 秒   /   每秒 30 格   /   全身 2×，左手与袖口 3×，不含地影。",
        2190,
    )
    times = [
        (0, "站定"),
        (14, "眼先落"),
        (30, "提跟"),
        (43, "半步落"),
        (55, "起肘"),
        (63, "翻腕"),
        (77, "亮掌"),
        (90, "轻勾"),
        (101, "再展"),
        (119, "落臂"),
        (134, "松肩"),
        (149, "微笑"),
    ]
    for j, (f, desc) in enumerate(times):
        x = 228 + j % 6 * 360
        y = 214 + j // 6 * 605
        b = read(root, "adult", f)
        box = (176, 0, 356, 260)
        assert (
            b.crop(box).getchannel("A").histogram()[255]
            == b.getchannel("A").histogram()[255]
        )
        place(a, b.crop(box), x, y, 2)
        text(a, x, y + 550, f"F{f:03}   {desc}", PEARL)
    line(
        a,
        1470,
        "演员左手   /   拇指在画左，朝脸",
        "以腕定位，仅用于核对指形。   F063、119 肘部内收，给孩子发髻留空。",
    )
    rows = data("adult")
    for i, f in enumerate((59, 63, 67, 71, 74, 77, 80, 84, 88, 90, 94, 101, 114, 119)):
        r = rows[f]
        x, y = int(r["mx"]), int(r["my"])
        xx = 198 + 310 * (i % 7)
        yy = 1525 + 300 * (i // 7)
        b = read(root, "adult", f).crop((x - 42, y - 35, x + 40, y + 39))
        place(a, b, xx, yy, 3)
        text(a, xx, yy + 253, f"F{f:03}   {r['palm']}", GOLD)
    return a


if __name__ == "__main__":
    for fn, name in [(compare, "board"), (greeting, "greet")]:
        sheet = fn(Path(sys.argv[1]))
        path = HERE / (name + ".png")
        if "check" not in sys.argv:
            sheet.save(path)
        with Image.open(path) as loaded:
            assert sheet.tobytes() == loaded.tobytes()
        print(name, sheet.size)
