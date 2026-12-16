"""双髻同一人。画左配大梅流苏，画右留小簪；侧面只见一眼，后斜露耳下颊。"""

from functools import lru_cache

from v26.he.ink import bands, paper, stamp
from v27.kid.head import KNOT, PLUM, bead, cap, eyes

BUD = "...rrr/...rvc..r/.arrtvvrra/rcvyfyvvtr/artvyhvvca/.qrttrrag/..ggg..qy"
MOUTH = {
    "rest": "..n/YqqqY/..n",
    "see": ".YqqX/.qiiX/.Yjn/..Z",
    "call": "..qaX/.qIIIq/.qijjY/..nnn/...W",
    "shy": "..nn/.YqqqY/..Z",
    "hope": "X....Y/YqqqqY/.YjnY/..W",
    "brave": "...YY/.XqqqX/..YYn",
    "smile": "X....Y/YqiiqY/.YjjY/..nn",
    "laugh": "X.....Y/.qiiiqq/.Yjnnj/..jnj/...W",
}


def gaze(im, x, y, p, far=False):
    mood = p.mood
    rise = {"brave": 1, "shy": 1, "hope": -1, "call": -1}.get(mood, 0)
    iris = max(-1, min(1, p.gaze * (-1 if p.yaw < 0 else 1)))
    lid = max(p.blink, int(mood in ("brave", "shy")))
    eyes(im, x, y + rise, "B", mood, lid, iris, far, p.up)
    if p.up >= 3 and lid == 0 and mood != "laugh":
        stamp(
            im,
            x,
            y + 1,
            ".bkkLLkkk/LLLkkLkkk/LLLkIIIk/ULLIiiIL/.ULLiiLU/..UZZZU"
            if not far
            else "bkkLkkk/LLkkLkk/LLkIIkL/ULIiiIL/.ULiiU/..ZZU",
        )
    if p.up <= -2 and lid < 2 and mood != "laugh":
        stamp(
            im,
            x + 1,
            y + rise + 1,
            "bLLLLLLb/ULLkkLLU/.LkkkLL/.LkLkkU/..kIIiY/..ZiiY"
            if far
            else "bLLLLLLLb/ULLLkkLLU/.LLkkkkLU/.LLkLkkLU/..LkIIIk/...iiii",
        )
    if mood == "brave":
        stamp(im, x, y - 3, "YXXX/..YXaaa" if not far else "....XX/..aaX")
    if mood == "hope":
        stamp(im, x + 1, y - 4, ".YXaaX/Y....Y")
    if mood in ("shy", "laugh", "smile", "hope"):
        stamp(im, x, y + 7, "..nnnn/.njnjnn/..nn")
    else:
        stamp(im, x, y + 7, "..nUnn/.njnU")


def decoration(im, turn, sign, swing):
    center = -21 + turn // 3
    stamp(im, center - 6, 97, PLUM if sign > 0 else BUD)
    if sign > 0:
        stamp(im, center - 4, 104, "..qg/gygg/gftc/qrca/.rc/..a")
        bead(im, center - 4, 106, swing)
    else:
        stamp(im, center - 3, 103, "qgyyyq/.ggq/..T/..J/..H/..J/..T")


def sideview(im, p, sign):
    bands(
        im,
        """kbpuppbk
93 -4 -3 -1 0 2 4 5 6 7
96 -13 -12 -10 -8 -6 6 10 12 13
102 -19 -18 -15 -14 -10 10 15 17 18
109 -22 -21 -17 -16 -12 12 16 19 20
119 -22 -21 -18 -15 -12 13 16 18 19
127 -18 -17 -15 -14 -11 6 10 14 15
131 -10 -9 -8 -7 -6 1 5 7 8""",
    )
    stamp(
        im,
        -16,
        98,
        ".....uussuuuupppp/..puusssuuuupppuuuu/puusuuupppppuuususssu/puuuppppbppussuuuppuuu/ppppbbkbpuuppppbbbbppp/bppbbbkbppppkbbbbkbppb",
    )
    stamp(im, -12, 124, "bbkbppbbkbp/.bkkbppbbbkk/..kkbbkbbbk/....kkk.bkk/......k..k")

    bands(
        im,
        """XYZUVWX
105 8 9 10 11 12 14 15 16
113 2 3 4 6 8 15 18 19
117 2 3 4 6 9 16 19 20
120 1 2 3 5 7 17 21 22
122 1 2 3 5 8 17 19 20
126 2 3 4 6 9 17 19 20
130 5 6 7 8 10 15 18 19
133 10 11 11 12 13 14 16 17
134 11 11 11 11 11 11 11 15""",
    )
    stamp(
        im,
        0,
        103,
        "bbpuupppppppupb/bbpuuppbpppupbppb/bbpppbkbpppbbpppbb/bbppbbkXbbppbbppppb/kbbpbkXZYbppbkbpppb/kbbpkXZZYbbbkYbppbk/kbbbkXZUUYbkXZYbbk/kbbkXZUUVYkYZUYkk/bbbkXUUVVUYUVVUY/bkbkZUVVVVVVVVU/bbkYUVVVVVVVVVU/bbk",
    )
    stamp(im, -2, 115, "..YXX/.YUVZY/XUUUVY/YUZUVZ/YUZYYZ/.YUVZY/..XXY/..gy/..yf/..g")
    if abs(p.yaw) == 8:
        stamp(
            im,
            3,
            108,
            "bpbpuppppb/bppbbpppbb/bpbbkpppbk/bpbkbpppbb/bbbkbpppbk/bbkbppbbkX/bkbbppbbkX/bkbbppbkX/bkpbbbkXY/bkbbbkkZY/bkbbbkZUU/bkbkkZUUU/bkbkZUUU/bbbkZUVU/bbbkZUV/bbbkZU/bbbkZ/..bk",
        )
        stamp(
            im,
            14,
            113,
            "YXX/.Y..Y/.bkkb/.YkLkb/.YkIkY/..YiY"
            if not p.blink
            else "..YY/...Y/..bbb/.b",
        )
        stamp(im, 12, 122, ".njn/njnn/..n/....X/..YqY")
        return
    gaze(im, 8, 115, p)
    stamp(im, 17, 120, "..WW/...Z")
    stamp(im, 13, 126, MOUTH[p.mood])


def hair_back(im, yaw):
    bands(
        im,
        """kbpuppbk
93 -6 -5 -4 -3 -2 3 4 5 6
97 -15 -14 -12 -10 -8 8 11 14 15
104 -21 -20 -17 -14 -10 11 16 19 20
113 -22 -21 -18 -16 -14 14 17 21 22
123 -21 -20 -18 -15 -13 13 16 19 20
129 -16 -15 -14 -13 -12 9 11 14 15
133 -8 -7 -6 -5 -4 3 4 6 7""",
    )
    for q in range(3):
        stamp(
            im,
            -18 + q * 12,
            101 + abs(1 - q) * 2,
            "....uussuu/..uussuuppup/.uuusuupppubp/uuuppppbbpbp/uppppbbkbbp",
        )
        stamp(
            im,
            -17 + q * 11,
            113 + q,
            ".....uppbbkp/....uppbbk/....ppbbbk/...ppbbkk/...pbbkk/..pbbbk/..bbbk/.bbbk/.bbk/bbk/bk",
        )
    stamp(
        im,
        -9,
        128,
        "pbkpbkkpbpkbbbkbk/bbkbpkbbpkkbbbkbk/bkkbkbbbkkkbbkkbk/.k..kbkkbkbkk.kk/...k..kk.k.kk/......k....k",
    )
    for offset in (-15, -8, 1, 9):
        stamp(
            im,
            offset,
            109 + offset % 4,
            "...ppuuup/..ppuuup/.bpuuup/.ppuppb/.puppbb/ppppbb/pppbb/ppbb/pbb/bb",
        )
    stamp(im, -4, 96, "..usup/.ussup/.usuub/uussupb/uuuppbb/pupbbkb/ppbbkb/bbbkk")
    if yaw == 9:
        stamp(im, 14, 116, "YYX/YUVX/UZUY/UZUY/YZY/YU/gg/yf/g")


@lru_cache(512)
def draw(yaw, mood, blink, look, up, swing, cover=0):
    from types import SimpleNamespace

    p = SimpleNamespace(yaw=yaw, mood=mood, blink=blink, gaze=look, up=up)
    im = paper()
    t = abs(yaw)
    sign = 1 if yaw >= 0 else -1
    if t == 10:
        sign = 1
    separation = abs(6 - t)
    far = 18 - round(t * 1.35) if t <= 6 else round(4.5 * separation)
    stamp(im, far - 9, 86 + min(t, 10 - t) // 2, KNOT)
    stamp(im, -29 + min(t, 10 - t), 86, KNOT)
    if t <= 4 or t >= 9 or (t == 8 and cover >= 2):
        stamp(im, far if t != 8 else 8 + cover, 98, BUD if sign > 0 else PLUM)
    if t >= 9:
        hair_back(im, t)
    elif t == 8:
        # 从窄侧眼到后脑，按角度让颊面缩短，耳轮靠前，发片包上耳后。
        if cover < 3:
            sideview(im, p, sign)
            x = 2 + cover * 3
            stamp(
                im,
                -2,
                114,
                "bppppbb/pbppppb/pbbppbb/pkbppbb/bkbpppb/bkbbppb/bbbkbpb/bbkkbpb/bbkkbpb/bkkkbbk/bkbkkbb/bbbkkkb",
            )
            if cover:
                stamp(
                    im,
                    x,
                    112,
                    "bppppb/bpppbb/bpppbk/bppbbk/bpbbbk/bbbbk/bbbk/bbbk/bbk/bbk/bk/bk/bk/bk/bk/bk",
                )
                stamp(im, 14, 114, "YUUUY/YUUkkb/UUUkLk/UUUkIY/UUUYiY/UUUUY")
            stamp(
                im,
                x - 1,
                115,
                "..YXX/.YUVZY/XUUUVY/YUZUVZ/YUZYYZ/.YUVZY/..XXY/..gy/..yf/..g",
            )
            if cover == 2:
                stamp(im, 14, 115, "ZYUUkb/ZUUVkY/ZUUVkY/ZUUVY/ZUUUU")
                im.paste((0, 0, 0, 0), (140, 118, 142, 123))
        else:
            hair_back(im, 8)
            bands(
                im,
                """bkXYZUVX
111 7 9 11 13 14 15 16 17 18
116 6 8 10 11 12 13 14 19 20
121 4 6 8 10 11 12 13 19 20
125 3 5 7 9 10 11 12 18 19
129 2 4 6 8 9 10 11 16 17
132 2 4 6 8 9 10 11 13 14""",
            )
            if cover > 3:
                stamp(
                    im,
                    8,
                    109,
                    "bpuupppppb/puppppbbpk/buppbbpbkb/bppbbppbbk/pppbbpbbk/bpbbppbbk/bbbppbbk/bpbppbbk/bpbpbbk/bpbpbbk/bpbpbk/bpbbbk/bpbbk/bbbbk/bbbk/bbbk/bbk/bbk/bk/bk/bk",
                )
                if cover == 5:
                    stamp(
                        im,
                        9,
                        116,
                        "bbppbbkk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbbk/bppbbk/bppbk/bpbk",
                    )
            else:
                stamp(im, 17, 115, "Ykk/UkY/UkY/UY/U/n/Y/nn")
            stamp(
                im,
                cover + 6,
                115,
                "..YXX/.YUVZY/XUUUVY/YUZUVZ/YUZYYZ/.YUVZY/..XXY/..gy/..yf/..g",
            )
    elif t == 7:
        sideview(im, p, sign)
    else:
        im.alpha_composite(cap(t, sign < 0))
        ear = -18 + round(t * 1.35)
        stamp(im, ear - 3, 116, "..YXX/.YUUZY/XUUVUY/YUZUVZ/YUZYYZ/.YUVZY/..XXY")
        stamp(im, ear + 1, 110, "bkp/bkb/bkb/bk/bk/bb/k/b")
        stamp(im, ear - 1, 122, "gy/yf/g")
        nose = round(t * 1.9)
        gaze(im, nose - 14, 116, p)
        if t < 6:
            gaze(im, nose + 5 - round(t * 0.55), 116, p, t > 0)
        else:
            stamp(
                im,
                15,
                114,
                "YYXX/.Y..Y/.bbbk/bLLkk/bLkkk/ULkIk/.ZiiY/..ZY"
                if blink < 2 and mood != "laugh"
                else "YYX/..Y/...b/.bbb",
            )
        stamp(im, nose + 1, 122, "W/W/Z")
        stamp(im, nose - 3, 126, MOUTH[mood])
        if mood in ("call", "laugh"):
            stamp(im, nose - 4, 133, "YXZZUZZY/.XYYYYX")
    if t == 10:
        stamp(im, -25, 97, BUD)
        stamp(im, 13, 97, PLUM)
        bead(im, 23, 106, swing)
    else:
        decoration(im, min(t, 10 - t), sign, swing * sign)
    if sign < 0:
        im = im.transpose(0)
    if up:
        shifted = paper()
        for i in range(-37, 38):
            dy = round(up * max(-1, min(1, i * sign / 20)))
            shifted.paste(im.crop((120 + i, 82, 121 + i, 143)), (120 + i, 82 - dy))
        im = shifted
    return im
