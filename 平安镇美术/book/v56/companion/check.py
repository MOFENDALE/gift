"""Check the pose joins, then optionally read all mobile clips with VP9 alpha."""

import os
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import companion as c
import festival


def check_scores(clips):
    end = festival.sight(599)
    assert {k: len(v) for k, v in clips.items()} == {
        "idle": 900,
        "tap": 75,
        "pet": 90,
        "release": 77,
        "bridge": 203,
        "gift": 120,
        "return": 75,
    }
    for name, seq in clips.items():
        for i, src in enumerate(seq):
            p = c.standing(src)
            assert p.t == 0 and not any(p.phase)
            for (foot, h), (origin, _) in zip(p.feet, end.feet, strict=True):
                assert h == 0 and np.array_equal(foot, origin), (name, i)

    def controls(p):
        p = c.standing(p)
        return np.r_[p.hip, p.chest, p.face, p.fan, p.wag, p.hem, p.ear, p.lid]

    zero = controls(clips["idle"][0])
    for name in ("idle", "tap", "pet", "gift", "return"):
        for f in (0, -1):
            np.testing.assert_allclose(controls(clips[name][f]), zero, atol=1e-9)
    pet = clips["pet"]
    np.testing.assert_allclose(controls(pet[24]), controls(pet[60]), atol=1e-9)
    for name, dest in [("bridge", zero), ("release", controls(pet[69]))]:
        for p in clips[name][6::7]:
            np.testing.assert_allclose(controls(p), dest, atol=1e-9)
    # Omit only the letter. Equality on both backgrounds covers the shadows.
    for bg in (0, 255):
        source = festival.layer(599, 1920, bg, "actor")
        first = c.layer(c.standing(clips["idle"][0]), 1920, bg)
        assert np.array_equal(source, first), (bg, cv.absdiff(source, first).max())
    print(
        "F599 = intro/idle 0 on both backgrounds; feet, loops and returns OK",
        flush=True,
    )


def check_frame(frame, expected):
    # Compare the two near wrists and toes on warm paper, including silhouette.
    box = np.s_[390:489, 234:554]

    def patch(a):
        rgba = a[box].astype(np.float32)
        return (rgba[:, :, :3] - c.produce.PAPER) * rgba[:, :, 3:] / 255

    diff = np.abs(patch(frame) - patch(expected)).mean()
    assert diff < 9, diff
    return diff


def check_files(folder, clips):
    webp = np.asarray(Image.open(folder / "idle.webp").convert("RGBA"))
    assert webp.shape == (540, 960, 4)
    check_frame(webp, c.mobile(clips["idle"][0]))
    for name, seq in {**clips, "intro": clips["idle"][:90]}.items():
        path = folder / (name + ".webm")
        cmd = [
            os.environ.get("FFMPEG", "ffmpeg"),
            "-v",
            "error",
            "-c:v",
            "libvpx-vp9",
            "-i",
            str(path),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "pipe:1",
        ]
        errors = []
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
            for i, p in enumerate(seq):
                frame = np.frombuffer(
                    proc.stdout.read(540 * 960 * 4), np.uint8
                ).reshape(540, 960, 4)
                alpha = frame[:, :, 3]
                assert (
                    alpha[0, 0] == alpha[-1, -1] == 0
                    and np.count_nonzero(alpha > 240) > 60000
                ), (name, i)
                assert np.count_nonzero((alpha > 10) & (alpha < 230)) > 500, (name, i)
                if i in (0, len(seq) // 2, len(seq) - 1):
                    errors.append(check_frame(frame, c.mobile(p)))
            assert not proc.stdout.read(1) and proc.wait() == 0, name
        print(name, len(seq), "max wrist/paw MAE", round(max(errors), 3), flush=True)


if __name__ == "__main__":
    clips = c.sequences()
    check_scores(clips)
    if len(sys.argv) > 1:
        check_files(Path(sys.argv[1]), clips)
