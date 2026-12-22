"""V5.6 companion WebMs. Render only the mobile layers into the directory supplied."""

import argparse
from copy import copy
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

import score  # isort: skip
import eyes
import produce
import tail

import body56

END = score.pose(score.N - 1)
NAMES = ("idle", "bridge", "tap", "pet", "release", "gift", "return")


def sequences():
    # Keep the existing seven-frame exits and the exact per-frame plum anchors.
    with TemporaryDirectory() as tmp:
        clips = produce.scores(Path(tmp))
        if (Path(tmp) / "tracks.js").read_text("utf8") != (
            produce.BASE / "tracks.js"
        ).read_text("utf8"):
            raise ValueError("V5.4 ribbon tracks or bridge cuts changed")
    return {k: clips[k] for k in NAMES}


def standing(source):
    p = copy(source)
    p.t = 0
    p.phase, p.turn, p.load = END.phase, END.turn, END.load
    p.ground, p.scale = END.ground, END.scale
    p.hem += END.hem
    return p


def layer(p, width, bg):
    img = np.full((width * 9 // 16, width, 3), bg, np.uint8)
    # Continue the final ground and contact shadows, including the offset hind paw.
    shadow = produce.movie.paint.shadow
    shadow(img, (p.hip[0] + p.chest[0]) / 2, 609, 308, 45, 0.17)
    for pt, _ in p.feet:
        shadow(img, pt[0], pt[1], 72, 13, 0.38)
    tail.brush(img, p)
    for i in (0, 1, 2):
        body56.legs(img, p, i)
    body56.trunk(img, p)
    body56.legs(img, p, 3)
    eyes.face(img, p)
    return img


def mobile(source):
    p = standing(source)
    return produce.composite(layer(p, 1920, 0), layer(p, 1920, 255))[1]


def bake(out, name, seq):
    gop = 7 if name in ("bridge", "release") else 15
    web = produce.encoder(out / (name + ".webm"), gop)
    intro = None
    try:
        if name == "idle":
            intro = produce.encoder(out / "intro.webm")
        for i, rgba in enumerate(produce.stream(mobile, seq)):
            web.stdin.write(rgba)
            if intro and i < 90:
                intro.stdin.write(rgba)
                if not i:
                    Image.fromarray(rgba).save(out / "idle.webp", quality=94)
            if i % 60 == 0:
                print(name, i, flush=True)
    finally:
        for proc in (web, intro):
            if proc:
                proc.stdin.close()
        statuses = [proc.wait() for proc in (web, intro) if proc]
        if any(statuses):
            raise RuntimeError(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mobile", type=Path)
    parser.add_argument(
        "names", nargs="*", help="default all, idle includes intro and idle.webp"
    )
    args = parser.parse_args()
    names = args.names or NAMES
    if not set(names) <= set(NAMES):
        parser.error("choose from " + ", ".join(NAMES))
    args.mobile.mkdir(parents=True, exist_ok=True)
    clips = sequences()
    for name in names:
        bake(args.mobile, name, clips[name])
