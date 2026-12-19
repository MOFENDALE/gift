"""Golden Brocade · static camera. Supply the v44 directory on PYTHONPATH."""

import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from fur import Stage, a, body, ease, source
from score import at, beat, pose, smooth

LENGTH = {"idle": 360, "01": 210, "02": 162, "listen": 210, "home": 540}


# One breath follows another, but the holds are unequal. Zero slope across a loop.
def air(f):
    return at(
        f % 360,
        (0, -0.68),
        (33, 0.69),
        (85, -0.74),
        (92, -0.74),
        (128, 0.97),
        (177, -0.62),
        (205, 0.48),
        (243, -0.84),
        (255, -0.84),
        (297, 0.79),
        (344, -0.68),
        (360, -0.68),
    )


def score(shot, f):
    if shot == "home":
        p = pose(f)
        t = smooth((f - 135) / 47)
        p.breath = p.breath * t + (1 - t) * air(f + 8)
        p.flank = air(f + 1) * (1 - t) + 0.42 * t * pose(max(f - 5, 0)).breath
        return p
    p = pose(0)
    p.f = f
    p.x, p.y, p.s = 975, 900, 0.858
    p.breath = air(f)
    p.flank = air(f - 7)
    p.blink = 1
    p.gx, p.gy = -4, 3
    if shot == "idle":
        p.ear = 0.29 * beat(f, 103, 110, 111, 125)
        p.farEar = 0.12 * beat(f, 111, 116, 119, 134)
        p.tail += 3.1 * beat(f, 214, 242, 247, 285) - 0.82 * beat(f, 269, 292, 301, 332)
        p.roll += 0.39 * beat(f, 83, 163, 170, 256)
    elif shot == "01":
        p.breath = air(f - 209)
        p.flank = air(f - 216)
        p.blink = at(
            f,
            (0, 0.07),
            (25, 0.24),
            (38, 0.88),
            (51, 0.37),
            (73, 0.64),
            (84, 0.53),
            (112, 1),
            (204, 1),
        )
        p.ear = 0.37 * beat(f, 38, 44, 45, 56) + 0.26 * beat(f, 144, 148, 149, 161)
        p.farEar = 0.21 * beat(f, 47, 53, 55, 65)
        p.tail += at(f, (0, 7), (29, 1), (64, 3), (111, -2), (150, 1), (177, 0))
        p.ny += at(f, (0, -40), (26, -34), (46, -17), (65, -21), (111, -4), (126, 0))
        p.nx += at(f, (0, 11), (54, 4), (119, 0))
        p.roll -= 2.3 * (1 - smooth((f - 14) / 91))
        p.gy = at(f, (0, 2), (24, 6), (54, 9), (96, 8))
    elif shot == "02":
        p.breath = air(f - 161) * smooth((f - 108) / 49) + air(f) * (
            1 - smooth((f - 108) / 49)
        )
        p.flank = air(f - 168) * smooth((f - 108) / 49) + air(f - 7) * (
            1 - smooth((f - 108) / 49)
        )
        p.ear = 0.87 * beat(f, 7, 13, 15, 27) + 0.31 * beat(f, 72, 77, 80, 91)
        p.farEar = 0.75 * beat(f, 12, 19, 20, 32)
        p.blink = at(
            f,
            (0, 1),
            (17, 1),
            (24, 0.41),
            (33, 0),
            (101, 0),
            (117, 0.17),
            (140, 1),
            (161, 1),
        )
        p.gx, p.gy = at(
            f,
            (0, -4, 3),
            (20, -1, 4),
            (29, 10, -6),
            (47, 6, -8),
            (66, 1, -5),
            (97, 2, -6),
            (117, 5, 0),
            (135, 1, 6),
            (161, -4, 3),
        )
        p.ny -= at(
            f, (0, 0), (30, 0), (54, 82), (71, 76), (92, 68), (111, 64), (144, 0)
        )
        p.nx += 21 * beat(f, 32, 56, 88, 141)
        p.roll += at(
            f, (0, 0), (38, 0), (52, -2), (71, 5.1), (87, 4.5), (108, 1.8), (139, 0)
        )
        p.tail += 7 * beat(f, 48, 72, 76, 104) - 1.5 * beat(f, 96, 116, 119, 132)
        p.smile = 0.14 * beat(f, 63, 85, 94, 119)
    elif shot == "listen":
        # V4.3 performance landmarks (in 30 Hz frames): two high pricks and the head settling.
        p.x, p.y, p.s = 965, 925, 0.94
        p.blink = max(
            beat(f, 17, 20, 21, 26),
            beat(f, 129, 134, 138, 146),
            beat(f, 175, 178, 179, 183),
        )
        p.ear = beat(f, 31, 36, 37, 46) + 0.44 * beat(f, 100, 104, 105, 113)
        p.farEar = beat(f, 37, 42, 43, 53)
        p.gx, p.gy = at(
            f,
            (0, -3, 4),
            (42, -3, 4),
            (48, -7, -7),
            (101, -6, -8),
            (130, -5, -7),
            (141, -3, -3),
            (170, -3, 4),
        )
        up = beat(f, 47, 67, 127, 173)
        p.ny += -9 - 50 * up + 4 * beat(f, 166, 176, 178, 192)
        p.nx -= 10 * up
        p.roll += (
            5.6 * beat(f, 69, 91, 115, 152) - 1.3 * up + 0.7 * beat(f, 80, 88, 89, 99)
        )
        p.tail += (
            12 * beat(f, 56, 72, 76, 94)
            - 3.7 * beat(f, 87, 98, 101, 124)
            + 4.9 * beat(f, 125, 137, 139, 161)
        )
    else:
        raise ValueError(shot)
    return p


@lru_cache(None)
def thigh():
    rgb = source("flank").copy()
    m = a.mask(
        [
            (164, 552),
            (188, 495),
            (244, 467),
            (280, 469),
            (299, 494),
            (312, 515),
            (319, 530),
            (322, 560),
            (313, 581),
            (295, 611),
            (272, 628),
            (253, 634),
            (231, 638),
            (212, 637),
            (199, 632),
            (187, 624),
            (169, 608),
            (154, 575),
        ],
        rgb.shape[:2],
    )
    rgb = cv.convertScaleAbs(rgb, alpha=0.71, beta=4)
    return rgb, m


@lru_cache(None)
def pad():
    # Keep the left selvedge behind the hem as the hind paw comes forward.
    pic, cut = body()
    cut = cut.copy()
    cut[:, :249] = 0
    # The small locks catch light on the ground. Shape the inked contact edge
    # between the belly whorl and the front of the chest, without moving the crease.
    y, x = np.mgrid[973:1065, 306:722].astype("float32")
    tips = np.interp(
        x,
        [
            306,
            326,
            352,
            360,
            377,
            382,
            414,
            420,
            436,
            448,
            490,
            514,
            538,
            554,
            577,
            601,
            618,
            639,
            651,
            672,
            685,
            707,
            721,
        ],
        [0, 1, -2, 3, -2, 1, -3, 3, 0, -2, 2, 0, -3, 3, 1, 3, 0, -1, -7, -9, -7, -1, 0],
    ).astype("float32")
    v = y + tips * ease((y - 980) / 46)
    pic = pic.copy()
    for part in [cut, pic]:
        part[973:1065, 306:722] = cv.remap(part, x, v, cv.INTER_CUBIC)
    return pic, cut


# At the moving tail base, the print of the cape also contains a fleck of C's paper.
CLOTH = a.CAPE.copy()
CLOTH[785:798, 196:210][a.C[785:798, 196:210, 1] > 152] = 0


class Cub(Stage):
    def paint(self, rgb, mask, box, warp):
        super().paint(rgb, CLOTH if mask is a.CAPE else mask, box, warp)

    def __init__(self, shot, f, width):
        p = score(shot, f)
        super().__init__(p, width)
        self.lag = score(shot, max(0, f - 3))
        self.bent = 1 - smooth((f - 122) / 22) if shot == "home" else 1

    def trunk(self):
        super().trunk(pad())
        if not self.bent:
            return
        p = self.p

        # The near haunch sits between hip and paw. Fold it under the hem as its foot replants.
        def fold(x, y):
            shift = 1 - self.bent
            u = (x - p.hx - 224 - 99 * shift) / 1.25 + 224
            v = (y - 1162 + 109 * shift + 0.00046 * (x - 275) ** 2) / 1.04 + 631
            return u, v

        self.shade(205 + p.hx, 1169, 155, 25, 0.39 * self.bent)
        self.paint(*thigh(), (15, 722, 450, 1208), fold)


def frame(shot, f, width=1920):
    w = width * 4 // 3 // 16 * 16
    im = Cub(shot, f, w).compose()
    return cv.resize(im, (width, width * 9 // 16), interpolation=cv.INTER_AREA)


def encode(target, width, frames, crf=14):
    cmd = [
        os.getenv("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        f"{width}x{width * 9 // 16}",
        "-pix_fmt",
        "rgb24",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-g",
        "15",
        "-sc_threshold",
        "0",
        "-bf",
        "0",
        "-preset",
        "fast",
        "-crf",
        str(crf),
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(target),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for f, image in enumerate(frames):
            if f % 90 == 0:
                print(target.stem, f, flush=True)
            proc.stdin.write(image.tobytes())
        proc.stdin.close()
        assert proc.wait() == 0


def make(out, shot, width=1920):
    encode(
        out / (shot + ".mp4"),
        width,
        (frame(shot, f, width) for f in range(LENGTH[shot])),
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(exist_ok=True, parents=True)
    for name in sys.argv[2:] or LENGTH:
        make(root, name, int(os.getenv("PROOF_WIDTH", "1920")))
