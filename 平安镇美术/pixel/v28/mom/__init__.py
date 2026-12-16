"""晚娘共用绘制接口。V27 的簪、脸与衣绣底稿，V28 的掌与动态关节。"""

import sys
from pathlib import Path

pixel = str(Path(__file__).resolve().parents[2])
if pixel not in sys.path:
    sys.path.append(pixel)
from v27.mom import Paper, boot, dress, face, ink, render, sleeve

__all__ = ["Paper", "boot", "dress", "face", "ink", "render", "sleeve"]
