"""Encode a V60 lion's transparent companion films. No intermediate frame trees."""

import argparse
import time
from pathlib import Path

from atelier60 import IDS, LIB, V58, bake, encode, read
from costume import paint
from PIL import Image

# Gold against jade loses the most colour detail at the brow and the moving cuff.
DETAIL_CRF = {("jade", "chase"): 9, ("jade", "wash"): 20}


def companion(lion, key, root):
    row = LIB[key]
    for i, (frame, alpha) in enumerate(read(V58 / row["src"], True)):
        rgba = paint(frame.to_ndarray(format="rgba"), bake.pose(key, i), lion, key)
        if key == "idle" and not i:
            Image.fromarray(rgba).save(root / "idle.webp", quality=94)
        yield rgba, alpha
    assert i + 1 == row["n"]


def build(out, lion, keys):
    target = out / lion
    target.mkdir(parents=True, exist_ok=True)
    for key in keys:
        begin = time.monotonic()
        clip = target / (key + ".webm")
        encode(clip, companion(lion, key, target), crf=DETAIL_CRF.get((lion, key), 29))
        print(
            lion,
            key,
            clip.stat().st_size,
            round(time.monotonic() - begin, 2),
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("lion", choices=IDS[1:])
    parser.add_argument("keys", nargs="+", choices=list(LIB))
    args = parser.parse_args()
    build(args.out, args.lion, args.keys)
