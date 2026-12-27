"""Encode unpremultiplied RGBA frames as a silent 30 Hz VP9 WebM."""

from fractions import Fraction
from pathlib import Path

import av


def encode(path, frames, crf=23):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with av.open(path, "w", format="webm") as out:
        out.flags |= av.container.Flags.bitexact.value
        s = out.add_stream("libvpx-vp9", rate=30)
        s.cctx.width, s.cctx.height = 960, 540
        s.cctx.pix_fmt = "yuva420p"
        s.cctx.thread_count = 1
        s.cctx.gop_size = 15
        s.cctx.bit_rate = 0
        s.cctx.options = {
            "crf": str(crf),
            "cpu-used": "5",
            "deadline": "realtime",
            "auto-alt-ref": "0",
            "lag-in-frames": "0",
        }
        s.metadata["alpha_mode"] = "1"
        for f, rgb in enumerate(frames):
            if rgb.shape != (540, 960, 4):
                raise ValueError((path, f, rgb.shape))
            if rgb[[0, -1], :, 3].max() > 12 or rgb[:, [0, -1], 3].max() > 12:
                raise AssertionError((path, f, "edge"))
            packet = av.VideoFrame.from_ndarray(rgb, format="rgba")
            packet.pts, packet.time_base = f, Fraction(1, 30)
            out.mux(s.encode(packet))
        out.mux(s.encode())
