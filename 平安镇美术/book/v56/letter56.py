"""Drop the loop around a grounded edge instead of sliding a folded envelope."""

import numpy as np

from score import key  # isort: skip
from v55.envelope import (
    cord,
    leaf,
    patch,
    pin,
    silk,
)
from v55.envelope import placement as carried

__all__ = ["cord", "draw", "pin", "placement"]


def placement(f):
    if f <= 478:
        return carried(f)
    pt, tilt, size, fold = carried(478)
    # The left corner touches first. The lower edge stays on the same paving.
    tilt, fold = key(
        f,
        (478, tilt, fold),
        (482, 0, 0.78),
        (489, 0, 0.34),
        (494, 0, 0.424),
        (501, 0, 0.4),
    )
    offset = 179 * size * fold
    base_x = pt[0] + 179 * size * 0.88 * np.sin(np.deg2rad(3))
    x = base_x + offset * np.sin(np.deg2rad(tilt))
    y = 650 + 106 * size * np.sin(np.deg2rad(tilt)) - offset * np.cos(np.deg2rad(tilt))
    return np.array([x, y]), tilt, size, fold


def draw(img, p):
    f = p.t
    if f < 160:
        return
    pt, tilt, size, fold = placement(f)
    if f > 460:
        from paint import shadow

        shadow(img, pt[0] + 8, 650, 132, 19, min(0.35, 0.016 * (f - 460)))
    if f > 552:
        k = key(f, (552, 0), (557, 0.05), (574, 1.05), (584, 0.96), (594, 1))[0]
        patch(
            img, leaf(), np.array([pt[0], pt[1] + 56]), -2, 1.02, k * 1.12, (120, 190)
        )
    patch(img, silk(), pt, tilt, size, fold * size, (120, 16))
