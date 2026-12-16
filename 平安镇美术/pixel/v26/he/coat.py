"""夹袄、对襟小如意扣、红梅绣边。"""

from .ink import bands, paper, stamp

FUR = """
.........loo...........loo
.......loeddl.........leKdol
......oedKKKdl.......odKNKKel
....loeddKKNKdlo...ooeKKKNKdlo
...loeddKKNNNKdellledKKNNKNKdel
..oleddKKKNNNNKdleodKKNNNKKNKKel
..oeddKKNKNNNNNKKdKKNNNKdKNKdel
.loeddKKdKNNzNNNKdKNNNKKNKdKdeo
..loedKKKdKKNNzNNKNNNKKNNKdeoel
..loeddKKNKKKNNNNzNNKKKddedo.l
....loedKKdKKNNNKKNNKKddeoel
.....l.oeddKKKKNKKKKddeo.l
.......lloedddKKdKddoell
..........loleeddelol
............lollol"""


def coat():
    im = paper()
    bands(
        im,
        """Omarctvtcm
127 -7 -6 -6 -4 0 1 2 4 6 7 8
130 -15 -14 -12 -10 -6 0 7 12 13 14 15
135 -17 -16 -15 -13 -8 -4 8 14 15 16 17
141 -19 -18 -15 -12 -8 -2 10 15 17 18 19
145 -18 -17 -16 -14 -9 -3 10 15 17 18 19
150 -17 -16 -15 -13 -7 2 10 14 16 17 18
154 -16 -15 -14 -11 -4 5 11 13 15 16 17
155 -16 -15 -13 -10 -1 8 11 13 15 16 17
157 -17 -16 -14 -11 -6 -2 5 12 15 17 18
160 -17 -16 -15 -12 -7 -2 6 12 15 17 18
168 -20 -19 -17 -13 -9 -4 6 14 17 19 20
174 -22 -21 -18 -14 -9 -4 7 15 18 20 21
179 -24 -23 -20 -16 -10 -4 8 16 18 21 22
183 -24 -23 -20 -16 -11 -6 9 17 19 22 23;
qgyfq
135 7 8 9 10 10 11
138 9 10 11 11 12 13
147 10 11 12 12 13 13
154 9 10 11 12 12 13
160 9 10 11 12 12 13
174 10 11 12 13 13 14
182 11 12 13 14 14 15;
arc
164 -12 -12 -11 -11
172 -14 -13 -11 -10
181 -18 -16 -13 -10;
XZYUZX
120 -6 -5 -4 0 2 4 5
126 -5 -4 -3 3 5 6 7
130 -6 -5 -3 -2 5 6 7""",
    )
    stamp(
        im,
        -10,
        148,
        "ccccctt/..rrccctttttt/....rrrcccccttttv/.......rrrccccttt/..........rrcc",
    )
    stamp(im, -8, 155, "....rvvvvvvv/..cttttt/vvvtt/cc/arrcc")
    stamp(im, 3, 141, "...h/..hv/.vhv/.vv/.v")
    stamp(im, 0, 160, ".....v/....vv/...v/...v/..v/..v/.v/.v/.v")
    stamp(im, -7, 163, ".....vt/...tvv/..tv/.ct/.tv/.v")
    for j, c in enumerate("qyTGTdKNdelO"):
        # 侧衩略高，中间棉边垂下。
        for x in range(-24, 23):
            d = (
                4,
                4,
                4,
                4,
                4,
                4,
                4,
                4,
                4,
                4,
                4,
                4,
                3,
                3,
                3,
                3,
                3,
                3,
                2,
                2,
                2,
                1,
                1,
                0,
            )[abs(x + 1)]
            stamp(im, x, 174 + d + j, c)
    stamp(im, -24, 174, "mq/oe/lol")
    stamp(im, -23, 176, "..g/..qT/.lg../.oed/.leKd/..ol")
    stamp(
        im,
        -20,
        180,
        "......gg/....dd/....o..dK/..KdKKKd.o.K..d..d/..edd..d.e......KN.K.d..K.K.K/..o.oleolddK..dKo....d...dK/.l..l...oeelo.e.e.o..lo.e..od..e",
    )
    stamp(
        im,
        -16,
        160,
        """
.............gy
...........gyy
...........y...
........fc.g
.......gzyyy..g
........fygy.y
.......y..ygfy
...g.gy..yy.gf
..yg.gfy.g
..fygy.gg
..gg.gy...gy
...yg....yfy
...gyyyyy
..yg..y
..g""",
    )
    stamp(im, -17, 159, "...tt/..tt/.tc/.c/.c")
    stamp(
        im,
        11,
        129,
        "mmmmm/crrrrrmm/ccrraaaam/tccrrraaa/tcccrrrraa/tcccrrrraa/tcccrrraa",
    )
    stamp(
        im,
        13,
        128,
        "mmmmm/rrrcraam/ctttcrram/cttvvtcrram/cttvvtccraam/cttvtttccraa/ctvvttccccrr/ctvvtccccrr",
    )
    stamp(im, -15, 122, FUR)
    for j, x in [(137, 9), (147, 10), (157, 9), (168, 10)]:
        stamp(im, x - 5, j, "....gg/..ggffg..g/.gfygyfyyyf/.yggygggqq/..qqqq")
    return im


def shade_hem(im):
    stamp(
        im,
        -24,
        176,
        "TTTGGGGT/OTTTTGGTGGGG/OllooolTTTTTGO/OloeeeeooolTT/Oleddddeeeeol/Oleodeddddeo/Oloeoeeeeoel/Ooooooeeoell/Oollooooool/Oolllolllll/.Ommmmmqql",
    )


SLEEVE = """Omarctvtm
130 -17 -16 -16 -16 -16 -15 -14 -13 -13 -12
132 -20 -19 -18 -18 -17 -16 -12 -10 -10 -9
135 -22 -21 -20 -20 -19 -16 -11 -9 -9 -8
140 -24 -23 -22 -21 -20 -17 -12 -9 -9 -8
145 -24 -23 -22 -20 -20 -18 -13 -10 -9 -8
148 -25 -24 -22 -20 -18 -14 -12 -10 -9 -8
150 -24 -23 -22 -19 -13 -12 -11 -10 -9 -8
152 -25 -24 -23 -21 -20 -18 -14 -11 -9 -8
156 -25 -24 -23 -21 -19 -15 -11 -10 -9 -8
160 -26 -25 -24 -21 -19 -15 -11 -10 -9 -8
164 -27 -26 -25 -22 -20 -15 -11 -10 -8 -7
169 -27 -26 -24 -22 -19 -14 -11 -10 -8 -7"""

CUFF = """
Oqaa..............qO
OgggyyyyyyyyyyyygggO
OqgyyffffffffffyygqO
OTTTTGGGGGGGGGGTTTTO
OGGJJJJJJyyJJJJJJGTO
OTGGGGGJyfJyGGGGGGTO
OqqTTTTTyyGTTTTTqqqO
OedddKKKKKKKKKKdddeO
OdeKKdKNNNNKNKKKKdeO
.leeddKKKNKKKKddeol
..llloooeeooololl"""

DROP = """
...XZZUY
..XYUUVUY
..XUUVVVY
..XUVVVUUY
..XUVVVVUY
..YUVVVUUY
.XZUVVVZUZY
.XZUVUVZZUY
.XZUVUZZ.YY
..YUVYUU..X
..XUVYUUY
...YUZYUZY
....YZZYYX
.....XXX"""


def loose(far=False):
    im = paper()
    bands(im, SLEEVE)
    stamp(im, -23, 171, DROP)
    stamp(im, -21, 131, ".....vv/....vhhv/...vh..hv/..tv/..v")
    stamp(
        im,
        -24,
        142,
        "...t/..v/..c......t/...t...vt/....vvvt/..ctt..cttrrr/...cccc...ccrr/.....rrccc/..ccctttvvv/....tvvv...t",
    )
    stamp(im, -17, 154, "...t/..vh/.tv/.v")
    stamp(im, -22, 157, "..g..y/.yg.ygy/.fy.gy/...yf/...yg../..yg.yy/.g..g")
    stamp(im, -27, 164, CUFF)
    if far:
        im = im.transpose(0)
        im = im.crop((120, 120, 160, 200))
        return im
    return im


def shoulder(body, y):
    stamp(body, 15, y, "mm/rcmmm/ccrrrammmm/ttttccrrrcc/tvvtttttttvt/tvvtccctttttv")
    stamp(
        body,
        17,
        138,
        "am/cam/cam/rcam/rram/rram/rram/rram/rramm/raamm/aaamm/aamm/maam/mamm/aamm/maamm/maamm/aaamm/aaam/aaam/aaam/aaam/aaam/aaam/aaa/am",
    )
