"""在 v61 目录执行 python -B -m scenery.check，可加 --films 核实正式透明片。"""

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np

import stage61

from . import draw

ROOT = Path(__file__).resolve().parents[1]
# 帧号、掌号、梅桩顶心。踏上同一桩的前后两掌有透视高差。
LANDINGS = {
    100: (1, 546, 530),
    103: (3, 546, 530),
    109: (0, 418, 530),
    112: (2, 418, 530),
    157: (3, 807, 466),
    160: (1, 807, 466),
    165: (2, 678, 466),
    168: (0, 678, 466),
}


def patch(alpha, xy, radius=3):
    x, y = np.rint(np.array(xy) * 0.75).astype(int)
    return alpha[y - radius : y + radius + 1, x - radius : x + radius + 1].max()


def contact(alpha, lion, f, d):
    if lion == "black":
        # Only one paw can bear on the hide. Check the other three even
        # between strikes: a planted toe in the barrel used to pass here.
        strike = None
        if 101 <= f <= 112 or 127 <= f <= 138:
            strike = 3
        elif 203 <= f <= 242:
            strike = 1
        for i, (x, y, lift) in enumerate(d["feet"]):
            if i == strike:
                assert not lift and abs(x - 712) <= 1.1 and abs(y - 551) < 1, (f, i)
                assert patch(alpha, (x, y)) == 255
            elif not lift:
                # Allow for half the paw at the left rim, or a landing
                # distinctly in front of the drum on the way out.
                assert x <= 585 or y >= 630, (lion, f, i, x, y)
    if lion == "jade":
        for i, (x, y, lift) in enumerate(d["feet"]):
            if i == 3 and 56 <= f <= 59:
                assert not lift and np.allclose((x, y), (397, 540)), (f, i)
                assert patch(alpha, (x, y)) == 255
            elif not lift and f <= 85:
                assert x <= 335, (lion, f, i, x, y)
            elif not lift and f >= 285:
                # The four plinths share a baseline at y=602.
                assert y > 602, (lion, f, i, x, y)
    if lion == "jade" and f in LANDINGS:
        i, cx, cy = LANDINGS[f]
        x, y, lift = d["feet"][i]
        assert not lift and ((x - cx) / 58) ** 2 + ((y - cy) / 17) ** 2 < 1, (
            lion,
            f,
            i,
            x,
            y,
        )
        assert patch(alpha, (x, y)) == 255
    if lion == "white":
        for b, x, y, i in d["prints"]:
            if b == f:
                assert np.allclose(d["feet"][i], (x, y, 0)), (lion, f, i)
                assert patch(alpha, (x, y)) > 20, (lion, f, i)
    if lion == "pink":
        if 164 <= f <= 204:
            assert patch(alpha, d["nose"], 9) == 255, (lion, f)
        if f in (157, 208):
            assert not patch(alpha, d["nose"], 9), (lion, f)


def source(lion, show):
    a = np.empty((540, 960, 4), np.uint8)
    first, last = show["appear"] + 1, show["endLine"]
    for f in range(show["n"]):
        d = stage61.info(lion, f)
        a.fill(0)
        result = draw(a, lion, f, d)
        assert result is a
        alpha = a[..., 3]
        assert bool(alpha[0].any()) == (first <= f <= last), (lion, f, "top")
        assert not alpha[:, -1].any() and not alpha[-1].any(), (lion, f, "right/bottom")
        if lion != "pink" or f >= 46:
            assert not alpha[:, 0].any(), (lion, f, "left")
        if first <= f <= d["catch"]:
            assert patch(alpha, d["knot"]), (lion, f, "knot")
        if f == d["catch"] + 33:
            assert not alpha[:305].any(), (lion, f, "withdrawal")
        contact(alpha, lion, f, d)
    # 绢门、贴鼻花瓣和采青时贴着须面的提绳在前。其余道具在后。
    for f in (0, show["catch"]):
        a.fill(255)
        d = stage61.info(lion, f)
        draw(a, lion, f, d)
        green = lion in ("red", "jade") and f == show["catch"]
        assert (a != 255).any() == (green or (lion == "pink" and f == 0)), (lion, f)
        if green:
            assert patch(255 - a[..., 1], d["knot"]) > 20
    if lion == "pink":
        a.fill(255)
        d = stage61.info(lion, 184)
        draw(a, lion, 184, d)
        assert patch(255 - a[..., 1], d["nose"], 9) > 20


def film(lion, show):
    from verify61 import connected

    first, last = show["appear"] + 2, show["endLine"]
    frames = stage61.atelier60.read(ROOT / "films" / lion / "greet.webm")
    count = 0
    for f, frame in enumerate(frames):
        # libvpx 的 alpha 首行。最早的 2/255 经 VP9 后仅余 0 或 1，出画压缩残差峰值 3。
        plane = frame.planes[3]
        alpha = np.ndarray(
            (540, 960), np.uint8, buffer=plane, strides=(plane.line_size, 1)
        )
        peak = alpha[0, 600:].max()
        assert (peak > 8) == (first <= f <= last), (lion, f, peak)
        assert connected(alpha, stage61.pose(lion, f)), (lion, f, "neck")
        count += 1
    assert count == show["n"], (lion, count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--films", action="store_true")
    args = parser.parse_args()
    cv.setNumThreads(1)
    js = (ROOT / "shows.js").read_text(encoding="utf8")
    shows = json.loads(js.split("=", 1)[1].strip().rstrip(";"))
    for lion in stage61.CAST:
        show = shows[lion]
        d = stage61.info(lion, 0)
        assert all(show[k] == d[k] for k in ("appear", "catch", "n"))
        source(lion, show)
        if args.films:
            film(lion, show)
        print(
            lion,
            show["n"],
            "frames",
            "source",
            show["appear"] + 1,
            "decoded" if args.films else "expected",
            show["appear"] + 2,
            "end",
            show["endLine"],
            flush=True,
        )


if __name__ == "__main__":
    main()
