"""原、新骨架与绘图的分层复核；只读各时刻，不用相邻帧求解。"""

import csv
import sys
from itertools import pairwise
from math import cos, radians, sin

from PIL import Image, ImageDraw
from v29.mom import clothes, paint

from . import HERE
from .export import row, write_table
from .layers import head
from .solve import bind, bridge, old, snap


def landmarks(p, face):
    # 五官记录字模锚点，不以换眼色、合眼或露齿造成的色块质心移动冒充关节位移。
    marks = {}

    def point(name, xy):
        marks[name + "X"], marks[name + "Y"] = xy

    def capture(view, *args):
        marks["face"] = view
        x, r, n, m, _ = paint.MARKS[view]
        down = view == "down"
        shift = 3 if down else 0
        t = radians(p.pitch)
        c, s = cos(t), sin(t)

        def dot(name, x, y):
            point(
                name,
                old.add(
                    p.skull, (x - 48) * c - (y - 37) * s, (x - 48) * s + (y - 37) * c
                ),
            )

        dot("brow", x + 5, 33 + shift)
        dot("eye", x + 5, 40 + shift)
        dot("eye2", r + 2, 40 + shift + down) if r else point("eye2", ("", ""))
        dot("nose", n, 44 + 2 * down)
        dot("lip", m + 2, 51 + 2 * down)
        return paint.portrait(view, *args)

    im = bind(face, dict(face.__globals__, portrait=capture))(p)
    # 取合成前头图中簪花与耳坠的真实外框中心。
    for name, region, colors in [
        ("pin", (0, 0, 58, 32), "rm"),
        ("drop", (0, 36, 53, 75), "j"),
    ]:
        l, t, r, _b = region
        palette = {paint.COLORS[c] for c in colors}
        xy = [
            (i % (r - l) + l, i // (r - l) + t)
            for i, v in enumerate(im.crop(region).get_flattened_data())
            if v in palette
        ]
        xs, ys = zip(*xy)
        point(
            name,
            old.add(
                p.skull, (min(xs) + max(xs)) // 2 - 48, (min(ys) + max(ys)) // 2 - 37
            ),
        )

    # 在旧画笔下旁路记实际笔点，遮挡后仍按原位置记，绝不从动作结果反算动作输入。
    def stroke(d, col, points, w=1):
        if col == "A" and w == 13:
            point("fur", points[2])
        if col == "O" and len(points) == 21:
            point("jacket", points[10])
        if col == "#" and len(points) == 33:
            point("skirt", points[16])
        if col == "s" and len(points) == 3:
            point("buckle", points[0])
            point("tassel", points[-1])
        if col == "#" and len(points) == 6:
            point(arm + "Cuff", points[2])

    def flower(d, xy, shade=False):
        if not shade and arm == "near":
            point("sleeve", xy)

    layer = Image.new("RGBA", (1, 1))
    d = ImageDraw.Draw(layer)
    env = dict(vars(clothes), stroke=stroke, flower=flower)
    arm = ""
    for fn in (clothes.skirt, clothes.jacket):
        bind(fn, env)(d, p)
    for i, arm in enumerate(("far", "near")):
        bind(clothes.arm, env)(layer, d, p, i, i == 0)
    assert all(
        k + "X" in marks
        for k in [
            "brow",
            "eye",
            "eye2",
            "nose",
            "lip",
            "pin",
            "drop",
            "skirt",
            "fur",
            "buckle",
            "tassel",
            "jacket",
            "farCuff",
            "nearCuff",
            "sleeve",
        ]
    ), marks
    return marks


def scan(samples):
    # 三格反向幅度 = 中点超出两端区间的距离。允许主动换向，逐项列出而不是涂掉。
    for name in samples[0]:
        if name == "frame" or isinstance(samples[0][name], str):
            continue
        x = [r[name] for r in samples]
        deltas = [(b - a if "" not in (a, b) else 0) for a, b in pairwise(x)]
        i = max(range(len(deltas)), key=lambda i: abs(deltas[i]))
        turns = {
            j: min(abs(a), abs(b))
            for j, (a, b) in enumerate(pairwise(deltas), 1)
            if a * b < 0
        }
        heavy = [f for f, d in turns.items() if d >= 2]
        repeats = [f for f in turns if f + 1 in turns]
        yield {
            "track": name,
            "peakStep": abs(deltas[i]),
            "peakTo": i + 1,
            "turns": len(turns),
            "over1": len(heavy),
            "zigzags": len(repeats),
            "frames": " ".join(map(str, turns)),
            "over1Frames": " ".join(map(str, heavy)),
            "zigzagStart": " ".join(map(str, repeats)),
        }


def table(name, rows, check):
    path = HERE / (name + ".csv")
    if not check:
        write_table(path, rows)
    with path.open() as fp:
        assert list(csv.DictReader(fp)) == [
            {k: str(v) for k, v in d.items()} for d in rows
        ]


def run(check):
    cases = []
    stats = []
    raw = []
    for version, solve, face in [
        ("old", old.bridge, paint.head),
        ("new", lambda f: snap(bridge(f)), head),
    ]:
        records = []
        for f in range(510):
            p = solve(f)
            data = dict(
                row(p), swing=p.swing, hem=p.hem, lean=p.lean, **landmarks(p, face)
            )
            records.append(data)
            cases.append(dict(version=version, **data))
            if version == "new":
                q = bridge(f)
                values = dict(row(q), swing=q.swing, hem=q.hem, lean=q.lean)
                for k, v in values.items():
                    assert data[k] == (round(v) if isinstance(v, float) else v), (f, k)
                raw.append(
                    {
                        k: round(v, 5) if isinstance(v, float) else v
                        for k, v in values.items()
                    }
                )
        assert [r["frame"] for r in records] == list(range(510))
        for r in scan(records):
            stats.append(dict(version=version, **r))
        print(version, "skull X 251:254", [r["skullX"] for r in records[251:255]])
        for r in stats:
            if r["version"] == version and r["track"] in [
                "skullX",
                "skullY",
                "eyeX",
                "collarX",
                "nearwristX",
                "buckleX",
                "nearCuffX",
            ]:
                print(r["track"], r["turns"], r["over1"], r["zigzags"])
    assert [r["skullX"] for r in cases[251:255]] == [364, 362, 364, 362]
    assert [r["skullX"] for r in records[251:255]] == [363, 363, 362, 362]
    assert all(r["face"] == "between" for r in records[240:260])
    assert (
        next(r for r in stats if r["version"] == "new" and r["track"] == "skullX")[
            "turns"
        ]
        == 0
    )
    assert all(r["waistX"] == 339 for r in cases[251:255])
    assert [r["waistX"] for r in records[251:255]] == [339, 339, 339, 338]
    for k in ["collarX", "neckX", "skullX", "nearshoulderX", "farshoulderX", "eyeX"]:
        before, after = [int(r["turns"]) for r in stats if r["track"] == k]
        assert after <= before, (k, before, after)
    table("float", raw, check)
    table("compare", cases, check)
    table("audit", stats, check)


if __name__ == "__main__":
    run("check" in sys.argv)
