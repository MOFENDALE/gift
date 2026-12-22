"""Preserve the drum cues. Carry the letter to its landing point before release."""

import sys
from pathlib import Path

import numpy as np

BOOK = Path(__file__).resolve().parents[1]
sys.path.insert(1, str(BOOK))
sys.path.append(str(BOOK / "v55"))
from v55 import score as old
from v55.score import STEPS, N, key, produce, screen  # noqa: F401


def pose(f):
    p = old.pose(f)
    if 430 < f < 559:
        # Last stride into the offer, then withdraw over the planted rear leg.
        hip, chest, nose, yaw = key(
            f,
            (430, 0, 0, 0, 0),
            (452, 13, 18, 19, 0),
            (465, 21, 31, 37, 0.035),
            (478, 26, 40, 54, 0.076),
            (483, 24, 38, 52, 0.06),
            (496, 3, 1, 3, 0),
            (512, -9, -23, -26, 0),
            (529, -9, -23, -26, 0),
            (545, -4, -11, -9, 0),
            (559, 0, 0, 0, 0),
        )
        p.hip[0] += hip
        p.root[0] += hip
        p.chest[0] += chest
        p.face[0] += nose
        p.face[2] += yaw
        # The muzzle leaves the knot first, followed by the neck. On rising
        # from the bow, let the chest lead the chin for another two beats.
        p.face[:2] += key(
            f,
            (483, 0, 0),
            (487, -4, -3),
            (493, 15, 14),
            (495, 14, 12),
            (502, 0, 0),
            (532, 0, 0),
            (541, 3, 12),
            (548, 0, 0),
        )
        # Offsets are screen-space steps. Only change them on the swing.
        for i, footfalls in enumerate(
            (
                ((474, 0), (486, 7), (520, 7), (531, 0)),
                ((435, 0), (451, 17), (486, 17), (497, -53), (537, -53), (549, 0)),
                ((438, 0), (451, 17), (486, 17), (497, 0)),
                (
                    (451, 0),
                    (463, 8),
                    (497, 8),
                    (503, -34),
                    (508, -68),
                    (514, -58),
                    (544, -58),
                    (558, 0),
                ),
            )
        ):
            p.feet[i][0][0] += key(f, *footfalls)[0] / p.scale
    return p


if __name__ == "__main__":
    seq = [pose(i) for i in range(N)]
    feet = np.array([[screen(pt, p.scale) for pt, h in p.feet] for p in seq])
    ground = np.array([[not h for pt, h in p.feet] for p in seq])
    locked = ground[1:] & ground[:-1]
    drift = np.linalg.norm(np.diff(feet, axis=0), axis=-1)[locked]
    print(ground.sum(), drift.max())
    assert drift.max() < 1e-8
    assert np.array_equal(np.flatnonzero(~ground.any(1)), np.arange(313, 332))
