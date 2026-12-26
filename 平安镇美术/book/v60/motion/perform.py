"""Render only the actor takes which have new stage directions, into one lossless reel."""

import argparse
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
from types import FunctionType

import aggdraw
import cv2 as cv
import numpy as np
from PIL import Image

from atelier60 import BOOK, reel  # isort: skip
import body56
import eyes
import face53
import festival
import paint
from dance import SCORES, pose


def portrait(n):
    """The V52 portrait matte, processed in strips to bound temporary allocations."""
    path = BOOK / ("v51" if n in ("01", "05") else "v52") / "art" / (n + ".png")
    with Image.open(path) as source:
        raw = np.asarray(
            source.resize((1600, 1600), Image.Resampling.LANCZOS).convert("RGB")
        )
    matte = Image.new("L", (1600, 1600))
    g = aggdraw.Draw(matte)
    g.settransform((2, 0, 0, 0, 2, 0))
    g.symbol((0, 0), aggdraw.Symbol(paint.heads[n][-1]), None, aggdraw.Brush("white"))
    g.flush()
    m = cv.erode(
        cv.inRange(raw, (216, 190, 162), (255, 255, 255)), np.ones((3, 3), np.uint8)
    )
    cv.floodFill(m, None, (0, 0), 2)
    alpha = cv.GaussianBlur(
        np.asarray(matte) * cv.erode(np.uint8(m != 2), np.ones((3, 3), np.uint8)),
        (3, 3),
        0.62,
    )
    del m, matte, g
    inner = cv.erode(alpha, np.ones((5, 5), np.uint8)) if n in ("01", "front") else None
    rgba = np.empty((1600, 1600, 4), np.uint8)
    for y in range(0, 1600, 32):
        s = slice(y, y + 32)
        a = raw[s]
        if inner is not None:
            edge = (alpha[s] - inner[s])[:, :, None] / 255.0
            a = np.uint8(a + edge * ([100, 25, 19] - np.float32(a)) * 0.85)
        rgba[s, :, :3] = a * (alpha[s, :, None] / 255.0)
        rgba[s, :, 3] = alpha[s]
    return rgba


def lean(out):
    # Limits apply only to the current worker. Shared painters on disk are untouched.
    @lru_cache(None)
    def stored(n):
        path = out / ("pose-" + n + ".rgba")
        portrait(n).tofile(path)
        return np.asarray(
            np.memmap(path, mode="r", dtype="uint8", shape=(1600, 1600, 4))
        )

    for n in ("01", "front", "03"):
        stored(n)
    paint.portrait = stored
    for brush, name, count in [
        (body56, "paw", 4),
        (eyes, "feather", 4),
        (face53, "projection", 2),
    ]:
        setattr(brush, name, lru_cache(count)(getattr(brush, name).__wrapped__))


def take(lion, f):
    """Change the script before painting, leaving the V56 artist's depth order intact."""
    p = pose(lion, f)
    layer = festival.layer
    draw = FunctionType(
        layer.__code__, dict(layer.__globals__, sight=lambda _: deepcopy(p))
    )
    a, b = (draw(f, 960, bg, "film") for bg in (0, 255))
    return festival.produce.composite(a, b)[1]


if __name__ == "__main__":
    from dance import RETAKES

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("lion", choices=SCORES)
    parser.add_argument("--sample", action="store_true")
    parser.add_argument("--part", choices=["first", "last"])
    args = parser.parse_args()
    lean(args.out)
    frames = (
        [
            0,
            15,
            23,
            28,
            37,
            48,
            66,
            84,
            136,
            154,
            165,
            182,
            225,
            243,
            251,
            275,
            310,
            488,
            506,
            522,
            553,
            581,
            598,
        ]
        if args.sample
        else RETAKES
    )
    dest = args.out / (args.lion + ("-sample" if args.sample else "") + ".mov")
    if args.part:
        frames = [f for f in frames if (f < 110) == (args.part == "first")]
        dest = args.out / (args.lion + "-" + args.part + ".mov")
    reel(dest, ((f, take(args.lion, f)) for f in frames))
    print("Lossless", dest.stat().st_size, flush=True)
