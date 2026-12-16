"""阿禾 · 过桥，沿用上一版格纸与衣饰。"""

import sys
from pathlib import Path

pixel = str(Path(__file__).resolve().parents[2])
if pixel not in sys.path:
    sys.path.append(pixel)
