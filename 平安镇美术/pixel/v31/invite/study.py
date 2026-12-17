"""基础体积先行：胸盆分别转，轮廓中线标明受力侧。"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .ink import palm, pose_hand, render
from .keys import SIZE, draw_key, pt, sample


def base(p):
    a = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(a)

    def vol(q, x, y, c):
        d.ellipse([pt(q, -x, -y), pt(q, x, y)], c)

    def limb(seq, color, s):
        d.line(seq, color, 2 * s + 1)
        for v in seq:
            vol(v, s, s, color)

    hip, w, c, h = p.hip, p.waist, p.chest, p.neck
    y = p.frame
    fg = "#bfe1e0"
    bg = "#6396b3"
    shadow = "#527399"
    red = "#f28f62"
    sun = "#fcd696"
    ink = "#304365"
    limb([p.back, p.free, p.palm], bg, 6)
    vol(pt(p.palm, -3, 5), 5, 7, bg)
    for side, k, foot, leg, rise, heel in [
        (1, p.farKnee, p.far, shadow, p.lift, p.pitch),
        (-1, p.knee, p.near, fg, p.step, p.heel),
    ]:
        ankle = pt(foot, 0, -10 - rise - max(0, heel))
        thigh = pt(hip, side * 7, -side * 2)
        limb([thigh, k, ankle], leg, 8)
        d.line([thigh, k, ankle], ink, 2)
        vol(k, 3, 3, sun)
        d.polygon(
            [
                pt(ankle, -6),
                pt(ankle, 6),
                pt(foot, 13, -rise - 6),
                pt(foot, 12, -rise + min(0, heel)),
                pt(foot, -6, -rise - max(0, heel)),
            ],
            leg,
        )
    vol(hip, 18, 13, bg)
    limb([hip, w, c], fg, 14)
    vol(c, 18, 14, fg)
    limb([h, c], fg, 8)
    d.line([pt(hip, -18, 5), pt(hip, 18, -3)], ink, 2)
    d.line([h, c, w, hip], ink, 2)
    d.line([p.back, p.shoulder], ink, 2)
    angle = round(
        sample(
            [
                (0, 0),
                (19, 5),
                (46, 2),
                (60, 7),
                (82, -3),
                (100, 5),
                (122, -6),
                (140, 4),
                (152, 0),
                (169, -5),
                (179, -2),
            ],
            y,
        )[0]
    )
    x = h[0] + angle // 2
    vol((x, h[1] - 18), 21, 22, "#e7c783")
    vol((x - 12, h[1] - 36), 8, 8, "#c19c7c")
    d.line([(x + 11, h[1] - 35), (x + 16, h[1] - 13), (x + 13, h[1] + 1)], ink, 1)
    d.line([(x - 20, h[1] - 14 - angle // 2), (x + 21, h[1] - 14 + angle // 2)], ink, 1)
    vol((x + 13, h[1] - 14 + angle // 2), 2, 2, ink)
    limb([p.shoulder, p.elbow, p.wrist], red, 7)
    d.line([p.shoulder, p.elbow, p.wrist], ink, 2)
    for j in [p.shoulder, p.elbow, p.wrist]:
        vol(j, 3, 3, sun)
    # 触点以原稿手的可见剪影为准，不给骨架画额外长指。
    d.bitmap(pt(p.wrist, -24, -24), palm(*pose_hand(p.frame)).getchannel("A"), sun)
    return a


def grid(frames, render, cols=5, zoom=2, box=(328, 202, 494, 382)):
    l, t, r, bottom = box
    w, h = r - l, bottom - t
    im = Image.new("RGB", (w * cols, h * ((len(frames) + cols - 1) // cols)), "#282c43")
    d = ImageDraw.Draw(im)
    for j, f in enumerate(frames):
        b = render(draw_key(f)).crop(box)
        x = j % cols * w
        y = j // cols * h
        if bottom >= 374:
            d.line((x, y + 373 - t, x + w - 1, y + 373 - t), "#465372")
            d.line((x + 470 - l, y + 248 - t, x + 470 - l, y + 301 - t), "#985549")
        im.paste(b, (x, y), b)
        d.text((x + (6 if bottom >= 374 else 55), y + 2), f"{f:03}", "#f9e8a3")
    return im.resize((im.width * zoom, im.height * zoom), 0)


def board():
    sheet = Image.new("RGB", (1780, 2500), "#192035")
    d = ImageDraw.Draw(sheet)

    def label(x, y, txt, size=29, colour="#eac89e"):
        d.text(
            (x, y),
            txt,
            font=ImageFont.truetype("msyhbd.ttc", size),
            fill=colour,
            anchor="lm",
        )

    label(60, 69, "阿禾  /  等它靠过来", 53, "#fff4d6")
    label(1150, 72, "平安镇    ·    第三镜    /    30 帧每秒    6 秒")
    label(
        60,
        154,
        "01    结构取样      近肩、肘、腕为暖色。红线是固定横坐标 470，非碰撞面。",
    )
    sheet.paste(grid([0, 35, 61, 102, 120], base), (60, 206))
    label(
        60,
        618,
        "02    原格放大两倍      试探后先收一点，等狮子靠近。下压、抬蹭时先让腕，再换重。",
    )
    sheet.paste(
        grid(
            [
                0,
                16,
                23,
                35,
                43,
                55,
                61,
                76,
                89,
                90,
                96,
                102,
                108,
                120,
                134,
                146,
                147,
                157,
                164,
                179,
            ],
            render,
        ),
        (60, 669),
    )
    label(
        60,
        2160,
        "03    近掌放大四倍      初触、让压、抬蹭、二压、分开。仅看阿禾层，绒毛压指另看合片。",
    )
    sheet.paste(
        grid([90, 102, 120, 134, 147], render, zoom=4, box=(402, 241, 485, 300)),
        (60, 2205),
    )
    sheet.save(Path(__file__).with_name("board.png"))


if __name__ == "__main__":
    board()
