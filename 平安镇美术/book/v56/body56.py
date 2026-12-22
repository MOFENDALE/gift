"""Paws for the 1280-unit lion. Paths are redrawn in the rolling wrist frame."""

import re
from functools import lru_cache

import numpy as np

from score import STEPS, produce  # isort: skip
from body55 import trunk

__all__ = ["legs", "trunk"]

body53 = produce.body53
paint = produce.movie.paint


# Contact begins on the heel. Roll over the inner toe immediately before release.
def pressure(t, i):
    for a, b, *_ in STEPS[i][1:]:
        if t < a - 4:
            break
        if t <= a + 3:
            return max(0, 1 - abs((t - a) / (3 if t > a else 4))) ** 1.45, 0.0
        if t <= b + 4:
            return 0.0, max(0, 1 - (t - b) / 4) if t >= b else 0.0
    return 0.0, 0.0


def action(p, i):
    t = getattr(p, "t", 0)
    front = i % 2 == 1
    _, lift = p.feet[i]
    phase = p.phase[i]
    side = min(1.0, 0.55 * p.turn)
    push, land = pressure(t, i)
    wave = np.sin(phase * np.pi)
    fold = lift * (1 - min(1.0, max(0.0, (phase - 0.23) / 0.44)))
    reach = lift - fold
    flip = lift * 0.72 * (1 - side) ** 1.6 * np.exp(-(((phase - 0.7) / 0.24) ** 2))
    roll = (
        lift
        * ((phase - 0.46) * 1.95 + (0.14 if front else -0.21))
        * (0.5 + 0.5 * min(1, p.turn))
    )
    if i == 3 and 224 <= t <= 261:
        roll = lift * np.interp(
            phase,
            [0, 0.16, 0.30, 0.53, 0.62, 0.83, 1],
            [-0.18, -0.27, 0.28, 1.08, 1.04, 0.21, 0],
        )
        flip = np.interp(
            phase,
            [0, 0.29, 0.39, 0.52, 0.58, 0.71, 0.80, 1],
            [0, 0, 0.47, 1, 0.95, 0.38, 0, 0],
        )
        fold = lift * np.interp(
            phase, [0, 0.23, 0.46, 0.61, 0.8, 1], [0, 1, 0, 0, 0.76, 0]
        )
        reach = lift - fold
    elif 304 <= t < 342:
        roll = lift * np.interp(
            phase,
            [0, 0.25, 0.48, 0.65, 0.82, 1],
            [-0.52, -0.46, 0.08, 0.43, 0.25, 0]
            if front
            else [-0.49, -0.79, -0.64, -0.28, 0.12, 0],
        )
        flip = lift * np.interp(
            phase,
            [0, 0.19, 0.47, 0.64, 0.88, 1],
            [0, 0.04, 0.27, 0.62, 0.06, 0] if front else [0, 0.57, 0.24, 0, 0, 0],
        )
        fold = lift * np.interp(
            phase, [0, 0.18, 0.38, 0.53, 0.85, 1], [0, 0.12, 0.93, 0.83, 0, 0]
        )
        reach = lift - fold
    # Rear edge peels up in support. During swing the toe path takes over.
    roll += 0.065 * land - (0.3 if not front and 306 <= t <= 315 else 0.125) * push
    press = (1 - lift) * min(1.0, p.load + 0.57 * 4 * land * (1 - land))
    peel = max(push, fold)
    lag = wave * np.cos(phase * np.pi) * 2
    return front, side, press, peel, reach, flip, lag, roll


def toe(draw, x, y, r, h, lean, squash, pad, inner, curl):
    # Each digit has its own undercut and slope. The outside toe folds first.
    def path(s):
        return curve(s, x, y, r, h, lean)

    rounding = 0.035 + 0.08 * curl - 0.09 * squash
    draw(
        path(
            f"M-.99 -.45 C-1.03 -.81 -.64 -1.07 -.03 -1 C.64 -.99 .97 -.72 .99 -.46 C1.04 {-0.18 - rounding:.3f} .71 -.01 .15 -.01 C-.6 -.01 -.97 {-0.08 - rounding:.3f} -.99 -.45Z"
        ),
        (
            x - 0.27 * r + lean * 0.61,
            y - 0.63 * h,
            r * 1.38,
            h * 0.66,
            "ff6b35" if inner else "f55328",
            "a31a18" if inner else "901419",
        ),
        1,
        3.6,
        ink="701116",
    )
    draw(
        path(
            "M-.88 -.37 C-.6 -.11 .57 -.08 .88 -.36 Q.68 -.07 .21 -.06 Q-.69 -.02 -.88 -.37"
        ),
        "751419",
        0.78,
    )
    draw(
        path(
            "M-.81 -.52 Q-.64 -.9 .24 -.89 Q-.26 -.85 -.43 -.63 L-.44 -.72 Q-.66 -.63 -.81 -.52"
        ),
        "ffb057",
        0.83,
    )
    if pad > 0.09:
        # Reveal the little pad under the toe, then turn its whole face out.
        hh = h * 0.56 * pad
        top = y - 0.1 * h
        draw(
            curve(
                "M-.57 -.55 C-.42 -1.28 .55 -1.08 .64 -.59 Q.85 .02 .06 .0 Q-.78 .04 -.57 -.55Z",
                x + lean * 0.22,
                top,
                r * (0.34 + 0.66 * pad**0.6),
                hh,
                lean * 0.32,
            ),
            (x + lean * 0.28, top - 0.68 * hh, r * 0.73, hh * 0.66, "ffb18b", "d94a45"),
            1,
            min(3.1, hh * 0.29),
            ink="8a2124",
        )
        if pad > 0.32:
            draw(
                curve(
                    "M-.41 -.47 Q-.37 -.92 .18 -.83 Q-.14 -.77 -.41 -.47",
                    x + lean * 0.22,
                    top,
                    r,
                    hh,
                    lean * 0.32,
                ),
                "ffdec1",
            )


@lru_cache(64)
def commands(s):
    return re.findall("[MLQCZ]|-?(?:[0-9]+[.]?[0-9]*|[.][0-9]+)", s)


def curve(s, x, y, w, h, lean=0):
    it = iter(commands(s))
    out = []
    for a in it:
        if a in "MLQCZ":
            out.append(a)
        else:
            b = float(next(it))
            out.append(f"{x + float(a) * w - b * lean:.2f} {y + b * h:.2f} ")
    return "".join(out)


def cuff(draw, front, side, press, fold, flip, lag):
    # The tuft over the instep follows the toe late. The outer lock fans backward.
    dx = 110 - 10 * side - 4 * flip
    dy = 68 - 11 * flip + 4 * press - 3 * fold
    fall = 4 * lag - 5 * press + 3 * side

    def stroke(s, col, a=1, edge=0):
        it = iter(commands(s))
        pts = []
        for v in it:
            if v in "MLQCZ":
                pts.append(v)
            else:
                x = float(v)
                y = float(next(it))
                tail = max(0, -x / 80)
                pts.append(
                    f"{dx + x * (1 + 0.04 * press - 0.07 * fold) - tail * lag * 7:.2f} {dy + y + fall * x / 80 - tail * lag * 7:.2f} "
                )
        draw("".join(pts), col, a, edge)

    stroke(
        "M-67 1 Q-63 39 -16 38 L-20 43 Q12 40 34 23 Q60 31 73 17 L60 5Z", "751515", 0.72
    )
    outer = (
        "M-68 -32 C-51 -7 -10 -10 9 -18 Q46 -44 71 -20 L66 -21 Q90 4 65 21 L68 14 Q58 24 35 17 L42 21 Q17 17 -1 31 L4 24 Q-19 42 -53 31 L-40 29 Q-84 26 -78 -5 L-72 3 Q-79 -17 -68 -32Z"
        if front
        else "M-65 -29 Q-24 -5 4 -11 L-2 -14 Q38 -11 55 -30 Q68 -25 70 -10 L75 -14 Q81 11 57 20 L64 21 Q34 32 12 22 L23 30 Q-24 28 -44 17 L-36 24 Q-66 22 -75 5 L-74 13 Q-86 -10 -65 -29Z"
    )
    stroke(outer, (dx - 17, dy - 3, 89, 40, "fff9e6", "cc8063"), 1, 4.4)
    if front:
        stroke(
            "M-64 -20 Q-29 5 11 -12 Q1 -4 -1 12 L3 5 Q-4 29 -42 25 L-30 22 Q-59 26 -72 7 L-57 14 Q-66 5 -64 -20 M13 -1 Q31 -34 56 -22 Q71 -18 72 1 L61 -8 Q67 0 54 10 Q40 -10 13 -1",
            "fff2dc",
        )
        stroke(
            "M-58 -12 Q-36 5 3 -6 Q-7 -1 -13 12 L-10 4 Q-24 23 -48 18 L-37 14 Q-51 9 -58 -12 M23 -12 Q47 -34 60 -6 L50 -14 L52 -5 Q38 -19 23 -12",
            "fffdf0",
        )
        stroke(
            "M4 21 Q19 1 33 8 L24 9 L30 12 Q18 12 4 21 M-73 6 Q-59 23 -42 26 Q-68 24 -73 6",
            "db9678",
        )
    else:
        stroke(
            "M-65 -20 Q-24 2 27 -10 Q9 3 43 20 Q0 18 -14 6 L-6 16 Q-38 14 -47 -3 L-43 13 Q-68 4 -65 -20 M32 -12 Q47 -13 55 -22 Q70 -8 57 9 Q50 -7 32 -12",
            "fff0d7",
        )
        stroke(
            "M-58 -12 Q-30 3 8 -4 Q-6 4 10 11 Q-9 9 -32 1 L-26 6 Q-50 3 -58 -12 M43 -12 L55 -18 L60 -8Z",
            "fffdf0",
        )


@lru_cache(36)
def paw(front, side, press, fold, reach, flip, lag):
    d = body53.canvas(224, 200)
    draw = d.paint
    # Separate the three knuckles in front view; stack them against the toe
    # ridge in profile. Shorter rear toes expose more of the metatarsus.
    q = side * (1 - flip)
    heel = 146 - 30 * fold - 17 * q + 3 * press - 12 * flip
    left = 50 + 10 * q + 13 * fold - 6 * press + 6 * (not front)
    tip = 164 + 16 * q - 15 * fold + 4 * press
    base = 143 - 13 * fold + 9 * flip
    draw(
        f"M{left + 5} 62 Q103 31 150 67 Q{tip} 94 {tip} 115 Q{tip} {base} 120 {base} C{left} {heel + 4} {left - 16} {heel - 6} {left + 5} 62Z",
        (86, 100, 86, 54, "f45229", "8b1316"),
        1,
        4.5,
    )
    draw(
        f"M{left + 1} {heel - 31} Q{left + 8} {heel - 11} 92 {heel - 8} L121 {base - 3} Q{left - 2} {heel} {left + 1} {heel - 31}",
        "791217",
        0.84,
    )
    pad = min(1, flip * 1.32)
    # Outer, inner, central. Stagger flexion from the flank towards the tip.
    prof = q * (0.55 + 0.45 * min(1, fold + reach))
    rows = (
        (
            64 + 34 * q + 10 * fold - 6 * press,
            148 - 12 * q - 17 * fold + 14 * flip + 5 * q * press,
            27 + 10 * q,
            54 - 10 * fold,
            -4 - 20 * q,
            0.17,
        ),
        (
            158 + 11 * q - 19 * fold + 5 * press,
            148 - 5 * q - 12 * fold + 13 * flip,
            26 - 4 * q,
            53 - 10 * fold,
            -4 - 14 * q,
            0.34,
        ),
        (
            110 + 22 * q - 5 * fold,
            151 - 3 * fold + 21 * flip - 2 * press,
            30 + 7 * prof,
            62 - 7 * fold,
            1 - 27 * prof,
            0.21,
        ),
    )
    for i, (x, y, r, h, l, start) in enumerate(rows):
        v = np.clip((flip - start) / (1 - start), 0, 1)
        toe(
            draw,
            x,
            y,
            r + 3 * press - 2 * fold - 2 * (not front),
            h - 6 * press - 7 * flip,
            l - (3 if i == 1 else 6) * (fold + reach),
            press,
            v,
            i == 2,
            min(1, fold + reach),
        )
    if pad > 0.07:
        # Lower pad shows as a thin lip before the paw faces out.
        ph = pad * 42
        px = 110 + side * 10 * (1 - pad)
        py = 97 + 27 * pad
        pw = 8 + 32 * pad**0.65
        draw(
            curve(
                "M-.97 -.4 C-1.1 -.85 -.57 -.72 -.29 -.96 Q.06 -1.18 .44 -.94 Q1.15 -.74 .92 -.19 Q.73 .11 .31 -.05 Q-.04 -.17 -.32 -.03 Q-.93 .1 -.97 -.4Z",
                px,
                py,
                pw,
                ph,
            ),
            (px - 6, py - ph * 0.61, 44, ph * 0.71, "ffb38c", "cf4743"),
            1,
            min(3.8, ph * 0.3),
            ink="822020",
        )
        draw(
            curve(
                "M-.74 -.41 Q-.68 -.65 -.38 -.76 L-.02 -.92 Q-.59 -.57 -.74 -.41",
                px,
                py,
                pw,
                ph,
            ),
            "ffdbac",
        )
    cuff(draw, front, q, press, fold, flip, lag)
    tex = np.asarray(d.image.convert("RGBa"))
    m = tex[:, :, 3] >= 128
    col = np.flatnonzero(m.any(axis=0))
    row = m.shape[0] - 1 - m[::-1, col].argmax(axis=0)
    return tex, col / 2 - 112, row / 2 - 152


def legs(img, p, i):
    front, angle, press, fold, extend, flip, lag, theta = action(p, i)
    foot, lift = p.feet[i]
    side = min(p.turn, 1)
    near = i >= 2
    phase = p.phase[i]
    size = (0.84, 0.89, 0.94, 1.0)[i]
    depth = (1 - side) * (0.04 if front else -0.04)
    size += depth
    shade = np.ones(3) if near else np.array((0.83, 0.74, 0.74))
    if i != 3:
        # The approaching forepaw casts a soft occlusion on crossed feet.
        offset = p.feet[3][0] - np.asarray(foot)
        overlap = np.exp(-((offset[0] / 117) ** 2 + (offset[1] / 119) ** 2))
        shade -= overlap * np.array((0.20, 0.24, 0.20))
    reach = lift * np.sin(phase * np.pi)
    c, s = np.cos(theta), np.sin(theta)
    weight = (1 - lift) * p.load
    w = size * (1 + 0.048 * press - 0.05 * lift)
    h = size * (1 - 0.11 * press - 0.047 * flip)
    tex, tx, ty = paw(front, angle, press, fold, extend, flip, lag)
    floor = (ty * h * c - tx * w * s).max()
    # Keep the bearing digit on the registered horizontal footprint.
    shift = (22 * angle - 2 - 5 * fold) * w * (1 - lift) ** 2
    origin = foot - np.array((shift, floor - 0.55))
    wrist = (
        origin
        - np.array((s, c)) * h * (79 + 10 * flip)
        - np.array((c, -s)) * w * angle * 10 * (1 - flip)
    )
    # The shoulder blade travels on the rib cage; the two sides open to camera.
    root = np.array(p.chest if front else p.hip, float)
    root[0] += side * (41, 21, 0, -35)[i] + (1 - side) * (71, 75, -19, -65)[i]
    root[0] += (foot[0] - root[0]) * (0.17 if front else 0.1)
    root[1] -= 12 + 10 * weight + 15 * reach
    # Keep the joint hidden in the chest even when the paw rises above it.
    # Fold the upper limb into the rib cage instead of crushing the gold bands.
    clearance = (76, 90, 92, 107)[i]
    root[1] -= np.logaddexp(0, (clearance - wrist[1] + root[1]) / 11) * 11
    axis = wrist - root
    length = max(1.0, np.linalg.norm(axis))
    dx, dy = axis / length
    bend = np.clip((188 - length) / 120, 0, 1)
    flex = (bend + 0.4 * lift) * (0.52 + 0.48 * side)

    def arm(a, b):
        along = (a - root[0]) * dx + (b - root[1]) * dy
        t = along / length
        k = np.clip(t, 0, 1)
        cross = (a - root[0]) * dy - (b - root[1]) * dx
        arch = np.sin(k * np.pi)
        if front:
            bow = -(10 + 14 * flex) * arch**2
        else:
            bow = (8 + 9 * flex) * arch**2 + (13 + 4 * flex) * arch * np.sin(
                2 * np.pi * k
            )
        width = size * (1.04 + 0.045 * bend - 0.19 * k)
        return 100 + (cross - bow) / width, 48 + 170 * t

    lo = np.minimum(root, wrist) - 146
    hi = np.maximum(root, wrist) + 146
    paint.splat(img, body53.sleeve(front), (*lo, *hi), arm, shade)

    def pad(a, b):
        x, y = a - origin[0], b - origin[1]
        v = (x * s + y * c) / h
        u = (x * c - y * s) / w
        return 112 + u, 152 + v

    paint.splat(img, tex, (*origin - 167, *origin + 167), pad, shade)
