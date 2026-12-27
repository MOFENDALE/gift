"""Copy existing Opus packets, including skip and discard padding, into audio-only WebM."""

import argparse
from io import BytesIO
from pathlib import Path

import av

FILMS = Path(__file__).resolve().parents[1] / "films"
LIONS = ("red", "black", "gold", "white", "jade", "pink")


def remux(path):
    data = BytesIO()
    with av.open(path) as source, av.open(data, "w", format="webm") as dest:
        dest.flags |= av.container.Flags.bitexact.value
        track = dest.add_stream_from_template(source.streams.audio[0])
        for packet in source.demux(audio=0):
            if packet.size:
                packet.stream = track
                dest.mux(packet)
    return data.getvalue()


def verify(original, raw):
    with av.open(original) as src, av.open(BytesIO(raw)) as dst:
        assert not dst.streams.video and len(dst.streams.audio) == 1
        a, b = (s.streams.audio[0].codec_context for s in (src, dst))
        assert a.name == b.name == "opus"
        assert a.extradata == b.extradata
        assert a.sample_rate == b.sample_rate == 48000
        frames, packets, skew = 0, 0, 0
        for p in src.demux(video=0, audio=0):
            if p.size and p.stream.type == "video":
                frames += 1
            elif p.size:
                packets += 1
        assert frames > 0
    with av.open(original) as src, av.open(BytesIO(raw)) as dst:
        old, new = ((p for p in s.demux(audio=0) if p.size) for s in (src, dst))
        for i, (a, b) in enumerate(zip(old, new, strict=True), 1):
            assert bytes(a) == bytes(b)
            skew = max(skew, abs(float(a.pts * a.time_base - b.pts * b.time_base)))
        assert i == packets and skew <= 0.00051
    samples = 0
    with av.open(original) as src, av.open(BytesIO(raw)) as dst:
        for s in (src, dst):
            s.streams.audio[0].codec_context.thread_count = 1
        for a, b in zip(src.decode(audio=0), dst.decode(audio=0), strict=True):
            if not samples:
                assert a.pts == b.pts == 0
            assert a.samples == b.samples
            assert a.to_ndarray().tobytes() == b.to_ndarray().tobytes()
            samples += a.samples
    assert samples == frames * 1600
    return frames, packets, samples, skew * 1000


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--write", action="store_true", help="update voice.webm after verification"
    )
    cli.add_argument("names", nargs="*")
    args = cli.parse_args()
    for name in args.names or LIONS:
        if name not in LIONS:
            cli.error(name)
        folder = FILMS / name
        source, target = folder / "greet.webm", folder / "voice.webm"
        raw = remux(source)
        n, packets, samples, skew = verify(source, raw)
        if args.write:
            target.write_bytes(raw)
        assert raw == target.read_bytes(), name
        print(
            name,
            len(raw),
            "bytes",
            n,
            "frames",
            packets,
            "packets",
            samples,
            "samples",
            f"{skew:.3f}ms",
        )


if __name__ == "__main__":
    main()
