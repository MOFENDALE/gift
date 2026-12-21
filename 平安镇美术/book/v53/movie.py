"""Run from v53. V52 is an immutable artwork and timing dependency."""

import os
import subprocess
import sys
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2 as cv
import numpy as np
import tail

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "v52" / "testfilm"))
import chart
import paint

cv.setNumThreads(1)


def chase(f):
    p = chart.Pose(f)
    # The head commits to the jump while the gaze still follows the flame
    # just to the left of the near wrist. Let the eyes catch up on landing.
    if 82 < f < 111:
        p.face[4:6] = chart.key(
            f,
            (82, -0.3, 1),
            (89, -0.4, 1),
            (94, -0.61, 1),
            (100, -0.72, 0.98),
            (106, -0.59, 1),
            (111, -0.09, 0.93),
        )
    return p


def render(p, width=1920, isolated=False):
    if isolated:
        legs, trunk, face = paint.legs, paint.trunk, paint.face
    else:
        from body53 import legs, trunk
        from face53 import face
    img = np.full((width * 9 // 16, width, 3), [255, 248, 237], np.uint8)
    paint.shadow(img, p.hip[0] + 142, 591, 356, 42, 0.14)
    for i, (pt, h) in enumerate(p.feet):
        paint.shadow(
            img,
            pt[0],
            [601, 600, 632, 645][i] if h else pt[1],
            75 + h * 15,
            13 + 15 * h,
            0.37 * (1 - h * 0.87),
        )
    # The root is buried under the coat. Sweep in front of the hip on
    # the way down, under the reaching forepaw.
    if 54 <= p.f <= 126:
        end = tail.spine(p)[57:, :2]
        weight = np.clip((end[:, 1].max() - 526) / 108, 0, 1)
        paint.shadow(
            img, end[:, 0].mean(), 674, 93, 12 + 24 * (1 - weight), 0.24 * weight**2
        )
    forward = 58 <= p.f <= 124
    if not forward:
        tail.brush(img, p)
    for i in range(3):
        legs(img, p, i)
    if forward:
        tail.brush(img, p)
    trunk(img, p)
    legs(img, p, 3)
    face(img, p)
    return img


def film(file, count, get, width=1920, isolated=False, gop=15):
    cmd = [
        os.getenv("FFMPEG", "ffmpeg"),
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{width * 9 // 16}",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-g",
        str(gop),
        "-bf",
        "0",
        "-sc_threshold",
        "0",
        "-movflags",
        "+faststart",
        str(file),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        # Warm shared plates once, then cap both queued RGB frames and RAM.
        proc.stdin.write(memoryview(render(get(0), width, isolated)))
        with ThreadPoolExecutor(max_workers=3) as pool:
            queue = deque()
            for f in range(1, count):
                queue.append(pool.submit(render, get(f), width, isolated))
                if len(queue) >= 5:
                    proc.stdin.write(memoryview(queue.popleft().result()))
                if f % 120 == 0:
                    print(file, f, flush=True)
            for frame in queue:
                proc.stdin.write(memoryview(frame.result()))
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(file)


if __name__ == "__main__":
    film(
        Path(sys.argv[1]),
        162,
        chart.Pose if "--tail-only" in sys.argv else chase,
        int(sys.argv[2]),
        "--tail-only" in sys.argv,
    )
