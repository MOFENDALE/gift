"""Compare decoded mouth windows to the current drawings and reject V4.7."""

import cv2 as cv
import numpy as np
from muzzle import HERE, Scene, shots
from plates48 import decode, old


def check():
    cv.setNumThreads(1)
    path = HERE / "06.mp4"
    shots.check(6, path)
    keys = [0, 36, 40, 45, 54, 90, 96, 127, 137, 169, 193]
    previous = decode(old / path.name, keys)
    for f, pic in decode(path, keys).items():
        p = shots.chase.pose(f)
        x = round(p.x + (p.X - 640) * p.s)
        y = round(p.y + (p.Y - 1200) * p.s)
        box = np.s_[y + 22 : y + 294, x - 258 : x + 258]
        expected = Scene(p, 1920).compose()[box]
        error, before = [
            cv.absdiff(np.asarray(image)[box], expected).mean()
            for image in (pic, previous[f])
        ]
        print(f"F{f:03} mouth MAE {error:.2f} / old {before:.2f}")
        assert error < 10 and error < before, (f, error, before)


if __name__ == "__main__":
    check()
