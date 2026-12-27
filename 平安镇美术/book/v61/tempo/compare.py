"""在 v61 下执行 python -B -m tempo.compare，检查三档实片和两套挂点。"""

import json

import av
import numpy as np
import stage61 as stage

from player.content import inspect  # isort: skip


def table(name):
    data = (stage.ROOT / name).read_text("utf8")
    return json.loads(data.split("=", 1)[1])


def compare(lion, shows, tracks):
    root = stage.ROOT
    old = root / "tempo/before" / (lion + ".webm")
    normal = root / "films" / lion / "greet.webm"
    rapid = root / "tempo" / (lion + ".webm")
    assert shows[lion] == stage.tracks(lion)
    assert tracks[lion] == stage.tracks(lion, 2)["track"]
    n = shows[lion]["n"]
    for rate in (1, 2):
        centers = np.array(
            [stage.screen(p, p.face[:2]) for p in stage.build(lion, rate)[0]]
        )
        step = np.linalg.norm(np.diff(centers, axis=0), axis=1) * 0.75
        print(
            lion,
            30 * rate,
            "head step px P95/P99/max",
            np.percentile(step, [95, 99, 100]).round(2),
        )
    with av.open(normal) as a, av.open(rapid) as b:
        assert a.duration == b.duration
        for p, q in zip(a.demux(audio=0), b.demux(audio=0), strict=True):
            assert (p.pts, p.duration, bytes(p)) == (q.pts, q.duration, bytes(q))

    # MAD describes the amount of change. A high value alone cannot diagnose a stall.
    for label, movie, rate in (("old", old, 1), ("30", normal, 1), ("60", rapid, 2)):
        result = inspect(movie, n * rate, 30 * rate)
        assert not result["same"], (movie, result["same"])
        delta = np.array(result["delta"])
        peak = (delta.argmax() + 1) / rate
        print(
            lion,
            label,
            movie.stat().st_size,
            len(result["slow"]),
            *np.percentile(delta, [95, 99, 100]).round(3),
            peak,
            flush=True,
        )


if __name__ == "__main__":
    print("lion version bytes near-static MAD-p95 MAD-p99 MAD-max peak@30Hz")
    shows, tracks = table("shows.js"), table("tempo/tracks.js")
    for lion in stage.CAST:
        compare(lion, shows, tracks)
