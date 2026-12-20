"""Read both cuts in full and cross-check the fitting with the V4.8 baseline."""

import sys
from contextlib import ExitStack
from io import BytesIO
from pathlib import Path

import cv2 as cv
import numpy as np
from board import OLD, board
from loom import paint
from PIL import Image
from rest import frame
from silk49 import panel


def check_panel():
    rgb, alpha = panel()
    assert np.array_equal(np.dstack((rgb, alpha)), paint())
    assert rgb.dtype == alpha.dtype == np.uint8
    assert cv.connectedComponents(np.uint8(alpha >= 128), connectivity=4)[0] == 2
    assert cv.connectedComponents(np.uint8(alpha < 128), connectivity=4)[0] == 2
    assert not alpha[:9].any() and not alpha[-9:].any()
    assert not alpha[:, :9].any() and not alpha[:, -9:].any()
    with Image.open(OLD / "stitch/C.png") as source:
        old = np.asarray(source)

    def measure(c, m):
        a = m >= 128
        return a.sum(), ((c[..., 0] > 166) & (c[..., 1] > 130) & a).sum() / a.sum()

    area, bright = measure(rgb, alpha)
    last, prior = measure(old, old[..., 3])
    assert area > last * 1.15 and bright < prior * 0.65
    print(f"Coverage {area / last:.3f}, bright proportion {prior:.3f} -> {bright:.3f}")


def paw(im):
    return np.where(im[645:800, 895:965, 1] < 108)[0].max() + 645


def check(folder):
    check_panel()
    with ExitStack() as stack:

        def open_clip(name):
            v = cv.VideoCapture(str(name), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
            stack.callback(v.release)
            assert v.isOpened() and v.get(cv.CAP_PROP_FPS) == 30, name
            assert int(v.get(cv.CAP_PROP_FOURCC)) in (
                cv.VideoWriter_fourcc(*"avc1"),
                cv.VideoWriter_fourcc(*"h264"),
            )
            assert int(v.get(cv.CAP_PROP_CODEC_PIXEL_FORMAT)) == cv.VideoWriter_fourcc(
                *"I420"
            )
            return v

        old = open_clip(OLD / "rest-C.mp4")
        cuts = {name: open_clip(folder / (name + ".mp4")) for name in ("rest", "free")}
        for f in range(120):
            ok, prev = old.read()
            assert ok

            face = None
            for name, v in cuts.items():
                ok, im = v.read()
                assert ok and im.shape == (1080, 1920, 3)
                assert abs(v.get(cv.CAP_PROP_POS_MSEC) - 1000 * f / 30) < 0.1
                assert chr(int(v.get(cv.CAP_PROP_FRAME_TYPE))) == (
                    "P" if f % 15 else "I"
                )
                assert abs(paw(im) - paw(prev)) <= 3, (f, name, paw(im))
                assert 762 <= np.flatnonzero(im[:, 606, 1] < 119)[-1] <= 766
                eye = np.s_[300:524, 580:896]
                # Different H.264 predictors shift even identical facial regions.
                assert cv.absdiff(im[eye], prev[eye]).mean() < 3, (name, f)
                if f in (0, 52, 95, 119):
                    ref = frame(name, f)[..., ::-1]
                    assert face is None or np.array_equal(face, ref[eye])
                    face = ref[eye].copy()
                    belly = np.s_[653:743, 478:582]
                    error = cv.absdiff(ref[belly], im[belly]).mean()
                    other = cv.absdiff(ref[belly], prev[belly]).mean()
                    assert error < 9 and other > 3 * error, (name, f, error, other)
                    if f == 119:
                        heel = np.s_[697:728, 825:887]
                        assert cv.absdiff(ref[heel], im[heel]).mean() < 6
                    print(
                        name,
                        f,
                        "belly MAE / V48 MAE",
                        round(error, 2),
                        round(other, 2),
                        flush=True,
                    )
        assert not any(v.read()[0] for v in cuts.values())
    data = BytesIO()
    board(folder).save(data, format="JPEG", quality=96, subsampling=0)
    assert data.getvalue() == (folder / "silk.jpg").read_bytes()
    print("OK 2 x 120 frames + board")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
