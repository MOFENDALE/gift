"""Interruptible exits for idle, quiet and watch. Render the gaze, ear, neck and tail on separate clocks."""

import json
import sys
from copy import deepcopy
from fractions import Fraction
from pathlib import Path

import av
import numpy as np

from stage61 import atelier60, catalog, ease

from seams.brush import repaint  # isort: skip
from driver import produce  # isort: skip

STOPS = {"idle": [44, 112, 138, 166, 194, 218], "watch": [55, 115, 143], "quiet": [190]}


def tween(source, target, f):
    if f == 0:
        return source
    if f == 10:
        return target
    p = deepcopy(source)

    def pull(a, b, start=1, end=9):
        return a + (b - a) * ease(f, start, end)

    p.face[:] = pull(source.face, target.face, 0, 9)
    p.face[4:6] = pull(source.face[4:6], target.face[4:6], 0, 5)
    p.face[3] = pull(source.face[3], target.face[3], 1, 9)
    p.ear = pull(source.ear, target.ear, 0, 7) + 3 * np.sin(np.pi * f / 10)
    p.lid = pull(source.lid, target.lid, 0, 6)
    for key in ("hip", "chest", "hem", "wag"):
        setattr(p, key, pull(getattr(source, key), getattr(target, key), 1, 10))
    p.fan = np.array(
        [
            pull(a, b, i * 0.6, 8 + 0.5 * i)
            for i, (a, b) in enumerate(zip(source.fan, target.fan))
        ]
    )
    return p


def bake(folder):
    lib = {}
    for action, points in STOPS.items():
        state = atelier60.LIB[action]["to"]
        for start in points:
            key = ("exit" if action == "idle" else action) + str(start)
            a, b = [atelier60.bake.pose(action, k) for k in (start, 0)]
            assert all(np.allclose(p, q) for (p, _), (q, _) in zip(a.feet, b.feet))
            models = [tween(a, b, i) for i in range(11)]
            lib[key] = {
                "n": 11,
                "title": "回望",
                "from": state,
                "to": state,
                "track": [catalog.track(action, p) for p in models],
            }
            frames = [
                produce.composite(
                    *(atelier60.bake.frame(action, p, 1280, bg) for bg in (0, 255))
                )[1]
                for p in models
            ]
            for id in atelier60.IDS:
                dst = folder / id / (key + ".webm")
                dst.parent.mkdir(exist_ok=True, parents=True)
                with av.open(dst, "w", "webm") as output:
                    output.flags |= av.container.Flags.bitexact.value
                    s = output.add_stream("libvpx-vp9", rate=30)
                    s.cctx.width, s.cctx.height = 960, 540
                    s.cctx.pix_fmt = "yuva420p"
                    s.cctx.thread_count = 1
                    s.cctx.gop_size = 15
                    s.cctx.bit_rate = 0
                    s.cctx.options = {
                        "crf": "20",
                        "cpu-used": "5",
                        "deadline": "realtime",
                        "auto-alt-ref": "0",
                        "lag-in-frames": "0",
                    }
                    s.metadata["alpha_mode"] = "1"
                    for i, (raw, p) in enumerate(zip(frames, models)):
                        pixels = (
                            raw if id == "red" else repaint(raw.copy(), p, id, action)
                        )
                        fr = av.VideoFrame.from_ndarray(pixels, format="rgba")
                        fr.pts, fr.time_base = i, Fraction(1, 30)
                        output.mux(s.encode(fr))
                    output.mux(s.encode())
                assert len(list(atelier60.read(dst))) == 11
            print(key, "ready", flush=True)
    (folder / "cuts.js").write_text(
        "for(const lion of Object.values(window.Daily61))Object.assign(lion,"
        + json.dumps(lib, ensure_ascii=False, separators=(",", ":"))
        + ")\n",
        "utf8",
    )


if __name__ == "__main__":
    bake(Path(sys.argv[1]))
