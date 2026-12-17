"""Pack the locked actor, without touching the WeChat atlas."""

import csv
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
out = ROOT / "reel"
out.mkdir(exist_ok=True)
with (ROOT / "lion/track.csv").open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 480
track = []
for i, row in enumerate(rows):
    assert int(row["frame"]) == i
    values = [
        int(float(row[k])) if row[k] else None
        for k in ["root", "near", "far", "hind", "back", "rise", "knotX", "knotY"]
    ]
    track.append(values)
    im = Image.open(Path(sys.argv[1]) / "lion" / f"{i:03}.png").convert("RGBA")
    assert im.size == (192, 192) and im.getbbox()
    n = i % 60
    if not n:
        sheet = Image.new("RGBA", (1920, 1152))
    sheet.paste(im, (n % 10 * 192, n // 10 * 192))
    if n == 59:
        file = out / f"{i // 60}.webp"
        sheet.save(file, lossless=True, method=3)
        assert (
            Image.open(file).getchannel("A").tobytes()
            == sheet.getchannel("A").tobytes()
        )
(out / "track.js").write_text(
    "const score = " + json.dumps(track, separators=(",", ":")) + "\n", encoding="utf8"
)
