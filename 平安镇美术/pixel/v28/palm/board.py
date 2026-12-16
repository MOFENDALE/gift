"""从手稿及已烘的透明角色层取样，不重绘角色或改变握点。"""

import csv
import sys
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from palm import child_wrist, grip, hand

POSES = [
    ("relax", "下垂", "指尖错落，腕背顺势放松"),
    ("half", "半握", "指腹内扣，留出拇根"),
    ("palm", "掌前", "左手掌心向人，拇在画右"),
    ("back", "背前", "左手手背向人，拇在画左"),
    ("side", "侧掌", "左掌侧立，右缘收拇"),
    ("lift", "抬手", "腕先起，指组斜向外"),
    ("beckon", "招手", "左掌招近，拇留画右"),
    ("point", "食指", "阿禾  /  指腹圆，余指蜷"),
    ("hold", "成人牵手", "母掌托底，拇压小手"),
    ("held", "被牵小手", "阿禾  /  小指回扣大掌"),
    ("offer", "松开", "拇先松，末指再放开"),
    ("fist", "轻拳", "左拳松握，拇从右侧横搭"),
    ("together", "双手身前", "一掌承托，一掌轻搭"),
    ("elder", "老人招近", "阿婆左掌，拇在画右"),
    ("guard", "扶孩肩", "掌根贴肩，四指沿弧落下"),
]
BG, CARD, ALT = "#171d30", "#252d43", "#21293d"
IVORY, JADE, GOLD = "#fff0d1", "#92cec7", "#efba80"


@lru_cache(None)
def font(size, title):
    return ImageFont.truetype("simkai.ttf" if title else "msyh.ttc", size)


def label(im, x, y, text, size=26, color=IVORY, title=False):
    ImageDraw.Draw(im).text(
        (x, y), text, font=font(size, title), fill=color, anchor="lm"
    )


def paste(im, crop, x, y, scale):
    zoom = crop.resize(
        (crop.width * scale, crop.height * scale), Image.Resampling.NEAREST
    )
    im.paste(zoom, (x - zoom.width // 2, y - zoom.height // 2), zoom)


def connected(im, apart=False):
    m = im.getchannel("A")
    assert {c for _, c in m.getcolors()} == {0, 255} and m.getpixel((40, 40)) == 255
    ImageDraw.floodfill(m, (40, 40), 0)
    if apart:
        assert m.getpixel((58, 56)) == 255
        ImageDraw.floodfill(m, (58, 56), 0)
    assert m.getbbox() is None


def poses():
    atlas = Image.new("RGBA", (400, 240))
    page = Image.new("RGB", (2200, 1700), BG)
    label(page, 62, 84, "指上人情   /   十五手姿", 62, GOLD, True)
    label(
        page,
        64,
        158,
        "林晚娘   ·   阿禾   ·   沈阿婆      /      原粒与八倍对照     ·     03–07 为同一左手，左右以观众所见为准",
        29,
        JADE,
    )
    for i, (key, name, note) in enumerate(POSES):
        a = hand(key)
        connected(a)
        # 同一左手，掌心和手背的拇尖、虎口在相反两侧。
        if key in ("palm", "back"):
            thumb, web = (50, 49) if key == "palm" else (31, 32)
            assert a.getpixel((thumb, 27))[3] and not a.getpixel((web, 27))[3]
        col, row = i % 5, i // 5
        atlas.paste(a, (80 * col, 80 * row))
        x, y = 54 + 420 * col, 220 + 471 * row
        ImageDraw.Draw(page).rectangle(
            (x, y, x + 408, y + 458), CARD if i % 2 == 0 else ALT
        )
        label(page, x + 26, y + 50, f"{i + 1:02d}", 27, GOLD)
        label(page, x + 89, y + 49, name, 36, IVORY, True)
        t = a.crop(a.getbbox())
        paste(page, t, x + 360, y + 51, 1)
        paste(page, t, x + 204, y + 222, 8)
        label(page, x + 28, y + 376, note, 25)
        label(page, x + 28, y + 422, key, 22, JADE)
    page.save(HERE / "board.png")
    atlas.save(HERE / "atlas.png")
    with Image.open(HERE / "atlas.png") as img:
        for i, (key, _, _) in enumerate(POSES):
            x, y = 80 * (i % 5), 80 * (i // 5)
            assert img.crop((x, y, x + 80, y + 80)).tobytes() == hand(key).tobytes()


def rows(role):
    with (HERE.parent / role / "exposure.csv").open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def contacts(u):
    page = Image.new("RGB", (2240, 3620), BG)
    label(page, 56, 76, "一招一放   /   腕与袖", 59, GOLD, True)
    label(
        page,
        58,
        145,
        "晚娘左腕逐帧四倍跟拍   /   掌心朝人：拇指在画右。侧掌先藏拇，屈四指时不换边。",
        28,
        JADE,
    )
    wave = rows("wave")

    def tile(i, y, a, caption, scale=4):
        x = 52 + 268 * i
        ImageDraw.Draw(page).rectangle(
            (x, y, x + 259, y + 298), CARD if i % 2 == 0 else ALT
        )
        paste(page, a, x + 130, y + 129, scale)
        label(page, x + 14, y + 272, caption, 21)

    for j, (f0, title) in enumerate(
        [
            (72, "送臂   /   过平、立腕、露拇"),
            (88, "招近   /   指组收短，复展"),
            (104, "展掌转侧   /   右缘收拇、回肘"),
            (120, "回袖   /   过平、垂指"),
        ]
    ):
        y = 248 + j * 680
        label(page, 56, y - 37, title, 32, GOLD)
        for i in range(16):
            f = f0 + i
            r = wave[f]
            x, wy = int(r["far_wristX"]), int(r["far_wristY"])
            with Image.open(u / "wave" / f"{f:03}.png") as a:
                assert sha256(a.tobytes()).hexdigest() == r["sha256"], f
                tile(
                    i % 8,
                    y + i // 8 * 307,
                    a.crop((x - 31, wy - 31, x + 32, wy + 31)),
                    f"F{f:03}   {r['far_hand']}",
                )
    label(
        page,
        56,
        2932,
        "合握   /   上行八相原稿七倍，下行为母女两袖实取四倍，F168 分离",
        32,
        GOLD,
    )
    for i, name in enumerate(
        ["常握", "提握", "紧握", "松拇", "露掌", "搭指", "分离", "放松"]
    ):
        a = grip(i)
        connected(a, i >= 6)
        assert a.getpixel((58, 56))[3] == 255
        tile(i, 2970, a.crop((32, 31, 65, 64)), f"{i}   {name}", 7)
    # 只在这里读入双人镜头；对齐真实袖口，检查每格都压住各自腕根。
    overlap = [6400, 6400]
    family = rows("mom")[:172]
    assert len(family) == 172
    for f, r in enumerate(family):
        x, y = int(r["wristX"]), int(r["wristY"])
        stage = int(r["grip"])
        a = Image.new("RGBA", (80, 80))
        if f < 170:
            assert child_wrist(stage) == (int(r["childX"]) - x, int(r["childY"]) - y)
            with Image.open(u / "mom/grip" / f"{f:03}.png") as b:
                a = b.crop((x - 40, y - 40, x + 40, y + 40))
            assert a.tobytes() == grip(stage).tobytes(), f
        for k, role in enumerate(("mom", "kid")):
            with Image.open(u / role / f"{f:03}.png") as b:
                c = b.crop((x - 40, y - 40, x + 40, y + 40))
            if f < 170:
                part = grip(stage, ("mother", "child")[k]).getchannel("A")
                n = ImageChops.multiply(part, c.getchannel("A")).histogram()[255]
                assert n > 0, (role, f)
                overlap[k] = min(overlap[k], n)
            a.alpha_composite(c)
        if f >= 164:
            tile(
                f - 164,
                3278,
                a.crop((20, 24, 80, 72)),
                f"F{f:03}   " + (f"相 {stage}" if stage >= 0 else "独立"),
            )
    page.save(HERE / "contact.png")
    print("minimum overlap:", overlap)


if __name__ == "__main__":
    poses()
    contacts(Path(sys.argv[1]))
