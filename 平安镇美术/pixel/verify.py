"""只读入库文件。逐帧核对两档成片与无损片场，检查首尾、曝光长度和落掌。"""

import csv, hashlib, json, os, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

here = Path(__file__).resolve().parent
film = here / "film"
ff = os.environ.get("FFMPEG", "ffmpeg")


def cell(sheet, i):
    x = i % 10 * 480
    y = i // 10 * 270
    return sheet.crop((x, y, x + 480, y + 270))


for name, count in [("lion", 240), ("door", 120), ("pair", 135), ("turn", 96), ("face", 60)]:
    data = json.loads((film / f"{name}.js").read_text().strip().split("=", 1)[1].rstrip(";"))
    fg, ac = data["layers"]
    assert len(fg) == len(ac) == count
    bg = Image.open(film / f"{name}.png").convert("RGBA")
    assert bg.size == (480, 270)
    layer, solo = [Image.open(film / f"{name}-{tag}.webp").convert("RGBA") for tag in ("scene", "actor")]
    assert {n for n, total in enumerate(solo.getchannel("A").histogram()) if total} == {0, 255}
    expected = []
    support = []
    for f in range(count):
        a = cell(solo, ac[f])
        assert a.getbbox() and a.getbbox()[2] <= 480
        if name == "lion" and f >= 146:
            support.append(a.getchannel("A").crop((161, 238, 202, 239)).tobytes())
        expected.append(
            np.asarray(Image.alpha_composite(bg, cell(layer, fg[f])).convert("RGB"), dtype="int16")
        )
    if name == "lion":
        assert len(set(support)) == 1 and support[0] == bytes(9) + b"\xff" * 26 + bytes(6)
        with (here / "lion/exposure.csv").open() as fh:
            rows = list(csv.DictReader(fh))
        assert sum(int(t["hold"]) for t in rows) == count
        assert all(
            ac[int(t["frame"]) + j] == ac[int(t["frame"])] for t in rows for j in range(int(t["hold"]))
        )
    hashes = []
    for suffix, fps in [("", 30), ("-half", 15)]:
        video = film / (name + suffix + ".mp4")
        cmd = [
            ff,
            "-hide_banner",
            "-nostats",
            "-i",
            str(video),
            "-vf",
            "scale=480:270:flags=area",
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
        h = hashlib.sha256()
        diff = []
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as p:
            for f, exp in enumerate(expected):
                raw = p.stdout.read(480 * 270 * 3)
                h.update(raw)
                actual = np.frombuffer(raw, np.uint8).reshape(270, 480, 3)
                diff.append(float(np.abs(actual - exp).mean()))
            assert not p.stdout.read(1)
            log = p.stderr.read().decode("utf8", "replace")
            assert p.wait() == 0, log
        assert "1920x1080" in log and f"{fps} fps" in log and f"Duration: 00:00:{count / fps:05.2f}" in log, (
            log
        )
        hashes.append(h.digest())
        assert max(diff) < 8, (name, max(diff))
    assert hashes[0] == hashes[1]
    print(name, count, len(set(ac)), len(set(fg)), f"MAE max {max(diff):.2f}")
