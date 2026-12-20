"""Decoded film windows, consistent turnarounds and regression checks."""

import sys

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shoot import COUNTS, HERE, head, render, testpose


def label(draw, pos, text, size=34, red=False):
    name = "msyhbd" if red else "msyh"
    font = ImageFont.truetype("C:/Windows/Fonts/" + name + ".ttc", size)
    draw.text(pos, text, font=font, anchor="lm", fill=("#9e2c1c" if red else "#543429"))


def plate(title, note, h):
    paper = Image.new("RGB", (2400, h), (255, 248, 238))
    draw = ImageDraw.Draw(paper)
    label(draw, (68, 98), title, 70, True)
    label(draw, (1920, 98), "平安镇   /   4.9", 45, True)
    label(draw, (70, 198), note, 36)
    draw.line((66, 251, 2334, 251), fill="#bd985c", width=3)
    return paper, draw


def decoded(shot, points):
    cap = cv.VideoCapture(str(HERE / (shot + ".mp4")))
    assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 30
    largest = 0
    frames = {}
    for f in range(COUNTS[shot]):
        ok, bgr = cap.read()
        assert ok and bgr.shape == (1080, 1920, 3), f
        assert abs(cap.get(cv.CAP_PROP_POS_MSEC) * 0.03 - f) < 0.05, f
        fg = bgr[:, :, 1] < 132
        assert not (fg[[0, -1], :].any() or fg[:, [0, -1]].any()), f
        if f in points:
            rgb = cv.cvtColor(bgr, cv.COLOR_BGR2RGB)
            raw = render(shot, f)
            err = cv.absdiff(rgb, raw)
            # A whole-frame mean hides a changed contact or an eye swap.
            tile = cv.resize(err.astype("f"), (40, 24), interpolation=cv.INTER_AREA)
            e = float(tile.mean(axis=2).max())
            assert e < 17, (f, e)
            largest = max(e, largest)
            frames[f] = Image.fromarray(rgb)
    assert not cap.read()[0]
    cap.release()
    print(shot, len(frames), round(largest, 2))
    return frames


def faces():
    keys = [0, 53, 173, 222]
    frames = decoded(
        "head",
        keys
        + [
            20,
            33,
            46,
            49,
            59,
            68,
            71,
            74,
            89,
            90,
            93,
            104,
            114,
            129,
            135,
            158,
            195,
            239,
        ],
    )
    board, d = plate(
        "认一认金绣   /   同一开口量看转面",
        "上三排只改朝向。最下排取自转面成片，留意远眼收窄、鼻球与须根的距离。",
        2680,
    )
    for i, angle in enumerate(
        [-90, -58, -35, 0, 35, 58, 90, -112, -138, -160, 180, 160, 138, 112]
    ):
        p = testpose(0)
        p.yaw = angle
        p.x, p.y, p.s = 480, 443, 1.10
        p.gx = p.gy = p.roll = p.ear = 0
        p.smile = 0.74
        raw = np.full((940, 960, 3), (255, 248, 238), np.uint8)
        head(raw, p)
        side = ("左" if angle < 0 else "右") + str(abs(angle)) + "°"
        if angle in [0, 180]:
            side = "正面" if angle == 0 else "正背"
        x0, y0, w = (52 + (i % 7) * 328, 302 + (i // 7) * 463, 328)
        pic = Image.fromarray(raw).resize(
            (w, round(w * 940 / 960)), Image.Resampling.LANCZOS
        )
        board.paste(pic, (x0, y0))
        label(d, (x0 + 100, y0 + 359), side, 32, True)
    for i, angle in enumerate([-44, 0, 44]):
        p.yaw = angle
        raw[:] = (255, 248, 238)
        head(raw, p)
        board.paste(
            Image.fromarray(raw).resize((745, 730), Image.Resampling.LANCZOS),
            (75 + 752 * i, 1192),
        )
    for i, (f, text) in enumerate(
        zip(keys, ["安静", "微张", "合眼", "笑开"], strict=True)
    ):
        x = 57 + i * 575
        pic = (
            frames[f]
            .crop((420, 0, 1500, 1080))
            .resize((570, 570), Image.Resampling.LANCZOS)
        )
        board.paste(pic, (x, 1950))
        label(d, (x + 126, 2556), f"F{f:03}   {text}", 38, True)
    board.save(HERE / "faces.jpg", quality=96, subsampling=0)


def chase():
    notes = {
        0: "站稳",
        18: "眼睛找尾尖",
        40: "头先回正",
        57: "肩转，腰弯",
        70: "前足换撑",
        89: "背披露出",
        101: "头转到背面",
        116: "髋随后赶上",
        136: "向右接步",
        155: "收低待扑",
        166: "后腿蹬出",
        178: "两掌扑空",
        207: "歪头再找",
        245: "眯眼一笑",
        269: "松肩停稳",
    }
    frames = decoded(
        "06", list(notes) + [36, 37, 44, 45, 90, 127, 135, 151, 162, 169, 170, 203]
    )
    board, d = plate(
        "差一点就捉到了   /   九秒追尾",
        "固定镜头。上下排用同一画幅，找耳钱、肩线、尾根与落地的爪，最后看它把重心收回。",
        2810,
    )
    for i, (f, text) in enumerate(notes.items()):
        x, y = 51 + i % 3 * 768, 301 + i // 3 * 494
        board.paste(frames[f].resize((752, 423), Image.Resampling.LANCZOS), (x, y))
        label(d, (x + 50, y + 449), f"F{f:03}", 35, True)
        label(d, (x + 203, y + 449), text)
    board.save(HERE / "chase.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    for name in sys.argv[1:] or COUNTS:
        {"head": faces, "06": chase}[name]()
