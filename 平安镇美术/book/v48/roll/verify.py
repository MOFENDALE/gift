"""Match the three decoded rolls to the same exposure and their own embroidered panels."""

import os
import re
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image
from turn48 import SIZE, STILLS, frame, r


def art(root):
    for f, pose in STILLS.items():
        for k in ("off", "A", "B", "C"):
            with Image.open(root / "art" / f"{pose}-{k}.png") as im:
                assert im.mode == "RGB" and im.size == SIZE
                actual = np.asarray(im)
            assert np.array_equal(actual, frame(f, k, still=True)), (pose, k)
            if k == "off":
                red = actual
                continue
            change = np.any(actual != red, axis=2)
            x, y, w, h = cv.boundingRect(np.uint8(change))
            # This window excludes the face, the kicking feet and the tail.
            assert (
                x > 300
                and y > 530
                and x + w < 1170
                and y + h < 1285
                and change.sum() > 140000
            ), (pose, k)
            if k == "A":
                hem = y + h
            else:
                assert y + h > hem + 85, (pose, k, y + h, hem)
        print(pose, "four plates", flush=True)


def film(root, k):
    from check import check_chin

    movie = str(root / f"roll-{k}.mp4")
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-hide_banner",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-i",
        movie,
        "-vf",
        "showinfo",
        "-f",
        "null",
        "-",
    ]
    log = subprocess.run(cmd, stderr=subprocess.PIPE, check=True).stderr.decode(
        "utf8", "replace"
    )
    info = [s for s in log.splitlines() if "showinfo" in s and "iskey:" in s]
    assert len(info) == r.N == 165 and "Video: h264" in log and "30 fps" in log
    cap = cv.VideoCapture(movie, cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    errors = []
    jumps = []
    previous = None
    for f, line in enumerate(info):
        assert (
            "type:I" if f % 15 == 0 else "type:P"
        ) in line and "fmt:yuv420p" in line, f
        assert abs(float(re.search(r"pts_time:\s*(\S+)", line)[1]) - f / 30) < 1e-5, f
        ok, bgr = cap.read()
        assert ok and bgr.shape == (1080, 1920, 3)
        x, y, w, h = cv.boundingRect(np.uint8(bgr[:, :, 1] < 161))
        assert min(x, y, 1920 - x - w, 1080 - y - h) > 40, f
        if 68 <= f <= 83:
            check_chin(f, bgr)
        if f == 164:
            # The near sole should show a broad cushion and all three toe pads.
            b, g, red = cv.split(bgr[705:840, 470:630].astype("f"))
            pink = (b > 82) & (g > 85) & (red > 158) & (red - g > 50) & (b > 0.7 * g)
            stats = cv.connectedComponentsWithStats(pink.astype("u1"))[2]
            assert sum(stats[1:, cv.CC_STAT_AREA] > 105) >= 4, (k, stats)
        if f in (0, 53, 64, 70, 79, 98, 164):
            ref = frame(f, k)
            diff = cv.absdiff(ref, cv.cvtColor(bgr, cv.COLOR_BGR2RGB))
            assert max(cv.mean(diff)[:3]) < 6, f
            # Check the stitching separately so substituting another cut cannot hide
            # inside a nearly identical background, face and paws.
            err = cv.mean(diff[430:700, 723:916])[:3]
            assert max(err) < 11, (f, err)
            errors.append(round(max(err), 2))
        small = cv.resize(bgr, (480, 270), interpolation=cv.INTER_AREA)
        if previous is not None:
            jumps.append(cv.absdiff(small, previous).mean())
        previous = small
    assert not cap.grab() and max(jumps) < 12
    cap.release()
    print(
        k,
        len(info),
        "frames, embroidery max channel MAE",
        errors,
        "max step",
        round(max(jumps), 2),
        flush=True,
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for name in sys.argv[2:] or ["art", "B", "A", "C"]:
        if name == "art":
            art(root)
        else:
            film(root, name)
