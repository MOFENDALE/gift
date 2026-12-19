"""Actual toe/cloth mattes, support points and decoded streams. No render output."""

import math
import os
import re
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from silk import gift, present, textile
from visit import FILM_WIDTH, LENGTH, Stage, meet


class Silhouette(Stage):
    def paint(self, rgb, m, box, warp):
        ink = np.zeros_like(rgb)
        if rgb is textile("face")[0]:
            # Channel 0 remains the matte. Track the plum and split hem through the real warp.
            ink[278:289, 57:68, 1] = 255
            ink[392:403, 67:78, 2] = 255
        super().paint(ink, m, box, warp)

    def matte(self):
        mask = (
            cv.resize(self.rgb, (1920, 1080), interpolation=cv.INTER_AREA)[:, :, 0]
            < 128
        )
        self.rgb.fill(255)
        return mask


def supports(clip):
    planted = {}
    # After 151 the view follows the cheek. Before that it is a fixed-camera walk.
    for f in range(152 if clip == 7 else LENGTH[8]):
        p = meet(f) if clip == 7 else present(f)
        for name, (x, y, h, _) in p.feet.items():
            pt = (p.x + (x - 640) * p.s, p.y + (y - 1200) * p.s)
            if h > 0:
                planted.pop(name, None)
            else:
                assert math.dist(pt, planted.setdefault(name, pt)) < 1e-4, (
                    clip,
                    f,
                    name,
                )
        assert {"near", "far"} & planted.keys() and {"back", "hind"} & planted.keys(), f
        if clip == 8:
            assert len(planted) == (3 if 74 < f < 121 else 4), f
    assert len(planted) == 4
    if clip == 7:
        assert all(meet(f).feet == p.feet for f in range(152, LENGTH[7]))


def contact():
    overlaps = {}
    gaps = []
    motion = {}
    for f in range(LENGTH[8]):
        s = Silhouette(present(f), FILM_WIDTH)
        s.lag = present(max(0, f - 3))
        gift(s)
        if 102 <= f <= 114:
            motion[f] = [
                np.where(cv.subtract(s.rgb[:, :, c], s.rgb[:, :, 0]) > 128)[1].mean()
                for c in (1, 2)
            ]
        cloth = s.matte()
        s.leg("far")
        covered = cloth & s.matte()
        # The ear disc tucks behind the temple, but the plum clasp clears the whisker.
        s.head()
        head = s.matte()
        assert (cloth & head).any(), f
        pin = round((s.oy + s.p.pin[1] * s.s) / s.k)
        left = head[pin - 38 : pin + 12, ::-1].argmax(axis=1)
        right = cloth[pin - 38 : pin + 12].argmax(axis=1)
        gaps.append(int((left + right - 1920).min()))
        assert gaps[-1] > 20, (f, gaps[-1])
        if covered.any():
            y, x = np.where(covered)
            assert y.min() > 740 and x.min() > 1250, f
            overlaps[f] = len(x)
    assert list(overlaps) == list(range(88, 102)), overlaps
    assert 92 <= max(overlaps, key=overlaps.get) <= 98
    plum, hem = (max(motion, key=lambda f: motion[f][c]) for c in (0, 1))
    assert 2 <= hem - plum <= 3, (plum, hem)
    print("Rightmost plum and hem:", plum, hem)
    print("Clasp clearance:", min(gaps), "px; toe on silk:", overlaps)


def check_movie(path, n):
    run = subprocess.run(
        [
            os.getenv("FFMPEG", "ffmpeg"),
            "-hide_banner",
            "-xerror",
            "-threads",
            "1",
            "-i",
            str(path),
            "-filter_threads",
            "1",
            "-vf",
            "showinfo=checksum=0",
            "-an",
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.PIPE,
        check=True,
    )
    text = run.stderr.decode("utf-8", "replace")
    assert "Video: h264" in text and "frame_rate: 30/1" in text
    pics = re.findall(
        r"n:\s*(\d+) pts:.*?fmt:yuv420p .*?s:1920x1080 .*?iskey:(\d) type:(\w)", text
    )
    assert len(pics) == n, (path, len(pics))
    for f, (number, key, kind) in enumerate(pics):
        assert int(number) == f and int(key) == (f % 15 == 0) and kind in ("I", "P"), (
            path,
            f,
            key,
            kind,
        )
    print(path, n, "decoded")


if __name__ == "__main__":
    for clip, n in LENGTH.items():
        supports(clip)
        if len(sys.argv) > 1:
            check_movie(Path(sys.argv[1]) / f"{clip:02}.mp4", n)
    contact()
