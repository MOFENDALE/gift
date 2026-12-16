"""画面向右为正，正面 0°。两条链按演员左、右记；过背时换遮挡而不换腿。"""

from dataclasses import dataclass
from itertools import pairwise
from math import cos, hypot, pi, radians, sin


def add(a, x, y):
    return round(a[0] + x), round(a[1] + y)


def mix(a, b, t):
    return add(a, (b[0] - a[0]) * t, (b[1] - a[1]) * t)


def curve(f, keys, smooth=True):
    for (a, *p), (b, *q) in pairwise(keys):
        if f <= b:
            t = max(0, (f - a) / (b - a))
            if smooth:
                t = t * t * (3 - 2 * t)
            return tuple(round(x + (y - x) * t) for x, y in zip(p, q))
    return keys[-1][1:]


def pick(f, keys):
    return next(value for at, value in reversed(keys) if f >= at)


def blink(f, beats):
    k = min(abs(f - b) for b in beats)
    return 2 if k <= 1 else int(k == 2)


@dataclass
class Foot:
    x: int
    y: int
    yaw: int
    lift: int = 0
    pitch: int = 0

    @property
    def sole(self):
        return self.x, self.y - self.lift


def step(f, keys, max_swing=16):
    for (a, x, y, angle), (b, u, v, target) in pairwise(keys):
        if f > b:
            continue
        t = f - a
        if t < 0:
            return Foot(x, y, angle)
        # 交接两格，后脚蹬起才换鞋轴。脚跟触地后落前掌。
        n = min(max_swing, b - a - 3)
        if f <= b - n:
            return Foot(x, y, angle, 0, round(5 * max(0, 1 - t / 3)) if a > 0 else 0)
        k = f - b + n
        lift, pitch = curve(
            k / n,
            [
                (0, 0, 0),
                (0.16, 0, -7),
                (0.4, 10, -9),
                (0.61, 14, -3),
                (0.86, 6, 5),
                (1, 0, 5),
            ],
        )
        return Foot(
            *curve(k / n, [(0.16, x, y, angle), (1, u, v, target)]), lift, pitch
        )
    a, x, y, angle = keys[-1]
    return Foot(x, y, angle, 0, max(0, 5 - 2 * (f - a)))


@dataclass
class Limb:
    hip: tuple
    knee: tuple
    ankle: tuple
    foot: Foot
    blade: tuple
    shoulder: tuple
    elbow: tuple
    wrist: tuple
    tip: tuple


@dataclass
class Pose:
    frame: int
    root: tuple
    pelvis: tuple
    waist: tuple
    lower: tuple
    upper: tuple
    collar: tuple
    neck: tuple
    skull: tuple
    chin: tuple
    legs: list
    hip_angle: int
    chest_angle: int
    head_angle: int
    pitch: int
    mood: str
    lid: int
    gaze: int
    swing: int
    grip: int
    lean: int
    hem: int


def articulate(
    f,
    root,
    feet,
    angles,
    bow=0,
    drop=0,
    sway=0,
    roll=0,
    pitch=0,
    breath=0,
    look=0,
    mood="calm",
    lid=0,
    swing=0,
    reach=0,
    phase=0,
    grip=-1,
    wr=None,
    hem=0,
):
    hy, cy, fy = angles
    hs, hc = sin(radians(hy)), cos(radians(hy))
    cs, cc = sin(radians(cy)), cos(radians(cy))
    fs = sin(radians(fy))
    t = bow / 100
    # 每个胸腰断面独立，先坐胯再从腰、下胸到锁骨逐段折入。
    pelvis = add(root, sway - 14 * t * hs, -104 + drop)
    waist = add(pelvis, 2 * hs + 1 * t * cs, -19 + 2 * t)
    lower = add(waist, 1 * cs + 9 * t * cs, -16 + 3 * t)
    upper = add(lower, 1 * cs + 12 * t * cs, -17 + 4 * t - breath)
    collar = add(upper, 14 * t * cs, -12 + 6 * t)
    neck = add(collar, (3 + 1 * t) * fs, -10 + 6 * t)
    skull = add(neck, 2 * fs + sin(radians(pitch)) * 15, -24 + 6 * t)
    chin = add(
        skull, 11 * fs - 20 * sin(radians(pitch)), 21 + 6 * abs(sin(radians(pitch)))
    )
    legs = []
    for i, foot in enumerate(feet):
        side = 1 - 2 * i
        hip = add(pelvis, side * 12 * hc, side * (roll - hs * 2))
        ankle = add(
            foot.sole,
            -sin(radians(foot.yaw)) * min(0, foot.pitch) * 0.45,
            -9 + min(0, foot.pitch) * 0.65,
        )
        # 摆腿提膝，承重膝向脚尖，正背投影下不把双膝挤到一起。
        k = mix(hip, ankle, 0.49)
        bend = max(0, 96 - hypot(ankle[0] - hip[0], ankle[1] - hip[1]))
        knee = add(k, hs * (4 + min(17, bend * 0.94)) + side * hc * 3, -foot.lift * 0.5)
        blade = add(upper, side * cc * 12 - 5 * cs, -2 + side * roll)
        shoulder = add(
            collar,
            side * cc * 23 + cs * (side * 2 - 1),
            2 + side * (-4 * cs + roll) + (7 * t + reach if i == 0 else -2 * t),
        )
        if i == 0 and wr is not None:
            wrist = wr
            d = hypot(wr[0] - shoulder[0], wr[1] - shoulder[1])
            elbow = add(
                mix(shoulder, wr, 0.48),
                -min(15, max(4, (95 - d) * 0.35)),
                5 + reach / 3,
            )
            tip = add(wr, 13, 13) if grip >= 0 or f < 323 else add(wr, 7, 20)
        else:
            # 自由臂让开裾，后摆时肘先往身后退，腕、指依次落后。
            a = phase * side
            elbow = add(
                shoulder,
                side * 7 * cc + cs * (a * 0.53 - 9 - 15 * t),
                37 - abs(a) * 0.15 - 5 * t,
            )
            wrist = add(
                elbow,
                side * 4 * cc + cs * (10 + a * 0.47 + 3 * t),
                37 - abs(a) * 0.16 + 2 * t,
            )
            if wr is not None:
                # 提起的另一只手在身后保持余隙，孩子蹲下才搭向近膝。
                wrist = add(wrist, -14, 0)
                free = min(wrist[0], pelvis[0] - 39 + round(a * 0.32))

                wrist = max(free, shoulder[0] - 59), wrist[1]
                (rest,) = curve(
                    f, [(343, 0), (377, 100), (400, 91), (426, 32), (459, 14), (487, 0)]
                )
                wrist = mix(wrist, add(knee, -19, -22), rest / 100)
                # 让出裾边同时收短抬高的手，不能为留白拉长上臂。
                dx = wrist[0] - shoulder[0]
                wrist = (
                    wrist[0],
                    min(wrist[1], shoulder[1] + round(max(1, 79**2 - dx**2) ** 0.5)),
                )
                dx, dy = wrist[0] - shoulder[0], wrist[1] - shoulder[1]
                l = hypot(dx, dy)
                bend = min(17, max(0, 41**2 - (l / 2) ** 2) ** 0.5)
                elbow = add(mix(shoulder, wrist, 0.5), -bend * dy / l, bend * dx / l)
            tip = add(wrist, side * 4 * cc + cs * (5 + a * 0.25), 21)
        legs.append(Limb(hip, knee, ankle, foot, blade, shoulder, elbow, wrist, tip))
    if f >= 380:
        # 远腕先回，近腕稍后离开膝头。掌心接触之后跟着同一呼吸点。
        (weight,) = curve(f, [(380, 0), (399, 33), (414, 83), (428, 100)])
        (follow,) = curve(f, [(389, 0), (399, 26), (412, 74), (428, 100)])
        joint = add(
            waist,
            16,
            10
            + breath
            + curve(
                f, [(423, 0), (436, -3), (452, -1), (477, -6), (495, -3), (509, -2)]
            )[0],
        )
        far, near = legs
        far.wrist = mix(far.wrist, add(joint, 20, 4), weight / 100)
        far.elbow = mix(far.elbow, add(far.shoulder, 26, 31), weight / 100)
        far.tip = mix(far.tip, add(joint, 7, 10), weight / 100)
        near.wrist = mix(near.wrist, joint, follow / 100)
        near.elbow = mix(near.elbow, add(near.shoulder, -23, 34), follow / 100)
        near.tip = mix(near.tip, add(joint, 14, 7), follow / 100)
    return Pose(
        f,
        root,
        pelvis,
        waist,
        lower,
        upper,
        collar,
        neck,
        skull,
        chin,
        legs,
        hy,
        cy,
        fy,
        pitch,
        mood,
        lid,
        look,
        swing,
        grip,
        bow,
        hem,
    )


BRIDGE = [
    [(0, 198, 348, 63), (32, 276, 366, 64), (64, 359, 383, 65)],
    [(-16, 158, 344, 78), (16, 237, 364, 77), (48, 315, 382, 74), (80, 331, 389, 78)],
]


def bridge(f):
    from kid.timing import anchors

    root = curve(
        f,
        [
            (0, 178, 350),
            (16, 217, 359),
            (32, 256, 368),
            (48, 295, 377),
            (55, 312, 381),
            (64, 332, 386),
            (72, 342, 389),
            (80, 346, 390),
        ],
        False,
    )
    feet = [step(f, a) for a in BRIDGE]
    gx, gy = anchors(min(f, 307))[2:4]
    wrist = gx - 18, gy - 16
    grip = pick(
        f,
        [
            (0, 1),
            (53, 2),
            (61, 3),
            (74, 2),
            (84, 1),
            (245, 2),
            (264, 3),
            (286, 2),
            (292, 1),
            (295, 0),
            (299, 4),
            (302, 5),
            (304, 6),
            (306, 7),
            (308, -1),
        ],
    )
    if f >= 308:
        wrist = curve(
            f,
            [
                (308, *wrist),
                (315, 371, 299),
                (329, 383, 300),
                (349, 380, 299),
                (381, 398, 306),
                (418, 396, 301),
                (466, 395, 305),
                (492, 390, 301),
                (509, 388, 301),
            ],
        )
    # 眼先落，再收颏，F064 脚跟压地；收最后半步时胸口才让下去。
    p = pi * f / 16
    amp = max(0, min(1, (77 - f) / 16))
    bob = curve(f % 16, [(0, 0), (3, 4), (9, 0), (13, -2), (16, 0)])[0] * amp
    hip, chest, face = curve(
        f,
        [
            (0, 64, 56, 68),
            (54, 64, 56, 68),
            (63, 64, 57, 60),
            (74, 62, 49, 46),
            (86, 56, 46, 62),
            (94, 53, 53, 75),
            (107, 53, 57, 76),
            (123, 53, 56, 65),
            (153, 53, 56, 63),
            (164, 53, 57, 72),
            (177, 59, 68, 86),
            (201, 60, 68, 81),
            (235, 59, 57, 54),
            (264, 57, 48, 58),
            (287, 52, 43, 59),
            (306, 52, 47, 58),
            (344, 57, 62, 69),
            (379, 62, 72, 77),
            (452, 62, 72, 77),
            (481, 58, 62, 62),
            (509, 58, 60, 60),
        ],
    )
    drop, bow, sway = curve(
        f,
        [
            (0, 0, 2, 0),
            (56, 0, 2, 0),
            (63, 0, 4, 2),
            (68, 4, 4, 4),
            (74, 3, 12, 4),
            (80, 5, 38, 1),
            (87, 10, 78, 0),
            (98, 12, 100, 0),
            (106, 11, 95, 0),
            (123, 8, 73, 1),
            (151, 7, 63, 1),
            (163, 6, 46, 1),
            (181, 1, 11, 2),
            (202, 1, 10, 2),
            (222, 3, 23, 1),
            (246, 4, 49, -1),
            (273, 6, 59, -3),
            (294, 5, 42, -3),
            (323, 2, 22, 0),
            (347, 3, 30, 2),
            (366, 5, 54, 2),
            (382, 7, 78, 1),
            (405, 6, 62, 0),
            (423, 3, 41, 1),
            (455, 4, 43, 1),
            (483, 3, 37, 0),
            (509, 2, 28, 0),
        ],
    )
    # 握点收回时重心让给后脚，别让虎口被衣侧吃掉。
    sway += curve(
        f,
        [
            (59, 0),
            (68, -6),
            (78, -4),
            (91, 0),
            (143, -2),
            (164, -3),
            (181, -9),
            (207, -9),
            (224, -5),
            (250, -2),
            (272, -7),
            (293, -9),
            (310, -8),
            (328, 0),
        ],
    )[0]
    (pitch,) = curve(
        f,
        [
            (0, 0),
            (60, 0),
            (71, 9),
            (90, 18),
            (101, 27),
            (122, 14),
            (151, 14),
            (169, 1),
            (190, 2),
            (219, 8),
            (248, 15),
            (277, 18),
            (307, 13),
            (341, 7),
            (369, 21),
            (381, 26),
            (415, 23),
            (459, 21),
            (488, 18),
            (509, 16),
        ],
    )
    (reach,) = curve(
        f,
        [
            (0, 0),
            (58, 0),
            (65, -5),
            (72, 1),
            (81, 1),
            (90, 5),
            (107, 3),
            (143, 2),
            (185, 0),
            (265, 2),
            (302, 1),
            (315, 0),
        ],
    )
    mood = pick(
        f,
        [
            (0, "calm"),
            (57, "focus"),
            (65, "surprise"),
            (67, "attend"),
            (78, "curious"),
            (94, "warm"),
            (115, "curious"),
            (139, "focus"),
            (161, "curious"),
            (179, "calm"),
            (193, "smile"),
            (201, "warm"),
            (224, "focus"),
            (254, "curious"),
            (285, "calm"),
            (317, "warm"),
            (348, "focus"),
            (388, "curious"),
            (408, "smile"),
            (436, "warm"),
            (464, "smile"),
            (479, "laugh"),
            (487, "warm"),
        ],
    )
    # 牵到手先追着握点低视，保持侧面，直到半眨才收回脸。
    if mood == "attend":
        face, pitch = curve(f, [(66, 57, 5), (70, 62, 11), (74, 61, 14), (77, 57, 12)])
    look = pick(f, [(0, 1), (56, 2), (155, 1), (220, 2), (320, 1), (346, 2)])
    return articulate(
        f,
        root,
        feet,
        (hip + round(7 * amp * cos(p)), chest - round(8 * amp * cos(p)), face),
        bow,
        drop + round(bob),
        sway,
        round(2 * amp * sin(p)),
        pitch,
        round(sin(f / 14)),
        look,
        mood,
        blink(f, [35, 80, 134, 167, 214, 272, 327, 387, 445, 482]),
        round(2 * amp * sin(p - 0.8) + 1.3 * sin(f / 6)),
        reach,
        round(amp * 25 * cos(p - 0.6) + 7 * sin(f / 25)),
        grip,
        wrist,
        round(amp * 6 * sin(p - 0.6) + sin(f / 15)),
    )


# 横走→斜近→转背→斜远→左回头→半步让人；脚尖只在脚离地时换向。
TURN = [
    [
        (0, 82, 298, 7),
        (31, 100, 295, 73),
        (61, 179, 302, 47),
        (91, 238, 327, 20),
        (119, 248, 324, -91),
        (146, 202, 301, -145),
        (178, 179, 281, -115),
        (210, 177, 286, -15),
        (232, 188, 279, 7),
    ],
    [
        (0, 55, 301, -9),
        (17, 64, 301, 59),
        (46, 141, 302, 88),
        (76, 213, 322, 56),
        (105, 220, 332, -29),
        (132, 219, 320, -141),
        (162, 181, 299, -139),
        (193, 155, 285, -66),
        (221, 162, 287, -3),
    ],
]


def turn(f):
    root = curve(
        f,
        [
            (0, 69, 301),
            (17, 71, 301),
            (31, 85, 299),
            (46, 121, 302),
            (61, 160, 306),
            (76, 197, 316),
            (91, 226, 329),
            (105, 230, 331),
            (119, 234, 328),
            (132, 232, 321),
            (146, 218, 309),
            (162, 199, 296),
            (178, 183, 287),
            (193, 166, 285),
            (210, 166, 286),
            (221, 172, 287),
            (232, 176, 284),
        ],
    )
    feet = [step(f, a, 11 if f <= 17 or f > 193 else 16) for a in TURN]
    hy, cy, fy, pitch = curve(
        f,
        [
            (0, 0, 0, 0, 0),
            (7, 0, 0, 12, 0),
            (14, 9, 26, 68, 0),
            (23, 55, 76, 90, 0),
            (33, 82, 90, 90, 0),
            (48, 85, 85, 83, 0),
            (63, 67, 55, 44, 1),
            (76, 45, 43, 32, 1),
            (88, 31, 16, 0, 0),
            (99, 4, -6, -45, 0),
            (113, -42, -68, -88, 0),
            (123, -87, -116, -142, 0),
            (136, -130, -149, -180, 1),
            (146, -150, -167, -180, 0),
            (157, -148, -137, -129, 0),
            (168, -137, -124, -92, -4),
            (182, -115, -89, -52, -4),
            (193, -76, -47, -22, 0),
            (202, -53, -28, -21, -16),
            (215, -19, -26, -41, -15),
            (230, 0, -12, -12, -4),
            (239, 0, 0, 0, 0),
        ],
    )
    bow, drop, shift = curve(
        f,
        [
            (0, 0, 0, 0),
            (19, 3, 1, 2),
            (85, 3, 0, 0),
            (105, 0, 2, -2),
            (134, 2, 0, 1),
            (189, 3, 1, -1),
            (204, 50, 6, -4),
            (211, 51, 5, -5),
            (219, 35, 2, 5),
            (231, 5, 2, 3),
            (239, 0, 0, 1),
        ],
    )
    phase = (feet[0].x - feet[1].x) * cos(radians(hy)) * 0.12 + (
        feet[1].x - feet[0].x
    ) * sin(radians(hy)) * 0.6
    weight = (feet[0].lift - feet[1].lift) / 14
    return articulate(
        f,
        root,
        feet,
        (hy, cy, fy),
        bow,
        drop + round(2 * cos(f * 0.42)),
        shift,
        round(weight * 3),
        pitch,
        round(sin(f / 11)),
        1 if 6 <= f < 80 else 2 if 195 <= f <= 217 else 0,
        "warm" if f > 195 else "calm",
        blink(f, [20, 91, 144, 184, 228]),
        round(2 * sin(f * 0.29)),
        phase=phase,
        hem=round(4 * weight),
    )


def compass(angle):
    feet = [
        Foot(
            104 + round(s * (15 * cos(radians(angle)) + 8 * sin(radians(angle)))),
            300 - round(s * 4 * sin(radians(angle))),
            angle + s * 9,
        )
        for s in [1, -1]
    ]
    return articulate(0, (104, 301), feet, (angle,) * 3)
