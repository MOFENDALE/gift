"""Rebuild the four paintings from the earlier 2048 px proofs."""

import argparse
import sys
from pathlib import Path

import aggdraw
import cv2
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "v51"))
from studio import ORIGINAL, Desk, remap

S = 2048 / 750


class Sheet(Desk):
    def __init__(self, key, colour):
        self.original = Image.open(ORIGINAL / (key + ".png")).convert("RGB")
        self.image = remap(self.original, colour)
        self.origin(scale=S)

    def paint(self, path, colour, alpha=1, edge=0, soft=0.42, ink="581710"):
        super().paint(path, colour, alpha, edge * self.s, soft, ink)

    def paper(self, key):
        # Reunite exposed areas of the old and new sheets at the white point;
        # keep a feathered transition into the edge antialias and ground shadows.
        a = np.asarray(self.image).copy()
        field = a[:, :, 1].copy()
        sky = cv2.morphologyEx(
            np.uint8(field > 173), cv2.MORPH_OPEN, np.ones((11, 11), "uint8")
        )
        cv2.floodFill(sky, None, (0, 0), 2)
        w = np.clip((field.astype("f") - 205) / 32, 0, 1) * (sky == 2)
        if key == "07":
            # Clear the incompatible cast shadows under the two redrawn legs.
            y, x = np.ogrid[:2048, :2048]
            floor = (x > 232 * S) & (y > 540 * S) & (sky == 2)
            w[floor] = np.clip((field[floor].astype("f") - 139) / 56, 0, 1)
        tone = (255, 246, 237) if key == "07" else (255, 248, 240)
        a[:] = np.rint(a + (np.array(tone) - a) * w[:, :, None])
        self.image = Image.fromarray(a)
        if key == "07":
            self.light(350, 562, 154, 25, "ae6749", 0.25, "paper")
            self.light(456, 571, 72, 12, "8a402c", 0.46, "paper")
            self.light(533, 552, 80, 14, "a54630", 0.35, "paper")
            self.light(295, 575, 68, 10, "972c23", 0.37, "paper")

    def take(self, source, outline, blur=0.75):
        mask = Image.new("L", (2048, 2048))
        canvas = aggdraw.Draw(mask)
        canvas.settransform((S, 0, 0, 0, S, 0))
        canvas.symbol((0, 0), aggdraw.Symbol(outline), None, aggdraw.Brush("white"))
        canvas.flush()
        self.image.paste(source, mask=mask.filter(ImageFilter.GaussianBlur(blur)))


def make(pair, out):
    if pair == "02":
        import front

        front.draw(Sheet("02", "01"), Sheet("off2", "07"), out)
    else:
        import plain

        base = Sheet("off" + pair[-1], pair)
        src = Image.open(ROOT.parent / "v51/art" / (pair + ".png"))
        plain.draw(base, src, pair)
        base.paper(pair)
        base.save(out, "off" + pair[-1])


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--out", type=Path, default=ROOT / "art")
    args.add_argument("poses", nargs="*")
    a = args.parse_args()
    for pose in a.poses or ["02", "01", "07"]:
        if pose not in ("02", "01", "07"):
            args.error(pose)
        make(pose, a.out)
