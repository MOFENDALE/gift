"""沿用 V28 的落步、腕谱与衣身，只替换画右的招手臂。"""

import csv
import sys
from hashlib import sha256
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PIX = HERE.parents[1]
sys.path.insert(0, str(PIX / "v28/wave"))
from acting import pose, pt
from fingers import draw, phase
from gesture import cell, keys
from silk import SILK, body, grid, ink, legs, sleeve
from v28.palm.contact import INK


def arm(a, r, hand):
    sh, el, wr = [pt(r, "far_" + k) for k in ("shoulder", "elbow", "wrist")]
    crease, lift, scroll, _ = grid(r["frame"], SILK)
    d = ImageDraw.Draw(a)

    def axis(start, end):
        length = dist(start, end)
        u, v = [(b - a) / length for a, b in zip(start, end)]

        def project(t, w):
            t *= length / 34
            return round(start[0] + u * t + v * w), round(start[1] + v * t - u * w)

        return project

    def line(c, *q, n=1):
        d.line([p(*z) for z in q], ink[c], width=n, joint="curve")

    def fill(c, *q):
        d.polygon([p(*z) for z in q], ink[c])

    p = axis(sh, el)
    outline = [
        (-8, -2),
        (-6, -7),
        (-2, -9),
        (6, -10),
        (17, -10),
        (26, -9),
        (31, -10),
        (36, -10),
        (41, -7),
        (43, -3),
        (43, 3),
        (40, 7),
        (34, 9),
        (29, 8),
        (23, 8),
        (17, 9),
        (8, 11),
        (1, 10),
        (-5, 8),
        (-8, 4),
    ]
    fill("B", *outline)
    fill(
        "C",
        (-6, -4),
        (1, -8),
        (12, -8),
        (20, -6),
        (26, -7),
        (36, -9),
        (40, -6),
        (41, 3),
        (34, 6),
        (26, 5),
        (21, 7),
        (11, 9),
        (1, 10),
        (-6, 6),
    )
    fill(
        "D",
        (-5, -3),
        (1, -6),
        (10, -6),
        (21, -3),
        (28, -4),
        (33, -7),
        (30, 0),
        (23, 4),
        (12, 4),
        (8, 7),
        (0, 8),
        (-5, 5),
    )
    fill("E", (-3, -2), (2, -5), (11, -4), (20, -1), (17, 1), (9, 1), (6, 4), (-2, 4))
    line("F", (-2, -2), (3, -3), (8, -2), (11, 0))
    line("D", (4, 8), (10, 7), (16, 4), (19, 5), (23, 4))
    line("B", (17, 8), (23, 5), (27, 1), (29, -3))
    line("E", (16, 4), (21, 1), (24, 1), (27, -1))
    line("B", (11, -8), (21, -5), (26, -6), (31, -8))
    line("A", (22, -8), (28, -8), (31, -9))
    line("E", (23, -4), (28, -3), (33, -6))
    line("O", *outline, outline[0])
    # 肘外饱满，肘窝处聚成两条错开的斜褶。内外轮廓先收再放。
    p = axis(el, wr)
    inner = 9 - crease
    q = [
        (-7, -5),
        (-2, -9),
        (3, -11),
        (8, -11),
        (14, -9),
        (17, -8),
        (22, -9),
        (28, -10),
        (29, 10),
        (23, 9),
        (17, 8),
        (12, 8),
        (8, inner),
        (4, inner),
        (-1, 7),
        (-4, 6),
        (-7, 3),
    ]
    fill("B", *q)
    fill(
        "C",
        (-6, -5),
        (-1, -9),
        (5, -10),
        (10, -10),
        (15, -8),
        (27, -9),
        (25, 7),
        (14, 7),
        (9, 5),
        (4, inner - 1),
        (0, 6),
        (-6, 4),
    )
    fill(
        "D",
        (-6, -4),
        (-2, -6),
        (3, -8),
        (10, -7),
        (14, -4),
        (20, -6),
        (24, -3),
        (24, 5),
        (12, 4),
        (8, 2),
        (2, 5),
        (-4, 5),
    )
    fill(
        "E",
        (-4, -1),
        (1, -5),
        (5, -6),
        (13, -4),
        (11, -2),
        (6, -2),
        (5, 0),
        (13, 0),
        (17, -2),
        (22, -2),
        (21, 1),
        (14, 3),
        (8, 1),
        (4, 2),
        (-2, 3),
    )
    line("O", *q[1:8])
    line("O", *q[8:13])
    line("A", (-2, -8), (1, -9), (5, -10), (9, -9))
    line("D", (-4, -5), (-1, -4), (1, -6), (5, -7), (9, -6))
    line("F", (-3, -2), (2, -3), (7, -3), (11, -2))
    line("F", (-3, 0), (2, 1), (5, 0))
    line("C", (-5, -2), (-1, -1), (2, -2), (5, -4))
    line("B", (1, inner), (5, inner - 2), (8, 1), (9, -3))
    line("A", (5, inner), (9, 3), (11, -1), (14, -3))
    line("E", (7, inner - 1), (11, 3), (13, 1), (16, 1))
    if crease >= 2:
        line("C", (-2, 4), (3, 1), (5, -3))
        line("F", (4, 3), (7, -2), (8, -3))
        line("B", (-3, 6), (2, 5), (4, 3))
    line("F", (10, -5), (14, -5), (17, -7), (20, -7))
    line("D", (10, -8), (13, -7), (16, -6))
    line("C", (14, 5), (17, 5), (19, 3))
    line("E", (13, -1), (16, 0), (18, 0))
    # 袖口背弧置后，腕根伸入暗衬，再叠前唇；转向镜头时加深椭圆内径。
    depth = 1 + lift // 2

    def arc(t, w):
        return (t + round(depth * (1 - (w / 11) ** 2)), w)

    def curve(t):
        return [arc(t, w) for w in range(-11, 12)]

    fill("O", *curve(32), *reversed(curve(17)))
    line("b", *curve(31))
    line("B", *curve(30))
    # 压在袖里的是腕的暗面，不让掌根浮在袖口远沿。

    def skin(c, *q):
        d.polygon([p(*z) for z in q], INK[c])

    skin("x", (24, -5), (30, -4), (34, -4), (35, 3), (29, 4), (24, 5))
    skin("s", (25, -4), (33, -3), (35, 2), (30, 3), (26, 4))
    skin("t", (29, -3), (35, -2), (35, 3), (32, 3), (29, 2))
    skin("p", (31, -1), (35, 0), (35, 2), (32, 2))
    a.alpha_composite(hand, (wr[0] - 40, wr[1] - 40))
    # 腕背光面盖住未入袖的掌稿下边线，细腕与掌丘形成凹弧。
    if 71 <= r["frame"] <= 123:
        skin("t", (29, -3), (35, -3), (36, 2), (31, 3))
        skin("p", (30, -2), (36, -2), (36, 2), (31, 2))
        skin("L", (31, 0), (36, 0), (36, 1), (32, 1))
    rim = 33 - depth

    def bow(t, w):
        return (t + round(depth * (w / 11) ** 2), w)

    for i, c in enumerate("OAbceBACCAbecO"):
        t = rim - 13 + i
        line(c, *(bow(t, w) for w in range(-10, 11)), n=1 if c == "O" else 2)
    for w in (-11, 11):
        line("O", bow(rim - 13, w), bow(rim, w))
    for k in range(-3, 4):
        w = scroll + 6 * k
        if abs(w) > 8:
            continue
        line("c", bow(rim - 6, w - 2), bow(rim - 8, w), bow(rim - 6, w + 2))
        d.point(p(*bow(rim - 6, w)), ink["g"])
    line("g", *(bow(rim - 2, w) for w in range(-3, 3)))
    line("g", *(bow(rim - 9, w) for w in range(-6, -3)))
    line("b", *(bow(rim - 2, w) for w in range(6, 10)))
    for t, w in ((9, -5 + scroll // 2), (12, -2 + scroll // 2)):
        line("c", (t - 1, w), (t + 1, w))
        line("e", (t, w - 1), (t, w + 1))
        d.point(p(t, w), ink["g"])


def frame(f):
    r = pose(f)
    r["near_hand"], old = keys(f)
    key = phase(f)
    r["far_hand"] = key or old
    palm = draw(key) if key else cell(old)
    a = Image.new("RGBA", (480, 270))
    legs(a, r)
    arm(a, r, palm)
    a.alpha_composite(body(r), (r["rootX"] - 120, 15))
    sleeve(a, r, True)
    m = a.getchannel("A")
    ImageDraw.floodfill(m, (r["rootX"], 125), 0)
    r["spur"] = m.histogram()[255]
    assert r["spur"] < 12, (f, r["spur"])
    if r["spur"]:
        a.paste((0, 0, 0, 0), mask=m)
    # 和 V28 采用同一指端量法；弯掌时最远点不一定仍在中指上。
    reach = palm.getchannel("A")
    x1, y1, x2, y2 = reach.getbbox()
    dx, dy = max(
        (
            (x - 40, y - 40)
            for x in range(x1, x2)
            for y in range(y1, y2)
            if reach.getpixel((x, y))
        ),
        key=lambda p: p[0] ** 2 + p[1] ** 2,
    )
    x, y = pt(r, "far_wrist")
    r["tipX"], r["tipY"] = x + dx, y + dy
    if key:
        assert a.getpixel((x + dx, y + dy)) in INK.values()
        ImageDraw.floodfill(reach, (40, 40), 0)
        assert reach.getbbox() is None, (f, key)
        if f == 121:
            assert (dx, dy) == (21, -2)
        if 84 <= f <= 110:
            # 晚娘本人左手正掌，拇朝画左，虎口的空粒不能被弯进来的指端或滚边封死。
            web = y - 12 if 90 <= f <= 97 else y - 13
            assert a.getpixel((x - 11, web))[3] and not a.getpixel((x - 9, web))[3], f
            assert not a.getpixel((x + 11, web))[3], f
    return a, r


def bake(work, check=False):
    out = Path(work).resolve() / "wave"
    assert not out.is_relative_to(PIX.parents[1])
    out.mkdir(parents=True, exist_ok=True)
    stream = sha256()
    rows = []
    for f in range(150):
        a, r = frame(f)
        dest = out / f"{f:03}.png"
        if not check:
            a.save(dest)
        with Image.open(dest) as b:
            assert (
                b.mode == "RGBA" and b.size == (480, 270) and b.tobytes() == a.tobytes()
            )
            assert b.getbbox()[3] == 255 and len(b.getchannel("A").getcolors()) == 2
        for s in ("near_", "far_"):
            if r[s + "plant"]:
                assert a.getpixel(pt(r, s + "foot"))[3]
        if 58 <= f <= 136:
            assert abs(rows[-1]["tipY"] - r["tipY"]) <= 10, (
                f,
                r["tipY"],
                rows[-1]["tipY"],
            )
        r["sha256"] = sha256(a.tobytes()).hexdigest()
        stream.update(a.tobytes())
        rows.append(r)
    path = HERE / "exposure.csv"
    if not check:
        with path.open("w", newline="", encoding="utf8") as file:
            w = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    with path.open(encoding="utf8") as file:
        assert list(csv.DictReader(file)) == [
            {k: str(v) for k, v in r.items()} for r in rows
        ]
    print(stream.hexdigest(), len({r["sha256"] for r in rows}))


if __name__ == "__main__":
    bake(sys.argv[1], "--check" in sys.argv)
