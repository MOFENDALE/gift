"""Read-only dress audit. Compare the local weave against the matching source pose."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from draw import frame, robe, still
from PIL import Image


def check(folder):
    for pose in ("rest", "stand"):
        for kind in ("off", "A", "B", "C"):
            name = f"{pose}-{kind}.png"
            with Image.open(folder / "art" / name) as pic:
                assert pic.size == (2160, 1620) and pic.mode == "RGB", name
                assert np.array_equal(pic, still(kind, pose == "stand")), name
            print(name, "OK", flush=True)
    for kind in "ABC":
        clip = folder / f"rest-{kind}.mp4"
        cap = cv.VideoCapture(str(clip), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        base = cv.VideoCapture(str(robe.HERE / "home.mp4"))
        errors = []
        try:
            assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 30, clip
            assert int(cap.get(cv.CAP_PROP_FOURCC)).to_bytes(4, "little") in (
                b"h264",
                b"avc1",
            )
            assert int(
                cap.get(cv.CAP_PROP_CODEC_PIXEL_FORMAT)
            ) == cv.VideoWriter_fourcc(*"I420")
            for f in range(120):
                ok, pic = cap.read()
                assert ok and pic.shape == (1080, 1920, 3), f
                assert abs(cap.get(cv.CAP_PROP_POS_MSEC) - f * 1000 / 30) < 0.1, f
                assert chr(int(cap.get(cv.CAP_PROP_FRAME_TYPE))) == (
                    "P" if f % 15 else "I"
                ), f
                ok, old = base.read()
                assert ok, f
                # Same eye/ear timing and hind contact as home, even at the last lift.
                for r in (np.s_[210:596, 430:915], np.s_[708:756, 270:395]):
                    assert cv.absdiff(pic[r], old[r]).mean() < 2, (kind, f)
                floor = np.flatnonzero(pic[:, 600, 1] < 140)[-1]
                assert 761 <= floor <= 767, (kind, f, floor)
                if f in (0, 52, 90, 119):
                    r = np.s_[652:757, 482:585]
                    ref = frame(kind, f)[r][..., ::-1]
                    err = cv.absdiff(pic[r], ref).mean()
                    prior = cv.absdiff(old[r], ref).mean()
                    assert err < 10 and prior > err * 2, (kind, f, err, prior)
                    errors.append((round(err, 2), round(prior, 2)))
            assert not cap.read()[0]
        finally:
            cap.release()
            base.release()
        print(clip.name, "120 frames, RGB MAE (new, old)", errors, flush=True)


if __name__ == "__main__":
    check(Path(sys.argv[1]))
