"""小院开门三秒。眨眼前蓄势，眼睛再看人时梢尖轻折，留出每个触摸出口。"""

import sys
from pathlib import Path
from types import FunctionType, SimpleNamespace

import numpy as np
from acting import ROOT
from atelier60 import IDS, bake, read
from costume import paint
from driver import body56, produce

sys.path.insert(1, str(ROOT))
import companion  # isort: skip
import girth61  # isort: skip
import silk as tail  # isort: skip
from seams.eyes import daily as tint  # isort: skip

paint = tail.bind(paint)


# 两次发力的方向、幅度和眨眼后回看的时机。小院的静息幅度低于招呼和赠礼。
CUES = {
    "red": (-0.16, 0.39, 53),
    "black": (0.12, -0.32, 58),
    "gold": (0.00, 0.29, 56),
    "white": (-0.09, -0.27, 60),
    "jade": (0.21, 0.41, 54),
    "pink": (0.16, -0.42, 52),
}

layer = FunctionType(
    companion.layer.__code__,
    dict(
        companion.layer.__globals__,
        tail=tail,
        body56=SimpleNamespace(legs=body56.legs, trunk=girth61.trunk),
    ),
)


def opening(lion):
    first, second, beat = CUES[lion]
    poses = [companion.standing(bake.pose("idle", f)) for f in range(90)]
    girth61.prepare(lion, poses, 1)
    for f, p in enumerate(poses):
        # F044 可直接走 exit44，F079 后任意格可切片。两边都要静速接旧画。
        p.flow_gain = 0
        if 20 < f < 44 or 44 < f < 79:
            a, b, force, at = (20, 44, first, 28) if f < 44 else (44, 79, second, beat)
            u = (f - a) / (b - a)
            gate = (4 * u * (1 - u)) ** 2
            t = (f - at - np.array([0, 1, 2, 4, 6])) / 6
            bend = force * gate * (np.exp(-t * t) - 0.38 * np.exp(-((t - 1.5) ** 2)))
            p.fan += bend * [0.04, 0.16, 0.35, 0.78, 1.2]
            p.wag -= bend[1]
            if f > 44:
                p.flow_gain = gate
    return tail.prepare(lion, "intro", poses)


def draw(lion, p, shared=None, frame=None):
    if shared is not None and frame in shared:
        actor = shared[frame].copy()
    else:
        actor = produce.composite(*(layer(p, 1920, bg) for bg in (0, 255)))[1]
        # 首次挑尾之前和所有共用出口完全同姿，复用未着色原画。
        if shared is not None and (frame <= 20 or frame == 44 or frame >= 79):
            shared[frame] = actor.copy()
    if lion != "red":
        tint(actor, p, lion, "idle", paint)
    return actor


def check(lion):
    poses = opening(lion)
    tips = []
    for f, p in enumerate(poses):
        base = companion.standing(bake.pose("idle", f))
        assert np.array_equal(base.face, p.face)
        if f <= 20 or f == 44 or f >= 79:
            assert (
                p.flow_gain == 0
                and p.wag == base.wag
                and np.array_equal(p.fan, base.fan)
            )
        line = tail.spine(p)
        if f <= 44 or f >= 79:
            assert np.array_equal(line, tail.tail.spine(p))
        np.testing.assert_allclose(
            np.linalg.norm(np.diff(line, axis=0), axis=1), tail.LENGTH / 80
        )
        tips.append(line[-1, :2] - line[0, :2])
    height = np.ptp(np.array(tips)[:, 1])
    step = np.linalg.norm(np.diff(tips, axis=0), axis=1).max()
    assert 25 < height < 60 and step < 13, (lion, height, step)
    print(lion, "height", round(height, 2), "step", round(step, 2), flush=True)
    return poses


if __name__ == "__main__":
    shared = {}
    for lion in sys.argv[2:] or IDS:
        assert lion in IDS
        poses = check(lion)
        if len(sys.argv) > 1:
            from encode import encode

            folder = Path(sys.argv[1]).resolve()
            assert not folder.is_relative_to(ROOT.parents[2])
            path = folder / lion / "intro.webm"
            encode(
                path,
                (draw(lion, p, shared, f) for f, p in enumerate(poses)),
                17 if lion == "jade" else 23,
            )
            for f, frame in enumerate(read(path)):
                assert abs(30 * frame.time - f) < 0.02
                assert frame.to_ndarray(format="rgba")[:, :, -1].max() == 255
            assert f == 89
