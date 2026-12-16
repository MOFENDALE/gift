"""五秒全身表演。所有身段均先落到世界关节，再交冬青袄绘制。"""

import sys
from math import dist
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIX = HERE.parents[1]
for path in (PIX, PIX / "v28", PIX / "v27" / "wave", PIX / "v26"):
    if str(path) not in sys.path:
        sys.path.append(str(path))
from v27.wave.score import cue, grid, joint
from v27.wave.score import path as ease
from v27.wave.step import foot

# 骨盆中心、沉髋、上胸相对骨盆的侧倾、腰拧、胸口朝向、髋坡、肩开量、吸气提胸。
WEIGHT = [
    (0, 247, 0, 0, 0, 0, 0, 4, 0),
    (5, 247, 0, 0, 0, 0, 0, 4, 1),
    (10, 248, 1, -1, 0, -1, -1, 5, 1),
    (15, 254, 4, -2, 2, -2, -2, 7, 0),
    (20, 259, 3, 2, 2, -3, -2, 9, -1),
    (24, 258, 0, 1, 0, -2, -1, 12, 0),
    (28, 251, 0, -4, -1, 0, 0, 15, 1),
    (32, 239, 4, -6, -3, 1, 3, 18, 0),
    (36, 229, 7, -4, -3, 2, 3, 19, -1),
    (41, 219, 4, 1, -2, 3, 1, 20, 0),
    (46, 216, 1, 5, 0, 2, -2, 21, 1),
    (49, 220, 0, 4, 1, 0, -2, 21, 2),
    (55, 227, 3, 1, 2, -1, 1, 21, 1),
    (58, 231, 5, -2, 1, -1, 2, 21, 0),
    (62, 232, 3, -4, 0, -2, 1, 21, 1),
    (69, 229, 0, -6, -2, -3, -1, 21, 2),
    (76, 227, 1, -5, -2, -3, -2, 21, 1),
    (83, 225, 2, -3, -1, -2, -1, 21, 0),
    (91, 228, 5, 1, 1, 2, 1, 22, -2),
    (97, 230, 3, -1, 1, 1, 1, 21, -1),
    (103, 228, 0, -4, -1, -1, 0, 21, 1),
    (110, 226, 1, -2, -2, -2, -1, 21, 1),
    (116, 227, 4, 1, 0, 0, 1, 21, 0),
    (121, 230, 5, 3, 2, 1, 2, 20, -1),
    (128, 233, 3, 1, 2, 2, 2, 20, -1),
    (135, 232, 0, -2, 0, 1, 0, 21, 1),
    (141, 230, 1, 0, -1, 0, -1, 21, 0),
    (149, 230, 1, 0, -1, 0, -1, 21, 0),
]
# 近侧上/前臂角，远侧上/前臂角，二肩高度差，远臂向镜头时损失的投影长度。
ARMS = [
    (0, 102, 79, 83, 72, 0, 0, 0),
    (10, 103, 78, 84, 73, 1, 0, 0),
    (16, 111, 75, 86, 78, 3, 1, 1),
    (22, 109, 79, 84, 73, 5, 2, 2),
    (30, 99, 69, 78, 74, 2, 1, 1),
    (36, 91, 61, 75, 81, -2, 0, 0),
    (42, 91, 74, 79, 89, -3, 0, 0),
    (49, 99, 89, 84, 90, -2, 0, 0),
    (54, 103, 94, 80, 85, 1, 0, 0),
    (58, 106, 91, 73, 88, 4, 0, 0),
    (62, 103, 88, 58, 82, 7, 0, 0),
    (66, 101, 84, 44, 61, 8, 0, 0),
    (70, 100, 84, 35, 32, 6, 0, 1),
    (73, 99, 86, 32, 8, 5, 0, 1),
    (76, 98, 85, 32, -20, 5, 0, 1),
    (80, 97, 83, 34, -55, 4, 0, 0),
    (84, 97, 78, 36, -75, 3, 0, 0),
    (87, 98, 75, 36, -78, 2, 0, 0),
    (92, 102, 72, 37, -70, 0, 1, 2),
    (96, 102, 73, 37, -65, 1, 1, 1),
    (101, 100, 80, 36, -77, 3, 0, 0),
    (106, 97, 84, 37, -73, 4, 0, 0),
    (110, 97, 85, 41, -69, 4, 1, 0),
    (114, 99, 84, 50, -61, 3, 3, 2),
    (118, 103, 84, 62, -44, 0, 4, 5),
    (122, 107, 86, 68, -15, -2, 5, 7),
    (126, 106, 92, 73, 18, -3, 4, 6),
    (130, 104, 94, 78, 51, -1, 2, 3),
    (135, 98, 87, 84, 80, 1, 0, 0),
    (140, 97, 82, 84, 86, 2, 0, 0),
    (145, 99, 84, 81, 82, 1, 0, 0),
    (149, 99, 84, 81, 82, 1, 0, 0),
]
FACE = [
    (0, "side"),
    (10, "edge"),
    (13, "between"),
    (16, "three"),
    (19, "oblique"),
    (22, "half"),
    (26, "bias"),
    (31, "front"),
    (116, "bias"),
    (128, "front"),
]
CHEST = [(0, "side"), (16, "edge"), (21, "between"), (26, "three"), (34, "half"), (43, "front")]
MOOD = [
    (0, "calm"),
    (9, "curious"),
    (33, "warm"),
    (65, "smile"),
    (90, "laugh"),
    (95, "smile"),
    (116, "warm"),
    (131, "smile"),
    (140, "warm"),
]
# 颏、坠、鬓梢、裙摆惯性、摆腿裥。吸气时颈先于衣纹伸展。
FOLLOW = [
    (0, 0, 0, 0, 0, 0),
    (8, -1, 0, 0, 0, 0),
    (15, -3, 2, 1, -2, 1),
    (20, 1, 3, 2, -5, 2),
    (25, 2, 1, 2, -8, 5),
    (30, -1, -3, -2, 3, 8),
    (36, 3, -2, -2, 10, 11),
    (41, 1, 2, 1, 7, 12),
    (45, -1, 3, 2, 9, 11),
    (51, -2, 1, 1, 2, 6),
    (56, 2, -2, -1, -6, 3),
    (60, 3, -1, -1, -5, 1),
    (67, -3, 1, 1, 0, -1),
    (73, -2, 2, 1, 4, -1),
    (81, -1, -1, -1, 0, 1),
    (87, 1, 0, 0, -1, 1),
    (92, 5, -2, -1, -3, 2),
    (97, 2, -1, 0, -1, 2),
    (103, -2, 2, 1, 2, 0),
    (111, 0, 1, 1, 0, -1),
    (116, 2, -1, 0, -1, -1),
    (122, 5, -2, -2, -4, 2),
    (127, 3, -1, -1, -4, 3),
    (133, -1, 2, 1, 1, 1),
    (140, 1, -1, 0, 2, -1),
    (147, 0, 0, 0, 0, 0),
]


def pose(f):
    x, dy, bend, hip, turn, bank, spread, breath = grid(f, WEIGHT)
    na, nb, fa, fb, tilt, lost1, lost2 = ease(f, ARMS)
    nod, swing, lock, hem, stride = grid(f, FOLLOW)
    blink = max(cue(f - i, [(-200, 0), (0, 1), (1, 2), (3, 1), (4, 0)]) for i in (14, 53, 118))
    row = {
        "frame": f,
        "rootX": x,
        "drop": dy,
        "lean": bend,
        "hip": hip,
        "turn": turn,
        "bank": bank,
        "breath": breath,
        "view": cue(f, FACE),
        "chest": cue(f, CHEST),
        "mood": cue(f, MOOD),
        "gaze": cue(f, [(0, 0), (5, -1), (26, 0), (115, -1), (125, 0)]),
        "nod": nod,
        "blink": blink,
        "swing": swing,
        "lock": lock,
        "hem": hem,
        "stride": stride,
    }

    def points(prefix, names, values):
        for name, (i, j) in zip(names.split(), values):
            row[prefix + name + "X"] = i
            row[prefix + name + "Y"] = j

    for near, side, d in [(False, "far_", 1), (True, "near_", -1)]:
        sh = x + bend + d * spread, 88 + dy - breath - round(d * tilt / 2)
        el = joint(sh, 34 if near else 34 - lost1, na if near else fa)
        wr = joint(el, 35 if near else 35 - lost2, nb if near else fb)
        key, flip, ax, sy, ay, contact = foot(f, near)
        h = (x + hip + d * min(spread // 2, 10), 151 + dy + bank * d)
        (flex,) = grid(
            f,
            [
                (0, 7),
                (16, 12),
                (22, 16 if near else 10),
                (26, 12),
                (32, 4),
                (37, -6 if near else 9),
                (43, -5 if near else 13),
                (50, -6 if near else 18),
                (55, -5 if near else 7),
                (60, -6 if near else 4),
                (69, -4 if near else 2),
                (93, -6 if near else 4),
                (103, -3 if near else 2),
                (120, -5 if near else 5),
                (139, -3 if near else 2),
            ],
        )
        k = round((h[0] + ax) / 2) + flex, round((h[1] + ay) / 2) - (sy < 252) * 2
        points(side, "shoulder elbow wrist hip knee ankle", [sh, el, wr, h, k, (ax, ay)])
        row.update(
            {
                side + "upper": round(dist(sh, el), 2),
                side + "lower": round(dist(el, wr), 2),
                side + "thigh": round(dist(h, k), 2),
                side + "shin": round(dist(k, (ax, ay)), 2),
                side + "boot": ("r_" if flip else "") + key,
                side + "soleY": sy,
                side + "plant": int(bool(contact)),
                side + "footX": contact[0] if contact else "",
                side + "footY": contact[1] if contact else "",
            }
        )
    return row


def pt(r, key):
    return r[key + "X"], r[key + "Y"]
