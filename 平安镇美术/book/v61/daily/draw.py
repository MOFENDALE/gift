"""Repaint from contact poses directly into silent VP9 + alpha, one worker."""

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

import av
import numpy as np

from acting import ROOT, TAKES, pose, track  # isort: skip
from atelier60 import IDS
from chart import key
from costume import paint
from drive import ease
from driver import produce
from omens import pin
from rest58 import layer

sys.path.insert(1, str(ROOT))
from embroidery import paint as paint_pink  # isort: skip


def frame(lion, name, f):
    p = pose(lion, name, f)
    black, white = (layer(np.full((720, 1280, 3), bg, np.uint8), p) for bg in (0, 255))
    actor = produce.composite(black, white)[1]
    if lion != "red":
        # Preserve the umber penumbra. The belly and foot shadows overlap
        # here and can otherwise cross the costume painter's alpha cut.
        floor = actor[405:]
        raw = floor.copy()
        dress = paint_pink if lion == "pink" else paint
        dress(actor, p, lion, "wash" if p.wipe else name)
        shadow = raw[:, :, 3] < 160
        floor[shadow] = raw[shadow]
    if name == "tap" and lion == "jade":
        # The leaf passes behind the descending toes, then skitters out.
        x, y, angle = key(
            f,
            (0, 915, 232, -30),
            (9, 991, 209, 11),
            (21, 968, 403, 115),
            (32, 920, 519, 178),
            (41, 818, 610, 230),
            (46, 788, 629, 207),
            (52, 851, 644, 182),
            (60, 991, 544, 84),
            (75, 986, 253, -76),
            (85, 936, 170, -143),
        )
        pin(
            actor,
            "leaf",
            x,
            y,
            88,
            angle,
            ease(f / 7) * ease((85 - f) / 13),
            0.61 + 0.39 * np.cos(0.121 * f) ** 2,
            behind=True,
        )
    if name == "tap" and lion == "pink":
        # Let the palm support the blossom before the return flick releases it.
        x, y, angle = key(
            f,
            (0, 943, 118, 0),
            (12, 987, 188, 64),
            (25, 994, 330, 123),
            (35, 886, 408, 164),
            (42, 818, 451, 195),
            (49, 814, 426, 208),
            (55, 816, 439, 214),
            (60, 818, 392, 204),
            (67, 948, 239, 161),
            (78, 961, 252, 54),
            (92, 935, 471, -72),
        )
        pin(
            actor,
            "flower",
            x,
            y,
            64,
            angle,
            ease(f / 9) * ease((92 - f) / 16),
            0.88 + 0.12 * np.cos(0.14 * f),
        )
    return actor


def encode(dest, lion, name):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with av.open(dest, "w", format="webm") as out:
        out.flags |= av.container.Flags.bitexact.value
        s = out.add_stream("libvpx-vp9", rate=30)
        s.cctx.width, s.cctx.height = 960, 540
        s.cctx.pix_fmt = "yuva420p"
        s.cctx.thread_count = 1
        s.cctx.gop_size = 15
        s.cctx.bit_rate = 0
        s.cctx.options = {
            "crf": "17" if lion == "jade" else "23",
            "cpu-used": "5",
            "deadline": "realtime",
            "auto-alt-ref": "0",
            "lag-in-frames": "0",
        }
        s.metadata["alpha_mode"] = "1"
        for f in range(TAKES[name][lion]["n"]):
            rgb = frame(lion, name, f)
            if rgb[[0, -1], :, 3].max() > 12 or rgb[:, [0, -1], 3].max() > 12:
                raise AssertionError((lion, name, f, "edge"))
            packet = av.VideoFrame.from_ndarray(rgb, format="rgba")
            packet.pts, packet.time_base = f, Fraction(1, 30)
            out.mux(s.encode(packet))
            if f % 30 == 0:
                print(lion, name, f, flush=True)
        out.mux(s.encode())


def metadata(folder):
    data = {lion: {} for lion in IDS}
    for lion in IDS:
        for name, group in TAKES.items():
            if (folder / lion / (name + ".webm")).is_file():
                take = group[lion]
                n = take["n"]
                data[lion][name] = {
                    "n": n,
                    "title": take["title"],
                    "from": "stand",
                    "to": "stand",
                    "track": [track(pose(lion, name, f)) for f in range(n)],
                }
    return (
        "window.Daily61="
        + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("name", choices=(*TAKES, "data"))
    parser.add_argument("lions", nargs="*")
    args = parser.parse_args()
    if not set(args.lions) <= set(IDS):
        parser.error("Unknown lion")
    if args.name == "data":
        (args.out / "data.js").write_text(metadata(ROOT / "films"), encoding="utf8")
    else:
        for lion in args.lions or IDS:
            encode(args.out / lion / (args.name + ".webm"), lion, args.name)
