import os
import re
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from export import STILLS
from paint import Sheet, head
from PIL import Image
from roll import N, frame


def check_chin(f, bgr):
    # Compare the decoded jaw to the head alone. A red elbow crossing the
    # beard or teeth darkens thousands of light pixels, unlike codec noise.
    ref = Sheet(1920)
    ref.rgb.fill(0)
    head(ref, f)
    jaw = np.s_[340:700, 905:1200, 1]
    light = cv.erode(np.uint8(ref.rgb[jaw] > 140), np.ones((3, 3), "u1"))
    covered = np.count_nonzero((light > 0) & (bgr[jaw] < 80))
    assert light.sum() > 25000 and covered < 128, (f, light.sum(), covered)


def check(folder):
    folder = Path(folder)
    file = folder / "05.mp4"
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-hide_banner",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-i",
        str(file),
        "-an",
        "-vf",
        "showinfo",
        "-threads",
        "1",
        "-f",
        "null",
        "-",
    ]
    log = subprocess.run(cmd, stderr=subprocess.PIPE, check=True).stderr.decode(
        "utf8", "replace"
    )
    rows = [r for r in log.splitlines() if "showinfo" in r and "iskey:" in r]
    assert "Video: h264" in log and "30 fps" in log and len(rows) == N
    for i, line in enumerate(rows):
        assert "s:1920x1080" in line and "fmt:yuv420p" in line
        assert ("type:I" if i % 15 == 0 else "type:P") in line, (i, line)
        assert f"iskey:{int(i % 15 == 0)}" in line, (i, line)
        assert abs(float(re.search(r"pts_time:\s*(\S+)", line)[1]) - i / 30) < 0.00001
    v = cv.VideoCapture(str(file), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    assert v.isOpened()
    prior = None
    changes = []
    bound = []
    for i in range(N):
        ok, bgr = v.read()
        assert ok and bgr.shape == (1080, 1920, 3)
        if 68 <= i <= 83:
            check_chin(i, bgr)
        if 74 <= i <= 86:
            # A band of red fur must connect the hock and flank as the hip rolls.
            y = 506 + round(11.2 * (i - 74))
            band = bgr[y - 18 : y + 8, 568:698, 1]
            assert np.count_nonzero((band < 130).all(axis=1)) >= 18, i
        if i in STILLS:
            im = np.asarray(Image.open(folder / "art" / f"{STILLS[i]}.png"))
            assert np.array_equal(frame(i, 1920), im), i
            err = max(cv.mean(cv.absdiff(cv.cvtColor(bgr, cv.COLOR_BGR2RGB), im))[:3])
            print(i, round(err, 2))
            assert err < 6
        # Include isolated dark marks too, so a detached tip cannot slip out of frame.
        x, y, w, h = cv.boundingRect(np.uint8(bgr[:, :, 1] < 161))
        assert w > 0 and h > 0
        bound.append((x, y, 1920 - x - w, 1080 - y - h))
        small = cv.resize(bgr, (480, 270), interpolation=cv.INTER_AREA)
        if prior is not None:
            changes.append(np.mean(cv.absdiff(small, prior)))
        prior = small
    assert not v.grab()
    v.release()
    print(
        "frames",
        N,
        "margins",
        np.min(bound, axis=0),
        "max delta",
        np.max(changes),
        np.argmax(changes) + 1,
    )
    assert np.min(bound) > 40 and np.max(changes) < 35


if __name__ == "__main__":
    check(sys.argv[1])
