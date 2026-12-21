"""Check the two complex cuts not covered by life/check.py --film."""

from pathlib import Path
from tempfile import TemporaryDirectory

import companions
import cv2 as cv
import movie
import numpy as np
import sheets
from movie import ROOT, tail


def chase_motion():
    import body53

    sheets.measure()
    poses = [movie.chase(f) for f in range(162)]
    gap, landings = [], []
    for f, p in enumerate(poses):
        if f:
            for i, (pt, lift) in enumerate(p.feet):
                prev, h = poses[f - 1].feet[i]
                if not h and not lift:
                    assert np.array_equal(prev, pt), (f, i)
                if h and not lift and f >= 110:
                    landings.append((f, i))
        if 72 <= f <= 101:
            toe = np.full((720, 1280, 3), 255, np.uint8)
            tip = toe.copy()
            body53.legs(toe, p, 3)
            tail.brush(tip, p)
            distance = cv.distanceTransform(
                np.uint8(toe[:, :, 1] >= 220), cv.DIST_L2, 5
            )
            gap.append(distance[tip[:, :, 1] < 220].min())
    assert min(gap) > 2 and [f for f, _ in landings[:4]] == [110, 112, 115, 118], (
        gap,
        landings,
    )
    print("toe gap", min(gap), "landings", landings[:4])
    return poses


def check(name, poses, samples):
    images = sheets.clips(ROOT / (name + ".mp4"), samples, len(poses))
    errors = []
    for f, im in images.items():
        assert im.size == (1920, 1080)
        ref = movie.render(poses[f])
        mask = cv.inRange(ref, (0, 0, 0), (255, 205, 255))
        err = max(cv.mean(cv.absdiff(ref, np.asarray(im)), mask)[:3])
        assert err < 9, (name, f, err)
        errors.append(err)
    print(
        name,
        len(poses),
        "frames",
        len(images),
        "render samples, max channel MAE",
        max(errors),
    )


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        out = Path(temp)
        transitions = companions.tracks(out)["bridge"]
        assert (out / "tracks.js").read_text("utf8") == (ROOT / "tracks.js").read_text(
            "utf8"
        )
    check("bridge", transitions, [0, 6, 14, 16, 20, 64, 128, len(transitions) - 1])
    check(
        "chase",
        chase_motion(),
        [
            0,
            30,
            31,
            32,
            33,
            34,
            66,
            92,
            93,
            94,
            95,
            96,
            101,
            108,
            113,
            115,
            117,
            119,
            126,
            139,
            161,
        ],
    )
