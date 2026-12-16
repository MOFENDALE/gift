"""垂袖起势的四道半侧与门棱抓捏。线下留出指头之间的暗隙，不旋转整块手掌。"""

from cloth import BEATS, POSES

EXTRA = {
    'loose': (
        -13,
        -4,
        '''
............YYY
..........YYUVUY
.........YUVVVUY
.......YYUVUVVUUY
......YUVUVVVUUUY
.....YUVZUVVUUUZY
....YVUUVUVUUUZY
...YVVUZUUUVUUY
..YVUUVUUVUUZY
.YVUZVUUUZUUY
.YUYVUZUUZUY
YUYUVUZVUUY
YYUVUZUUZY
.YVYYUUZY
.YUYUVZY
..YYUZY
...YYY''',
    ),
    'trail': (
        -15,
        -4,
        '''
.............YYYY
..........YYYUVVUY
.........YUVVVVUUVY
.......YYUVVVVVUUUY
.....YYUVVZUVUVUUY
....YUVVUZUVUUUUZY
...YUVUZUVUUUUUZY
..YUVZUVUUZUUZY
.YUVZUVUZUUZY
YUVYUVUZUUZY
.YYUVUZUUZY
.YUVYUVZY
..YYUUZY
...YYY''',
    ),
    'rise': (
        -12,
        -13,
        '''
.YYY
YUVVY
.YUVVYY
.YYUVUVY
.YVYUUVUY
..YUZUVUVY
..YVUZUVVUY
...YUUVVUUVY
....YUVUUVUUY
....YVUVUUUUY
.....YUUZUVUY
.....YVUUZUVY
......YUUUUUY
.......YUVUUY
.......YUUZY
........YYY''',
    ),
    'slope': (
        -11,
        -17,
        '''
..YY
.YVUY
.YVVVY
..YVUVY
.YUYVUVY
.YVUZUUVY
..YVUZVUY
..YUVUUUVY
...YUVVUUY
...YVZUVUUY
....YVUVUVY
....YUUZUVUY
.....YUVUUUY
.....YVUUZUY
......YUVUUUY
......YVUZUUY
.......YUUUVY
.......YUVUUY
........YUUY
.........YY''',
    ),
    'press': (
        -14,
        -9,
        '''
.......XX
.....XXZUY
..YY.XUVUY
.XZVVYUVZY
.XYUUUZUVY
..XXZUVVVUY
.YXYZZUUVVUYY
XZYYVUUUVVVVUYY
XXZZUUUVVUUUVUUYY
.YXXYUUZUVVVUVVUUY
.XYYVUUUZUUUVUUUZY
.XXYYUZZUUUVUUUZZY
..XXYZZZUUUUUZUZZX
..XYUZZZUUUZZZYYX
..XXZYXXXYYYYXX
...XX''',
    ),
    'offer': (
        -19,
        -8,
        '''
.YYYY
YUVVVYY
.YZUVVUYY.....YY
.YUVVUVUVYYY.YVY
..YYZUVVVUVVYVUY
.YUUUVZUVVVUUVVYY
..YYZUUUVVUVVVUUVUY
...YZZUVVZUVVVUUVUUY
....YUZUVVUVUUUUUVUY
......YYZZZUUUUUUZY
.........YYZZZZZZY
...........YYYYYY''',
    ),
}


def palm(p, x, y, f):
    name = next(n for t, n in reversed(BEATS) if f >= t)
    if name == 'hold':
        name = 'press'
    if 85 <= f <= 92:
        name = 'low'
    if 93 <= f <= 95:
        name = ['drop', 'loose', 'trail'][f - 93]
    if 101 <= f <= 103:
        name = ['rise', 'ridge', 'slope'][f - 101]
    if f == 155:
        name = 'slope'
    if f == 157:
        name = 'rise'
    if 174 <= f <= 193:
        name = 'offer'
    dx, dy, glyph = (EXTRA if name in EXTRA else POSES)[name]
    if name in ('open', 'spread', 'soft'):
        for j, line in enumerate(glyph.strip().splitlines()):
            p.dots(x + dx + round((dy + j) * 0.17), y + dy + j, line)
    else:
        p.dots(x + dx, y + dy, glyph)
    # 指根压进门内暗面，第三节不随掌背平移。握紧时让出一线木色。
    if name == 'press':
        p.dots(x - 11, y - 3, 'X/Z/X/./X/Y/X')
    return name
