"""原格小袄与双髻沿用，演员在原地独立排两次，不借前版的时间轴。"""

import sys
from dataclasses import replace
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from v31.invite.export import record as record31
from v31.invite.ink import at, coat, head, palm, sleeve, stamp, trousers
from v31.invite.keys import SIZE, Drawing, pt, sample

sys.path.pop(0)

# fmt: off
# 全部为世界格。髋、腰、胸、颈、伸手侧肩。B 先出一下颈，掌等候时胸才跟上。
TRUNK={
'B':[
 (0,400,307,400,292,400,277,403,263,412,274),
 (14,400,307,400,292,400,277,403,263,412,274),
 (30,400,307,400,292,401,277,406,263,413,274),
 (53,400,307,401,292,403,277,409,264,415,274),
 (78,400,307,401,292,404,277,410,264,416,274),
 (97,400,307,401,292,404,277,410,264,416,274),
 (115,400,307,401,292,404,278,410,265,416,275),
 (130,400,307,401,292,403,278,409,265,415,275),
 (150,400,307,401,292,403,277,408,264,415,274),
 (171,400,307,400,292,400,277,404,263,412,274),
 (179,400,307,400,292,400,277,404,263,412,274)],
'C':[
 (0,400,307,400,292,401,277,405,263,413,274),
 (38,400,307,400,292,401,277,405,263,413,274),
 (66,400,307,400,292,401,277,405,263,414,274),
 (98,400,307,400,292,401,277,405,263,414,274),
 (120,400,307,400,292,401,277,405,263,414,275),
 (151,400,307,400,292,401,277,405,263,414,275),
 (175,400,307,400,292,401,277,405,263,413,274)]}
# 伸掌侧肘、腕与掌稿夹角。肩的水平前送和肘的松弛错拍，指端最终交给狮缘复验。
REACH={
'B':[
 (0,424,294,432,316,10),(18,424,294,432,316,10),
 (26,425,294,435,315,24),(28,425,294,436,314,33),
 (29,425,294,437,314,9),(34,426,294,442,311,28),
 (40,426,295,446,306,-12),(49,427,295,450,300,-6),
 (60,429,294,452,294,0),(72,431,293,454,290,3),
 (86,431,293,454,290,4),(90,431,293,454,289,4),
 # 先让须边压一下指腹，再顺颊从上到下抚一回；这段不带动肩和膝。
 (97,430,294,453,291,3),(103,429,294,452,289,0),
 (111,429,293,453,286,-3),(116,429,293,453,286,-3),
 (122,430,294,453,288,1),(134,430,295,454,292,7),
 (142,431,294,455,292,8),(146,431,293,455,290,6),
 (151,430,294,453,291,4),(155,427,295,450,290,11),
 (160,424,296,445,293,7),(165,420,297,441,297,0),
 (166,420,297,440,298,16),(172,418,297,438,299,0),
 (179,418,297,438,299,0)],
'C':[
 (0,421,296,438,311,19),(25,421,296,438,311,19),
 (33,421,296,439,310,23),(44,422,296,443,305,-7),
 (52,423,296,445,299,0),(62,426,295,449,293,3),
 (76,430,293,454,289,5),(90,430,293,454,289,5),
 (98,430,293,453,289,6),(108,430,293,453,288,9),
 (121,430,294,453,291,1),(130,430,295,453,292,0),
 (141,430,294,455,291,5),(146,430,294,455,291,6),
 (152,429,294,451,293,1),(162,425,295,448,300,-4),
 (165,424,295,446,303,-11),(166,424,296,446,304,13),
 (170,422,296,443,308,-4),(171,422,296,442,308,32),
 (173,422,296,441,309,25),(179,422,296,440,310,20)]}
# 近身空手放低，手背与衣摆的亮滚边错开。
QUIET={
'B':[(0,387,274,377,295,371,318,0),(27,387,274,377,295,371,318,0),
 (56,390,275,378,295,371,318,2),(85,391,275,379,295,372,318,3),
 (114,391,276,379,296,372,319,3),(150,389,275,378,295,371,318,2),
 (177,387,274,377,295,371,318,0)],
'C':[(0,388,274,378,295,372,318,3),(57,388,274,378,295,372,318,3),
 (92,388,274,378,295,371,318,2),(148,388,274,378,295,371,318,2),
 (172,388,274,378,295,372,318,3)]}
HAND={
'B':[(0,'rest'),(29,'half'),(37,'lift'),(45,'test'),(53,'level'),(62,'reach'),
 (90,'touch'),(101,'give'),(121,'stroke'),(140,'ease'),(149,'back'),
 (155,'droop'),(160,'test'),(166,'lift')],
'C':[(0,'half'),(39,'lift'),(47,'test'),(55,'level'),(67,'reach'),
 (90,'touch'),(98,'give'),(110,'stroke'),(139,'ease'),(149,'back'),
 (157,'test'),(166,'lift'),(171,'half')]}
# 目光先换，唇后松。用微笑状态，不做弧眼大笑。
MOOD={
 'B':[(0,'rest'),(25,'curious'),(103,'warm'),(163,'happy')],
 'C':[(0,'curious'),(38,'rest'),(74,'curious'),(117,'warm')]}
# fmt: on


def values(track, f):
    return tuple(map(round, sample(track, f)))


def pose(take, f):
    body = values(TRUNK[take], f)
    arm = values(REACH[take], f)
    idle = values(QUIET[take], f)
    points = body + arm[:4] + idle[:6]
    p = Drawing(
        f,
        *zip(points[::2], points[1::2]),
        (394, 335),
        (416, 329),
        (388, 372),
        (412, 366),
        0,
        0,
        0,
        0,
    )
    return p, (at(f, HAND[take]), arm[-1]), idle[-1]


def look(take, f):
    if take == "B":
        yaw, tilt, swing = values(
            [
                (0, 6, 0, 0),
                (12, 6, 0, 0),
                (26, 7, 2, -1),
                (52, 7, 4, 1),
                (66, 7, 4, 0),
                (106, 7, 4, 0),
                (143, 7, 3, 0),
                (165, 6, 0, 1),
                (177, 6, 0, 0),
            ],
            f,
        )
        up = at(f, [(0, 1), (16, 0), (27, -1), (60, 1), (92, -1), (129, 0), (157, 1)])
        blinks = (40, 151)
    else:
        yaw, tilt, swing = 6, 1, 0
        up = at(
            f,
            [
                (0, 1),
                (22, 0),
                (24, -1),
                (53, 0),
                (66, 1),
                (95, 0),
                (98, -1),
                (121, 0),
                (148, 1),
            ],
        )
        blinks = (59, 157)
    blink = max(0, 3 - min(abs(f - i) for i in blinks))
    mood = at(f, MOOD[take])
    to = None
    mix = 0
    for end, m in MOOD[take][1:]:
        if end - 10 < f < end:
            to = m
            mix = (f - end + 10) / 10
    return head(
        "A",
        yaw=yaw,
        mood=mood,
        to=to,
        mix=mix,
        gaze=2,
        up=up,
        blink=blink,
        tilt=tilt,
        swing=swing,
    )


def hem(a, g):
    # 固定盆位的站姿，襟下折到身后；原稿的直边会被抬起的远袖让出来。
    layer = Image.new("RGBA", SIZE)
    coat(layer, g)
    x, y = g.hip
    layer.paste((0, 0, 0, 0), (x + 21, y - 2, x + 28, y + 15))
    stamp(
        layer,
        x + 19,
        y - 3,
        (
            "..aq",
            ".aaaq",
            "qqqagq",
            "ffffygq",
            "ffgyggq",
            "ggTTDDgq",
            "TTTTTDDq",
            "TTTTTDggq",
            "TTTTDgyyq",
            "TTTgyygdq",
            "yyyggwwwdq",
            "gggLLLwwdq",
            "LLLLLLwwdq",
            "LLLLLwwwdq",
            "LLLLwwwdq",
            "wwwwwddq",
            "ddddqqq",
            "qqqq",
        ),
    )
    a.alpha_composite(layer)


def shoe(a, foot):
    # 远脚微侧，鞋尖与金滚边同时挑起，鞋面梅瓣压进侧缝。
    stamp(
        a,
        *pt(foot, 3, -9),
        (
            "maqqq",
            "fcaqkk",
            "fycraqqkk",
            "ccrrrrraaakk",
            "rrrrrrrrrrraqk",
            "rrrrrrccccrrqk",
            "rrrraaaaaayygk",
            "gggyffffffgqqk",
            "qqqqqqqqqqqkk",
            "kkkkkkkkkkk",
        ),
    )


def record(p, m, active):
    row = record31(p, m)
    row["hand"], row["turn"] = active
    return row


def draw(take, f):
    p, active, angle = pose(take, f)
    # 用画右的远臂伸掌；表中 shoulder/elbow/wrist 始终记伸手臂，方便合成读取。
    garment = replace(
        p,
        frame=16 if take == "B" else 20,
        back=p.shoulder,
        free=p.elbow,
        palm=p.wrist,
        shoulder=p.back,
        elbow=p.free,
        wrist=p.palm,
    )
    a = Image.new("RGBA", SIZE)
    m = Image.new("RGBA", SIZE)
    m.alpha_composite(palm(*active), pt(p.wrist, -24, -24))
    sleeve(a, garment, False)
    trousers(a, garment, False)
    shoe(a, p.far)
    trousers(a, garment, True)
    hem(a, garment)
    a.alpha_composite(palm("far", angle), pt(p.palm, -24, -24))
    sleeve(a, garment, True)
    a.alpha_composite(look(take, f), pt(p.neck, -64, -66))
    m.paste((0, 0, 0, 0), (0, 0, *SIZE), a)
    a.alpha_composite(m)
    return p, active, a, m
