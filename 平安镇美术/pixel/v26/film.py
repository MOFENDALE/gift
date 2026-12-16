"""24 fps 试演。逐帧读回、足印和合握校验。输入与母帧只写外部工作区。"""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from acting import bridge, idle, walk, wave
from scenes import door
from stage import root, shadow, tint

clips = {"idle": 96, "wave": 96, "pair": 120, "gate": 96}


def render(key, f, work):
    if key in ("wave", "idle"):
        p = (wave if key == "wave" else idle)(f)
        assert p.getbbox()[3] == 240
        a = Image.new("RGB", (480, 270), "#383248")
        tint(a, 222, 125, 250, 223, (37, 30, 18))
        shadow(a, 224, 255, 54)
        a.paste(p, (104, 15), p)
        return a.resize((960, 540), 0), p
    if key == "pair":
        with Image.open(work / "kid" / f"{f:03}.png") as k:
            a, g = bridge(f, k, with_layer=True)
            x, _ = walk(f)
        alpha = g.getchannel("A")
        ImageDraw.floodfill(alpha, (x, 255), 0)
        assert alpha.getbbox() is None, (key, f, alpha.getbbox())
        return a, g
    with Image.open(work / "gate" / f"{f:03}.png") as p:
        return door(f, p), p.copy()


def proof(key, work):
    out = work / key if key != "gate" else work / "front"
    out.mkdir(exist_ok=True)
    path = root / "film"
    path.mkdir(exist_ok=True)
    dest = work / (key + ".mp4")
    ff = os.environ.get("FFMPEG", "ffmpeg")
    seen = set()
    feet = set()
    with subprocess.Popen(
        [
            ff,
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-s",
            "960x540",
            "-pix_fmt",
            "rgb24",
            "-r",
            "24",
            "-i",
            "-",
            "-vf",
            "scale=1920:1080:flags=neighbor",
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-preset",
            "veryfast",
            "-crf",
            "12",
            "-g",
            "12",
            "-bf",
            "0",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        stdin=subprocess.PIPE,
    ) as video:
        try:
            for f in range(clips[key]):
                a, layer = render(key, f, work)
                if key == "pair":
                    x, p = walk(f)
                    supported = {(x + j, y) for (j, y, _), ground in zip(p, (235, 239)) if y == ground}
                    assert not f or supported & feet, (f, feet, supported)
                    feet = supported
                seen.add(hashlib.sha256(layer.tobytes()).digest())
                a.save(out / f"{f:03}.png", compress_level=1)
                video.stdin.write(a.tobytes())
        finally:
            video.stdin.close()
    assert video.returncode == 0
    hashes = subprocess.check_output([ff, "-v", "error", "-i", str(dest), "-f", "framemd5", "-"])
    assert len([r for r in hashes.splitlines() if r.startswith(b"0,")]) == clips[key]

    shutil.copyfile(dest, path / dest.name)
    print(key, len(seen), "unique layers /", clips[key], dest.stat().st_size, flush=True)


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert work.is_dir() and not work.is_relative_to(root.parents[2])
    for key in sys.argv[2:] or clips:
        if key not in clips:
            raise ValueError(key)
        proof(key, work)
