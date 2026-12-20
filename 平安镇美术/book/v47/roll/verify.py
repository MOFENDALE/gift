"""Recheck both wardrobes and decoded film, including V45's chin and knee crossings."""

import os
import re
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image
from turn import SIZE, frame, r


def check(root):
    # turn has now put V45/roll on sys.path.
    from check import check_chin

    for f, key in [(0, "flank"), (164, "up")]:
        pair = []
        for mode in ("on", "off"):
            with Image.open(root / "art" / f"{key}-{mode}.png") as im:
                assert im.size == SIZE and im.mode == "RGB"
                img = np.asarray(im)
            assert np.array_equal(img, frame(f, on=mode == "on", still=True)), (f, mode)
            pair.append(img)
        x, y, w, h = cv.boundingRect(np.uint8(np.any(pair[0] != pair[1], axis=2)))
        assert 260 < x and x + w < 1220 and y > 510 and y + h < 1140 and w > 350, (
            f,
            x,
            y,
            w,
            h,
        )
        print(key, "wardrobe delta", x, y, w, h, flush=True)

    path = str(root / "05.mp4")
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-hide_banner",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-i",
        path,
        "-vf",
        "showinfo",
        "-f",
        "null",
        "-",
    ]
    log = subprocess.run(cmd, stderr=subprocess.PIPE, check=True).stderr.decode(
        "utf8", "replace"
    )
    lines = [s for s in log.splitlines() if "showinfo" in s and "iskey:" in s]
    assert "Video: h264" in log and "30 fps" in log and len(lines) == r.N == 165
    cap = cv.VideoCapture(path, cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    last = None
    changes = []
    for i, line in enumerate(lines):
        assert (
            "type:I" if i % 15 == 0 else "type:P"
        ) in line and "fmt:yuv420p" in line, i
        assert abs(float(re.search(r"pts_time:\s*(\S+)", line)[1]) - i / 30) < 1e-5, i
        ok, bgr = cap.read()
        assert ok and bgr.shape == (1080, 1920, 3)
        if 68 <= i <= 83:
            check_chin(i, bgr)
        if 74 <= i <= 86:
            # Follow the red hip 15 pixels below the V45 probe, clear of the new white trim.
            y = 521 + round(11.2 * (i - 74))
            assert (
                np.count_nonzero((bgr[y - 18 : y + 8, 568:698, 1] < 130).all(axis=1))
                >= 18
            ), i
        if i in (0, 42, 55, 74, 98, 164):
            err = cv.absdiff(frame(i), cv.cvtColor(bgr, cv.COLOR_BGR2RGB))
            assert max(cv.mean(err)[:3]) < 6, i
            assert max(cv.mean(err[350:615, 620:862])[:3]) < 9, i
        x, y, w, h = cv.boundingRect(np.uint8(bgr[:, :, 1] < 161))
        assert min(x, y, 1920 - x - w, 1080 - y - h) > 40, i
        small = cv.resize(bgr, (480, 270), interpolation=cv.INTER_AREA)
        if last is not None:
            changes.append(cv.absdiff(small, last).mean())
        last = small
    assert not cap.grab() and max(changes) < 35
    cap.release()
    print(len(lines), "frames, max delta", max(changes), "at", np.argmax(changes) + 1)


if __name__ == "__main__":
    check(Path(sys.argv[1]))
