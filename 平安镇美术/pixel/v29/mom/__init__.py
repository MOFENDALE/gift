"""林晚娘 · 桥上。旧版只读取配色和分件字模。"""

import sys
from pathlib import Path

pixel = str(Path(__file__).resolve().parents[2])
if pixel not in sys.path:
    sys.path.append(pixel)
