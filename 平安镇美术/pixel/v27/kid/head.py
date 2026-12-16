"""双髻、齐穗，圆颊留光；下巴和眼位随角度换格。"""

from functools import lru_cache

from v26.he.ink import bands, paper, stamp

# 颅顶 93，计入发髻 154；颅高对应 147/46、147/42、147/39。
HEIGHT = {"A": 46, "B": 42, "C": 39}
KNOT = """
......kkkkkkkk
....kkpuuuuuupkk
...kbpusssuppppbk
..kppussuuppuupbbk
.kbpussupbpusupbbbk
.kbpupbbkpusupbpubk
kbpuppbkpusupbpupbbk
kbppbbkpuupbbpupbbbk
kbbbbbpuppbpuupbpbpk
kbkkbpupbbpuupbppbbk
.kbbpbbbpupbbpuupbk
.kbbbbpppbbbpuupbbk
..kbbbbbbbpupbbkbk
...kkabbppppbkkak
....kacvvvvrrrak
......kaaaakk"""

PLUM = """
....arttra..aa
...arvhvtcarm
...actvvctrr...q
.arrvttytvtccaqg
artvhvyfyvtvvcam
qctvvyffyytvhtr
.arcctyyyttttrq
..qrvvvttvhvcaq
..grvhvrvttrmaq
.g.qrrraarrq
.q.....gacra"""

FRINGE = """
...........puuuuuupppbb
.......ppuuusssupbbpppuupp
.....ppuuusssuupppuuusuppupp
...puussuuuppppuuusuppbpuuupup
..pussuppbbpuuussupppbpuppusupp
.puuppbbbpuuusuppppuupbppbpussup
puppbbkpuusuppbppuuupbpppbbpuuup
ppbbkbpuuuppbbpussupbpuppbbbuuppp
pbkkbpuuppbkbuussuppbpuppbbppuppp
bbkbpuppbkbpuuuppbbpuuppbkppuppup
bkpuppbbkpuuupbbkbpuuupbkppuppbup
kpuppbbkpuuppbkkbpuuppbkpbuppbbpb
bppbbbkpuppbkkbpuuppbkkbbpppbbpbb
ppbbkbpuppbkbbpuuppbkXbbppbbkbpbb
pbbkpuppbkXbpuppbbkXZYbkppbkXbpbk
bbkppbbkXYXppbbkkXZZZYXbkkXZZXkbk
bkpbbkXYZYZkbkXYYZUUUZYkXZZUUYXbk
kbkbkYZUUZYkXYZZUUUVVUZYZUVVVUYXk
bkXkXZUUVVZZUUUVVVVVVVVUVVVVVVUYX
kXYZYUUUVVVVVVVVVVVVVVVVVVVVVVVUY"""


@lru_cache(None)
def cap(yaw, reverse):
    im = paper()
    bands(
        im,
        """kbpuppbk
93 -5 -4 -3 -2 -1 3 4 5 6
94 -9 -8 -6 -4 1 5 7 8 9
96 -13 -12 -10 -8 -5 6 10 12 13
99 -17 -16 -14 -13 -9 6 11 15 16
103 -20 -19 -17 -15 -13 9 13 18 19
109 -22 -21 -19 -16 -13 10 16 20 21
115 -22 -21 -19 -15 -12 12 17 20 21
119 -21 -20 -19 -15 -11 15 18 19 20
123 -20 -19 -18 -17 -15 14 17 18 19
127 -17 -16 -15 -14 -12 11 14 15 16
130 -12 -11 -10 -9 -7 5 9 10 11;
XYZUVWVZYX
106 -12 -11 -10 -9 -6 1 7 9 10 11 12
110 -17 -16 -15 -13 -9 0 8 13 15 16 17
115 -17 -16 -15 -14 -11 0 12 14 15 16 17
120 -17 -16 -15 -14 -11 3 11 14 15 16 17
124 -18 -17 -16 -15 -10 4 10 15 16 17 18
126 -17 -16 -15 -14 -10 2 10 14 15 16 17
128 -15 -14 -13 -12 -8 2 9 12 13 14 15
130 -14 -13 -12 -11 -9 0 7 10 11 12 13
132 -11 -10 -9 -8 -6 2 4 7 8 9 10
133 -8 -7 -6 -5 -3 2 3 4 5 6 7
134 -5 -4 -4 -4 -4 -4 -4 -4 -4 -4 5""",
    )
    # 由正到斜，软颊和下颌往视线一侧移，后脑不跟脸挤窄。
    out = paper()
    for y in range(93, 135):
        offset = round(yaw * max(0, y - 102) / 22)
        row = im.crop((90, y, 150, y + 1))
        out.paste(row, (90 + offset, y))
    fringe = FRINGE
    if reverse:
        fringe = "/".join(
            row.ljust(34, ".")[::-1] for row in FRINGE.strip().splitlines()
        )
    stamp(out, -17 + round(yaw * 0.65), 94, fringe)
    return out


def bead(im, x, y, swing):
    prev = 0
    for j, c in enumerate(
        ("qy", "gg", "T", "T", "q", "y", "q", "T", "JJ", "JH", "J", "T")
    ):
        pos = round(swing * j * j / 121)
        stamp(im, x + pos, y + j, c)
        if j and pos != prev:
            stamp(im, x + prev, y + j, c[0])
        prev = pos


EYES = {
    "A": (
        "...aabbbaa/.abkkkkkkkbX/bbkLLLLLLLLX/.bLLLLLLLLLU/..WLLLLLLLLU/..WLLLLLLLL/..ZWLLLLLLZ/....UZZUU",
        "kLLkkk/kLLbkk/kkIIkk/kIIIIk/kiiiiI/.iYYi",
    ),
    "B": (
        "...aabbaa/.bkkkkkkkbX/akLLLLLLLLX/.bLLLLLLLLU/.ULLLLLLLL/..ULLLLLLU/...UZZZU",
        "kLLkk/kLkkk/kIIIk/IiiiI/.iYi",
    ),
    "C": (
        "..abbbbb/.bkkkkkkb/akLLLLLLLX/.YLLLLLLU/..ULLLLLU/..UZZZZ",
        "kLkk/kkIk/kIIk/iiii",
    ),
}


def eyes(im, x, y, size, mood, blink, gaze, far, up):
    normal, iris = EYES[size]
    if far:
        normal = "..YaaabX/.bkkkkkb/bLLLLLLLk/LLLLLLLU/LLLLLLLU/ULLLLLZ/.UZZU"
        iris = "kLkk/kkIk/kIIk/IiiI/iYYi"
    if mood == "call" or mood == "see":
        brow = "...XaaXX/..XZ...YY/.Y" if not far else ".YaaX/Y...ZX"
    elif mood == "shy":
        brow = "......YY/...aXX/YYZ" if not far else "XY/..XaY/...ZY"
    else:
        brow = "...YXXXZ/.YX....ZY/Y" if not far else ".YXXY/X....Z"
    stamp(im, x, y - 4 - int(mood == "see"), brow)
    if mood == "laugh":
        stamp(
            im,
            x,
            y + 1,
            "...abbb/.bkkkbkk/bb....YbX" if not far else "..bbk/.bkkkb/bZ...b",
        )
    elif blink >= 3:
        stamp(
            im,
            x,
            y + 2,
            "a......X/.bkkbbbbX/..ZYYY" if not far else "X.....a/.bbkkb/.ZYY",
        )
    elif blink == 2:
        stamp(
            im,
            x,
            y + 2,
            "abkkkkkkX/.YLLkIkkL/..ZYYZZ" if not far else "bkkkkkb/YLkIkLU/.ZYY",
        )
    else:
        shift = blink - int(mood == "see")
        stamp(im, x, y + shift, normal)
        ix = x + (3 if far else 4 + int(size == "A")) + gaze
        rows = iris.split("/")
        stamp(im, ix, y + shift + 2 - int(up > 1), "/".join(rows[: len(rows) - blink]))


def face(size="B", yaw=4, mood="rest", blink=0, gaze=0, up=0, swing=0):
    n = HEIGHT[size]
    k = n / 42
    im = paper()
    turn = abs(yaw)
    near = -round(21 * k) + 1
    far = round(18 * k) - round(turn * 1.3)
    stamp(im, far - 9, 86 + round(turn * 0.5), KNOT)
    stamp(im, near - 9, 86, KNOT)
    stamp(im, far, 98, PLUM)
    width = round(48 * k)
    skull = cap(turn, yaw < 0).crop((96, 93, 144, 135))
    if size != "B":
        skull = skull.resize((width, n), 0)
    im.alpha_composite(skull, (120 - width // 2, 93))

    def px(v):
        return round(v * k)

    ear = px(-18 + turn * 1.35)
    eye = 93 + px(23)
    stamp(im, ear - 3, eye, "..YXX/.YUUZY/XUUVUY/YUZUVZ/YUZYYZ/.YUVZY/..XXY")
    stamp(im, ear + 1, eye - 6, "bkp/bkb/bkb/bk/bk/bb/k/b")
    stamp(im, ear - 1, eye + 6, "gy/yf/g")
    stamp(im, near - 7, 97, PLUM)
    stamp(im, near - 1, 104, "..qg/gygg/gftc/qrca/.rc/..a")
    bead(im, near - 5, 105, swing)
    if turn <= 2:
        bead(im, far + 5, 105, swing)
    nose = px(turn * 1.8)
    ex = nose - px(14)
    fx = nose + px(5) - round(turn * 0.55)
    eyes(im, ex, eye, size, mood, blink, gaze, False, up)
    eyes(im, fx, eye, size, mood, blink, gaze, turn > 0, up)
    stamp(im, ex, eye + 7, "..nUnn/.nnjnnn/..UnU")
    stamp(im, fx + 2, eye + 7, "nnnn/Unjn")
    stamp(im, nose + 1, eye + 6, "W/W/Z")
    mouth = {
        "see": ".YqqX/.qiiX/.Yjn/..Z",
        "call": "..qaaq/.qIIIIq/.qijjjY/..jnnj/...n",
        "shy": ".....n/.YqqqX/..n",
        "laugh": "X.....Y/.qiiiqq/.Yjnnj/..jnj/...W",
        "smile": ".....Y/X.qqqX/.Ynjj/..W",
        "rest": ".....Y/Yqqqq/..nn",
    }
    stamp(im, nose - 3, eye + round(10 * k), mouth[mood])
    if up:
        out = paper()
        for x in range(83, 157):
            offset = round(max(-1, min(1, (x - 116) / 19)) * up)
            out.paste(im.crop((x, 84, x + 1, 144)), (x, 84 - offset))
        im = out
    return im.transpose(0) if yaw < 0 else im
