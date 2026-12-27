"""Stream a reproducible intermediate to the external work area only."""

import hashlib
import shutil
import sys
import time
from pathlib import Path

from render61 import raw, stage


def fingerprint(id):
    src = [Path(__file__)] + [
        stage.ROOT / f"{name}.py"
        for name in (
            "render61",
            "stage61",
            "tempo/weight",
            "train61",
            "../v58/stage",
            "../v55/body55",
            "../v56/body56",
            "wrist61",
            "girth61",
            "turn61",
            "ink61",
            "front61",
            "side61",
            "../v53/face53",
            "../v56/head56",
            "../v58/portrait/angle",
        )
    ]
    if id != "red":
        src.extend(
            stage.ROOT / f"{name}.py"
            for name in ("seams/eyes", "seams/brush", "embroidery", "ornaments61")
        )
    keys = repr(stage.CAST[id]).encode()
    return hashlib.sha256(keys + b"".join(p.read_bytes() for p in src)).hexdigest()


def shoot(id, where, split=0, workers=1, *, half=False):
    assert not where.resolve().is_relative_to(stage.ROOT.parents[2])
    where.mkdir(exist_ok=True, parents=True)
    assert shutil.disk_usage(where).free > 2 * 1024**3
    tic = time.time()
    sha = fingerprint(id) + ("-half" if half else "-whole")
    for a in range(split * 90, stage.CAST[id]["n"], workers * 90):
        end = min(a + 90, stage.CAST[id]["n"])
        name = where / f"{id}-{a}.mov"
        tag = name.with_suffix(".sha")
        if name.exists() and tag.exists() and tag.read_text() == sha:
            continue
        scratch = name.with_suffix(".part")
        stage.atelier60.reel(
            scratch, ((i, raw(id, i + (0.5 if half else 0))) for i in range(a, end))
        )
        scratch.replace(name)
        tag.write_text(sha)
        print(id, end, "%.1f s" % (time.time() - tic), flush=True)


if __name__ == "__main__":
    for key in sys.argv[2:]:
        shoot(key, Path(sys.argv[1]))
