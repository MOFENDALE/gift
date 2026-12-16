"""在 v27 或仓库根启动。输出帧仅放在给定的仓库外工作区。"""

import csv
import hashlib
import sys
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mom
from drape import FOLD, PLEAT, pleat, raised
from fingers import INK, palm
from score import grid, score
from step import leg


def clean(layer):
    # 袖纹与发饰的单粒毛边；若脱落的是整束、手指或鞋，终止而非藏掉。
    a = layer.getchannel("A")
    ImageDraw.floodfill(a, (120, 105), 127)
    debris = a.point([0] * 255 + [255])
    n = debris.histogram()[255]
    assert n < 25, n
    if n:
        layer.paste((0, 0, 0, 0), mask=debris)
    return n


def frame(f, fps=30):
    t = f * 30 / fps
    root, k = score(t)
    canvas = Image.new("RGBA", (480, 270))
    row = dict(
        frame=f,
        fps=fps,
        time=round(f / fps, 6),
        rootX=root,
        **{a: b for a, b in k.items() if a not in ("near", "far")},
    )
    for name in ("far", "near"):
        foot = leg(canvas, t, name == "near", root, k["drop"], k["hip"])
        arm = k[name]
        for joint, (x, y) in zip(("shoulder", "elbow", "wrist"), arm[:3]):
            foot[joint + "X"] = root + x
            foot[joint + "Y"] = 15 + y
        foot.update(
            upper=round(dist(*arm[:2]), 2), lower=round(dist(*arm[1:3]), 2), hand=arm[3]
        )
        row.update({name + "_" + a: b for a, b in foot.items()})
    fold = grid(t, FOLD)
    lifts = grid(t, PLEAT)
    row.update(
        zip(("fold", "sag", "facing", "pleatL", "pleatR", "ripple"), fold + lifts)
    )
    k["near"] = (*k["near"][:3], palm(k["near"][3]))
    k["far"] = raised(k["far"], fold)
    layer = mom.render(**k, feet=False)
    pleat(layer, lifts, k["drop"], k["hem"])
    row["spur"] = clean(layer)
    canvas.alpha_composite(layer, (root - 120, 15))
    return canvas, row


def check(a, r, prev):
    assert a.size == (480, 270) and a.mode == "RGBA"
    left, top, right, bottom = a.getbbox()
    assert 0 < left < right < 480 and top > 0 and bottom == 255
    mask = a.getchannel("A")
    assert len(mask.getcolors()) == 2
    ImageDraw.floodfill(mask, (r["rootX"], 120), 0)
    assert mask.getbbox() is None, mask.getbbox()
    common = False
    for side in ("near_", "far_"):
        if r[side + "plant"]:
            x, y = r[side + "footX"], r[side + "footY"]
            assert a.getpixel((x, y))[3] == 255
            if prev and prev[side + "plant"]:
                assert (x, y) == (prev[side + "footX"], prev[side + "footY"])
                common = True
        assert abs(r[side + "upper"] - 34) < 0.75 and abs(r[side + "lower"] - 35) < 0.75
        for joint in ("hip", "knee", "ankle", "shoulder", "elbow", "wrist"):
            x = side + joint + "X"
            y = side + joint + "Y"
            delta = dist((r[x], r[y]), (prev[x], prev[y])) if prev else 0
            r[side + joint + "Step"] = round(delta, 2)
            assert delta <= (11 if joint == "wrist" else 8), (joint, delta)
    assert not prev or common


def tip_y(a, row):
    # 仅在两段过平时手在画右、袖在左。取腕外最远肤色粒，不能只验腕速。
    t = row["frame"] * 30 / row["fps"]
    if not (70 <= t <= 80 or 116 <= t <= 128):
        return None
    x, y = row["far_wristX"], row["far_wristY"]
    pixels = a.load()
    return max(
        (dx * dx + dy * dy, y + dy)
        for dx in range(7, 26)
        for dy in range(-25, 26)
        if pixels[x + dx, y + dy] in INK.values()
    )[1]


def export(work, fps, read=False):
    out = work / ("wave" if fps == 30 else "wave24")
    assert not out.is_relative_to(HERE.parents[3])
    out.mkdir(exist_ok=True)
    rows = []
    ids = {}
    prev = None
    last_tip = None
    sha = hashlib.sha256()
    for f in range(fps * 5):
        try:
            a, row = frame(f, fps)
            check(a, row, prev)
            tip = tip_y(a, row)
            if tip is not None and last_tip is not None:
                assert abs(tip - last_tip) <= (11 if fps == 30 else 13), (last_tip, tip)
            last_tip = tip
        except AssertionError as exc:
            raise AssertionError((fps, f, exc)) from exc
        file = out / f"{f:03}.png"
        if not read:
            a.save(file)
        with Image.open(file) as decoded:
            raw = decoded.tobytes()
            assert decoded.mode == "RGBA" and raw == a.tobytes()
        sha.update(raw)
        digest = hashlib.sha256(raw).hexdigest()
        row["cell"] = ids.setdefault(digest, len(ids))
        row["sha256"] = digest
        rows.append(row)
        prev = row
    for i in reversed(range(len(rows))):
        repeat = i + 1 < len(rows) and rows[i]["cell"] == rows[i + 1]["cell"]
        rows[i]["hold"] = 1 + rows[i + 1]["hold"] if repeat else 1
    for i, row in enumerate(rows):
        if i and row["cell"] == rows[i - 1]["cell"]:
            row["hold"] = 0
    file = HERE / f"exposure{fps}.csv"
    if not read:
        with file.open("w", encoding="utf-8", newline="") as fp:
            w = csv.DictWriter(fp, fieldnames=rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    with file.open(encoding="utf-8") as fp:
        assert list(csv.DictReader(fp)) == [
            {k: str(v) for k, v in row.items()} for row in rows
        ]
    print(fps, len(ids), sha.hexdigest(), flush=True)
    return rows


if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve()
    a, b = [export(base, rate, "--check" in sys.argv) for rate in (30, 24)]
    assert [r["sha256"] for r in a[::5]] == [r["sha256"] for r in b[::4]]
