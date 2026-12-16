"""python -B -m fine.check WORK [--verify]，WORK/lion 是原演员，WORK/fine 是出图。"""

import argparse
import csv
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageFilter

from fine import locate, refine

root = Path(__file__).resolve().parent
pixel = root.parents[1]
sys.path.insert(0, str(pixel))
from v28.fine.check import POSES, guard, old


def check(im, pose=None):
    original = im.tobytes()
    base = im.resize((384, 384), 0)
    marks, angle = locate(im)
    b = refine(im)
    assert original == im.tobytes()
    # 独立按动作表回投 V2.1 眉帘图集、两眼、嘴，逐格比全幅 alpha 与细分数。
    stats = guard(base, b, marks, pose)
    diff = ImageChops.difference(base, b).convert("RGB")
    y, x = np.nonzero(np.asarray(diff).any(2))
    assert np.asarray(im.getchannel("A").filter(ImageFilter.MinFilter(3)))[y // 2, x // 2].min() == 255
    m, c = marks[:2]
    turn = np.arctan2(c[0] - m[0], m[1] - c[1]) - 0.15
    u = (x - m[0]) * np.cos(turn) + (y - m[1]) * np.sin(turn)
    v = (y - m[1]) * np.cos(turn) - (x - m[0]) * np.sin(turn)
    assert not ((abs(u) < 90) & (v >= 21) & (v <= 90)).any(), "碰鼻或颊须"
    for point in marks:
        assert np.count_nonzero((x - point[0]) ** 2 + (y - point[1]) ** 2 < 23**2) > 20, point
    if pose:
        bx, by = 2 * float(pose["bellU"]) - 0.5, 2 * float(pose["bellV"]) - 0.5
        assert ((x - bx) ** 2 + (y - by) ** 2).min() > 4**2, "碰下铜铃"
    return b, stats, [*np.ravel(marks), angle]


def poses():
    for name, f, label in POSES:
        a = old(f)
        with Image.open(pixel / f"v25/O/{name}.png") as o:
            assert o.tobytes() == a.tobytes()
        b, stats, loc = check(a)
        print(name, stats)
        yield name, f, label, a, b, loc


def tracking(rows, marks):
    # 复算 actor/bake.cjs 的姿态、延迟与各轴，不把 CSV 传给细格画笔。
    def get(key, lag=0):
        return np.array([float(rows[max(0, i - lag)][key]) for i in range(len(rows))])

    def xy(x, y):
        return np.column_stack([x, y])

    def rot(x, y, t):
        return xy(x * np.cos(t) - y * np.sin(t), x * np.sin(t) + y * np.cos(t))

    def residual(name, actual, expected, limit, step):
        delta = actual - expected
        err = np.linalg.norm(delta, axis=1)
        jump = np.linalg.norm(np.diff(delta, axis=0), axis=1)
        print(f"{name}: max {err.max():.3f} F{err.argmax():03d}, step {jump.max():.3f} F{jump.argmax() + 1:03d}")
        assert err.max() < limit and jump.max() < step, name

    m, c, k, t, n, h, w = [marks[:, i : i + 2] for i in range(0, 14, 2)]
    head = xy(167.5 + get("headX") * 8 / 3, 250 + 1 / 6 + get("headY") * 8 / 3)
    deg = np.deg2rad(get("deg"))
    residual("镜", m, head + rot(-19.3, -110.5, deg), 2, 1)
    # 原绘台 trail 的延迟槽实际取 pose[9] = ear；swing 取 pose[2] = headY。
    swing = -0.26 * (get("tail") - get("ear", 6)) - 0.046 * (get("headY", 3) - get("headX"))
    flutter = 1.45 * (get("tail") - get("ear", 4)) + swing
    cap = head + rot(8 / 3, -152, deg) + rot(-12.7, -19.5, deg - 0.13 * flutter + 0.2 * swing)
    residual("球", c, cap, 3, 2)
    hip = xy(get("hx") * 8 / 3, get("hy") * 8 / 3)
    buckle = hip + [263.5, 276.83] + rot(0, 32 / 3, 0.42 * swing) + rot(0, -18.4, 0.77 * swing)
    residual("扣", k, buckle, 1.5, 1)
    residual("结翼角度", np.degrees(w), np.degrees(0.77 * swing[:, None]), 3, 2)
    base = hip + [276.83, 279.5]
    tilt = 0.009 * (get("hy") - get("sy"))
    for a, length in [(1.05 + 0.57 * get("tail"), 8), (0.68 + 0.9 * get("ear", 2), 8), (0.28 + get("ear", 4), 7)]:
        base += rot(0, -length * 8 / 3, tilt + a)
    plume = tilt + 0.05 + 1.4 * get("ear", 6) - 0.4 * get("ear", 4)
    residual("尾", t, base + rot(4.66, -18.83, plume), 2, 2)
    for label, pt, x, y in [("near", n, 190.5, 365), ("hind", h, 201.5, 368)]:
        axis = np.rint((get(label + "X") - 720) * 192 / 250) - np.floor(get("root") + 0.5)
        lift = get(label + "Lift") * 192 / 250
        residual(label, pt, xy(x + axis * 2, y - lift * 2), 4, 2.5)


def run(work, verify):
    with (root.parent / "lion/track.csv").open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 510
    assert not work.resolve().is_relative_to(pixel.parents[1]), "序列须在仓库外"
    folder = work / "fine"
    if not verify:
        folder.mkdir(exist_ok=True)
    seen = {}
    src, dst = sha256(), sha256()
    counts = []
    marks = []
    flicker = []
    prev_base = prev_fine = None
    for i, row in enumerate(rows):
        assert int(row["frame"]) == i
        path = folder / f"{i:03d}.png"
        with Image.open(work / "lion" / path.name) as im:
            try:
                b, stats, loc = check(im, row)
            except (AssertionError, ValueError):
                print("F", i)
                raise
            a = im.tobytes()
        if not verify:
            b.save(path, compress_level=1)
        with Image.open(path) as out:
            raw = out.tobytes()
            assert out.size == b.size and out.mode == "RGBA" and raw == b.tobytes(), i
        # 只比较 A 完全不变的实色母格；记录 B 在这些区域引入的相邻格变化。
        base = np.frombuffer(a, np.uint32).reshape(192, 192)
        fine = np.frombuffer(raw, np.uint8).reshape(384, 384, 4).astype(np.int16)
        if prev_base is not None:
            still = (base == prev_base).repeat(2, 0).repeat(2, 1) & (fine[:, :, 3] == 255)
            flicker.append(np.abs(fine - prev_fine).max(axis=2)[still].mean())
        prev_base, prev_fine = base, fine
        key = sha256(a).digest()
        result = sha256(raw).digest()
        assert seen.setdefault(key, result) == result
        src.update(a)
        dst.update(raw)
        counts.append(stats)
        marks.append(loc)
    print("A/B", len(seen), len(set(seen.values())), np.min(counts, axis=0), np.max(counts, axis=0))
    print(src.hexdigest(), dst.hexdigest())
    tracking(rows, np.array(marks))
    print("实色同粒变化均值峰值", max(flicker), int(np.argmax(flicker)) + 1)
    assert max(flicker) < 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, nargs="?")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    list(poses())
    if args.work:
        run(args.work, args.verify)
