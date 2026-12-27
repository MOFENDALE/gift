"""站立摸头、伏地受抚和轻蹭。沿原接点画一份柔尾原身，再分别换装。"""

import argparse
from pathlib import Path

import av
import cv2 as cv
import numpy as np

import draw  # isort: skip
import arrival
import companion
import girth61
import silk
from atelier60 import IDS, LIB, bake, catalog, read
from costume import paint
from drive import ease
from driver import produce
from encode import encode

BEATS = {"pet": (24, 39, 60), "stroke": (23, 52, 73), "nuzzle": (30, 49, 70)}
standing = silk.bind(arrival.layer)
dress = silk.bind(paint)


def sequence(key):
    n = LIB[key]["n"]
    poses = [bake.pose(key, f) for f in range(n)]
    if key == "pet":
        poses = [companion.standing(p) for p in poses]
    girth61.prepare("red", poses, 1)
    for f, p in enumerate(poses):
        p.flow_gain = ease(min(f, n - 1 - f) / 10)
        if key == "pet":
            # 同一站姿从两段不同的胸髋历史进入。只收余势，不重置腹绒画层。
            p.girth *= ease(min(abs(f - 24), abs(f - 60)) / 5)
    silk.prepare("red", key, poses)
    assert [catalog.track(key, p) for p in poses] == LIB[key]["track"]
    return poses


def base(key, p):
    if key == "pet":
        pair = (standing(p, 1920, bg) for bg in (0, 255))
    else:
        pair = (draw.layer(np.full((720, 1280, 3), bg, np.uint8), p) for bg in (0, 255))
    return produce.composite(*pair)[1]


def colour(lion, key, p, rgba):
    return rgba if lion == "red" else draw.tint(rgba.copy(), p, lion, key, dress)


def build(folder, key):
    poses = sequence(key)
    # 一次只留一段的原身（最多 178 MiB），六个编码器依次打开。
    frames = [base(key, p) for p in poses]
    if key == "pet":
        assert np.array_equal(frames[24], frames[60])
    assert np.array_equal(frames[0], frames[-1])
    for lion in IDS:
        path = folder / lion / (key + ".webm")
        tinted = (colour(lion, key, p, a) for p, a in zip(poses, frames, strict=True))
        encode(path, tinted, 17 if lion == "jade" else 23)
        print(lion, key, len(poses), path.stat().st_size, flush=True)


def check_poses(key, poses):
    for f, p in enumerate(poses):
        old = bake.pose(key, f)
        assert np.array_equal(p.face, old.face) and (p.ear, p.lid) == (old.ear, old.lid)
        assert np.array_equal(p.fan, old.fan) and p.wag == old.wag
        for (pt, h), (origin, _) in zip(p.feet, poses[0].feet, strict=True):
            assert not h and np.array_equal(pt, origin)
    for p in (poses[0], poses[-1]):
        assert p.flow_gain == 0 and p.silk is None

    chain = np.stack([silk.spine(p) for p in poses])
    lengths = np.linalg.norm(np.diff(chain, axis=1), axis=2)
    np.testing.assert_allclose(lengths, silk.LENGTH / len(silk.T))
    tip = chain[:, -1, :2] - chain[:, 0, :2]
    step = np.linalg.norm(np.diff(tip, axis=0), axis=1).max()
    travel = np.ptp(tip, axis=0)
    assert travel[1] > 20 and step < 9, (key, travel, step)
    print(key, "relative tip travel xy / max step", travel, step, flush=True)
    # 站立松垂，卧下轻挑。以尾根为原点，排除整只身体升降的影响。
    node, peak = (40, np.argmax) if key == "pet" else (56, np.argmin)
    mid = peak(chain[:, node, 1] - chain[:, 0, 1])
    end = peak(tip[:, 1])
    assert 0 < end - mid <= 6, (key, mid, end)
    print(key, "bend / tip frames", mid, end)
    if key == "pet":
        # F060 回到 F024 时，比较前后两步的整条尾线，不只核对尖端。
        assert np.array_equal(chain[24], chain[60])
        v = np.diff(chain[[59, 24, 25], :, :2], axis=0)
        speed = np.linalg.norm(v, axis=2).max()
        change = np.linalg.norm(v[1] - v[0], axis=1).max()
        assert speed < 1 and change < 1, (speed, change)
        print("loop F059/024/025 max step / velocity change", speed, change)


def error(a, b):
    ink = (a[:, :, 3] > 224) & (b[:, :, 3] > 224)
    assert ink.sum() > 65000
    return np.array(
        [
            cv.absdiff(a[ink, :3], b[ink, :3]).mean(),
            cv.absdiff(a[:, :, 3], b[:, :, 3]).mean(),
        ]
    )


def hook_centre(rgba):
    # 两个回环接点的弯梢，固定取窗以免把位移一起抵消。
    m = cv.moments(rgba[150:310, 90:263, 3])
    return np.array([m["m10"], m["m01"]]) / m["m00"]


def check(folder, key):
    poses = sequence(key)
    check_poses(key, poses)
    n = len(poses)
    refs = {f: base(key, poses[f]) for f in (0, *BEATS[key], n - 1)}
    join = ("idle", 0, 1920) if key == "pet" else ("settle", 95, 1280)
    assert np.array_equal(refs[0], bake.draw(*join)[1]), (key, join)
    assert np.array_equal(refs[0], refs[n - 1])
    for lion in IDS:
        path = folder / lion / (key + ".webm")
        with av.open(path) as movie:
            s = movie.streams.video[0]
            assert len(movie.streams) == 1 and s.name == "vp9" and s.average_rate == 30
            assert [
                f for f, pkt in enumerate(movie.demux(s)) if pkt.is_keyframe
            ] == list(range(0, n, 15))
        targets = {f: colour(lion, key, poses[f], a) for f, a in refs.items()}
        assert np.array_equal(targets[0], targets[n - 1])
        if key == "pet":
            assert np.array_equal(targets[24], targets[60])
        prev = None
        worst = np.zeros(3)
        for f, (image, p) in enumerate(zip(read(path), poses, strict=True)):
            assert abs(image.time * 30 - f) < 0.016
            rgba = image.to_ndarray(format="rgba")
            assert rgba.shape == (540, 960, 4) and not np.array_equal(prev, rgba), (
                path,
                f,
            )
            prev = rgba
            alpha = rgba[:, :, 3]
            assert max(alpha[[0, -1]].max(), alpha[:, [0, -1]].max()) <= 12
            if f in targets:
                ref = targets[f]
                x, y = np.rint(silk.spine(p)[61, :2] * 0.75).astype(int)
                box = np.s_[y - 80 : y + 80, x - 80 : x + 80, 3]
                plume = cv.absdiff(rgba[box], ref[box]).mean()
                worst = np.maximum(worst, [*error(rgba, ref), plume])
            if key == "pet" and f == 24:
                entry = rgba
            if key == "pet" and f == 60:
                delta = error(entry, rgba)
                drift = np.linalg.norm(hook_centre(entry) - hook_centre(rgba))
                assert drift < 0.1 and np.all(delta < [8, 1]), (path, drift, delta)
                print(lion, "decoded loop drift / RGB / alpha", drift, delta)
        assert np.all(worst < [10, 1, 3]), (path, worst)
        print(lion, key, n, "max RGB / alpha / tail alpha", worst, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not set(args.keys) <= BEATS.keys():
        parser.error("Unknown gesture")
    for key in args.keys or BEATS:
        (check if args.check else build)(args.folder, key)
