"""Compare real pixels; labels and scene lighting never enter a transparent master."""

import sys
from pathlib import Path
from unittest.mock import patch
from PIL import Image, ImageDraw
from original import root, poses, verify
from reference.board import text

art = root.parents[1]
sys.path.insert(0, str(art / "paint"))
import life

order = "BOCA"
poses_cn = ["站定", "侧听", "试掌", "合帘笑", "仰望"]
ink = "#243344"
slate = "#41536a"


def pic(path):
    with Image.open(path) as im:
        return im.convert("RGBA")


def read(letter, pose="stand"):
    return pic(root / letter / (pose + ".png"))


def put(bg, im, x, y, w):
    im = im.resize((w, round(im.height * w / im.width)), 0)
    bg.paste(im, (x, y), im)


def stage(name, w, h):
    im = Image.new("RGB", (w, h + 76), ink)
    text(im, 26, 18, name, 30)
    return im


def lineup(letters, rows, file, title):
    w = len(letters) * 384
    im = stage(title, w, 424 * len(rows))
    for j, name in enumerate(rows):
        for i, c in enumerate(letters):
            x, y = i * 384, 76 + j * 424
            im.paste(slate, (x, y, x + 384, y + 384))
            put(im, read(c, name), x, y, 384)
            text(
                im,
                x + 20,
                y + 390,
                f"{c}    ·    {poses_cn[list(poses).index(name)]}" if file != "blind" else f"0{i + 1}",
                21,
            )
    im.save(root / (file + ".png"))


def crop(c, n, box):
    a = read(c, n)
    return a.crop(tuple(i * (a.width // 192) for i in box))


def faces(eyes):
    details = (
        ["stand", "up", "ball", "side", "squint", "joy"] if eyes else ["stand", "tilt", "joy", "shut", "rest"]
    )
    words = (
        ["向前", "仰望", "脚边", "侧看", "轻眯", "笑闭"]
        if eyes
        else ["微张", "好奇", "开怀", "轻合", "低头放松"]
    )
    title = "眼与绒帘" if eyes else "鼻、须与下颌"
    box = (27, 46, 139, 112) if eyes else (23, 82, 135, 148)
    im = stage(title + "     /     同窗对照，底行为 A 的独立试笔", 1792, 3 * 302 + 2 * 305 + 56)
    for j, name in enumerate(["stand", "ball", "joy"]):
        for i, c in enumerate("OABC"):
            x, y = i * 448, 76 + j * 302
            im.paste(slate, (x, y, x + 448, y + 264))
            put(im, crop(c, name, box), x, y, 448)
            text(im, x + 16, y + 269, f"{c}    ·    " + ["站", "探", "笑"][j], 20)
    text(im, 24, 993, "A   /   " + ("视线与帘缘" if eyes else "开合与藏齿"), 24)
    for k, n in enumerate(details):
        x, y = k % 3 * 590 + 60, 1038 + k // 3 * 305
        put(im, crop("A", n, box), x, y, 448)
        text(im, x + 12, y + 264, words[k], 20)
    im.save(root / ("eyes.png" if eyes else "mouth.png"))


def history():
    src = pic(root.parent / "v24/identity.png")
    im = stage("探球    /    同动作，不同时钟    ·    下排为本轮三案", 1440, 1060)
    for i, name in enumerate(
        [
            "V2.1  O   F217",
            "V2.3.1   F084",
            "V2.4   F084   ·   已撤选",
            "A   原格精修",
            "B   软团",
            "C   雪里簪梅",
        ]
    ):
        x, y = 480 * (i % 3), 76 + 530 * (i // 3)
        if i < 3:
            a = 25 + i * 504
            im.paste(src.crop((a, 90, a + 480, 570)), (x, y))
            im.paste("#33455c", (x, y, x + 130, y + 32))
        else:
            im.paste("#33455c", (x, y, x + 480, y + 480))
            put(im, read("ABC"[i - 3], "ball"), x, y, 480)
        text(im, x + 16, y + 486, name, 23)
    im.save(root / "history.png")
    im = stage("同案试密度    /    C    ·    左：192 简绣 ×2     右：384 细绣 ×1", 1152, 652)
    for i, n in enumerate(["light", "stand"]):
        put(im, read("C", n), 96 + 576 * i, 76, 384)
        put(im, crop("C", n, (30, 56, 126, 100)), 576 * i, 464, 576)
    im.save(root / "density.png")


def scenes():
    # F 街保留旧母女；仅跳过 192 方格的旧演员，旧图本身不改。
    tint = life.tint_actor
    with patch.object(life, "tint_actor", lambda a, *args: tint(a, *args) if a.width != 192 else None):
        street = life.street().convert("RGB")
    film = art / "film"
    door = pic(film / "porch.png")
    door.alpha_composite(pic(film / "hinges.png").crop((168, 1024, 336, 1280)), (116, 27))
    door.alpha_composite(pic(film / "spill.png"), (0, 221))
    bridge = pic(film / "bridge.png").convert("RGB")
    ball = pic(film / "ball.png").crop((0, 0, 64, 64))
    # 左上是画格落点，不按非透明框重新居中。
    settings = [
        ("街市", "stand", street, 378, 297, 102, (0.94, 0.84, 0.86)),
        ("桥头", "ball", bridge, 122, 33, 384, (0.94, 0.93, 0.99)),
        ("门灯", "up", door.crop((0, 0, 800, 450)).convert("RGB"), 396, 130, 288, (1, 0.92, 0.86)),
    ]
    board = stage("回灯渡    /    街市原距、桥头试掌与暖灯望门", 2400, 4 * 495)
    for j, (label, name, scene, x, y, size, gain) in enumerate(settings):
        for i, c in enumerate(order):
            bg = scene.copy()
            shadow = ImageDraw.Draw(bg, "RGBA")

            def foot(cx, cy, r, h=3):
                shadow.ellipse(
                    [
                        x + round(v * size / 192) if k % 2 == 0 else y + round(v * size / 192)
                        for k, v in enumerate((cx - r, cy - h, cx + r, cy + h))
                    ],
                    fill=(16, 22, 48, 131),
                )

            foot(96, 187, 63, 5)
            foot(141, 189, 13, 2)
            if name == "ball":
                foot(71, 176, 15)
                foot(15, 190, 13, 2)
                put(bg, ball, x - 2, y + 320, 64)
            else:
                foot(49, 189, 13, 2)
            im = read(c, name)
            im = im.point([round(n * fac) for fac in (*gain, 1) for n in range(256)])
            put(bg, im, x, y, size)
            board.paste(bg, (800 * j, 76 + 495 * i))
            text(board, 800 * j + 25, 530 + 495 * i, f"0{i + 1}     /     {label}", 22)
    board.save(root / "scenes.png")


def phone(folder):
    board = stage("窄屏试看    /    Chrome 视口截图按 CSS 宽度排版，非真机", 1300, 2040)
    x = 30
    for width, dpr in [(360, 2), (390, 3), (430, 3)]:
        text(board, x, 82, f"{width} CSS px    /    DPR {dpr}", 23)
        for i in range(-1, len(order)):
            suffix = "" if i < 0 else f"-{i}"
            im = pic(folder / f"{width}{suffix}.png")
            w, h = im.width // dpr, im.height // dpr
            if i < 0:
                assert (w, h) == (width, 860)
                y = 126
            else:
                assert width - 30 < w <= width and abs(h - w * 9 / 16) <= 2
                y = 1040 + i * 274
                text(board, x, y - 30, f"0{i+1}    /    桥头", 19)
            board.paste(im.resize((w, h), Image.Resampling.BOX), (x + (width - w) // 2, y))
        x += width + 30
    board.save(root / "phone.png")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--phone"]:
        phone(Path(sys.argv[2]))
        sys.exit()
    verify()
    for c in order:
        for n in poses:
            a = read(c, n)
            z = 2 if c == "C" else 1
            assert a.size == (192 * z, 192 * z) and {n for _, n in a.getchannel("A").getcolors()} == {0, 255}
            assert a.getbbox()[3] == 190 * z
            assert (
                a.getchannel("A").crop((0, 190 * z - 1, a.width, 190 * z)).tobytes()
                == read("O", n).getchannel("A").crop((0, 189, 192, 190)).resize((a.width, 1), 0).tobytes()
            )
    lineup(order, ["stand"], "blind", "回灯渡    /    先看神态，记住一个号码")
    lineup("OABC", list(poses), "poses", "同一格底，五种招呼    /    O 为原片，后三列为试稿")
    lineup("OBC", list(poses), "best", "原版与两种试选    /    B 亲近感 · C 节庆感，非定稿")
    faces(True)
    faces(False)
    history()
    scenes()
