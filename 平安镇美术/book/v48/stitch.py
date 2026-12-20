"""V4.8 平展绣衣，左尾右头，上背下腹。

在 V4.5 环境中将 v48 和 v46 加入 PYTHONPATH。于 v48 依次运行
python -B stitch/paint.py 和 python -B stitch/board.py，重建三幅透明
衣片和 panels.jpg。画板使用 Windows 楷体与微软雅黑。
"""

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


@lru_cache(maxsize=3)
def panel(kind):
    """Return shared uint8 straight RGB (560,640,3) and alpha (560,640). Copy before editing."""
    if kind not in ("A", "B", "C"):
        raise ValueError(kind)
    with Image.open(HERE / "stitch" / f"{kind}.png") as im:
        rgb = np.array(im.convert("RGB"))
        alpha = np.array(im.getchannel("A"))
    assert rgb.shape == (560, 640, 3)
    return rgb, alpha
