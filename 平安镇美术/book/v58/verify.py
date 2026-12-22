"""Check decoded frames, projected foot contacts, clip connections and inventory."""

import json
from pathlib import Path

import cv2 as cv
import numpy as np

import drive

cv.setNumThreads(1)
root = Path(__file__).parent


def library():
    return json.loads(
        (root / "library.js").read_text("utf8").split("=", 1)[1].strip().rstrip(";")
    )


def support():
    peak = 0
    for k, (n, _, _) in drive.clips.items():
        prev = {}
        for f in range(n):
            p = drive.pose(k, f)
            feet = {
                i: drive.project(p, xy) for i, (xy, z) in enumerate(p.feet) if not z
            }
            for i in feet.keys() & prev.keys():
                peak = max(peak, np.linalg.norm(feet[i] - prev[i]))
            prev = feet
    assert peak < 1e-6, peak
    print("support", peak)


def film(path, n):
    v = cv.VideoCapture(str(path))
    assert abs(v.get(5) - 30) < 0.01, path
    first = None
    for f in range(n):
        ok, image = v.read()
        assert ok, (path, f)
        if not f:
            first = image
    assert not v.grab(), path
    v.release()
    return first, image


def check():
    lib = library()
    starts = {}
    total = 0
    cost = []
    worst = []
    for k, row in lib.items():
        n = row["n"]
        assert (
            n == len(row["track"])
            and np.isfinite(np.asarray([v[4] for v in row["track"]])).all()
        )
        for v in row["track"]:
            assert len(v) == 5 and len(v[4]) == 3
            for x, y, angle, s, a in v[4]:
                assert 0 <= a <= 1 and s >= 0
        mobile = root / row["src"]
        cost.append((mobile.stat().st_size, k))
        film(mobile, n)
        total += n
        for kind in ("lab", "hd"):
            if not row[kind]:
                continue
            pair = film(root / kind / (k + ".mp4"), n)
            if k == "probe":
                continue  # standalone excerpt, never queued or looped
            for state, frame in zip((row["from"], row["to"]), pair):
                anchor = starts.setdefault((state, kind), frame)
                err = cv.absdiff(anchor, frame)
                worst.append((round(float(np.mean(err)), 4), k, state, kind))
    print(len(lib), total, round(sum(x[0] for x in cost) / len(cost)), max(cost))
    print("seams", sorted(worst, reverse=True)[:8])
    assert max(worst)[0] < 1.5


def edges():
    """Decode the alpha plane with libvpx; OpenCV may silently give only RGB."""
    import os
    import subprocess

    # Normal routes, including the new-gift return to standing in all rooms.
    both = {
        "meet",
        "home",
        "watch",
        "quiet",
        "sniff",
        "nose",
        "hello",
        "petface",
        "gift",
        "tap",
        "pet",
    }
    outside = {
        "right",
        "center",
        "turn",
        "square",
        "run",
        "walk",
        "dash",
        "passby",
        "halt",
        "brake",
        "away",
        "back",
        "seek",
        "approach",
        "hop",
        "lantern",
    }
    totals = {}
    for key, row in library().items():
        if key == "probe":
            continue
        cameras = [(1.03, 0.5, "A")] if key in outside else [(1.26, 0.532, "C")]
        if key in both:
            cameras.append((1.28, 0.5, "B"))
        cmd = [
            os.environ.get("FFMPEG", "ffmpeg"),
            "-v",
            "error",
            "-threads",
            "1",
            "-c:v",
            "libvpx-vp9",
            "-i",
            str(root / row["src"]),
            "-vf",
            "alphaextract",
            "-threads",
            "1",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
            for f in range(row["n"]):
                ch = np.frombuffer(proc.stdout.read(960 * 540), np.uint8).reshape(
                    540, 960
                )
                x = np.where(ch.max(axis=0) > 160)[0]
                assert len(x) and not (
                    ch[[0, -1]].max() > 160 or ch[:, [0, -1]].max() > 160
                ), (key, f)
                for width, centre, room in cameras:
                    if key == "chase":
                        u = min(1, f / 25, (251 - f) / 37)
                        wide = u * u * (3 - 2 * u)
                        width -= 0.20 * wide
                        centre -= 0.032 * wide
                    gap = min(
                        centre + width * (x[0] / 960 - 0.5),
                        1 - centre - width * ((x[-1] + 1) / 960 - 0.5),
                    )
                    totals[room] = min(
                        totals.get(room, (390, "", 0)),
                        (round(float(gap) * 390, 2), key, f),
                    )
            assert not proc.stdout.read(1) and proc.wait() == 0
    print("Left/right clearances @390", totals)
    assert all(t[0] >= 0 for t in totals.values()), totals


if __name__ == "__main__":
    import sys

    if "--edges" in sys.argv:
        edges()
    else:
        support()
        check()
