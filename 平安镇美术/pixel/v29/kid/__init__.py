"""阿禾 · 冬桥。只读调用旧版点阵原画。"""

import sys
from pathlib import Path

pixel = str(Path(__file__).resolve().parents[2])
if pixel not in sys.path:
    sys.path.append(pixel)
