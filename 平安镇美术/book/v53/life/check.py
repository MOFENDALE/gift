"""Check the V53 pose score. --film also reads the four takes and ribbon tracks."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import life

SAMPLES = {
    "idle": (0, 45, 95, 130, 158, 320, 390, 425, 449, 481, 619, 899),
    "tap": (0, 6, 9, 18, 28, 35, 54, 74),
    "pet": (0, 11, 17, 24, 36, 48, 59, 60, 61, 72, 79, 89),
    "gift": (0, 9, 23, 33, 46, 57, 75, 89, 94, 100, 107, 119),
}


def check_score(name, seq):
    wag = np.array([p.wag for p in seq])
    assert not wag[:6].any() and not wag[-6:].any()
    assert 0 < abs(wag).max() <= 1
    for d, values in zip(
        (0, 1, 2, 3, 5), np.stack([p.fan for p in seq]).T, strict=True
    ):
        np.testing.assert_array_equal(
            values, wag[np.maximum(0, np.arange(len(seq)) - d)]
        )

    for f, p in enumerate(seq):
        assert p.f == 0 and p.face[2] == 1, (name, f)
        assert -1e-12 <= p.lid <= 1 + 1e-12 and 0 <= p.face[6] <= 1, (name, f)
        assert all(h == 0 for _, h in p.feet), (name, f)
        np.testing.assert_array_equal(
            [pt for pt, _ in p.feet], [[533, 604], [761, 597], [389, 635], [661, 643]]
        )

    def state(p):
        return np.r_[p.face, p.lid, p.ear, p.chest, p.hip, p.root, p.hem, p.fan]

    states = np.stack([state(p) for p in seq])
    assert np.isfinite(states).all()
    for f in (0, -1):
        np.testing.assert_array_equal(states[f], state(life.pose("idle", 0)))
    if name == "pet":
        np.testing.assert_array_equal(states[24], states[60])
        assert all(p.lid == 1 for p in seq[24:61])
    anchors = np.array([life.anchor(p) for p in seq])
    np.testing.assert_array_equal(anchors[0], [517, 366, 9])
    assert np.all((3 <= anchors[:, 2]) & (anchors[:, 2] <= 16))
    step = np.linalg.norm(np.diff(anchors[:, :2], axis=0), axis=1).max()
    assert step < 6, (name, step)
    print(f"{name}: {len(seq)} poses, max clasp step {step:.3f} px")
    return anchors


def check_film(folder, name, seq, anchors):
    import cv2 as cv
    import movie

    js = (folder / "tracks.js").read_text(encoding="utf8")
    tracks = json.loads(js.split("window.LionTracks=")[1].split(";")[0])
    np.testing.assert_array_equal(tracks[name], anchors.round(3))
    cap = cv.VideoCapture(str(folder / f"{name}.mp4"))
    try:
        assert cap.get(cv.CAP_PROP_FPS) == 30, name
        errors = []
        for f, p in enumerate(seq):
            ok, frame = cap.read()
            assert ok and frame.shape == (1080, 1920, 3), (name, f)
            if f not in SAMPLES[name]:
                continue
            raw = movie.render(p, 1920)
            if name == "pet" and f == 24:
                start = raw.copy()
            if name == "pet" and f == 60:
                np.testing.assert_array_equal(start, raw)
            rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
            # Compare the head and shoulders without diluting the error with paper.
            area = np.s_[120:820, 600:1470]
            error = cv.norm(raw[area], rgb[area], cv.NORM_L1) / raw[area].size
            assert error < 4, (name, f, error)
            errors.append(error)
        assert not cap.read()[0], name
        print(f"{name}: {len(errors)} samples, max RGB mean error {max(errors):.3f}")
    finally:
        cap.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--film", nargs="?", type=Path, const=ROOT, metavar="DIR")
    args = parser.parse_args()
    assert life.counts == {"idle": 900, "tap": 75, "pet": 90, "gift": 120}
    for name, n in life.counts.items():
        seq = [life.pose(name, f) for f in range(n)]
        anchors = check_score(name, seq)
        if args.film:
            check_film(args.film, name, seq, anchors)
