"""牵手时以左袖口为准，右袖起肘再伸出指尖。"""

from .coat import DROP
from .ink import bands, paper, stamp

# 按袖长落笔：从绒口向肘，末端由肩袖压住。
GRIP = """
............OOm
............Odm
...........ONemOOmm
..........ONKloTTygmm
.........ONKdlTGJygcrm
........ONKKlTGJTygtvvm
.......ONKNlTGJTyqvhvvvm
......ONKNlTGJTyqvhhvvvtm
......OKNKTJJTyqvhhvvttyfm
.....OKNKeTJJTgqvvvttgyyyfc
....OKNKdeTJTygctttttyygcyy
....OeKKelTJTygctttccfgctvv
...OeKKelTJTygctttcgygccctt
...OdKdelTGJygctcccytccrcttv
..OeKdeloTGJygcccrrrrrracttt
..OedeloTGGygccccrraaaaccttc
.OledloTGGygccrraaaaaarrrrrc
.OllloTTTygcrrraaammmmmaaarr
..mloOTTggcraaaammm....mma
...mmOTqgqraammm
.....mmqgrmm
.......mmm"""


def held(dx, dy, lift):
    im = paper()
    # 肩、小臂内外侧褶子分开落色；前臂提起时腋下松开。
    bands(
        im,
        """Omarctvm
129 -16 -15 -15 -15 -15 -14 -13 -13 -12
130 -19 -18 -18 -17 -16 -14 -11 -10 -9
132 -21 -20 -20 -19 -17 -15 -10 -9 -8
137 -24 -23 -22 -21 -19 -16 -10 -9 -8
141 -26 -25 -23 -22 -20 -16 -12 -10 -9
145 -29 -28 -26 -23 -22 -18 -14 -12 -11
149 -31 -30 -28 -25 -21 -18 -16 -14 -13
154 -34 -33 -31 -27 -23 -20 -18 -16 -15
157 -32 -31 -30 -27 -25 -23 -21 -19 -18
159 -30 -29 -28 -27 -25 -24 -23 -21 -20
160 -28 -27 -26 -26 -26 -25 -25 -24 -23""",
    )
    if lift > 0:
        im.paste((0, 0, 0, 0), (83, 161 - lift, 102, 162))
        stamp(im, -33, 155 - lift, "..aaarrcccc/...maaarrr/....maaaa/.....mmm")
    stamp(im, -23, 131, "......vv/....vvhhv/...vv...hv/..tv/..v/...t")
    stamp(im, -25, 139, "...ccc/.....ccctt/........ttv/..cccctv/..rrcc/..ttvv")
    cuff = paper()
    stamp(cuff, 0, 0, GRIP)
    # 绒口随掌根动，掌根到肘窝之间按列落色，肘只跟半拍。

    for x in range(dx - 3, -20):
        r = max(0, (x - dx - 7) / (-28 - dx))
        i = x - dx + 3 - round(r * (-46 - dx))
        y = dy - 8 - round(r * (dy - 146 + lift))
        im.alpha_composite(cuff.crop((120 + i, 0, 121 + i, 23)), (120 + x, y))
    stamp(im, -29, 150 - lift, "...tcccr/..tccr/...raacc/..ccctc")
    return im


FIST = """
..XYUY
.XUVVUY
XZUVVVUY
YUVVVVUY
YUVVVVUY
YUUUVUUY
XZUYUVZY
.YXXZZZY
..YZXXY
...YXX"""
POINT = """
.............YZZX
..........YUUUVUX
.......YUVVVUZYX
....XUUVVVUYX
..XYUVVVVUY
.YUVVVVVVUY
XUVVVVVVZZZY
YUVVVVVYUVUY
YUUUVVUYZZZY
XZZUUUYUUZY
.XZZUUXYYZX
...YXXYYYX"""
CURL = """
....YZZY
...YUVVUZX
..XUVVUZZX
.XUVVVUYY
XZUVVVUUY
YUVVVVUZZX
YUVVVVYUUY
YUUVVUYZZY
XZZUUYUUZX
.YXZUXYYX
...YXXX"""
BEND = """
......YZZY
.....YUVVZX
...XYVVUZYX
..XUVVVUY
.YUVVVVUY
XZUVVVUZZZX
YUVVVVYUVUY
YUUUVUYZZZY
XZZUUYUUZY
.XZZUXYYZX
...YXXYYX"""
HALF = """
........YZY
.......YVUY
.....YUVUY
...XYVVUY
..XYUVVUY
.YUVVVVVUY
XUVVVVVZZZY
YUVVVVYUVUY
YUUUVUYZZZY
XZZUUYUUZY
.XZZUXYYZX
...YXXYYX"""
EXTEND = """
..........YZY
........YUVUY
......YUVUZY
....XUVVUY
..XYUVVVUY
.YUVVVVVUY
XUVVVVVZZZY
YUVVVVYUVUY
YUUUVUYZZZY
XZZUUYUUZY
.XZZUXYYZX
...YXXYYX"""
STRAIGHT = """
............YZX
.........YUVVUY
.......YUVVUZY
....XUUVVUYX
..XYUVVVVUY
.YUVVVVVVUY
XUVVVVVVZZZY
YUVVVVVYUVUY
YUUUVVUYZZZY
XZZUUUYUUZY
.XZZUUXYYZX
...YXXYYYX"""
WAVE = """
.....XY
...XYUUXYX
..YVUVVYVY
..YVUVVYUVX
..YVUVVUVVY
..XUUVVUVVY
..XVVVVUVUY
YXYUVVVVVUY
YUZVVVVVVUY
XUVUVVVVUUY
.YUVUVVVUZY
..YUVVVUUYX
...XUUVUZY
....YUUZY
....XZZYX"""


def reaching(stage, early=False):
    im = paper()
    # 食指短弯、露腹、半伸、拉直，伸到时才压下其余三指。
    wx, wy, ey, top, fingers = [
        (39, 150, 153, 4, FIST),
        (42, 145, 151, 4, FIST),
        (44, 140, 148, 4, FIST),
        (45, 138, 146, 5, CURL),
        (47, 136, 144, 6, BEND),
        (50, 134, 143, 8, HALF),
        (51, 132, 142, 8, EXTEND),
        (52, 130, 140, 8, STRAIGHT),
        (54, 129, 138, 8, POINT),
        (55, 128, 138, 8, POINT),
    ][stage]
    # 每一列是袖长的一格，依上下光面织进肩和臂。
    arm = paper()
    elbow = (wx + 16) // 2
    if stage == 8 and early:
        ey = 139
    bands(
        arm,
        f"""mrctvtcram
12 130 131 131 132 135 139 141 142 144 145 146
17 129 130 130 131 133 137 140 142 144 145 146
21 131 132 132 133 135 139 142 144 146 147 148
{elbow - 2} {ey - 10} {ey - 9} {ey - 8} {ey - 7} {ey - 5} {ey - 2} {ey} {ey + 3} {ey + 5} {ey + 7} {ey + 8}
{elbow} {ey - 9} {ey - 8} {ey - 7} {ey - 5} {ey - 3} {ey} {ey + 1} {ey + 4} {ey + 6} {ey + 7} {ey + 8}
{elbow + 2} {ey - 10} {ey - 9} {ey - 8} {ey - 6} {ey - 6} {ey - 4} {ey} {ey + 2} {ey + 5} {ey + 6} {ey + 7}
{wx} {wy - 10} {wy - 9} {wy - 8} {wy - 7} {wy - 5} {wy - 2} {wy + 1} {wy + 4} {wy + 6} {wy + 8} {wy + 9}""",
        -120,
    )
    im.alpha_composite(arm.crop((0, 0, 240, 80)).transpose(5), (120, 0))
    if stage < 3:
        stamp(
            im,
            17,
            139 - stage * 2,
            "ttvvt/ttvvttr/cttvvttt/cttvvvttt/ccttvtvvtt/rccttttvvtt/arccttttvvtt/aarccttttvvtt/.aarccctttvvt/..maarcctttvv/...maarcctttv/....maarccttt/.....maarcctt/......maarcct/.......maarc",
        )
    stamp(im, elbow - 6, ey - 6, "..cc/....ct/.....tv/.....tct/...tcc/.ccrr/rrr")
    stamp(im, wx - 17, wy + 1, "...y/.gfy/..yg.g/...gfy/....y./....g")
    for j, row in enumerate(
        [
            ".mOgTTledo.",
            ".mqgTGledKo",
            ".mgyTGTleKdO",
            "qgyTGTleKKO",
            "qfyTJTleKNO",
            "qfyTJTldKNO",
            "qfyTJTldKNO",
            "qfyTJJTdNNO",
            "qfyTJJTdNNO",
            "qfyTJJTdNNO",
            "qgyTJJTdKNO",
            "qgyTJJTdNNO",
            "qgyTJGleKKO",
            "agyTGGleKKO",
            "agyTTTleKdO",
            "mgyTTTledKO",
            "mqgTTTledeo",
            "mmgTTTleoO",
            "mmaqTTllO",
        ]
    ):
        stamp(
            im,
            wx
            - 10
            + round((j - 6) * (-1 if stage == 0 else 0 if stage == 1 else 1) / 4),
            wy - 10 + j,
            row,
        )
    stamp(im, wx, wy - top, fingers)
    return im


def rising(n):
    """肘先离开肋下，手由垂向收拳，斜袖过两档后转侧。"""
    im = paper()
    wx, wy = [(27, 170), (29, 168), (31, 166), (33, 163), (35, 159), (37, 155)][n]
    bands(
        im,
        f"""marctvtcam
128 13 14 15 16 17 18 19 20 21 22 23
130 12 13 15 17 18 19 21 23 24 25 26
135 12 13 15 17 19 21 23 26 27 28 29
141 14 15 17 19 22 25 26 28 29 30 31
145 16 17 19 21 23 25 27 29 30 31 32
{wy - 8} {wx - 11} {wx - 10} {wx - 8} {wx - 6} {wx - 4} {wx + 2} {wx + 4} {wx + 6} {wx + 7} {wx + 8} {wx + 9}
{wy} {wx - 9} {wx - 8} {wx - 7} {wx - 5} {wx} {wx + 2} {wx + 4} {wx + 5} {wx + 6} {wx + 7} {wx + 8}""",
    )
    stamp(im, 18, 134, "..tt/...ttv/....tvv/......tt")
    stamp(im, 20, 143, "arrcctt/..ccccttttv/....rrcccc/..ttttt")
    if n >= 3:
        stamp(
            im,
            19,
            140 - (n - 3) * 2,
            "cccctv/cttttvv/cttttvvt/ctttttvvt/rctttttvvt/arctttttvvt/aarctttttvvt/maarccttttvvt/.maarcctttttvt/..maarccttttttv/...maarccttttttt/....maarccttttttt/.....maarccttttttt/......maarcctttttt/.......maarcctttt",
        )
    # 两个三分之四袖口，内缘转至下方，拳才翻出来。
    if n < 4:
        for j in range(-9, 10):
            for i, c in enumerate("qgyTJGTeKKel"):
                s = j + round((i - 8) * (n + 1) / 9)
                t = i - 8 - round(j * (n + 1) / 9)
                stamp(im, wx + s, wy + t, c)
                if n > 0:
                    stamp(im, wx + s, wy + t + 1, c)
        stamp(im, wx - 5 + n, wy + 2, DROP if n == 0 else FIST)
    else:
        for j in range(-9, 10):
            step = 2 if n == 4 else 4
            s = wx - 7 - round(j / step)
            stamp(im, s, wy + j, "qgyTTGJTeKKel")
        stamp(im, wx + 3, wy - 1 if n == 4 else wy - 2, FIST)
    return im
