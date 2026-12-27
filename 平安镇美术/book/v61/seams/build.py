"""Repaint affected V58 frames, reuse complete untouched V60 GOPs and all original alpha."""

import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import av
import numpy as np

from brush import BASE, LIB, bake, correct, original, repaint  # isort: skip
from atelier60 import encode, read  # isort: skip

FACE = ("turn", "square", "halt", "watch")
CHOICES = {
    "black": (*FACE, "chase"),
    "gold": FACE,
    "white": FACE,
    "jade": FACE,
    "pink": FACE,
}
SIDE = "matroska_block_additional"


def packets(container):
    return (p for p in container.demux(video=0) if p.dts is not None)


def repaint_groups(lion, key, groups):
    for i, (frame, alpha) in enumerate(original(key)):
        if i // 15 in groups:
            yield (
                repaint(frame.to_ndarray(format="rgba"), bake.pose(key, i), lion, key),
                alpha,
            )


def splice(source, patch, dest, groups):
    with (
        av.open(source) as old,
        av.open(patch) as new,
        av.open(dest, "w", format="webm") as out,
    ):
        out.flags |= av.container.Flags.bitexact.value
        stream = out.add_stream_from_template(old.streams.video[0])
        stream.metadata["alpha_mode"] = "1"
        changes = packets(new)
        for f, base in enumerate(packets(old)):
            pkt = next(changes) if f // 15 in groups else base
            assert pkt.is_keyframe == base.is_keyframe == (f % 15 == 0), f
            pkt.stream = stream
            pkt.time_base, pkt.pts, pkt.dts, pkt.duration = (
                base.time_base,
                base.pts,
                base.dts,
                base.duration,
            )
            out.mux(pkt)
        assert next(changes, None) is None


def check(source, dest, groups, n):
    with av.open(source) as old, av.open(dest) as new:
        assert len(new.streams) == 1 and new.streams.video[0].average_rate == 30
        for f, (a, b) in enumerate(zip(packets(old), packets(new), strict=True)):
            assert (
                a.pts == b.pts
                and a.time_base == b.time_base
                and a.is_keyframe == b.is_keyframe == (f % 15 == 0)
            )
            assert b.has_sidedata(SIDE) and bytes(a.get_sidedata(SIDE)) == bytes(
                b.get_sidedata(SIDE)
            ), f
            if f // 15 not in groups:
                assert bytes(a) == bytes(b), f
        assert f + 1 == n
    for f, (a, b) in enumerate(zip(read(source), read(dest), strict=True)):
        assert (b.width, b.height) == (960, 540) and round(30 * b.time) == f
        assert np.array_equal(np.asarray(a.planes[3]), np.asarray(b.planes[3])), f
    assert f + 1 == n


def build(out, lion, key, verify):
    source = BASE.parent / "v60/films" / lion / (key + ".webm")
    dest = out / lion / source.name
    n = LIB[key]["n"]
    changed = [i for i in range(n) if correct(bake.pose(key, i))]
    groups = {i // 15 for i in changed}
    assert groups
    # Preserve the original VP9 warm-up for the small glint. Starting at F030
    # changes quantisation across the whole frame during the return at F085.
    if lion == "pink" and key == "watch":
        groups.update(range(min(groups)))
    if not verify:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=dest.parent) as tmp:
            patch = Path(tmp) / "parts.webm"
            joined = Path(tmp) / "joined.webm"
            encode(patch, repaint_groups(lion, key, groups))
            splice(source, patch, joined, groups)
            check(source, joined, groups, n)
            joined.replace(dest)
    else:
        check(source, dest, groups, n)
    print(
        lion,
        key,
        n,
        len(changed),
        sorted(groups),
        dest.stat().st_size,
        sha256(dest.read_bytes()).hexdigest()[:12],
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--lions", nargs="+", choices=CHOICES, default=list(CHOICES))
    parser.add_argument("--keys", nargs="+", choices=CHOICES["black"])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for lion in args.lions:
        for key in CHOICES[lion]:
            if not args.keys or key in args.keys:
                build(args.out, lion, key, args.check)
