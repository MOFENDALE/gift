"""Verify every mobile/HD pair and the robe/letter path against the locked timeline."""

import os
import subprocess
from fractions import Fraction
from pathlib import Path

import cv2 as cv
import numpy as np

from master import N, frames, pin, placement, screen, sight

HERE = Path(__file__).resolve().parent
WINDOWS = (
    18,
    58,
    74,
    102,
    165,
    211,
    243,
    302,
    312,
    322,
    332,
    346,
    397,
    478,
    522,
    551,
    579,
    599,
)


def timing():
    exe = os.environ.get("FFMPEG", "ffmpeg")

    def packets(path, channel):
        return subprocess.check_output(
            [
                exe,
                "-v",
                "error",
                "-i",
                path,
                "-map",
                "0:" + channel,
                "-c",
                "copy",
                "-f",
                "framecrc",
                "-",
            ],
            text=True,
        ).splitlines()

    for name in ("lab.mp4", "greet.mp4", "mobile/greet.webm"):
        rows = packets(HERE / name, "v")
        tick = float(
            Fraction(next(r.split()[-1] for r in rows if r.startswith("#tb ")))
        )
        pts = [int(r.split(",")[2]) * tick for r in rows if not r.startswith("#")]
        assert len(pts) == N
        delta = max(abs(p - i / 30) for i, p in enumerate(pts))
        print(name, "worst timestamp error (ms)", delta * 1000)
        assert delta <= 0.000021
        if name == "lab.mp4":
            continue
        old = packets(HERE.parent / "v55" / name, "a")
        new = packets(HERE / name, "a")
        if name.endswith(".mp4"):
            assert old == new
            continue
        # Opus CodecDelay (6.5 ms) was rounded to 7 ms on the old 1 ms grid.
        assert tick == 333333 / 1e9
        assert all(
            int(r.split(",")[2]) == i * 100
            for i, r in enumerate(r for r in rows if not r.startswith("#"))
        )
        for before, after in zip(old, new, strict=True):
            if before.startswith("#tb "):
                assert before.endswith("1/1000")
            elif before.startswith("#"):
                assert before == after
            else:
                a, b = before.split(","), after.split(",")
                assert a[4:] == b[4:] and a[0] == b[0]
                for j in (1, 2, 3):
                    assert abs(int(a[j]) / 1000 - int(b[j]) * tick) <= 0.00035


def verify():
    timing()
    film = cv.VideoCapture(str(HERE / "greet.mp4"))
    lab = cv.VideoCapture(str(HERE / "lab.mp4"))
    assert film.get(cv.CAP_PROP_FPS) == lab.get(cv.CAP_PROP_FPS) == 30
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-c:v",
        "libvpx-vp9",
        "-i",
        str(HERE / "mobile/greet.webm"),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-",
    ]
    errors = []
    decoded = []
    bounds = []
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for t in range(N):
            ok, img = film.read()
            assert ok and img.shape == (1080, 1920, 3)
            ok, body = lab.read()
            assert ok and body.shape == (720, 1280, 3)
            raw = np.frombuffer(proc.stdout.read(960 * 540 * 4), np.uint8).reshape(
                540, 960, 4
            )
            alpha = raw[:, :, 3]
            y, x = np.where(alpha > 220)
            assert (
                len(y) > 27000 and x.min() > 100 and x.max() < 860 and y.max() < 540
            ), (t, len(y), x.min(), x.max(), y.max())
            if not 154 <= t <= 340:
                assert y.min() > 1, (t, y.min())
            bounds.append([x.min(), x.max(), y.max()])
            fg = raw[y, x, :3].astype(float)
            a = alpha[y, x, None] / 255
            expected = cv.resize(img, (960, 540), interpolation=cv.INTER_AREA)[
                y, x, ::-1
            ]
            errors.append(np.abs(fg * a + [255, 248, 237] * (1 - a) - expected).mean())
            if 322 <= t <= 478:
                assert np.allclose(placement(t)[0], pin(t))
            if t in WINDOWS:
                source, _ = frames(t)
                p = sight(t)
                cx, cy = screen(p.face[:2], p.scale) * 1.5
                r = np.s_[
                    max(0, int(cy) - 170) : int(cy) + 240, int(cx) - 240 : int(cx) + 240
                ]
                decoded.append(cv.absdiff(img[r][:, :, ::-1], source[r]).mean())
        assert proc.stdout.read(1) == b"" and proc.wait() == 0
    assert not film.read()[0] and not lab.read()[0]
    print(
        "mobile mean/max, head sample max", np.mean(errors), max(errors), max(decoded)
    )
    print("opaque bounds", np.min(bounds, axis=0), np.max(bounds, axis=0))
    assert max(errors) < 10 and max(decoded) < 8


if __name__ == "__main__":
    verify()
