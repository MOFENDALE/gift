"""06 · 只读检查试片/成片，逐格核帧型、支撑、留边和受力远臂。"""

import sys
from collections import Counter
from pathlib import Path

import cv2 as cv
import numpy as np
from chase import N, pose

# Follow the red lining and then the fur edge where the hem closes over it.
LINING = [
    (714, 679),
    (669, 659),
    (658, 657),
    (649, 683),
    (637, 673),
    (678, 682),
    (661, 680),
    (640, 696),
]


def landing(bgr, f):
    if 124 <= f <= 131:
        x, y = LINING[f - 124]
        assert bgr[y, x, 1] < (130 if f <= 129 else 210), (f, "chin seam", x, y)
    # Test the decoded toe contours as well as the designed pins. The far toes
    # round off four pixels below the pin; keep the shadow out of the sample.
    for start, end, x, y in [
        (121, 130, 845, 900),  # supporting hind toes below the crossing forepaw
        (121, 131, 1138, 922),
        (131, 154, 672, 969),
        (138, 154, 1085, 943),
    ]:
        rows = np.nonzero(bgr[y - 12 : y + 13, x - 16 : x + 17, 1] < 145)[0]
        if start <= f <= end:
            assert rows.size and abs(int(rows.max()) - 12) <= 2, (f, x, y)
        elif start > 121 and f == start - 1:
            assert not rows.size or rows.max() < 9, (f, x, "early contact")


def check(path):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    assert cap.isOpened(), path
    assert int(cap.get(cv.CAP_PROP_FOURCC)).to_bytes(4, "little") == b"h264"
    assert int(cap.get(cv.CAP_PROP_CODEC_PIXEL_FORMAT)).to_bytes(4, "little") == b"I420"
    assert abs(cap.get(cv.CAP_PROP_FPS) - 30) < 0.001
    w = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
    h = w * 9 // 16
    assert w in (704, 1920)
    anchors = {}
    counts = Counter()
    clearance = []
    spans = []
    for f in range(N):
        ok, bgr = cap.read()
        assert ok and bgr.shape == (h, w, 3), f
        expected = "P" if f % 15 else "I"
        assert cap.get(cv.CAP_PROP_FRAME_TYPE) == ord(expected), f
        x, y, r, s = cv.boundingRect(cv.inRange(bgr, (0, 0, 0), (182, 145, 255)))
        margin = min(x, y, w - x - r, h - y - s)
        assert margin > 0.04 * h and r > w * 0.3 and s > h * 0.58, (f, x, y, r, s)
        clearance.append(margin)
        if w == 1920 and 121 <= f <= 154:
            landing(bgr, f)
        if w == 1920 and 138 <= f <= 162:
            # Only the embroidered hem should put this much gold beside the tail.
            gold = cv.inRange(bgr[610:835, 450:642], (0, 110, 183), (126, 206, 255))
            assert cv.countNonZero(gold) > 2000, (f, "hidden cape")
        p = pose(f)
        for key, (u, v, lift, _) in p.feet.items():
            if lift > 0:
                anchors.pop(key, None)
            else:
                assert anchors.setdefault(key, (u, v)) == (u, v), (f, key)
        assert anchors.keys() & {"near", "far"} and anchors.keys() & {"hind", "back"}, f
        counts[len(anchors)] += 1
        if 83 <= f <= 96:
            # Fixed vertical transect through the red sleeve above the braced far wrist.
            ix = round((p.x + (745 - 640) * p.s) * w / 1920)
            ink = np.flatnonzero(
                bgr[round(270 * w / 704) : round(327 * w / 704), ix, 1] < 179
            )
            assert ink.size and ink[-1] - ink[0] + 1 >= w * 0.052, (f, ix)
            spans.append(int(ink[-1] - ink[0] + 1))
    assert not cap.read()[0]
    cap.release()
    print(
        f"{w}x{h} {N} frames · supported feet: {dict(counts)} · margin {min(clearance)}px · forearm sample {min(spans)}..{max(spans)}px"
    )


if __name__ == "__main__":
    check(Path(sys.argv[1]))
