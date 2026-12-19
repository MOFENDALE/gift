"""05 · Compose from the same RGB frame for the art plates and the movie."""

import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from roll import N, frame

STILLS = {0: "flank", 55: "mid", 164: "up"}


def render(folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "art").mkdir(exist_ok=True)
    target = folder / "05.mp4"
    ffmpeg = os.environ.get("FFMPEG", "ffmpeg")
    cmd = [
        ffmpeg,
        "-v",
        "error",
        "-y",
        "-filter_threads",
        "1",
        "-f",
        "rawvideo",
        "-s",
        "1920x1080",
        "-pix_fmt",
        "rgb24",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-g",
        "15",
        "-sc_threshold",
        "0",
        "-bf",
        "0",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(target),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for f in range(N):
            rgb = frame(f, 1920)
            assert rgb.shape == (1080, 1920, 3) and rgb.dtype == np.uint8
            if f in STILLS:
                Image.fromarray(rgb).save(folder / "art" / f"{STILLS[f]}.png")
            if f % 15 == 0:
                print(f, flush=True)
            proc.stdin.write(rgb.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Encoding failed")


if __name__ == "__main__":
    render(sys.argv[1])
