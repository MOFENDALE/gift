"""One VP9 encoder, with only PyAV resident for the two-plane delivery master."""

import argparse
import sys
from fractions import Fraction
from pathlib import Path

import av

BASE = Path(__file__).resolve().parents[2] / "v56/mobile/greet.webm"


def encode(path, frames, audio=False, crf=29):
    """One encoder at a time. Interleave the project's existing Opus packets unchanged."""
    with av.open(path, "w", format="webm") as output:
        output.flags |= av.container.Flags.bitexact.value
        video = output.add_stream("libvpx-vp9", rate=30)
        video.cctx.width, video.cctx.height = 960, 540
        video.cctx.pix_fmt = "yuva420p" if audio else "yuv420p"
        video.codec_context.thread_count = 1
        video.codec_context.gop_size = 15
        video.codec_context.bit_rate = 0
        video.cctx.options = {
            "crf": str(crf),
            "cpu-used": "6",
            "deadline": "realtime",
            "auto-alt-ref": "0",
            "lag-in-frames": "0",
        }
        video.metadata["alpha_mode"] = "1"
        packets = iter(())
        if audio:
            with av.open(BASE) as original:
                sound = output.add_stream_from_template(original.streams.audio[0])
                packets = iter(
                    [p for p in original.demux(audio=0) if p.dts is not None]
                )
        next_audio = next(packets, None)
        for i, (rgba, alpha) in enumerate(frames):
            frame = rgba if audio else av.VideoFrame.from_ndarray(rgba, format="rgba")
            frame = frame.reformat(format=video.cctx.pix_fmt)
            # Lossless PNG marks every input as an I frame. Let VP9 choose the
            # agreed 15-frame GOP so the WebM cues stay on the half-seconds.
            frame.pict_type = av.video.frame.PictureType.NONE
            frame.pts, frame.time_base = i, Fraction(1, 30)
            while (
                next_audio is not None
                and next_audio.dts * next_audio.time_base <= frame.pts * frame.time_base
            ):
                next_audio.stream = sound
                output.mux(next_audio)
                next_audio = next(packets, None)
            (packet,) = video.encode(frame)
            assert packet.is_keyframe == (i % 15 == 0), i
            if alpha is not None:
                assert alpha
                packet.set_sidedata(alpha)
            output.mux(packet)
        for packet in video.encode():
            output.mux(packet)
        while next_audio is not None:
            next_audio.stream = sound
            output.mux(next_audio)
            next_audio = next(packets, None)


def master(path, direct_rgba=False):
    with av.open(path) as source:
        stream = source.streams.video[0]
        stream.cctx.thread_count = 1
        for i, frame in enumerate(source.decode(stream)):
            assert frame.format.name == "rgba" and round(30 * frame.time) == i
            if direct_rgba:
                # The first, pink master was encoded from painter bytes. Recreate
                # that input without the PNG decoder's full-range RGB tags.
                frame = av.VideoFrame.from_ndarray(frame.to_ndarray(), format="rgba")
            yield frame, None
    assert i == 599


if __name__ == "__main__":
    sys.path.insert(0, str(BASE.parents[1]))
    from clock56 import refine

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("lion", choices=("pink", "black", "gold", "white", "jade"))
    args = parser.parse_args()
    dest = args.out / "batch" / args.lion / "greet.webm"
    source = args.out / (args.lion + "-rgba.mov")
    encode(dest, master(source, direct_rgba=args.lion == "pink"), True)
    refine(dest)
    print(args.lion, "greet", dest.stat().st_size)
