"""Produce warm-paper and transparent masters into a separate work directory."""

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from clock56 import refine
from festival import N, head56, layer, produce, screen, sight
from letter56 import pin, placement


def frames(t):
    return produce.composite(layer(t, 1920, 0, "film"), layer(t, 1920, 255, "film"))


def tracks(out):
    anchors, scales = [], []
    for t in range(N):
        p = sight(t)
        x, y, r = head56.anchor(p)
        anchors.append([*screen([x, y], p.scale), r])
        scales.append(p.scale)
        if 322 <= t <= 478:
            assert np.allclose(placement(t)[0], pin(t))
    (out / "show.js").write_text(
        "window.LionTracks.greet="
        + json.dumps(np.round(anchors, 3).tolist(), separators=(",", ":"))
        + "\n"
        + "window.GreetScale="
        + json.dumps(np.round(scales, 6).tolist(), separators=(",", ":"))
        + "\n",
        "utf8",
    )


def render(out):
    (out / "mobile").mkdir(parents=True, exist_ok=True)
    hd = produce.encoder(out / "paper.mp4")
    web = produce.encoder(out / "actor.webm")
    try:
        for t, (paper, rgba) in enumerate(produce.stream(frames, range(N))):
            hd.stdin.write(paper)
            web.stdin.write(rgba)
            if t == 0:
                Image.fromarray(rgba).save(out / "mobile/greet.webp", quality=94)
            if not t % 30:
                print(t, flush=True)
    finally:
        hd.stdin.close()
        web.stdin.close()
        status = hd.wait(), web.wait()
        if any(status):
            raise RuntimeError(status)
    tracks(out)


def mux(out):
    for base, comp in [
        ("paper.mp4", "greet.mp4"),
        ("actor.webm", "mobile/greet.webm"),
    ]:
        subprocess.run(
            [
                os.environ.get("FFMPEG", "ffmpeg"),
                "-v",
                "error",
                "-y",
                "-i",
                out / base,
                "-i",
                Path(__file__).resolve().parents[1] / "v55" / comp,
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:v",
                "copy",
                "-c:a",
                "copy",
                *(["-movflags", "+faststart"] if comp.endswith(".mp4") else []),
                out / comp,
            ],
            check=True,
        )

    refine(out / "mobile/greet.webm")


if __name__ == "__main__":
    work = Path(sys.argv[1])
    if len(sys.argv) == 2:
        render(work)
    mux(work)
