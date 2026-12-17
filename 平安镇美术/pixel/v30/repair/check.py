"""逐格复建，世界坐标、支撑、分层和接触检查；不修改旧谱。"""

import csv
import sys
from hashlib import sha256
from itertools import pairwise
from math import dist
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image
from v29.kid import acting as old
from v29.kid import paint as ink
from v29.kid import timing
from v29.kid.check import connected, read
from v29.kid.export import row

from . import HERE, motion
from .paint import draw, near_hand


def baseline():
    errors = set()

    def trace(f, keys):
        for a, b in pairwise(keys):
            if a[0] >= b[0]:
                errors.add((a[0], b[0]))
        return timing.track(f, keys)

    targets = old.cheeks()
    with patch.object(old, "track", trace):
        oldposes = [old.pose(f, targets) for f in range(510)]
        for p in oldposes:
            for s in (-1, 1):
                p.joint(s)
    assert errors == {(344, 340)}, errors
    for track in (
        timing.ROOT,
        timing.WRIST,
        old.MOODS,
        old.BODY,
        old.WALK,
        old.LOOK,
        motion.KNEE,
    ):
        assert all(a[0] < b[0] for a, b in pairwise(track))
    for steps in old.FAR, old.NEAR:
        assert all(a[0] < a[1] < b[0] < b[1] for a, b in pairwise(steps))
    return oldposes


def points(p):
    def world(q):
        return p.x + q[0], p.y - 240 + q[1]

    data = {"head": world((p.hx, p.hy + 114))}
    for name, s, e, w in [("near", -1, p.pull, p.left), ("far", 1, p.elbow, p.wrist)]:
        hip, knee, foot = p.joint(s)
        for key, q in [
            ("S", p.shoulder(s)),
            ("E", e),
            ("W", w),
            ("H", hip),
            ("K", knee),
            ("A", (foot[0], foot[1] - 9)),
        ]:
            data[name + key] = world(q)
    return data


def tip(hand, p, wrist):
    # 取腕外最远的一枚可见指粒；换指、合拳和遮挡时不把它当成骨点。
    y, x = np.nonzero(np.asarray(hand.getchannel("A")))
    if not len(x):
        return ("", "", 0)
    i = np.argmax((x - 120 - wrist[0]) ** 2 + (y - wrist[1]) ** 2)
    return x[i] + p.x - 120, y[i] + p.y - 240, len(x)


def check(work):
    with (HERE.parents[1] / "v29/lion/track.csv").open() as fh:
        lion = list(csv.DictReader(fh))
    with (HERE / "exposure.csv").open() as fh:
        exposures = list(csv.reader(fh))[1:]
    assert len(exposures) == len(lion) == 510
    index = ((np.arange(250) + 0.5) * 192 / 250).astype(int)
    hashes = {n: sha256() for n in ["kidOld", "kid", "kidPalm"]}
    table = []
    last = None
    for f, q in enumerate(baseline()):
        p = motion.pose(f)
        if 476 <= f <= 481:
            assert p.blink == 0 and p.mood == "smile", f
        if 485 <= f <= 489:
            assert p.mood == "laugh", f
        assert list(map(str, row(q))) == motion.score()[1][f], f
        pos = points(p)
        prev = points(q)
        assert list(map(str, (*row(p), *pos["nearW"]))) == exposures[f], f
        assert (p.near, p.far, pos["head"]) == (q.near, q.far, prev["head"])
        data = {"frame": f}
        for k, (x, y) in pos.items():
            data[k + "X"] = x
            data[k + "Y"] = y
            if k.endswith(("S", "E", "W")):
                data["old" + k + "X"], data["old" + k + "Y"] = prev[k]
        for prefix, pts in [("", pos), ("old", prev)]:
            for side in ("near", "far"):
                for seg in ("SE", "EW"):
                    length = dist(*(pts[side + k] for k in seg))
                    data[prefix + side + seg] = round(length, 2)
                    if not prefix:
                        assert 12 <= length <= 25.1, (f, side, seg, length)
        layers = draw(p)
        images = [read(work / name, f) for name in hashes]
        for name, im in zip(hashes, images):
            assert im.mode == "RGBA" and im.size == (960, 540)
            hashes[name].update(im.tobytes())
        for im, layer in zip(images[1:], layers):
            assert im.tobytes() == ink.frame(p, layer).tobytes(), f
            assert {v for _, v in layer.getchannel("A").getcolors()} <= {0, 255}
        connected(layers[0].getchannel("A"), f)
        oldim, full, hand = images
        data["changed"] = int(oldim.tobytes() != full.tobytes())
        if 399 <= f <= 461:
            assert (
                not data["changed"] and layers[1].tobytes() == ink.draw(q)[1].tobytes()
            ), f
        near = near_hand(p) if 314 <= f <= 364 or f >= 469 else ink.other(p)
        body = np.asarray(layers[0])
        h = np.asarray(layers[1])
        m = h[:, :, 3] > 0
        assert np.all(h[m] == body[m]), ("palm", f)
        near.putalpha(
            Image.fromarray(
                np.where(
                    np.all(np.asarray(near) == body, axis=2),
                    np.asarray(near)[:, :, 3],
                    0,
                ).astype("uint8")
            )
        )
        for k, digits, w in [("near", near, p.left), ("far", layers[1], p.wrist)]:
            data[k + "TipX"], data[k + "TipY"], data[k + "Area"] = tip(digits, p, w)
        alpha = full.getchannel("A")
        feet = p.near, p.far
        assert not (feet[0][2] and feet[1][2]), f
        for i, (x, y, lift, _) in enumerate(feet):
            if lift:
                continue
            assert alpha.crop((x - 10, y, x + 12, y + 1)).getbbox(), f
            if last and not last[i][2]:
                assert last[i][:2] == (x, y), f
        last = feet
        data["grip"] = 0
        if f < timing.RELEASE:
            x, y = pos["nearW"]
            box = x - 12, y - 10, x + 10, y + 10
            data["grip"] = np.count_nonzero(
                np.asarray(alpha.crop(box))
                & np.asarray(read(work / "grip", f).getchannel("A").crop(box))
            )
            assert data["grip"] >= 20, f
        r = lion[f]
        x, y = int(r["x"]) - 125, int(r["y"]) - 247
        box = x, y, x + 250, y + 250
        fur = np.asarray(read(work / "lion", f))[index[:, None], index, 3]
        data["touch"] = np.count_nonzero(
            fur & np.asarray(hand.getchannel("A").crop(box))
        )
        assert bool(data["touch"]) == (399 <= f <= 461), f
        data["other"] = (
            np.count_nonzero(fur & np.asarray(alpha.crop(box))) - data["touch"]
        )
        assert data["other"] == 0, (f, data["other"])
        assert data["farArea"] >= 20 and (data["nearArea"] > 0) == (f >= 308), f
        table.append(data)
    for n, h in hashes.items():
        print(n, h.hexdigest())
    assert (
        hashes["kidOld"].hexdigest()
        == "74012e13c49a869641bcc3ab79c80afc802f7449e281128c8bdd7fb5f00068ed"
    )
    assert [table[f]["nearWX"] for f in range(342, 348)] == [
        503,
        506,
        510,
        513,
        515,
        517,
    ]
    assert [table[f]["touch"] for f in (415, 430, 443)] == [88, 55, 96]
    for name in ("nearSE", "nearEW", "farSE", "farEW"):
        assert max(abs(b[name] - a[name]) for a, b in pairwise(table)) < 3.5, name
    with (HERE / "audit.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=table[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    for k in (name[:-1] for name in table[0] if name.endswith("X")):
        series = [(r[k + "X"], r[k + "Y"]) for r in table]
        jumps = [
            (round(dist(a, b), 2), i)
            for i, (a, b) in enumerate(pairwise(series), 1)
            if "" not in (*a, *b)
        ]
        # 单轴正反一粒：世界位移和关节落格叠加时容易出现，列出供实看片段复判。
        ticks = [
            i
            for i, (a, b, c) in enumerate(zip(series, series[1:], series[2:]), 1)
            if "" not in (*a, *b, *c)
            and any(x == z and abs(y - x) == 1 for x, y, z in zip(a, b, c))
        ]
        print(k, sorted(jumps, reverse=True)[:3], "1px reversals", ticks)
        if k.endswith("Tip"):
            assert max(jumps)[0] <= 15, k
        if not k.startswith("old") and not k.endswith("Tip"):
            assert max(jumps)[0] <= {"A": 14, "K": 10, "W": 10}.get(k[-1], 7), k


if __name__ == "__main__":
    check(Path(sys.argv[1]))
