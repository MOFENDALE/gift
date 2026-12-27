"""测量结束后单线程读同一批片，分开记录原片静止、近静止和回调异常。"""

import json
import sys
from pathlib import Path

import av
import cv2 as cv
import numpy as np

BOOK = Path(__file__).resolve().parents[2]
cv.setNumThreads(1)


def inspect(path, count, fps=30):
    decoder = av.CodecContext.create("libvpx-vp9", "r")
    decoder.thread_count = 1
    still, slow, delta = [], [], []
    prev = small = None
    f = 0
    with av.open(path) as movie:
        for packet in movie.demux(video=0):
            for frame in decoder.decode(packet):
                assert frame.format.name == "yuva420p", path
                assert round(frame.pts * frame.time_base * fps) == f, (path, f)
                # 去掉全透明处无意义的 RGB 变化。小图帧差与 verify61.py 口径一致。
                rgba = cv.cvtColor(frame.to_ndarray(format="rgba"), cv.COLOR_RGBA2mRGBA)
                thumb = cv.resize(rgba, (320, 180), interpolation=cv.INTER_AREA)
                if prev is not None:
                    diff = cv.norm(thumb, small, cv.NORM_L1) / thumb.size
                    if not diff and np.array_equal(rgba, prev):
                        still.append(f)
                    elif diff < 0.005:
                        slow.append(f)
                    delta.append(round(diff, 6))
                prev, small = rgba, thumb
                f += 1
    assert f == count, (path, f, count)
    return {"frames": f, "same": still, "slow": slow, "delta": delta}


def main(folder):
    folder = folder.resolve(strict=True)
    assert not folder.is_relative_to(BOOK.parents[1]), "请在工程外运行"
    sources = {}
    for result in sorted(folder.glob("v6?-*/*-*.json")):
        if not result.stem.split("-")[-1].isdigit():
            continue
        run = json.loads(result.read_text("utf-8"))
        for clip in run["clips"]:
            path = (BOOK / run["version"] / clip["src"]).resolve(strict=True)
            assert path.is_relative_to(BOOK) and path.suffix == ".webm"
            key = path.relative_to(BOOK).as_posix()
            if key not in sources:
                sources[key] = inspect(path, clip["n"], run.get("fps", 30))
            assert clip["n"] == sources[key]["frames"]
    assert sources, "目录下没有实测记录"
    (folder / "content.json").write_text(json.dumps(sources), encoding="utf-8")
    for field in ("frames", "same", "slow"):
        print(
            field,
            sum(
                s["frames"] if field == "frames" else len(s[field])
                for s in sources.values()
            ),
        )
    for key, info in sources.items():
        if info["same"] or info["slow"]:
            print(key, "重复", info["same"], "近静止", info["slow"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
