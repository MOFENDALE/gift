"""衣襟遮上臂内缘；背光的手不单独越过身体。"""

from PIL import ImageChops
from v26.he.ink import paper, stamp
from v29.kid import paint as ink

from .motion import arc

# 指根埋在袖缘下面；四指由中指领着下落，拇指贴住食指根。
DOWN = "..YZZYY/.YUVVUZY/.YUVVVUY/YZUVVVUUY/YZUUUVUUY/YZUYUUUVY/XZYZUVUUY/.XYUZUVUY/..YUZUUUY/..XZUYUZY/...YZUZY/...XYZY/....XY"
TILT = "..YZZZY/.YUVVUZY/.YUVVVVZY/.YZUVVVUUY/.XZUUUVUUUY/..XZUYUVUUY/..XYYZUVUVUY/...XYUZUUUUY/....XZUZUUZY/.....YUZUZY/......YZYZ/.......XY"
SIDE = "..YZZYY/.YUVVUZY/YZUVVVUY/YZUVVVUUY/XZUZUUUVUYY/.XYUZUVUUUUY/..XYUZUUZUUZY/...XYZUVUZUY/.....YZUUYZ/......XYZY"
SOFT = "..YZZZY/.YUVVVUY/.YUVVVUZY/YZUVVVUUZY/YZUUUUVUUY/XYUZUUUVUYY/.XYYZUUZUUY/..XXZUZUZY/...XYZYZY/.....YXY"


def palm(dots, wrist, offset):
    a = paper()
    x, y = wrist
    stamp(a, x + offset, y - 3, dots)
    return a


def near_hand(p):
    f = p.f
    if f == 316:
        return palm(
            "..XYUYY/.XUVVVUY/XZUVVVUY/YUVVVVUY/YUUUVUUY/XZUYUVZY/.YXXZZZY/..YZXXY/...YXX",
            p.left,
            -5,
        )
    if 501 <= f <= 502:
        return palm(TILT, p.left, -4)
    if f <= 315 or 469 <= f <= 470:
        hand = ink.other(p)
    elif 323 <= f <= 330 or 343 <= f <= 352 or 360 <= f <= 364 or 471 <= f <= 476:
        hand = palm(TILT, p.left, -4)
    else:
        hand = palm(DOWN, p.left, -4)
    if f >= 503:
        hand = palm(SOFT, p.left, -2)
    return hand


def draw(p):
    f = p.f
    if not (
        f <= 138 or 196 <= f <= 257 or 265 <= f <= 271 or 307 <= f <= 364 or f >= 469
    ):
        return ink.draw(p)
    a = paper()
    for side, foot in [(1, p.far), (-1, p.near)]:
        pants = ink.trouser if p.drop >= 10 else ink.leg
        a.alpha_composite(pants(*p.joint(side), ink.SHOES[foot[3]], side > 0))
    fore = ink.sleeve(p.shoulder(1), p.elbow, p.wrist, False)
    near = ink.sleeve(p.shoulder(-1), p.pull, p.left, True)
    b = paper()
    ink.coat(b, p)
    if 265 <= f <= 271 or 307 <= f <= 314:
        # 拳背沿袖口外侧翻上，回时循弧落下；指根始终藏进滚边。
        dx, dy = arc(
            f,
            [
                (265, -2, -3),
                (267, -1, -5),
                (269, -2, -7),
                (271, -5, -8),
                (307, -6, -8),
                (309, -4, -8),
                (312, -1, -6),
                (314, -2, -4),
            ],
        )
        digits = paper()
        stamp(digits, p.wrist[0] + dx, p.wrist[1] + dy, ink.FIST)
    elif 125 <= f <= 138 or 196 <= f < 210 or 314 <= f < 319 or 469 <= f <= 473:
        digits = ink.free(p)
    elif f <= 124 or 210 <= f <= 257:
        digits = palm(TILT, p.wrist, -4)
    elif f < 323 or 333 <= f <= 342 or 356 <= f <= 364 or 474 <= f <= 478:
        digits = palm(SIDE, p.wrist, -3)
    elif f <= 483 or 499 <= f <= 506:
        digits = palm(TILT, p.wrist, -4)
    else:
        digits = palm(DOWN, p.wrist, -4)
    # 侧缝由肩峰向下换面，整只远手和袖筒走同一遮挡，不能把拳或手掌单贴到袄面。
    arm = digits.copy()
    arm.alpha_composite(fore)
    if 270 <= f <= 271 or 307 <= f <= 310:
        # 拳贴胸时挡住上臂，只有腕下方压进金边。
        edge = p.wrist[1] - 1
        arm.alpha_composite(digits.crop((0, 0, 240, edge)))
    a.alpha_composite(arm)
    a.alpha_composite(b)
    if f <= 257:
        cut = arc(
            f,
            [
                (0, 14),
                (116, 14),
                (133, 15),
                (138, 25),
                (196, 25),
                (210, 14),
                (251, 14),
                (257, 17),
            ],
        )[0]
    elif f < 314:
        cut = arc(f, [(265, 2), (267, -4), (311, -4), (314, 10)])[0]
    elif f < 365:
        cut = arc(
            f,
            [
                (314, 10),
                (317, 14),
                (320, 16),
                (326, 20),
                (331, 16),
                (336, 13),
                (346, 14),
                (356, 15),
                (364, 27),
            ],
        )[0]
    else:
        cut = arc(
            f, [(469, 27), (475, 17), (481, 14), (490, 14), (499, 15), (509, 15)]
        )[0]
    reveal = ink.paper()
    mask = fore.getchannel("A")
    if 270 <= f <= 271 or 307 <= f <= 310:
        mask.paste(0, (0, 0, 240, p.wrist[1] - 1))
    for y in range(124, 200):
        left = 120 + p.chest + cut - round((y - 135) * 0.18 if f < 321 else 0)
        reveal.paste(arm.crop((left, y, 200, y + 1)), (left, y))
    a.alpha_composite(reveal)
    hidden = ImageChops.subtract(b.getchannel("A"), reveal.getchannel("A"))
    digits.putalpha(
        ImageChops.subtract(digits.getchannel("A"), ImageChops.lighter(mask, hidden))
    )
    hand = near_hand(p)
    # 把指尖附近的金边收在袖下投影内，不改掌形和衣摆长度。
    if f >= 490:
        shadow = ImageChops.multiply(b.getchannel("A"), hand.getchannel("A"))
        a.paste(tuple(ink.INK["a"]), (2, 2, 242, 258), shadow)
    a.alpha_composite(hand)
    a.alpha_composite(near)
    h = ink.portrait.draw(p.yaw, p.mood, p.blink, p.gaze, p.up, p.bead)
    a.alpha_composite(h, (p.hx, p.hy))
    return a, digits
