"""四方换步 / 8 秒。鞋尖在离地中换，眼头领先，胸口与腰下依次跟。"""

from dataclasses import dataclass
from math import cos, radians, sin
from pathlib import Path
from sys import argv

from PIL import Image
from v26.he.ink import paper, stamp
from v27.kid.body import leg
from v27.kid.gait import SHOES, foot

from . import portrait
from .acting import Pose, track
from .paint import REST, coat, frame, sleeve

# 脚轴世界点和趾向；同一落点至下次蹬出不变。画左腿先朝右迈步。
L = [
    (0, 96, 284, -8),
    (20, 121, 285, 60),
    (40, 167, 285, 89),
    (60, 211, 295, 49),
    (80, 227, 310, 12),
    (100, 225, 309, -48),
    (120, 186, 293, -133),
    (140, 184, 274, -172),
    (160, 195, 260, 143),
    (180, 228, 258, 72),
    (200, 241, 262, 21),
    (222, 255, 265, -6),
]
R = [
    (0, 119, 283, 9),
    (30, 144, 279, 85),
    (50, 189, 281, 69),
    (70, 241, 294, 34),
    (90, 255, 306, -14),
    (110, 202, 304, -94),
    (130, 163, 280, -147),
    (150, 161, 264, -170),
    (170, 212, 251, 123),
    (190, 259, 254, 68),
    (212, 269, 260, 28),
    (232, 281, 264, 11),
]
ORIENT = [
    (0, 0, 0, 0),
    (7, 15, 0, 0),
    (14, 77, 30, 10),
    (22, 90, 83, 66),
    (30, 90, 90, 90),
    (43, 75, 90, 90),
    (55, 45, 61, 70),
    (63, 32, 45, 52),
    (72, 0, 24, 38),
    (80, -14, 0, 12),
    (88, -52, -29, -4),
    (103, -90, -70, -49),
    (114, -136, -102, -80),
    (126, -169, -143, -134),
    (137, -180, -176, -157),
    (144, -180, -180, -180),
    (152, -136, -173, -181),
    (157, -155, -186, -185),
    (163, -221, -209, -196),
    (171, -267, -236, -212),
    (180, -311, -265, -247),
    (192, -334, -309, -278),
    (200, -338, -320, -307),
    (212, -355, -338, -325),
    (222, -379, -362, -352),
    (233, -363, -361, -360),
    (239, -360, -360, -360),
]


def state(f, plan):
    steps = [(-1, 0, *plan[0][1:3], 0)]
    a = plan[0][3]
    for end, x, y, b in plan[1:]:
        start = end - 9
        steps.append((start, end, x, y, 9 if f < 195 else 6))
        if f <= end:
            b = a + ((b - a + 180) % 360 - 180)
            a = track(f, [(start, a), (end - 1, b)])[0]
            break
        a = b
    return (*foot(f, steps), a)


def root(f):
    return track(
        f,
        [
            (0, 107, 285),
            (10, 108, 285),
            (20, 113, 285),
            (30, 133, 285),
            (40, 156, 285),
            (50, 178, 286),
            (60, 201, 292),
            (70, 223, 300),
            (80, 234, 309),
            (88, 241, 311),
            (93, 244, 311),
            (100, 235, 309),
            (110, 211, 304),
            (120, 194, 298),
            (130, 178, 288),
            (140, 171, 277),
            (150, 170, 268),
            (160, 180, 263),
            (170, 200, 258),
            (180, 218, 258),
            (190, 239, 259),
            (200, 254, 263),
            (212, 256, 264),
            (222, 261, 266),
            (232, 268, 266),
            (239, 269, 266),
        ],
    )


def angle(a):
    return (a + 180) % 360 - 180


def face_index(a):
    a = angle(a)
    return track(
        abs(a), [(0, 0), (45, 4), (70, 6), (90, 7), (116, 8), (135, 9), (180, 10)]
    )[0] * (-1 if a < 0 else 1)


@dataclass
class Turn(Pose):
    waist: int = 0
    chest_deg: int = 0
    cover: int = 0

    def shoulder(self, side):
        t = radians(self.chest_deg)
        return self.chest + round(
            15 * side * cos(t)
        ), 141 + self.drop + self.slope * side - round(3 * side * sin(t))

    def joint(self, side):
        x, y, h, _, a = self.far if side > 0 else self.near
        x -= self.x
        y += 240 - self.y
        hx = self.hip + round(side * 8 * cos(radians(self.waist)))
        hy = 178 + self.drop - side * self.slope // 2
        k = round(0.48 * x + 0.52 * hx + (3 + h * 0.75) * sin(radians(a)))
        return (hx, hy), (k, round((hy + y - 10) * 0.5)), (x, y)


def arrange(f, static=None):
    if static is None:
        x, y = root(f)
        head, chest, waist = track(f, ORIENT)
        l, r = state(f, L), state(f, R)
        bow = track(f, [(0, 0), (191, 0), (200, 4), (210, 6), (219, 2), (229, 0)])[0]
        slope = round((l[2] - r[2]) * 0.28)
        drop = (
            track(f % 10, [(0, 1), (2, 3), (6, -2), (9, 0)])[0]
            if 11 <= f <= 233
            else round(sin(f * 0.3))
        )
        hip = round((l[2] - r[2]) * 0.32)
        swing = round(16 * cos((f - 2) * 0.314)) if 14 <= f <= 228 else 1
        blink = next(
            (
                (1, 2, 3, 3, 2, 1)[f - start]
                for start in (12, 71, 110, 156, 190, 221)
                if start <= f < start + 6
            ),
            0,
        )
        mood = "see" if 146 <= f <= 187 else "smile" if f > 199 else "rest"
        look = track(
            f,
            [
                (0, 0),
                (5, 2),
                (36, 2),
                (49, 0),
                (67, -2),
                (122, -1),
                (133, 0),
                (147, -2),
                (155, 2),
                (186, 1),
                (192, 0),
                (213, -1),
                (234, 0),
            ],
        )[0]
    else:
        x, y = 120, 240
        head = chest = waist = static
        t = radians(static)
        l, r = [
            (
                120
                + round(q * (12 * cos(t) + (8 if abs(cos(t)) < 0.1 else 2) * sin(t))),
                236 - round(q * 3 * sin(t)),
                0,
                "flat",
                static + q * 6,
            )
            for q in (-1, 1)
        ]
        hip = drop = slope = bow = blink = swing = look = 0
        mood = "smile"
    t = radians(chest)
    v = radians(head)
    c = round(4 * sin(t) - hip * 0.45 + bow // 2)
    drop += bow
    p = Turn(
        f,
        x,
        y,
        l,
        r,
        hip,
        drop,
        c,
        slope,
        face_index(chest),
        None,
        None,
        None,
        None,
        face_index(head),
        look,
        -bow,
        c + round(4 * sin(v)),
        drop + bow // 2,
        mood,
        round(2 * sin(f * 0.42)),
        blink,
        0,
        direction=1,
        waist=waist,
        chest_deg=chest,
        cover=track(
            abs(angle(head)),
            [(103, 0), (107, 1), (111, 2), (115, 3), (119, 4), (123, 5)],
        )[0],
    )
    for side in (-1, 1):
        sx, sy = p.shoulder(side)
        n = side * swing
        elbow = (
            sx + round(side * 8 * cos(t) + (n * 0.44 - 4) * sin(t)),
            sy + 19 - round(n * 0.12 * cos(t)),
        )
        wrist = (
            sx + round(side * 15 * cos(t) + (n + 2) * sin(t)),
            sy + 36 - round(n * 0.29 * cos(t)) - abs(n) // 7,
        )
        if side < 0:
            p.left = wrist
            p.pull = elbow
        else:
            p.wrist = wrist
            p.elbow = elbow
    return p


TOE = "....ammmma/...mrrccram/..mrcctttraa/.mrcgyftygcrm/.arcgyyyygcaa/OrrctvvvvvtcraO/OmarrcccccraamO/OoeeddKKKddeeoO/.OOeeeeeeeeOO/...OOOOOOOOO"
HEEL = "...OOOOOOOO/...OammmmaO/..OarrcrrraO/..OarcgcrraO/.OarrcyccrraO/.OaaargcrraaO/.OmmaaaaammOO/.OoeeeedeeeoO/..OOOooooOOO/....OOOOOO"
DIAG = "...Oaarram/..OarrrccraO/.Oarccgyyctra/.Oarctgyftytca/.OaqgyycvtyvvcaO/.OrrcttvvvvttcraO/.OamarrccccccraaO/..OoeedddKKKdeeoO/...OOOlleeeeooO/.....OOOOOOO"
BEHIND = "...OOOOOOOO/...Ommammm/..OarrrrramO/..OarcgcrrraO/.Oarccycccrrrm/.OarrrgcrcccrraO/.OomaaarrrccraaO/.OeeoeeeeeedddeO/..OOOooooeeooO/....OOOOOOO"

LEFT = "........mmmaammm/......Omarrcccram/......mrcctycccam/....mrrttyfgtcrrm/...mrtvvyygytqrraO/..mctvvvvvttgyyraO/.mrccttvvvvvttccra/Oaarccccccccccrama/OoeKKKKKddddddeeeO/.OOooeeeeeeellOOO/...OOOOOOO"


def shoes(a, shape):
    a = angle(a)
    n = abs(a)
    name = (
        TOE
        if n < 24
        else DIAG
        if n < 64
        else SHOES[shape]
        if n < 110
        else BEHIND
        if n < 155
        else HEEL
    )
    if -110 < a <= -64 and shape == "flat":
        name = LEFT
    elif a < 0:
        rows = name.strip().replace("/", "\n").split()
        width = max(17, max(map(len, rows)))
        name = "/".join(r.ljust(width, ".")[::-1] for r in rows)
    return name.replace("/", "\n")


def turn(p):
    im = paper()
    order = (1, -1) if sin(radians(p.chest_deg)) >= 0 else (-1, 1)
    for side in order:
        *_, shape, a = p.far if side > 0 else p.near
        im.alpha_composite(leg(*p.joint(side), shoes(a, shape), side == order[0]))
    for i, side in enumerate(order):
        if i:
            coat(im, p)
        elbow, wrist = (p.elbow, p.wrist) if side > 0 else (p.pull, p.left)
        x, y = wrist
        stamp(
            im,
            x - 3,
            y - 1,
            REST
            if side > 0
            else "YXZZYY/YYUVVUX/XYUVVVUY/YZUVVVVY/YYZUUUVY/YZYUUZY/.YZUZY/..YZYX/...YX",
        )
        coat_arm = sleeve(p.shoulder(side), elbow, wrist, bool(i))
        if i and side > 0:
            sx, sy = p.shoulder(side)
            stamp(
                coat_arm,
                sx - 4,
                sy + 1,
                "ttttgytt/tttgyfgtt/tgyffygyt/ttyfyfygtt/ttggyyttt/tggtttgtt/tgttggyt/tgttttytt/tgttttttt",
            )
        im.alpha_composite(coat_arm)
    im.alpha_composite(
        portrait.draw(p.yaw, p.mood, p.blink, p.gaze, p.up, p.bead, p.cover),
        (p.hx, p.hy),
    )
    return im


def sheet():
    im = Image.new("RGBA", (960, 512))
    for i, a in enumerate((0, 45, 90, 135, 180, -135, -90, -45)):
        im.paste(turn(arrange(0, a)), (240 * (i % 4), 256 * (i // 4)))
    return im


if __name__ == "__main__":
    folder = Path(argv[1]) / "kidTurn"
    folder.mkdir(exist_ok=True)
    sheet().save(Path(__file__).with_name("turns.png"))
    for f in range(240):
        p = arrange(f)
        frame(p, turn(p), (480, 360)).save(folder / f"{f:03}.png", compress_level=2)
