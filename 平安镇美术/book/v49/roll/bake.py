"""Stream one pair of matched frames at a time, no intermediate stills."""

import os
import subprocess
import sys
from pathlib import Path

from turn49 import N, frames


def render(folder):
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        "1920x2160",
        "-pix_fmt",
        "rgb24",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-filter_threads",
        "1",
    ]
    for name, y in [("bare", 0), ("roll", 1080)]:
        cmd += [
            "-map",
            "0:v",
            "-vf",
            f"crop=1920:1080:0:{y}",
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
            str(folder / (name + ".mp4")),
        ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for f in range(N):
            for im in frames(f):
                assert im.shape == (1080, 1920, 3) and im.dtype == "uint8"
                proc.stdin.write(im)
            if f % 15 == 0:
                print(f, flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("encoding failed")


if __name__ == "__main__":
    render(Path(sys.argv[1]))
