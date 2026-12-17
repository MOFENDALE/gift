"""V3.0 试验。独立进程加载旧版依赖，避免旧版的裸名 kid 指向新角色。"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIXEL = HERE.parents[1]
sys.path[:0] = [str(PIXEL / "v29"), str(PIXEL)]
