"""Check the delivered or rebuilt pair on CPU, including decoded frames and supports."""

import sys
from pathlib import Path

import cv2 as cv
from animate import FRAMES, scratch, stretch


def score():
    ears = [scratch(f) for f in range(FRAMES)]
    beats = [p.f for p in ears[1:] if p.press > 0 and ears[p.f - 1].press == 0]
    assert beats == [52, 62, 71, 80, 97, 106, 115], beats
    for start in beats:
        p = ears[start + 3]
        assert p.press > 0.8 and p.blink == 1 and ears[start + 5].follow == 1
        assert p.kneeX - p.heelX > 90 and p.heelY - p.wy > 160, p.f
        assert p.wx < p.heelX - 20 and -150 < p.curl < -125, p.f
    # The gold spiral stays on the upper thigh during lift and release.
    for a, b in [(43, 53), (128, 137)]:
        x = [p.kneeX for p in ears[a : b + 1]]
        assert max(x) - min(x) < 10, (a, b)
    assert ears[91].press == 0 and 0 < ears[91].blink < 1
    assert ears[91].wy > ears[55].wy + 100
    for name in ("heelX", "heelY", "wx", "wy", "curl"):
        assert getattr(ears[146], name) == getattr(ears[0], name), name

    # Match landing order and compare world pins only while in stance.
    last = {}
    landings = []
    for f in range(FRAMES):
        p = stretch(f)
        planted = {
            foot: (x, y) for foot, (x, y, lift, _) in p.feet.items() if lift < 1e-6
        }
        assert len(planted) >= 3, f
        for foot, pin in planted.items():
            if foot in last:
                assert last[foot] == pin, (f, foot)
            elif f:
                landings.append((foot, f))
        if 83 <= f <= 110:
            assert len(planted) == 4 and p.cy > 140 and p.hy < -110, f
        last = planted
    assert landings == [("far", 43), ("near", 69), ("hind", 149), ("back", 168)], (
        landings
    )


def film(path, clip):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        assert cap.isOpened(), path
        assert cap.get(cv.CAP_PROP_FPS) == 30
        assert int(cap.get(cv.CAP_PROP_FOURCC)).to_bytes(4, "little") in (
            b"h264",
            b"avc1",
        )
        assert cap.get(cv.CAP_PROP_CODEC_PIXEL_FORMAT) == cv.VideoWriter_fourcc(*"I420")
        for f in range(FRAMES):
            ok, image = cap.read()
            assert ok and image.shape == (1080, 1920, 3), f
            assert abs(cap.get(cv.CAP_PROP_POS_MSEC) - f * 1000 / 30) < 0.1, f
            assert chr(int(cap.get(cv.CAP_PROP_FRAME_TYPE))) == (
                "P" if f % 15 else "I"
            ), f
            green = image[:, :, 1]
            assert green[[0, -1], :].min() > 230 and green[:, [0, -1]].min() > 230, f
            p = scratch(f) if clip == 3 else stretch(f)
            if clip == 3 and p.press > 0.8:
                # Folded hock: paper shows inside the bend; gold stays on the thigh.
                x = round(p.x + (p.heelX - 640) * p.s)
                y = round(p.y + ((p.heelY + p.wy) / 2 - 1200) * p.s)
                assert green[y - 5 : y + 5, x + 43 : x + 56].mean() > 205, f
                x = round(p.x + (p.kneeX - 640) * p.s)
                y = round(p.y + (p.kneeY - 1200) * p.s)
                thigh = image[y - 19 : y + 19, x - 22 : x + 22]
                gold = cv.inRange(thigh, (12, 110, 202), (115, 198, 255))
                assert cv.countNonZero(gold) > 350, f
            pins = (
                [(739, 1181), (965, 1103)]
                if clip == 3
                else [(x, y) for x, y, lift, _ in p.feet.values() if lift < 1e-6]
            )
            for x, y in pins:
                sx, sy = round(p.x + (x - 640) * p.s), round(p.y + (y - 1200) * p.s)
                assert green[sy - 12 : sy + 3, sx - 22 : sx + 23].min() < 130, (f, x, y)
        assert not cap.read()[0], path
    finally:
        cap.release()
    print(f"{path.name}: {FRAMES} frames OK")


if __name__ == "__main__":
    root = (
        Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    )
    score()
    for n in (3, 4):
        film(root / f"{n:02d}.mp4", n)
