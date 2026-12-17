"""V3.0 只改童演员；旧版包按原路径只读加载。"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
