"""V6.1 站姿往返。先排眼神，再按每条足弧换重；骨架、绣稿沿用 V5.8 / V6.0。"""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(1, str(ROOT.parent / "v60/motion"))
from atelier60 import catalog  # isort: skip
from chart import key
from costume import wash_masks
from drive import ease
from rest58 import resting

from hello import TAPS
from thanks import GIFTS

TAKES = {"tap": TAPS, "gift": GIFTS}


def pose(lion, name, f):
    take = TAKES[name][lion]
    end = take["n"] - 1
    if not 0 <= f <= end:
        raise IndexError((lion, name, f))
    p = resting("stand")
    if f == 0 or f == end:
        return p

    def at(channel, base, when=f):
        return key(when, (0, *base), *take[channel], (end, *base))

    # Head centre and roll in 1280 units/degrees. The eye line needn't follow
    # the neck during a glance or on landing.
    x, y, r, jaw = at("face", (698, 301, 0, 0.91))
    gx, gy, p.lid, p.ear = at("look", (0, 0, 0, 0))
    p.face[:] = (x, y, 1, r, gx, gy, jaw)
    for a, b, mood in take.get("mood", ()):
        if a <= f <= b:
            p.mood = mood
    back = (403, 433, 651, 445, 0.08)
    hx, hy, cx, cy, p.load = at("body", back)
    p.hip[:] = hx, hy
    p.root[:] = hx - 25, hy - 12
    p.chest[:] = cx, cy
    # Hems and plume tips settle after the shoulder and pelvis.
    fade = min(1, (end - f) / 8)
    p.hem += np.clip((at("body", back, f - 4 * fade)[3] - cy) * 0.45, -13, 13)
    for i, d in enumerate((0, 1, 2, 3, 5)):
        p.fan[i] = at("tail", (0,), f - d * fade)[0]
    p.wag = p.fan[0]

    # Endpoints are load-bearing; horizontal travel belongs to swing only.
    for i, a, b, x, h, reach in take.get("steps", ()):
        if f <= a:
            continue
        pt = p.feet[i][0]
        if f >= b:
            pt[0] = x
            continue
        u = (f - a) / (b - a)
        lift = (4 * u * (1 - u)) ** 1.6
        pt[0] += (x - pt[0]) * ease(u) + reach * lift
        pt[1] -= h * lift
        p.feet[i] = (pt, lift)
        p.phase[i] = u

    # The wrist in front of the beard uses the actual two-part sleeve and
    # the same split matte for embroidery and the ear pendant.
    brush = take.get("brush")
    if brush and brush[0][0] < f < brush[-1][0]:
        x, y, r, ex, ey, p.wipe, p.curl = key(f, *brush)
        p.arc = np.deg2rad(r)
        p.elbow = np.array([ex, ey])
        p.feet[3] = (np.array([x + 10 * (1 - p.wipe), y]), p.wipe)
    window = take.get("uncover")
    if window and window[0] <= f < window[1]:
        p.uncover = f - window[0]
    return p


def track(p):
    row = catalog.track("wash" if p.wipe else "tap", p)
    if p.wipe:
        # The returning cuff passes in front of the short clasp on the mantle.
        stud = row[4][2]
        distance = np.linalg.norm(p.feet[3][0] - stud[:2])
        stud[4] = round(float(ease((distance - 77) / 42)), 2)
    if hasattr(p, "uncover"):
        # The knot clears the paw before the fringe does. Project the long
        # ornament onto the actual cuff mask at 960, keeping only its free span.
        band = row[4][0]
        x, y, angle, scale, vis = band
        _, cuff = wash_masks(p)
        gap = cv.distanceTransform(np.uint8(cuff < 96), cv.DIST_L2, 3)
        h = np.linspace(0, 165 * scale, 19)
        cols = np.rint(0.75 * (x - h * np.sin(np.deg2rad(angle) * 0.6))).astype(int)
        rows = np.rint(0.75 * (y + h)).astype(int)
        room = np.minimum.accumulate(np.clip((gap[rows, cols] - 3) / 26, 0, 1)).mean()
        band[3] = round(float(scale * np.clip(room + 0.04, 0.38, 1)), 3)
        band[4] = min(vis, round(float(ease(p.uncover / 6)), 2))
    return row
