"""绣履。跟升时钉住前掌，不按鞋的包围框挪重心。每行是原生像素，末行是触地行。"""

from functools import lru_cache
from math import hypot

from lin.cloth import Paper
from score import cue, grid

# 点阵左界（踝下为0），踝高，鞋底承力点相对x，跟前纹和鞋面分别收窄。
SHOES = {
    "east": (
        -7,
        12,
        14,
        """
....#OAAOO#
..#OBCDDDCBA#
..#BCCEFEFFDC#
..#ABCDFFGFFECO#
.OAABCDEEFFFGFEBA#
.#OAABDDEFFcggceFDb#
.OAAAABCcbeggbbeeeFGAA#
.#OAAaaacgbDEgbegEFGGFCA#
#OBAecgaBGGFGFFHFGGeecbBA#
#OeecAGBBCDDEEFebcaDCEEEO#
#AOBBBBBAABBBDCEEFFEDDCCA#
#ABCCCCBBBBAABBBCCCCCBBO#
#qvxyyxvuuqaaaOABBBAAOO#
##0OAA##xxyzyyyyyyyxvqa#
........#########00####
""",
    ),
    "rock": (
        -7,
        15,
        14,
        """
....#OAAOO#
..#OBCCCCBA#
.#ABCCDEFFDC#
.#ABDEEFFFECA#
#OAAAAEFGFFEDA#
#OBABBCEEFFggaC#
#OAAbbBCCcbggcDCA#
#AbegcecegGFegebEFAA#
#OccCGGBBGFDDEEGceFGFCA#
#ABBCCBAACDDEDEEGGcbbeBA#
#ABBBCCCBBAABBCEEFFEEFCCA#
#vxyyxvuaABBBBAABBCCCCBBO#
.##OAA##vuqaOOOAAAABBAAO#
........#vxxxyyyyyyxxvqa#
.........#####00000#####
""",
    ),
    "toe": (
        -7,
        19,
        14,
        """
....#OBAAO#
..#OBCCCCBA#
.#ABCEFFEFDC#
#OABCEFFFECA#
#OAAADFFFECC#
#AcgbACDEgeCO#
#OeeggaBcggeaC#
#BCDGceggecggbEA#
#ABBBCDEDEEGceFCA#
#qvxBBAACDDEEGgeFGA#
.#xyxvBAABBCEEFHbFGCA#
..####yaABBBBCDEeebBBA#
......#vvaABBBCCCEEDCBA#
.......#xyaOOAAABBCDCBA#
........##vxyqaOAAABBAO#
..........##vxxxyyyxvua#
............###########
""",
    ),
    "sweep": (
        -7,
        17,
        10,
        """
....#OAABO#
..#OABCCDCBA#
..#BCDEFEFEDA#
.#OCDEEFFFEDA#
.#ABCEFFFGGDC#
.#AADDEEgggECO#
#OAAcbceggegaCA#
#ObegggaacggebFA#
#BAaegBDEEGGceFCA#
#ABBBCDEEEGFGgeFGA#
#qvBBBAABEEGGGFgFDA#
#xyxvBBBAACCDEeccBO#
.###vyyaABBBCCDDCBA#
....##vxxvaOOABBBAO#
.......##vxyyyyyxvq#
..........#########
""",
    ),
    "face": (
        -8,
        14,
        0,
        """
....#OAAOO#
...#ABCCCCBO#
..#ABCDEFGFBA#
..#ABCDEFEDBA#
..#OAABDDCBAO#
.#OABCDccECBAO#
.#AACDegeeDCAA#
.#Aecgeggccecb#
#OcgFFDgeEGGceO#
#AbDGGcggcGGFBA#
#ABDEFFFGGFFDBA#
#OABDEEEEEDDBAO#
#BOABBBBBBBBAOB#
#qvaOOOOOOOOavq#
.#vxyyyyyyyyxv#
..############
""",
    ),
    "outside": (
        -13,
        14,
        0,
        """
..........#OAAO#
........#OBCCDCBA#
.......#ABDEFFDCBA#
.......#BCEFFFGFCA#
......#OBCDEEGGFDO#
.....#AAaegcFEFDBA#
....#OCDggegFCBbba#
...#AcccegeggcegcaO#
..#AeeggFEegGGEcbAO#
.#AEFGeegcDEEFFDCBO#
#OCDDDEEEGDECCCBBA#
#OBABCDFEEECCCBBBA#
.#aAAAAAABBAAAOOq#
..#vxxyyyyyyxvvq#
....###########
""",
    ),
    "left": (
        -13,
        12,
        0,
        """
..........#OAAO#
........#OBCCDCBA#
.......#ABDEFFDCBA#
.......#BCEFFFGFCA#
......#OBCDEEGGFDO#
.....#AAaegcFEFDBA#
....#OCDggegFCBbba#
...#AcccegeggcegcaO#
..#AeeggFEegGGEcbAO#
.#AEFGeegcDEEFFDCBO#
#OCDDDEEEGDECCCBBAO#
#OBABCDFEEECCCBBBBA#
#OAAAAAABBBBBBAAAO#
#qvxxyyyyyyyxvvqaq#
.#################
""",
    ),
}

# 四个地面印。近脚先踏向画左；远脚留在原地到体重过脚，才提跟追到裙右。
FIRST = [
    (0, "east"),
    (19, "rock"),
    (21, "toe"),
    (24, "sweep"),
    (27, "face"),
    (30, "outside"),
    (34, "left"),
]
SECOND = [
    (0, "east"),
    (43, "rock"),
    (45, "toe"),
    (49, "sweep"),
    (52, "in"),
    (56, "right"),
]


def foot(t, near):
    if near:
        x, y = grid(
            t,
            [
                (21, 234, 254),
                (23, 234, 252),
                (26, 228, 246),
                (29, 218, 247),
                (32, 214, 254),
            ],
        )
        name = cue(t, FIRST)
    else:
        x, y = grid(
            t,
            [
                (46, 262, 254),
                (49, 258, 248),
                (51, 253, 246),
                (53, 247, 248),
                (55, 244, 252),
            ],
        )
        name = cue(t, SECOND)
    grounded = (t <= 21 or t >= 32) if near else (t <= 46 or t >= 55)
    if not grounded:
        y = min(y, 253)
        if not near and t > 51:
            y = min(y, 251)
    facing = name in ("in", "right")
    key = {"in": "outside", "right": "left"}.get(name, name)
    _, height, px, _ = SHOES[key]
    return (key, facing, x, y, y - height, (x + px, y) if grounded else None)


@lru_cache(None)
def boot(key, facing, near):
    left, _, _, pixels = SHOES[key]
    if not near:
        pixels = pixels.translate(str.maketrans("HGFEDCyx", "GFEDCBxv"))
    if facing:
        lines = [
            s.ljust(27)[::-1].replace(" ", ".") for s in pixels.strip().splitlines()
        ]
        left = -left - 26
    else:
        lines = pixels.strip().splitlines()
    p = Paper(48, 20)
    p.patch(left, 20 - len(lines), "/".join(lines))
    return p.im


def leg(canvas, t, near, root, drop, hip):
    key, facing, ax, sy, ay, contact = foot(t, near)
    # 膝在裙下，不让露在外面的裤管随鞋整根平移。踝高和屈膝时侧向的开合分别取样。
    (spread,) = grid(t, [(0, 3), (19, 5), (32, 8), (45, 10), (54, 10)])
    hx, hy = root + hip + (-spread if near else spread), 138 + drop
    (flex,) = grid(
        t,
        [
            (0, 7),
            (17, 11),
            (23, 16),
            (27, 14),
            (33, 3),
            (39, -3),
            (48, -5),
            (56, -8),
            (67, -3),
            (95, -5),
            (107, -3),
            (130, -5),
            (145, -3),
        ]
        if near
        else [
            (0, 8),
            (18, 13),
            (28, 7),
            (37, 9),
            (44, 12),
            (50, 18),
            (55, 9),
            (63, 3),
            (96, 5),
            (108, 3),
            (130, 5),
            (145, 3),
        ],
    )
    kx = max(root - 21, min(root + 21, round((ax + hx) / 2) + flex))
    ky = round((hy + ay) / 2)
    # 仅小腿下段会从衬裙下露出。裤脚皱折朝向随出脚方向变化。
    b = Paper(100, 110)
    dx = kx - ax
    b.weave(f"""#0123210#
0 {dx - 11} {dx - 10} {dx - 7} {dx - 4} {dx} {dx + 1} {dx + 4} {dx + 6} {dx + 9} {dx + 10}
{ay - ky - 15} {round(dx * 0.3) - 9} {round(dx * 0.3) - 8} {round(dx * 0.3) - 5} {round(dx * 0.3) - 4} {round(dx * 0.3)} {round(dx * 0.3) + 1} {round(dx * 0.3) + 3} {round(dx * 0.3) + 4} {round(dx * 0.3) + 7} {round(dx * 0.3) + 8}
{ay - ky + 3} -7 -6 -4 -2 0 1 3 4 5 6""")
    b.stitch("1", -5, ay - ky - 8, 0, ay - ky - 5, 4, ay - ky - 7)
    b.stitch("3", -3, ay - ky - 8, 0, ay - ky - 6)
    b.stitch("0", -6, ay - ky - 4, -1, ay - ky - 2, 4, ay - ky - 4)
    canvas.alpha_composite(b.im, (ax - 50, ky))
    canvas.alpha_composite(boot(key, facing, near), (ax - 24, sy - 19))
    return {
        "boot": key if not facing else "r_" + key,
        "hipX": hx,
        "hipY": hy,
        "kneeX": kx,
        "kneeY": ky,
        "ankleX": ax,
        "ankleY": ay,
        "soleY": sy,
        "footX": contact[0] if contact else "",
        "footY": contact[1] if contact else "",
        "plant": int(contact is not None),
        "thigh": round(hypot(hx - kx, hy - ky), 2),
        "shin": round(hypot(kx - ax, ky - ay), 2),
    }
