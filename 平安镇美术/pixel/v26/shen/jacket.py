"""肩窝至褡裢。襟线随着棉袄起伏，袖筒连续落色。"""


def jacket(p):
    p.bands('''#abcdefedcba#
58 110 111 112 113 114 115 115 115 119 120 121 122 123 124
62 101 102 103 105 107 109 110 111 120 123 127 129 130 131
66 95 96 97 98 99 101 108 109 119 126 132 136 137 138
70 90 91 92 93 96 99 105 106 117 127 137 142 144 145
77 89 90 91 92 95 100 103 103 113 127 139 145 146 147
85 86 87 88 90 93 97 102 105 117 129 140 144 146 147
93 86 87 88 89 92 98 100 104 115 127 137 143 144 145
99 88 89 91 92 95 100 103 103 111 118 131 137 143 144
103 90 91 92 95 99 108 108 108 109 114 131 137 142 143
107 90 91 93 95 98 101 105 106 113 126 132 137 142 143
115 91 92 94 96 99 104 107 107 115 121 132 138 142 143
122 94 95 96 98 99 105 107 107 115 119 128 137 140 141''')
    p.silk('c', 114, 93, 117, 97, 128, 100, 131, 102)
    p.silk('f', 113, 93, 119, 97, 122, 98)
    p.silk('b', 97, 99, 103, 101, 117, 101, 127, 99)
    p.silk('c', 102, 102, 116, 102, 122, 101)
    p.silk('e', 111, 104, 127, 102)
    p.silk('c', 104, 112, 118, 110, 126, 107)
    p.silk('e', 110, 113, 119, 111, 122, 109)
    p.silk('b', 121, 115, 127, 110)
    p.silk('b', 89, 92, 90, 98, 95, 101)
    # 偏襟、盘扣。
    for j, c in enumerate('abtqa'):
        p.silk(c, 106 + j, 73, 96 + j, 81, 92 + j, 90, 93 + j, 99, 96 + j, 106, 96 + j, 116)
    for x, y in ((96, 83), (91, 94), (94, 106)):
        p.dots(x, y, '...q..qq./.qvtqstus/ruv!urtsq/qrsurtqq/...q')
    p.dots(110, 80, '...f..de/..fed.deff/..dffeef/.....feee/..eeeed.d/..ed..d./......d')
    p.silk('e', 112, 85, 121, 83, 125, 79)
    p.dots(119, 84, '.de./..dd/..d..d')
    p.dots(122, 77, '.ed.e/edee./.deed/...e')


def collar(p):
    p.bands('''XYZZUYX
51 106 107 108 110 114 117 118 119
59 105 106 109 112 114 119 121 122
64 104 105 108 111 112 120 122 124
70 107 108 109 110 113 117 118 119''')
    p.dots(
        96,
        60,
        '''
......XYY
....Xrstuq
...XrVWWVuq
..XruVW!VVuY
..XtuV!WVVuY
.XstuVWWWWVuk
.XsttVWWVVVVsk
.XrstuVVVuuuuq
..qrrsttuuusq
...Xqrrssttq
.....XXqqrq
.......kqX
''',
    )
    p.dots(
        102,
        58,
        '''
...................krqqk
...................qVVuuk
..................ruWWVVuX
.................quWW!WVurk
...............XqtuWWWWVursX
..............XtuWW!!WWVusrk
.............XsuV!WWWVVurqq
...........XquVWW!WVVutrrq
.........XquVWWW!WVVutrrk
........qtuW!WWWWVustqqk
.......ruVVWWWWVustuqqk
......ruWW!WWVustsqqk
.....ruVWWWVutssqqk
....qtVWVuttssqkk
...qruVVustqqk
...qrttusrrk
....krrqqk
.....kkk
''',
    )
    p.dots(102, 72, '..qqqq/..stuuuq/qBuvvvur/BDGHEBtq/.BEGEDB/..qqsq/..qvqq/...t')


SIDE = '''
....XXXYYYYX
...XYYZZUUZX
...YZUUUVVUZY
...YUUUVVVUUY
..XZUVVVUVVUY
..YUVVUVVVUUZ
..YVUUZUVUUZZY
..YUVUVVVUZUY
..YUUZUUVVUZUY
..YUZZUVUVUZUY
..YVZZUUUVZZZY
.XUVZYVUVUZUY
.YUVZYUUUUZUY
.YVUZXUUZUZUY
YVUUYXUZUZUYY
YUUZYUVZUZUY
YUZYXUUZUZUY
.YX.YUZUUZUY
....XZUUZYZY
....XUZVZYY
....XZZUZY
.....XYZY
.......Y
'''

REST = '''
..XYZZZZYY
..YZUUUUZY
.XZUUVUVUY
.XUUVVVUUY
.YUVVUVUUZY
.YUVUVVVUUY
.YUVVZUVUUZY
.YVVVUVVVUZY
.YUVUZUVUUZY
.YVUZUUVUUZZX
.YUUZUVUVZUZY
.YZUUVVUVUUZY
.YUUUVUZUUUXY
.YUZZUVZUVZXY
.YVUYUVYUUZY
.XUYUVUYYVZY
..YYUVZYUVY
...XVZYUVZY
...YUZYUUY
...YZUUZY
...XZUUZY
....YZYY
.....Y
'''


def far_rest(p):
    p.dots(70, 131, SIDE)
    p.bands('''#abcddcba#
70 91 92 93 94 96 96 96 97 98 99 100
73 87 88 89 90 92 93 94 95 96 97 98
81 82 83 84 86 88 89 90 93 95 97 98
95 78 79 80 83 85 87 89 91 94 96 97
101 77 78 79 81 84 85 88 89 92 94 95
105 75 76 77 78 81 84 86 88 91 93 94
107 76 77 79 81 84 85 86 88 90 92 93
110 74 75 76 77 79 83 84 87 89 91 92
118 72 73 74 75 77 81 82 85 88 89 90
128 69 70 71 72 74 78 79 82 85 88 89
132 70 71 72 73 75 79 80 83 86 88 89''')
    p.silk('a', 76, 105, 81, 107, 89, 107)
    p.silk('b', 78, 101, 82, 104, 89, 104)
    p.silk('c', 79, 111, 85, 108)
    p.silk('e', 75, 115, 74, 120)
    for j, c in enumerate('asurA2BBAtraak#'):
        p.silk(c, 69, 119 + j, 77, 121 + j, 87, 122 + j)
    p.dots(72, 124, '...u/.sts/tsv!ts.s/..ts.stu/..s...s')


def near_rest(p):
    p.dots(127, 141, REST)
    p.bands('''abccdedcba#
69 130 132 133 134 135 135 135 135 136 137 138 139
72 128 129 130 132 134 137 138 139 141 143 144 145
78 127 128 129 132 134 140 143 146 147 149 150 151
83 126 127 128 131 134 141 145 148 150 151 152 153
93 130 131 132 134 135 142 146 149 152 154 155 156
102 134 135 136 138 139 144 146 150 154 155 156 157
105 132 133 134 135 136 138 141 146 155 157 158 159
108 133 134 135 137 140 145 146 150 153 155 156 157
110 130 131 132 133 135 141 141 147 153 156 157 158
113 128 129 130 132 133 136 138 148 153 156 157 158
117 127 128 129 130 132 138 143 147 153 155 156 157
126 124 125 126 127 129 136 140 146 151 153 154 155
134 121 122 123 124 126 133 138 144 148 151 152 153
138 122 123 124 125 127 132 137 141 146 150 151 152''')
    p.silk('f', 134, 72, 139, 73, 143, 76)
    p.silk('f', 134, 75, 137, 74, 140, 75)
    p.silk('c', 133, 82, 137, 96, 142, 101)
    p.silk('e', 142, 88, 145, 95, 149, 99)
    p.silk('b', 132, 103, 137, 102, 145, 105, 151, 105)
    p.silk('c', 135, 104, 143, 106, 154, 105)
    p.silk('e', 134, 105, 140, 107, 148, 107)
    p.silk('b', 134, 108, 147, 108, 152, 107)
    p.silk('a', 130, 111, 138, 108)
    p.silk('c', 135, 113, 145, 110, 152, 110)
    p.silk('e', 133, 113, 142, 111)
    p.silk('c', 143, 116, 148, 123)
    p.silk('f', 132, 117, 129, 125)
    p.dots(138, 117, '...s...s./.su..su./.tus.t./..tsrt/...ut/.us.tuu/sr...s')
    for j, c in enumerate('aquvskA2BBABqrtusak#'):
        p.silk(c, 122, 122 + j, 129, 125 + j, 143, 127 + j, 151, 126 + j)
    p.dots(128, 130, '......s/..t..svs...r/rtvtsv!utrsts/..s..svr...s/......s')
