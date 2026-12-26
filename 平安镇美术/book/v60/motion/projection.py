"""Small offline review strip. Left is the V56 master, right the new performance."""

import argparse
from fractions import Fraction
from pathlib import Path

import av
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / "v56/mobile/greet.webm"


def decode(path):
    dec = av.CodecContext.create("libvpx-vp9", "r")
    dec.thread_count = 1
    with av.open(path) as src:
        for packet in src.demux(video=0):
            for f in dec.decode(packet):
                # Convert through RGBA. Native VP9 discards the separate opacity stream.
                assert f.format.name == "yuva420p", path
                yield Image.fromarray(f.to_ndarray(format="rgba"))


def inspect(out, lion, root):
    path = root / lion / "greet.webm"
    directory = out / lion
    directory.mkdir(exist_ok=True)
    samples = (
        0,
        10,
        21,
        28,
        36,
        46,
        83,
        141,
        154,
        165,
        180,
        203,
        243,
        276,
        301,
        312,
        319,
        322,
        332,
        346,
        398,
        465,
        478,
        493,
        514,
        522,
        549,
        563,
        574,
        587,
        596,
        599,
    )
    sheet = Image.new("RGB", (4 * 352, 8 * 198))
    scene = Image.open(ROOT.parent / "v57/A/scene.webp").convert("RGB")
    cut = scene.crop((0, 827, 1170, 1485)).resize((352, 198))
    with av.open(directory / "compare.mp4", "w") as mux, av.open(path) as sound:
        v = mux.add_stream("libx264", rate=30)
        v.cctx.width, v.cctx.height = 1280, 360
        v.cctx.pix_fmt = "yuv420p"
        v.cctx.thread_count = 1
        v.cctx.options = {"crf": "18", "preset": "veryfast", "tune": "zerolatency"}
        a = mux.add_stream_from_template(sound.streams.audio[0])
        packets = (p for p in sound.demux(audio=0) if p.size)
        nxt = next(packets, None)
        for f, (old, new) in enumerate(zip(decode(BASE), decode(path), strict=True)):
            assert new.mode == "RGBA" and new.size == (960, 540)
            if f in samples:
                i = samples.index(f)
                x, y = i % 4 * 352, i // 4 * 198
                bg = (
                    cut.copy()
                    if i % 4 == 3
                    else Image.new(
                        "RGB", (352, 198), ("#101626", "#fff9f7", "#f6d297")[i % 4]
                    )
                )
                clip = new.resize((352, 198), Image.Resampling.LANCZOS)
                bg.paste(clip, (0, 0), clip)
                sheet.paste(bg, (x, y))
            frame = Image.new("RGB", (1280, 360), "#FFF8E8")
            for j, s in enumerate((old, new)):
                small = s.resize((640, 360))
                frame.paste(small, (640 * j, 0), small)
            while nxt is not None and nxt.dts * nxt.time_base <= Fraction(f, 30):
                nxt.stream = a
                mux.mux(nxt)
                nxt = next(packets, None)
            vframe = av.VideoFrame.from_image(frame)
            vframe.pts = f
            vframe.time_base = Fraction(1, 30)
            mux.mux(v.encode(vframe))
        mux.mux(v.encode())
        while nxt is not None:
            nxt.stream = a
            mux.mux(nxt)
            nxt = next(packets, None)
    assert f == 599
    sheet.save(directory / "show.jpg", quality=95)
    print(directory, 600)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("lion")
    parser.add_argument("--root", type=Path, default=ROOT / "films")
    args = parser.parse_args()
    inspect(args.out, args.lion, args.root)
