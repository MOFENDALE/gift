"""应门的远臂。八道袖织向；腕先到，手指从侧面绕住门棱。"""

from paint27 import SIDE, tween, weave
from paint27 import hands as h
from paint27 import sleeve as s

# 下垂到斜掌的两个中间相，指腹留在小指下侧。
HANG = '''
.......XXYYY
......YZUUUZY
.....YZUUVVUY
.....YUVVVUUY
....YZUVVUUZY
....YUVUVVUZY
...YVVUZVVUUY
...YVUZUVUUZY
..YZUUVVUVUZY
..YUVZYUUZUUY
.YUVZYVVUZUZY
.YUUZYVUUVZY
YVUYYUUVUZUY
YUY.YUZUZUY
YY.YVUZUZUY
...YUVZUZY
..YUVZUZUY
..YVZUUZY
..YZUUZY
...YUZY
...YZY'''
LOW = '''
............YY
..........YYUUYY
.........YUVVVUUY
........YVVUUUVUY
.......YUVUVVUVUY
......YVVUVUVUUZY
.....YUVZUVUVUUUY
.....YUZUVVUZUUZY
....YUZUVVUZUUZY
...YVZYVVUZUUUZY
..YVYYVVUZUUZUY
.YUYUVVUZUUZUYY
YUYUVVUZUUZUY
YYUVVUZUUZUY
.YVUZUVUZUY
.YUZUVUZUY
..YVUZUZY
..YUUZZY
...YYY'''
# 指端尚未触门，掌心压平，拇根绕到上方。扣紧时近指节在亮面，远指尖入阴。
READY = '''
.......YY
......YVUY
..YYY.YUUY
.YUVVYYZUY
..YYVVUUVUY
.YYYUZUVVVUY
YUVVVUUZUVVVY
.YYYZUUUVUVVUY
.YVVUUVVUVVUUUYY
YUUZUUUVVUUUVVVUYY
.YYYZUVUUUVUUUUVUUY
..YUVUUVVUUUVUUUZUY
..YZZZUUUUZUUUUZZY
...YYUUZZUUUUZZYX
.....YZZZZZZZYYX
.......YYYYYY'''
CLOSED = '''
......XX
.....XZUY
..YY.YVVY
.YUVUYUVZY
.XZVVUZUVY
..XZUVVVVUY
.YXZUUZUVVUYY
YUZUVUUUVVVVUYY
XZYUUZUVVUUUVUUYY
.YYXZUUUVUVVUVVUUY
.YVZUVUUZUUUUVUUZY
.XZZUUZZUUUVUUUZZY
..XXZZZUUUUUZUZZYX
..YUYZZZUUUZZZYYX
..XZZYXXXYYYYXX
...XX'''
# 在侧掌与展开之间插一档：小鱼际先转出，再开拇指。
SPREAD = '''
.....YY
....YVUY
..YYYVVY
.YVVYVUY
.YUUYUUYY
YUVUYVUYUY
YUVUZVUYVY
.YVUZUVZUY
.YUUZUVZUY
.YVUVVUVUY
.YVUUZUVUY..Y
.YVUZUUUVY.YUY
..YUUUVZUVYUYY
..YUUZZUVUUUY
..YVUUVUVVUY
..YVUZUUUUY
...YUUZUUVY
...YZUUVUZY
....YZUZUY
....YUUVUY
....YVUUVY
.....YVUUY
.....YUZY'''
# 回折不捏拳。末节先靠拢，再带动整组向屋内卷。
FOLD = '''
........YY
.....YYYVUY
....YUUYUVUY
...YVVYYUZVY
..YVUYUVYUVY
..YUZYVUZUY
.YVUYUVVUUY...YY
.YVYUVUUUVY..YVY
.YVUZUUUVUY.YUVY
.YUUUZZUVVYYUVY
.YUUUUZUVZUVUY
.YUUUZUUUUUVY
.YUUZUVVUVVY
..YVUZUUUUY
..YUUUZUVY
..YZUUZUVY
..YVUUUZY
..YUVUUY
..YUUZY'''

# 拇根在斜摊前一拍露尖，平掌接住翻腕中段，外指沿侧面排开。
FAN = """
.......YYYY
....YYYUVVUY
...YZUUVUUUVY
..YYUVVUZUVVUY
.YUVVVUVVVUUVUY
..YZZUVVUUUVUVUYY
.YVVVZUUUZUVVUUUZY
YVUZUUVVVUVUUUVUUY
.YZZUVUUUVUUUUZZUY
.YUVUUZZUUUVUZZYX
.YVUZUUZZZUUZYY
..YYUZYYZZZYYX
....YY..XXX"""
FLAT = """
....YYYYYYY
..YYUVVUVUUYY
.YVUUUVUZUVUUY
YUUZVVUUUUVVUUY
.YYZZUUVVVUVUVUY
YVVUUZZUVUUUVUUY
YZZUUUUUZUVUUZY
.YYYZZUUUUUZUY
....YYYZZZZYY
.......YYYY"""
NARROW = """
..YY
.YVUY
.YVUY
YVUVYY
YUUYVUY
.YVZVUY
.YUUUUY
.YUUUVUY
..YVZUVY
..YVUVUY
..YVZUUVY
..YVZUUUY
...YUVVUY
...YVUZUY
...YUUUUY
...YUUZUY
....YVUUY
....YVUUUY
....YUVUUY
....YUVUUY
.....YZUY
......YY"""

# 名、从手腕到掌稿左上角、原格稿。
POSES = {
    'fan': (-16, -5, FAN),
    'flat': (-15, -5, FLAT),
    'narrow': (-9, -19, NARROW),
    'rest': (-7, -4, SIDE),
    'hang': (-8, -4, HANG),
    'slant': (-8, -3, h.SLANT),
    'low': (-11, -3, LOW),
    'drop': (-14, -3, h.DROP),
    'bridge': (-15, -5, h.BRIDGE),
    'reach': (-16, -7, h.REACH),
    'ready': (-16, -9, READY),
    'touch': (-15, -10, h.TOUCH),
    'catch': (-14, -10, h.CATCH),
    'hold': (-14, -9, CLOSED),
    'peel': (-14, -7, h.PEEL),
    'join': (-13, -10, h.JOIN),
    'base': (-13, -11, h.BASE),
    'ridge': (-10, -15, h.RIDGE),
    'edge': (-9, -18, h.EDGE),
    'turn': (-9, -19, h.TURN),
    'spread': (-8, -20, SPREAD),
    'open': (-8, -21, h.OPEN),
    'soft': (-8, -19, h.SOFT),
    'beckon': (-8, -18, h.BECKON),
    'fold': (-7, -17, FOLD),
    'inward': (-6, -17, h.INWARD),
    'opal': (-12, -13, h.OPAL),
    'scoop': (-15, -12, h.SCOOP),
    'half': (-17, -11, h.HALF_OPEN),
    'invite': (-18, -10, h.INVITE),
}
BEATS = [
    (0, 'rest'),
    (5, 'hang'),
    (8, 'slant'),
    (10, 'low'),
    (12, 'drop'),
    (14, 'bridge'),
    (15, 'fan'),
    (17, 'reach'),
    (18, 'ready'),
    (20, 'touch'),
    (22, 'catch'),
    (25, 'hold'),
    (73, 'catch'),
    (75, 'touch'),
    (76, 'ready'),
    (78, 'reach'),
    (79, 'fan'),
    (81, 'bridge'),
    (83, 'drop'),
    (96, 'bridge'),
    (97, 'flat'),
    (98, 'peel'),
    (100, 'join'),
    (101, 'base'),
    (102, 'ridge'),
    (104, 'edge'),
    (105, 'narrow'),
    (106, 'turn'),
    (108, 'spread'),
    (110, 'open'),
]
for t in (110, 128):
    BEATS.extend(
        (t + dt, name)
        for dt, name in [
            (3, 'soft'),
            (5, 'beckon'),
            (7, 'fold'),
            (9, 'inward'),
            (11, 'fold'),
            (13, 'beckon'),
            (15, 'soft'),
            (17, 'open'),
        ]
    )
BEATS.extend(
    [
        (148, 'soft'),
        (150, 'spread'),
        (152, 'turn'),
        (153, 'narrow'),
        (154, 'edge'),
        (156, 'ridge'),
        (158, 'opal'),
        (160, 'scoop'),
        (162, 'half'),
        (164, 'invite'),
    ]
)

SECTIONS = [
    (0, s.FALL),
    (4, s.FALL),
    (9, s.START),
    (13, s.BEND),
    (16, s.HALF),
    (20, s.PUSH),
    (25, s.GRIP),
    (36, s.PUSH),
    (44, s.GRIP),
    (52, s.PUSH),
    (64, s.GRIP),
    (75, s.GRIP),
    (84, s.DOWN),
    (94, s.DOWN),
    (99, s.UP),
    (102, s.RISE),
    (106, s.HELLO),
    (110, s.SHOW),
    (119, s.CURL),
    (128, s.SHOW),
    (137, s.CURL),
    (145, s.SHOW),
    (151, s.HELLO),
    (156, s.RISE),
    (163, s.UP),
    (170, s.UP),
    (182, s.DOWN),
    (200, s.UP),
]

# 腕心相对于演员原幅；扣木段 x 改读门棱，y 绝对位置不跟肩升降。
WRIST = [
    (0, (75, 146)),
    (4, (74, 145)),
    (9, (67, 141)),
    (13, (66, 135)),
    (16, (65, 128)),
    (20, (59, 114)),
    (22, (57, 112)),
    (25, (55, 112)),
    (74, (55, 112)),
    (76, (60, 114)),
    (79, (65, 122)),
    (84, (69, 134)),
    (89, (71, 137)),
    (94, (71, 136)),
    (99, (68, 123)),
    (103, (64, 105)),
    (107, (64, 94)),
    (110, (65, 90)),
    (113, (65, 90)),
    (119, (68, 95)),
    (122, (67, 95)),
    (128, (64, 90)),
    (131, (64, 90)),
    (137, (67, 94)),
    (140, (66, 94)),
    (145, (64, 90)),
    (149, (64, 91)),
    (154, (61, 97)),
    (158, (57, 108)),
    (164, (50, 119)),
    (168, (49, 120)),
    (174, (43, 127)),
    (181, (34, 141)),
    (185, (33, 142)),
    (191, (38, 134)),
    (197, (46, 124)),
    (200, (48, 122)),
]


def arm(p, f, edge, lean, sink):
    pose = next(n for t, n in reversed(BEATS) if t <= f)
    wx, wy = tween(WRIST, f)
    if 17 <= f <= 78:
        wx = edge + {
            17: 21,
            18: 19,
            19: 17,
            20: 15,
            21: 15,
            22: 13,
            23: 12,
            24: 12,
            74: 12,
            75: 15,
            76: 17,
            77: 18,
            78: 19,
        }.get(f, 11)
    dx, dy, glyph = POSES[pose]
    p.dots(wx + dx, wy + dy, glyph)
    marks = list(tween(SECTIONS, f))
    endx = wx - (marks[-4] + marks[-2]) // 2
    endy = wy - (marks[-3] + marks[-1]) // 2
    # 分配到肩、腋、肘、袖折，袖口两端始终围着腕转。
    # 肘窝往衣内收，拇指压木时避免把前臂压成一道滚边。
    ex, ey = tween(
        [
            (0, (0, 0)),
            (9, (0, 1)),
            (14, (4, 0)),
            (19, (11, 5)),
            (25, (14, 6)),
            (35, (11, 4)),
            (45, (10, 3)),
            (56, (10, 3)),
            (66, (11, 4)),
            (74, (13, 5)),
            (79, (16, 4)),
            (86, (15, 2)),
            (93, (14, -1)),
            (98, (13, -4)),
            (102, (8, -6)),
            (106, (2, -7)),
            (114, (2, -6)),
            (120, (4, -6)),
            (128, (2, -6)),
            (138, (4, -6)),
            (146, (2, -6)),
            (154, (3, -4)),
            (160, (7, -3)),
            (170, (6, -4)),
            (185, (7, 0)),
            (200, (6, -3)),
        ],
        f,
    )
    for i, k in enumerate((0, 0.10, 0.23, 0.32, 0.39, 0.44, 0.83, 1)):
        x = round((lean - 2) * (1 - k) + endx * k)
        y = round((12 + sink) * (1 - k) + endy * k)
        fold = (0, 0.18, 0.52, 0.88, 1, 0.98, 0.48, 0)[i]
        x += round(ex * fold)
        y += round(ey * fold)
        for j in (4 * i, 4 * i + 2):
            marks[j] += x
            marks[j + 1] += y
    weave(p, marks)

    def mid(i):
        x, y, u, v = marks[4 * i : 4 * i + 4]
        return (x + u) // 2, (y + v) // 2

    return pose, mid(0), mid(4), (wx, wy)
