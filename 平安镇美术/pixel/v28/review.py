"""演员原格重绘、鞋印、共握与分片成本。外接框只裁空白，不改角色锚。"""

import itertools
import json
import sys
from math import dist
from pathlib import Path

from fine import refine
from mom.action import frame, walk
from mom.rig import bridge, cycle
from PIL import ImageChops
from stage import ball, load, root, sprite, table

sys.path.insert(0, str(root.parent / "v27"))
import pages

sys.path.pop(0)


def audit(work):
    positions = []
    lengths = []
    overlaps = []
    contacts = []
    for key, n, fn in [("walk", 32, walk), ("mom", 360, frame)]:
        rows = table(root / "mom" / ("walk.csv" if n == 32 else "exposure.csv"))
        assert len(rows) == n
        last = set()
        for f, row in enumerate(rows):
            *layers, rec = fn(f)
            assert list(map(str, rec)) == list(row.values()), (key, f)
            for p, folder in zip(layers, [key, "mom/grip"]):
                assert p.tobytes() == load(work / folder, f).tobytes(), (key, f)
            r = cycle(f) if key == "walk" else bridge(f)
            soles = set()
            for side, foot in [("near", r.near), ("far", r.far)]:
                if not foot.lift:
                    x, y = int(row[side + "X"]), int(row[side + "Y"])
                    soles.add((side, x, y, foot.direction))
                    if key == "walk":
                        x += 240 - r.x
                        y += 15
                    assert layers[0].crop((x - 12, y, x + 17, y + 1)).getbbox(), (key, side, f)
            assert soles and (not last or soles & last), (key, f, soles, last)
            last = soles
            if key == "walk":
                continue
            if 271 <= f <= 278:
                assert int(row["farX"]) - int(row["nearX"]) >= 20
            m, g = [a.getchannel("A") for a in layers]
            k = load(work / "kid", f).getchannel("A")
            if f < 170:
                assert (
                    int(row["childX"]) - int(row["wristX"]),
                    int(row["childY"]) - int(row["wristY"]),
                ) == (18, 16)
                hit = [ImageChops.multiply(g, a).histogram()[255] for a in (m, k)]
                assert min(hit) > 0
                overlaps.append(hit)
            else:
                assert not g.getbbox()
            if f in (184, 185, 259, 260):
                assert not ImageChops.multiply(m, k).getbbox()
            shoulder, elbow, wrist, *_ = r.joints()[1][0]
            lengths.append((dist(shoulder, elbow), dist(elbow, wrist)))
            positions.append([(x + r.x, y + r.y) for x, y in [shoulder, elbow, wrist]])
            tr = table(work / "lion/encounter/track.csv")[f]
            p = sprite(load(work / "lion/encounter", f))
            s = p.width / 192
            x = round(float(tr["ballX"]) * s)
            y = round(float(tr["ballY"]) * s)
            bx = x + 125 - round(float(tr["root"]) * s)
            by = y + round(190 * s)
            hit = ImageChops.multiply(
                p.crop((bx - 19, by - 19, bx + 20, by + 20)).getchannel("A"),
                ball(round(x * 0.25) % 28).getchannel("A"),
            ).histogram()[255]
            if hit:
                contacts.append([f, hit])
    assert max(h for f, h in contacts) <= 8 and {30, 84} <= {f for f, h in contacts}
    bounds = lambda a: [[round(min(v), 2), round(max(v), 2)] for v in zip(*a)]
    steps = [
        max((round(dist(p, q), 2), f) for f, (p, q) in enumerate(itertools.pairwise(path), 1))
        for path in zip(*positions)
    ]
    assert max(m for m, f in steps) < 10 and all(26 < lo <= hi < 40 for lo, hi in bounds(lengths))
    return {
        "jointPixels": bounds(overlaps),
        "armProjection": bounds(lengths),
        "maxStep": steps,
        "ballContact": contacts,
    }


def pack(work):
    # 复用 27 的无损页打包器，只向临时目录写，不改上一版页表。
    lab = work / "lab"
    pages.root = lab
    pages.lengths = {
        "mom": 360,
        "kid": 360,
        "grip": 170,
        "elder": 210,
        "wave": 150,
        "walk": 32,
        "A": 360,
        "B": 360,
        "C": 360,
    }
    base = pages.tile
    pages.sources["walk"] = "walk"

    def tile(path, key, f):
        if key not in ("A", "B", "C"):
            return base(path, key, f)
        a = load(path / "lion/encounter", f)
        return (a if key == "A" else refine(a, key)), 0, 0

    pages.tile = tile
    data = {k: pages.pack(work, k) for k in pages.lengths}
    (lab / "index.json").write_text(json.dumps(data), encoding="utf8")
    stats = {k: {"stats": v["stats"], "pageRGBA": [x[2] for x in v["p"]]} for k, v in data.items()}
    return stats


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert not work.is_relative_to(root.parents[2])
    result = audit(work)
    print(result, flush=True)
    if "--check" not in sys.argv:
        result["layers"] = pack(work)
        (root / "review.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
