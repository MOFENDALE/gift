"""Re-render the V5.5 brush in isolation and check the leap against both hind paws."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import score  # isort: skip
import body55
import tail
from festival import sight


def toe_clearance(p, ink):
    # Same 90-unit strip above each toe as in the crouch/flight review.
    paws = np.zeros_like(ink)
    leg = np.zeros((*ink.shape, 3), np.uint8)
    for i in (0, 2):
        leg.fill(0)
        body55.legs(leg, p, i)
        start = round(p.feet[i][0][1] - 90)
        paws[start:] |= leg[start:, :, 0] > 40
    gap = cv.distanceTransform(
        (~ink).astype(np.uint8), cv.DIST_L2, cv.DIST_MASK_PRECISE
    )
    return float(gap[paws].min() * p.scale)


def main():
    positions = []
    boxes = []
    toe = []
    ink = np.zeros((720, 1280, 3), np.uint8)
    for f in range(score.N):
        p = sight(f)
        assert p.f == 0 and p.t == f
        q = tail.spine(p)
        np.testing.assert_allclose(q[0, :2], p.hip + [-29, 22])
        np.testing.assert_allclose(
            np.linalg.norm(np.diff(q, axis=0), axis=1), tail.LENGTH / 80
        )
        positions.append(score.screen(q[:, :2], p.scale))
        ink.fill(0)
        tail.brush(ink, p)
        mask = ink[:, :, 0] > 3
        x, y, w, h = cv.boundingRect(mask.view(np.uint8))
        assert x > 0 and y > 0 and x + w < 1280 and y + h < 720, (f, x, y, w, h)
        box = score.screen(((x, y), (x + w - 1, y + h - 1)), p.scale)
        assert (box[0] >= [150, 4]).all() and (box[1] <= [1130, 705]).all(), (f, box)
        boxes.append(box)
        if 313 <= f <= 331:
            gap = toe_clearance(p, ink[:, :, 0] > 40)
            assert gap > 0, (f, gap)
            toe.append((gap, f))
    pos = np.asarray(positions)
    boxes = np.asarray(boxes)
    print(
        "tail bounds",
        boxes[:, 0].min(0),
        boxes[:, 1].max(0),
        "nearest hind toe (px, frame)",
        min(toe),
    )
    for n, limit in ((1, 16), (2, 5)):
        delta = np.linalg.norm(np.diff(pos, n=n, axis=0), axis=2)
        assert delta.max() < limit, (
            n,
            np.unravel_index(delta.argmax(), delta.shape),
            delta.max(),
        )
        print(
            "order",
            n,
            "peak root and tip",
            delta[:, [0, -1]].max(0),
            "all knots",
            delta.max(),
        )
    # The plume falls as the body rises and sweeps back as the paws take weight.
    assert pos[324, -1, 1] - pos[324, 0, 1] > 80
    assert pos[346, 0, 1] - pos[346, -1, 1] > 120
    np.testing.assert_allclose(
        pos[-1], tail.spine(score.produce.pose("idle", 0))[:, :2]
    )


if __name__ == "__main__":
    main()
