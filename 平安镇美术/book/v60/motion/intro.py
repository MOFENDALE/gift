"""Copy the first six closed GOPs of an idle film, without decoding or re-encoding."""

import argparse
from hashlib import sha256
from pathlib import Path

import av

N = 90
ROOT = Path(__file__).resolve().parents[1]


def packets(path, decode=False):
    with av.open(path) as src:
        stream = src.streams.video[0]
        assert (
            stream.metadata.get("alpha_mode") == "1"
            or stream.metadata.get("ALPHA_MODE") == "1"
        )
        if decode:
            ctx = av.CodecContext.create("libvpx-vp9", "r")
            ctx.thread_count = 1
        for i, p in enumerate(src.demux(stream)):
            if not p.size:
                break
            if i == N:
                assert path.name == "idle.webm"
                break
            a = bytes(p.get_sidedata("matroska_block_additional"))
            assert a and p.is_keyframe == (i % 15 == 0)
            assert abs(float(p.pts * p.time_base) - i / 30) < 0.001
            if decode:
                (frame,) = ctx.decode(p)
                assert frame.format.name == "yuva420p"
                digest = sha256()
                for plane in frame.planes:
                    data = memoryview(plane)
                    for j in range(plane.height):
                        start = j * plane.line_size
                        digest.update(data[start : start + plane.width])
                yield digest.digest()
            else:
                yield (
                    p.pts * p.time_base,
                    p.duration * p.time_base,
                    sha256(p).digest(),
                    sha256(a).digest(),
                )


def verify(folder, decode=False):
    source = folder / "idle.webm"
    dest = folder / "intro.webm"
    ref = list(packets(source, decode))
    candidate = list(packets(dest, decode))
    assert len(ref) == N and ref == candidate, (folder, len(ref), len(candidate))
    print(
        folder.name,
        N,
        "YUVA" if decode else "VP9+alpha",
        dest.stat().st_size,
        sha256(dest.read_bytes()).hexdigest(),
    )


def cut(folder):
    with (
        av.open(folder / "idle.webm") as src,
        av.open(folder / "intro.webm", "w") as dest,
    ):
        dest.flags |= av.container.Flags.bitexact.value
        stream = src.streams.video[0]
        out = dest.add_stream_from_template(stream)
        out.codec_context.framerate = stream.average_rate
        out.metadata["alpha_mode"] = "1"
        for i, p in enumerate(src.demux(stream)):
            if i == N:
                break
            assert p.size
            p.stream = out
            dest.mux(p)
    verify(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lions", nargs="+")
    parser.add_argument("--decode", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT / "films")
    args = parser.parse_args()
    for lion in args.lions:
        if lion == "red":
            verify(ROOT.parent / "v56/mobile", args.decode)
        elif args.decode:
            verify(args.root / lion, True)
        else:
            cut(args.root / lion)
