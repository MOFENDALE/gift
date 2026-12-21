"""Three full-size rear drawings. Coordinates on a half-size tracing sheet."""

import argparse
import re
import sys
from hashlib import sha256
from pathlib import Path

import mane
import mantle
import numpy as np
import paws
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "v51"))
from studio import ORIGINAL, Desk

NAMES = ("rearL", "rearR", "back")
# Half-size x and full-size last line of deep ink, from screen left.
SOLES = {
    "rearL": [(324, 1885), (494, 1932), (584, 1845), (724, 1888)],
    "rearR": [(330, 1882), (486, 1821), (571, 1944), (712, 1895)],
    "back": [(349, 1910), (685, 1916)],
}
PAIR = re.compile(r"(-?[\d.]+) +(-?[\d.]+)")


class Paper(Desk):
    def __init__(self, name):
        # Keep the margins of this print. Lay fresh paper across the old drawing
        # by interpolating the pigment of its two clear vertical margins.
        source = Image.open(ORIGINAL / (name + ".png"))
        assert source.size == (2048, 2048) and source.mode == "RGB"
        self.right = name == "rearR"
        self.back = name == "back"
        m = np.array(source, dtype="f")
        x = np.clip((np.arange(2048, dtype="f") - 64) / 1920, 0, 1)[None, :, None]
        body = (
            m[:, 40:88].mean(1, keepdims=True) * (1 - x)
            + m[:, -88:-40].mean(1, keepdims=True) * x
        )
        f = np.clip(np.minimum(x, 1 - x) * 20, 0, 1)
        self.image = Image.fromarray(np.uint8(np.rint(m + (body - m) * f)))
        self.origin(0, 0, 2)

    def at(self, x=0, y=0, w=1, h=1):
        # Mirroring is per brush, before lighting. The footfalls, ear, cheek,
        # horns, line of the neck and sweep of the tail have separate marks.
        if self.right:
            x, w = 1024 - x, -w

        def pen(path, colour, alpha=1, edge=0, soft=0.52, ink="571315"):
            def move(m):
                return f"{x + w * float(m[1]):.3f} {y + h * float(m[2]):.3f}"

            if not isinstance(colour, str):
                a, b, c, d, r, s = colour
                colour = x + w * a, y + h * b, abs(w * c), abs(h * d), r, s
            self.paint(PAIR.sub(move, path), colour, alpha, edge * 1.61, soft, ink)

        return pen

    def glow(self, x, y, w, h, *args):
        self.light(1024 - x if self.right else x, y, w, h, *args)


def render(name):
    d = Paper(name)
    paws.floor(d)
    if d.back:
        paws.rear(d)
        mantle.back(d)
        mane.back(d)
    else:
        paws.quarter(d)
        mantle.quarter(d)
        mane.quarter(d)
    # Reflected colour along the floor and localized warm glints on the metal.
    d.light(377, 931, 219, 34, "ff9764", 0.19)
    d.light(718, 909, 182, 85, "81202a", 0.14)
    d.light(380, 782, 124, 88, "ffefd2", 0.24, "milk")
    if d.back:
        d.light(391, 619, 93, 38, "fffab6", 0.43, "gold")
        d.light(569, 709, 98, 18, "fffab1", 0.46, "gold")
        d.light(632, 682, 147, 58, "7f141a", 0.26)
        d.light(568, 802, 105, 82, "e2a486", 0.22, "milk")
    else:
        if d.right:
            d.light(431, 701, 84, 38, "fffac3", 0.57, "gold")
            d.light(269, 530, 128, 249, "ffa450", 0.22)
            d.light(695, 614, 151, 116, "7f131e", 0.31)
            d.light(595, 265, 97, 116, "c0351e", 0.32)
        else:
            d.light(533, 639, 71, 40, "fffbbb", 0.6, "gold")
            d.light(458, 738, 73, 35, "fffdc7", 0.55, "gold")
            d.light(630, 694, 118, 181, "84121b", 0.29)
            d.light(393, 189, 96, 98, "ffb46d", 0.16)
        d.glow(663, 756, 107, 88, "80111c", 0.37)
        d.glow(648, 754, 89, 145, "d59172", 0.32, "milk")
    # Light is painted in page coordinates after both garments are laid in.
    d.light(372, 669, 125, 82, "ffcf73", 0.29, "gold")
    d.light(676, 648, 105, 129, "cd6c22", 0.33, "gold")
    d.light(660, 701, 145, 83, "6b1019", 0.16)
    d.light(401, 691, 151, 72, "ff7c39", 0.24)
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE.parent / "art")
    parser.add_argument("--view", choices=NAMES)
    args = parser.parse_args()
    for n in [args.view] if args.view else NAMES:
        d = render(n)
        d.save(args.out, n)
        path = args.out / (n + ".png")
        with Image.open(path) as img:
            assert img.mode == "RGB" and img.size == (2048, 2048)
            assert np.array_equal(img, d.image)
            pixels = np.array(img)
            pigment = pixels.min(axis=2)
            dark = pigment < 110
            l, r = (402, 682) if n == "rearR" else (342, 622)
            # Pale nape wool must fill the space between the mane and collar.
            assert pigment[930:1046, 2 * l : 2 * r].max() < 243
            ink = (pixels[:, :, 1] < 110) & (pixels[:, :, 0] < 160)
            for cx, expected in SOLES[n]:
                marks = np.where(ink[:, cx * 2 - 16 : cx * 2 + 16])[0]
                assert abs(int(marks.max()) - expected) <= 2, (n, cx)
            y, x = np.where(dark)
            assert x.min() > 65 and x.max() < 1983 and y.min() > 64 and y.max() < 2000
            assert dark.sum() > 560000
        print(n, sha256(path.read_bytes()).hexdigest(), flush=True)


if __name__ == "__main__":
    main()
