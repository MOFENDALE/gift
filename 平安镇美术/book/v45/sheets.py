"""Annotated study plates. All imagery is cropped from the album or the approved C."""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
ART = ROOT / "art"
PAPER = "#fff9ef"
INK = "#532921"
RED = "#a83422"
TEAL = "#185f5c"


@lru_cache(None)
def font(size, bold=False):
    return ImageFont.truetype("msyhbd.ttc" if bold else "msyh.ttc", size)


def page(height, folio, title, subtitle):
    im = Image.new("RGB", (2160, height), PAPER)
    d = ImageDraw.Draw(im)
    d.line((72, 52, 2088, 52), "#d2b297", 3)
    d.text((75, 82), title, INK, font(66, True))
    d.text((76, 185), subtitle, INK, font(32))
    d.text(
        (2086, 101), "平 安 镇    /    金 绣     " + folio, RED, font(30, True), "ra"
    )
    return im, d


def save(im, path):
    im.save(path, quality=96, subsampling=0)
    with Image.open(path) as saved:
        saved.load()
        assert saved.size == im.size


def details():
    im, d = page(
        2130,
        "02",
        "短绒、长鬃与小肉垫",
        "近看六处画笔。爪背取站姿，掌心取仰卧；各窗为局部放大，不代表相同比例。",
    )
    for i, (file, box, title, caption) in enumerate(
        [
            (
                "soft",
                (380, 594, 839, 923),
                "卧腹",
                "乳白绒分层向外铺开，折痕收在后腿内侧。",
            ),
            (
                "front",
                (196, 445, 714, 819),
                "胸口",
                "颏毛垂在胸绒前，露出一圈暖色内缘。",
            ),
            (
                "stand",
                (100, 730, 530, 1204),
                "屈膝与飞节",
                "大腿包住膝，跟部在下方转折，趾朝前。",
            ),
            ("stand", (490, 956, 982, 1248), "爪背", "前腕压低，红毛在趾缝前收短。"),
            ("up", (410, 144, 841, 472), "掌心", "脚翻出时才见肉垫，趾垫比主垫更暖。"),
            (
                "rear",
                (43, 374, 493, 782),
                "尾根",
                "尾骨从髋后送出，长毛往火焰形末端散开。",
            ),
        ]
    ):
        x = 76 + (i % 2) * 1030
        y = 269 + (i // 2) * 610
        src = Image.open(ART / f"{file}.png")
        assert 0 <= box[0] < box[2] <= src.width and 0 <= box[1] < box[3] <= src.height
        crop = src.crop(box)
        panel = ImageOps.contain(crop, (970, 465), method=Image.Resampling.LANCZOS)
        im.paste(panel, (x + (970 - panel.width) // 2, y + (465 - panel.height) // 2))
        d.line((x, y + 466, x + 970, y + 466), "#ddbd9e", 2)
        d.text((x + 3, y + 498), f"{i + 1:02}   {title}", RED, font(34, True))
        d.text((x + 290, y + 503), caption, INK, font(29))
    save(im, ART / "close.jpg")


def anatomy():
    im, d = page(
        2110,
        "01",
        "一口气，从胸口到腹侧",
        "侧面为造型稿，线条表示动作关系，不是医学解剖。近侧肢体用实线，另一侧支撑脚留原画。",
    )
    side = Image.open(ART / "side.png").resize((1248, 1248), Image.Resampling.LANCZOS)
    im.paste(side, (42, 236))

    def pt(x, y):
        return round(42 + 1.3 * x), round(236 + 1.3 * y)

    for color, line in [
        (
            TEAL,
            [
                (102, 475),
                (180, 551),
                (235, 576),
                (325, 538),
                (437, 530),
                (488, 513),
                (549, 435),
            ],
        ),
        (RED, [(434, 501), (540, 584), (485, 669), (559, 789), (607, 857)]),
        (RED, [(235, 576), (267, 687), (164, 762), (180, 838), (209, 868)]),
    ]:
        points = [pt(*p) for p in line]
        for width, c in [(12, PAPER), (6, color)]:
            d.line(points, c, width=width, joint="curve")
        for x, y in points:
            d.ellipse((x - 10, y - 10, x + 10, y + 10), color, PAPER, 3)
    points = [
        (505, 469, "头颈", "先听、再看。颈部沿肩前伸，颏毛晚一点落。"),
        (458, 550, "肩胛", "肩胛顺胸廓滑动，前掌压住地面才撑胸。"),
        (485, 669, "肘与腕", "伸腰时肘向后折，腕向前探；起身反过来。"),
        (382, 601, "胸廓与脊柱", "胸先抬，背线仍连到低髋，不能整背拔起。"),
        (382, 710, "腰腹", "腹底受压横向摊开，松压后绒尖才离地。"),
        (235, 576, "髋与膝", "膝朝前。近后掌先收，远后掌留下支撑。"),
        (164, 762, "飞节", "向后突的是跟部，跖段再向前落到趾端。"),
        (157, 529, "尾根", "根随骨盆，尾尖沿弧线追上，迟于身体停住。"),
    ]
    for i, (x, y, title, note) in enumerate(points, 1):
        cy = 298 + (i - 1) * 146
        for a, b in [pt(x, y), (1340, cy + 22)]:
            d.ellipse((a - 27, b - 27, a + 27, b + 27), TEAL, PAPER, 4)
            d.text((a, b - 2), str(i), PAPER, font(29, True), "mm")
        d.text((1393, cy - 7), title, TEAL, font(37, True))
        d.text((1312, cy + 60), note, INK, font(28))
    d.line((76, 1488, 2084, 1488), "#d2b297", 3)
    for i, (name, txt) in enumerate(
        [
            ("soft", "趴卧　前掌与腹侧分担重量"),
            ("mid", "侧翻　肩先滚，近膝仍收着"),
            ("up", "仰卧　背部接重，四掌松开"),
        ]
    ):
        panel = ImageOps.contain(
            Image.open(ART / f"{name}.png"), (660, 422), method=Image.Resampling.LANCZOS
        )
        x = 408 + i * 673
        im.paste(panel, (x - panel.width // 2, 1742 - panel.height // 2))
        d.text((x, 2015), txt, INK, font(34, True), "mm")
    save(im, ART / "bones.jpg")


if __name__ == "__main__":
    anatomy()
    details()
