"""Plate windows are cut from the actual fitted art and decoded roll."""

from PIL import Image, ImageDraw, ImageFont, ImageOps
from robe import HERE, a, cv, film, panel, studio

INK = "#44241d"
RED = "#993422"
PAPER = studio.PAPER


def text(draw, x, y, title, size, bold=False):
    font = ImageFont.truetype(
        "C:/Windows/Fonts/msyh" + ("bd" if bold else "") + ".ttc", size
    )
    draw.text((x, y), title, font=font, fill=RED if bold else INK, anchor="lm")


def board(title, sub):
    im = Image.new("RGB", (2400, 1800), PAPER)
    d = ImageDraw.Draw(im)
    text(d, 80, 116, title, 78, True)
    text(d, 81, 218, sub, 37)
    text(d, 2015, 108, "平安镇   /   4.7", 38, True)
    d.line((80, 278, 2320, 278), fill="#be935c", width=3)
    return im, d


def crop(im, src, box):
    w, h = box[2:]
    a = ImageOps.contain(src, (w, h), Image.Resampling.LANCZOS)
    im.paste(
        a,
        (box[0] + (w - a.width) // 2, box[1] + (h - a.height) // 2),
        a if a.mode == "RGBA" else None,
    )


def art(name):
    return Image.open(HERE / "art" / (name + ".png"))


def layers():
    im, d = board(
        "如意新衣    /    里外三层",
        "背披落在肩胛和后胯上。短侧片从前缘斜向后搭，菱花扣压住绒口，腹底留空。",
    )
    base, mask = panel()
    pic = Image.fromarray(base)
    pic.putalpha(Image.fromarray(mask))
    pic = pic.crop(pic.getbbox())
    cape = Image.fromarray(a.C)
    neck = studio.mask(
        "90 675/324 664/439 663/453 634 455 629 462 651/533 724/761 719/742 1120/89 1100"
    )
    cape.putalpha(Image.fromarray(cv.min(neck, cv.subtract(film.CLOTH, a.HEAD))))
    cape = cape.crop(cape.getbbox())
    groups = [
        (
            art("rest-off").crop((120, 212, 2025, 1610)),
            "壹    朱红本体",
            "胸腹贴地展宽，膝盖在腹前。",
        ),
        (cape, "贰    背披近侧", "沿用母版的扇形叠绣与白绒下缘。"),
        (pic, "叁    扣合侧片", "金线在滚边里折回，不绕过腹底。"),
    ]
    for i, (p, t, desc) in enumerate(groups):
        x = 84 + 765 * i
        crop(im, p, (x, 315, 668, 496))
        text(d, x, 871, t, 45, True)
        text(d, x, 943, desc, 34)
    d.line((80, 1020, 2320, 1020), fill="#cdb699", width=2)
    crop(im, art("rest-on").crop((218, 856, 1368, 1556)), (60, 1050, 1100, 650))
    crop(im, art("stand-on").crop((438, 804, 1266, 1301)), (1230, 1050, 1100, 650))
    text(d, 120, 1736, "趴卧   /   褶边收拢，压住后膝上方的白绒", 37, True)
    text(d, 1280, 1736, "站立   /   腰侧展开，腹毛与金边分开", 37, True)
    im.save(HERE / "layers.jpg", quality=96, subsampling=0)


def close():
    im, d = board(
        "从腰侧到腹底    /    穿戴局部",
        "上排取自穿戴设定。下排取自《翻身露肚皮》原片，帧号从零开始。",
    )
    cap = cv.VideoCapture(str(HERE / "05.mp4"))
    for i, (name, x, y, t, f) in enumerate(
        [
            ("rest", 531, 1324, "后膝挤压和绒边", 0),
            ("rest", 840, 1257, "扣住白绒的搭片", 0),
            ("side", 931, 1288, "前肘后方留空", 0),
            (None, 765, 545, "F042   先抬肩", 42),
            (None, 760, 483, "F070   后膝经过扣下", 70),
            (None, 759, 474, "F164   腹心留红", 164),
        ]
    ):
        if name:
            a = art(name + "-on")
        else:
            cap.set(1, f)
            ok, v = cap.read()
            assert ok
            a = Image.fromarray(cv.cvtColor(v, cv.COLOR_BGR2RGB))
        w = 342 if name else 318
        h = 290 if name else 270
        sx = 80 + i % 3 * 760
        sy = 340 + i // 3 * 718
        crop(im, a.crop((x - w, y - h, x + w, y + h)), (sx, sy, 716, 611))
        text(d, sx, sy + 655, t, 37, True)
    cap.release()
    im.save(HERE / "close.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    layers()
    close()
