"""07 主人视角；08 梅信。时间均为各自镜内 30 Hz 零基帧。"""

import math
import os
import subprocess
import sys
from pathlib import Path

import cv2 as cv
from fur import EAR, Stage
from PIL import Image
from plates import plate
from render import lobe
from score import at, beat, pose
from silk import gift, present

# When the cheek comes forward it no longer rests on the shoulder trim.
CLOSE_HEAD = cv.max(
    EAR,
    plate(
        [
            (443, 573),
            (498, 570),
            (525, 679),
            (467, 669),
            (455, 647),
            (444, 639),
            (438, 603),
        ]
    ),
)

cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
LENGTH = {7: 240, 8: 195}
FILM_WIDTH = 2560  # Same final downsample as the V4.4 master.


def meet(f):
    # Walk on the inherited footprints. The last foot plants before the nose comes through.
    t = min(382, max(210, 210 + (f - 26) * 172 / 118))
    p = pose(t)
    p.breath = math.sin((f + 12) * math.pi / 37)
    p.ear = max(
        p.ear,
        beat(f, 5, 11, 12, 20),
        0.54 * beat(f, 152, 157, 159, 172),
        0.43 * beat(f, 215, 219, 221, 231),
    )
    p.farEar = max(
        p.farEar, 0.84 * beat(f, 10, 16, 18, 25), 0.4 * beat(f, 160, 166, 169, 179)
    )
    p.gx, p.gy = at(
        f,
        (0, 7, 4),
        (8, 8, 6),
        (15, -6, -8),
        (27, -6, -8),
        (56, -4, -3),
        (98, -7, -6),
        (128, -6, -5),
        (143, -8, -9),
        (154, -7, -10),
        (167, -5, -2),
        (179, -5, 2),
        (208, -8, 0),
        (224, -6, -8),
    )
    p.smile = at(
        f,
        (0, 0.33),
        (16, 0.33),
        (26, 0.74),
        (55, 0.85),
        (115, 0.93),
        (140, 0.77),
        (154, 0.86),
        (167, 0.4),
        (181, 0.17),
        (207, 0.2),
        (218, 0.43),
        (233, 0.923),
    )
    p.blink = max(
        beat(f, 77, 80, 81, 86),
        at(
            f,
            (0, 0.14),
            (10, 0.14),
            (16, 0),
            (167, 0),
            (174, 0.22),
            (182, 0.97),
            (186, 1),
            (203, 1),
            (210, 0.8),
            (218, 0.13),
            (225, 0),
        ),
    )
    p.nx += at(
        f,
        (0, -17),
        (10, -17),
        (23, 9),
        (35, 0),
        (144, 0),
        (156, 1),
        (170, 39),
        (182, 53),
        (207, 29),
        (227, -3),
    )
    p.ny += at(
        f,
        (0, 19),
        (10, 20),
        (22, -14),
        (34, 0),
        (144, 0),
        (152, -27),
        (170, 53),
        (182, 65),
        (201, -10),
        (211, -17),
        (222, 3),
        (238, -8),
    )
    p.roll += at(
        f,
        (0, -2),
        (9, -2),
        (21, 5.4),
        (34, 0),
        (135, 0),
        (151, -3.5),
        (170, 8),
        (182, 14),
        (192, 7),
        (204, -6),
        (225, -3),
        (237, 4.6),
    )
    p.cy += at(f, (144, 0), (154, -14), (175, 28), (191, 16), (209, -13), (229, 0))
    p.cx += at(f, (144, 0), (155, -4), (177, 26), (201, 24), (228, 0))
    p.tail += at(
        f,
        (0, -7),
        (10, -9),
        (23, 9),
        (34, 0),
        (145, 0),
        (160, -16),
        (185, 6),
        (216, -3),
    )
    p.press = beat(f, 167, 185, 201, 220)
    # Foreground parallax: lean into the owner's eye line, not a crop of the full frame.
    z, p.lean, p.side, dy = at(
        f,
        (132, 1, 1, 0, 0),
        (151, 1.0, 1.01, 0, 0),
        (157, 1.045, 1.07, 0, 17),
        (169, 1.52, 1.26, 71, 5),
        (182, 2.01, 1.58, 215, 3),
        (192, 2.06, 1.6, 207, -17),
        (205, 1.96, 1.51, -4, -10),
        (217, 1.56, 1.28, -33, 60),
        (232, 1.24, 1.15, -33, 150),
        (239, 1.24, 1.15, -33, 150),
    )
    p.x = 1340 + (p.x - 147 - 1340) * z
    p.y = 452 + (p.y - 452) * z + dy
    p.s *= z
    return p


class Visit(Stage):
    close = False

    def paint(self, rgb, m, box, warp):
        if (
            self.ox + box[0] * self.s >= self.w
            or self.oy + box[1] * self.s >= self.h
            or self.ox + box[2] * self.s <= 0
            or self.oy + box[3] * self.s <= 0
        ):
            return
        if self.close:
            m = CLOSE_HEAD
        if self.close and self.p.press:
            # Let the near cheek turn into the glass. Keep the brow and chin lines intact.
            press = self.p.press

            def cheek(x, y):
                u, v = warp(x, y)
                turn = lobe(u, v, 834, 514, 390, 338)
                pad = lobe(u, v, 550, 626, 154, 102)
                return u - press * (
                    53 * turn + pad * (u - 550) * 0.19
                ), v + press * pad * (v - 626) * 0.31

            return super().paint(rgb, m, box, cheek)
        return super().paint(rgb, m, box, warp)

    def leg(self, key):
        if key == "far" and hasattr(self.p, "pin"):
            gift(self)
        super().leg(key)

    def head(self):
        p = self.p
        if not hasattr(p, "lean"):
            return super().head()
        original = self.ox, self.oy, self.s
        self.close = True
        try:
            self.ox += (775 + p.nx) * self.s * (1 - p.lean) + p.side * self.k
            self.oy += (550 + p.ny) * self.s * (1 - p.lean)
            self.s *= p.lean
            super().head()
        finally:
            self.ox, self.oy, self.s = original
            self.close = False


def frame(clip, f, width):
    arrange = {7: meet, 8: present}[clip]
    stage = Visit(arrange(f), FILM_WIDTH if width == 1920 else width)
    stage.lag = arrange(max(0, f - 3))
    image = stage.compose()
    if width == 1920:
        return cv.resize(image, (1920, 1080), interpolation=cv.INTER_AREA)
    return image


def sheet(clip, path, seq, width=448):
    h = width * 9 // 16
    grid = Image.new("RGB", (width * 4, h * math.ceil(len(seq) / 4)), "#fff9ef")
    for i, f in enumerate(seq):
        grid.paste(Image.fromarray(frame(clip, f, width)), (i % 4 * width, i // 4 * h))
    grid.save(path, quality=96)


def encode(clip, path, width):
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-y",
        "-filter_threads",
        "1",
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
        "1",
        "-g",
        "15",
        "-sc_threshold",
        "0",
        "-bf",
        "0",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(path),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for f in range(LENGTH[clip]):
            if not f % 30:
                print(f, flush=True)
            enc.stdin.write(frame(clip, f, width).tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("ffmpeg")


if __name__ == "__main__":
    clip = int(sys.argv[1])
    path = Path(sys.argv[2])
    width = int(sys.argv[3])
    seq = list(map(int, sys.argv[4:]))
    if seq:
        sheet(clip, path, seq, width)
    else:
        encode(clip, path, width)
