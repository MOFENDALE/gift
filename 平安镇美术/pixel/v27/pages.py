"""原生演员分片。记录每格的世界原点，裁余白不改变比例或落点。"""

import hashlib
import itertools
import json
import sys
from pathlib import Path

from film import beast, clips, load, night, root
from PIL import Image, ImageChops

sources = {
    "mom": "mom",
    "kid": "kid",
    "grip": "mom/grip",
    "elder": "elder/actor",
    "wave": "wave",
    "wave24": "wave24",
}
lengths = {
    "mom": 480,
    "kid": 480,
    "grip": 263,
    "elder": 210,
    **{k: n for k, n in clips.items() if k != "walk"},
}


def tile(work, key, f):
    if key in sources:
        p = load(work / sources[key], f)
        box = p.getbbox()
        assert box, (key, f)
        return p.crop(box), box[0], box[1]
    p, x, y, *_ = beast(work, key, f)
    return p, x, y


def pack(work, key):
    directory = root / "pages" / key
    directory.mkdir(parents=True, exist_ok=True)
    shots = []
    pages = []
    volumes = []
    sizes = []
    marks = []
    for start in range(0, lengths[key], 30):
        cells = []
        unique = {}
        for f in range(start, min(start + 30, lengths[key])):
            p, x, y = tile(work, key, f)
            assert not any(p.getchannel("A").histogram()[1:255])
            digest = hashlib.sha256(p.tobytes()).digest()
            marks.append((x, y, p.size, digest))
            if digest not in unique:
                unique[digest] = len(cells)
                cells.append(p)
            shots.append([unique[digest], x, y])
            volumes.append(p.getchannel("A").histogram()[255])
        w = max(c.width for c in cells)
        h = max(c.height for c in cells)
        sheet = Image.new("RGBA", (w * 6, h * ((len(cells) + 5) // 6)))
        for i, p in enumerate(cells):
            sheet.paste(p, (i % 6 * w, i // 6 * h))
        fn = directory / f"{start // 30}.webp"
        sheet.save(fn, lossless=True, method=1, exact=True)
        with Image.open(fn) as decoded:
            assert not ImageChops.difference(sheet, decoded.convert("RGBA")).getbbox(
                alpha_only=False
            )
        pages.append([w, h, sheet.width * sheet.height * 4])
        sizes.append(fn.stat().st_size)
    runs = []
    for mark, group in itertools.groupby(enumerate(marks), key=lambda i: i[1]):
        fs = [f for f, _ in group]
        runs.append([len(fs), fs[0], fs[-1]])
    steps = [
        (abs(v / u - 1), f + 1) for f, (u, v) in enumerate(itertools.pairwise(volumes))
    ]
    stats = [
        len(set(marks)),
        len(runs),
        max(runs),
        min(volumes),
        max(volumes),
        max(steps),
        sum(sizes),
    ]
    print(key, stats, flush=True)
    return {"p": pages, "s": shots, "stats": stats}


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert work.is_dir() and not work.is_relative_to(root.parents[2])
    fn = root / "pages.js"
    data = json.loads(fn.read_text().split("=", 1)[1]) if fn.exists() else {}
    for key in sys.argv[2:] or lengths:
        data[key] = pack(work, key)
    fn.write_text(
        "const pages=" + json.dumps(data, separators=(",", ":")) + "\n", encoding="utf8"
    )
    night(0).save(root / "pages" / "river.png")
