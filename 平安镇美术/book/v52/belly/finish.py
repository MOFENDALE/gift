"""08 and off8. Draw upright, with the ground on the right."""

import argparse
import sys
from pathlib import Path

import aggdraw
import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "v51"))
from body import far_legs, near_legs, tail, trunk
from portrait import face, forefoot
from studio import ORIGINAL, Desk, clamp


class Paper(Desk):
    def __init__(self):
        self.image = Image.new("RGB", (2048, 2048), "#ffF9F3")
        self.origin(scale=2)
        # Flattened shadow under the ear, cheek, side and plume. All four feet are up.
        for x, y, w, h, opacity in [
            (674, 143, 32, 99, 0.22),
            (746, 311, 50, 114, 0.21),
            (730, 447, 60, 162, 0.36),
            (722, 423, 48, 78, 0.45),
            (681, 577, 72, 188, 0.32),
            (671, 552, 56, 130, 0.48),
            (707, 774, 105, 134, 0.26),
            (776, 844, 60, 107, 0.28),
            (805, 846, 22, 60, 0.31),
            (752, 926, 25, 33, 0.16),
        ]:
            self.light(x, y, w, h, "9c5343", opacity, "all")

    def crown(self):
        # Retain the angle of 08 and its original forehead and horn. Lift brown ink,
        # restrain lemon yellow. The thin white streaks below this cut are excluded.
        im = Image.open(ORIGINAL / "08.png").transpose(Image.Transpose.ROTATE_90)
        box = (680, 80, 1560, 850)
        a = np.array(im.crop(box), dtype="f")
        r, g, b = a.transpose(2, 0, 1)
        a += clamp((116 - r) / 85)[:, :, None] * np.array([40, 17, 14])
        a += (clamp((g - b - 55) / 65) * clamp((r - 147) / 68))[:, :, None] * np.array(
            [0, -15, 39]
        )
        a += (clamp((r - g - 71) / 70) * clamp((95 - g + b) / 60))[
            :, :, None
        ] * np.array([0, 10, 8])
        mask = Image.new("L", im.size)
        d = aggdraw.Draw(mask)
        d.settransform((2, 0, 0, 0, 2, 0))
        d.symbol(
            (0, 0),
            aggdraw.Symbol(
                "M375 301 L373 234 L372 161 L397 111 L431 109 L468 151 L477 163 L521 162 L567 155 L608 187 L648 220 L727 327 L742 379 L659 419 L459 397 L383 306Z"
            ),
            None,
            aggdraw.Brush("white"),
        )
        d.flush()
        # No imported stock or baked shadow in the masked lacquer region.
        matte = np.array(mask.crop(box))
        exterior = np.uint8((g > 216) & (b > 191))
        cv2.floodFill(exterior, None, (0, 0), 2)
        matte[exterior == 2] = 0
        self.image.paste(
            Image.fromarray(np.clip(a, 0, 255).astype("uint8")),
            box,
            Image.fromarray(matte),
        )


def draw(worn):
    d = Paper()
    tail(d)
    far_legs(d, worn)
    trunk(d, worn)
    near_legs(d, worn)
    d.crown()
    face(d)
    forefoot(d)
    return d.image.transpose(Image.Transpose.ROTATE_270)


def verify(pair):
    # These windows use the upright 2048 grid. A head swap or lost pad must fail.
    on, off = [np.rot90(np.asarray(im)) for im in pair]
    assert np.array_equal(on[:840], off[:840])
    for x, y in [(315, 471), (230, 764), (491, 836), (469, 460)]:
        window = np.s_[2 * y - 17 : 2 * y + 17, 2 * x - 17 : 2 * x + 17]
        assert np.array_equal(on[window], off[window]), (x, y)
        if y != 460:
            assert on[window][:, :, 1].mean() > 116
    for img, worn in zip((on, off), (True, False)):
        r, g, b = img.transpose(2, 0, 1).astype("i")
        gold = ((r > 210) & (g > 130) & (b < 114))[1100:1520, 632:1398].sum()
        assert gold > 40000 if worn else gold < 1500, gold
        # Reject a missing thigh or an unpainted seam along the hip.
        assert (g[1180:1280, 490:556] < 225).mean() > 0.98
        assert (g[1350:1420, 660:702] < 228).mean() > 0.98


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE.parent / "art")
    ap.add_argument(
        "--check", action="store_true", help="redraw and compare without saving"
    )
    args = ap.parse_args()
    pair = [draw(True), draw(False)]
    verify(pair)
    for name, sheet in zip(("08", "off8"), pair):
        path = args.out / (name + ".png")
        if not args.check:
            args.out.mkdir(parents=True, exist_ok=True)
            sheet.save(path)
        with Image.open(path) as im:
            assert im.size == (2048, 2048) and im.mode == "RGB"
            assert np.array_equal(im, sheet), path
        print(name, "OK")


if __name__ == "__main__":
    main()
