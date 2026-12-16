"""沈阿婆 · 银髻、短身棉袄与绣围裙。材料取自同项目 V26。"""

import sys
from functools import lru_cache
from pathlib import Path

from portrait27 import face

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'v26' / 'shen'))
# 统一载入同项目原有材料，避免调用各层时依赖先后导入顺序。
import hands
import sleeve
from ink import Paper
from jacket import SIDE, collar, far_rest, near_rest
from paint import rocking, shifts, thread
from robe import apron, far_leg, hem, near_leg
from room import gate
from sleeve import tween, weave

__all__ = [
    'HERE',
    'SIDE',
    'Paper',
    'apron',
    'chest',
    'far_leg',
    'gate',
    'hands',
    'head',
    'hem',
    'near_leg',
    'near_rest',
    'rocking',
    'shifts',
    'sleeve',
    'stand',
    'thread',
    'tween',
    'weave',
]


def coat(p):
    p.bands('''#abcdefedcba#
71 106 107 108 110 112 113 114 117 119 121 123 124 125 126
76 97 98 99 101 102 104 111 115 123 128 131 133 134 135
80 91 92 93 95 97 100 105 109 117 129 137 141 143 144
85 86 87 89 90 94 98 101 104 116 130 141 147 148 149
96 83 84 85 88 92 97 100 104 119 131 142 146 149 150
104 82 83 84 87 93 97 99 106 122 132 139 145 147 148
110 83 84 85 89 92 96 96 96 113 128 136 143 146 147
115 85 86 87 91 96 101 101 101 107 118 131 142 144 145
118 87 88 89 94 101 101 101 101 111 122 134 140 143 144
124 88 89 91 92 98 104 104 104 107 119 129 138 142 143
130 91 92 93 95 101 107 107 107 114 124 131 136 141 142
136 96 97 98 100 101 105 106 106 113 122 126 134 137 138''')
    p.silk('c', 117, 103, 123, 109, 135, 113)
    p.silk('f', 116, 103, 122, 108)
    p.silk('c', 89, 106, 94, 112, 102, 114, 115, 114, 126, 112)
    p.silk('b', 98, 113, 113, 115, 123, 114)
    p.silk('e', 103, 117, 115, 117, 128, 114)
    p.silk('c', 97, 124, 121, 122, 128, 118)
    p.silk('f', 113, 124, 125, 121)
    for j, c in enumerate('abtqa'):
        p.silk(c, 106 + j, 86, 96 + j, 93, 91 + j, 100, 90 + j, 109, 93 + j, 116, 95 + j, 129)
    for x, y in ((95, 95), (89, 106), (93, 119)):
        p.dots(x, y, '...q..qq./.qvtqstus/ruv!urtsq/qrsurtqq/...q')
    p.dots(106, 96, '...c..e/..edd.dee/...efefee/...dfv!ec/.deefdfee/.ed..ced./....edd')
    p.silk('c', 112, 101, 121, 98, 126, 93)
    p.dots(117, 99, '.ee./..de/..d..d')
    p.dots(121, 91, '.ed.c/edffe/.dfed/...e')
    p.dots(115, 95, '..e/eef/eec')


def paste(im, src, x, y):
    im.paste(src, (x, y), src)


@lru_cache(None)
def head(eye='soft', lip='soft', turn=0, tip=0, swing=0):
    p = Paper()
    face(p, eye, lip, turn, tip, swing)
    return p.im


@lru_cache(None)
def chest():
    im = thread(coat).copy()
    paste(im, thread(collar), 0, 14)
    return im


def stand():
    im = thread(far_leg, near_leg).copy()
    shifts(im, thread(far_rest), [(69, (-2, 12)), (101, (-4, 11)), (155, (-3, 10))])
    paste(im, thread(hem), 0, 10)
    paste(im, chest(), 0, 0)
    paste(im, thread(apron), 0, 10)
    shifts(im, thread(near_rest), [(69, (2, 12)), (105, (4, 10)), (143, (3, 8)), (164, (3, 8))])
    paste(im, head(), 0, 0)
    return im


if __name__ == '__main__':
    stand().save(HERE / 'stand.png')
