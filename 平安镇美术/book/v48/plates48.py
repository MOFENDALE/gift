"""Four inspection plates. Use final decoded movie windows for the action pairs."""

from pathlib import Path

import cv2 as cv
from muzzle import HERE, Scene, shots
from PIL import Image, ImageDraw, ImageFont, ImageOps

old = HERE.parent / "v47"
paper = "#fff8ee"


def label(d, x, y, s, size=38, bold=False):
    fn = "msyhbd.ttc" if bold else "msyh.ttc"
    font = ImageFont.truetype(str(Path("C:/Windows/Fonts") / fn), size)
    d.text((x, y), s, fill="#a72d1e" if bold else "#4d3427", font=font, anchor="lm")


def plate(title, h, sub):
    im = Image.new("RGB", (2400, h), paper)
    d = ImageDraw.Draw(im)
    label(d, 70, 99, title, 72, True)
    label(d, 70, 194, sub)
    label(d, 1920, 100, "平安镇     /     4.8", 42, True)
    d.line((70, 252, 2330, 252), fill="#be945a", width=3)
    return im, d


def place(board, src, x, y, w, h):
    tile = ImageOps.contain(src, (w, h), Image.Resampling.LANCZOS)
    board.paste(
        tile,
        (x + (w - tile.width) // 2, y + (h - tile.height) // 2),
        tile if tile.mode == "RGBA" else None,
    )


def save(im, name):
    im.save(HERE / (name + ".jpg"), quality=96, subsampling=0)


def heads():
    im, d = plate(
        "一张脸的五个方向",
        1970,
        "固定头心与开口量，依次看鼻球遮眼、长短须和下排牙。左、右按观看者方向。",
    )
    for i, (q, name) in enumerate(
        [(-1, "望左"), (-0.58, "左斜"), (0, "正面"), (0.58, "右斜"), (1, "望右")]
    ):
        p = shots.chase.pose(40)
        p.roll = p.gx = p.gy = p.blink = 0
        p.yaw = q
        p.smile = 0.92
        s = Scene(p, 1920)
        s.rgb[:] = [255, 248, 238]
        s.head()
        x = round(s.ox + s.s * p.X)
        y = round(s.oy + s.s * p.Y)
        pic = Image.fromarray(s.rgb).crop((x - 486, y - 408, x + 486, y + 446))
        place(im, pic, 50 + i * 462, 340, 460, 496)
        label(d, 224 + i * 462, 833, name, 41, True)
        if i in (0, 2, 4):
            u = 50 + 765 * (i // 2)
            place(im, pic.crop((150, 298, 820, 794)), u, 1000, 760, 619)
            label(
                d,
                u + 55,
                1694,
                ["远侧鼻球压入眼缘", "两须从鼻下分开", "近须展开，牙弧收短"][i // 2],
                40,
                True,
            )
    label(
        d,
        70,
        1862,
        "取画    左斜  reverse2     /     正面  front3     /     右斜  V4.1 C 母版       ·       中间方向是转面补画。",
        34,
    )
    save(im, "faces")


def decode(path, keys):
    cap = cv.VideoCapture(str(path))
    pics = {}
    for f in range(max(keys) + 1):
        assert cap.grab(), (path, f)
        if f in keys:
            ok, b = cap.retrieve()
            assert ok
            pics[f] = Image.fromarray(b[:, :, ::-1])
    cap.release()
    return pics


def comparison():
    im, d = plate(
        "追自己的尾巴   /   口鼻同窗",
        2940,
        "两行一组，上为 V4.7，下为 V4.8。保留原片歪头角度，观察须下的红口沿和舌面。",
    )
    keys = [36, 54, 90, 127, 137, 171]
    for j, root in enumerate((old, HERE)):
        for i, (f, pic) in enumerate(decode(root / "06.mp4", keys).items()):
            p = shots.chase.pose(f)
            cx = round(p.x + (p.X - 640) * p.s)
            cy = round(p.y + (p.Y - 1200) * p.s)
            x = 45 + 776 * (i % 3)
            y = 390 + 1280 * (i // 3) + 602 * j
            if not j:
                label(
                    d,
                    x + 30,
                    y - 62,
                    f"F{f:03}     "
                    + ["过正前", "盯住尾尖", "试探", "扑抓", "闭眼", "回正"][i],
                    39,
                    True,
                )
            place(
                im, pic.crop((cx - 369, cy - 171, cx + 369, cy + 365)), x, y, 760, 554
            )
            label(d, x + 20, y + 569, ("V4.7", "V4.8")[j], 28)
    save(im, "mouth")


def cloth():
    im, d = plate(
        "绣衣如何上身",
        2190,
        "从背披下缘循着白绒和绣袢找到腹心。最右一列看仰卧时前肘与后膝之间的余量。",
    )
    for i, t in enumerate(("平展裁片", "趴下   /   腰侧", "翻过来   /   腹心")):
        label(d, 80 + 760 * i, 330, t, 42, True)
    for j, (k, title, sub) in enumerate(
        [
            ("A", "叠云", "搭在绒下，留出腹底"),
            ("B", "如意钱", "双袢固定，尖角下绕"),
            ("C", "莲心", "上片连腰，下片收尖"),
        ]
    ):
        y = 390 + j * 590
        for i, (path, r) in enumerate(
            [
                (f"stitch/{k}.png", None),
                (f"art/rest-{k}.png", (320, 894, 1170, 1495)),
                (f"art/up-{k}.png", (300, 492, 1230, 1200)),
            ]
        ):
            with Image.open(HERE / path) as src:
                place(im, src.crop(r or src.getbbox()), 62 + i * 760, y, 738, 463)
        label(d, 75, y + 506, k + "   " + title, 39, True)
        label(d, 840, y + 506, sub, 36)
    save(im, "join")


def detail():
    im, d = plate(
        "从掌心到腿根   /   翻身细看",
        2700,
        "同机位截取原片。看后趾收放、近膝压腹和前腕让出白须。新版以 B 示范，三款共用四肢。",
    )
    keys = [70, 164]
    for i, (name, path) in enumerate(
        [("V4.7", old / "05.mp4"), ("V4.8   B", HERE / "roll-B.mp4")]
    ):
        pics = decode(path, keys)
        x = 60 + 1155 * i
        label(d, x + 18, 323, name, 45, True)
        for j, (f, r, t) in enumerate(
            [
                (70, (260, 91, 810, 460), "远后掌与趾垫"),
                (70, (626, 232, 1214, 643), "前腕与下颌"),
                (164, (290, 351, 1000, 855), "近膝、髋根和腹绒"),
            ]
        ):
            y = 391 + 762 * j
            place(im, pics[f].crop(r), x, y, 1122, 658)
            label(d, x + 30, y + 699, f"F{f:03}    " + t, 34)
    save(im, "detail")


if __name__ == "__main__":
    cv.setNumThreads(1)
    heads()
    comparison()
    cloth()
    detail()
