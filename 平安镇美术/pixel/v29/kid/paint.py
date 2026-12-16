"""原粒着装。衣襟、肩头、肘弯、裤腰和压毛的指腹分别落稿。"""

from functools import lru_cache
from math import hypot

from PIL import Image, ImageChops
from v26.he.ink import INK, bands, paper, shade, stamp
from v26.he.sleeves import BEND, CURL, EXTEND, FIST, HALF, POINT, STRAIGHT
from v27.kid.body import PLUM, jacket, leg
from v27.kid.gait import SHOES
from v28.palm import grip
from v29.palm import hand

from . import portrait
from .timing import RELEASE, track

REST = ".XYZYY/XUVVUY/YVVVVUX/YVVVVUY/YUVUUZX/XUUZUZY/.YZUZUY/.YZYZY/..YXX"
FINGERS = [
    (REST, -4, -1),
    (FIST, -3, -3),
    (CURL, -2, -5),
    (BEND, -2, -6),
    (HALF, -1, -7),
    (EXTEND, -1, -7),
    (STRAIGHT, -1, -7),
    (POINT, -1, -7),
]
CUFF = (
    "oleeddKNKKNKKdeo",
    "odKNKKNKNNKNKKdo",
    "loedKKKNNKKNKdeo",
    "loeeeddKddeeddol",
    "qgyyyffyffyyyygq",
    "TGJJGGGyyGGGJJGT",
    "TGJGHJJffJJHJGGT",
    "TGJJGGGyyGGGJJGT",
    "qggyyyyffyyyyggq",
)
SHADOW = str.maketrans("hvtcrKNdeHJfy", "vtcraedeoJGyg")


@lru_cache(24)
def garment(turn):
    if abs(turn) < 6:
        return jacket("B", turn - 1)
    im = paper()
    bands(
        im,
        """XYUZYX
122 -5 -4 -2 2 4 5 6
142 -9 -8 -4 4 7 8 9;
Omarctvtcrm
133 -14 -13 -13 -12 -9 -6 4 8 11 12 13 14
138 -21 -20 -19 -15 -11 -6 9 14 17 19 20 21
148 -22 -21 -19 -16 -11 -6 8 13 16 19 21 22
157 -20 -19 -17 -13 -8 -4 1 8 14 18 19 20
160 -19 -18 -16 -11 -7 0 7 10 13 16 18 19
165 -21 -20 -19 -16 -12 -5 6 12 16 18 20 21
177 -24 -23 -21 -18 -14 -8 9 14 18 21 23 24
189 -26 -25 -23 -17 -14 -9 9 15 19 22 25 26""",
    )
    width = 21 if abs(turn) <= 7 else 25
    if width == 21:
        im.paste((0, 0, 0, 0), (90, 164, 99, 190))
        im.paste((0, 0, 0, 0), (142, 164, 150, 190))
    for i in range(-width, width + 1):
        stamp(im, i, 179 - abs(i) // 7, "/".join("qgyqTJGTeKNNdeolO"))
    for x in range(-width + 3, width - 3, 8):
        stamp(im, x, 182 - abs(x) // 7, "...yy/..JHJ/.GJyJG/..JHJ/..TGT/...e/..KNN")
    sign = 1 if turn > 0 else -1
    if abs(turn) <= 7:
        x = 16 * sign
        for y in range(140, 178):
            stamp(im, x - 2 + sign * (abs(y - 159) // 6), y, "qrgy")
            if y % 10 == 5:
                stamp(im, x - 3, y, "gfyfyg/.qggyq")
        stamp(im, -8 if turn > 0 else 6, 162, PLUM)
    else:
        stamp(
            im,
            -10,
            145,
            "........crrrrccc/......ccctttttttc/.....cttvvvvvttcc/..cttvvhhhvvttcc/cttttvvvvtttcc/ttttttttttcc",
        )
        stamp(im, sign * (10 - abs(turn)) * 4 - 4, 155, PLUM)
        stamp(
            im,
            -16 if sign > 0 else 9,
            168,
            "..gg...g/..g...gy/.yyggy/..ygyf/.gy..yy/g...g/....g",
        )
    for i in range(-16, 17):
        stamp(im, i, 132 - abs(i) // 5, "/".join("oedKNNKKdeol"))
    return im


def coat(im, p):
    src = garment(p.twist).load()
    out = im.load()
    tuck = max(0, (p.drop - 6) // 3)
    for y in range(122, 201 - tuck):
        x, roll, z = track(
            y,
            [
                (123, p.chest, 0, y),
                (139, p.chest, p.slope, y),
                (159, round(0.4 * p.hip + 0.6 * p.chest), 0, y),
                (178, p.hip, -p.slope, y + round(tuck * 0.5)),
                (196 - tuck, p.hip - round(0.5 * p.bead), -p.slope, y + tuck),
            ],
        )
        for i in range(-28, 28):
            # 后摆沿臀下垂、前摆被屈膝顶起，绒边沿膝内侧折回。
            fold = 0
            if tuck and y > 161:
                rise = min(1, (y - 161) / 10) * min(1, (p.drop - 8) / 15)
                fold = round(
                    rise * max(0, min(14, (i + 16) * 0.54 + max(0, i - 3) * 0.45))
                )
                if i < -26 + round(rise * 6):
                    continue
            c = src[120 + i, z + fold - round(roll * i / 25)]
            if c[-1]:
                out[120 + x + i, y + p.drop] = c
    if tuck >= 2:
        stamp(
            im,
            p.hip - 4,
            161 + p.drop,
            "....cccttvt/..rcctvvvtttcc/.arrcctttcc/....cctttvvvhvt/......ttttv",
        )


def sleeve(s, e, w, near, press=False):
    # 两条袖筒同一外轮廓，内弯处褶子压上臂；袖口绒圈稍弧，藏入腕背。
    im = paper()
    out = im.load()
    sx, sy = s
    ex, ey = e
    wx, wy = w
    ax, ay = ex - sx, ey - sy
    bx, by = wx - ex, wy - ey
    a, b = hypot(ax, ay), hypot(bx, by)
    assert a > 1 and b > 1, (s, e, w)
    tx, ty = bx / b, by / b
    for j in range(min(sy, ey, wy) - 11, max(sy, ey, wy) + 12):
        for i in range(min(sx, ex, wx) - 11, max(sx, ex, wx) + 12):
            u = (i - wx) * tx + (j - wy) * ty
            v = (i - wx) * ty - (j - wy) * tx
            h = ((i - sx) * ax + (j - sy) * ay) / a
            d = ((i - sx) * ay - (j - sy) * ax) / a
            arm = 9.6 - hypot(d, h - min(a, max(0, h))) - max(h, 0) * 0.041
            end = u + 0.024 * v * v - 0.7
            if press:
                # 托颊时下侧绒圈顺虎口退入，露出掌根而非用金线擦脸。
                end += max(0, -v) * 0.46
            fore = 8.45 - hypot(v, max(0, -b - u)) if end <= 0 else -1
            depth = max(arm, fore)
            if depth <= 0:
                continue
            val = v if fore > arm else d
            l = val * (1 if near else -1)
            c = "aarrccctttvvvttccrraa"[max(0, min(20, round(10 + l)))]
            if depth < 1.1:
                c = "m"
            elif depth < 2:
                c = "a"
            elif fore > 0 and -9 < end <= 0:
                c = CUFF[int(-end)][max(0, min(15, round(7.5 + v)))]
            elif abs(h - a + 0.25 * d) < 1.4 and abs(d) < 7:
                c = "r" if d > 0 else "c"
            elif -4 < h - a + 0.20 * d < -2 and abs(d) < 6:
                c = "v"
            elif abs(d) < 2 and 1 < h < 7:
                c = "h"
            if not near:
                c = c.translate(SHADOW)
            out[120 + i, j] = tuple(INK[c])
    if near:
        stamp(im, sx - 4, sy + 1, PLUM)
    return im


@lru_cache(100)
def palm(key, span, dy):
    # 指腹相对腕根另有拱度，按原稿的食中指尖分别定位。按列落粒，不旋转整手。
    im = hand(key).copy()
    if key in ("stroke", "rub"):
        # 背光侧保留指根短折，食中指背连成一片，不在幼手上画三道长纹。
        for x, y in (
            [(50, 39), (51, 39), (52, 39), (48, 41), (49, 41), (50, 41), (48, 42)]
            if key == "stroke"
            else [(49, 37), (50, 37), (48, 39), (49, 39), (50, 39), (49, 40)]
        ):
            im.putpixel((x, y), im.getpixel((46, 39)))
    r = {"stroke": (16, 2), "rub": (16, 0), "reach": (15, 0)}
    wide, tip = r[key]
    out = Image.new("RGBA", im.size)
    for i in range(-min(4, span // 4), span + 1):
        j = round(i * wide / span)
        off = round(i * (dy - tip) / span + 0.8 * i * (i - span) / 64)
        out.paste(im.crop((40 + j, 30, 41 + j, 50)), (40 + i, 30 + off))
    return out


def free(p):
    im = paper()
    x, y = p.wrist
    if not p.direction and 270 <= p.f <= 311:
        stamp(
            im,
            x - 7,
            y - 8,
            "...XYUYY/..YVVVUUY/.YUVVVVVY/XYUVVUVUZX/YUVVUYUUYX/YUUYUZUYYX/XZZUZZUXY/.XYZZYXX/..XXYXX",
        )
    elif not p.direction and p.finger == 7:
        im.alpha_composite(hand("point"), (x + 80, y - 40))
    elif p.tip:
        key = (
            "reach"
            if p.f < 399 or p.f > 461
            else "rub"
            if 418 <= p.f <= 438 or 453 <= p.f <= 461
            else "stroke"
        )
        im.alpha_composite(palm(key, p.tip[0] - x, p.tip[1] - y), (x + 80, y - 40))
    elif not p.direction and 365 <= p.f <= 380:
        dx, dy = track(p.f, [(365, 8, 3), (371, 12, 0), (380, 14, -3)])
        im.alpha_composite(palm("reach", dx, dy), (x + 80, y - 40))
    elif not p.direction and 469 <= p.f <= 477:
        dx, dy = track(p.f, [(469, 11, 2), (472, 9, 4), (475, 6, 6), (477, 4, 7)])
        im.alpha_composite(palm("reach", dx, dy), (x + 80, y - 40))
    else:
        dots, a, b = FINGERS[p.finger]
        stamp(im, x + a, y + b, dots)
    return im


def other(p):
    im = paper()
    x, y = p.left
    if not p.direction and p.f < RELEASE:
        return im
    if not p.direction and p.f <= 311:
        im.alpha_composite(grip(7, "child"), (x + 62, y - 56))
    elif not p.direction and p.f < 317:
        dx, dy = track(p.f, [(312, -9, -6), (315, -8, -4), (316, -7, -3)])
        stamp(im, x + dx + 2, y + dy, FIST)
        stamp(im, x - 4, y - 2, "UVUYX/VVUZY/UUZYX/YZYX")
    else:
        if 366 <= p.f <= 470:
            # 另一手摊在膝盖上，短拇指朝里，四指顺膝包下。
            stamp(
                im,
                x - 4,
                y - 3,
                "..YZZZY/.YUUUUZY/YUVVVVUUY/YUVVVVVUUY/YUUVVVVUUZY/XYUUVVVVUZYY/.XZUUVVVVUUY/..XYUZUUVUUZY/...XZUZUUVUZY/....YZUZUUVUY/.....YZYZUUZY/......YXZYZY/........YXX",
            )
        else:
            stamp(im, x - 3, y - 1, REST)
    return im


def draw(p):
    im = paper()
    for side, shoe in [(1, p.far), (-1, p.near)]:
        shape = SHOES[shoe[3]]
        pants = trouser if p.drop >= 10 else leg
        im.alpha_composite(pants(*p.joint(side), shape, side > 0))
    fore = sleeve(p.shoulder(1), p.elbow, p.wrist, False, 399 <= p.f <= 461)
    near = sleeve(p.shoulder(-1), p.pull, p.left, True)
    fingers = free(p)
    im.alpha_composite(fore)
    coat(im, p)
    if not p.direction and 258 <= p.f <= 320:
        # 肘绕到胸前又落回侧缝：领口先露，顺着斜襟逐行让出袖根。
        edge = track(
            p.f,
            [
                (258, 27),
                (261, 17),
                (265, 2),
                (267, -4),
                (311, -4),
                (314, 10),
                (317, 20),
                (320, 30),
            ],
        )[0]
        flap = fore.copy()
        for j in range(120, 199):
            flap.paste(
                (0, 0, 0, 0),
                (0, j, 120 + p.chest + edge - round((j - 135) * 0.18), j + 1),
            )
        im.alpha_composite(flap)
    im.alpha_composite(other(p))
    im.alpha_composite(near)
    head = portrait.draw(p.yaw, p.mood, p.blink, p.gaze, p.up, p.bead)
    im.alpha_composite(head, (p.hx, p.hy))
    mask = fingers.getchannel("A")
    if p.direction or not 269 <= p.f <= 311:
        mask = ImageChops.subtract(mask, fore.getchannel("A"))
    fingers.putalpha(mask)
    im.alpha_composite(fingers)
    return im, fingers


def frame(p, layer, size=(960, 540)):
    scene = Image.new("RGBA", size)
    scene.paste(layer, (p.x - 120, p.y - 240))
    return scene


def trouser(hip, knee, foot, shoe, far):
    # 腿折深后膝与踝投影接近，改按两块裤料搭接而不是逐行压缩裤线。
    im = paper()
    x, y = foot
    k, j = knee

    def cloth(a, b, width, col):
        ax, ay = a
        bx, by = b
        for u in range(min(ax, bx) - width, max(ax, bx) + width + 1):
            for v in range(min(ay, by) - width, max(ay, by) + width + 1):
                t = min(
                    1,
                    max(
                        0,
                        ((u - ax) * (bx - ax) + (v - ay) * (by - ay))
                        / max(1, (bx - ax) ** 2 + (by - ay) ** 2),
                    ),
                )
                dx, dy = u - ax - t * (bx - ax), v - ay - t * (by - ay)
                r = hypot(dx, dy)
                if r >= width:
                    continue
                index = min(len(col) - 1, max(0, round(width + dx + 0.5 * dy)))
                c = "O" if r > width - 1 else "A" if r > width - 2 else col[index]
                im.putpixel((120 + u, v), tuple(INK[c]))

    cloth(knee, (x, y - 14), 9, "OAABBBCDDDDCCCBAAO")
    cloth(hip, knee, 10, "OAAABBBCCDDDCCCBBAAO")
    stamp(
        im,
        k - 7,
        j - 3,
        "....CC...DD/.....BBBBCCDD/..A.....BBBCC/..BBBCCCAAA/...ABBBBB/....CCC",
    )
    stamp(
        im,
        x - 8,
        y - 17,
        "..AAB....DDD/...ABCCC/..TGGJJJJJJJGGT/.OTTTTGGHHGGTTTO/.loedKKKNNKdol/..oedKKKNKKdeol/..loedddKddoll/...looeeell",
    )
    stamp(im, x - 8, y - len(shoe.split()) + 1, shoe)
    return shade(im) if far else im
