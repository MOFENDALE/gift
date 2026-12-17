"""Outfit over the retargeted guide. No rotated torso or ankle sprites."""

import csv
import itertools
import sys
from math import radians, sin
from pathlib import Path

import numpy as np
from blocking import frames, sheet, sketch, sole
from hand import hand
from model import BLOOM, PAL, TOGGLE, head, stamp
from motion import FREE, LOOK, MOOD, PALMS, PLANT, REACH, SETTLE, pose, unit, xy
from PIL import Image, ImageDraw
from rig.draw import sleeve
from rig.motion import hold


def leg(im, p, side):
    d = ImageDraw.Draw(im)
    near = side == "R"
    hip, knee, ank = (p[side + k] for k in ["hip", "knee", "ank"])

    def edge(pt):
        a, b = pt
        org, end = (hip, knee) if a < 1 else (knee, ank)
        x, y = unit(end - org)
        return xy(org + (end - org) * (a - int(a)) + np.array([y, -x]) * b)

    def cut(c, *pts):
        d.polygon([edge(pair) for pair in pts], PAL[c])

    cut(
        "k",
        (0, -8),
        (0, 9),
        (0.73, 9),
        (0.95, 8),
        (1.09, 8),
        (1.44, 7),
        (1.92, 6),
        (1.96, -6),
        (1.41, -8),
        (1.19, -7),
        (0.86, -8),
    )
    cut(
        "A",
        (0, -7),
        (0, 8),
        (0.74, 8),
        (0.95, 7),
        (1.09, 7),
        (1.44, 6),
        (1.90, 5),
        (1.92, -5),
        (1.41, -7),
        (1.18, -6),
        (0.85, -7),
    )
    cut(
        "e",
        (0, -2),
        (0, 7),
        (0.87, 7),
        (0.97, 6),
        (1.09, 6),
        (1.74, 5),
        (1.77, -3),
        (1.34, -4),
        (1.10, -2),
        (0.9, -4),
    )
    if near:
        cut(
            "F",
            (0.22, -3),
            (0.61, 6),
            (0.98, 6),
            (1.03, 1),
            (1.15, 6),
            (1.64, 4),
            (1.68, 0),
            (1.28, -2),
            (0.98, -1),
            (0.9, -4),
        )
        cut("G", (0.57, 3), (0.68, 6), (0.95, 6), (0.87, 4))
        cut("G", (1.30, 4), (1.27, 5), (1.64, 4))
    mark = sole(p, side)

    def shoe(c, *pts):
        d.polygon([mark(*pt) for pt in pts], PAL[c])

    shoe(
        "k",
        (-6, -11),
        (5, -11),
        (6, -7),
        (11, -5),
        (12, -3),
        (10, 0),
        (-6, 0),
        (-7, -3),
    )
    shoe("q", (-5, -9), (4, -9), (6, -6), (10, -4), (10, -2), (-5, -2))
    shoe("m" if near else "r", (-3, -8), (4, -8), (9, -4), (1, -4), (-4, -5))
    d.line([mark(-5, -2), mark(9, -2)], PAL["f" if near else "g"])
    d.line([mark(-5, -10), mark(5, -10)], PAL["T"])
    d.line([mark(-5, -9), mark(4, -9)], PAL["J"])
    x, y = mark(3, -6)
    stamp(im, x - 2, y - 2, ".vc./cyfy/ryfy/.y")


def jacket(im, p, prev):
    d = ImageDraw.Draw(im)
    hx, hy = p["hip"]
    cx, cy = p["chest"]
    a = sin(radians(p["twist"]))
    b = sin(radians(p["belt"]))
    # Cross-sections of a lined jacket: stay close to the ribs and flare over the forward thigh.
    drift = (prev["hip"][0] - hx) * 0.38
    lift = max(p[s + "knee"][0] - p[s + "hip"][0] for s in "RL")
    n = round(hy - cy)
    hei = n + 8
    Y = np.arange(-10, hei + 4)
    t = np.clip(Y / n, 0, 1)
    center = (
        cx
        + (hx - cx) * (t * t * (3 - 2 * t))
        + np.interp(Y, [-10, 6, 18, 32, hei], [0, 0, 1.6, -0.5, drift])
    )
    rad = np.interp(
        Y, [-10, -7, -3, 3, 11, 22, 37, hei], [6, 12, 14, 16, 16, 15, 18, 23]
    ) + 5 * ((1 - t) * a * a + t * b * b)
    seam = np.clip(0.88 - 0.75 * ((1 - t) * a + t * b), 0.18, 0.94)

    def at(v, k, dx=0, dy=0):
        i = min(len(Y) - 1, max(0, round(v + 10)))
        return round(center[i] + rad[i] * k + dx), round(
            cy + v + dy - 3 * k * k - max(0, v - 32) / 20 * max(k, 0) * lift * 0.22
        )

    def band(c, a, b, left, right):
        pts = [at(v, left(v) if callable(left) else left) for v in range(a, b + 1)]
        pts += [
            at(v, right(v) if callable(right) else right) for v in range(b, a - 1, -1)
        ]
        d.polygon(pts, PAL[c])

    band("q", -8, hei, -1, 1)
    # The last row of a diagonal hem can end in a detached dark pixel.
    for k in (-1, 1):
        x, y = at(hei, k)
        d.rectangle((x - 1 if k > 0 else x, y - 2, x + 1 if k < 0 else x, y), PAL["q"])
    band("a", -7, hei - 1, -0.94, 0.94)
    band("r", -6, hei - 4, -0.72, 0.94)
    band("m", -6, hei - 7, -0.39, 0.89)

    def patch(c, *vs):
        d.polygon([at(*v) for v in vs], PAL[c])

    patch("c", (-3, 0.4), (3, 0.88), (17, 0.82), (22, 0.55), (14, 0.02), (3, 0.12))
    patch("c", (25, 0.5), (39, 0.78), (hei - 7, 0.68), (hei - 7, 0.04), (38, 0.19))
    patch("r", (18, -0.2), (24, 0.45), (27, 0.3))
    patch("a", (25, -0.7), (27, -0.24), (28, -0.6), (42, -0.83))
    patch("m", (32, -0.45), (hei - 8, -0.39), (hei - 7, -0.68))
    patch("r", (34, 0.52), (39, 0.61), (hei - 6, 0.33))
    for i, c in enumerate("gyfTJTyh"):
        d.line([at(hei - i - 1, k) for k in np.linspace(-0.98, 0.98, 52)], PAL[c])
    for dx, c in [(-1, "a"), (0, "y"), (1, "f")]:
        d.line([at(v, seam[v + 10], dx) for v in range(5, hei - 8)], PAL[c])
    for v in [12, 29]:
        x, y = at(v, seam[v + 10])
        stamp(im, x - 4, y - 2, TOGGLE if a > 0.32 else ".g../yhyf/fgfy/.g..")
    x, y = at(hei - 14, -0.36 + 0.4 * (1 - b))
    stamp(im, x - 3, y - 3, BLOOM)
    stamp(im, x + 2, y - 6, "..fy/.yhf/.g")
    stamp(im, x - 7, y, "..y/.yfy/nyh/..y")
    # Collar reveals its inner lining as the sternum rotates into view.
    x, y = at(5, seam[15])
    l = at(-6, -0.72)
    r = at(-6, 0.72)
    for offset, c in [
        (4, "q"),
        (3, "g"),
        (2, "f"),
        (1, "w"),
        (0, "L"),
        (-1, "L"),
        (-2, "w"),
    ]:
        d.line(
            [(l[0], l[1] + offset), (x, y + offset), (r[0], r[1] + offset)], PAL[c], 2
        )
    d.polygon([l, (x, y - 3), r], PAL["Z"])
    d.line([at(0, -0.88), at(2, -0.97), at(5, -0.95)], PAL["r"])


def arm(im, p, s):
    a, e, w = (xy(p[s + k]) for k in ("shoulder", "elbow", "wrist"))
    f = p["frame"]
    near = s == "R"
    dx = w[0] - e[0]
    kind = hold(PALMS, f) if s == "L" and f >= 103 else "far" if near else "rest"
    h = hand(kind)
    if f < 104 or f >= 168 or near:
        tilt = round(np.clip(dx * 2.25 + (18 if near else -10), -21, 46))
        h = h.rotate(
            {25: 24, 37: 36, 38: 39}.get(tilt, tilt), resample=0, center=(24, 24)
        )
    im.alpha_composite(h, (w[0] - 24, w[1] - 24))
    tip = xy(np.array(w) - unit(np.subtract(w, e)) * 1.6)
    im.alpha_composite(
        sleeve((a[0] - e[0], a[1] - e[1]), (tip[0] - e[0], tip[1] - e[1]), near),
        (e[0] - 32, e[1] - 32),
    )


def art(p, prev):
    f = p["frame"]
    im = Image.new("RGBA", (960, 540))
    for s in "LR":
        leg(im, p, s)
    arm(im, p, "L")
    jacket(im, p, prev)
    arm(im, p, "R")
    target = next(((k, name) for k, name in MOOD if f < k <= f + 5), None)
    x, y = xy(p["head"])
    blink = hold(
        [
            (0, 0),
            (31, 1),
            (32, 3),
            (34, 1),
            (35, 0),
        ],
        f,
    )
    swing = round(np.clip((p["head"][1] - prev["head"][1]) * 0.8, -3, 3))
    h = head(
        "A",
        p["yaw"],
        hold(MOOD, f),
        p["gaze"],
        p["up"],
        blink,
        swing,
        p["tilt"],
        to=target[1] if target else None,
        mix=1 - (target[0] - f) / 6 if target else 0,
    )
    im.alpha_composite(h, (x - 64, y - 66))
    return im


if __name__ == "__main__":
    for track in (SETTLE, REACH, FREE, LOOK, PALMS, MOOD, *PLANT.values()):
        assert all(a[0] < b[0] for a, b in itertools.pairwise(track))
    u = Path(sys.argv[1])
    data = [pose(f) for f in range(180)]
    rows = []
    for folder in ["volume", "volumeBase"]:
        (u / folder).mkdir(exist_ok=True)
    for f, p in enumerate(data):
        prev = data[max(0, f - 3)]
        row = [f, round(p["hip"][0]), 372]
        for s in "RL":
            o, t, v, y, h = p[s + "sole"]
            row.extend((round(o[0] - v), y, h))
        for k in ["hip", "chest", "head", "Relbow", "Rwrist", "Lelbow", "Lwrist"]:
            row.extend(xy(p[k]))
        rows.append(row)
        for folder, im in [("volume", art(p, prev)), ("volumeBase", sketch(p))]:
            if folder == "volume":
                m = im.getchannel("A")
                left, top, right, end = m.getbbox()
                assert end - 1 == max(row[4] - row[5], row[7] - row[8]), (f, end, row)
                part = m.crop((left, top, right, end))
                point = max(
                    range(part.width), key=lambda j: part.getpixel((j, part.height - 1))
                )
                ImageDraw.floodfill(part, (point, part.height - 1), 0)
                assert not part.getbbox(), (f, part.getbbox())
            im.save(u / folder / f"{f:03}.png", compress_level=1)
    for i, r in enumerate(rows):
        assert not (r[5] and r[8]), r
        for idx in (3, 6):
            if i and not (rows[i - 1][idx + 2] or r[idx + 2]):
                assert r[idx] == rows[i - 1][idx], r
    with Path(__file__).with_name("volume.csv").open("w", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(
            [
                "frame",
                "x",
                "y",
                "nearX",
                "nearY",
                "nearLift",
                "farX",
                "farY",
                "farLift",
                "hipX",
                "hipY",
                "chestX",
                "chestY",
                "headX",
                "headY",
                "nearElbowX",
                "nearElbowY",
                "nearWristX",
                "nearWristY",
                "farElbowX",
                "farElbowY",
                "farWristX",
                "farWristY",
            ]
        )
        writer.writerows(rows)
    for folder in ["volume", "volumeBase"]:
        sheet(u, folder, frames, 1)
