"""母左手从左上进入，阿禾右腕由右下接。两根袖口均可覆盖腕后四粒。"""

from PIL import Image

INK = {k: bytes.fromhex(c) + b'\xff' for k, c in zip(
    'xstpLHabcdef',
    ['633940', 'a75c52', 'da896d', 'f2af86', 'ffd1a3', 'ffe1b3', '743943', 'b95750', 'e8836b', 'ffa87c', 'ffd3a0', 'ffe8be']
)}
INK = {k: tuple(v) for k, v in INK.items()}


def stamp(im, x, y, dots):
    px = im.load()
    for j, row in enumerate(dots.strip().splitlines(), y):
        for i, color in enumerate(row, x):
            if color != '.':
                px[i, j] = INK[color]
    return im


# 先露出贴小指的暗面。母掌后半与食、中指的受力处不随近侧拇指一同打开。
BACK = '''
...xttss
..xtpLLps
.xtpLLLLps
xtppLLLLLps
stppLLLLLLpss
.stpLLLHLLLLpss
..stpLLLLLLpppps
...stpLLLLpppLLps
....stpLLpptpLLLps
.....stppptttppLps
.....stppptpstppts
.....stpppppsttptx
......stpppttsttpx
......xttpppssttsx
.......xttpppttsx
........xttpppts
.........xsstss
'''
OPEN = '''
...xttss
..xtpLLps
.xtpLLLLps
xtppLLLLLps
stppLLLLLLpss
.stpLLLHLLLLpss
..stpLLLLLLpppps
...stpLLLLpppLLpss
....stpLLpppppLLLpss
.....stppptttppLLLLpx
.....stpppppstttpppsx
.....stppppptpstssx
......xtpppppptssx
.......xtppttppptx
........xtpptttssx
.........xstpsx
...........xxx
'''
LOOSE = '''
...xttss
..xtpLLps
.xtpLLLLps
xtppLLLLLps
stppLLLLLLpss
.stpLLLHLLLLpss
..stpLLLLLLppppsss
...stpLLLLpppLLLLLps
....stpLLpptppppLLLpx
.....stppptppLpttttsx
.....stpppptsppLLLps
......stpppppptsppps
.......stpppppptsxx
........xttpppptx
.........xsttptx
............xxx
'''
# 小手的虎口露在拇指后。腕从右下续入，掌跟短圆；离手时先伸末两指。
SMALL = '''
...abbca
..acefedba
..bdeeeedca
.abdeeddddb
adeecbdeddca
beeddbceeeda
acddbcddeeeca
.abbcbddeeeda
..bcdcddeeedca
...abccdeeeeda
.....abbcdeeda
........abcda
..........aa
'''
DRAW = '''
....abb
...beedba
..adeeeedb
.bceeedddcb
adeedcbeedca
bdeecbddeeda
acddcbddeeeca
.abaacddeeeda
...abccdeeedca
.....abcdeeeda
.......abceeda
.........acda
..........aa
'''
FREE = '''
...abb
..adeeda.aa
..bdeeecbeeb
.abdeedbdeecb
adeedcbddeeda
bdeedbddeeeca
.acdbcddeeeeda
..aabccdeeedca
.....abcdeeeda
.......abdeeda
.........acda
..........aa
'''
# 近侧母拇：指甲亮点 → 向小指根压紧 → 离开虎口，在食指上方回收。
THUMB = [
    (41, 40, '''
..pLLLpp
.pLLLLLLps
pLLLHLLLpps
.ppLLLLptpps
..tppptstpLps
...stss.stLLps
.........tpHLx
.........xtppx
..........xss
'''),
    (41, 40, '''
..pLLLpp
.pLLLLLLps
pLLLHLLLpps
.ppLLLLptpps
..tppptstpLps
...stss.stLLx
........xpHLx
........xtppx
.........xss
'''),
    (41, 40, '''
..pLLLpp
.pLLLLLLps
pLLLHLLLpps
.ppLLLLptpps
..tppptsppLx
...stsstpLLx
.......xpHLx
.......xtpsx
........xs
'''),
    (41, 40, '''
..pLLLpp
.pLLLLLLps
pLLLHLLLpps
.ppLLLLptpLps
..tppptstpLLps
...stss..tpHLx
..........xtpx
...........xx
'''),
    (41, 40, '''
..pLLLppss
.pLLLLLLLpps
pLLLHLLppLLLps
.ppLLLLpttpHLps
..tppptss.stpps
...stss....xxx
'''),
]
# 小手远侧三指反扣，压住成人掌缘；先松最下的小指。
WRAP = [
    (44, 46, '''
.abb
beedba
acdeea
.beedba
.acdeea
..beedba
...accca
.....aa
'''),
    (44, 45, '''
..aa
.beeba
adeeda
.bcdba
.beeeda
..bccca
..beeeda
...accca
.....aa
'''),
    (44, 45, '''
.aaa
beeda
adeedb
.bcdbb
.beeda
.accca
..beeda
...acca
.....a
'''),
    (45, 46, '''
.abb
beeda
acdda
.bedca
..bcba
...aa
'''),
    (46, 47, '''
.abb
beeda
.bcda
..aa
'''),
]


def child_wrist(stage=1):
    if not 0 <= stage <= 7:
        raise ValueError(stage)
    return 18, 16


def grip(stage=1, layer='both'):
    """可分取 mother / child 的未遮挡稿；合图多一次前后穿插，不可直接叠两张。"""
    child_wrist(stage)
    if layer not in ('both', 'mother', 'child'):
        raise ValueError(layer)
    a = Image.new('RGBA', (80, 80))
    if layer != 'child':
        stamp(a, 35, 35, BACK if stage < 4 else OPEN if stage == 4 else LOOSE)
    if layer != 'mother':
        if stage < 4:
            stamp(a, 48, 47, SMALL)
        elif stage < 6:
            stamp(a, 48 + (stage - 4), 47, DRAW)
        else:
            stamp(a, 50 + (stage - 6), 49, FREE)
        if stage < 5:
            stamp(a, *WRAP[stage])
    if layer != 'child' and stage < 5:
        stamp(a, *THUMB[stage])
    return a
