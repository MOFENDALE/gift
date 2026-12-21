"""Read back both deliverables. VP9 alpha needs libvpx, not the native decoder."""

import os
import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np

BASE = Path(__file__).resolve().parent
PAPER = np.float32([255, 248, 237])
COUNT = {
    "idle": 900,
    "tap": 75,
    "return": 75,
    "release": 77,
    "pet": 90,
    "gift": 120,
    "bridge": 203,
    "greet": 300,
    "chase": 162,
    "eyes": 340,
}


def read_mobile(name, total):
    path = BASE / "mobile" / (name + ".webm")
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-loglevel",
        "error",
        "-c:v",
        "libvpx-vp9",
        "-i",
        str(path),
        "-pix_fmt",
        "rgba",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for f in range(total):
            a = np.frombuffer(proc.stdout.read(960 * 540 * 4), np.uint8).reshape(
                540, 960, 4
            )
            m = a[:, :, 3]
            assert m.max() == 255 and m[0, 0] == m[-1, -1] == 0, (path, f)
            assert (m > 240).sum() > 60000 and ((m > 10) & (m < 230)).sum() > 500, (
                path,
                f,
            )
            yield a
        assert proc.stdout.read(1) == b"" and proc.wait() == 0


def verify(name, n):
    film = cv.VideoCapture(str(BASE / (name + ".mp4")))
    assert abs(film.get(cv.CAP_PROP_FPS) - 30) < 0.001
    errors = []
    mobile = read_mobile(name, n) if name not in ("chase", "eyes") else None
    for i in range(n):
        ok, im = film.read()
        assert ok and im.shape == (1080, 1920, 3), (name, i)
        if mobile:
            a = next(mobile)
            if i % 10 == 0 or i in (44, 169, n - 1):
                scene = cv.resize(im, (960, 540), interpolation=cv.INTER_AREA)[
                    :, :, ::-1
                ]
                opacity = np.float32(a[:, :, 3:]) / 255
                proof = opacity * a[:, :, :3] + (1 - opacity) * PAPER
                errors.append(abs(proof - scene)[opacity[:, :, 0] > 0.2].mean())
    assert not film.read()[0]
    film.release()
    if mobile:
        assert next(mobile, None) is None
        assert max(errors) < 9, (name, max(errors))
    print(
        name,
        n,
        "RGB max sample mean",
        round(float(max(errors)), 3) if errors else "-",
        flush=True,
    )


if __name__ == "__main__":
    cv.setNumThreads(1)
    assert sum(1 for _ in read_mobile("intro", 90)) == 90
    for name, n in COUNT.items():
        verify(name, n)
