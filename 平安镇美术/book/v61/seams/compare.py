"""Compare real transparent masters. Produce cropped movie, stills and per-cut deltas."""

import argparse
import csv
import json
import sys
from itertools import islice
from pathlib import Path

import av
import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audit"))
from scan import difference, read, thumb  # isort:skip
from windows import paper  # isort:skip

# The last row follows the two rapid turns, not the slower landing.
PROBES = [
    ("approach", range(93, 102)),
    ("turn", range(44)),
    ("square", range(10, 63)),
    ("watch", range(96)),
    ("chase", range(22, 41)),
    ("chase", range(87, 99)),
    ("chase", range(132, 144)),
    ("chase", range(170, 181)),
    ("halt", range(10, 70)),
    ("watch", range(8)),
]
CROSS = [
    ("approach", 101, "turn", 0),
    ("square", 62, "watch", 0),
    ("halt", 69, "watch", 0),
    ("watch", 32, "watch", 33),
    ("watch", 85, "watch", 86),
    ("turn", 68, "dash", 0),
    *(("chase", i - 1, "chase", i) for i in [31, 94, 138, 176]),
]


def images(row, frames):
    return islice(read(row["src"], row["n"]), frames.start, frames.stop)


def crop(pic, track):
    x, y = (
        min(limit - 340, max(0, round(v * 0.75) - 170))
        for v, limit in zip(track, (960, 540))
    )
    return paper(pic[y : y + 340, x : x + 340])


def movie(old, new, out):
    assert all(old[k]["track"] == new[k]["track"] for k, _ in PROBES)
    with av.open(out, "w") as dest:
        track = dest.add_stream("libx264", rate=30)
        track.cctx.width, track.cctx.height = 680, 368
        track.cctx.pix_fmt = "yuv420p"
        track.codec_context.thread_count = 1
        track.cctx.options = {"crf": "16", "preset": "veryfast", "bf": "0"}
        i = 0
        for repeat in [1, 2]:
            for k, fs in PROBES:
                for f, a, b in zip(
                    fs, images(old[k], fs), images(new[k], fs), strict=True
                ):
                    row = old[k]["track"][f]
                    rgb = np.full((368, 680, 3), (27, 29, 45), np.uint8)
                    rgb[28:] = np.hstack([crop(pic, row) for pic in (a, b)])
                    for j in range(2):
                        cv.putText(
                            rgb,
                            f"V6.{j}   {k}   F{f:03d}   {1 / repeat:g}x",
                            (12 + j * 340, 19),
                            cv.FONT_HERSHEY_SIMPLEX,
                            0.55,
                            (255, 235, 188),
                            1,
                            cv.LINE_AA,
                        )
                    for _ in range(repeat):
                        v = av.VideoFrame.from_ndarray(rgb, format="rgb24")
                        v.pts = i
                        dest.mux(track.encode(v))
                        i += 1
        dest.mux(track.encode())
    with av.open(out) as check:
        check.streams.video[0].codec_context.thread_count = 1
        assert sum(1 for _ in check.decode(video=0)) == i
    print("decoded", i)


def pairs(lion, old, new, writer):
    needed = {(k, f) for a, b, c, d in CROSS for k, f in [(a, b), (c, d)]}

    def shots(lib):
        samples = {}
        for k in sorted({k for k, _ in needed}):
            fs = [i for x, i in needed if k == x]
            for i, p in enumerate(images(lib[k], range(max(fs) + 1))):
                if i in fs:
                    samples[k, i] = thumb(p), crop(p, lib[k]["track"][i])
        return samples

    a, b = shots(old), shots(new)
    for k, _ in needed:
        assert old[k]["track"] == new[k]["track"], (lion, k)
    for k, f, m, g in CROSS:
        row = [lion, k, f, m, g]
        for lib in (a, b):
            row.extend(difference(lib[k, f][0], lib[m, g][0])[:2])
            delta = cv.absdiff(lib[k, f][1], lib[m, g][1])
            row.append(int((delta.max(axis=2) > 40).sum()))
        writer.writerow(row)
        if k in ("approach", "square", "halt", "watch"):
            assert row[8] < row[5] and row[10] < row[7], row
        elif k == "turn" or (k == "chase" and lion != "black"):
            assert row[5:8] == row[8:11], row
    return np.hstack(
        [
            lib[k, f][1]
            for lib, k, f in [
                (a, "approach", 101),
                (a, "turn", 0),
                (b, "turn", 0),
                (a, "watch", 33),
                (b, "watch", 33),
            ]
        ]
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--movie", action="store_true")
    args = parser.parse_args()
    old, new = (json.loads(f.read_text("utf8")) for f in (args.old, args.new))
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "contacts.csv").open("w", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(
            [
                "lion",
                "from",
                "f",
                "to",
                "g",
                "old_mad",
                "old_peak",
                "old_px40",
                "new_mad",
                "new_peak",
                "new_px40",
            ]
        )
        board = np.vstack(
            [
                pairs(lion, old[lion], new[lion], w)
                for lion in ("black", "gold", "white", "jade", "pink")
            ]
        )
        (args.out / "contacts.jpg").write_bytes(
            cv.imencode(
                ".jpg",
                cv.cvtColor(board, cv.COLOR_RGB2BGR),
                [cv.IMWRITE_JPEG_QUALITY, 96],
            )[1].tobytes()
        )
    if args.movie:
        movie(old["black"], new["black"], args.out / "black.mp4")
