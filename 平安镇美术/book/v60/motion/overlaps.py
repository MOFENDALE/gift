"""Check the portrait, moving sleeve and letter against the original V58 pixels."""

import argparse
from pathlib import Path

import cv2 as cv
import numpy as np
from atelier60 import LIB, ROOT, V58, bake, read
from costume import chase_lift, paint, stationery, wash_masks
from PIL import Image, ImageDraw


def sample(folder, name):
    path = folder / (name + ".webm")
    if folder == V58:
        path = folder / LIB[name]["src"]
    for f, frame in enumerate(read(path)):
        if f in WINDOWS[name]:
            yield f, frame.to_ndarray(format="rgba")


WINDOWS = {
    "chase": [80, 91, 93, 97, 103, 111, 117, 124, 130, 137, 140],
    "wash": [53, 55, 57, 60, 64, 68, 86, 88, 93, 97],
    "probe": [0, 19, 25, 37],
}


def window(p, name, source):
    if name == "chase":
        x, y = 0.75 * p.face[0], 0.75 * (p.face[1] - chase_lift(p))
        v, u = np.ogrid[:540, :960]
        mask = ((u - x) ** 2 + (v - y + 82) ** 2) < 170**2
        return x, y - 52, mask
    if name == "wash":
        x, y = p.feet[3][0] * 0.75
        sleeve, cuff = wash_masks(p)
        return (
            x - 19,
            y + 44,
            (cuff > 200) | ((sleeve > 200) & (np.arange(540)[:, None] > 328)),
        )
    return 740, 232, (stationery(p) > 210) & (source[:, :, 3] > 220)


def panel(a, x, y):
    x0 = min(960 - 342, max(0, int(x) - 171))
    y0 = min(540 - 232, max(0, int(y) - 116))
    patch = Image.fromarray(a[y0 : y0 + 232, x0 : x0 + 342])
    dst = Image.new("RGB", patch.size, "#FFF7DF")
    dst.paste(patch, (0, 0), patch)
    return dst


def delta(img, mask, target):
    e = cv.absdiff(target, img[mask, :3])
    return round(float(e.mean()), 2), round(float((e.max(axis=1) > 32).mean()), 4)


def check(folder, lion, before=None, out=None):
    count = 0
    sheet = Image.new("RGB", (1026, 232 * 9))
    pen = ImageDraw.Draw(sheet)
    saved = 0
    for name in WINDOWS:
        errors = []
        old = sample(before, name) if before else None
        for (f, a), (t, b) in zip(sample(V58, name), sample(folder, name), strict=True):
            assert f == t
            p = bake.pose(name, f)
            x, y, mask = window(p, name, a)
            ref = paint(a.copy(), p, lion, name)
            if name == "probe":
                assert np.array_equal(a[mask], ref[mask])
            mask &= a[:, :, 3] > 224
            assert mask.sum() > 200
            target = ref[mask, :3]
            now = delta(b, mask, target)
            count += 1
            if before:
                g, c = next(old)
                assert f == g
                bad = delta(c, mask, target)
                if (
                    f
                    in {
                        "chase": (93, 103, 113, 117, 140),
                        "wash": (55, 60, 88),
                        "probe": (19, 37),
                    }[name]
                ):
                    for j, img in enumerate((a, c, b)):
                        sheet.paste(panel(img, x, y), (j * 342, saved * 232))
                    pen.text(
                        (3, saved * 232 + 3),
                        name + " " + str(f),
                        fill="#006396",
                        stroke_width=1,
                        stroke_fill="#FFFFFF",
                    )
                    saved += 1
                errors.append((now, bad))
            else:
                errors.append((now, None))
        avg = np.mean([e[0] for e in errors], axis=0)
        print(name, "new", np.round(avg, 4), end=" ")
        if before:
            prev = np.mean([e[1] for e in errors], axis=0)
            print("old", np.round(prev, 4), end=" ")
            assert prev[0] > avg[0] and prev[1] > avg[1], name
        print(flush=True)
        assert avg[0] < 10 and avg[1] < 0.055, (name, avg)
    if before:
        assert saved == 9
        sheet.save(out / "repair.jpg", quality=96)
    print(lion, count, "verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lion")
    parser.add_argument("--before", type=Path)
    parser.add_argument("--folder", type=Path)
    args = parser.parse_args()
    check(
        args.folder or ROOT / "films" / args.lion,
        args.lion,
        args.before,
        args.before and args.before.parent,
    )
