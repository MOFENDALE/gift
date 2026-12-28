"""核右窗头心、实墨高度和支撑轴。只取页面确实发布过的帧，不补缺号。"""

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def source(version, key):
    if version == "62":
        sys.path.insert(0, str(ROOT))
        import shoot  # 先让 shoot 安装正式画笔的导入路径

        poses = shoot.poses(key)
        lib = json.loads(
            (ROOT / "tracks.js").read_text("utf8").split("=", 1)[1].strip().rstrip(";")
        )
    else:
        sys.path.insert(0, str(ROOT.parent / "v60/motion"))
        import atelier60
        import drive  # atelier60 安装 V58 的导入路径

        lib = atelier60.LIB
        poses = [drive.pose(key, f) for f in range(drive.clips[key][0])]
    from drive import project

    def xy(p, point):
        x, y = project(p, point)
        return (x if p.sign == 1 else 1280 - x, y)

    head = np.array([xy(p, p.face[:2]) for p in poses])
    track = [row[:2] for row in lib[key]["track"]]
    np.testing.assert_allclose(head, track, atol=0.501, rtol=0, err_msg=key)
    feet = np.array([[xy(p, pt) for pt, _ in p.feet] for p in poses])
    support = np.array([[lift == 0 for _, lift in p.feet] for p in poses])
    return head, feet, support


def ink(path, n):
    from atelier60 import read

    # libvpx 读取透明通道。排除淡地影，统计边界框而不是把掌轴当作外轮廓。
    rects = []
    for f, frame in enumerate(read(path)):
        assert abs(float(frame.time) * 30 - f) < 0.03
        a = frame.to_ndarray(format="rgba")[:, :, 3] >= 192
        y = np.flatnonzero(a.any(1))
        x = np.flatnonzero(a.any(0))
        rects.append([x[0], y[0], x[-1] + 1, y[-1] + 1])
        assert frame.width * 9 == frame.height * 16
    assert len(rects) == n, (path, len(rects), n)
    return np.array(rects) * (1280 / frame.width)


def drift(frames, feet, down):
    # 缺帧、抬掌、换撑都断开。分开报告连续两格和完整承重段内距首落点的最大值。
    steps = spans = 0.0
    pairs = 0
    at = points = None
    for j in range(4):
        for i, f in enumerate(frames):
            if not down[i, j]:
                continue
            if i == 0 or not down[i - 1, j] or frames[i - 1] != f - 1:
                begin = i
                continue
            pairs += 1
            steps = max(steps, np.linalg.norm(feet[i, j] - feet[i - 1, j]))
            d = np.linalg.norm(feet[i, j] - feet[begin, j])
            if d > spans:
                spans, at = d, [j, int(frames[begin]), int(f)]
                points = feet[[begin, i], j].round(3).tolist()
    return {
        "pairs": pairs,
        "step": float(steps) if pairs else None,
        "span": float(spans) if pairs else None,
        "pawStartPeak": at,
        "xy": points,
    }


def world(trace):
    """检查整条指定路线。用实际发布帧的矩形，跨片时另核素材设计接点。"""

    def joint(face, paws, box):
        # 转向会重排近远脚名，接点按画面从左至右比较四掌。
        points = np.vstack([face, paws[paws[:, 0].argsort()]])
        return box[1:3] + points * box[3] / 1280

    cfg = trace["config"]
    assert cfg["version"] == "62" and cfg["route"] and not cfg["touch"]
    offset = 0
    cache = {}
    origin0 = previous = None
    max_shift = max_joint = max_span = 0
    chain = []
    for key, clip in zip(cfg["route"], trace["clips"]):
        assert key == clip["key"], (key, clip["key"])
        if key not in cache:
            cache[key] = source("62", key)
        head, feet, down = cache[key]
        boxes = np.asarray(clip["boxes"], dtype=float)
        frames = boxes[:, 0].astype(int)
        assert frames[0] == 0 and np.all(np.diff(frames) > 0)
        assert frames[-1] >= len(head) - 2, f"{key} 采样未到片尾"
        width = boxes[:, 3]
        if origin0 is None:
            origin0 = np.array([0, boxes[0, 2], boxes[0, 4]])
        # 舞台及世界坐标均用右窗自身的 CSS 像素，不锁视频元素的画面位置。
        expected = origin0 + [offset * origin0[2] / 1280, 0, 0]
        delta = np.abs(boxes[:, 1:4] - expected)
        max_shift = max(max_shift, float(delta.max()), float(abs(boxes[:, 7]).max()))
        max_shift = max(max_shift, float(abs(boxes[:, [4, 6]] - width[:, None]).max()))
        scale = width[:, None, None] / 1280
        paw = boxes[:, None, 1:3] + feet[frames] * scale
        span = drift(frames, paw, down[frames])
        assert span["pairs"], key
        max_span = max(max_span, span["span"])

        # 末姿取原谱。同拍交接时，页面只发布新片首格，不能把旧片末格当实测。
        assert down[[0, -1]].all()
        if previous is not None:
            gap = np.linalg.norm(joint(head[0], feet[0], boxes[0]) - previous, axis=1)
            max_joint = max(max_joint, float(gap.max()))
        previous = joint(head[-1], feet[-1], boxes[-1])
        chain.append([key, offset, len(frames), span["pairs"]])
        # 行进片原地起步、同侧姿结束，四足中点位移是独立于 move 字段的行程。
        # 站姿与正面互转也会改变四足中点，却不应把它累加到下一段。
        if key in ("walk", "run", "passby", "dash"):
            offset += float(np.mean(feet[-1, :, 0] - feet[0, :, 0]))
    assert len(chain) == len(cfg["route"])
    assert max(max_shift, max_span, max_joint) < 0.1, (max_shift, max_span, max_joint)
    return {
        "scene": cfg["scene"],
        "width": cfg["width"],
        "videoCSS": float(origin0[2]),
        "maxBoxError": max_shift,
        "maxSupportDrift": max_span,
        "maxJointError": max_joint,
        "chain": chain,
    }


def measure(version, key, trace):
    head, feet, down = source(version, key)
    n = len(head)
    original = drift(range(n), feet, down)
    assert original["step"] < 1e-6, original
    if trace:
        clip = next((c for c in trace["clips"] if c["key"] == key and c["boxes"]), None)
        if not clip:
            raise ValueError(f"记录缺 {key} 位置，请用 --route 采集")
        url = urlsplit(clip["src"])
        assert url.scheme == "file" and not url.netloc
        film = Path(url2pathname(url.path)).resolve()
        assert film.is_relative_to(ROOT.parent) and film.name == key + ".webm"
        if version == "62":
            assert film == ROOT / "films" / trace["config"]["lion"] / film.name
        boxes = np.array(clip["boxes"], dtype=float)
        assert np.all(boxes[:, 0] % 1 == 0) and np.all(np.diff(boxes[:, 0]) > 0)
        frames = boxes[:, 0].astype(int)
        assert frames[0] >= 0 and frames[-1] < n and np.min(boxes[:, 3]) > 0
        if version == "62":
            assert np.max(abs(boxes[:, 4] - boxes[:, 6])) < 0.1, "舞台宽度变动"
            assert np.max(abs(boxes[:, 7])) < 0.1, "舞台偏心"
        origin, scale = boxes[:, 1:3], boxes[:, 3:4] / 1280
    else:
        base = ROOT / "films/red"
        if version == "61":
            base = ROOT.parent / (
                "v61/films/red"
                if key in ("walk", "passby", "run", "dash")
                else "v58/mobile"
            )
        film = base / (key + ".webm")
        frames = np.arange(n)
        origin, scale = np.zeros((n, 2)), np.ones((n, 1))
    face = origin + head[frames] * scale
    paws = origin[:, None] + feet[frames] * scale[:, None]
    result = {
        "version": version,
        "key": key,
        "unit": "CSS px" if trace else "1280 px",
        "source": original,
        "seen": len(frames),
        "n": n,
        "missing": sorted(set(range(n)) - set(map(int, frames))),
        "projected": drift(frames, paws, down[frames]),
        "headX": [float(face[:, 0].min()), float(face[:, 0].max())],
    }
    rects = None
    if trace or film.is_file():
        rects = ink(film, n)[frames] * scale + np.tile(origin, 2)
        heights = rects[:, 3] - rects[:, 1]
        result["inkHeight"] = [float(heights.min()), float(heights.max())]
        if trace:
            margins = np.column_stack((rects[:, :2], boxes[:, 4:6] - rects[:, 2:]))
            result["marginLTRB"] = margins.min(axis=0).round(2).tolist()
    else:
        result["inkHeight"] = None
    result["samples"] = [
        [
            int(f),
            *face[i].round(2).tolist(),
            round(float(heights[i]), 2) if rects is not None else None,
        ]
        for i, f in enumerate(frames)
        if f in (0, 18, 23, 36, 43, 60, n - 1)
    ]
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--trace", type=Path)
    ap.add_argument("--world", action="store_true")
    ap.add_argument("--version", choices=("61", "62"))
    ap.add_argument("keys", nargs="*", default=["right"])
    args = ap.parse_args()
    data = json.loads(args.trace.read_text("utf8")) if args.trace else None
    version = data["config"]["version"] if data else args.version or "62"
    assert args.version in (None, version)
    if args.world:
        if not data:
            ap.error("--world 需指定 --trace")
        print(json.dumps(world(data), ensure_ascii=False))
        sys.exit()
    for key in args.keys:
        print(json.dumps(measure(version, key, data), ensure_ascii=False))
