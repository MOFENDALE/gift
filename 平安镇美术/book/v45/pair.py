"""One decoder for both versions. The lower row is a 1:1 crop, not a second camera."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from deliver import read
from film import LENGTH, encode
from PIL import Image, ImageDraw
from score import camera
from sheets import INK, PAPER, RED, ROOT, font


def panels(root):
    count = LENGTH["home"]
    old = read(ROOT.parent / "v44/home.mp4", count, 1920)
    new = read(root / "home.mp4", count, 1920)
    page = Image.new("RGB", (1920, 96), PAPER)
    pen = ImageDraw.Draw(page)
    for x, title, color in [(0, "V4.4", INK), (960, "V4.5", RED)]:
        pen.text((x + 28, 19), title, color, font(46, True))
    labels = np.asarray(page).reshape(96, 2, 960, 3)[:, :, :200]
    for f, pair in enumerate(zip(old, new, strict=True)):
        cx, cy, _ = camera(f)
        x, y = round(cx) - 480, round(cy) - 479
        image = np.empty((1080, 1920, 3), np.uint8)
        for i, picture in enumerate(pair):
            side = image[:, i * 960 : (i + 1) * 960]
            side[:540] = cv.resize(picture, (960, 540), interpolation=cv.INTER_AREA)[
                :, :, ::-1
            ]
            side[540:] = picture[y : y + 540, x : x + 960, ::-1]
            np.minimum(side[:96, :200], labels[:, i], out=side[:96, :200])
        image[:, 959:961] = image[539:541, :] = (208, 173, 133)
        yield image


def check(root):
    decoded = read(root / "pair.mp4", LENGTH["home"], 1920)
    worst = 0
    for f, (image, picture) in enumerate(zip(panels(root), decoded, strict=True)):
        diff = cv.absdiff(image, cv.cvtColor(picture, cv.COLOR_BGR2RGB))
        err = diff.reshape(2, 540, 2, 960, 3).mean(axis=(1, 3, 4)).max()
        worst = max(worst, err)
        assert err < 4, (f, err)
    print("Comparison: 540 paired frames, worst panel MAE", round(worst, 3))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    if "--build" in sys.argv:
        encode(folder / "pair.mp4", 1920, panels(folder), crf=19)
    check(folder)
