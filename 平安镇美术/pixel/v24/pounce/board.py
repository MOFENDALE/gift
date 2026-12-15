"""核对放映格与足迹，并从已解码的原格排版。"""

import csv
import hashlib
import sys
from pathlib import Path
from PIL import Image
from pounce import HERE, BASE, header, poses, feet
from face import C
from plates import text, panel, paste, GOLD, COOL, SKY


def verify(out):
    digest = hashlib.sha256()
    unique = set()
    palette = {(*rgb, 255) for rgb in C} | {(0, 0, 0, 0)}
    with (HERE / "exposure.csv").open() as sheet:
        title, *rows = csv.reader(sheet)
    assert title == header and len(rows) == 240
    for f, r in enumerate(rows):
        assert list(map(int, r)) == [f, f, 1, *poses[f]]
        with Image.open(out / f"{f:03}.png") as im:
            assert im.mode == "RGBA" and im.size == (480, 480)
            a = im.getchannel("A")
            colors = im.getcolors()
            assert colors and all(c in palette for _, c in colors), f
            left, t, right, bottom = im.getbbox()
            assert left > 0 and t > 0 and right < 480 and bottom <= 477, (f, im.getbbox())
            for x, y, h in feet(f):
                assert a.getpixel((x, y)) == 255, (f, x, y, h)
            if f >= 146:
                x = 352 - (448 + 2 * poses[f][0])
                assert a.crop((x, 476, x + 46, 477)).getextrema() == (255, 255), f
            raw = im.tobytes()
            if f == 0:
                assert Image.open(HERE / "stand.png").tobytes() == raw
            digest.update(raw)
            unique.add(hashlib.sha256(raw).digest())
    print(len(unique), "distinct cels; RGBA SHA256:", digest.hexdigest())


KEYS = [
    (0, "起势"),
    (12, "眨眼 · 压实"),
    (34, "竖耳"),
    (40, "循声落眼"),
    (54, "低头看球"),
    (71, "叩口"),
    (84, "翻掌试探"),
    (101, "撤腕站回"),
    (132, "伏身蓄力"),
    (138, "后掌蹬出"),
    (141, "四足腾空"),
    (145, "探爪扑空"),
    (146, "近前掌接重"),
    (148, "远前掌落地"),
    (151, "压肩 · 闭眼"),
    (158, "回弹睁眼"),
    (170, "眼珠偷瞄"),
    (192, "惊眨"),
    (198, "转面近半"),
    (202, "被发现了"),
    (210, "难为情地笑"),
    (217, "先移开目光"),
    (220, "侧头收步"),
    (239, "站稳再看"),
]


def boards(out):
    a = panel(
        2100,
        3520,
        "小狮子与绣球   /   一步扑空",
        "动作原格     480 × 480     /     30 帧每秒     /     F000 – 239     ·     不含球、地影和场景位移",
    )
    for i, (f, name) in enumerate(KEYS):
        x, y = 60 + i % 4 * 500, 170 + i // 4 * 552
        a.paste(SKY, (x, y, x + 480, y + 480))
        paste(a, Image.open(out / f"{f:03}.png"), x, y)
        text(a, (x + 3, y + 509), f"F{f:03}", 24, GOLD)
        text(a, (x + 93, y + 509), name, 26)
    a.save(HERE / "board.png")

    atlas = Image.open(BASE / "cels.png")
    with (BASE / "exposure.csv").open() as sheet:
        ids = [int(r["cell"]) for r in csv.DictReader(sheet) for _ in range(int(r["hold"]))]
    groups = [
        ("转向观众   /   看左耳钱、角根和露齿宽度", [195, 197, 198, 199, 202]),
        ("笑着合眼   /   上帘压住瞳，下绒托起，睫尖朝外扫", [208, 209, 210, 212, 213]),
        ("移开目光   /   先看向球，再把脸转回去", [215, 217, 218, 219, 220]),
    ]
    a = panel(
        2100,
        2550,
        "同帧对照   /   角座不换，眼帘收放",
        "上排   V2.3.1 旧格最近邻 2 倍     /     下排   V2.4 原格 1 倍     ·     固定窗 x 0 – 383   y 64 – 391，不按包围框居中",
    )
    for j, (name, frames) in enumerate(groups):
        y = 238 + j * 774
        text(a, (58, y - 47), name, 30)
        text(a, (26, y + 164), "旧", 24, GOLD)
        text(a, (26, y + 502), "新", 24, COOL)
        for i, f in enumerate(frames):
            x = 72 + i * 394
            cx = ids[f] % 10 * 240
            cy = ids[f] // 10 * 240
            old = atlas.crop((cx, cy, cx + 240, cy + 240)).resize((480, 480), 0)
            for k, cell in enumerate((old, Image.open(out / f"{f:03}.png"))):
                ty = y + k * 338
                a.paste(SKY, (x, ty, x + 384, ty + 328))
                paste(a, cell.crop((0, 64, 384, 392)), x, ty)
                text(a, (x + 8, ty + 19), f"F{f:03}", 20, COOL if k else GOLD)
    a.save(HERE / "revision.png")

    a = panel(
        2100,
        1660,
        "细看受力   /   掌、肘、耳、睫",
        "原格最近邻 2 倍     ·     上两行跟随掌心，下两行固定取窗。完整动作请回放全景。",
    )
    for j, (name, frames) in enumerate(
        [
            ("卷趾   /   掌心由窄到宽，靠球的趾先翻出", [74, 77, 80, 84, 90]),
            ("接重   /   看袖口斜度、前摆折起和后面的三枚趾", [146, 148, 151, 154, 158]),
            ("耳根   /   扑下与回弹，尖顶和深色外沿一路可见", [146, 148, 151, 154, 158]),
            ("笑闭   /   下绒顶起，长束外扫，亮瞳从下缘回来", [207, 208, 210, 213, 214]),
        ]
    ):
        y = 235 + j * 365
        text(a, (58, y - 40), name, 28)
        for i, f in enumerate(frames):
            x = 60 + i * 400
            px, py, _ = feet(f)[0]
            u, v = [(px - 51, py - 127), (px - 49, py - 127), (136, 112), (167, 175)][j]
            crop = Image.open(out / f"{f:03}.png").crop((u, v, u + 194, v + 132))
            a.paste(SKY, (x, y, x + 388, y + 264))
            paste(a, crop, x, y, 2)
            text(a, (x + 3, y + 281), f"F{f:03}", 20, GOLD)
    a.save(HERE / "contact.png")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    verify(folder)
    boards(folder)
