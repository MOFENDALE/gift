"""From v58: python -B -m den.check [--film PATH] [settle rise ...]."""

import argparse
import os
import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np

import bake
import rest58 as rest
from driver import PAPER


def verify_stand():
    import companion

    from driver import stand

    target = companion.layer(stand(), 640, PAPER)
    np.testing.assert_array_equal(
        rest.layer(np.full_like(target, PAPER), rest.resting("stand")), target
    )


def verify_path(name):
    n, start, end = rest.clips[name]
    prev = None
    for f in range(n):
        p = rest.pose(name, f)
        assert np.isfinite(
            np.r_[p.hip, p.chest, p.face, p.fan, p.hem, p.lid, p.ear]
        ).all()
        assert 0 <= p.lid <= 1 and p.face[2] == 1
        assert sum(h == 0 for _, h in p.feet) >= 2, (name, f)
        for i, (pt, h) in enumerate(p.feet):
            if not h:
                assert pt[1] == p.ground[i]
                if prev and not prev.feet[i][1]:
                    np.testing.assert_array_equal(pt, prev.feet[i][0])
        if name == "wash" and f in (62, 89):
            assert p.lid == 1 and p.wipe == 1 and p.arc > 2.5
            x, y = p.feet[3][0] - p.face[:2]
            assert -125 < x < -75 and -40 < y < 30
        prev = p
    for f, state in ((0, start), (n - 1, end)):

        def image(p):
            return rest.layer(np.full((216, 384, 3), PAPER, np.uint8), p)

        np.testing.assert_array_equal(
            image(rest.pose(name, f)), image(rest.resting(state))
        )


def verify_film(root, name):
    n = rest.clips[name][0]
    for mode, w in (("hd", 1280), ("mobile", 960), ("lab", 768)):
        if mode == "lab" and name not in bake.LAB:
            continue
        alpha = mode == "mobile"
        path = root / mode / (name + (".webm" if alpha else ".mp4"))
        args = [
            os.getenv("FFMPEG", "ffmpeg"),
            "-v",
            "error",
            "-xerror",
            "-threads",
            "1",
        ]
        if alpha:
            args += ["-c:v", "libvpx-vp9"]
        args += [
            "-i",
            str(path),
            "-threads",
            "1",
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "gray" if alpha else "rgb24",
        ]
        if alpha:
            args += ["-vf", "alphaextract"]
        args += ["-f", "rawvideo", "-"]
        info = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        assert (
            info.get(cv.CAP_PROP_FRAME_WIDTH),
            info.get(cv.CAP_PROP_FRAME_HEIGHT),
            info.get(cv.CAP_PROP_FPS),
        ) == (w, w * 9 // 16, 30), path
        info.release()
        with subprocess.Popen(args, stdout=subprocess.PIPE) as film:
            for f in range(n):
                size = w * (w * 9 // 16) * (1 if alpha else 3)
                buf = film.stdout.read(size)
                assert len(buf) == size, (path, f)
                if alpha:
                    mask = np.frombuffer(buf, np.uint8).reshape(-1, w)
                    assert (mask > 220).sum() > 45000, (name, f)
                    assert (
                        max(
                            mask[0].max(),
                            mask[-1].max(),
                            mask[:, 0].max(),
                            mask[:, -1].max(),
                        )
                        < 32
                    ), (name, f)
                elif mode == "hd" and f in {0, n - 1, n // 2}:
                    frame = np.frombuffer(buf, np.uint8).reshape(-1, w, 3)
                    src = bake.frame(name, rest.pose(name, f), w, PAPER)
                    err = cv.absdiff(frame, src)[np.min(src, axis=2) < 190].mean()
                    assert err < 9, (path, f, err)
            assert not film.stdout.read()
            assert film.wait() == 0, path
        print(path, n, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--film", type=Path)
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    verify_stand()
    for name in args.names or rest.clips:
        verify_path(name)
        if args.film:
            verify_film(args.film, name)
        print(name, "OK", flush=True)
