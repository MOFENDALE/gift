"""Verify each contact and decoded frame. Optional silent comparison with V6.0."""

import argparse
from pathlib import Path

import av
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import draw  # isort: skip
from atelier60 import IDS, LIB, ROOT, V58, read

FILMS = draw.ROOT / "films"
PROBES = {
    "red": ("金绣", (32, 47, 63), (39, 66, 82)),
    "black": ("玄雷", (22, 44, 56), (37, 72, 85)),
    "gold": ("曜阳", (43, 55, 66), (37, 55, 85)),
    "white": ("霜雪", (26, 62, 90), (47, 85, 98)),
    "jade": ("青岚", (31, 37, 50), (53, 73, 84)),
    "pink": ("桃夭", (21, 49, 74), (23, 70, 98)),
}


def verify(lion, name):
    path = FILMS / lion / (name + ".webm")
    n = draw.TAKES[name][lion]["n"]
    with av.open(path) as source:
        s = source.streams.video[0]
        assert len(source.streams) == 1 and s.name == "vp9" and s.average_rate == 30
        assert [j for j, p in enumerate(source.demux(s)) if p.is_keyframe] == list(
            range(0, n, 15)
        )
    stance = draw.pose(lion, name, 0)
    prev = None
    planted = {}
    suspended = []
    count = contacts = 0
    errs = []
    for i, image in enumerate(read(path)):
        assert abs(30 * image.time - i) < 0.016 and (image.width, image.height) == (
            960,
            540,
        )
        rgba = image.to_ndarray(format="rgba")
        assert not np.array_equal(prev, rgba), (path, i, "duplicate")
        prev = rgba
        alpha = rgba[:, :, 3]
        assert max(alpha[[0, -1]].max(), alpha[:, [0, -1]].max()) < 5, (
            path,
            i,
            "clipped",
        )
        p = draw.pose(lion, name, i)
        support = {}
        for j, (xy, lift) in enumerate(p.feet):
            if lift == 0:
                assert xy[1] == p.ground[j]
                if j in planted:
                    assert np.array_equal(xy, planted[j]), (path, i, j, "sliding")
                support[j] = xy
            else:
                assert 0 < lift <= 1 and xy[1] < p.ground[j], (path, i, j, lift, xy)
        if not support:
            suspended.append(i)
        contacts += len(support)
        planted = support
        if i in (0, n - 1):
            for attr in ("hip", "chest", "face", "root", "fan"):
                assert np.array_equal(getattr(p, attr), getattr(stance, attr))
            assert all(
                np.array_equal(support[j], xy) for j, (xy, _) in enumerate(stance.feet)
            )
        if i in (0, n - 1, *PROBES[lion][1 if name == "tap" else 2]):
            original = draw.frame(lion, name, i)
            ink = original[:, :, 3] > 224
            assert ink.sum() > 85_000
            assert cv.absdiff(alpha, original[:, :, 3]).mean() < 1
            err = cv.absdiff(rgba[ink, :3], original[ink, :3]).mean()
            assert err < 10, (path, i, err)
            errs.append(err)
        count += 1
    assert count == n and len(errs) == 5
    flights = {"tap": range(34, 42), "gift": range(70, 78)}
    assert suspended == (list(flights[name]) if lion == "jade" else [])
    print(
        lion,
        name,
        n,
        "contacts",
        contacts,
        "max RGB error",
        round(max(errs), 3),
        flush=True,
    )
    return count, contacts


def paper(image):
    top = Image.fromarray(image.to_ndarray(format="rgba"))
    base = Image.new("RGB", top.size, "#f9ead3")
    base.paste(top, (0, 0), top)
    return base


def pairs(lion, name, font):
    old = (
        V58 / LIB[name]["src"]
        if lion == "red"
        else ROOT / "films" / lion / (name + ".webm")
    )
    earlier = read(old)
    title = draw.TAKES[name][lion]["title"]
    word = "点按" if name == "tap" else "收礼"
    for i, now in enumerate(read(FILMS / lion / old.name)):
        page = Image.new("RGB", (1920, 600), "#f2dec1")
        pen = ImageDraw.Draw(page)
        a = next(earlier, None)
        if a is not None:
            left = paper(a)
        old_frame = f"F{i:03d}" if a is not None else "末姿停留"
        page.paste(left, (0, 60))
        page.paste(paper(now), (960, 60))
        pen.line((960, 0, 960, 600), fill="#c6a981")
        pen.text(
            (35, 11),
            f"V6.0     {PROBES[lion][0]}  ·  {word}      {old_frame}",
            font=font,
            fill="#624431",
        )
        pen.text(
            (995, 11), f"V6.1     {title}      F{i:03d}", font=font, fill="#8e3022"
        )
        yield av.VideoFrame.from_image(page)
    assert next(earlier, None) is None


def compare(out):
    font = ImageFont.truetype("msyh.ttc", 25)
    with av.open(out, "w") as mux:
        stream = mux.add_stream("libx264", rate=30)
        stream.cctx.width, stream.cctx.height = 1920, 600
        stream.cctx.pix_fmt = "yuv420p"
        stream.cctx.thread_count = 1
        stream.cctx.options = {"crf": "17", "preset": "veryfast"}
        for lion in IDS:
            for name in draw.TAKES:
                for image in pairs(lion, name, font):
                    mux.mux(stream.encode(image))
        mux.mux(stream.encode())
    with av.open(out) as src:
        src.streams.video[0].cctx.thread_count = 1
        assert sum(1 for _ in src.decode(video=0)) == 1308
    print(out, "1308 frames", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", type=Path, metavar="FILE.mp4")
    args = parser.parse_args()
    if args.compare:
        compare(args.compare)
    else:
        assert Path(__file__).with_name("data.js").read_text("utf8") == draw.metadata(
            FILMS
        )
        total = np.sum(
            [verify(lion, name) for lion in IDS for name in draw.TAKES], axis=0
        )
        assert total[0] == 1308
        print("frames, contacts:", *total)
