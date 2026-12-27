"""Final stage, custom score, edit-list readback. All work in the caller's scratch directory."""

import argparse
from fractions import Fraction
from math import ceil
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw

from render61 import stage, letter  # isort: skip
import scenery  # isort: skip
import sound  # isort: skip
from clock56 import refine  # isort: skip

FPS = 30


def proof(id, base):
    n = stage.CAST[id]["n"]
    for start in range(0, n, 90):
        with av.open(base / f"{id}-{start}.mov") as src:
            for j, frame in enumerate(src.decode(video=0)):
                f = start + j
                assert round(frame.pts * frame.time_base * FPS) == f
                yield f, frame.to_ndarray(format="rgba")
            assert j + 1 == min(90, n - start)


def paint(id, f, pixels):
    d = stage.info(id, f)
    pixels = scenery.draw(pixels, id, f, d)
    letter(pixels, id, f, d)
    return pixels


def compose(id, base, out):
    out.mkdir(exist_ok=True, parents=True)
    samples = sound.mix(id)
    n = stage.CAST[id]["n"]
    assert samples.shape == (n * 1600, 2)
    dest = out / "greet.webm"
    with av.open(dest, "w", format="webm") as file:
        file.flags |= av.container.Flags.bitexact.value
        video = file.add_stream("libvpx-vp9", rate=FPS)
        video.cctx.width, video.cctx.height = 960, 540
        video.cctx.pix_fmt = "yuva420p"
        video.metadata["alpha_mode"] = "1"
        video.codec_context.thread_count = 1
        video.cctx.gop_size = 15
        video.cctx.bit_rate = 0
        video.cctx.options = {
            "auto-alt-ref": "0",
            "lag-in-frames": "0",
            "deadline": "realtime",
            "cpu-used": "5",
            "crf": "17" if id == "jade" else "23",
        }
        audio = file.add_stream("libopus", rate=48000)
        audio.cctx.layout = "stereo"
        audio.cctx.bit_rate = 128000
        for f, rgba in proof(id, base):
            pixels = paint(id, f, rgba)
            if not f:
                Image.fromarray(pixels).save(out / "greet.webp", lossless=True)
            fr = av.VideoFrame.from_ndarray(pixels, format="rgba")
            fr.pts, fr.time_base = f, Fraction(1, FPS)
            packets = video.encode(fr)
            assert len(packets) == 1 and packets[0].is_keyframe == (f % 15 == 0)
            file.mux(packets)
            pulse = av.AudioFrame.from_ndarray(
                samples[f * 1600 : f * 1600 + 1600].reshape(1, -1),
                format="flt",
                layout="stereo",
            )
            pulse.sample_rate = 48000
            pulse.time_base = Fraction(1, 48000)
            pulse.pts = f * 1600
            file.mux(audio.encode(pulse))
            if not f % 100:
                print(id, f, flush=True)
        file.mux(video.encode())
        file.mux(audio.encode())
    refine(dest, n)
    print(dest, dest.stat().st_size, flush=True)


def board(id, path, read, keep):
    tile = 352
    h = tile * 9 // 16
    canvas = Image.new("RGB", (tile * 4, h * ceil(len(keep) / 4)), (255, 244, 222))
    draw = ImageDraw.Draw(canvas)
    j = 0
    for f, pixels in read:
        if f not in keep:
            continue
        im = Image.fromarray(pixels).resize((tile, h), Image.Resampling.LANCZOS)
        x, y = j % 4 * tile, j // 4 * h
        canvas.paste(im, (x, y), im)
        draw.text((x + 4, y + 4), str(f), fill=(88, 40, 27))
        j += 1
    assert j == len(keep), (id, j)
    canvas.save(path, quality=96)


def check(id, base, out):
    name = out / "greet.webm"
    n = stage.CAST[id]["n"]
    with av.open(name) as src:
        audio = np.hstack([a.to_ndarray() for a in src.decode(audio=0)])
    original = sound.mix(id).T
    assert audio.shape == (2, n * 1600), audio.shape
    cc = np.corrcoef(audio.ravel(), original.ravel())[0, 1]
    assert cc > 0.96, cc

    def decoded():
        for f, fr in enumerate(stage.atelier60.read(name)):
            assert fr.pts == 100 * f and abs(float(fr.time_base) - 1 / 3000) < 1e-8
            pixels = fr.to_ndarray(format="rgba")
            if not f:
                poster = np.array(Image.open(out / "greet.webp"))
                assert (
                    np.mean(np.abs(poster[:, :, 3].astype(float) - pixels[:, :, 3]))
                    < 1.8
                )
            yield f, pixels
        assert f + 1 == n

    board(id, base.parent / (id + "-decoded.jpg"), decoded(), stage.CAST[id]["keys"])
    print(id, n, "frames, decoded audio", audio.shape, "corr", round(cc, 5), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("names", nargs="+", choices=stage.CAST)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    for key in args.names:
        out = args.base.parent / "out" / key
        if args.preview:
            keep = stage.CAST[key]["keys"]
            board(
                key,
                args.base.parent / (key + "-work.jpg"),
                (
                    (f, paint(key, f, rgba))
                    for f, rgba in proof(key, args.base)
                    if f in keep
                ),
                keep,
            )
        else:
            if not args.check:
                compose(key, args.base, out)
            check(key, args.base, out)
