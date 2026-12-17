import sys
from pathlib import Path

import numpy as np
from motion import cos, pose, sin, xy
from PIL import Image, ImageDraw


def sole(a, side):
    o, t, pivot, _y, _h = a[side + "sole"]
    c, s = cos(t), sin(t)

    def mark(x, z):
        if side == "R" and a["frame"] >= 73:
            # Swinging shoe turns outward; do not swivel a planted heel.
            x -= max(0, x - 1) * 0.48 * min(1, (a["frame"] - 73) / 11)
        return xy(o + [(x - pivot) * c - z * s, (x - pivot) * s + z * c])

    return mark


def sketch(p):
    im = Image.new("RGBA", (960, 540))
    d = ImageDraw.Draw(im)

    def bar(a, b, r, color):
        d.line([xy(a), xy(b)], color, r * 2)
        for x, y in [xy(a), xy(b)]:
            d.ellipse((x - r, y - r, x + r, y + r), color)

    for s in "LR":
        c = "#6880a3" if s == "L" else "#adc8ca"
        ankle, knee, hip = (p[s + k] for k in ("ank", "knee", "hip"))
        bar(hip, knee, 7, c)
        bar(knee, ankle, 5, c)
        mark = sole(p, s)
        d.polygon(
            [mark(*q) for q in [(-6, -9), (4, -9), (11, -4), (10, 0), (-6, 0)]], c
        )
        d.line(list(map(xy, (hip, knee, ankle))), "#243048", 1)
        if s == "R":
            bar(p["hip"], p["chest"], 12, "#9ebabd")
            bar(p["chest"], p["head"], 6, "#e9b993")
            for k in ["hip", "shoulder"]:
                d.line([xy(p["R" + k]), xy(p["L" + k])], "#498078", 3)
        a, b, e = (p[s + k] for k in ("shoulder", "elbow", "wrist"))
        c = "#8c7582" if s == "L" else "#ee935c"
        bar(a, b, 5, c)
        bar(b, e, 4, c)
        v = e - b
        if s == "L" and 119 <= p["frame"] <= 153:
            v = np.array([v[0] * 0.6, -20])
        bar(e, e + v * 0.53, 3, c)
        d.line(list(map(xy, (a, b, e))), "#66394b", 1)
    x, y = xy(p["head"])
    d.ellipse((x - 20, y - 39, x + 20, y + 2), "#f1cc91")
    d.ellipse((x - 20, y - 46, x - 7, y - 33), "#c89571")
    j = round(p["yaw"] * 2.2)
    d.line((x + j - 3, y - 35, x + j, y - 16, x + j - 2, y - 2), "#885451")
    d.line((x - 17, y - 18, x + 19, y - 18), "#885451")
    d.ellipse((x + j - 7, y - 20, x + j - 3, y - 16), "#422435")
    return im


def sheet(u, folder, frames, scale=2):
    out = Image.new("RGB", (120 * 8, 176 * ((len(frames) + 7) // 8)), "#202239")
    d = ImageDraw.Draw(out)
    for i, f in enumerate(frames):
        with Image.open(u / folder / f"{f:03}.png") as p:
            x = round(pose(f)["hip"][0])
            b = p.crop((x - 60, 205, x + 60, 381))
            xx, yy = i % 8 * 120, i // 8 * 176
            out.paste(b, (xx, yy), b)
            d.text((xx + 3, yy), str(f))
            d.line((xx, yy + 167, xx + 119, yy + 167), "#575569")
    out.resize((out.width * scale, out.height * scale), 0).save(
        u / (folder + "Review.png")
    )


frames = [
    0,
    3,
    6,
    9,
    11,
    13,
    15,
    18,
    22,
    25,
    28,
    32,
    37,
    42,
    46,
    49,
    54,
    58,
    62,
    66,
    69,
    73,
    79,
    85,
    89,
    100,
    108,
    115,
    119,
    125,
    134,
    140,
    145,
    150,
    155,
    159,
    164,
    167,
    171,
    179,
]
if __name__ == "__main__":
    u = Path(sys.argv[1])
    (u / "volumeBase").mkdir(exist_ok=True)
    for f in range(180):
        p = pose(f)
        sketch(p).save(u / "volumeBase" / f"{f:03}.png")
    sheet(u, "volumeBase", frames)
