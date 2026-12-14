"""分档清稿。输出到工作目录：入库 cels.png 可直接逐格编辑，不由放映脚本改写。"""

import csv, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

# 明暗各走自己的色阶；白绒在暗面走玫灰，额镜走湖青，不加噪点。
colors = """2b1727 44202b 632631 85302d 9f3829 c33724 e54826 fa692e ff9440
743731 a85534 cd7035 e99945 fdc05d ffda80 fff1ac
804344 aa6155 c88476 e8aa96 ffcbb2 ffe4ce fff6e4 fffff2
63252d 99283b ce4851 f87467 fe9983
393241 635051 9b7971 c3a598 d8cbb6
204152 477185 76a1a5 adcfcc d3e9df
123849 005455 087369 099782 48b999 97e1be""".split()
rgb = [tuple(bytes.fromhex(s)) for s in colors]
pal = Image.new("P", (1, 1))
pal.putpalette(bytes(sum(rgb, ())))
base = Path(sys.argv[1])
drafts = json.loads((base / "layout.json").read_text())
out = base.parent / ("first" if "--first" in sys.argv else "ink")
out.mkdir(exist_ok=True)


def paint(p, n):
    a = Image.open(base / (p["name"] + ".png")).resize((n, n), Image.Resampling.BOX)
    alpha = np.array(a.getchannel("A")) >= 128
    data = np.asarray(a.convert("RGB").quantize(palette=pal, dither=0)).copy()
    # 收掉采样形成的孤岛，不吞单像素睫尖和伙伴色。
    l, r = np.roll(data, 1, 1), np.roll(data, -1, 1)
    u, v = np.roll(data, 1, 0), np.roll(data, -1, 0)
    m = (l == r) & ((l == u) | (l == v))
    data[m] = l[m]
    m = (u == v) & ((u == l) | (u == r))
    data[m] = u[m]
    data[~alpha] = 0
    im = Image.fromarray(np.array(rgb, dtype=np.uint8)[data])
    d = ImageDraw.Draw(im)
    scale = n / 240
    hd = n > 240
    ang = p["turn"]
    co = math.cos(ang)
    si = math.sin(ang)

    def point(x, y):
        x -= 102.67
        y -= 168.28
        return round(scale * (105 + p["headX"] * 5 / 3 + x * co - y * si)), round(
            scale * (156.67 + p["headY"] * 5 / 3 + x * si + y * co)
        )

    def line(c, *pts, w=1):
        d.line([point(*xy) for xy in pts], rgb[c], width=w)

    def stamp(x, y, rows, inks):
        a, b = point(x, y)
        for j, row in enumerate(rows):
            for i, k in enumerate(row):
                if k != ".":
                    d.point((a + i, b + j), rgb[inks[int(k)]])

    front = 254 < p["view"] < 288
    if not front:
        # 镜缘下方收一笔暗金，镜中留下斜窗和一轮淡青的菱灯。
        line(10, (83, 106), (86, 109), (95, 109), (100, 105), w=2)
        line(15, (82, 95), (86, 90), (91, 90))
        line(14, (95, 91), (99, 94))
        if hd:
            stamp(
                85,
                93,
                [
                    ".....011....",
                    "....0112....",
                    "...0112..3..",
                    "..0112..33..",
                    ".0112..33...",
                    "0112..33....",
                    "012..33.....",
                    "12..33......",
                    "2..33.......",
                    "..33........",
                ],
                [38, 23, 37, 38],
            )
            line(35, (91, 105), (95, 104), (98, 101), w=2)
            line(36, (96, 96), (91, 101))
            line(15, (104, 83), (109, 81), (113, 81), (109, 84), (107, 84))
            line(15, (77, 91), (76, 87), (80, 88))
        else:
            stamp(86, 93, ["...001", "..001.", ".001.2", "001.2.", "01.2..", "1.2..."], [23, 38, 37])
        # 绒的亮簇沿梳向走，须尖不随下巴拉长。
        line(22, (47, 91), (54, 91), (59, 94), (62, 98), w=2)
        line(21, (44, 88), (51, 88), (55, 90))
        line(20, (145, 92), (137, 96), (132, 96))
        line(22, (139, 93), (129, 93), (120, 97), w=2)
        line(18, (45, 145), (49, 147), (55, 147), (64, 143))
        line(21, (51, 143), (56, 143), (67, 138), w=2)
        line(22, (97, 139), (102, 139), (118, 146), (129, 146), w=2)
        line(19, (134, 148), (126, 151), (119, 151))
        line(21, (129, 144), (134, 144), (139, 141))
        line(15, (81, 125), (83, 123), (86, 123), w=2)
        line(13, (88, 129), (86, 131), (82, 131))
        if hd:
            for x, y in [(54, 141), (61, 139), (110, 142), (119, 146), (135, 141), (127, 97), (52, 94)]:
                line(23, (x - 3, y + 1), (x, y), (x + 2, y))
            line(17, (40, 146), (47, 150), (52, 150))
            line(18, (126, 153), (134, 152), (141, 147))
            line(20, (113, 149), (107, 146))
            line(12, (94, 66), (98, 65), (101, 61))
            line(8, (91, 55), (94, 54), (96, 55))
        if abs(p["lid"]) <= 1.6:
            # 留下外长内短的睫尖；闭眼露出原画的另一组弯睫。
            dy = round((abs(p["lid"]) - 1) * 2)
            for x, y, k in [(133, 106, 1), (139, 108, 1), (49, 106, -1)]:
                line(0, (x, y + dy), (x + 4 * k, y - 4 + dy), (x + 5 * k, y - 7 + dy), w=2)
                if hd:
                    line(1, (x + 2 * k, y + dy), (x + 5 * k, y - 3 + dy), (x + 6 * k, y - 7 + dy))
        if p["jaw"] < -0.44:
            # 下齿收入白绒之下；不能把咧牙当成收口。
            k = min(1, (-p["jaw"] - 0.44) / 0.30)

            def shape(i, *points):
                d.polygon([point(*xy) for xy in points], rgb[i])

            low = round(165 - 4 * k)
            shape(
                2,
                (63, 157),
                (71, 153),
                (82, 151),
                (90, 151),
                (101, 154),
                (111, 160),
                (105, low + 3),
                (90, low + 5),
                (72, low + 2),
            )
            shape(
                1,
                (65, 157),
                (79, 152),
                (87, 151),
                (100, 154),
                (109, 160),
                (104, low + 1),
                (84, low + 3),
                (71, low + 1),
            )
            shape(
                25,
                (69, low - 2),
                (83, low - 1),
                (97, low),
                (106, low - 1),
                (99, low + 3),
                (82, low + 4),
                (72, low + 2),
            )
            shape(
                26,
                (77, low),
                (84, low - 2),
                (89, low - 1),
                (92, low - 2),
                (98, low),
                (96, low + 1),
                (80, low + 1),
            )
            shape(21, (77, 153), (82, 152), (83, 154), (78, 154))
            shape(21, (84, 152), (91, 152), (92, 154), (85, 154))
            if k < 0.8:
                shape(22, (70, 155), (73, 154), (72, 158), (71, 158))
                shape(22, (98, 155), (102, 156), (100, 160), (99, 160))
            else:
                line(19, (73, low + 3), (81, low + 5), (95, low + 5), (102, low + 3), w=2)
        if hd:
            for x, y in [(53, 135), (58, 136), (126, 142), (132, 140)]:
                line(27, (x, y), (x + 1, y - 2))

    def mark(x, y, pattern, inks):
        for j, row in enumerate(pattern):
            for i, k in enumerate(row):
                if k != ".":
                    d.point((round(x * scale) + i, round(y * scale) + j), rgb[inks[int(k)]])

    # 结心只保留随绳结一起转动的一层。初稿的第二枚金心用于复现问题。
    if "--first" in sys.argv and n == 240:
        x = 164 + p["hx"] * 5 / 3
        y = 168.33 + p["hy"] * 5 / 3
        mark(
            x - 4,
            y - 5,
            [
                "....11....",
                "...1221...",
                "..120021..",
                ".12033021.",
                "1203113021",
                "1203113021",
                ".12033021.",
                "..120021..",
                "...1221...",
                "....11....",
            ],
            [5, 15, 13, 6],
        )
    f = p["name"]
    foot, lift, tilt = p["feet"][0]
    x = 120 + (round(foot) - p["dx"]) * 1.25
    if f == "r217":
        mark(
            38,
            210,
            ["...1122", "..1122.", ".122...", "12....."]
            if not hd
            else ["....11122", "...11122.", "..1122...", ".1122....", "112......"],
            [11, 15, 14],
        )
        mark(52, 213, ["..11", ".112", "12.."], [11, 15, 14])
    if lift == 0:
        mark(x - 12, 225, ["....1112", "..11122.", ".1122...", "112.....", "12......"], [11, 15, 14])
        mark(x + 1, 226, ["...112", "..112.", ".112..", "12...."], [11, 15, 14])
        for xx in (-6, 4):
            mark(x + xx, 230, ["..1", "..1", ".10", ".10", "10.", "10."], [10, 9])
    if f.isdigit() and "--first" not in sys.argv:
        frame = int(f)
        if 74 <= frame <= 90:
            # 半卷、露肉垫、半收。掌面随腕转，不让三趾瞬间换成筒口。
            tx = 120 + round(foot * 1.25) - round(p["dx"] * 1.25)
            ty = 237 - round(lift * 1.25)
            if frame in (74, 90):
                mark(
                    tx - 14,
                    ty - 8,
                    [
                        "...33332.....",
                        "..3322223.22.",
                        ".321112212223",
                        "3210112111123",
                        "3210112110123",
                        "3211112111123",
                        ".32222232223.",
                        "..33333.333..",
                    ],
                    [27, 12, 13, 9],
                )
            else:
                half = frame in (76, 88)
                mark(
                    tx - 13,
                    ty - 14,
                    [
                        "....34443.....",
                        "...3422243....",
                        "..342121243...",
                        ".34211111243..",
                        "342211011243..",
                        "342111011243..",
                        "342111112243..",
                        ".342222243....",
                        "..3444443.....",
                    ]
                    if half
                    else [
                        "......34443......",
                        "....334222433....",
                        "..334221112243...",
                        ".34221111111243..",
                        "3421111111111243.",
                        "3421111011011243.",
                        "3422111100111243.",
                        ".342111111112243.",
                        "..3422211222243..",
                        "...34444444443...",
                    ],
                    [28, 27, 26, 11, 9],
                )
                for xx, yy in [(-14, -17), (-9, -21), (-3, -20)]:
                    mark(tx + xx, ty + yy, [".221.", "21012", "21112", ".222."], [28, 27, 10])
        if 145 <= frame <= 224:
            # 远掌在长须下面。露两道暗金趾缝，触地后稳在同一行。
            x = 120 + round(p["feet"][1][0] * 1.25) - round(p["dx"] * 1.25)
            y = 226 - round(p["feet"][1][1] * 1.25)
            mark(
                x - 9,
                y - 7,
                [
                    "....444444..44444...",
                    "..4433333344333334..",
                    ".432223333433223334.",
                    ".433333334433333334.",
                    "43333333341333333341",
                    "43333333441333333441",
                    "1444444441144444441.",
                    ".11111111..1111111..",
                ],
                [7, 2, 13, 11, 9],
            )
        if frame in (198, 218):
            # 远耳钱先从左颊后露出金边。
            mark(
                34 if frame == 198 else 32,
                120 if frame == 198 else 117,
                ["..001", "..012", "..123", "..123", "..123", "..123", "..123", "..012", "..001"],
                [10, 12, 14, 15],
            )
        if 199 <= frame <= 217:
            # 正面重勾一座环箍，不从单角突变成两个角座。中心以冠顶定位。
            y = int(np.where(alpha)[0].min())
            x = round(np.where(alpha[y : y + 6])[1].mean())
            lean = {199: 7, 200: 4, 216: 3, 217: 6}.get(frame, 1)
            # 擦掉旧双座边角，冠底用层叠短阶接回两侧绣带，避免出现切平的横线。
            alpha[y + 7 : y + 28, x - 31 : x + 32] = False
            for dy, w in [(24, 15), (25, 18), (26, 20), (27, 23), (28, 27), (29, 30), (30, 32)]:
                alpha[y + dy, x - w : x + w + 1] = True
                d.line((x - w, y + dy, x + w, y + dy), fill=rgb[3 if dy < 28 else 4])
            for dy, w, h, c in [
                (31, 17, 6, 2),
                (30, 16, 6, 18),
                (29, 15, 5, 21),
                (26, 13, 6, 3),
                (24, 12, 6, 5),
                (21, 12, 6, 10),
                (20, 11, 5, 13),
                (18, 10, 5, 15),
                (16, 10, 6, 4),
                (10, 11, 10, 3),
                (9, 10, 9, 5),
            ]:
                center = x + round(lean * (dy - 9) / 22)
                box = (center - w, y + dy - h, center + w, y + dy + h)
                d.ellipse(box, fill=rgb[c])
                mask = Image.new("1", (n, n))
                ImageDraw.Draw(mask).ellipse(box, fill=1)
                alpha |= np.asarray(mask)
            d.line(
                [(x - 10, y + 18), (x - 5, y + 20), (x + 3, y + 20), (x + 8, y + 18)], fill=rgb[3], width=2
            )
            mark(
                x - 8,
                y + 3,
                ["...0001112", "..0001112.", ".001112...", "00112.....", "0112......", "112......."],
                [7, 8, 6],
            )
            if frame in (199, 200, 201, 202, 203, 204, 205, 206, 215, 216, 217):
                # 换向时两瞳不再一起挤向鼻梁。按原格眶位逐格设眼心，眨眼另稿。
                left, right = {
                    199: ((70, 122), (130, 125)),
                    200: ((72, 122), (132, 125)),
                    215: ((71, 122), (130, 125)),
                    216: ((71, 121), (129, 124)),
                    217: ((69, 120), (127, 123)),
                }.get(frame, ((72, 122), (132, 126)))
                for j, (cx, cy) in enumerate((left, right)):
                    d.ellipse((cx - 11, cy - 11, cx + 11, cy + 10), fill=rgb[33])
                    cx += (-2 if j == 0 else 0) - (2 if frame >= 215 else 0)
                    d.ellipse((cx - 9, cy - 10, cx + 9, cy + 10), fill=rgb[2], outline=rgb[1])
                    d.ellipse((cx - 6, cy - 7, cx + 6, cy + 5), fill=rgb[1])
                    d.ellipse((cx - 4, cy - 5, cx + 4, cy + 3), fill=rgb[0])
                    mark(cx - 6, cy - 6, [".0110", "01111", "01111", ".0110"], [21, 23])
                    mark(
                        cx - 5,
                        cy + 4,
                        ["11.......22", "111....2221", ".33111111..", "..111111..."],
                        [9, 9, 11, 19],
                    )
                    mark(cx + 3, cy + 3, ["01", "10"], [12, 14])
    im.putalpha(Image.fromarray(alpha.astype("uint8") * 255))
    if n == 240 and lift == 0:
        # 脚掌锚点在世界格上取整一次。接重时趾端固定，只改腕部上方受力。
        u = 120 + round(foot * 1.25) - round(p["dx"] * 1.25)
        if f == "146":
            outsole.append(im.crop((u - 20, 226, u + 16, 240)))
        if outsole:
            im.paste(outsole[0], (u - 20, 226))
    im.paste((0, 0, 0, 0), mask=im.getchannel("A").point(lambda i: 255 - i))
    if "--first" not in sys.argv:
        specks = im.getchannel("A")
        ImageDraw.floodfill(specks, (round(95 * scale), round(120 * scale)), 0)
        assert specks.histogram()[255] < 16, (p["name"], specks.getbbox())
        im.paste((0, 0, 0, 0), mask=specks)
    return im


outsole = []
looks = [p for p in drafts if p["name"].startswith("r")]
listen = Image.new("RGBA", (1440, 720))
atlas = Image.new("RGBA", (2400, 240 * math.ceil((len(drafts) - len(looks)) / 10)))
with (out / "exposure.csv").open("w", newline="") as s:
    writer = csv.writer(s)
    writer.writerow(
        ["frame", "cell", "hold", "offset", "fore", "lift", "far", "lift2", "hind", "lift3", "back", "lift4"]
    )
    for i, p in enumerate(drafts):
        a = paint(p, 240)
        if i >= 2 and i < len(looks):
            c = i - 2
            listen.paste(a, (c % 6 * 240, c // 6 * 240))
            continue
        if i < 2:
            a.save(out / ("B.png" if i == 0 else "up.png"))
            if not i:
                paint(p, 320).save(out / "C.png")
            continue
        c = i - len(looks)
        atlas.paste(a, (c % 10 * 240, c // 10 * 240))
        start = int(p["name"])
        end = int(drafts[i + 1]["name"]) if i + 1 < len(drafts) else 240
        writer.writerow(
            [
                start,
                c,
                end - start,
                round(p["dx"] * 1.25),
                *[round(z * 1.25) for foot in p["feet"] for z in foot[:2]],
            ]
        )
        assert a.getbbox()[0] > 0 and a.getbbox()[2] < 240, (start, a.getbbox())
atlas.save(out / "cels.png")
listen.save(out / "listen.png")
