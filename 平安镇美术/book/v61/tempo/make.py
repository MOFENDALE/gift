"""Rebuild 30 and 60 fps from one performance, with an independent drawing at each half beat."""

import argparse
import json
from pathlib import Path

import numpy as np
import shoot
import stage61 as stage

import finish61  # isort: skip
import verify61  # isort: skip
from render61 import paint  # isort: skip
from tempo import mux  # isort: skip


def frames(lion, base):
    # The MOVs store indices, not presentation times. Each pair is one beat.
    even = finish61.proof(lion, base / "rush")
    odd = finish61.proof(lion, base / "half")
    last = None
    for (f, a), (j, b) in zip(even, odd, strict=True):
        assert f == j
        for t, image in ((f, a), (f + 0.5, b)):
            pixels = paint(lion, t, image)
            if t != f:
                assert verify61.connected(pixels[:, :, 3], stage.pose(lion, t)), (
                    lion,
                    t,
                )
            assert last is None or not np.array_equal(last, pixels), (lion, t)
            last = pixels
            yield pixels


def capture(lion, base):
    for directory, half in (("rush", False), ("half", True)):
        shoot.shoot(lion, base / directory, half=half)


def finish(lion, base):
    # Never combine material made with different brushes or scores.
    sha = shoot.fingerprint(lion)
    for folder, tag in (("rush", "-whole"), ("half", "-half")):
        for start in range(0, stage.CAST[lion]["n"], 90):
            assert (base / folder / f"{lion}-{start}.sha").read_text() == sha + tag
    rush, out = base / "rush", base / "out" / lion
    verify61.review(lion, rush)
    finish61.compose(lion, rush, out)
    finish61.check(lion, rush, out)
    movie = out / "60.webm"
    mux.encode(movie, lion, frames(lion, base))
    mux.check(movie, lion)


def publish_tracks(base):
    tracks = {}
    for lion in stage.CAST:
        poses, prints = stage.build(lion)
        all_poses, all_prints = stage.build(lion, 2)
        assert len(all_poses) == 2 * len(poses) and prints == all_prints
        for i, p in enumerate(poses):
            q = all_poses[2 * i]
            for name in (
                "hip",
                "chest",
                "face",
                "turn",
                "lid",
                "scale",
                "fan",
                "ear",
                "grip",
            ):
                assert np.allclose(
                    getattr(p, name), getattr(q, name), rtol=0, atol=1e-10
                ), (lion, i, name)
        feet = np.array(
            [stage.info(lion, i / 2)["feet"] for i in range(len(all_poses))]
        )
        planted = feet[:, :, 2] == 0
        delta = np.diff(feet[:, :, :2], axis=0)[planted[:-1] & planted[1:]]
        assert np.abs(delta).max() < 1e-8
        rows = stage.tracks(lion, 2)["track"]
        visibility = np.array([r[4] for r in rows])[:, :, 4]
        assert np.abs(np.diff(visibility, axis=0)).max() <= 0.110001
        tracks[lion] = rows
    (base / "tracks.js").write_text(
        "window.Tempo61=" + json.dumps(tracks, separators=(",", ":")) + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("step", choices=("capture", "finish", "tracks"))
    parser.add_argument("lions", nargs="*")
    args = parser.parse_args()
    base = args.folder.resolve()
    assert not base.is_relative_to(stage.ROOT.parents[2])
    base.mkdir(exist_ok=True, parents=True)
    if args.step == "tracks":
        publish_tracks(base)
    else:
        for key in args.lions or stage.CAST:
            assert key in stage.CAST
            (capture if args.step == "capture" else finish)(key, base)
