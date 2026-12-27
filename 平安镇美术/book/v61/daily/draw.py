"""Repaint from contact poses directly into silent VP9 + alpha, one worker."""

import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path
from types import FunctionType, SimpleNamespace

import numpy as np
from encode import encode as write_frames

from acting import ROOT, TAKES, pose, track  # isort: skip
from atelier60 import IDS
from chart import key
from costume import paint
from drive import ease
from driver import body56, produce
from omens import pin
from rest58 import layer as original_layer

sys.path.insert(1, str(ROOT))
from embroidery import paint as paint_pink  # isort: skip
import girth61  # isort: skip
import silk  # isort: skip
from seams.eyes import daily as tint  # isort: skip

# Change only this layer's torso. In particular keep the sleeve, head and
# returning wrist in the order used to calculate the ear-band occlusion.
layer = FunctionType(
    original_layer.__code__,
    dict(
        original_layer.__globals__,
        body56=SimpleNamespace(legs=body56.legs, trunk=girth61.trunk),
    ),
    argdefs=original_layer.__defaults__,
)
layer, paint, paint_pink = map(silk.bind, (layer, paint, paint_pink))


@lru_cache(maxsize=1)
def sequence(lion, name):
    poses = [pose(lion, name, f) for f in range(TAKES[name][lion]["n"])]
    girth61.prepare(lion, poses, 1)
    return silk.prepare(lion, name, poses)


def frame(lion, name, f):
    if f < 0:
        raise IndexError((lion, name, f))
    p = sequence(lion, name)[f]
    black, white = (layer(np.full((720, 1280, 3), bg, np.uint8), p) for bg in (0, 255))
    actor = produce.composite(black, white)[1]
    if lion != "red":
        # Preserve the umber penumbra. The belly and foot shadows overlap
        # here and can otherwise cross the costume painter's alpha cut.
        floor = actor[405:]
        raw = floor.copy()
        dress = paint_pink if lion == "pink" else paint
        tint(actor, p, lion, "wash" if p.wipe else name, dress)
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
    frames = (frame(lion, name, f) for f in range(TAKES[name][lion]["n"]))
    write_frames(dest, frames, 17 if lion == "jade" else 23)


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
