"""Two contact sheets, same camera and crop across versions. Read the actual films."""

from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from score import pose, screen

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "v55"
INK = "#592619"
RED = "#a82b1f"
GOLD = "#af7330"
SAMPLES = [
    ("侧跑 · 卸力与收趾", [62, 65, 68, 71], (518, 474)),
    ("试探 · 腕先抬，趾再翻", [233, 238, 243, 251], (828, 454)),
    ("后掌 · 掀跟与离地", [309, 312, 314, 319], (612, 456)),
    ("落掌 · 交替接重", [332, 335, 339, 346], (800, 471)),
    ("送信 · 前后换撑", [401, 407, 413, 418], (653, 513)),
    ("松结 · 信底落定", [478, 482, 487, 493], (888, 568)),
    ("行礼 · 屈腕再起身", [506, 514, 522, 542], (706, 594)),
]
TURN = [
    ("转侧 · 眉眼与鼻饰", [55, 56, 57, 58], None),
    ("转侧 · 颊须与下颌", [59, 60, 61, 62], None),
    ("回正 · 远眼再露", [99, 100, 101, 102], None),
    ("回正 · 再看收信人", [103, 104, 105, 106], None),
]


def read(path, indices):
    film = cv.VideoCapture(str(path))
    data = {}
    for i in range(max(indices) + 1):
        assert film.grab()
        if i in indices:
            ok, frame = film.retrieve()
            assert ok
            data[i] = frame
    film.release()
    return data


def draw(name, rows, title, note):
    h = 1112 if rows is TURN else 708
    image = Image.new("RGB", (2340, h * len(rows) + 220), "#f5e6ce")
    pen = ImageDraw.Draw(image)

    def text(pos, label, size, color=INK, face="msyh.ttc"):
        pen.text(
            pos, label, font=ImageFont.truetype(face, size), fill=color, anchor="lm"
        )

    text((68, 95), title, 76, RED, "simkai.ttf")
    text((980, 100), note, 34)
    text((2030, 100), "金绣  /  伍·陆", 32, GOLD)
    want = {f for _, frames, _ in rows for f in frames}
    for v, src in enumerate([OLD, ROOT]):
        images = read(src / "greet.mp4", want)
        for i, (label, frames, center) in enumerate(rows):
            y = 175 + i * h
            if not v:
                text((66, y + 25), label, 38, RED)
                pen.line((610, y + 25, 2270, y + 25), GOLD, 1)
            height = (h - 104) // 2
            top = y + 64 + v * (height + 5)
            text((64, top + height // 2), ("5.5", "5.6")[v], 40, RED if v else INK)
            for j, f in enumerate(frames):
                p = pose(f)
                xy = screen(p.face[:2], p.scale) if center is None else np.array(center)
                x0 = 164 + 530 * j
                focus = xy * 1.5
                if center is None:
                    focus[0] += 10
                    focus[1] -= 4
                focus[1] = np.clip(focus[1], height / 2, 1079 - height / 2)
                frame = cv.getRectSubPix(
                    images[f], (524, height), tuple(map(float, focus))
                )
                image.paste(Image.fromarray(frame[:, :, ::-1]), (x0, top))
                if v == 0:
                    pen.rectangle((x0, top, x0 + 77, top + 35), fill=INK)
                    text((x0 + 9, top + 17), f"F{f:03}", 23, "#fff4df")
    image.save(ROOT / name, subsampling=0, quality=95)


if __name__ == "__main__":
    draw("turn.jpg", TURN, "回眸  ·  口鼻与远眼", "上排旧稿，下排新稿   /   每列同一格")
    draw(
        "detail.jpg",
        SAMPLES,
        "足下  ·  起落与承重",
        "上排旧稿，下排新稿   /   同一机位原幅裁切",
    )
