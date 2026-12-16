"""同项目上版材料入口。先由 paint27 引入 V26 染色和旧绣片，再取掌稿与门堂。"""

import sys

from motion28 import HERE

sys.path.insert(0, str(HERE.parents[1] / 'v27' / 'elder'))
# isort: off
from paint27 import Paper, apron, chest, far_leg, hem, near_leg, rocking, shifts, thread
from portrait27 import CROWN, FAR, KNOT, MOUTH, NEAR, PIN
from floor27 import stage
from welcome import BEATS, POSES
from ink import INK
from jacket import REST
from sleeve import TRIM

__all__ = [
    'BEATS',
    'CROWN',
    'FAR',
    'INK',
    'KNOT',
    'MOUTH',
    'NEAR',
    'PIN',
    'POSES',
    'REST',
    'TRIM',
    'Paper',
    'apron',
    'chest',
    'far_leg',
    'hem',
    'near_leg',
    'rocking',
    'shifts',
    'stage',
    'thread',
]
