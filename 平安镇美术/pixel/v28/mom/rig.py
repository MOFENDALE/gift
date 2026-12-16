"""林晚娘的承重与手路。相对髻顶 / 脚下中心；世界足印单独存放。"""

from dataclasses import dataclass
from itertools import pairwise
from math import hypot, sqrt

from kid.timing import anchors, track


def point(p, q, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(p, q))


def offset(a, x, y):
    return (a[0] + x, a[1] + y)


def bend(p, q, length, pole):
    # 关节按投影长度折入；正面时容许膝向镜头，而不是硬向两旁打开。
    x, y = point(p, q, 0.51)
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = max(1, hypot(dx, dy))
    depth = sqrt(max(4, length * length - d * d / 4)) * pole
    return round(x + dy * depth / d), round(y - dx * depth / d)


@dataclass
class Foot:
    x: int
    y: int
    lift: int = 0
    pitch: int = 0  # 鞋尖比后跟高多少；负值为提跟
    direction: float = 1

    @property
    def ankle(self):
        return self.x - round(self.pitch * 0.32) * self.direction, self.y - self.lift - 9 + min(
            0, self.pitch
        )

    @property
    def contact(self):
        return self.x + (-5 if self.pitch > 0 else 13 if self.pitch < 0 else 0) * self.direction


def step(f, marks, x, y, forward=True):
    # 地面接点不动，退步不做夸大的踮趾。两种幅度的摆腿各有独立弧线。
    for (land, a, b, leave), (end, c, d, _) in pairwise(marks):
        roll = forward and c - a >= 26
        if f <= leave:
            heel = forward and land >= 0 and f - land < 3
            pitch = max(0, 5 - 2 * (f - land)) if heel else -max(0, 6 - 2 * (leave - f)) if roll else 0
            return Foot(a - x, 240 + b - y, 0, pitch)
        if f < end:
            p = round(100 * (f - leave) / (end - leave))
            curve = (
                [
                    (0, 0, 0, -6),
                    (14, 5, 4, -10),
                    (32, 22, 11, -9),
                    (50, 49, 14, -4),
                    (70, 81, 10, 2),
                    (87, 97, 5, 6),
                    (100, 100, 0, 5),
                ]
                if roll
                else [(0, 0, 0, 0), (20, 11, 4, -3), (55, 60, 8, -1), (85, 94, 3, 2), (100, 100, 0, 0)]
            )
            t, l, r = track(p, curve)
            return Foot(round(a + (c - a) * t / 100) - x, 240 + round(b + (d - b) * p / 100) - y, l, r)
    land, a, b, _ = marks[-1]
    return Foot(a - x, 240 + b - y, 0, max(0, 5 - 2 * (f - land)) if forward else 0)


@dataclass
class Rig:
    far: Foot
    near: Foot
    x: int = 0
    y: int = 240
    hip: int = 0
    drop: int = 0
    roll: int = 0
    chest: int = 0
    lean: int = 0
    twist: int = 0
    shoulder: int = 0
    neck: int = 0
    nod: int = 0
    look: int = 5
    yaw: int = 5
    swing: int = 0
    free: tuple = (-32, 143)
    hold: tuple = (32, 142)
    elbow: tuple = None
    wave: int = 0
    grip: bool = False
    breath: int = 0

    def joints(self):
        pelvis = (self.hip, 136 + self.drop)
        waist = (self.hip + round(self.lean * 0.32), 114 + self.drop)
        rib = (self.hip + self.lean + self.chest, 88 + self.drop - self.breath)
        nape = offset(rib, round(self.lean * 0.32), -21)
        crown = offset(nape, self.neck, -30 + self.nod)
        bones = []
        for sign, foot, wrist in [(1, self.far, self.hold), (-1, self.near, self.free)]:
            sh = offset(
                nape, sign * (21 - round(abs(self.yaw) * 1.22) - self.twist), 7 + sign * self.shoulder
            )
            elbow = (
                self.elbow if sign < 0 and self.elbow else bend(sh, wrist, 37, -0.65 if sign > 0 else -0.84)
            )
            hip = offset(
                pelvis,
                sign * (11 - round(abs(self.yaw) * 0.68) + round(self.twist * 0.55)),
                sign * self.roll,
            )
            knee = bend(
                hip,
                foot.ankle,
                46 if sign > 0 else 47.5,
                0.09 + self.yaw * 0.089 if self.yaw >= 0 else self.yaw * 0.1,
            )
            bones.append((sh, elbow, wrist, hip, knee, foot.ankle))
        return (pelvis, waist, rib, nape, crown), bones

    def centre(self):
        (pelvis, waist, rib, neck, head), arms = self.joints()
        weights = [(head, 12), (neck, 3), (rib, 23), (waist, 11), (pelvis, 15)]
        for a, b, c, d, e, f in arms:
            weights.extend(
                [
                    (point(a, b, 0.5), 3),
                    (point(b, c, 0.5), 2),
                    (point(d, e, 0.46), 8),
                    (point(e, f, 0.45), 4),
                    (f, 1),
                ]
            )
        return tuple(round(sum(p[i] * w for p, w in weights) / 100) for i in (0, 1))


def gait(pose, p, slow=False):
    # 先着跟、压胯、过脚、后蹬；手比换肩迟 2–3 格到顶。
    hip, drop, roll, chest, twist, shoulder, swing = track(
        p,
        [
            (0, -1, 3, 2, 3, 3, 3, 0),
            (3, 2, 7, 3, 3, 4, 2, -2),
            (8, 4, 1, -2, -2, 0, 0, 1),
            (12, 2, 0, -3, -3, -2, -2, 3),
            (16, 1, 3, -2, -3, -3, -3, 1),
            (19, -2, 7, -3, -3, -4, -2, 2),
            (24, -4, 1, 2, 2, 0, 0, -1),
            (28, -2, 0, 3, 3, 2, 2, -3),
            (32, -1, 3, 2, 3, 3, 3, 0),
        ],
    )
    pose.hip, pose.drop, pose.roll = hip, drop, roll
    pose.chest, pose.twist, pose.shoulder = chest, twist, shoulder
    pose.lean = 3 if slow else 5
    pose.swing = swing
    pose.neck = 2
    pose.yaw = 8 if not pose.grip else 6
    pose.look = 8 if not pose.grip else 6
    for sign in (1, -1):
        a, b = track(
            (p + 16 * (sign == 1)) % 32,
            [
                (0, 23, -6),
                (3, 32, -11),
                (6, 24, -8),
                (10, 4, -1),
                (14, -21, -2),
                (18, -32, -7),
                (22, -24, -4),
                (26, -3, 0),
                (30, 14, -3),
                (32, 23, -6),
            ],
        )
        w = (
            round(a * (0.64 if slow else 1)) + sign * (18 if pose.grip else 10),
            143 + round(drop * 0.6) + b,
        )
        if sign < 0:
            pose.free = w
        elif not pose.grip:
            pose.hold = w
    return pose


def cycle(f, slow=False):
    count = 24 if slow else 16
    span = 31 if slow else 49
    x = round(f * span / count)

    def feet(parity):
        return [
            (i * count, i * span + span // 2, 239 if parity else 235, (i + 1) * count + 2)
            for i in range(parity - 2, 7, 2)
        ]

    r = Rig(step(f, feet(0), x, 240), step(f, feet(1), x, 240), x)
    return gait(r, round(f * 16 / count) % 32, slow)


FAR = [
    (0, 233, 387, 18),
    (32, 296, 387, 50),
    (64, 347, 387, 186),
    (198, 355, 387, 225),
    (239, 374, 387, 273),
    (285, 384, 370, 400),
]
NEAR = [
    (-16, 199, 391, 2),
    (16, 265, 391, 34),
    (48, 319, 391, 66),
    (76, 323, 391, 200),
    (211, 326, 391, 241),
    (254, 342, 391, 260),
    (271, 354, 374, 400),
]
ROOT = [
    (0, 216, 392),
    (16, 248, 392),
    (32, 280, 392),
    (40, 296, 392),
    (48, 310, 392),
    (56, 321, 392),
    (62, 327, 392),
    (66, 329, 392),
    (72, 335, 392),
    (76, 336, 392),
    (83, 334, 392),
    (178, 334, 392),
    (191, 337, 392),
    (200, 342, 392),
    (211, 338, 392),
    (227, 339, 392),
    (238, 348, 392),
    (252, 357, 392),
    (260, 358, 392),
    (271, 365, 385),
    (275, 367, 383),
    (285, 371, 375),
]


def bridge(f):
    x, y = track(f, ROOT)
    r = Rig(step(f, FAR, x, y, f <= 66), step(f, NEAR, x, y, f < 51), x, y)
    _, _, wx, wy = anchors(f)
    r.grip = f < 170
    if r.grip:
        r.hold = (wx - 18 - x, wy - 16 - y + 240)
    if f <= 48:
        return gait(r, f % 32)
    # 手先低蓄、再被孩子牵高，肩比腕晚两拍，骨盆最后随上。
    r.hip, r.drop, r.roll, r.lean, r.chest, r.shoulder, r.twist = track(
        f,
        [
            (48, 1, 3, -2, 5, -3, -3, -3),
            (51, -2, 7, -3, 5, -3, -2, -4),
            (56, -3, 2, 2, 5, 1, 0, 0),
            (60, -1, 1, 3, 5, 3, 2, 2),
            (64, 1, 5, 2, 4, 1, 2, 3),
            (67, 2, 4, 2, 3, 1, -1, 3),
            (70, 1, 2, 1, 6, 3, -4, 2),
            (73, 3, 3, -1, 9, 3, -5, 1),
            (77, 4, 7, -2, 11, 2, -1, -1),
            (82, 1, 4, -1, 9, 0, 1, 0),
            (88, 0, 2, 0, 7, 0, 0, 0),
            (97, -2, 4, 1, 8, 1, 1, 1),
            (105, -1, 2, 1, 6, 1, 1, 1),
            (114, 1, 1, 0, 3, 1, 0, 2),
            (125, 3, 0, -1, 4, 1, -1, 0),
            (132, 2, 3, -1, 6, 0, -1, -1),
            (141, 1, 2, -1, 5, 0, 0, 0),
            (150, 0, 1, 0, 4, 1, 0, 1),
            (158, -1, 4, 2, 7, 1, 1, 1),
            (170, 0, 3, 1, 5, 1, 0, 0),
            (180, 3, 5, -1, 6, 1, 2, 1),
            (189, -2, 3, -3, 4, -2, 1, 2),
            (198, 2, 6, 2, 3, -1, -2, 2),
            (206, 4, 1, 2, 0, -1, -2, 0),
            (213, -1, 5, -2, -2, 0, -1, 0),
            (224, -3, 2, -2, -3, 1, 0, 0),
            (231, 0, 1, 3, -4, -1, 2, 0),
            (241, 4, 4, 2, -5, -1, 1, -1),
            (249, 2, 1, 1, -7, 0, 2, -2),
            (255, -2, 6, -2, -6, -2, 1, -1),
            (264, 3, 2, 2, -4, 0, 1, 0),
            (272, -2, 5, -1, -3, 1, 0, 1),
            (280, -3, 1, 2, -1, 0, 0, 1),
            (286, 1, 4, 1, 0, 0, 0, 0),
            (298, 2, 1, -1, 2, 1, 0, 0),
            (315, 1, 2, -1, 1, 0, 0, 0),
            (329, -1, 3, -2, -4, -1, 1, 1),
            (337, -2, 6, -2, -8, -2, 2, 1),
            (344, -1, 2, -2, -6, 0, 1, 0),
            (349, -2, 4, -1, -7, 0, 2, 0),
            (359, -1, 2, 0, -4, 0, 1, 0),
        ],
    )
    r.free = track(
        f,
        [
            (48, -47, 140),
            (51, -49, 139),
            (57, -26, 144),
            (63, -3, 138),
            (67, -6, 140),
            (73, -25, 143),
            (77, -38, 140),
            (84, -29, 144),
            (96, -24, 146),
            (113, -31, 141),
            (128, -26, 144),
            (145, -31, 143),
            (165, -28, 145),
            (181, -36, 139),
            (192, -30, 141),
            (207, -21, 135),
            (219, -30, 137),
            (233, -20, 144),
            (243, -20, 145),
            (250, -38, 126),
            (255, -35, 132),
            (266, -26, 139),
            (274, -32, 143),
            (285, -29, 145),
            (311, -30, 143),
            (330, -34, 137),
            (340, -27, 127),
            (354, -23, 133),
            (359, -22, 135),
        ],
    )
    if not r.grip:
        r.hold = track(
            f,
            [
                (170, 51, 133),
                (174, 47, 137),
                (181, 35, 143),
                (189, 33, 145),
                (198, 30, 148),
                (204, 34, 144),
                (211, 37, 137),
                (219, 31, 143),
                (241, 34, 140),
                (258, 30, 145),
                (268, 38, 139),
                (284, 31, 143),
                (315, 32, 142),
                (342, 25, 144),
                (359, 30, 143),
            ],
        )
    r.look, r.yaw, r.neck, r.nod = track(
        f,
        [
            (48, 6, 6, 2, 0),
            (60, 5, 6, 2, 0),
            (65, 4, 6, 1, 1),
            (72, 4, 5, 2, 4),
            (79, 5, 4, 4, 6),
            (88, 5, 4, 3, 5),
            (97, 4, 4, 3, 6),
            (102, 5, 4, 2, 4),
            (114, 9, 5, 3, 0),
            (124, 9, 7, 2, 0),
            (131, 9, 8, 2, 2),
            (141, 8, 7, 2, 0),
            (151, 7, 7, 1, 0),
            (161, 4, 6, 3, 5),
            (177, 5, 4, 4, 6),
            (188, 3, 3, 2, 4),
            (199, 0, 2, 0, 2),
            (210, -4, -2, -1, 3),
            (223, -6, -4, -2, 6),
            (231, -6, -4, -2, 5),
            (249, -5, -3, -3, 6),
            (259, -4, -1, -2, 4),
            (273, 1, 0, 0, 2),
            (288, 5, 3, 2, 0),
            (312, 4, 3, 2, 1),
            (323, 0, 2, 0, 2),
            (334, -5, 0, -1, 5),
            (345, -4, -1, -3, 6),
            (359, -4, 0, -1, 4),
        ],
    )
    # 近鞋提起才向画左翻，远鞋第二步缩成斜前。双撑时鞋轴和朝向都不能滑。
    if 202 <= f:
        r.near.direction = (
            track(
                f,
                [
                    (202, 10),
                    (204, 6),
                    (206, 0),
                    (208, -6),
                    (211, -10),
                    (242, -10),
                    (248, -6),
                    (254, -5),
                    (262, -5),
                    (268, 0),
                ],
            )[0]
            / 10
        )
        r.far.direction = track(f, [(226, 10), (232, 5), (237, 0), (274, 0), (282, 5)])[0] / 10
    r.breath = track(f % 42, [(0, 0), (15, 1), (24, 1), (36, 0)])[0]
    return r
