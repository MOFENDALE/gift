"""V4.7 · 五段日常。保留 V4.5 原动作、镜头及采样率。"""

import argparse
import os
import runpy
import sys
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.parent / "v45"
sys.path[:0] = [str(ROOT), *(str(OLD / d) for d in ("stretch", "chase", "dear"))]

import animate
import chase
import cv2 as cv
import numpy as np
import robe
import visit


@lru_cache(None)
def sitting_cape():
    # The seated drawing has an ochre scallop instead of the C fleece.
    image = animate.sit()[1][0].copy()
    strip = image[615:656, 160:320]
    y, x = np.mgrid[615:656, 160:320]
    amber = np.all(strip == [234, 139, 61], axis=2)
    fringe = np.clip((654 - y) / 22, 0, 1)
    silk = np.float32([219, 164, 125] + fringe[..., None] * [36, 68, 78])
    dab = robe.Wash(silk, x - 160, y - 615).dab
    dab(
        "fff6db",
        0.95,
        "9 16/25 25 42 22 54 13/48 23 38 29 30 30/33 27/18 32 13 22 9 16",
    )
    dab("af6854", 0.62, "29 40/43 34 52 23 61 9/58 22 52 30 47 35/46 31/36 39")
    dab(
        "fff9df",
        0.94,
        "64 9/82 26 94 18 105 9/97 22 89 28 77 31/80 27/68 28 65 21 64 9",
    )
    dab("ab614d", 0.7, "91 40/99 34 110 17 108 8/117 24 112 32 123 33/108 39")
    strip[amber] = silk[amber]
    return image


class Cat(animate.Cat, robe.Stage):
    def __init__(self, clip, f, width):
        super().__init__(clip, f, width)
        # These two cloaks have their own 800-square paintings and motion fields.
        self.seated = clip == 3
        self.mantle = (animate.sit() if self.seated else animate.reach())[1][1]

    def paint(self, pic, matte, box, warp):
        if matte is not self.mantle:
            return super().paint(pic, matte, box, warp)
        super().paint(sitting_cape() if self.seated else pic, matte, box, warp)

        def lap(x, y):
            u, v = warp(x, y)
            if self.seated:
                return 375 + (u - 314) / 0.36, 958 + (v - 590) / 0.43
            return 375 + (u - 257) / 0.63, 958 + (v - 518) / 0.59

        super().paint(*robe.panel(), box, lap)


class Scene(chase.Scene, robe.Stage):
    """保留追尾时披面绕髋的轨迹，在 Stage.paint 内换衣。"""

    def paint(self, pic, matte, box, warp):
        if matte is not robe.a.CAPE:
            return super().paint(pic, matte, box, warp)

        def gathered(x, y):
            u, v = warp(x, y)
            lift = robe.ease((v - 740) / 219) * robe.ease((u - 206) / 192)
            return u, v + (47 - self.rest * 39) * lift

        super().paint(pic, matte, box, gathered)


class Visit(visit.Visit, robe.Stage):
    """近颊贴镜、挂带和触爪仍由原镜处理。"""


def check_panel(clip, path):
    # V4.5 also passes the gait tests. Compare the decoded clasp and cloud to the new ink.
    if clip in (3, 4):
        source = animate.frame(clip, 0, 1920)
    elif clip == 6:
        source = Scene(chase.pose(0), 1920).compose()
    else:
        source = visit.frame(clip, 0, 1920)
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        ok, bgr = cap.read()
        assert ok and source.shape == bgr.shape
    finally:
        cap.release()
    x, y = {3: (855, 776), 4: (661, 782), 6: (830, 724), 7: (368, 592), 8: (660, 772)}[
        clip
    ]
    box = np.s_[y - 22 : y + 52, x - 28 : x + 73]
    error = cv.absdiff(bgr[box], source[box][:, :, ::-1]).mean()
    assert error < 10, (path, "clasp", error)
    print(path.name, "clasp MAE", round(error, 2), flush=True)


def check(clip, path):
    check_panel(clip, path)
    if clip in (3, 4):
        tests = runpy.run_path(str(OLD / "stretch/check.py"))
        tests["score"]()
        tests["film"](path, clip)
    elif clip == 6:
        runpy.run_path(str(OLD / "chase/check.py"))["check"](path)
    else:
        tests = runpy.run_path(str(OLD / "dear/check.py"))
        tests["supports"](clip)
        tests["check_movie"](path, visit.LENGTH[clip])
        if clip == 8:
            tests["contact"]()


def run(clip, verify):
    target = ROOT / f"{clip:02}.mp4"
    module, name, cls = {
        3: (animate, "Cat", Cat),
        4: (animate, "Cat", Cat),
        6: (chase, "Scene", Scene),
        7: (visit, "Visit", Visit),
        8: (visit, "Visit", Visit),
    }[clip]
    with patch.object(module, name, cls):
        if verify:
            return check(clip, target)
        draft = Path(os.environ["TEMP"]) / f"daily-{target.name}"
        print("encoding", target, flush=True)
        if clip == 6:
            chase.encode(draft, 1920)
        else:
            module.encode(clip, draft, 1920)
        check(clip, draft)
        draft.replace(target)
        print("ready", target, flush=True)


if __name__ == "__main__":
    cv.setNumThreads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", type=int, choices=(3, 4, 6, 7, 8), nargs="+")
    parser.add_argument("--check", action="store_true", help="只检查已交付的片源")
    args = parser.parse_args()
    for clip in args.clips:
        run(clip, args.check)
