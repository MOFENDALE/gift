"""用临时目录接收样片，正式片与原画隔离。"""

import os
import subprocess
import sys
from pathlib import Path

import cv2 as cv
from paint import ROOT, render
from PIL import Image


def check(file, out):
    from chart import Pose

    previous = None
    air = []
    for f in range(162):
        feet = Pose(f).feet
        if all(h > 0 for _, h in feet):
            air.append(f)
        if previous:
            for (a, h), (b, k) in zip(previous, feet):
                if h == k == 0:
                    assert (a == b).all(), ("support", f)
        previous = feet
    assert air == list(range(97, 110)), air
    cap = cv.VideoCapture(str(file))
    assert round(cap.get(cv.CAP_PROP_FPS), 2) == 30
    atlas = Image.new("RGB", (6 * 320, 9 * 180))
    for f in range(162):
        ok, bgr = cap.read()
        assert ok
        height, width = bgr.shape[:2]
        assert height * 16 == width * 9 and (width >= 1920 or file.parent != ROOT)
        assert abs(cap.get(cv.CAP_PROP_POS_MSEC) * 0.03 - f) < 0.05
        rgb = cv.cvtColor(bgr, cv.COLOR_BGR2RGB)
        if width == 1920 and f in (112, 113):
            # The old return curve folded over itself, exposing paper inside the shaft.
            _, _, spans, _ = cv.connectedComponentsWithStats(
                (rgb[:, :, 1] > 209).astype("uint8")
            )
            assert not any(
                500 < x < 710 and 825 < y < 900 and area > 20
                for x, y, _, _, area in spans
            ), f
        im = Image.fromarray(rgb)
        thumb = im.resize((320, 180))
        atlas.paste(thumb, (320 * (f % 6), 180 * ((f % 54) // 6)))
        if f % 54 == 53:
            atlas.save(out / f"sheet{f // 54}.jpg", quality=94)
        if f % 9 == 0 or f in (63, 64, 99, 104, 115, 137):
            im.save(out / f"f{f}.jpg", quality=95)
        assert min(rgb[[0, -1], :, 1].min(), rgb[:, [0, -1], 1].min()) >= 135, f
    assert not cap.read()[0]
    cap.release()


def film(file, width):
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
        "3",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-g",
        "15",
        "-bf",
        "0",
        "-sc_threshold",
        "0",
        "-movflags",
        "+faststart",
        str(file),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for f in range(162):
            proc.stdin.write(render(f, width).tobytes())
        proc.stdin.close()
        assert proc.wait() == 0


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    dest = out / "chase.mp4"
    if len(sys.argv) > 2 and sys.argv[2] == "check":
        check(ROOT / "chase.mp4", out)
    else:
        film(dest, int(sys.argv[2]) if len(sys.argv) > 2 else 1920)
        check(dest, out)
