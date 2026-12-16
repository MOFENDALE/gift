"""袖山、肘窝与两片滚边；鞋底自画，跟点独立于裙摆。"""

from functools import lru_cache

from .cloth import Paper, ink


def shoe(b, x, y, far=False):
    rows = """....#OAAOO#....
..#OBCDDDCBA#
..#BCCEFEFFDC#
..#ABCDFFGFFECO#
.OAABCDEEFFFGFEBA#
.#OAABDDEFFcggceFDb#
.OAAAABCcbeggbbeeeFGAA#
.#OAAaaacgbDEgbegEFGGFCA#
#OBAecgaBGGFGFFHFGGeecbBA#
#OeecAGBBCDDEEFebcaDCEEEO#
#AOBBBBBAABBBDCEEFFEDDCCA#
#ABCCCCBBBBAABBBCCCCCBBO#
#qvxyyxvuuqaaaOABBBAAOO#
##0OAA##xxyzyyyyyyyxvqa#
........#########00####""".splitlines()
    for j, row in enumerate(rows):
        if far:
            row = row.translate(str.maketrans("HGFEDCyx", "GFEDCBxv"))
        b.patch(x - 7, y - 14 + j, row)


@lru_cache(None)
def arm(near):
    b = Paper()
    b.weave("""#ABCDEGFECDCO#
54 -21 -20 -20 -20 -20 -19 -19 -19 -19 -18 -18 -17 -17 -17 -16
55 -24 -23 -22 -22 -22 -21 -21 -19 -17 -15 -14 -14 -14 -14 -13
58 -27 -26 -25 -24 -23 -21 -20 -17 -13 -12 -12 -12 -12 -12 -11
62 -29 -28 -27 -25 -23 -20 -18 -14 -12 -11 -11 -10 -10 -10 -9
70 -30 -29 -27 -25 -22 -20 -18 -16 -13 -12 -11 -11 -11 -10 -9
79 -31 -30 -28 -26 -25 -22 -22 -18 -15 -14 -13 -13 -13 -12 -11
87 -32 -31 -30 -27 -25 -22 -19 -18 -16 -16 -15 -14 -14 -13 -12
90 -33 -32 -30 -28 -27 -27 -26 -24 -21 -19 -16 -14 -14 -13 -12
94 -33 -32 -29 -28 -26 -25 -24 -21 -18 -16 -16 -16 -15 -14 -13
98 -34 -33 -29 -26 -23 -23 -23 -21 -19 -17 -16 -15 -15 -14 -13
103 -33 -32 -31 -29 -27 -25 -24 -21 -17 -16 -15 -14 -13 -13 -12
108 -34 -33 -31 -28 -26 -23 -22 -19 -16 -15 -14 -13 -12 -12 -11
115 -35 -34 -31 -29 -27 -25 -25 -21 -16 -14 -13 -12 -11 -11 -10
124 -36 -35 -33 -30 -28 -27 -26 -20 -16 -14 -12 -11 -10 -10 -9
131 -37 -36 -34 -31 -28 -26 -25 -20 -15 -13 -12 -11 -10 -9 -8""")
    b.stitch("F", -26, 63, -25, 60, -22, 58, -18, 57)
    b.stitch("H", -20, 58, -16, 58, -14, 61)
    b.stitch("G", -14, 62, -13, 67)
    b.stitch("E", -26, 63, -27, 68, -28, 69)
    b.stitch("D", -13, 66, -15, 71, -17, 74, -19, 74)
    b.stitch("F", -14, 65, -15, 68, -18, 71)
    b.stitch("C", -15, 82, -17, 85, -24, 87)
    b.stitch("E", -18, 84, -21, 85, -25, 85)
    b.stitch("B", -30, 85, -26, 87, -19, 89, -14, 88)
    b.stitch("A", -32, 92, -24, 95, -21, 95)
    b.stitch("C", -14, 91, -19, 92, -25, 95)
    b.stitch("G", -25, 91, -20, 91, -17, 90)
    b.stitch("D", -31, 97, -27, 96, -22, 98, -20, 98)
    b.stitch("F", -29, 97, -21, 99, -17, 99)
    b.stitch("B", -27, 110, -24, 101, -17, 96)
    b.stitch("C", -24, 104, -21, 100, -18, 99)
    b.stitch("H", -20, 106, -18, 111, -17, 117)
    b.stitch("D", -19, 102, -15, 110, -14, 116)
    b.stitch("F", -29, 116, -27, 110, -27, 106)
    b.stitch("C", -32, 119, -28, 105)
    b.patch(-28, 109, "...c.../.cegg../..aeg../..a..../..c..e./..cege./..ea.../.c.c...")
    for j, c in enumerate("OccagBACDDCBbgeabO#"):
        b.stitch(
            c,
            -35 - j // 9,
            117 + j,
            -30,
            119 + j,
            -19,
            120 + j,
            -13,
            119 + j,
            -10 + j // 9,
            118 + j,
        )
    b.stitch("g", -28, 121, -20, 122, -18, 121)
    b.stitch("G", -26, 126, -18, 127, -16, 126)
    b.stitch(
        "c",
        -31,
        125,
        -29,
        127,
        -26,
        125,
        -23,
        128,
        -20,
        126,
        -17,
        128,
        -14,
        125,
        -12,
        126,
    )
    b.patch(-25, 125, "..e../.ege./ge.ge/.ege./..e..")
    b.stitch("e", -31, 132, -24, 134, -19, 134)
    b.stitch("e", -13, 132, -10, 131)
    a = b.im.crop((82, 54, 113, 139))
    if not near:
        a = a.transpose(0)
        pal = {ink[k]: ink[t] for k, t in zip("HGFEDCBgec", "FEDCBAAcbb")}
        a.putdata([pal.get(p, p) for p in a.get_flattened_data()])
    return a
