"""Stream a reproducible intermediate to the external work area only."""

import hashlib
import shutil
import sys
import time
from pathlib import Path

from render61 import raw, stage


def fingerprint(id):
    src = [Path(__file__), stage.ROOT / "render61.py", stage.ROOT / "stage61.py"]
    src.append(stage.ROOT.parent / "v56/head56.py")
    if id != "red":
        src.append(stage.ROOT / ("embroidery.py" if id == "pink" else "seams/brush.py"))
    keys = repr(stage.CAST[id]).encode()
    return hashlib.sha256(keys + b"".join(p.read_bytes() for p in src)).hexdigest()


def shoot(id, where, split=0, workers=1):
    assert not where.resolve().is_relative_to(stage.ROOT.parents[2])
    where.mkdir(exist_ok=True, parents=True)
    assert shutil.disk_usage(where).free > 2 * 1024**3
    tic = time.time()
    sha = fingerprint(id)
    for a in range(split * 90, stage.CAST[id]["n"], workers * 90):
        end = min(a + 90, stage.CAST[id]["n"])
        name = where / f"{id}-{a}.mov"
        tag = name.with_suffix(".sha")
        if name.exists() and tag.exists() and tag.read_text() == sha:
            continue
        scratch = name.with_suffix(".part")
        stage.atelier60.reel(scratch, ((i, raw(id, i)) for i in range(a, end)))
        scratch.replace(name)
        tag.write_text(sha)
        print(id, end, "%.1f s" % (time.time() - tic), flush=True)


if __name__ == "__main__":
    for key in sys.argv[2:]:
        shoot(key, Path(sys.argv[1]))
