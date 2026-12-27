"""Project left-facing facial inlays from their own pivots. Keep the V58 actor and alpha intact."""

import math
import sys
from pathlib import Path
from types import FunctionType

import cv2 as cv

BASE = Path(__file__).resolve().parents[1]
if str(BASE.parent / "v60/motion") not in sys.path:
    sys.path.insert(1, str(BASE.parent / "v60/motion"))
from atelier60 import LIB, V58, bake, read  # isort:skip
from costume import paint, plate, smooth, stamp  # isort:skip

__all__ = ["BASE", "LIB", "bake", "correct", "original", "repaint"]


def correct(p):
    yaw = p.face[2]
    return getattr(p, "sign", 1) * (-1 if yaw < 0 else 1) < 0 and abs(yaw) < 1.5


def repaint(pixels, p, lion, key):
    if lion == "red":
        return pixels
    yaw, roll = p.face[2:4]
    sign = getattr(p, "sign", 1)
    if not correct(p):
        return paint(pixels, p, lion, key)

    # Keep the near and far brows on the same sockets through full face.
    # V60's neutral near/far pivots are (-70,-68) / (76,-67).
    angle = roll * sign
    scale = getattr(p, "scale", 1.0)
    c = math.cos(math.radians(angle)) * scale
    s = math.sin(math.radians(angle)) * scale
    front = 1 - smooth(abs(yaw), 0.0, 0.88)
    # The pink mirror has its own highlight. The petals keep their physical sides.
    parts = {id(plate(lion, "mirror")): "mirror"}
    if lion != "pink":
        parts[id(plate(lion, "brow"))] = "brow"
        parts[id(plate(lion, "lock"))] = "lock"
    if lion == "black":
        parts[id(plate(lion, "moustache"))] = "moustache"

    def place(rgb, tex, x, y, w, h, rot, opacity=1.0, curve=0.0, head=None):
        part = parts.get(id(tex))
        if part == "brow":
            side = 1 if w < 0 else -1
            x += (6 * c - side * s) * front
            y += (6 * s + side * c) * front
            w += (4 if lion == "black" else -2) * scale * front
            h -= side * 3 * scale * front
        elif part == "moustache":
            # Both tips are swept up, but the front drawing uses -6° and -3°.
            rot -= 9 * front
        elif part == "mirror" or (part == "lock" and h < 45 * scale):
            # Rotate the tiny crest before the mirror catches the light.
            # Mix these inlays only; leave the source eyes, lips and silhouette intact.
            horn = part == "lock"
            t = smooth(abs(yaw), 0.18, 1.07) if horn else smooth(abs(yaw), 0.55, 1.5)
            if t < 1:
                r = int(abs(w) + abs(h) + 3)
                roi = rgb[
                    max(0, int(y) - r) : int(y) + r, max(0, int(x) - r) : int(x) + r
                ]
                if not roi.size:
                    return
                if t:
                    bg = roi.copy()
                stamp(
                    rgb,
                    tex,
                    x,
                    y,
                    abs(w),
                    h,
                    rot + (26 * (1 - t) if horn else 0),
                    opacity,
                )
                if t:
                    light = roi.copy()
                    roi[:] = bg
                    stamp(
                        rgb,
                        tex,
                        x,
                        y,
                        w,
                        h,
                        rot + (26 * (1 - t) if horn else 0),
                        opacity,
                    )
                    cv.addWeighted(light, 1 - t, roi, t, 0, dst=roi)
                return
        stamp(rgb, tex, x, y, w, h, rot, opacity, curve, head)

    # Local injection follows V58/stage.py; never patch a shared module.
    brush = FunctionType(paint.__code__, dict(paint.__globals__, stamp=place))
    return brush(pixels, p, lion, key)


def original(key):
    return read(V58 / LIB[key]["src"], True)
