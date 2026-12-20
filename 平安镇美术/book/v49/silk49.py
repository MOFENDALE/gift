"""金绣 · 平展腹绸，左尾右胸，上沿收入原披边。"""

from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image


@cache
def panel():
    """Shared straight uint8 RGB and alpha. Copy before modifying."""
    with Image.open(Path(__file__).with_name("silk") / "silk.png") as im:
        assert im.mode == "RGBA" and im.size == (640, 560)
        return np.array(im.convert("RGB")), np.array(im.getchannel("A"))
