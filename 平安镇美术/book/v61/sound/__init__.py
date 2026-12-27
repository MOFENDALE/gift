"""《六狮迎春》V6.1 原创声轨。每格 1600 个 48 kHz 立体声采样。"""

import numpy as np

from stage61 import CAST  # isort: skip

from . import scores
from .timbre import SR, STEP, Band, Foley, Stage

__all__ = ["SR", "STEP", "mix", "stems"]

# 鼓身尺度、合奏、两轨随机种子、母线推力。时长跟随同场表演。
ACTS = {
    "red": ((1, 1), scores.red, 6101, 1.87),
    "black": ((6, 5), scores.black, 6103, 1.44),
    "gold": ((13, 12), scores.gold, 6105, 2.23),
    "white": ((5, 6), scores.white, 6107, 2.57),
    "jade": ((9, 10), scores.jade, 6109, 1.81),
    "pink": ((7, 8), scores.pink, 6111, 2.12),
}


def stems(lion):
    """返回打击、拟音两轨。共用母线增益，逐样相加即 mix。"""
    frames = CAST[lion]["n"]
    size, score, seed, drive = ACTS[lion]
    drums = Stage(seed, frames, size)
    moves = Stage(seed + 1, frames)
    foley = Foley(moves)
    foley.breeze(frames, 340 if lion == "white" else 480)
    score(Band(drums), foley)
    foley.contacts(lion)
    a, b = drums.finish(), moves.finish()
    # 左右联动软限幅，保留每次落掌和铃声的方位。
    peak = np.maximum(np.max(np.abs(a + b), axis=1, keepdims=True), 1e-9)
    gain = np.tanh(peak * drive)
    gain *= 0.85 / gain.max()
    gain /= peak
    return a * gain, b * gain


def mix(lion):
    """按场名返回从 F000 起的 C 连续 float32 立体声 PCM。"""
    drums, moves = stems(lion)
    return drums + moves
