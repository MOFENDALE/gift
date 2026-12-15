"""Read committed files. Supply the temporary work directory to compare against every original cel too."""

from pathlib import Path
import os, sys, hashlib, json, subprocess
from PIL import Image

here = Path(__file__).resolve().parent
out = here / "film"
shots = json.loads((out / "shots.js").read_text("utf8").split("=", 1)[1].strip(";\n "))
if len(sys.argv) > 1:
    from cut import scene, sample, load

for name, (_, count, marks) in shots.items():
    folder = out / name
    hashes = (folder / "frames.sha256").read_text().splitlines()
    assert len(hashes) == count and marks[0] == 0 and marks[-1] == count - 1
    assert len(list(folder.glob("*.webp"))) == count // 6
    bg = Image.open(folder / "base.png").convert("RGB")
    assert bg.size == (960, 540)
    pixels = []
    for j in range(0, count, 6):
        with Image.open(folder / f"{j // 6:02}.webp") as page:
            assert page.size == (1920, 1620)
            for i in range(6):
                f = j + i
                x = i % 2 * 960
                y = i // 2 * 540
                part = page.crop((x, y, x + 960, y + 540))
                im = bg.copy()
                im.paste(part, (0, 0), part)
                assert hashes[f] == f"{hashlib.sha256(im.tobytes()).hexdigest()}  {f:03}", (name, f)
                if len(sys.argv) > 1:
                    assert scene(name, f).tobytes() == im.tobytes(), (name, f)
                if name in ("pair", "door"):
                    box = (624, 168, 946, 458) if name == "pair" else (65, 166, 430, 479)
                    pixels.append(hashlib.sha256(im.crop(box).tobytes()).digest())
    if pixels:
        begin = 62 if name == "pair" else 88
        end = 135 if name == "pair" else 120
        if len(sys.argv) > 1:
            actor = "cub" if name == "pair" else "cubdoor"
            poses = [hashlib.sha256(load(actor, f).tobytes()).digest() for f in range(begin, end)]
            print(name, "old frozen interval, distinct actor cels", len(set(poses)), len(poses))
            assert len(set(poses)) > 1 and poses[102 - begin] != poses[117 - begin]
        assert pixels[begin] != pixels[102] and pixels[102] != pixels[117]
    ff = os.environ.get("FFMPEG", "ffmpeg")
    data = subprocess.check_output(
        [ff, "-v", "error", "-xerror", "-i", out / f"{name}.mp4", "-map", "0:v:0", "-f", "framemd5", "-"]
    )
    assert b"#dimensions 0: 1920x1080" in data and b"#tb 0: 1/30" in data
    rows = [r.split(b",") for r in data.splitlines() if r.startswith(b"0,")]
    assert [int(r[2]) for r in rows] == list(range(count)) and all(int(r[3]) == 1 for r in rows)
    print(name, count, "mux and lossless OK")
for w in [480, 720, 960]:
    base = Image.open(out / f"{w}.png").convert("RGB")
    assert base.size == (w, w * 9 // 16)
    for f in range(96, 120):
        with Image.open(out / f"{w}-{f}.webp") as part:
            assert part.size == base.size
            im = base.copy()
            im.paste(part, (0, 0), part)
            if len(sys.argv) > 1:
                assert sample(w, f).tobytes() == im.tobytes(), (w, f)
print("72 samples OK")
