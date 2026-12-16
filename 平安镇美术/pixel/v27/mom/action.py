"""林晚娘的足印、重心和视线。世界坐标的鞋点不从角色根推算。"""

import csv
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import itertools

import numpy as np
from kid.timing import RELEASE, anchors, track

from mom import Paper, boot, hand, ink, render

# (首个接地帧，踝横轴，支撑底缘，下一次腾脚起点)。初始前后脚同撑。
FAR = [(28 * i, 182 + 38 * i, 387, 28 * i + 16) for i in range(4)] + [
    (112, 345, 387, 278),
    (289, 353, 387, 331),
    (343, 370, 387, 367),
    (377, 384, 370, 490),
]
NEAR = [(28 * i + 14, 201 + 38 * i, 391, 28 * i + 30) for i in range(-1, 4)] + [
    (126, 322, 391, 294),
    (302, 326, 391, 344),
    (354, 338, 391, 355),
    (365, 358, 374, 490),
]
# 右脚先退应避开左脚离地，两个后撤半步中间留双支撑。


def step(f, marks):
    for (_, x, y, leave), (land, nx, ny, _) in itertools.pairwise(marks):
        if f <= leave:
            return x, y, 0, 0
        if f < land:
            phase = round(100 * (f - leave) / (land - leave))
            pos, lift, tilt = track(
                phase,
                [
                    (0, 0, 0, 0),
                    (10, 4, 2, -9),
                    (28, 19, 6, -12),
                    (52, 52, 9, -3),
                    (76, 86, 6, 9),
                    (90, 97, 3, 6),
                    (100, 100, 0, 0),
                ],
            )
            return (
                round(x + (nx - x) * pos / 100),
                round(y + (ny - y) * pos / 100),
                lift,
                tilt,
            )
    _, x, y, _ = marks[-1]
    return x, y, 0, 0


def pick(f, changes):
    return next(v for i, v in reversed(changes) if f >= i)


VIEW = [
    (0, "between"),
    (102, "three"),
    (117, "down"),
    (172, "three"),
    (179, "between"),
    (184, "edge"),
    (189, "side"),
    (234, "edge"),
    (237, "between"),
    (241, "three"),
    (253, "down"),
    (282, "three"),
    (287, "oblique"),
    (292, "half"),
    (298, "bias"),
    (302, "front"),
    (318, "left-bias"),
    (326, "left-half"),
    (333, "left-oblique"),
    (339, "left-three"),
    (347, "left-down"),
    (369, "left-three"),
    (372, "left-oblique"),
    (375, "left-half"),
    (378, "left-bias"),
    (381, "front"),
    (384, "bias"),
    (386, "half"),
    (389, "oblique"),
    (391, "three"),
    (395, "between"),
    (406, "three"),
    (413, "oblique"),
    (415, "half"),
    (418, "bias"),
    (420, "front"),
    (423, "left-bias"),
    (425, "left-half"),
    (428, "left-oblique"),
    (430, "left-three"),
    (435, "left-down"),
    (459, "left-three"),
    (463, "left-oblique"),
    (467, "left-half"),
    (471, "left-bias"),
    (475, "front"),
]
CHEST = [
    (0, "between"),
    (118, "three"),
    (188, "between"),
    (193, "edge"),
    (245, "between"),
    (253, "three"),
    (296, "half"),
    (313, "front"),
    (392, "half"),
    (400, "three"),
    (424, "half"),
    (435, "front"),
]
MOOD = [
    (0, "calm"),
    (52, "smile"),
    (84, "calm"),
    (112, "curious"),
    (129, "surprise"),
    (138, "curious"),
    (150, "warm"),
    (175, "focus"),
    (194, "curious"),
    (211, "smile"),
    (236, "warm"),
    (261, "curious"),
    (277, "smile"),
    (300, "warm"),
    (321, "curious"),
    (346, "smile"),
    (358, "warm"),
    (383, "smile"),
    (417, "warm"),
    (429, "laugh"),
    (442, "smile"),
    (449, "warm"),
    (466, "smile"),
]
LOOK = [
    (0, 0),
    (91, 1),
    (99, 2),
    (169, 1),
    (207, 0),
    (228, 2),
    (278, 0),
    (285, -1),
    (323, 1),
    (341, 2),
    (367, -1),
    (381, 1),
    (412, -1),
    (424, 2),
    (463, 0),
]
BLINK = [35, 96, 133, 172, 235, 281, 320, 371, 418, 457]


# 抬脚才准转鞋。五相由鞋头转向观众，再向画左落脚。
TOE = """
...#OAAOO#...
..#BCDDDCB#..
.#BDEFFFEDB#.
#ACFFFGFFECA#
#BEFgeegEFEB#
#CDFeggeFECC#
#CFgecaegGEC#
#DEceFGecFED#
#FcgecGgecFE#
#EGFHFFGFFEC#
#CDEEFFEDCCB#
#BBCCCDCCCBB#
#OABBBBBBAAO#
#vxyyzyyyyvq#
.###########.
"""


# 走路取三分之四鞋尖，后脚暗、近脚亮。鞋底在踝轴下跨一粒；坡度由原足谱给出。
WALK_SHOE = """
.#011OOAAO00#
.#0#OBCDDCB#
.#0#ACEEFFDC#
.#OACDEFFGFDB#
.#OACDEFFECFCA#
.#OAABEeccgeFD#
.#OABcbeggbbeFCA#
.#AacgDEgcegGFFCA#
.#AecgaBGFHFFGeebA#
.#ecAGBCCFEEcacDEO#
.#ABBBAABCEEFFEDDC#
.#CCBBBBAAABBCCCBO#
.#qvyyvqaaaAABBAOO#
.#OOAA#vxyyzyyyxvq#
....#############
"""


@lru_cache(None)
def walking_shoe(far, tilt):
    leg = Paper()
    boot(leg, 0, 239, far)
    leg.im.paste((0, 0, 0, 0), (90, 225, 150, 240))
    leg.patch(-7, 225, WALK_SHOE.strip().replace("\n", "/"))
    if far:
        shadow = {ink[a]: ink[b] for a, b in zip("HGFEegcyx", "EDCBbcavu")}
        toe = leg.im.crop((110, 225, 135, 240))
        toe.putdata([shadow.get(c, c) for c in toe.get_flattened_data()])
        leg.im.paste(toe, (110, 225))
    return leg.im.crop((90, 175, 150, 247)).rotate(tilt, center=(30, 56))


def walk(b, f, feet):
    for i, (x, y, t) in enumerate(feet):
        direction = (
            2 if not i else pick(f, [(0, 2), (296, 1), (297, 0), (299, -1), (301, -2)])
        )
        # 末次摆步腾空时才换回停步鞋面，不挪支点。
        if f < (92 if i else 106):
            shoe = walking_shoe(not i, t)
            b.paste(shoe, x - 30, y + 1 - shoe.getbbox()[3])
        elif abs(direction) == 2:
            boot(b, x, y, not i, t, direction < 0)
        else:
            a = Paper()
            boot(a, 0, 239, False, 0, direction < 0)
            if direction == 0:
                a.im.paste((0, 0, 0, 0), (90, 225, 150, 240))
                a.patch(-6, 225, TOE.strip().replace("\n", "/"))
            else:
                shoe = a.im.crop((99, 225, 142, 240)).resize((32, 15), 0)
                a.im.paste((0, 0, 0, 0), (90, 225, 150, 240))
                a.paste(shoe, -16, 225)
            shoe = a.im.crop((90, 175, 150, 247)).rotate(t, center=(30, 56))
            b.paste(shoe, x - 30, y + 1 - shoe.getbbox()[3])
        if not t:
            b.stitch("#", x - 2, y, x + 2, y)


@lru_cache(None)
def wrist(key, angle):
    return hand(key).resize((86, 76), 0).rotate(angle, center=(43, 38))


def walking_body(pose, f):
    # 裙与靴分层：过脚时由膝尖顶开中裥，起伏衰减到绣袄下缘。
    under = Paper()
    pose["feet"](under)
    dress = render(**(pose | {"feet": False}))
    phase, crest = track(
        f % 14,
        [(0, -17, 1), (3, -13, 3), (6, -5, 6), (9, 6, 7), (12, 13, 3), (14, 17, 1)],
    )
    fade = min(1, (112 - f) / 10)
    y, x = np.mgrid[180:235, 60:180]
    u = (x - 120 - phase) / 36
    lift = fade * (5 + crest * np.maximum(0, 1 - u * u)) * np.clip((y - 180) / 30, 0, 1)
    j = np.rint(y + lift).astype(int)
    cloth = np.asarray(dress)[j, x]
    dress.paste(Image.fromarray(cloth), (60, 180))
    under.im.alpha_composite(dress)
    return under.im


def acting(f):
    x, y = track(
        f,
        [
            (0, 172, 392),
            (98, 305, 392),
            (112, 324, 392),
            (120, 331, 392),
            (126, 334, 392),
            (275, 334, 392),
            (284, 336, 392),
            (292, 337, 392),
            (304, 339, 392),
            (326, 339, 392),
            (336, 345, 392),
            (345, 351, 392),
            (354, 354, 392),
            (365, 364, 380),
            (377, 371, 375),
        ],
    )
    _, _, wx, wy = anchors(f)
    far = step(f, FAR)
    near = step(f, NEAR)
    feet = [(a - x, 239 + b - y + 1 - l, t) for a, b, l, t in (far, near)]
    # 脚下的前后相位、近侧压胯、上身反拧和袖摆不是同一个节奏。
    p = f % 28
    if f <= 112:
        hip, drop, turn, hem, nod, swing = track(
            p,
            [
                (0, -2, 3, 3, 1, 0, -1),
                (3, -4, 5, 3, -2, 1, 0),
                (8, 0, 0, 0, -6, 0, 2),
                (14, 2, 3, -3, -1, 0, 1),
                (17, 4, 5, -3, 2, 1, 0),
                (22, 0, 0, 0, 6, 0, -2),
                (28, -2, 3, 3, 1, 0, -1),
            ],
        )
        lean = 2 + round(turn * 0.6)
        stride = round((near[0] - far[0]) * 0.68)
        if f >= 102:
            hip, drop, lean, turn, hem, stride = track(
                f, [(102, hip, drop, lean, turn, hem, stride), (112, -1, 2, 2, 1, 1, 0)]
            )
            if f == 112:  # 收步这一格保留原足距挑摆，再接静褶。
                stride = round((near[0] - far[0]) * 0.58)
    else:
        hip, drop, lean, turn, hem, nod, swing = track(
            f,
            [
                (112, -1, 2, 2, 1, 1, 0, -1),
                (116, 0, 4, 4, 2, -3, 3, 1),
                (121, 2, 1, 5, 1, -4, 5, 3),
                (126, 0, 2, 4, 0, 3, 5, -2),
                (131, -2, 3, 7, -1, 1, 6, -1),
                (139, 0, 1, 4, 0, 0, 4, 1),
                (149, 1, 2, 6, 0, 0, 7, 0),
                (157, 1, 3, 7, 0, 0, 9, 1),
                (167, 0, 2, 5, 0, 0, 6, 0),
                (177, -1, 1, 3, 1, 0, 2, -2),
                (188, -2, 0, 1, 2, 0, -2, -3),
                (196, -1, 1, 2, 1, 0, 0, 2),
                (205, 0, 0, 2, 0, 0, 0, 0),
                (218, 0, 1, 2, 0, 0, 1, 0),
                (231, 1, 0, 3, 0, 0, 0, 0),
                (242, 1, 1, 4, -1, 0, 4, 2),
                (256, 0, 3, 6, 0, 0, 9, 0),
                (269, 0, 2, 5, 0, 0, 7, -1),
                (277, -2, 3, 6, -1, -2, 6, 1),
                (288, 2, 0, 4, -2, -3, 4, 3),
                (292, 2, 3, 3, -2, 0, 3, 1),
                (297, -1, 1, 2, -1, 3, 4, -1),
                (304, 0, 3, 1, 0, -2, 5, 1),
                (313, 0, 1, 0, 0, 0, 2, 0),
                (323, -1, 2, -2, -1, 0, 3, 1),
                (334, -2, 1, -3, -2, -3, 5, 2),
                (345, 2, 2, -4, -2, 1, 7, -2),
                (352, 0, 1, -6, -1, -2, 8, 0),
                (356, 1, 4, -5, 0, -4, 7, 1),
                (363, -1, 1, -3, 1, 2, 6, -1),
                (367, -2, 3, -2, 0, 3, 4, 1),
                (373, 2, 1, 0, 0, -2, 2, -2),
                (380, 0, 3, 1, 1, -1, 1, 1),
                (388, -1, 1, 2, 2, 1, 1, -2),
                (398, 0, 0, 3, 1, 0, -1, 1),
                (409, 0, 1, 2, 0, 0, 0, 0),
                (420, -1, 2, -1, -1, 0, 2, 2),
                (428, 0, 2, -3, -1, 0, 5, 0),
                (434, 1, 4, -6, -2, 1, 9, -2),
                (439, 1, 2, -5, -1, 1, 6, 1),
                (444, 1, 4, -6, -1, 0, 8, 0),
                (452, 0, 2, -5, 0, 0, 7, 0),
                (460, 0, 1, -4, 0, 0, 5, 1),
                (472, -1, 0, -1, 0, 0, 1, -1),
                (479, 0, 1, 0, 0, 0, 1, 0),
            ],
        )
        stride = round((near[2] - far[2]) * 1.1)
    view = pick(f, VIEW)
    chest = pick(f, CHEST)
    mood = pick(f, MOOD)
    gaze = pick(f, LOOK)
    blink = max(0, 2 - min(abs(f - b) for b in BLINK))
    # 视线过正面时先落到孩子身上。下珠二拍后才跟上，发梢反向弯。
    if view.startswith("left-") and gaze != 2:
        gaze = -gaze
    if 327 <= f <= 366 or 426 <= f < 458:
        gaze = 2
    lag, lock = track(
        f,
        [
            (0, 0, 0),
            (101, 0, 0),
            (104, 2, 1),
            (109, -1, 0),
            (115, 0, 0),
            (178, 0, 0),
            (185, -1, -1),
            (194, 0, 1),
            (201, 0, 0),
            (232, 0, 0),
            (239, 1, 2),
            (248, 0, 0),
            (283, 0, 0),
            (289, 1, 2),
            (299, -1, 0),
            (306, 0, -1),
            (314, 0, 0),
            (320, 1, 2),
            (332, 1, 1),
            (338, 0, -1),
            (349, 0, 0),
            (370, 0, 0),
            (377, -2, -1),
            (389, -1, -2),
            (398, 0, 1),
            (403, 0, 0),
            (413, 0, 0),
            (419, 1, 2),
            (429, 1, 1),
            (436, 0, -1),
            (443, 0, 0),
            (465, 0, 0),
            (472, -1, -1),
            (479, 0, 1),
        ],
    )
    swing += lag
    if f < 99:
        lock = round(swing * 0.55)
    shoulder = {"front": 22, "half": 21, "three": 19, "between": 14, "edge": 10}[chest]
    # 近臂逆着步幅摆；孩子从身后经过时，左肘让出视线。
    if f < 112:
        a, b = track(
            p,
            [
                (0, 22, -8),
                (3, 26, -11),
                (8, 9, -3),
                (14, -19, -4),
                (17, -23, -7),
                (23, -1, 0),
                (28, 22, -8),
            ],
        )
    else:
        a, b = track(
            f,
            [
                (112, 9, -3),
                (118, 13, -6),
                (126, 3, 0),
                (134, -3, -3),
                (143, 1, 0),
                (159, 2, -1),
                (182, 0, 0),
                (201, -1, -1),
                (245, 1, 0),
                (274, 2, 0),
                (291, -3, -4),
                (311, -6, -9),
                (330, -9, -13),
                (348, -12, -19),
                (357, -10, -17),
                (369, -8, -11),
                (381, -1, -4),
                (396, 0, 0),
                (414, -1, -1),
                (435, -6, -9),
                (446, -5, -7),
                (461, -3, -3),
                (479, 0, 0),
            ],
        )
    free = "relax"
    reach = 0
    bend = 0
    if f < 112:
        if f > 105:
            a, b = track(f, [(105, a, b), (112, 9, -3)])
        angle, reach, bend = track(
            p,
            [
                (0, 9, 5, -1),
                (4, 21, 6, -2),
                (9, 7, 1, 1),
                (14, -17, -4, 2),
                (18, -25, -6, 0),
                (24, -6, 0, 0),
                (28, 9, 5, -1),
            ],
        )
        fade = min(1, (112 - f) / 6)
        reach = round(reach * fade)
        bend = round(bend * fade)
        free = wrist("relax", round(angle * fade))
    elif 285 <= f <= 350:
        # 掌先收在腹前，听见身后动静再向画左下让，孩子露眼时不以袖挡脸。
        a, b, reach, bend, angle = track(
            f,
            [
                (285, a, b, 0, 0, 0),
                (294, 1, -5, 0, -1, 6),
                (305, 11, -9, -1, -3, 15),
                (317, 17, -14, -1, -5, 23),
                (326, 15, -13, 0, -5, 19),
                (335, 8, -9, 1, -3, 6),
                (341, 1, -7, 0, -1, -7),
                (346, -7, -13, -1, -1, -13),
                (350, a, b, 0, 0, 0),
            ],
        )
        free = wrist("relax", angle)
    rise = min(0, round(b * 0.26)) if f < 112 or 285 <= f <= 350 else 0
    neararm = (
        (-shoulder + lean + reach, 72 + drop - turn),
        (-shoulder - 7 + round(a * 0.43) + bend, 107 + drop + rise),
        (-shoulder - 7 + a, 142 + drop + b),
        free,
    )
    if f < RELEASE:
        tx, ty = wx - 18 - x, wy - 16 - y + 240
        key = None
    else:
        tx, ty = track(
            f,
            [
                (263, 52, 130),
                (266, 48, 132),
                (271, 43, 137),
                (280, 37, 139),
                (291, 38, 138),
                (310, 34, 141),
                (331, 33, 140),
                (348, 37, 139),
                (360, 33, 141),
                (373, 40, 138),
                (386, 33, 141),
                (404, 32, 140),
                (425, 34, 140),
                (436, 36, 141),
                (479, 33, 141),
            ],
        )
        key = pick(f, [(263, "offer"), (269, "slope"), (273, "curl"), (278, "far")])
    if 285 <= f <= 316:
        # 先护画右，再在孩子绕身时收手；不重新牵握。
        tx, ty, angle = track(
            f,
            [
                (285, tx, ty, 0),
                (291, 42, 139, 4),
                (297, 49, 130, -9),
                (302, 51, 123, -21),
                (309, 39, 132, -12),
                (316, tx, ty, 0),
            ],
        )
        key = wrist("far", angle)
    ex = round((tx + shoulder + lean) / 2) - 9
    ey = round((ty + 73 + drop) / 2) + 6
    fararm = ((shoulder + lean, 73 + drop + turn), (ex, ey), (tx, ty), key)
    pose = {
        "view": view,
        "mood": mood,
        "chest": chest,
        "gaze": gaze,
        "blink": blink,
        "swing": swing,
        "lock": lock,
        "nod": nod,
        "hip": hip,
        "stride": stride,
        "lean": lean,
        "drop": drop,
        "turn": turn,
        "hem": hem,
        "near": neararm,
        "far": fararm,
        "feet": lambda b: walk(b, f, feet),
    }
    return x, y, far, near, wx, wy, pose


@lru_cache(12)
def grasp(state):
    if state <= 2:
        return hand("grip" + str(state))
    # 松握：拇指先起，孩子从余指向右下滑，最后只在食指端搭接。
    a = hand("grip0")
    opening = state - 2
    lifted = hand("offer")
    for y in range(35, 58):
        edge = round(53 - (y - 43) * 0.55 - opening * 0.5)
        a.paste(lifted.crop((33, y, edge, y + 1)), (33, y))
    if opening >= 3:
        a.paste((0, 0, 0, 0), (34, 35, 63, 61))
        a.alpha_composite(lifted, (-1, -1))
        from palm import INK

        lines = [
            "...sstss",
            "..stLLppst",
            ".tppHHLLpps",
            "stpLLLLLLppts",
            "xspLLpppppLLps",
            ".stppsstpLLLps",
            "..stpLpsspLLLps",
            "...tppssxtpLLLps",
            "....ss...xtpLLps",
            "..........xtppx",
            "...........xss",
        ]
        for j, line in enumerate(lines):
            for i, k in enumerate(line):
                if k != ".":
                    a.putpixel((47 + i + (opening - 3 if j < 4 else 0), 49 + j), INK[k])
    return a


def frame(f):
    x, y, far, near, wx, wy, pose = acting(f)
    a = walking_body(pose, f) if f < 112 else render(**pose)
    # 旋转后簪尾、袖角偶有孤点；保留整块肘窝与发际留白。
    alpha = a.getchannel("A")
    ImageDraw.floodfill(alpha, (120, 100), 127)
    small = alpha.point([0] * 255 + [255])
    n = small.histogram()[255]
    assert n < 40, (f, n)
    if n:
        a.paste((0, 0, 0, 0), mask=small)
    body = Image.new("RGBA", (960, 540))
    body.paste(a, (x - 120, y - 240))
    grip = Image.new("RGBA", body.size)
    state = pick(
        f,
        [
            (0, 0),
            (116, 1),
            (124, 2),
            (140, 1),
            (156, 0),
            (251, 1),
            (257, 0),
            (258, 3),
            (259, 4),
            (260, 5),
            (261, 6),
            (262, 7),
            (263, -1),
        ],
    )
    if state != -1:
        grip.paste(grasp(state), (wx - 58, wy - 56))
    row = [
        f,
        x,
        y,
        *far[:3],
        *near[:3],
        far[3],
        near[3],
        x + pose["far"][2][0],
        y - 240 + pose["far"][2][1],
        wx,
        wy,
        state,
        "kid/mom" if 270 <= f < 354 else "mom/kid",
        pose["view"],
        pose["chest"],
        pose["mood"],
        pose["gaze"],
        pose["blink"],
    ]
    return body, grip, row


FIELDS = [
    "frame",
    "x",
    "y",
    "farX",
    "farY",
    "farLift",
    "nearX",
    "nearY",
    "nearLift",
    "farTilt",
    "nearTilt",
    "wristX",
    "wristY",
    "childX",
    "childY",
    "grip",
    "backToFront",
    "view",
    "chest",
    "mood",
    "gaze",
    "blink",
]


def export(out):
    if out.resolve().is_relative_to(Path(__file__).resolve().parents[4]):
        raise ValueError(out)
    (out / "grip").mkdir(parents=True, exist_ok=True)
    rows = []
    for f in range(480):
        body, grip, row = frame(f)
        rows.append(row)
        for dest, img in [(out, body), (out / "grip", grip)]:
            img.save(dest / f"{f:03}.png", compress_level=3)
    with Path(__file__).with_name("exposure.csv").open("w", newline="") as file:
        csv.writer(file, lineterminator="\n").writerows([FIELDS, *rows])


if __name__ == "__main__":
    export(Path(sys.argv[1]))
