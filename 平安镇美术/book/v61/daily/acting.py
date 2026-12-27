"""V6.1 站姿往返。先排眼神，再按每条足弧换重；骨架、绣稿沿用 V5.8 / V6.0。"""

import sys
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(1, str(ROOT.parent / "v60/motion"))
from atelier60 import catalog  # isort: skip
from chart import key
from costume import wash_masks
from drive import ease
from hello import TAPS
from rest58 import back, resting
from thanks import GIFTS

TAKES = {"tap": TAPS, "gift": GIFTS}

# 根到梢的传递帧数、披下呼吸（格，纵移）、挑尾（发力格，宽度，后扫为正）。
# fmt: off
GESTURES = {
    ("red", "tap"): (4.5, ((11, -3), (26, 3), (43, -3), (53, 4), (70, -2)),
                     ((12, 5, -.58), (32, 6, .58), (46, 5, -.65), (61, 5, .46))),
    ("red", "gift"): (4.5, ((18, -3), (34, 4), (56, -4), (71, 1), (84, 5), (104, -2)),
                      ((22, 5, -.48), (46, 6, .54), (60, 5, -.59), (74, 5, .65), (88, 6, -.45))),
    ("black", "tap"): (5, ((15, -4), (29, 4), (37, -2), (45, 4), (58, -3), (68, 3)),
                       ((5, 5, -.46), (23, 5, .64), (38, 5, .53), (55, 5, -.42))),
    ("black", "gift"): (5, ((21, -3), (34, 4), (58, -2), (74, -4), (82, 4), (94, 3), (106, -2)),
                        ((23, 5, .65), (49, 6, -.28), (74, 5, .61), (86, 5, .45), (98, 5, -.38))),
    ("gold", "tap"): (6.5, ((16, -4), (32, 3), (48, -3), (66, 5), (89, -3)),
                      ((12, 8, -.54), (36, 9, .57), (60, 9, -.62), (82, 7, .5))),
    ("gold", "gift"): (6.5, ((19, -4), (39, 4), (63, -4), (86, 4), (93, 4), (106, -2)),
                       ((17, 9, -.43), (41, 8, .58), (67, 8, -.48), (93, 8, .51))),
    ("white", "tap"): (6, ((13, -3), (31, 4), (45, -3), (57, 5), (69, -4), (80, 4), (96, -2)),
                       ((10, 7, -.46), (34, 8, .53), (58, 5, -.28), (79, 8, .55), (93, 6, -.4))),
    ("white", "gift"): (6, ((16, -3), (30, 3), (41, -4), (47, 2), (54, -3), (65, 4),
                            (81, -3), (95, 5), (108, -2)),
                        ((21, 6, .43), (38, 6, -.48), (51, 6, -.39), (73, 9, .62), (94, 7, -.51))),
    ("jade", "tap"): (4, ((9, -4), (26, 4), (36, -4), (51, 5), (66, -3), (82, 2)),
                      ((10, 5, -.56), (24, 6, -.2), (38, 7, 1.05), (50, 6, -.5), (68, 5, -.45))),
    ("jade", "gift"): (4, ((12, -3), (29, 4), (44, -3), (61, 4), (73, -4), (86, 4), (102, -2)),
                       ((22, 6, -.5), (39, 6, .48), (58, 6, -.51), (70, 5, .61), (83, 6, -.6), (98, 5, .46))),
    ("pink", "tap"): (3.5, ((17, -3), (34, 3), (46, -3), (58, 4), (72, -4), (81, 4), (94, -2)),
                      ((14, 5, -.51), (24, 5, .42), (38, 6, .54), (55, 5, -.62), (69, 5, .52), (83, 6, -.57))),
    ("pink", "gift"): (3.5, ((16, -3), (32, 3), (46, -4), (57, 3), (67, -3), (76, 4), (94, -3), (105, 2)),
                       ((19, 5, .5), (34, 5, -.44), (51, 5, -.54), (64, 5, .58), (79, 6, -.51), (93, 6, .57))),
}
# fmt: on


@lru_cache(None)
def follow(lion, name):
    delay, breath, flicks = GESTURES[lion, name]
    take = TAKES[name][lion]
    end = take["n"] - 1
    f = np.arange(end + 1)

    def body(t):
        return key(t, (0, *back["stand"]), *take["body"], (end, *back["stand"]))

    # The hem catches the shoulder first. Keep the load read by the paws intact.
    _, hy, _, cy, load = (body(f - 4) - body(f)).T
    drag = 0.32 * cy + 0.18 * hy + 5 * load
    hem = 12 * np.tanh(drag / 12) + key(f, (0, 0), *breath, (end, 0))[:, 0]

    t = f[:, None] - delay * np.array([0, 0.2, 0.48, 0.74, 1])
    swing = key(t, (0, 0), *take["tail"], (end, 0))[:, :, 0]
    # Relative to the hips the plume trails a stride and rises on landing.
    step = body(t) - body(t - 4)
    inertia = np.tanh((0.45 * step[:, :, 0] - step[:, :, 1]) / 18)
    flick = np.zeros_like(t)
    for beat, width, amount in flicks:
        u = (t - beat) / width
        flick += amount * (np.exp(-u * u) - 0.42 * np.exp(-((u - 1.25) ** 2)))
    fan = (
        swing
        + inertia * [0.22, 0.35, 0.32, 0.21, 0.12]
        + flick * [0.06, 0.16, 0.36, 0.82, 1.32]
    )
    # Depth leads the bend, so a lash describes a loop instead of retracing a line.
    wag = 0.17 * swing[:, 0] - 0.62 * inertia[:, 0] - 0.86 * flick[:, 1]
    # Do not transmit every sharp turn of the shake through the heavy black tail.
    blur = 2.45 if lion == "black" else 1.85
    motion = gaussian_filter1d(np.c_[hem, wag, fan], blur, axis=0, mode="nearest")
    return PchipInterpolator(f, motion)


def pose(lion, name, f):
    take = TAKES[name][lion]
    end = take["n"] - 1
    if not 0 <= f <= end:
        raise IndexError((lion, name, f))
    p = resting("stand")
    if f == 0 or f == end:
        p.flow_gain = 0.0
        return p

    def at(channel, base):
        return key(f, (0, *base), *take[channel], (end, *base))

    # Head centre and roll in 1280 units/degrees. The eye line needn't follow
    # the neck during a glance or on landing.
    x, y, r, jaw = at("face", (698, 301, 0, 0.91))
    gx, gy, p.lid, p.ear = at("look", (0, 0, 0, 0))
    p.face[:] = (x, y, 1, r, gx, gy, jaw)
    for a, b, mood in take.get("mood", ()):
        if a <= f <= b:
            p.mood = mood
    hx, hy, cx, cy, p.load = at("body", back["stand"])
    p.hip[:] = hx, hy
    p.root[:] = hx - 25, hy - 12
    p.chest[:] = cx, cy
    p.flow_gain = ease(min(f, end - f) / 11)
    response = p.flow_gain * follow(lion, name)(f)
    p.hem += response[0]
    p.wag = response[1]
    p.fan = response[2:]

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
