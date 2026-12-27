"""Transfer between diagonal supports in 30 Hz score time, including half beats."""

import numpy as np


def transfer(a, f, solesPair):
    """Rear/front bias for the body only. Leave sole, wrist and pressure intact."""
    # The paw's lift saturates well before mid-stride. Use its continuous
    # phase for the shoulder and hip, with zero speed at departure and arrival.
    lift, phase = solesPair[:, 2], solesPair[:, 3]
    arc = 4 * phase * (1 - phase)
    # A probing paw may touch down part way through its arc. Fade its
    # contribution there without clipping the crest of a normal step or leap.
    free = np.minimum(1, lift / np.maximum(arc, 1e-9))
    bias = arc**2 * free**2 * (3 - 2 * free)
    # The first signed pose can already be mid-stride as the drum recedes.
    t = min(1, max(0, (f - a["pivot"]) / 6))
    return (bias[:2] - bias[2:]) * (t * t * (3 - 2 * t))
