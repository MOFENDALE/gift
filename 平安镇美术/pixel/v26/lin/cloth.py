"""冬青袄。格纸横向落色；数字为每列颜色从哪一粒开始，末位为右开边。"""

from PIL import Image, ImageDraw

COLORS = """#21182e 022203c 12c304c 2344962 3466380 4688899 5a0b7b8
O112336 A153047 B173f53 C185665 D176d71 E168578 F2c9e85 G52b894 H90dbac Pf2e59f
k43253c a773539 bbc5a3b cd8894c eefb859 gffe28c wfff6c7
r741936 sbe2b3c tfa5140 hff9270 m542c42 n875369 oab7082 pf4a685
X633940 Ya75c52 Zda896d Uf2af86 Vffd1a3 Wffe1b3
q986353 ucb8870 vdca57c xf4c494 yffe1ac zfff2c9"""
ink = {c[0]: tuple(bytes.fromhex(c[1:] + "ff")) for c in COLORS.split()}


class Paper:
    def __init__(self, w=240, h=256):
        self.im = Image.new("RGBA", (w, h))
        self.d = ImageDraw.Draw(self.im)
        self.x = w // 2

    def dot(self, c, x, y):
        self.im.putpixel((x + self.x, y), ink[c])

    def patch(self, x, y, rows):
        for j, row in enumerate(rows.split("/")):
            for i, c in enumerate(row):
                if c != ".":
                    self.dot(c, x + i, y + j)

    def stitch(self, c, *path):
        self.d.line([(self.x + x, y) for x, y in zip(path[::2], path[1::2])], fill=ink[c])

    def weave(self, strip):
        # Artist-authored cross sections, tween only the intervening runs on the native grid.
        for block in strip.split(";"):
            key, *rows = block.strip().splitlines()
            prev = None
            for row in rows:
                y, *marks = map(int, row.split())
                assert len(marks) == len(key) + 1, (key, row)
                if prev is None:
                    prev = marks
                    last = y - 1
                for j in range(last + 1, y + 1):
                    xs = [round(a + (b - a) * (j - last) / (y - last)) + self.x for a, b in zip(prev, marks)]
                    for c, x, r in zip(key, xs, xs[1:]):
                        if c != "." and x < r:
                            self.d.line((x, j, r - 1, j), fill=ink[c])
                prev, last = marks, y

    def paste(self, im, x, y):
        self.im.alpha_composite(im, (self.x + x, y))


def spray(b, x, y, bright=True):
    a, c, d = ("c", "e", "g") if bright else ("2", "3", "4")
    b.stitch(a, x - 6, y + 11, x - 3, y + 7, x - 1, y + 3, x + 4, y - 1, x + 8, y - 7)
    b.stitch(c, x - 4, y + 9, x - 1, y + 4, x + 4, y)
    b.stitch(a, x - 1, y + 2, x - 2, y - 4, x - 5, y - 7)
    b.stitch(c, x + 5, y - 2, x + 10, y - 2)
    for i, j in [(-5, -6), (7, -7), (1, 2)]:
        b.patch(
            x + i - 2,
            y + j - 2,
            f"..{c}{d}./{c}{d}{c}{d}./.{c}{a}{c}{c}/{c}{d}{c}.{d}/..{c}..",
        )
    b.patch(x - 8, y + 3, "ee.../.cge./..ccg/...cc" if bright else "44.../.343./..334/...33")
    b.dot(d, x + 9, y - 3)
    b.dot(c, x + 2, y - 6)


def lower(b, view):
    b.weave("""#01B23B10232101B212B1#
115 -22 -21 -20 -16 -14 -14 -12 -9 -8 -6 -5 -4 -1 2 3 6 10 13 16 19 20 21 22
145 -28 -27 -24 -20 -19 -18 -17 -13 -12 -10 -7 -6 0 4 5 8 12 16 19 21 23 24 25
163 -29 -28 -24 -21 -20 -19 -16 -14 -12 -10 -7 -5 1 6 7 9 13 18 20 23 25 27 28
180 -32 -31 -27 -24 -22 -21 -18 -16 -15 -13 -8 -7 1 7 9 11 14 20 24 26 27 30 31
201 -40 -39 -33 -29 -26 -24 -21 -18 -17 -16 -12 -9 -2 7 10 13 16 23 28 30 33 35 36
208 -43 -42 -35 -32 -29 -27 -24 -20 -19 -17 -13 -11 -3 8 11 15 18 25 30 32 34 37 38
213 -44 -43 -37 -33 -30 -29 -24 -21 -20 -17 -13 -11 -3 8 12 17 19 26 30 33 36 38 39""")
    # Embroidered selvedge sits on the silk, the lining just peeks through.
    for k, c in [
        (-7, "O"),
        (-6, "c"),
        (-5, "g"),
        (-4, "O"),
        (-3, "C"),
        (-2, "B"),
        (-1, "A"),
        (0, "#"),
    ]:
        b.stitch(
            c,
            -44,
            214 + k,
            -38,
            216 + k,
            -35,
            216 + k,
            -32,
            215 + k,
            -26,
            218 + k,
            -20,
            219 + k,
            -18,
            217 + k,
            -14,
            218 + k,
            -8,
            218 + k,
            -6,
            220 + k,
            1,
            221 + k,
            6,
            221 + k,
            10,
            218 + k,
            14,
            219 + k,
            19,
            219 + k,
            22,
            218 + k,
            25,
            216 + k,
            32,
            217 + k,
            37,
            215 + k,
            38,
            214 + k,
        )
    b.stitch("4", -11, 174, -12, 192, -16, 209)
    b.stitch("3", -18, 180, -19, 194, -22, 203)
    b.stitch("2", 5, 177, 3, 201, 3, 212)
    b.stitch("3", 21, 186, 27, 207)
    b.stitch("1", -30, 192, -36, 205, -38, 211)
    b.stitch("B", -7, 182, -4, 194, -5, 204)
    b.stitch("O", -6, 157, -4, 179, -1, 186, -1, 195)
    b.stitch("4", -24, 193, -27, 204)
    b.stitch("3", 13, 182, 16, 199)
    for x, y in [(-25, 194), (-2, 199), (23, 192)]:
        spray(b, x, y, False)
    # Long split overdress, shadow into skirt, red silk lining.
    b.weave("""#OABCDEFFEDCBCDCO#
102 -18 -17 -14 -10 -8 -6 -2 0 1 3 5 10 12 14 16 18 19 20 21
114 -21 -20 -18 -14 -12 -11 -9 -3 4 8 11 13 14 15 16 18 20 21 22
126 -25 -24 -22 -19 -16 -14 -13 -6 4 8 10 14 15 15 16 20 22 23 24
137 -27 -26 -22 -20 -17 -15 -11 -9 4 7 8 12 15 16 17 19 22 24 25
148 -29 -28 -24 -21 -20 -16 -12 -7 3 6 7 12 14 15 17 20 22 24 25
154 -30 -29 -25 -23 -22 -18 -14 -8 3 6 7 11 13 16 17 21 22 24 25
165 -34 -33 -30 -28 -26 -22 -19 -10 1 4 6 10 12 16 19 21 23 26 27
171 -36 -35 -33 -29 -27 -23 -21 -11 1 5 6 10 12 17 21 24 26 28 29""")
    b.weave("""#rsabECDCO
116 12 12 12 12 13 13 14 15 16 17 17
138 11 11 11 12 13 13 14 15 18 19 19
151 10 10 11 12 13 14 15 15 18 20 21
166 7 8 11 13 14 15 16 18 21 22 23
171 6 7 12 14 15 16 17 19 22 23 24""")
    for i, c in enumerate("AcedaOO10"):
        b.stitch(
            "D" if c == "d" else c,
            -36,
            164 + i,
            -30,
            166 + i,
            -24,
            166 + i,
            -17,
            168 + i,
            -9,
            169 + i,
            1,
            169 + i,
            7,
            166 + i,
            11,
            152 + i // 3,
        )
        b.stitch("D" if c == "d" else c, 13, 163 + i, 15, 166 + i, 22, 166 + i, 28, 164 + i)
    b.stitch("g", -27, 166, -19, 168)
    b.stitch("c", 8, 163, 12, 139, 13, 112)
    b.stitch("B", -24, 160, -20, 139, -20, 126, -17, 113)
    b.stitch("D", -17, 151, -11, 123, -8, 117)
    b.stitch("G", -2, 119, -6, 131, -7, 138)
    b.stitch("G", -4, 123, -4, 125, -6, 132)
    b.stitch("E", 1, 148, -1, 158, -2, 162)
    b.stitch("D", 0, 164, 3, 150, 4, 135)
    b.stitch("F", 2, 124, -1, 130, -3, 146)
    b.stitch("C", -8, 119, -11, 127, -14, 131)
    b.stitch("D", -16, 131, -14, 127, -10, 123)
    b.stitch("G", 4, 129, 3, 133, 3, 141)
    b.stitch("B", 9, 115, 7, 118, 7, 123)
    b.stitch("C", 9, 120, 7, 131, 7, 135)
    b.stitch("D", 11, 125, 8, 138, 9, 144)
    b.stitch("G", 0, 117, 0, 119, -6, 125)
    b.stitch("A", -29, 168, -24, 152)
    b.stitch("c", -31, 166, -28, 157)
    if view != "side":
        spray(b, -5, 154)
    if view != "side":
        spray(b, -3, 142)
    b.patch(-3, 153, "..c./.g.c/..e.")
    if view != "back":
        b.stitch("B", 16, 123, 22, 146, 25, 157)
        b.stitch("F", 18, 153, 16, 129)
        b.patch(17, 154, "..g/eeccg/.aba./.geg/..c")


def coat(b, view):
    b.weave("""#OABCDEFGEEDCBA#
49 -6 -5 -5 -4 -3 -2 -1 0 1 1 2 3 4 5 6 6 7
52 -14 -12 -11 -10 -8 -6 -5 -3 0 2 5 8 9 10 11 12 13
55 -21 -20 -18 -15 -13 -11 -9 -6 2 6 8 10 14 17 18 19 20
59 -24 -23 -20 -17 -14 -12 -10 -5 5 11 13 14 16 19 20 21 22
67 -23 -22 -19 -16 -14 -12 -9 -3 6 14 17 18 19 20 21 22 23
74 -22 -21 -18 -15 -14 -9 -6 -2 9 13 17 21 23 24 25 26 27
80 -21 -20 -17 -15 -13 -9 -7 -3 2 8 16 20 22 24 25 26 27
84 -19 -18 -17 -14 -13 -10 -7 -4 0 3 10 17 21 22 23 24 25
89 -19 -18 -17 -14 -12 -10 -6 -3 1 1 6 12 16 19 20 22 23
94 -18 -17 -16 -14 -12 -10 -6 -1 2 3 10 12 14 16 18 20 21
98 -18 -17 -16 -15 -12 -8 -4 -1 3 6 8 11 13 14 16 18 19
104 -18 -17 -15 -12 -10 -6 -5 -2 0 1 4 9 12 14 16 17 18
109 -19 -18 -17 -13 -12 -8 -4 0 3 3 6 7 8 11 15 17 19""")
    b.stitch("C", -13, 72, -9, 80, -2, 90, 0, 90)
    b.stitch("D", -11, 72, -8, 77, -4, 79)
    b.stitch("G", -7, 71, -3, 76, 0, 77)
    b.stitch("H", 3, 77, 6, 78, 8, 78)
    b.stitch("D", -10, 88, -6, 90, 8, 93, 15, 91)
    b.stitch("E", -5, 90, 4, 92, 10, 92)
    b.stitch("B", -10, 99, 0, 96, 7, 94)
    b.stitch("F", -5, 99, 4, 96)
    b.stitch("D", -8, 100, 3, 99, 6, 97)
    b.stitch("B", -10, 83, -5, 88, 0, 90, 6, 90)
    # Sash and its raised edge, not a straight rule across the waist.
    for k, c in enumerate("OabegbrsaAO"):
        b.stitch(
            c,
            -18,
            101 + k,
            -11,
            103 + k,
            -3,
            104 + k,
            7,
            104 + k,
            15,
            101 + k,
            18,
            100 + k,
        )
    b.patch(-7, 106, "agg...../ctseaa../.brrege./.carsteg/..bcrah./.gtesr../.ar.Ck..")
    b.stitch("a", -5, 113, -10, 124, -9, 131)
    b.stitch("s", -4, 111, -9, 125, -8, 131)
    b.patch(
        -12,
        127,
        "...ae/...cg/..bgga/...ab/...sr/..htr/..tsr/.htss/.tsrs/.tsrr/.tr.r/.s",
    )
    if view == "back":
        spray(b, 2, 72)
        return
    if view == "front":
        for i, j in [(5, 74), (7, 85), (6, 95)]:
            b.patch(i - 4, j - 2, "....c.ec./.ceagbegc/gwggceeeg/.caaba.aa/....e")
        return
    for j, c in enumerate("ABceBC"):
        b.stitch(c, 1 + j, 64, 8 + j, 69, 11 + j, 74, 12 + j, 84, 10 + j, 102)
    for i, j in [(10, 74), (11, 85), (10, 95)]:
        b.patch(i - 4, j - 2, "....c.ec./.ceagbegc/gwggceeeg/.caaba.aa/....e")
    b.stitch("H", 0, 67, 6, 72, 8, 75)
    b.stitch("G", -4, 67, 2, 71, 4, 74)


def neck(b, view):
    b.weave("""aYZUVY
33 -6 -4 -1 0 4 6 7
44 -6 -4 0 1 6 7 8
49 -6 -4 -2 3 6 7 8
55 -10 -7 -3 0 6 10 11
62 -5 -4 0 2 3 5 6""")
    b.weave("""#quvxyzyvuq
47 -10 -9 -9 -8 -7 -7 -7 -7 -7 -7 -6 -5
50 -13 -12 -11 -10 -8 -7 -6 -5 -5 -5 -4 -3
53 -16 -15 -14 -11 -9 -7 -5 -3 -1 0 1 2
57 -15 -14 -11 -10 -8 -4 -2 1 4 5 7 8
61 -11 -10 -9 -8 -6 -3 2 5 6 8 9 10
66 -4 -3 -2 -1 1 2 3 5 7 8 10 11
69 3 4 5 6 6 6 7 7 7 8 9 10""")
    b.patch(
        6,
        48,
        "..aqaa../..qxxuq./..vyyxua/..xyzyvq./.qxyzyvqa/.vyzzxyvq/.xzzxyvxq/.xyyyxvuq/xyyzxvvuq/xyyxvvuqa/yxxvyuuq./vxvuquq../vxuuuq.../vuuuq..",
    )
    b.patch(-9, 54, "...zy/..yzyx/.yzx.y/...y/..x")
    b.patch(-1, 60, "..yy/.yzzy/y.yx./.x.y")
    b.patch(4, 62, "..aa.../.aeea../.gPGDa./agbHGba/..ccea./...a/..ag/...g")
