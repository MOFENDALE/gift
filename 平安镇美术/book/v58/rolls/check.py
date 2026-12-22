"""Run from v58 with python -B -m rolls.check [key ...]."""

import os
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

import bake
import catalog
import rest58
import roll58

BASE = Path(__file__).resolve().parents[1]


def draw(key, p, width, lab):
    return bake.frame(key, p, width, bake.PAPER, lab)


def transitions():
    # Compare native frames, not lossy video endpoints with different GOPs.
    down = rest58.pose("settle", 95)
    references = {
        "down": ("settle", down),
        "side": ("snuggle", roll58.pose("snuggle", 59)),
        "belly": ("bellyup", roll58.pose("bellyup", 71)),
    }
    for state, (key, p) in references.items():
        refs = [
            (w, lab, draw(key, p, w, lab)) for w, lab in [(1280, False), (768, True)]
        ]
        anchor = catalog.track(key, p)[4]
        print(state, "at", p.face[:4], anchor, flush=True)
        for name, (n, a, b) in roll58.clips.items():
            for f, st in [(0, a), (n - 1, b)]:
                if state != st:
                    continue
                q = roll58.pose(name, f)
                assert anchor == catalog.track(name, q)[4], (name, f, "pins")
                for w, lab, ref in refs:
                    assert np.array_equal(draw(name, q, w, lab), ref), (name, f, w)


def video(name, n, mode):
    size = 1280 if mode == "hd" else 768
    path = BASE / mode / (name + ".mp4")
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 30
    for f in range(n):
        ok, im = cap.read()
        assert ok and im.shape == (size * 9 // 16, size, 3), (name, f)
        assert abs(cap.get(cv.CAP_PROP_POS_MSEC) * 0.03 - f) < 0.03, (name, f)
        if f in (n // 2, n - 1) or name == "bellyup" and f == 33:
            ref = draw(name, roll58.pose(name, f), size, mode == "lab")
            error = cv.absdiff(cv.cvtColor(im, cv.COLOR_BGR2RGB), ref)
            # Interior crops include both the coat and the changing wrist.
            area = error[
                int(0.23 * len(im)) : int(0.92 * len(im)), size // 4 : 3 * size // 4
            ]
            assert area.mean() < 6, (name, f, area.mean())
    assert not cap.read()[0]
    cap.release()


def alpha(name, n):
    path = BASE / "mobile" / (name + ".webm")
    assert path.is_file(), path
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-threads",
        "1",
        "-c:v",
        "libvpx-vp9",
        "-i",
        str(path),
        "-vf",
        "alphaextract",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "gray",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for f in range(n):
            buf = proc.stdout.read(960 * 540)
            assert len(buf) == 960 * 540, (name, f, "short VP9 frame")
            a = np.frombuffer(buf, np.uint8).reshape(540, 960)
            assert max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) < 48, (
                name,
                f,
            )
            assert 51000 < np.count_nonzero(a > 180) < 285000, (name, f)
            q = roll58.pose(name, f)
            for x, y, _, _, visible in q.slots:
                if visible > 0.1:
                    assert a[round(y * 0.75), round(x * 0.75)] > 155, (name, f, x, y)
        assert not proc.stdout.read(1)
        assert not proc.wait()


if __name__ == "__main__":
    if not sys.argv[1:]:
        transitions()
    for key in sys.argv[1:] or roll58.clips:
        count = roll58.clips[key][0]
        alpha(key, count)
        video(key, count, "hd")
        if key in bake.LAB:
            video(key, count, "lab")
        print(key, count, "ok", flush=True)
