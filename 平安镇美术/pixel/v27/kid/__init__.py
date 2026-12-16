"""阿禾 · 共享 V2.6 的原格画纸、色表与局部绣样。"""

import sys
from pathlib import Path

# v27 下运行时让公共底稿以 v26.he 命名，不与别的演员包重名。
pixel = str(Path(__file__).resolve().parents[2])
if pixel not in sys.path:
    sys.path.append(pixel)
