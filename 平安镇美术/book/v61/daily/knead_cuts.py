"""从踩奶三处双撑收掌回站。首格含原片触摸姿，末格是原站姿。"""

import argparse
import json
from copy import deepcopy
from pathlib import Path

import av
import cv2 as cv
import knead as k
import numpy as np
import relax

# 每次移动只有一只掌。近前在画左。F034 右掌后缘虽已抬，趾心仍在原站位。
# 起腕、落实、弧高。近腕下探后抱回，远腕走短弧收进胸前。
STEPS = {
    34: ((3, 5, 14, 29),),
    82: ((3, 2, 8, 21), (1, 9, 17, 29)),
    122: ((3, 1, 8, 25), (1, 9, 17, 27)),
}

# 髋、肩、负重。两个前掌都要收时，先让远肩接住重心，近趾压稳才换远腕。
BODY = {
    34: (
        (2, 414, 431, 641, 479, 0.57),
        (7, 409, 428, 665, 452, 0.28),
        (11, 403, 430, 661, 441, 0.10),
        (15, 402, 434, 649, 449, 0.19),
    ),
    82: (
        (3, 416, 423, 678, 480, 0.59),
        (7, 404, 424, 655, 450, 0.22),
        (10, 401, 432, 642, 457, 0.36),
        (14, 405, 431, 646, 441, 0.09),
        (17, 405, 434, 653, 447, 0.16),
    ),
    122: (
        (3, 398, 426, 672, 457, 0.30),
        (7, 400, 431, 652, 445, 0.17),
        (10, 405, 436, 640, 455, 0.34),
        (14, 407, 431, 647, 441, 0.09),
        (17, 404, 434, 653, 447, 0.16),
    ),
}

# 头心、倾角、耳角。压垫后的头颈先走完半拍，再往手指的方向抬。
HEAD = {
    34: (
        (2, 667, 336, -6, 2),
        (8, 696, 305, 1, 10),
        (12, 704, 296, 2, -3),
        (15, 699, 303, 0, 1),
    ),
    82: (
        (2, 698, 360, 5, 8),
        (8, 707, 311, 3, -2),
        (11, 694, 315, -2, 5),
        (15, 695, 298, -1, 1),
        (17, 699, 300, 0, -1),
    ),
    122: (
        (2, 708, 346, 5, 0),
        (8, 704, 299, 3, 10),
        (11, 691, 312, -2, 3),
        (15, 696, 297, -1, -2),
        (17, 699, 300, 0, 1),
    ),
}


def retract(p, stand, f, t):
    p.press *= 1 - k.ease(t / (5 if f == 34 else 7))
    p.peel *= 1 - k.ease(t / 4)
    for i, up, down, height in STEPS[f]:
        p.press[i] *= 1 - k.ease(t / up)
        p.peel[i] = max(p.peel[i], k.bell(t, max(0, up - 3), up, up + 3))
        if t <= up:
            continue
        foot = p.feet[i][0]
        target = stand.feet[i][0]
        if t >= down:
            foot[:] = target
            p.ground[i] = target[1]
            p.press[i] = (0.34 if i == 3 else 0.18) * k.bell(
                t, down, down + 1, down + (3 if i == 3 else 2)
            )
            continue
        u = (t - up) / (down - up)
        lift = (4 * u * (1 - u)) ** 1.7
        foot += (target - foot) * k.ease(u)
        p.ground[i] = foot[1]
        foot += [(-6 if i == 3 else 4) * lift, -height * lift]
        p.feet[i] = (foot, lift * height / 70)
        p.phase[i] = u
        p.press[i] = 0


def sequence(source, f):
    def axes(p):
        return (*p.hip, *p.chest, p.load)

    def head(p):
        return (*p.face[:2], p.face[3], p.ear)

    last = 17 if f == 34 else 19
    before, start, stand = source[f - 1], source[f], source[-1]
    poses = [deepcopy(start)]
    for t in range(1, last):
        p = deepcopy(start)
        hx, hy, cx, cy, p.load = k.key(
            t,
            (-1, *axes(before)),
            (0, *axes(start)),
            *BODY[f],
            (last, *axes(stand)),
            (last + 1, *axes(stand)),
        )
        p.hip[:] = hx, hy
        p.root[:] = hx - 25, hy - 12
        p.chest[:] = cx, cy
        p.flow_gain = k.ease((last - t) / 11)
        lag = poses[t - 4] if t >= 4 else source[f + t - 4]
        p.hem = stand.hem + p.flow_gain * (
            0.22 * (lag.chest[1] - cy) + 2 * np.sin(0.157 * (f + t))
        )
        x, y, roll, p.ear = k.key(
            t,
            (-1, *head(before)),
            (0, *head(start)),
            *HEAD[f],
            (last, *head(stand)),
            (last + 1, *head(stand)),
        )
        p.face[:2] = x, y
        p.face[3] = roll
        p.face[4:6] *= 1 - k.ease(t / 5)
        p.face[6] += (stand.face[6] - p.face[6]) * k.ease((t - 2) / 12)
        p.lid *= 1 - k.ease((t - (1 if f == 82 else 0)) / 7)
        retract(p, stand, f, t)
        poses.append(p)
    poses.append(deepcopy(stand))
    # Give the cloth solver its incoming velocity without editing the parent poses.
    history = deepcopy(source[f - 10 : f])
    k.draw.girth61.prepare("red", history + poses, 1)
    poses[0].girth = start.girth.copy()
    return relax.prepare(source, f, poses)


def metadata(series):
    items = {
        f"knead{f}": {
            "n": len(poses),
            "title": "收掌回望",
            "from": "stand",
            "to": "stand",
            "track": [k.track(p) for p in poses],
        }
        for f, poses in series.items()
    }
    return (
        ";for(const lion of Object.values(window.Daily61))Object.assign(lion,"
        + json.dumps(items, ensure_ascii=False, separators=(",", ":"))
        + ")\n"
    )


def check_motion(source, f, poses):
    for p, ref in ((poses[0], source[f]), (poses[-1], source[-1])):
        assert k.track(p) == k.track(ref)
        for bg in (0, 255):
            assert np.array_equal(k.matte(p, bg), k.matte(ref, bg))
    for t, p in enumerate(poses):
        assert sum(lift == 0 for _, lift in p.feet) >= 3
        for i, (pt, lift) in enumerate(p.feet):
            if lift:
                assert i % 2 and pt[1] < p.ground[i] and not p.press[i]
            else:
                assert pt[1] == p.ground[i]
                if t and not poses[t - 1].feet[i][1]:
                    assert np.array_equal(pt, poses[t - 1].feet[i][0]), (f, t, i)
    for i, up, down, _ in STEPS[f]:
        assert all(p.feet[i][1] > 0 for p in poses[up + 1 : down])
        assert np.array_equal(poses[down].feet[i][0], source[-1].feet[i][0])
    lines = np.stack([k.silk.spine(p) for p in [source[f - 1], *poses]])
    assert np.allclose(
        np.linalg.norm(np.diff(lines, axis=1), axis=2), k.silk.LENGTH / len(k.silk.T)
    )
    velocity = np.diff(lines[:, -1], axis=0)
    speed = np.linalg.norm(velocity, axis=1)
    assert max(speed) < 20 and np.linalg.norm(velocity[0] - velocity[1]) < 5
    print(f, len(poses), "peak tail step", max(speed), flush=True)


def check_film(path, poses, refs, lion):
    with av.open(path) as src:
        v = src.streams.video[0]
        assert len(src.streams) == 1 and v.name == "vp9" and v.average_rate == 30
    previous = None
    worst = 0
    for t, (frame, p) in enumerate(zip(k.read(path), poses, strict=True)):
        assert abs(frame.time * 30 - t) < 0.016
        raw = frame.to_ndarray(format="rgba")
        assert raw.shape == (540, 960, 4) and not np.array_equal(raw, previous)
        previous = raw
        alpha = raw[..., 3]
        assert max(alpha[[0, -1]].max(), alpha[:, [0, -1]].max()) <= 12
        assert np.sum(alpha > 224) > 85_000
        if t in refs:
            ref = k.dress(lion, p, refs[t])
            ink = ref[..., 3] > 224
            assert cv.absdiff(alpha, ref[..., 3]).mean() < 1
            worst = max(worst, cv.absdiff(raw[ink, :3], ref[ink, :3]).mean())
    assert worst < 10
    return worst


def bake(root, check_only):
    source = k.sequence()
    series = {f: sequence(source, f) for f in STEPS}
    for f, poses in series.items():
        check_motion(source, f, poses)
        samples = (0, 5, 13, len(poses) - 1)
        shared = {
            i: k.base(p) for i, p in enumerate(poses) if not check_only or i in samples
        }
        refs = {i: shared[i] for i in samples}
        for lion in k.IDS:
            path = root / "films" / lion / f"knead{f}.webm"
            if not check_only:
                frames = (k.dress(lion, p, shared[i]) for i, p in enumerate(poses))
                k.draw.write_frames(path, frames, 17 if lion == "jade" else 23)
            error = check_film(path, poses, refs, lion)
            print(f, lion, path.stat().st_size, round(error, 3), flush=True)
    script = root / "daily/knead_cuts.js"
    table = metadata(series)
    if not check_only:
        script.parent.mkdir(exist_ok=True)
        script.write_text(table, encoding="utf8", newline="\n")
    assert script.read_text("utf8") == table


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=k.ROOT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    bake(args.out, args.check)
