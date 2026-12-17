"""画右是孩子的左手。先露侧掌，腕转向镜头，拇指落在脸侧。"""

# 从指尖画到掌根。斜面改外缘、指缝、拇丘，不旋转正掌贴图。
VERTICAL = """
.......YY
....YY.YVY
....YVYYVYYYY
....YVYYVYYVY
....YVUYVUYVYYY
....YVUVVUVUYVY
....YVUVVUVUVY
.YY.YUVVVUVUVY
.YVYYUVVVVVUUY
.YVUVVUUZZUUUY
..YUVUUUUVUUY
...YUUZUVVVUY
....YUUZVVUY
.....YUUUUUY
.....YZUUUY
.....YZZUUY
"""
SLANT = """
.........YY
......YY.YVY
.....YVYYVY.YY
.....YVYUVYYVY
.....YVUVVYUVYYY
....YVUVVUVVYUVY
..Y.YVUVVVUVUVY
.YVYYUVVVVVUVUY
.YVUVVUUZZUVUY
.YVUVVUUUUVUUY
.YUVVUUUVVVUY
..YVVUZUVUUY
...YUUUUVUY
....YUUUUUY
....YZUUUY
....YZZUUY
"""
OUT = """
...........YY
.......YY.YVVY
......YVVYYVY.YY
......YVYUVVYYVY
.....YVVUVVYUVUY
....YVUVVUVVYUVYY
.YY.YUVVVVUVUVVVY
YUVYYVVVVVVVUVYY
YUVVVVUUZZUVUVY
YUVVVVUUUUVUUY
.YUVVUUUVVVUY
.YVVUZUVVUUYY
..YUUZUVUUY
...YUUUUUY
...YZUUUY
...YZZUUY
"""
SWEEP = """
.............YY
.........YY.YVVY
........YVVYYVY.YY
.......YVVYUVVYYVY
......YVVUVVVYUVYY
..YY.YUVVUVVUUVY.YY
.YVVYYUVVVVUVUVYYVY
.YUVVVVVVVVVVUVVVY
.YUVVVVUUZZUVUVYY
.YUVVVZUUUUVUUY
..YUVVZUVVVUUY
..YVVUZUVUUYY
...YUUUUVUY
...YUUUUYY
...YZZUUY
"""
SIDE = """
.............YYY
...........YYVVY
..........YVVUVYY
.........YUVUUYVY
...YYY..YVVUVVVYVY
...YVYYYUVUUVUUVY
...YVUVVVUVVUVUY
...YUVUVVVVUUYY
..YUVUUVUUZUY
..YUVZUUUUYY
..YUVVUUUY
.YUUUVVZY
.YZUUUUY
.YZUUUY
"""
IN = """
.....YY
..YY.YVY
..YVYYVYYYY
..YVYYVYYVY
..YVUVVYUVYYY
..YUVVUVUVYVY
..YVUVVUVVUVY
..YVUVVVUVUVY
YY.YUVVVVVUVY
YVYYUVVZZUUUY
YUVUVUUUUVUUY
.YVVUUZUVVVUY
..YUUUZUVUUY
...YYUUUUUY
.....YZUUUY
.....YZZUUY
"""
DIAGONAL = """
.............YYY
..........YYYVVY
.....YY..YVVVVUY
.....YVYYUVUUYY
....YUVUVVYUUYY
...YVVUVVUUUVY
..YUVVVVUUUYYY
.YUVVZZUUUUY
.YUVVUUUUZY
.YUVUUUZYY
.YZUUUUY
.YZUUYY
"""
LIFT = """
..........YYYY
.....YY.YYVVVY
....YUVYUVVVYY
...YYVVUVUUUYY
..YUVVVVUUUVVY
.YUVVVVUUUUYY
.YZUVVUUZYYY
.YZUUZZYY
.YZUUYY
"""
FLAT = """
.......YYYYYYY
....YYYVVVVVVY
..YYVVVVUUUUYY
.YUVVVVUUUUVVY
.YUVVVUUUUUYY
.YZUVVUUZYY
.YZUUZZYY
.YZUUYY
"""
CURL = """
....YYYYYY
..YYVVVVVVYYY
.YUVVVVUUUUUY
.YUVVVUUUUVUY
.YZUVVUUZUUY
.YZUUZZYYYY
..YYYYY
"""


def wave(stamp, im, w, t, f):
    dx, dy = t[0] - w[0], t[1] - w[1]
    if 128 <= f <= 150 and dx >= 7:
        key, x = SWEEP, 6
    elif 128 <= f <= 150 and dx in (2, 3):
        key, x = SLANT, 7
    elif dy >= 0:
        key, x = CURL, 3
    elif dy >= -3:
        key, x = FLAT, 3
    elif dy >= -6:
        key, x = LIFT, 3
    elif dy >= -10:
        key, x = DIAGONAL, 3
    elif dx >= 7:
        key, x = SIDE, 5
    elif dx >= 3:
        key, x = OUT, 6
    elif dx >= -1:
        key, x = VERTICAL, 8
    else:
        key, x = IN, 8
    rows = key.strip().splitlines()
    # 过顶时指尖仍在向内走；把掌根的平移限制在一粒。
    shift = {-4: -1, -2: 1, -1: -1, 1: 1, 2: 1, 3: -1, 6: 1, 7: -1}.get(dx, 0)
    lift = (
        dy + 3
        if key == CURL
        else dy + 5
        if key == FLAT
        else max(0, dy + 6)
        if key == LIFT
        else 0
    )
    stamp(im, w[0] - x + shift, w[1] - len(rows) + 1 + lift, rows)
