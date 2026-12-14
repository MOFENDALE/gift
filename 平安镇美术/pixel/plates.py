"""统一世界、三档同机、透明序列与落脚校样。参数与 stage.py 相同。"""

import math, json
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from reference.board import old
from stage import root, work, size, text, cub, pose, duet, shadow, rgba, scene, backdrop, shots, details

out = root / "lion"
drafts = json.loads((work / "pencil/layout.json").read_text())
base = backdrop("pair")
duo = rgba(root / "pair/stand.png")
granny = rgba(root / "door/stand.png")
layer = Image.new("RGBA", size)
for x in [55, 83, 134, 159, 420, 437]:
    shadow(layer, x, 232, 13, 3)
layer.alpha_composite(duo, (37, 74))
layer.alpha_composite(granny, (396, 80))
duet(layer, cub(54), 304, 237, 171)
base.alpha_composite(layer)
base.save(root / "world.png")


def poster():
    im = Image.new("RGB", (1890, 1480), "#141e32")
    text(im, 40, 25, "同一扇门，同一只爪", 43)
    text(im, 1415, 47, "探球   /   原版 F217   ·   7.23 秒", 24)
    imgs = [old(217), rgba(out / "B.png"), rgba(out / "C.png")]
    for i, (a, title, w) in enumerate(
        zip(imgs, ["A    /    原格 192", "B    /    演出 240", "C    /    近景 320"], [800, 960, 1280])
    ):
        x = 25 + 620 * i
        text(im, x, 122, title, 31)
        text(im, x + 395, 127, f"{w} × {w * 9 // 16}", 22, "#89c7c3")
        bg = rgba(root.parent / "film/porch.png").crop((96, 0, 896, 450)).resize((w, w * 9 // 16), 0)
        n = round(w * 0.48)
        bg.alpha_composite(a.resize((n, n), 0), (round(w * 0.5225), round(w * 0.0225)))
        ball = scene("lion", 84, None)[1].crop((185, 200, 226, 242))
        b = round(w * 0.083)
        bg.alpha_composite(ball.resize((b, b), 0), (round(w * 0.394), round(w * 0.422)))
        bg.save(out / f"{'ABC'[i]}-street.png")
        im.paste(bg.resize((600, 338), 0), (x, 182))
        text(im, x, 553, "眼缘与镜心   /   同区域", 23, "#89c7c3")
        cut = a.crop(tuple(round(v * a.width / 240) for v in [35, 79, 155, 139])).resize((600, 300), 0)
        im.paste(cut, (x, 608), cut)
        text(im, x, 946, "爪与被边", 23, "#89c7c3")
        crop = a.crop(tuple(round(v * a.width / 240) for v in [25, 169, 185, 233])).resize((600, 240), 0)
        im.paste(crop, (x, 988), crop)
        text(im, x, 1250, "390 宽", 23, "#89c7c3")
        im.paste(bg.resize((390, 219), Image.Resampling.LANCZOS), (x + 145, 1243))
    im.save(out / "density.png")
    board = Image.new("RGB", (1570, 570), "#182438")
    text(board, 31, 20, "从底稿到剪影    /    青色为原格独有，朱色为新稿独有", 30)
    aa = imgs[0].resize((480, 480), 0)
    bb = imgs[1].resize((480, 480), 0)
    for i, pic in enumerate([aa, bb]):
        board.paste(pic, (15 + i * 515, 70), pic)
    a, b = [np.asarray(pic)[:, :, 3] > 0 for pic in (aa, bb)]
    m = np.zeros((*a.shape, 4), dtype="uint8")
    m[a] = (73, 201, 197, 255)
    m[b] = (245, 91, 44, 255)
    m[a & b] = (246, 221, 175, 255)
    overlay = Image.fromarray(m)
    board.paste(overlay, (1045, 70), overlay)
    board.save(out / "outline.png")
    print("IoU", np.sum(a & b) / np.sum(a | b))


def rough():
    board = Image.new("RGB", (1640, 1280), "#f5e9cf")
    text(board, 36, 18, "小狮子与绣球    /    动作垫稿与支撑线", 32, "#40263a")
    for i, f in enumerate([0, 34, 54, 76, 84, 94, 119, 138, 141, 146, 151, 157, 170, 201, 210, 239]):
        row = pose[f]
        frame = row["frame"]
        p = next(k for k in drafts if k["name"] == frame)
        a = rgba(work / "pencil" / (frame + ".png")).resize((240, 240), Image.Resampling.BOX)
        u = i % 4 * 405 + 16
        v = i // 4 * 300 + 80
        text(board, u, v, f"F{f:03}", 19, "#933b37")
        x = u + 258 + int(row["offset"])
        y = v + 2
        mask = a.getchannel("A")
        outline = mask.filter(ImageFilter.FIND_EDGES)
        board.paste("#e6ccab", (x - 120, y, x + 120, y + 240), mask)
        board.paste("#563642", (x - 120, y, x + 120, y + 240), outline)
        d = ImageDraw.Draw(board)
        d.line((u, v + 240, u + 392, v + 240), "#81565b", 2)
        spine = [
            (x - 43 + p["sx"] * 1.67, y + 177 + p["sy"] * 1.67),
            (x + 48 + p["hx"] * 1.67, y + 190 + p["hy"] * 1.67),
        ]
        d.line(spine, "#b04f3d", 3)
        d.line((x - 28 + p["headX"] * 1.67, y + 89 + p["headY"] * 1.67, *spine[0]), "#98523d", 2)
        for j, (fx, lift, tilt) in enumerate(p["feet"]):
            xx = u + 258 + round(fx * 1.25)
            yy = v + [240, 229, 240, 230][j] - round(lift * 1.25)
            ink = "#ae3c2a" if j % 2 == 0 else "#30867e"
            d.line([spine[j // 2], (xx, yy)], ink, 2)
            d.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), ink)
        d.line(
            (
                x - 83,
                y + 100 + p["headY"] * 1.67,
                x + 22,
                y + 100 + p["headY"] * 1.67 + 100 * math.sin(p["turn"]),
            ),
            "#65788d",
            2,
        )
    board.save(out / "rough.png")


def phone():
    sheet = Image.new("RGB", (1608, 976), "#132036")
    for i, (name, frames) in enumerate(
        [
            ("lion", [12, 210]),
            ("face", [9, 52]),
            ("turn", [5, 81]),
            ("door", [22, 91]),
            ("pair", [61, 106]),
            ("grip", [48, 61]),
            ("point", [102, 106]),
            ("wave", [85, 102]),
        ]
    ):
        panel = rgba(root / "film" / (name + "-keys.png"))
        keys = shots[name][1] if name in shots else details[name][-1]
        for j, f in enumerate(frames, 2 * (i // 4)):
            n = keys.index(f)
            x = n % 3 * 500 + 20
            y = n // 3 * 360 + 78
            shot = panel.crop((x, y, x + 480, y + 270))
            sheet.paste(shot.resize((390, 219), Image.Resampling.LANCZOS), (6 + i % 4 * 402, j * 244))
            text(sheet, 12 + i % 4 * 402, 220 + j * 244, f"{name}    /    F{f:03}", 15)
    sheet.save(root / "phone.png")


def compare():
    early = rgba(work / "first/cels.png")
    board = Image.new("RGB", (1660, 914), "#202941")
    text(board, 28, 22, "回灯渡   /   卷趾，露掌，回看", 35)
    text(board, 1080, 34, "上：第一遍清稿      下：独审后的返修", 23, "#9fcfcb")
    for j, f in enumerate([76, 84, 148, 154, 198, 199, 201, 217]):
        n = int(pose[f]["cell"])
        u = n % 10 * 240
        v = n // 10 * 240
        region = (
            (0, 178, 100, 228)
            if f < 100
            else (44, 188, 144, 238)
            if f == 148
            else (115, 153, 215, 203)
            if f == 154
            else (15, 46, 195, 136)
        )
        x = j % 4 * 406 + 21
        y = j // 4 * 414 + 80
        text(board, x, y, f"F{f:03}", 21)
        for k, pic in enumerate([early.crop((u, v, u + 240, v + 240)), cub(f)]):
            b = pic.crop(region).resize((360, 180), 0)
            board.paste(b, (x, y + 34 + k * 184), b)
    board.save(out / "revision.png")
    for a, b in [(217, 84), (238, 146), (260, 201), (324, 69)]:
        name = "door" if a == 324 else "lion"
        i = shots[name][1].index(b)
        x = i % 3 * 500 + 20
        y = i // 3 * 360 + 78
        plate = rgba(root / "film" / (name + "-keys.png"))
        plate.crop((x, y, x + 480, y + 270)).save(root / "film" / f"match{a}.png")


def focus():
    film = root / "film"

    def load(path):
        return json.loads(path.read_text("utf8").strip().split("=", 1)[1].rstrip(";"))

    old_map = load(film / "v23/map.js")
    board = Image.new("RGB", (1860, 1550), "#162134")
    text(board, 34, 22, "一眼，一招手    /    同格精修", 41)
    text(board, 1260, 40, "左   V2.3         右   V2.3.1     ·     同窗整数倍", 23, "#a8d4cc")
    crops = {
        "face": [(9, 132, 55, 2, "自然闭眼"), (52, 132, 55, 2, "笑时收绒")],
        "lion": [(151, 145, 97, 3, "接重压帘"), (210, 173, 78, 3, "扑空，偷笑")],
        "turn": [(81, 215, 47, 3, "转面眨眼")],
        "door": [(91, 230, 94, 6, "掌心向外")],
        "pair": [(61, 164, 147, 6, "牵高回握"), (106, 247, 139, 6, "指尖错开栏柱")],
    }
    i = 0
    for name, marks in crops.items():
        current = load(film / f"{name}.js")["layers"]
        for col, (folder, ids) in enumerate([(film / "v23", old_map[name]), (film, current)]):
            base = rgba(film / (("turn" if name == "pair" and not col else name) + ".png"))
            atlas = rgba(folder / f"{name}-scene.webp")
            for j, (frame, x, y, k, label) in enumerate(marks, i):
                left = 34 + 916 * (j % 2)
                top = 105 + 360 * (j // 2)
                if not col:
                    text(
                        board,
                        left,
                        top,
                        f"{label}     /     {name}    F{frame:03}     ·     {k}×",
                        24,
                        "#edc37d",
                    )
                n = ids[0][frame]
                u = n % 10 * 480
                v = n // 10 * 270
                shot = Image.alpha_composite(base, atlas.crop((u, v, u + 480, v + 270)))
                patch = shot.crop((x, y, x + 432 // k, y + 288 // k))
                board.paste(patch.resize((432, 288), 0), (left + col * 441, top + 43))
        i += len(marks)
    board.save(root / "focus.png")


focus()
poster()
rough()
phone()
compare()
