"""先看体积和承重。18 组按每组 32 张排，双脚接点来自鞋底，非人物包围框。"""

import sys
from functools import lru_cache
from math import hypot
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .rig import Foot, Rig, bridge, cycle, offset, point, track

NAMES = [
    "自然站",
    "放松站",
    "单脚承重",
    "呼吸",
    "正常行走",
    "缓行",
    "起步",
    "减速",
    "停步",
    "低头看孩子",
    "转头",
    "身体转向",
    "回身",
    "抬手",
    "招手",
    "牵手",
    "被拉",
    "俯身",
]
NOTES = [
    "双脚接实，视线先行",
    "左胯送出，腕落下",
    "先移重心，再屈膝",
    "胸廓展开，肩峰微起",
    "跟落、下沉、过脚、趾推",
    "拉长单撑，减小摆臂",
    "身体前倾，再送脚",
    "步幅缩短，手臂跟上",
    "余重前送，再回稳",
    "下视、颏收、肩跟",
    "目光先找，颈随后转",
    "锁骨、胸、髋依次转",
    "脚先让，胸口再打开",
    "先出肘，再让掌心见光",
    "腕承掌，指组收放",
    "手相扣，步不同拍",
    "腕先高，肩随力，盆后跟",
    "胯向后让，脊柱折入",
]


def sample(i, t):
    if i in (4, 5):
        return cycle(t, i == 5)
    if i in (7, 8, 9, 10, 15, 16):
        return bridge({7: 36, 8: 57, 9: 61, 10: 96, 15: 4, 16: 54}[i] + t)
    if i == 6 and t >= 16:
        return cycle(t - 16)
    r = Rig(Foot(14, 235), Foot(-14, 239), yaw=2, look=3, free=(-32, 144))
    if i < 4:
        r.lean, r.hip, r.roll, r.shoulder, r.breath, r.look = track(
            t,
            [
                [
                    (0, 0, 0, 0, 0, 0, 2),
                    (12, 1, 1, 0, 1, 1, 3),
                    (22, 1, 2, 1, 0, 1, 5),
                    (31, 0, 0, 0, 0, 0, 4),
                ],
                [
                    (0, 0, 0, 0, 0, 0, 4),
                    (9, 1, -3, 1, -1, 1, 3),
                    (18, 3, -8, 4, -3, 0, 1),
                    (25, 2, -9, 3, -2, 0, 0),
                    (31, 2, -8, 3, -2, 0, 1),
                ],
                [
                    (0, 2, -6, 2, -1, 0, 2),
                    (8, 0, -12, 3, -2, 1, 1),
                    (14, -3, -16, 4, -3, 1, 0),
                    (23, -2, -16, 4, -2, 0, 1),
                    (31, -2, -14, 3, -1, 0, 1),
                ],
                [
                    (0, 0, 0, 0, 0, 0, 3),
                    (7, 1, 1, 0, 0, 2, 3),
                    (12, 1, 1, 0, 1, 3, 4),
                    (19, 1, 0, 0, 1, 2, 3),
                    (28, 0, 0, 0, 0, 0, 3),
                ],
            ][i],
        )
        if i == 2:
            r.hip += track(t, [(0, 0), (9, 1), (14, 4), (28, 4), (31, 2)])[0]
            r.far.x, r.far.lift, r.far.pitch = track(
                t,
                [
                    (0, 14, 0, 0),
                    (9, 14, 0, -3),
                    (16, 20, 11, -4),
                    (22, 21, 12, -2),
                    (28, 16, 5, -1),
                    (31, 14, 0, 1),
                ],
            )
        r.free = offset(r.free, r.hip, 1 - r.breath)
        r.hold = offset(r.hold, r.hip, 2 - r.breath)
    elif i == 6:
        r.near.x = -25
        r.far.x, r.far.lift, r.far.pitch, r.hip, r.drop, r.lean, r.yaw, r.free, r.hold = (
            *track(
                t,
                [
                    (0, 4, 0, 0, -9, 1, 0, 3),
                    (4, 4, 0, 0, -15, 4, 2, 4),
                    (7, 4, 2, -4, -16, 6, 5, 5),
                    (11, 11, 8, 0, -10, 1, 7, 7),
                    (16, 24, 0, 5, -1, 3, 5, 8),
                ],
            ),
            track(t, [(0, -40, 143), (6, -42, 144), (14, 8, 140), (16, 13, 139)]),
            track(t, [(0, 21, 144), (7, 15, 147), (14, -12, 142), (16, -16, 141)]),
        )
        r.near.pitch = min(0, 14 - t)
        r.look = 7 + (t >= 12)
        r.roll, r.chest, r.twist, r.shoulder, r.neck = track(
            t, [(0, 0, 0, 0, 0, 0), (8, 1, 0, 0, 0, 1), (14, 2, 3, 3, 3, 2)]
        )
    elif i in (11, 12):
        if i == 11:
            r.look, r.yaw, r.twist, r.hip, r.shoulder, r.lean = track(
                t,
                [
                    (0, 2, 0, 0, 0, 0, 0),
                    (6, 7, 1, 0, -3, 0, 0),
                    (12, 9, 3, 2, -5, 2, 1),
                    (19, 9, 6, 3, -1, 3, 3),
                    (27, 9, 8, 1, 3, 0, 3),
                    (31, 9, 8, 0, 2, 0, 2),
                ],
            )
            r.far.lift, r.far.pitch = track(
                t, [(0, 0, 0), (10, 0, -2), (15, 5, -2), (21, 0, 2), (24, 0, 0)]
            )
            r.free = track(t, [(0, -32, 143), (14, -30, 148), (23, -3, 144), (31, 2, 143)])
        else:
            r.look, r.yaw, r.twist, r.hip, r.shoulder, r.lean = track(
                t,
                [
                    (0, 9, 8, 0, 2, 0, 2),
                    (5, 6, 8, 0, 5, -1, 3),
                    (12, 0, 6, 2, 7, -3, 0),
                    (19, -5, 2, -1, 2, 0, -3),
                    (26, -8, -4, 1, -4, 2, -2),
                    (31, -9, -6, 0, -3, 1, -1),
                ],
            )
            r.near.lift, r.near.pitch = track(
                t, [(0, 0, 0), (5, 0, -1), (11, 7, 0), (18, 0, 1), (20, 0, 0)]
            )
            r.near.direction = track(t, [(0, 10), (6, 10), (8, 7), (11, 0), (14, -7), (16, -10)])[0] / 10
            r.free = track(t, [(0, 2, 143), (9, 1, 144), (18, -37, 139), (26, -26, 143), (31, -19, 141)])
    elif i in (13, 14):
        q = t if i == 13 else t + 32
        ex, ey, wx, wy, r.wave, r.shoulder, r.hip = track(
            q,
            [
                (0, -29, 110, -31, 144, 0, 0, 0),
                (6, -36, 106, -33, 141, 0, 1, 1),
                (13, -45, 99, -54, 126, 2, 2, 3),
                (19, -52, 92, -71, 91, 4, 3, 4),
                (26, -51, 88, -67, 61, 7, 4, 4),
                (32, -48, 90, -56, 55, 9, 3, 3),
                (39, -46, 92, -41, 59, 7, 2, 1),
                (48, -48, 91, -59, 57, 9, 3, 2),
                (55, -47, 92, -45, 60, 6, 2, 2),
                (63, -48, 92, -53, 60, 9, 2, 1),
            ],
        )
        r.elbow = (ex, ey)
        r.free = (wx, wy)
        r.look = -3
        r.yaw = 0
    else:
        r.hip, r.lean, r.nod, r.drop, r.neck = track(
            t,
            [
                (0, 0, 1, 0, 0, 1),
                (6, -1, 4, 3, 1, 3),
                (14, -8, 16, 6, 6, 8),
                (20, -13, 24, 8, 11, 11),
                (25, -14, 24, 8, 12, 11),
                (31, -10, 18, 6, 8, 9),
            ],
        )
        r.free = (-22 + r.lean, 143 + r.drop)
        r.hold = (37 + r.lean, 137 + r.drop)
        r.yaw = 6
        r.look = 6
    return r


@lru_cache(None)
def font(n):
    return ImageFont.truetype("msyhbd.ttc", n)


BG = "#192435"
LIGHT = "#ffedd2"
MINT = "#82e4c2"
PINK = "#ee8490"
FAR = "#9e536f"
GOLD = "#ffcc69"


def sole(x, y, direction, pitch):
    l = x - 6 - round(8 * max(0, -direction))
    r = x + 6 + round(8 * max(0, direction))
    assert r - l >= 12
    return (
        ((l, y + min(0, pitch)), (r, y - max(0, pitch)), 1)
        if direction >= 0
        else ((r, y + min(0, pitch)), (l, y - max(0, pitch)), -1)
    )


def plate(i, t):
    r = sample(i, t)
    (pel, wa, rib, neck, head), bones = r.joints()
    cx, cy = r.centre()
    im = Image.new("RGB", (960, 540), BG)
    d = ImageDraw.Draw(im)

    # 左边跟拍。跨步时竖尺向左移动；固定地线与短横标区分跟/掌/趾。
    def xy(p):
        return (290 + 2 * p[0], 22 + 2 * p[1])

    def line(ps, c, w=1):
        d.line([xy(q) for q in ps], fill=c, width=w, joint="curve")

    def poly(ps, c):
        d.polygon([xy(q) for q in ps], c)

    def orb(q, w, h, c):
        x, y = xy(q)
        d.ellipse((x - 2 * w, y - 2 * h, x + 2 * w, y + 2 * h), c)

    def solid(p, q, widths, c):
        dx, dy = q[0] - p[0], q[1] - p[1]
        le = max(1, hypot(dx, dy))
        xs = []
        ys = []
        for j, (a, b) in enumerate(widths):
            z = point(p, q, j / (len(widths) - 1))
            xs.append(offset(z, -a * dy / le, a * dx / le))
            ys.append(offset(z, b * dy / le, -b * dx / le))
        poly(xs + ys[::-1], c)

    for x in range(-140 - r.x % 25, 145, 25):
        line([(x, 10), (x, 245)], "#213044")
    for y in range(15, 240, 25):
        line([(-131, y), (133, y)], "#213044")
    for y in [235, 239]:
        line([(-131, y), (133, y)], "#597086", 2)
    for k, (leg, (sh, el, wr, h, knee, ank)) in enumerate(zip([r.far, r.near], bones)):
        color = PINK if k else FAR
        calf = "#ffae9f" if k else "#bb7283"
        sock = "#ffd3a7" if k else "#dc9390"
        orb(h, 11, 11, color)
        solid(h, knee, [(10, 9), (13, 11), (11, 11), (8, 9), (6, 7)], color)
        orb(knee, 7, 7, color)
        solid(knee, ank, [(5, 6), (8, 6), (7, 5), (5, 4), (4, 4)], calf)
        orb(ank, 4, 4, sock)
        orb(knee, 4, 4, sock)
        x, y, sg = leg.x, leg.y - leg.lift, leg.direction
        heel, tip, sg = sole(x, y, sg, leg.pitch)
        poly(
            [
                heel,
                offset(heel, 0, -6),
                offset(ank, -3 * sg, -3),
                offset(ank, 4 * sg, -1),
                offset(tip, -1 * sg, -4),
                offset(tip, 2 * sg, -1),
                tip,
            ],
            sock,
        )
        line([heel, offset(heel, sg * 4, 0)], "#9e536f", 3)
        line([tip, offset(tip, -sg * 4, 0)], LIGHT, 3)
        if leg.lift == 0:
            a = leg.contact
            w = 4 if leg.pitch else 10
            line([(a - w, leg.y + 1), (a + w, leg.y + 1)], GOLD, 5)

    def arm(idx):
        s, e, w, *_ = bones[idx]
        upper, lower = ("#35b8a9", "#76e1bf") if idx else ("#22727e", "#409497")
        solid(s, e, [(7, 7), (8, 8), (7, 7), (5, 5)], upper)
        orb(s, 8, 8, upper)
        orb(e, 5, 5, lower)
        solid(e, w, [(5, 5), (6, 6), (5, 4), (3, 3)], lower)
        orb(w, 3, 3, GOLD)
        dx, dy = w[0] - e[0], w[1] - e[1]
        mag = max(1, hypot(dx, dy))
        dx /= mag
        dy /= mag
        if idx == 0 and r.grip:
            dx, dy = 0.78, 0.63

        def hand(a, b):
            return offset(w, dx * a + dy * b, dy * a - dx * b)

        palm = "#ffcf7b" if idx else "#e0a365"
        poly([hand(0, -3), hand(8, -5), hand(10, 4), hand(1, 3)], palm)
        line([hand(3, -3), hand(8, -7)], palm, 4)
        for j in range(4):
            u = 2 * j - 3
            v = u * (1 + r.wave / 20)
            line([hand(8, u), hand(13, v), hand(15 + (j in (1, 2)) * 2, v + 0.5)], palm, 3)
        if idx == 0 and r.grip:
            p = offset(w, 18, 16)
            line([offset(p, 26, 10), p, offset(p, -7, -7)], "#d87462", 12)
            orb(hand(11, 0), 6, 4, palm)
            line([hand(7, 4), hand(12, -5)], "#ffebac", 4)

    arm(0)
    orb(pel, 21, 14, "#ce6b94")
    solid(wa, pel, [(14, 14), (19, 20), (21, 21)], "#ce6b94")
    line([bones[0][3], pel, bones[1][3]], "#ffd2ad", 4)
    solid(rib, wa, [(19, 20), (17, 18), (13, 14)], "#658ed0")
    orb(rib, 20 + abs(r.yaw) // 4, 20 + r.breath, "#879fed")
    solid(neck, rib, [(12, 12), (21, 20), (20, 20)], "#879fed")
    solid(neck, head, [(8, 8), (7, 7), (8, 8)], "#d48a66")
    line([pel, wa, rib, neck], "#364878", 5)
    line([bones[0][0], offset(neck, 0, 5), bones[1][0]], LIGHT, 4)
    arm(1)
    a = r.look
    orb(head, 18, 21, "#ffc982")
    orb(offset(head, -round(a * 0.9), -22), 9, 8, "#d99a5c")
    orb(offset(head, round(1.5 * a), 9), 7, 10, "#ffc982")
    line(
        [offset(head, a, -16), offset(head, round(1.75 * a), 5 + r.nod), offset(head, round(1.45 * a), 16)],
        "#b06250",
        3,
    )
    line([offset(head, -14, r.nod), offset(head, 14, r.nod)], "#b06250", 3)
    orb(offset(head, round(1.8 * a), r.nod + 3), 3, 2, LIGHT)
    for z in range(cy, 240, 6):
        line([(cx, z), (cx, z + 3)], LIGHT, 2)
    orb((cx, cy), 5, 5, BG)
    orb((cx, cy), 3, 3, GOLD)
    poly([(cx, 239), (cx - 4, 245), (cx + 4, 245)], GOLD)

    def label(x, y, msg, size, c=LIGHT):
        d.text((x, y), msg, fill=c, font=font(size), anchor="lm")

    d.line((570, 44, 570, 497), "#41536a", 2)
    label(610, 67, "林晚娘    /    体积与承重", 22, MINT)
    label(610, 139, f"{i + 1:02}   {NAMES[i]}", 39)
    label(610, 197, NOTES[i], 21)
    label(610, 271, "近侧臂   /   远侧臂", 18, MINT)
    label(610, 309, "近侧腿   /   远侧腿", 18, PINK)
    for j, c in enumerate([MINT, "#409497", PINK, FAR]):
        d.rectangle((828 + 43 * (j % 2), 262 + 38 * (j // 2), 862 + 43 * (j % 2), 282 + 38 * (j // 2)), c)

    def state(l):
        return "摆动" if l.lift else "趾撑" if l.pitch < 0 else "跟落" if l.pitch > 0 else "全掌"

    label(610, 365, f"近脚 {state(r.near)}    ·    远脚 {state(r.far)}", 20)
    label(610, 408, "金点 估算重心    横线 支点", 19, GOLD)
    label(610, 472, f"F{i * 32 + t:03}     /     {t + 1:02} : 32", 19)
    d.rectangle((610, 498, 896, 501), "#405067")
    d.rectangle((610, 498, 610 + (t + 1) * 9, 501), MINT)
    return im


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True, exist_ok=True)
    for f in range(576):
        plate(*divmod(f, 32)).save(dest / f"{f:03}.png", compress_level=2)
