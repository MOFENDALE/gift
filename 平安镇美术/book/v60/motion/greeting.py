"""Dress the new performances. Run pack.py next for the final VP9 and original audio."""

import argparse
from pathlib import Path

import av
from atelier60 import BASE, read, reel
from costume import paint
from dance import RETAKES, SCORES, pose
from omens import perform
from PIL import Image


def takes(path):
    # The intermediate reel contains only new acting. The timestamps retain the
    # position in the performance, including gaps between the new sections.
    with av.open(path) as src:
        stream = src.streams.video[0]
        stream.codec_context.thread_count = 1
        for frame in src.decode(stream):
            yield round(30 * frame.time), frame.to_ndarray(format="rgba")


def merge(path):
    from itertools import chain

    cues = (
        takes(path)
        if path.exists()
        else chain.from_iterable(
            takes(path.with_stem(path.stem + "-" + part)) for part in ("first", "last")
        )
    )
    for f, old in enumerate(read(BASE)):
        if f in RETAKES:
            n, pixels = next(cues)
            assert n == f, (n, f)
        else:
            pixels = old.to_ndarray(format="rgba")
        yield f, pixels
    assert f == 599 and next(cues, None) is None


def style(img, lion, f):
    p = pose(lion, f)
    return perform(paint(img, p, lion, "greet"), lion, p)


def production(lion, path, poster):
    for f, pixels in merge(path):
        rgba = style(pixels, lion, f)
        if not f:
            Image.fromarray(rgba).save(poster, quality=94)
        yield f, rgba


def sheet(out, lion, seq):
    tiles = Image.new("RGB", (4 * 384, 6 * 216))
    for j, (f, rgba) in enumerate(seq):
        pic = Image.fromarray(style(rgba, lion, f)).resize((384, 216))
        x, y = j % 4 * 384, j // 4 * 216
        tiles.paste(["#fff1d7", "#352334", "#d9dfd2"][j % 3], (x, y, x + 384, y + 216))
        tiles.paste(pic, (x, y), pic)
    tiles.save(out / (lion + "-show.jpg"), quality=95)


def build(out, lion, sample):
    if sample:
        sheet(out, lion, takes(out / (lion + "-sample.mov")))
        return
    dest = out / "batch" / lion
    dest.mkdir(parents=True, exist_ok=True)
    path = out / (lion + "-rgba.mov")
    reel(path, production(lion, out / (lion + ".mov"), dest / "greet.webp"))
    print(lion, "rgba", path.stat().st_size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("lion", choices=SCORES)
    parser.add_argument("--sample", action="store_true")
    args = parser.parse_args()
    build(args.out, args.lion, args.sample)
