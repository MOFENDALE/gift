"""双丫髻 · 髻顶 86，颅顶 92，下巴 125。"""

from .ink import paper, stamp

BUN = """
.....kkkkkk
...kkppuuupkk
..kbpusssupppk
.kbpussuppbuupk
.kbpuupbkpussbk
kbpupbbkpusupbbk
kbppbkbpusupbbpk
kbpbkbpuupbppubk
kbbkbpppbbpuupbk
.kbppbbbpupbbbk
.kbbbbbpuppbbk
..kbbpuppbbkk
...kkpbbkkk
.....kkk"""

THREE = """
...........kkkkkkkkkk
........kkkppuuuuupppkk
......kkppuuuuuppppppbpkk
.....kppuuuppppppuuuuuuppk
....kpupuppbppuuuuuuppbpppk
...kpuppbbppuussupppppbpuupk
..kppbpbbpusssupppbpuupppuspk
..kpbkbpuussuppbbpuuuppuppupk
.kpbbbpussuppbbbuupppuppupppbk
.kpbkpusuppbbbpuppbpuppbupppbk
kbpbkpuupbbbpuuppbpuppbbupppbbk
kbpbpppbbkpuppbbbpuppbbpupppbbk
kbbpuppbbpuppbbbpuppbbkpuppbpbk
kbpuppkbpppbbkbpuppbbkbbpbbkpbbk
kbppbbkppbbkkbpbbkbkbbXkbpkXbbbk
kbbpbkbbbkXXbkkXYXkYYZZXkbYZkkbk
kbppkkbbkYZUXYZZZZYUUUUZXZUUZkbk
.kbbkbpkXZZUUUUUUUUUVVVUUUVUUYk
.kbkkbpXZZUUUUUVVVVVVVVVVVVVVUY
.kbYZkpkYZUUUVVVVVVVVVVVVVWVVVY
.kYUVYbkYZUUVVVVVVVVVVVVVVWVVVY
.kYUZUbkYZUUVVVVVVVVVVVVVVWVVVY
..XYnYXkYZUUVVVVVVVVVVVVVVWVVVY
..XYZZXbXZUUVVVVVVVVVVVVVVWVVVY
...XUUYXZZUUUVVVVVVVVVVVVWVVVUY
...kYXbXZUUUUUVVVVVVVVVVVVVVUUX
....kbkXYZZUUUUVVVVVVVVVVVVUZZX
....kkk.XZZZUUUUVVVVVVVVVVVUZX
.........XYZUUUUUVVVVVVVVVVZY
..........XYZZUUUVVVVVVVVUZY
...........XXYZZUUUVVVVVUZY
.............XXYZUUUVVVUZY
...............XXYYZUUZYX
...................XXXX"""

# 纸花双结与珠穗，远边只露一半。
FLOWER = """
...qrrq...q
..qvhvtqqvq
.qthfftyfgqq
qrvfyfyvtvhrq
.arvytvhvccq
..qryycqryq
..yg..ayq
..q....q
.TJ.."""


def beads(im, x, swing):
    stamp(im, x, 103, "q/TJ/TJ/TJ")
    stamp(im, x + min(0, swing), 107, "q" * (abs(swing) + 2))
    stamp(im, x + swing, 108, ".y/.q/.T/THJ/TJ/.T")


def face(mood="rest", blink=0, gaze=0, swing=0):
    im = paper()
    stamp(im, 4, 87, BUN)
    stamp(im, 11, 95, FLOWER)
    stamp(im, -22, 86, BUN)
    stamp(im, -15, 92, THREE)
    stamp(im, 15, 108, "X/UY/UY/VY/VY/VY/VY/VY/UY/ZY/Y")
    stamp(im, -22, 96, FLOWER)
    beads(im, -20, swing)
    stamp(im, -15, 102, "qy/.qgg/..qy")
    stamp(im, -10, 116, "g/fy/q")
    stamp(im, -5, 117, "nUnnn/.jnnU")
    stamp(im, 14, 117, "nnU/.n")
    stamp(im, 7, 115, "W/.W/.Z")
    if mood == "wow":
        stamp(im, -5, 108, "..YXXXY/.XY...ZY")
        stamp(im, 10, 108, ".YXXY/XZ...Y")
    else:
        stamp(im, -5, 109, "..YXXXY/YY....Z")
        stamp(im, 10, 109, "..YXXY/.Y....Z")
    if mood == "laugh":
        stamp(im, -6, 112, "....XX/.Xbkkkb/Xb...ZX")
        stamp(im, 10, 112, "..XX/.bkkb/X...b")
    elif blink == 2:
        stamp(im, -6, 113, "X....../.bXXXbbX/..ZYYZ")
        stamp(im, 10, 113, ".....X/XbbbX/.ZYZ")
    else:
        drop = int(blink == 1)
        stamp(
            im, -6, 111 + drop, "...YXXXZ/XbkkkkkkX/.XkLLLLLX/..YLLLLLU/..ZLLLLW/...UZZ"
        )
        stamp(im, 10, 111 + drop, "..YXX/.bkkkb/XLLLLX/LLLLLX/WLLLZ/.ZZU")
        iris = "kLkk/kIIk/iiiY" if drop else "kLkk/kIIk/kIIk/iiiY"
        stamp(im, -2 + gaze, 113 + drop, iris)
        stamp(im, 12 + gaze, 113 + drop, "kLk/kIk/iiY" if drop else "kLk/kIk/kIk/iiY")
    mouth = {
        "wow": ".YXX/.IiiX/.jnj/..Z",
        "laugh": "X....Y/.XIIXX/.ijjj/.jnn/..W",
        "bashful": "...n/.YqqY/..n",
        "rest": "....nY/Yqqqq/..jn",
    }
    stamp(im, 4, 119, mouth[mood])
    return im


# 半侧转正时鼻两边同时露光；鬓角退到耳后，刘海分成两道。
FRONT = """
..........kkkkkkkkkk
.......kkkpppuuuuuppkkk
.....kkpppuuuuppppuppppkk
....kppuuuppuupppupppupppk
...kppuupbpupppbuupppuupppk
..kbpuppbpuuppkpuupppuuuppbk
.kbpupbbpuuppbbpuupbbpuuuppbk
.kpppbpuuuppbbpuupbbpuuuuppbk
kppbbpuuupbbkpuupbbppuppupppbk
kpbbpuuppbbkpuupbbkppuppbuppbk
kbkpuuppbbkpuupbkkppuppbbuppbk
kbbpuppbbkpuppbbkbppuppkbuppbk
kbpuppbbkpuppbkbbkpppbkbbuppbk
kbpppbkkbpppkbbXbkbpbkXYbbppbk
kbppbkbXXbbkbXYXbXYZkYYZXbkpbk
kbpbkXYZYkkXYZZYZYZZYUUUZYkbpk
kbpkYZUUZYYZUUUUUUUUUUUUUZYkpk
kbkXZUUUUUUUUVVVVVUUUUUUUUZXkk
kbkYZUUVVVVVVVVVVVVVVVVVVUZYkk
kbkYUUVVVVVVVVVVVVVVVVVVVVUYkk
kbkYUVVVVVVVVVVVVVVVVVVVVVVYkk
kbkYUVVVVVVVVVVWVVVVVVVVVVVYkk
kbbYUVVVVVVVVVVWVVVVVVVVVVVYbk
.kbYUVVVVVVVVVVWVVVVVVVVVVUYbk
.kXYUUVVVVVVVVVVVVVVVVVVVUUYX
..XYZUUVVVVVVVVVVVVVVVVVUUZYX
...XZUUUVVVVVVVVVVVVVVVUUUZX
....XYUUUVVVVVVVVVVVVVUUUYX
.....XYUUUUVVVVVVVVVUUUUYX
......XYZZUUVVVVVVVUUZZYX
.......XXYZZUUVVVUUZZYXX
.........XXYZZUUUUZZYXX
...........XXYYYYYYXX
.............XXXXXX"""


def turned(yaw, mood, blink, gaze, swing, up=0):
    if abs(yaw) == 2:
        im = face(mood, blink, gaze, swing)
    else:
        im = paper()
        half = abs(yaw)
        stamp(im, -22, 86, BUN)
        stamp(im, 7 - half, 86, BUN)
        stamp(im, -15 + half, 92, FRONT)
        stamp(im, -22, 96, FLOWER)
        stamp(im, 12 + half, 96, FLOWER)
        beads(im, -20, swing)
        beads(im, 19, swing)
        stamp(im, -16 + half, 112, ".XY/YUV/YUZ/YZY/XY./.gf/.q")
        stamp(im, 13 + half, 112, "XY/UVY/ZUY/YZY/.YX/fg/q")
        for sign in [-1, 1]:
            x = sign * (7 - half) - 4 + 2 * half
            stamp(im, x, 109, ".YXXXY/Y....Y")
            stamp(im, x, 111, "..YXXXY/XbkkkkkbX/.YLLLLLLY/.ULLLLLU/..LLLLL/..UZZZ")
            stamp(im, x + 2 + gaze, 113, "kLkk/kIIk/kIIi/iiiY")
            stamp(im, x + 1, 117, "nUnnn/.jnnU")
        stamp(im, 3 * half, 115, "W/W/Z")
        stamp(
            im,
            3 * half - 2,
            119,
            ".YXX/.IiiX/.jnj/..Z" if mood == "wow" else "....nY/Yqqqq/..jn",
        )
    if up:
        # 颏抬起，发髻不压扁。面中部升一至三行，下颌留反光。
        shift = paper()
        for x in range(96, 144):
            dy = max(-1, min(up, round((x - 116) * up / 14)))
            shift.paste(im.crop((x, 85, x + 1, 128)), (x, 85 - dy))
        im = shift
    return im.transpose(0) if yaw < 0 else im
