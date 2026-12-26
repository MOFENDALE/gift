"""Read back every transparent frame. WebM alpha must match the source packets exactly."""

import argparse
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import av
import cv2 as cv
from atelier60 import BASE, IDS, LIB, ROOT, V58, read
from intro import verify
from PIL import Image, ImageDraw


def alpha(path):
    with av.open(path) as source:
        for index, packet in enumerate(source.demux(video=0)):
            if packet.size:
                assert packet.is_keyframe == (index % 15 == 0)
                yield bytes(packet.get_sidedata("matroska_block_additional"))


def music(path):
    with av.open(path) as source:
        return [
            (p.pts, p.duration, sha256(p).digest())
            for p in source.demux(audio=0)
            if p.size
        ]


def waveform(path):
    pcm = sha256()
    n = 0
    with av.open(path) as source:
        audio = source.streams.audio[0]
        audio.codec_context.thread_count = 1
        for frame in source.decode(audio):
            for plane in frame.planes:
                pcm.update(
                    memoryview(plane)[
                        : frame.format.bytes
                        * frame.samples
                        * (1 if frame.format.is_planar else len(frame.layout.channels))
                    ]
                )
            n += frame.samples
    assert n == 960000, (path, n)
    return pcm.digest()


def check_show(path):
    assert 0 < path.stat().st_size < 90 * 1024**2
    assert music(path) == music(BASE)
    assert waveform(path) == waveform(BASE)
    with Image.open(path.with_suffix(".webp")) as pic:
        assert pic.mode == "RGBA" and pic.size == (960, 540)
    with av.open(path) as source:
        assert source.streams.video[0].time_base == Fraction(333333, 1000000000)
        for i, packet in enumerate(p for p in source.demux(video=0) if p.size):
            assert packet.pts == 100 * i
            assert packet.is_keyframe == (i % 15 == 0)
            assert packet.get_sidedata("matroska_block_additional")
        assert i == 599
    for f, frame in enumerate(read(path)):
        assert (frame.width, frame.height) == (960, 540)
        assert abs(frame.time - f / 30) < 0.000021
        a = cv.extractChannel(frame.to_ndarray(format="rgba"), 3)
        # The suspension cord intentionally exits above the camera. Everything
        # else, including the claws and ears during flight, fits the canvas.
        assert cv.countNonZero(cv.inRange(a[-2:], 90, 255)) == 0, (f, "bottom")
        assert max(a[:, :1].max(), a[:, -1:].max()) < 90, (f, "side")
        assert a[:1, :650].max() < 90, (f, "crest")
        if f in (15, 152, 243, 322, 522, 585):
            yield f, frame
    assert f == 599
    print("greet", path.parent.name, 600, "frames, 960000 samples", path.stat().st_size)


def check(root, lion, out, show):
    base = root / lion
    verify(base)
    verify(base, True)
    edges = {}
    total = count = 0
    worst = (0, "")
    tiles = Image.new("RGB", (1440, 9 * 135))
    pen = ImageDraw.Draw(tiles)
    samples = {
        "turn": 22,
        "chase": 128,
        "away": 111,
        "wash": 59,
        "bellyup": 41,
        "probe": 19,
    }
    for i, (key, row) in enumerate(LIB.items()):
        path = base / (key + ".webm")
        n = row["n"]
        assert n == len(row["track"]) and 0 < path.stat().st_size < 90 * 1024**2, path
        assert all(
            a == b for a, b in zip(alpha(V58 / row["src"]), alpha(path), strict=True)
        ), path
        first = None
        for f, frame in enumerate(read(path)):
            assert (frame.width, frame.height) == (960, 540)
            assert abs(frame.time - f / 30) < 0.001, (key, f, frame.time)
            if f in (0, n - 1, samples.get(key, n // 2)):
                pic = frame.to_ndarray(format="rgba")
                if f == 0:
                    first = pic
                if f == samples.get(key, n // 2):
                    x = i % 6 * 240
                    y = i // 6 * 135
                    tiles.paste(
                        ["#fff4d6", "#142143", "#664040"][i % 3],
                        (x, y, x + 240, y + 135),
                    )
                    shot = Image.fromarray(pic).resize((240, 135))
                    tiles.paste(shot, (x, y), shot)
                    pen.text((x + 4, y + 3), key, "#ce9268")
        assert f == n - 1, key
        if key != "probe":
            for state, arr in zip([row["from"], row["to"]], (first, pic)):
                small = cv.resize(arr, (480, 270), interpolation=cv.INTER_AREA)
                a = small[:, :, 3]
                rgb = cv.multiply(
                    small[:, :, :3], cv.cvtColor(a, cv.COLOR_GRAY2RGB), scale=1 / 255
                )
                mark = edges.setdefault(state, rgb)
                e = cv.absdiff(mark, rgb)
                worst = max(worst, (round(float(e.mean()), 4), key + ":" + state))
        total += n
        count += path.stat().st_size
    assert total == 4761
    assert worst[0] < 2.5, worst
    # The final two cells in row eight are the actual stand-ins seen before first paint.
    for col, key in enumerate(("idle", "greet") if show else ("idle",), 4):
        with Image.open(base / (key + ".webp")) as pic:
            assert pic.mode == "RGBA" and pic.size == (960, 540)
            thumb = pic.resize((240, 135))
            x, y = col * 240, 7 * 135
            tiles.paste("#372641", (x, y, x + 240, y + 135))
            tiles.paste(thumb, (x, y), thumb)
            pen.text((x + 4, y + 3), key + " poster", "#efc38e")
    if show:
        path = base / "greet.webm"
        for f, frame in check_show(path):
            shot = Image.fromarray(frame.to_ndarray(format="rgba")).resize((240, 135))
            x = (15, 152, 243, 322, 522, 585).index(f) * 240
            tiles.paste("#efddbf", (x, 1080, x + 240, 1215))
            tiles.paste(shot, (x, 1080), shot)
        total += 600
        count += path.stat().st_size
    tiles.save(out / (lion + "-decoded.jpg"), quality=92)
    print(lion, total, count, "max endpoint MAD", worst)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("lion", choices=IDS[1:])
    parser.add_argument("--daily", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT / "films")
    parser.add_argument("--show-only", type=Path)
    args = parser.parse_args()
    if args.show_only:
        for _ in check_show(args.show_only):
            pass
    else:
        check(args.root, args.lion, args.out, not args.daily)
