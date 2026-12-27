"""Integrate the fine petals before projecting a little enamel pin into screen space."""

from functools import lru_cache
from types import FunctionType

import costume
import cv2 as cv


@lru_cache(maxsize=96)
def plate(kind, size):
    return cv.resize(
        costume.plate("pink", kind), (size, size), interpolation=cv.INTER_AREA
    )


def pin(rgb, tex, x, y, w, h, rot, opacity=1.0, curve=0.0, head=None):
    if abs(w) >= 1 and abs(h) >= 1:
        for kind in ("crown", "bloom", "brow", "sprig"):
            if tex is costume.plate("pink", kind):
                # Premultiplied RGBA. Sample continuous sizes, preserving fine
                # outlines as the far-side blossom turns away behind the ear.
                base = max(12, min(196.0, max(abs(w), abs(h)) * 1.19))
                low = int(base // 8) * 8
                a = plate(kind, low)
                b = plate(kind, low + 8)
                scale = min(256, tex.shape[0])
                t = (base - low) / 8
                tex = cv.addWeighted(
                    cv.resize(a, (scale, scale)),
                    1 - t,
                    cv.resize(b, (scale, scale)),
                    t,
                    0,
                )
                break
    costume.stamp(rgb, tex, x, y, w, h, rot, opacity, curve, head)


paint = FunctionType(costume.paint.__code__, dict(costume.paint.__globals__, stamp=pin))
