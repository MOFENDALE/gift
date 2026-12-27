"""候萤触摸回正。接住当前一格，耳、眼、颈和尾梢依次回到站姿。"""

import argparse
import json
from copy import deepcopy
from pathlib import Path

import av
import cv2 as cv
import listen as a
import numpy as np
import relax
from listen import ease
from scipy.interpolate import CubicSpline

STOPS = {46: 17, 80: 20, 132: 17}


def sequence(source, start):
    n = STOPS[start]
    first, stand = source[start], source[-1]
    poses = [deepcopy(first)]
    # 鼻尖受惊后绕开远眼；将碰到手腕时，先往下沉一小弧再折返。
    paths = {
        46: [(4, 807, 341), (8, 878, 356), (12, 954, 300), (16, 992, 224)],
        80: [(4, 952, 443), (8, 946, 408), (14, 975, 300), (19, 994, 214)],
    }
    if start in paths:
        points = np.array([(0, *first.bug), (1, *source[start + 1].bug), *paths[start]])
        flight = CubicSpline(points[:, 0], points[:, 1:])
    for i in range(1, n - 1):
        p = deepcopy(first)
        # 只续耳眼、头和躯干的来势。F080 后绝不借入探爪。
        t = min(i, 4)
        lead = a.pose(start + t - t * t / 8)
        gaze = ease((i - 1) / 5)
        neck = ease((i - 1) / (n - 4))
        p.face = lead.face + (stand.face - lead.face) * neck
        p.face[4:6] = lead.face[4:6] * (1 - gaze)
        p.focus = lead.focus * (1 - gaze)
        p.face[1] -= 6 * ease((i - 1) / 6) * ease((n - 2 - i) / 8)
        p.ear = lead.ear * (1 - neck) + 12 * ease(i / 4) * ease((11 - i) / 7)
        p.far = lead.far * (1 - neck) + 7 * ease((i - 2) / 4) * ease((13 - i) / 7)
        for name, delay in (("chest", 2), ("load", 2), ("hip", 3), ("hem", 4)):
            value = getattr(lead, name)
            weight = ease((i - delay) / (n - 1 - delay))
            setattr(p, name, value + (getattr(stand, name) - value) * weight)
        p.root = p.hip - [25, 12]
        p.flow_gain = ease((n - 1 - i) / 12)
        p.bug = flight(i) if start in paths else source[start + i].bug
        poses.append(p)
    poses.append(deepcopy(stand))
    # 腹与披边取前十格的惯性。滤波不可回写主片或改变接点。
    a.draw.girth61.prepare(
        "red", deepcopy(source[start - 10 : start + 1]) + poses[1:], 1
    )
    return relax.prepare(source, start, poses)


def bug(start, i, p):
    remaining = STOPS[start] - 1 - i
    if not remaining:
        return None
    # 前两处沿用萤虫转向上飞的翅拍，最后一处原本就在上升。
    clock = start + i if start == 132 or i < 3 else 105 + i
    x, y, img = a.firefly(clock, p)
    if remaining < 7:
        img.putalpha(img.getchannel("A").point(lambda v: v * ease(remaining / 7)))
    return x, y, img


def check(source, start, poses):
    for p, ref in ((poses[0], source[start]), (poses[-1], source[-1])):
        assert a.track(p) == a.track(ref)
        assert np.array_equal(a.silk.spine(p), a.silk.spine(ref))
        for bg in (0, 255):
            base = np.full((720, 1280, 3), bg, np.uint8)
            assert np.array_equal(a.layer(base.copy(), p), a.layer(base, ref))
    for p in poses:
        assert len(a.track(p)[4]) == 3 and not p.wipe
        for (xy, lift), (fixed, _) in zip(p.feet, source[-1].feet, strict=True):
            assert not lift and np.array_equal(xy, fixed)
    bones = np.stack([a.silk.spine(p) for p in poses])
    assert np.allclose(
        np.linalg.norm(np.diff(bones, axis=1), axis=2), a.silk.LENGTH / len(a.silk.T)
    )
    steps = np.linalg.norm(np.diff(bones[:, -1], axis=0), axis=1)
    assert steps.max() < 21 and steps[-1] < 1
    print(start, "tip max / last", steps.max(), steps[-1], flush=True)


def verify(path, refs):
    with av.open(path) as src:
        stream = src.streams.video[0]
        assert (
            len(src.streams) == 1 and stream.name == "vp9" and stream.average_rate == 30
        )
        assert [
            f for f, pkt in enumerate(src.demux(stream)) if pkt.is_keyframe
        ] == list(range(0, len(refs), 15))
    prev, errors = None, []
    for f, (frame, ref) in enumerate(zip(a.read(path), refs, strict=True)):
        pixels = frame.to_ndarray(format="rgba")
        assert abs(frame.time * 30 - f) < 0.016 and pixels.shape == (540, 960, 4)
        assert not np.array_equal(pixels, prev), (path, f, "duplicate")
        prev = pixels
        alpha = pixels[..., 3]
        assert max(alpha[[0, -1]].max(), alpha[:, [0, -1]].max()) < 5
        err = cv.absdiff(pixels, ref)
        errors.append(err[ref[..., 3] > 224, :3].mean())
        assert errors[-1] < 10 and err[..., 3].mean() < 1, (path, f, errors[-1])
    print(
        path.parent.name,
        path.stem,
        len(refs),
        "max RGB mean",
        round(max(errors), 3),
        flush=True,
    )


def run(out):
    source = a.sequence()
    library = {}
    for start, n in STOPS.items():
        key = f"listen{start}"
        poses = sequence(source, start)
        check(source, start, poses)
        library[key] = {
            "title": "闻声回望",
            "n": n,
            "from": "stand",
            "to": "stand",
            "track": [a.track(p) for p in poses],
        }
        pool = [(a.base(p), bug(start, i, p)) for i, p in enumerate(poses)]
        for lion in a.IDS:
            path = (out or a.ROOT / "films") / lion / (key + ".webm")
            refs = [
                a.dress(lion, p, *pair) for p, pair in zip(poses, pool, strict=True)
            ]
            assert np.array_equal(
                refs[0],
                a.dress(
                    lion, source[start], pool[0][0], a.firefly(start, source[start])
                ),
            )
            assert np.array_equal(
                refs[-1], a.dress(lion, source[-1], pool[-1][0], None)
            )
            if out:
                a.encode(path, iter(refs), 17 if lion == "jade" else 23)
            verify(path, refs)
    data = json.dumps(
        library, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
    js = f"for (const id of {json.dumps(a.IDS)}) Object.assign(window.Daily61[id],{data});\n"
    if out:
        (out / "listen_cuts.js").write_text(js, encoding="utf8", newline="\n")
    else:
        assert Path(__file__).with_suffix(".js").read_text("utf8") == js


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="库外复建目录，省略时复核正式十八片")
    args = parser.parse_args()
    if args.out and args.out.resolve().is_relative_to(a.ROOT.parents[2]):
        parser.error("请向库外工作目录导出。")
    run(args.out)
