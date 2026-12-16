"""逐格核剪影、握点与接触。分镜分层临时页只在仓库外试载。"""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops
from shoot import ball, fringe, lion, load, root, row


def intersect(a, b):
    return ImageChops.multiply(a, b).histogram()[255]


def audit(work):
    joint = []
    hit = []
    prop = []
    mask = []
    shapes = []
    foot = {}
    off = []
    first = []
    for f in range(510):
        r = row("lion", f)
        l = lion(work, f, "A")
        b = lion(work, f, "B")
        assert l.getchannel("A").tobytes() == b.getchannel("A").tobytes(), f
        left, top = int(r["x"]) - 125, int(r["y"]) - 247
        alpha = Image.new("L", (960, 540))
        alpha.paste(l.resize((250, 250), 0).getchannel("A"), (left, top))
        kid = load(work / "kid", f).getchannel("A")
        mom = load(work / "mom", f).getchannel("A")
        hand = load(work / "kidPalm", f)
        if f < 308:
            g = load(work / "grip", f).getchannel("A")
            joint.append((intersect(g, mom), intersect(g, kid)))
            if not all(joint[-1]):
                first.append(f)
        for name, im in [("mom", mom), ("kid", kid)]:
            p = row(name, f)
            soles = set()
            for side in ["near", "far"]:
                x, y, lift = (int(p[side + s]) for s in ("X", "Y", "Lift"))
                if not lift:
                    soles.add((side, x, y))
                    if not im.crop((x - 14, y, x + 18, y + 1)).getbbox():
                        off.append([name, f, side, "gap"])
            if not soles or f and not (foot[name] & soles):
                off.append([name, f, "support"])
            foot[name] = soles
        m = intersect(kid, alpha)
        h = intersect(hand.getchannel("A"), alpha)
        assert (
            m == h and not ImageChops.subtract(hand.getchannel("A"), kid).getbbox()
        ), f
        if m:
            hit.append([f, m, h])
        if h:
            _, n = fringe(Image.new("RGB", (1920, 1080)), hand, b, r)
            mask.append(n)
        x, y = int(r["ballX"]) - 19, int(r["ballY"]) - 19
        toy = ball(int(r["ballCell"])).getchannel("A")
        for name, im in [("lion", alpha), ("kid", kid)]:
            n = intersect(im.crop((x, y, x + 39, y + 39)), toy)
            if n:
                prop.append([f, name, n])
        shapes.append(
            (mom.histogram()[255], kid.histogram()[255], alpha.histogram()[255])
        )
    print(
        "grip",
        first[:16],
        "feet",
        len(off),
        off[:18],
        "hand",
        len(hit),
        hit[:2],
        hit[-2:],
        "extra",
        [h for h in hit if h[1] != h[2]][:9],
        "fur",
        min(mask),
        max(mask),
        "ball",
        prop[:6],
        prop[-6:],
        flush=True,
    )
    assert not first and not off and min(mask) > 0
    assert [x[0] for x in hit] == list(range(399, 462)) and all(
        m == h > 0 for _, m, h in hit
    )
    assert any(220 <= f <= 235 and k == "lion" for f, k, _ in prop) and any(
        250 <= f <= 260 and k == "kid" for f, k, _ in prop
    )
    return {
        "gripMin": np.min(joint, axis=0).tolist(),
        "gripMax": np.max(joint, axis=0).tolist(),
        "contacts": hit,
        "masked": mask,
        "ball": prop,
        "volumeDeltaMax": np.max(
            np.abs(np.diff(shapes, axis=0) / np.array(shapes)[:-1]), axis=0
        )
        .round(4)
        .tolist(),
    }


def pack(work):
    # 15 格一页，5列3行，过镜点另开页。空握和相同姿态不重复编码。
    lab = work / "lab"
    pages = {}
    layers = {}
    for name, path in [
        ("mom", "mom"),
        ("kid", "kid"),
        ("grip", "grip"),
        ("A", "lion"),
        ("B", "fine"),
    ]:
        folder = lab / "pages" / name
        folder.mkdir(parents=True, exist_ok=True)
        runs = []
        rgba = []
        sizes = []
        distinct = Counter()
        tiles = 0
        for start in range(0, 308 if name == "grip" else 510, 15):
            unique = {}
            cells = []
            frames = []
            for f in range(start, min(start + 15, 308 if name == "grip" else 510)):
                a = load(work / path, f)
                x, y, r, b = a.getbbox()
                a = a.crop((x, y, r, b))
                if name in ("A", "B"):
                    p = row("lion", f)
                    ox, oy = int(p["x"]) - 125, int(p["y"]) - 247
                else:
                    ox = oy = 0
                digest = a.size, hashlib.sha256(a.tobytes()).digest()
                distinct[digest] += 1
                if digest not in unique:
                    unique[digest] = len(cells)
                    cells.append(a)
                frames.append((unique[digest], x, y, ox, oy, a.width, a.height))
            w = max(a.width for a in cells)
            h = max(a.height for a in cells)
            tiles += len(cells)
            page = Image.new("RGBA", (5 * w, h * ((len(cells) + 4) // 5)))
            assert max(page.size) <= 2048
            for i, p in enumerate(cells):
                page.paste(p, (i % 5 * w, i // 5 * h))
            dest = folder / f"{start // 15}.webp"
            page.save(dest, lossless=True, method=1, exact=True)
            with Image.open(dest) as check:
                assert check.convert("RGBA").tobytes() == page.tobytes()
            rgba.append(page.width * page.height * 4)
            sizes.append(dest.stat().st_size)
            runs.append((w, h, frames))
        layers[name] = {
            "unique": len(distinct),
            "cells": tiles,
            "bytes": sum(sizes),
            "pageRGBA": rgba,
            "maxWidth": max(5 * w for w, h, _ in runs),
        }
        pages[name] = runs
        print(name, tiles, len(distinct), sum(sizes), flush=True)
    (lab / "index.json").write_text(json.dumps(pages), encoding="utf8")
    for grade in ("A", "B"):
        layers[grade]["doubleBufferMiB"] = round(
            max(
                sum(
                    sum(layers[k]["pageRGBA"][i : i + 2])
                    for k in ["mom", "kid", "grip", grade]
                )
                for i in range(34)
            )
            / 2**20,
            3,
        )
    return layers


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert work.is_dir() and not work.is_relative_to(root.parents[2])
    results = audit(work)
    if "--check" not in sys.argv:
        results["layers"] = pack(work)
        (root / "review.json").write_text(
            json.dumps(results, indent=2) + "\n", encoding="utf8"
        )
