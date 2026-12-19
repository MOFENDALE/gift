"""Rebuild the album media, or check its decoded cuts against the master."""

import csv
import io
import math
import os
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from render import encode
from score import FEET, pose

CUTS = {"rise": (0, 210), "steps": (210, 375), "hello": (375, 540)}
KEYS = (
    0,
    50,
    88,
    119,
    143,
    158,
    185,
    232,
    270,
    307,
    344,
    375,
    382,
    392,
    414,
    449,
    456,
    474,
    495,
    539,
)


def timing():
    stream = io.StringIO()
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(
        [
            "frame",
            "x",
            "y",
            "scale",
            "hipDX",
            "hipDY",
            "shoulderDX",
            "shoulderDY",
            "headDX",
            "headDY",
            "roll",
            "nearEar",
            "farEar",
            "lookX",
            "lookY",
            "blink",
            "smile",
            "tail",
            "turnPaw",
        ]
        + [k + label for k in FEET for label in ("X", "GroundY", "Lift", "Pitch")]
    )
    anchors = {}
    for f in range(540):
        p = pose(f)
        row = [
            f,
            p.x,
            p.y,
            p.s,
            p.hx,
            p.hy,
            p.cx,
            p.cy,
            p.nx,
            p.ny,
            p.roll,
            p.ear,
            p.farEar,
            p.gx,
            p.gy,
            p.blink,
            p.smile,
            p.tail,
            p.offer,
        ]
        for k, (x, y, h, a) in p.feet.items():
            point = p.x + (x - 640) * p.s, p.y + (y - 1200) * p.s
            row.extend((*point, h * p.s, a))
            if h > 0:
                anchors.pop(k, None)
            else:
                assert math.dist(point, anchors.setdefault(k, point)) < 1e-5, (f, k)
        assert {"near", "far"} & anchors.keys() and {"hind", "back"} & anchors.keys(), f
        if 436 <= f < 518:
            assert len(anchors) == 3 and "far" not in anchors
        out.writerow(round(x, 5) for x in row)
    return stream.getvalue().encode()


def split(root):
    for name, (start, end) in CUTS.items():
        subprocess.run(
            [
                os.getenv("FFMPEG", "ffmpeg"),
                "-v",
                "error",
                "-y",
                "-ss",
                str(start / 30),
                "-i",
                str(root / "home.mp4"),
                "-frames:v",
                str(end - start),
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                str(root / f"{name}.mp4"),
            ],
            check=True,
        )


def read(path, count, width):
    video = cv.VideoCapture(str(path))
    assert video.isOpened() and abs(video.get(cv.CAP_PROP_FPS) - 30) < 0.001, path
    for f in range(count):
        ok, bgr = video.read()
        assert ok and bgr.shape == (width * 9 // 16, width, 3), (path, f)
        yield bgr
    assert not video.read()[0], path
    video.release()


def check(root, write):
    board = Image.new("RGB", (2560, 5 * 600), "#fff9ef")
    pen = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=23)
    clips = (
        im
        for name, (a, b) in CUTS.items()
        for im in read(root / f"{name}.mp4", b - a, 1920)
    )
    margins = []
    for f, (im, segment, _) in enumerate(
        zip(
            read(root / "home.mp4", 540, 1920),
            clips,
            read(root / "draft.mp4", 540, 1280),
            strict=True,
        )
    ):
        assert np.array_equal(im, segment), ("different cut", f)
        x, y, w, h = cv.boundingRect(cv.inRange(im, (0, 0, 0), (175, 165, 255)))
        margins.append(min(x, y, 1920 - x - w, 1080 - y - h))
        assert w > 480 and h > 350 and margins[-1] > 8, f
        if f <= 50:
            # With the chin down the back still arches, while the belly rests on the floor.
            back = 475 + np.flatnonzero(im[475:, 451, 1] < 140)[0]  # Below the flicking ear.
            assert 530 <= back <= 555, ("resting back", f, back)
            floor = np.flatnonzero(im[:, 600, 1] < 140)[-1]
            assert 761 <= floor <= 767, ("belly contact", f, floor)
        if f == 140:
            # At push-off, a strip of unpainted paper used to show between chin and forelegs.
            assert im[597:600, 717:722, 1].max() < 140, "open chest seam"
        if f in KEYS:
            i = KEYS.index(f)
            bx = i % 4 * 640
            by = i // 4 * 600
            image = Image.fromarray(cv.cvtColor(im, cv.COLOR_BGR2RGB))
            cx = x + w // 2
            cy = y + h // 2
            r = math.ceil(max(w / 2 + 18, (h / 2 + 18) * 640 / 548))
            box = Image.new(
                "RGB", (2 * r, round(2 * r * 548 / 640)), image.getpixel((0, 0))
            )
            box.paste(image, (r - cx, box.height // 2 - cy))
            board.paste(box.resize((640, 548), Image.Resampling.LANCZOS), (bx, by))
            pen.text(
                (bx + 320, by + 567),
                f"F{f:03d}",
                anchor="mm",
                font=font,
                fill="#893927",
            )
    dest = root / "keys.jpg"
    if write:
        board.save(dest, quality=97, subsampling=0)
    assert Image.open(dest).size == board.size
    assert (root / "exposure.csv").read_bytes().replace(b"\r\n", b"\n") == timing()
    print(
        "Decoded 540+540 and three pixel-identical cuts. Minimum dark contour clearance:",
        min(margins),
    )


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(exist_ok=True, parents=True)
    if "--check" not in sys.argv:
        (dest / "exposure.csv").write_bytes(timing())
        encode(dest / "home.mp4", 0, 540, 1920)
        split(dest)
        encode(dest / "draft.mp4", 0, 540, 1280, True)
    check(dest, "--check" not in sys.argv)
