"""python -m stride.check [--draft FILE.mp4 | --proof FILE.mp4]"""

import argparse
import os
import subprocess
from collections import Counter
from pathlib import Path

import cv2 as cv
import numpy as np

from . import body, foreground, pose
from .blocks import draft
from .motion import bones, chart, rest, tail


def mechanics():
    contacts = Counter()
    for f in range(270):
        p = pose(f)
        assert p.s == 1 and 0 <= p.blink <= 1 and 0 <= p.smile <= 1
        assert -1 <= p.gx <= 1 and -1 <= p.gy <= 1 and -180 < p.yaw <= 180
        if f:
            prev = pose(f - 1)
            assert abs((p.yaw - prev.yaw + 180) % 360 - 180) < 6
        support = 0
        for i, (axis, yaw, lift, pitch) in enumerate(p.feet):
            assert np.linalg.norm(axis - rest(f, i)[0]) < 165, (f, i)
            length = np.linalg.norm(np.diff(bones(p, i), axis=0), axis=1)
            assert np.all((length > 38) & (length < 152)), (f, i, length)
            if lift == 0:
                support += 1
                assert pitch == 0
                if f and prev.feet[i][2] == 0:
                    assert (
                        np.array_equal(axis, prev.feet[i][0]) and yaw == prev.feet[i][1]
                    )
        contacts[support] += 1
        assert support >= (1 if 162 <= f <= 167 else 2), (f, support)
    assert pose(101).yaw == 180
    assert pose(172).feet[0][2] == pose(175).feet[1][2] == 0
    assert tail(pose(176))[1][0] < bones(pose(175), 1)[-1][0] - 150
    print(
        "270 poses, steps",
        [len(chart(i)) for i in range(4)],
        "supports",
        dict(contacts),
    )


def proof(dst, blocks):
    if not blocks:
        from jinxiu import head
    args = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "960x540",
        "-r",
        "30",
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-threads",
        "1",
        "-pix_fmt",
        "yuv420p",
        str(dst),
    ]
    heights = []
    with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
        for f in range(270):
            p = pose(f)
            if blocks:
                im = draft(p, True)
            else:
                im = body(p)
                head(im, p)
                foreground(im, p)
                visible = im[:, :, 1] < 145
                yy = np.flatnonzero(visible.any(axis=1))
                assert yy[0] > 0 and yy[-1] < 1079 and not visible[:, [0, -1]].any(), f
                heights.append(yy[-1] - yy[0] + 1)
            assert im.dtype == np.uint8 and im.shape == (1080, 1920, 3)
            proc.stdin.write(
                cv.resize(im, (960, 540), interpolation=cv.INTER_AREA).tobytes()
            )
    if proc.returncode:
        raise RuntimeError(proc.returncode)
    if heights:
        print("visible height", min(heights), max(heights), "F000", heights[0])
    cap = cv.VideoCapture(str(dst))
    assert cap.get(cv.CAP_PROP_FPS) == 30
    for f in range(270):
        ok, image = cap.read()
        assert ok and image.shape == (540, 960, 3), f
    assert not cap.read()[0]
    cap.release()
    print("decoded", dst)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--draft", type=Path)
    group.add_argument("--proof", type=Path)
    args = parser.parse_args()
    mechanics()
    if args.proof or args.draft:
        proof(args.proof or args.draft, bool(args.draft))
