"""Build the three review plates from immutable V5.0 prints."""

import argparse
from pathlib import Path

import coil
import numpy as np
import rest
import stand
from PIL import Image
from studio import ROOT, Desk


def wallpaper(im):
    # Compose the actual painting inside the lock screen. Extend only blank paper.
    w, h = 1440, 3120
    a = np.asarray(im)
    y, x = np.nonzero(a[:, :, 1] < 184)
    l, r = max(0, int(x.min()) - 66), min(im.width, int(x.max()) + 67)
    size = min(im.width, r - l)
    crop = im.crop((l, 0, r, im.height))
    crop = crop.resize((w, round(w * im.height / size)), Image.Resampling.LANCZOS)
    top = round(h * 0.53 - (y.min() + y.max()) * 0.5 * w / size)
    assert top > 0 and h - crop.height > top
    out = Image.new("RGB", (w, h))
    out.paste(crop, (0, top))
    for i, j, edge in [(0, top, 0), (top + crop.height, h, crop.height - 1)]:
        sample = crop.crop((0, edge, w, edge + 1))
        paper = sample.resize((1, 1)).getpixel((0, 0))
        gradient = Image.linear_gradient("L").resize((1, j - i))
        if i == 0:
            gradient = gradient.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        out.paste(
            Image.composite(
                Image.new("RGB", (w, j - i), paper),
                sample.resize((w, j - i)),
                gradient.resize((w, j - i)),
            ),
            (0, i),
        )
    return out


def build(folder):
    for n, module in [("05", coil), ("01", stand), ("07", rest)]:
        d = Desk(n)
        module.draw(d)
        assert d.image.size == (2048, 2048)
        assert d.image.getpixel((0, 0)) == d.original.getpixel((0, 0))
        d.save(folder / "art", n)
        wallpaper(d.image).save(folder / "art" / f"{n}-wall.png")
        print(n, "OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT)
    build(ap.parse_args().out)
