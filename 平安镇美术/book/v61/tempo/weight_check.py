"""python -B tempo/weight_check.py

仅跑场谱。与原提掌差同谱对照，量屏幕横向逐帧二差（1280 工作格）。
30 和 60 各自比较，窗口从 pivot 前两格开始，保留切入的一拍。
"""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage61 as stage

from tempo.weight import transfer


def previous(a, f, soles):
    return soles[:2, 2] - soles[2:, 2]


def sample(lion):
    """两种频率独立求解。检查原生半格中的整数格与原拍相同。"""
    a = stage.CAST[lion]
    appear, catch, drop, opened = a["beats"]
    start = max(0, a["pivot"] - 2)
    peaks = []
    for rate in (1, 2):
        poses = stage.build(lion, rate)[0]
        assert len(poses) == rate * a["n"]
        x = np.array(
            [
                [stage.screen(p, v)[0] for v in (p.chest, p.hip, p.face[:2])]
                for p in poses
            ]
        )
        foot = np.array(
            [[(*stage.screen(p, pt), lift) for pt, lift in p.feet] for p in poses]
        )
        face = np.array([p.face for p in poses])
        if rate == 1:
            whole = x, foot, face
        else:
            for u, v in zip(whole, (x, foot, face)):
                np.testing.assert_array_equal(u, v[::2])
        peaks.append(np.abs(np.diff(x[start * rate :], n=2, axis=0)).max(axis=0))

    # info / pin 走正式整格、半格分派。以实际牙结独立核对衔行。
    knots = np.array(
        [stage.info(lion, i / 2)["knot"] for i in range(2 * appear, 2 * opened + 1)]
    )
    carried = np.array(
        [
            stage.screen(p, np.asarray(stage.front61.bite(p)))
            for p in poses[2 * catch : 2 * drop + 1]
        ]
    )
    take, put = 2 * (catch - appear), 2 * (drop - appear)
    np.testing.assert_array_equal(knots[take : put + 1], carried)
    assert np.all(knots[put:, 0] == knots[put, 0]), (lion, "letter slides")
    return (
        np.array(peaks),
        foot,
        knots[: take + 1],
        carried,
        knots[put - 1 : put + 2, 0],
    )


def check(lion):
    stage.build.cache_clear()
    try:
        with patch.object(stage, "transfer", previous):
            old, soles, hanging, held, _ = sample(lion)
        stage.build.cache_clear()
        new, feet, suspended, grip, landing = sample(lion)
    finally:
        stage.build.cache_clear()

    np.testing.assert_array_equal(soles, feet)
    np.testing.assert_array_equal(hanging, suspended)
    planted = feet[:, :, 2] == 0
    fixed = planted[1:] & planted[:-1]
    slip = np.linalg.norm(np.diff(feet[:, :, :2], axis=0)[fixed], axis=1).max()
    assert slip < 1e-8, (lion, slip)
    delta = grip - held
    # 放信之后纸面取本次落点。相对前稿，在 960 宽输出上每轴不超过 1 像素。
    assert abs(delta[-1]).max() * 0.75 < 1, (lion, delta[-1])
    assert np.all(new[:, 0] < old[:, 0]), (lion, old, new)
    for fps, before, after in zip((30, 60), old, new):
        print(
            lion,
            fps,
            "chest/hip/head",
            "  ".join(f"{a:.2f}->{b:.2f}" for a, b in zip(before, after)),
        )
    dx, dy = delta[-1]
    print(
        f"  slip {slip:.2g}  hanging and bite match"
        f"  max carry change {np.linalg.norm(delta, axis=1).max():.3f}"
        f"  drop delta {dx:+.3f} {dy:+.3f}"
        f"  x at drop ±0.5 {np.round(landing, 2)}"
    )


if __name__ == "__main__":
    assert stage.transfer is transfer
    for name in stage.CAST:
        check(name)
