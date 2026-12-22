"""金绣的背披、足跟和尾。正侧为原画接口，过侧后沿纵深绕到后身。"""

from copy import copy
from functools import lru_cache

import numpy as np

from driver import body56 as side
from driver import tail
from stage import front as profile
from stage import paw

from v52.behind.mantle import bloom, scroll  # isort: skip

splat = side.paint.splat
canvas = side.body53.canvas


def ease(t, a=0, b=1):
    z = max(0.0, min(1.0, (t - a) / (b - a)))
    return z * z * (3 - 2 * z)


class Stitch:
    """把正背原画的团花、卷云移到不同弧段，保持光在左上。"""

    def __init__(self, draw):
        self.draw = draw

    def at(self, x, y, k, h):
        def pen(path, c, a=1):
            if not isinstance(c, str):
                u, v, w, r, col, end = c
                c = (x + k * u, y + h * v, w * abs(k), r * h, col, end)
            self.draw(side.curve(path, x, y, k, h), c, a)

        return pen


@lru_cache(1)
def drape():
    d = canvas(420, 300)
    pen = d.paint
    art = Stitch(pen)
    # 软腹略藏在披风下，夹入褶影。
    pen(
        "M51 148Q25 250 194 265Q363 266 376 154L323 71L84 84Z",
        (203, 186, 191, 84, "fb6131", "751219"),
        1,
        4,
    )
    pen(
        "M37 159Q27 206 11 221L21 222L13 228Q40 246 88 237L82 242Q127 251 180 233Q211 243 254 236L244 241Q299 249 331 239L327 245Q385 246 408 224L401 222Q383 210 380 164L208 115Z",
        (181, 200, 211, 53, "fffdf0", "d5825a"),
        1,
        4.6,
    )
    pen(
        "M26 206Q34 235 89 223L73 231Q122 235 157 215L152 222Q208 200 248 218L241 213Q295 229 352 215L343 221Q381 225 389 213Q373 239 329 226L336 234Q304 239 256 226L266 230Q208 229 184 224Q120 244 91 232Q48 243 24 224L33 226Z",
        "fff8e5",
    )
    pen(
        "M27 226Q62 246 111 234L103 239Q147 238 180 227Q206 237 239 231L227 236Q208 240 183 232Q143 248 98 244L107 240Q74 243 56 238L59 240Q34 236 27 226M301 237Q321 233 340 235L331 238Q377 242 395 228Q373 248 326 242L330 238Q309 242 299 240",
        "b26047",
        0.84,
    )
    pen(
        "M71 70C36 104 23 171 25 199Q40 223 98 208Q130 220 180 199Q199 190 225 202Q279 222 320 208Q386 226 393 195Q393 120 343 64L254 28L166 20Z",
        (140, 112, 202, 129, "ff5726", "a0141a"),
        1,
        4.7,
    )
    pen(
        "M34 168Q36 195 99 169Q145 191 211 166Q256 190 309 176Q363 203 391 165L336 122L74 106Z",
        "801319",
        0.8,
        soft=3.5,
    )
    for x, k in ((56, 0.53), (209, 0.77), (367, -0.50)):
        scroll(art, x, 191 if x != 209 else 178, k, 0.55)
    for x in (143, 267):
        bloom(art, x, 193, 0.54)
    pen(
        "M29 151Q24 167 37 175Q58 189 99 165Q152 184 210 151Q261 183 306 162Q352 190 388 171Q407 150 363 103L302 64L119 50Q34 100 29 151Z",
        (153, 120, 191, 59, "ff5426", "af1419"),
        1,
        4,
    )
    pen(
        "M31 144Q41 168 98 140Q148 163 210 129Q260 163 307 139Q364 166 393 143Q404 171 376 175Q344 185 306 163Q262 186 210 153Q154 184 98 163Q38 196 27 167Z",
        (167, 149, 176, 38, "fff5a8", "e49135"),
        1,
        3.7,
    )
    pen(
        "M32 162Q50 180 97 147Q149 172 209 136Q263 171 306 146Q357 171 387 155Q362 181 306 151Q260 180 210 142Q152 177 99 152Q47 187 32 162",
        "fff7be",
        0.91,
    )
    pen(
        "M58 103Q86 123 122 107Q165 132 194 101Q236 123 251 105Q292 121 315 105Q355 121 369 99L304 51L106 55Z",
        "87141b",
        0.73,
        soft=3,
    )
    for x, k in ((84, -0.72), (338, 0.68)):
        scroll(art, x, 127, k, 0.68)
    for x in (160, 254):
        bloom(art, x, 124, 0.61)
    pen(
        "M54 99Q86 117 116 97Q142 116 172 91Q204 113 254 92Q286 113 323 98Q358 112 372 92Q342 29 286 22Q203 7 126 29Q79 42 54 99Z",
        (151, 56, 157, 83, "ff6029", "ae1019"),
        1,
        4,
    )
    pen(
        "M59 82Q78 96 112 79Q146 95 174 69Q217 91 253 71Q296 96 326 78Q354 95 366 80Q384 111 324 99Q282 119 254 92Q206 116 173 92Q142 116 115 98Q86 122 54 99Z",
        (183, 88, 184, 30, "fff6a6", "e7a342"),
        1,
        3.2,
    )
    pen(
        "M60 91Q83 101 113 83Q141 102 173 76Q217 98 253 78Q286 99 325 84Q290 108 254 82Q211 104 174 80Q146 110 112 87Q82 105 60 91",
        "fff7ac",
    )
    scroll(art, 137, 65, 0.64, 0.6)
    bloom(art, 213, 56, 0.65)
    scroll(art, 292, 66, -0.64, 0.58)
    pen(
        "M61 80Q84 12 210 10Q340 15 372 79Q340 56 312 61L322 56Q269 51 256 40L264 45Q194 31 147 49L154 44Q98 52 61 80Z",
        (205, 42, 157, 48, "fffde8", "dd9569"),
        1,
        3.7,
    )
    pen(
        "M81 62Q154 6 299 37Q311 43 344 51Q316 48 283 46L288 49Q228 26 165 40L173 36Q105 50 81 62Z",
        "fffdf3",
    )
    return np.asarray(d.image.convert("RGBa"))


@lru_cache(36)
def heel(angle, press, fold, lag, z, front):
    # 承重点从中趾移向跖面。趾缝随脚轴向外退，足跟藏在反卷腕下。
    d = canvas(224, 200)
    pen = d.paint
    width = (1 + press * 0.07 - 0.05 * fold) * (0.085 + 1.12 * z)
    x = 110 - 31 * angle
    y = 154 - 22 * fold * angle - 23 * angle**2

    def heelstroke(path, c, a=1, edge=0):
        pen(side.curve(path, x, y, width, 1 - 0.15 * press), c, a, edge)

    heelstroke(
        "M-46 -61Q-41 -85 4 -80C36 -86 50 -52 48 -28Q50 2 14 0L-20 -1Q-55 -2 -46 -61Z",
        (95, 105, 57, 54, "f8532a", "911418"),
        1,
        3.6 * z,
    )
    heelstroke("M-43 -33C-36 -3 34 4 46 -28Q40 -1 10 -3Q-32 0 -43 -33", "741318", 0.77)
    heelstroke(
        "M-41 -28Q-44 -58 -13 -55L-20 -51Q-8 -52 6 -48Q-14 -49 -29 -37L-27 -42Q-37 -36 -41 -28",
        "ff9056",
        0.88,
    )
    side.cuff(pen, front, angle, press, fold, 0, lag)
    return np.asarray(d.image.convert("RGBa"))


def leg(img, p, i, u):
    # 先交替藏前趾，再露整跟。向后迈步时足轴的外转晚于肩。
    front, angle, press, fold, extend, _, lag, theta = paw(p, i)
    foot, lift = p.feet[i]
    z = ease(u, 0.06 if front else 0.21, 1.94)
    b = ease(u, 0.21, 1.85)
    near = i >= 2
    size = (0.84, 0.89, 0.94, 1.0)[i] + b * (0.085, -0.10, -0.015, -0.21)[i]
    shade = np.ones(3) - np.array([0.17, 0.26, 0.26]) * (
        (not near) * (1 - b) + front * b
    )
    if i != 3:
        offset = p.feet[3][0] - foot
        shade -= (
            np.exp(-((offset[0] / 117) ** 2 + (offset[1] / 119) ** 2))
            * np.array((0.20, 0.24, 0.20))
            * (1 - b)
        )
    a = angle * (1 - z)
    theta *= 1 - 0.76 * z
    c, s = np.cos(theta), np.sin(theta)
    w = size * (1 + 0.048 * press - 0.05 * lift)
    h = size * (1 - 0.11 * press)
    tex, tx, ty = side.paw(front, a, press, fold, extend, 0, lag)
    if z > 0:
        rear = heel(a, press, fold, lag, z, front)
        # 跟部从掌后向前遮住三趾，分界藏在腕绒内。
        tex = rear + (tex.astype(np.uint16) * (255 - rear[:, :, 3:]) // 255).astype(
            np.uint8
        )
        col = np.flatnonzero((tex[:, :, 3] >= 128).any(axis=0))
        ty = (len(tex) - 1 - (tex[::-1, col, 3] >= 128).argmax(axis=0)) / 2 - 152
        tx = col / 2 - 112
    floor = (ty * h * c - tx * w * s).max()
    shift = (22 * a - 2 - 5 * fold) * w * (1 - lift) ** 2
    origin = foot - np.array((shift, floor - 0.55))
    wrist = origin - np.array((s, c)) * h * 79 - np.array((c, -s)) * w * a * 10
    root = np.array(p.chest if front else p.hip, float)
    root[0] += (41, 21, 0, -35)[i] * (1 - b) + (68, 48, -68, -48)[i] * b
    root[0] += (foot[0] - root[0]) * (0.17 if front else 0.1)
    root[1] -= 12 + 10 * (1 - lift) * p.load + 15 * lift * np.sin(p.phase[i] * np.pi)
    clear = (76, 90, 92, 107)[i]
    root[1] -= np.logaddexp(0, (clear - wrist[1] + root[1]) / 11) * 11
    delta = wrist - root
    length = max(1.0, np.linalg.norm(delta))
    dx, dy = delta / length
    bend = np.clip((188 - length) / 120, 0, 1)
    flex = bend + 0.4 * lift

    def sleeve(x, y):
        t = ((x - root[0]) * dx + (y - root[1]) * dy) / length
        k = np.clip(t, 0, 1)
        cross = (x - root[0]) * dy - (y - root[1]) * dx
        arch = np.sin(np.pi * k)
        if front:
            bow = -(10 + 14 * flex) * arch**2
        else:
            bow = (8 + 9 * flex) * arch**2 + (13 + 4 * flex) * arch * np.sin(
                2 * np.pi * k
            )
        bow = bow * (1 - b) + b * arch * (6 if i < 2 else -6)
        width = size * (1.04 + 0.045 * bend - 0.19 * k)
        return 100 + (cross - bow) / width, 48 + 170 * t

    def pad(x, y):
        dx = x - origin[0]
        dy = y - origin[1]
        return 112 + (dx * c - dy * s) / w, 152 + (dx * s + dy * c) / h

    splat(
        img,
        side.body53.sleeve(front),
        (*np.minimum(root, wrist) - 146, *np.maximum(root, wrist) + 146),
        sleeve,
        shade,
    )
    splat(img, tex, (*origin - 167, *origin + 167), pad, shade)


def plume(p, u):
    a = copy(p)
    b = ease(u, 0.0, 1.98)
    a.hip = p.hip + [-15 * np.sin(np.pi * b) + 13 * b, 32 * b]
    a.fan = np.array(p.fan) * (1 - 0.4 * b) + b * np.array(
        [-0.5, 0.75, 2.2, 1.29, 0.46]
    )
    a.wag = p.wag + 3.6 * b
    return a


def rear(img, p, u):
    x, y = p.hip
    b = ease(u, 0.13, 1.88)
    if b == 0:
        return
    # 近侧的下片由髋向肩叠出。胸转在先，下摆随步落后。
    # The rounded bottom edge climbs last, after the upper yoke has turned.
    span = 382 * b**0.76
    l = x - 16 - 174 * b
    top = y - 94 + 12 * b + 54 * (1 - b) ** 6
    rise = ease(span, 0, 120)
    top += 96 * (1 - rise)
    height = y + 105 + 6 * b - top
    if span < 3:
        return

    def garment(a, v):
        k = (v - top) / height
        f = (a - l) / span + 0.36 * (k - 0.92) * (1 - b)
        z = k + np.sin(np.pi * f) * p.hem / height * k
        z += 0.19 * (1 - b) * (f - 0.48)
        # A folded section stays under the mantle. Keep the visible cloud
        # motif at its original scale as the two outer welts wrap behind it.
        r = np.clip(2 * f - 1, -1, 1)
        return 420 * (f - 0.43 * (1 - b) * (r - r**5)), z * 247

    splat(img, drape(), (l - 42, top - 52, l + span + 114, y + 170), garment)


def back(img, p, head):
    u = max(0.0, min(2.0, abs(p.yaw) - 2))
    if u == 0:
        profile(img, p, head)
        return
    b = ease(u, 0.2, 2)
    temp = copy(p)
    temp.hip = p.hip + [56 * b, -4 * b]
    temp.chest = p.chest.copy()
    temp.chest[0] = max(temp.hip[0] + 5, p.chest[0])
    temp.chest[1] = max(temp.hip[1] - 19, p.chest[1])
    a = plume(p, u)
    tail.brush(img, a)
    for i in (0, 2, 1):
        leg(img, p, i, u)
    tuck = ease(u, 1.0, 1.86)
    temp.hip += (p.hip + [-39, 13] - temp.hip) * tuck
    temp.chest += (p.hip + [39, 12] - temp.chest) * tuck
    side.trunk(img, temp)
    leg(img, p, 3, u)
    head(img, p)
    rear(img, p, u)
