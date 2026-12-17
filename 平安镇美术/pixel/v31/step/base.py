"""先看未着装的色块。只用同一组姿势点，不调用旧的步态或手臂求解。"""

import csv
import sys
from math import cos, dist, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw

from .keys import pose

HERE = Path(__file__).parent


def pt(a, b, t):
    return tuple(round(i + (j - i) * t) for i, j in zip(a, b))


def off(a, x=0, y=0):
    return a[0] + round(x), a[1] + round(y)


def ellipse(d, c, w, h, col):
    d.ellipse((*off(c, -w, -h), *off(c, w, h)), col)


def ribbon(d, a, b, marks, col):
    length = max(1, dist(a, b))
    u = (b[1] - a[1]) / length
    v = (a[0] - b[0]) / length

    def edge(t, w):
        return off(pt(a, b, t), w * u, w * v)

    d.polygon(
        [edge(t, l) for t, l, r in marks] + [edge(t, r) for t, l, r in reversed(marks)],
        col,
    )


def mass(d, a, b, w, v, col):
    ribbon(d, a, b, [(0, -w, w), (1, -v, v)], col)
    ellipse(d, a, w, w, col)
    ellipse(d, b, v, v, col)


def roll(z, front):
    a = radians(z.angle)
    c = cos(a)
    s = sin(a)
    toe = 12 - front

    def local(x, y):
        return round(x * c - y * s), round(x * s + y * c)

    bottom = max(local(x, 0)[1] for x in (-5, toe - 1))

    def xy(x, y):
        i, j = local(x, y)
        return z.x + i, z.y - z.lift + j - bottom

    return xy, toe


def draft(p):
    im = Image.new("RGBA", (960, 540))
    d = ImageDraw.Draw(im)
    dark = "#9c605d"
    light = "#ffa17a"
    ink = "#4c374e"
    blue = "#708fae"
    sky = "#8fc5ce"
    for side, col in [("far", blue), ("near", sky)]:
        l = p[side]
        xy, toe = roll(l["shoe"], p["open"] // 4 if side == "near" else 0)
        mass(d, l["hip"], l["knee"], 9, 6, col)
        mass(d, l["knee"], xy(0, -8), 6, 4, col)
        d.polygon(
            [
                xy(i, j)
                for i, j in [
                    (-6, -9),
                    (4, -10),
                    (6, -7),
                    (toe, -5),
                    (toe, -2),
                    (toe - 1, 0),
                    (-5, 0),
                    (-6, -2),
                ]
            ],
            col,
        )
        d.line([xy(-5, 0), xy(toe - 1, 0)], ink, 1)

    def arm(side, col):
        a = p[side]
        s, e, w, t = [a[k] for k in ("shoulder", "elbow", "wrist", "tip")]
        mass(d, s, e, 6, 5, col)
        mass(d, e, w, 5, 3, col)
        mass(d, w, pt(w, t, 0.8), 3, 4, col)
        d.line((w, t), col, 2)
        if dist(t, w) > 12:
            mass(d, pt(w, t, 0.28), off(pt(w, t, 0.6), -6, -1), 1, 1, col)

    arm("far", dark)
    h, c, n = p["hip"], p["chest"], p["chin"]
    o = p["open"]
    ellipse(d, h, 14 + o // 5, 11, blue)
    d.line([p["far"]["hip"], p["near"]["hip"]], ink, 3)
    mass(d, off(h, 0, -8), off(c, 0, 9), 11, 13, light)
    ellipse(d, off(c, 0, 8), 14 + o // 4, 14, light)
    d.line(
        (off(c, 12 - o // 2, -3), off(c, 14 - o // 2, 10), off(h, 10 - o // 3, -7)),
        dark,
        2,
    )
    d.line((p["near"]["shoulder"], p["far"]["shoulder"]), ink, 3)
    arm("near", "#ffc796")
    mass(d, c, off(n, -2, -2), 6, 6, light)
    a = off(n, 1, -19)
    yaw = p["yaw"]
    ellipse(d, a, 21, 19, "#ffd99b")
    ellipse(d, off(a, -10 - yaw, 2), 3, 4, dark)
    d.polygon([off(a, 18, 0), off(a, 16 + yaw, 5), off(a, 15, 7)], "#ffd99b")
    ellipse(d, off(a, 1 + yaw * 1.4 + p["gaze"], 3), 2, 2, ink)
    if yaw <= 6:
        ellipse(d, off(a, 13 + yaw, 3), 1, 2, ink)
    ellipse(d, off(a, -12, -22), 8, 7, blue)
    return im


def record(p):
    row = {"frame": p["f"], "x": p["x"], "y": 372}
    for key in ("near", "far"):
        z = p[key]["shoe"]
        row.update({key + "X": z.x, key + "Y": z.y, key + "Lift": z.lift})
    row.update(yaw=p["yaw"], turn=p["open"])
    for side, keys in [
        ("", ("hip", "chest", "chin")),
        ("near", ("hip", "knee", "shoulder", "elbow", "wrist", "tip")),
        ("far", ("hip", "knee", "shoulder", "elbow", "wrist", "tip")),
    ]:
        for k in keys:
            row[side + k + "X"], row[side + k + "Y"] = (p[side] if side else p)[k]
        if side:
            row[side + "Roll"] = p[side]["shoe"].angle
    return row


def table(poses):
    with (HERE / "step.csv").open("w", newline="") as fh:
        for p in poses:
            row = record(p)
            if not p["f"]:
                writer = csv.DictWriter(fh, fieldnames=row, lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)


def bake(dest, draw):
    dest.mkdir(exist_ok=True, parents=True)
    poses = [pose(f) for f in range(180)]
    for p in poses:
        im = draw(p)
        im.save(dest / f"{p['f']:03}.png", compress_level=2)
    if draw == draft:
        table(poses)


if __name__ == "__main__":
    bake(Path(sys.argv[1]) / "stepBase", draft)
