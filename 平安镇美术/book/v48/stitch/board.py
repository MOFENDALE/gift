"""Compare flat cuts at actual size, then zoom the same embroidery twice."""

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from stitch import HERE, panel

PAPER = "#fff9ed"
RED = "#97291d"
INK = "#49241c"
GOLD = "#bd8b47"
SAMPLES = [
    ("A", "延展金绣", "三层云瓣向两侧铺开，腹下留绒。", 153, "菱花扣与卷草金边"),
    (
        "B",
        "中式绣花肚兜",
        "两条绣袢牵住盘扣，兜尖垂向腹心。",
        320,
        "四合如意与方孔金钱",
    ),
    ("C", "绣被与肚兜一体", "侧襟绕出腿弯，心形金边连到腹底。", 326, "并襟与折瓣莲花"),
]


def board():
    page = Image.new("RGB", (2400, 1800), PAPER)
    d = ImageDraw.Draw(page)

    def label(x, y, text, size, col=INK, face="msyh.ttc", anchor="mm"):
        font = ImageFont.truetype(f"C:/Windows/Fonts/{face}", size)
        d.text((x, y), text, fill=col, font=font, anchor=anchor)

    label(86, 113, "金绣 · 三款绣衣", 100, RED, "simkai.ttf", "lm")
    label(2315, 115, "平安镇   /   V4.8", 40, RED, "msyhbd.ttc", "rm")
    label(
        90,
        218,
        "左为尾侧，右为头侧。三款从背部向下平展，按相同比例陈列。",
        37,
        anchor="lm",
    )
    d.line((90, 281, 2310, 281), GOLD, 3)
    for i, (k, title, caption, y, detail) in enumerate(SAMPLES):
        x = 440 + i * 760
        rgb, mask = panel(k)
        im = Image.fromarray(rgb)
        m = Image.fromarray(mask)
        top = 330 + (80 if k == "A" else 0)
        shadow = m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.18)
        page.paste("#774520", (x - 320, top + 11, x + 320, top + 571), shadow)
        page.paste(im, (x - 320, top), m)
        label(x, 963, f"{k}    {title}", 50, RED, "msyhbd.ttc")
        label(x, 1047, caption, 35)
        crop = page.crop((x - 175, top + y - 125, x + 175, top + y + 125))
        page.paste(crop.resize((700, 500), Image.Resampling.LANCZOS), (x - 350, 1142))
        label(x, 1714, f"{detail}   /   2×", 36)
    return page


if __name__ == "__main__":
    board().save(HERE / "panels.jpg", quality=96, subsampling=0)
