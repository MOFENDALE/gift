"""桃花报春。绢窗为实心前景，门环受拉之后才回摆。"""

from math import cos, pi, radians, sin

from scipy.interpolate import PchipInterpolator
from v60.art.silk import bloom, leaf, petal

from .brush import cord, paper, rise, stamp
from .hanging import end, loop, tassel

INK = "571423"
EDGE = "FFCF70"


def blossom_branch(p):
    p.path(
        "M-15 4 C43 -5 87 23 155 -47 Q198 -78 202 -116 Q209 -95 188 -69 "
        "Q231 -101 260 -84 Q226 -91 193 -62 L182 -47 L209 -61 L190 -44 "
        "C105 -5 146 9 95 27 Q103 17 105 10 Q43 32 13 50Z",
        "75302E",
        2.2,
        INK,
    )
    p.path(
        "M-7 12 Q60 18 112 -4 Q70 28 8 27 M119 -4 Q154 -60 228 -85 Q153 -42 119 -4",
        "C15C3F",
    )
    p.line(
        "M52 10 Q99 -37 91 -105 M140 -26 Q218 -56 246 -14 Q255 1 280 11 M73 20 Q147 8 183 39",
        "762A30",
        5.3,
    )
    for x, y, a in (
        (55, 4, -8),
        (97, -52, 48),
        (180, -68, -51),
        (230, -32, 95),
        (180, 36, 125),
        (121, -24, 31),
    ):
        leaf(p.at(x, y, 0.54, a))
    for x, y, s in (
        (187, -63, 0.49),
        (98, -87, 0.33),
        (172, 30, 0.26),
        (224, -34, 0.35),
        (69, 10, 0.62),
        (270, 3, 0.17),
        (127, -18, 0.33),
    ):
        bloom(p.at(x, y, s, x), s > 0.37)


def panel():
    p = paper(-525, -32, 33, 553)
    # Shadow under the brass leading edge, cast over the retreating cheek.
    for i in range(6):
        p.line(f"M{i * 3} 31 L{i * 3} 487", "43122C", 5, 0.16 - 0.024 * i)
    p.path(
        "M-491 24 L0 24 L0 511 L-491 511Z",
        (-58, 96, 352, 533, "F68043", "B52424", "6B1021"),
        4,
        INK,
    )
    p.path(
        "M-463 57 L-66 57 L-66 368 L-463 368Z",
        (-170, 187, 290, 215, "FFFFD7", "FEE7AC", "F4A675"),
        5,
        INK,
    )
    for x in range(-448, -78, 54):
        p.line(f"M{x} 59 L{x} 365", "C3744C", 4, 0.54)
    for y in range(84, 360, 49):
        p.line(f"M-462 {y} L-66 {y}", "B75C44", 4, 0.4)
    blossom_branch(p.at(-65, 197, -1, -12, 1))
    for x, y, a in (
        (-228, 253, 62),
        (-327, 200, 25),
        (-182, 289, 145),
        (-311, 320, 85),
    ):
        petal(p.at(x, y, 0.28, a))
    # Stepped corner joints, gilt fillet and narrow blue-green muntins.
    for h in (1, -1):
        for w in (1, -1):
            q = p.at(-66 if w > 0 else -462, 57 if h > 0 else 368, w, 0, h)
            d = "M-84 0 L-84 23 L-27 23 L-27 86 L0 86 M-52 0 L-52 52 L0 52"
            q.line(d, "7B2823", 10)
            q.line(d, "DF8650", 5)
            q.path("M0 0 L-30 0 L-30 8 L-8 8 L-8 27 L0 27Z", "FFE288")
    for y in (37, 390, 488):
        q = p.at(0, y)
        q.path(
            "M-495 -14 L-5 -14 L-5 15 L-495 15Z",
            (-127, -14, 340, 30, "FA6537", "C22E26", "711125"),
            4,
            INK,
        )
        q.line("M-490 -7 L-5 -7", EDGE, 3)
        q.line("M-490 4 L-5 4", "8D1120", 5)
    p.path("M-469 412 L-68 412 L-68 475 L-469 475Z", "5C1725", 3, EDGE)
    p.path(
        "M-450 421 L-79 421 L-79 466 L-450 466Z",
        (-182, 415, 320, 77, "ED6138", "9E1E29", "661523"),
        2,
        "CE672E",
    )
    for i in range(6):
        q = p.at(-100 - i * 58, 444, 0.77)
        q.line(
            "M-39 -15 L-20 -15 L-20 0 L-30 0 L-30 -7 M-28 17 L-10 17 L-10 -7 L0 -15 L10 -7 L10 17 L27 17",
            "F5B650",
            4,
        )
        q.bead(0, 2, 7, "EAA241")
    q = p.at(-35, 0)
    q.path(
        "M-34 17 L34 17 L34 514 L-34 514Z",
        (12, 211, 57, 569, "DF4926", "A4201F", "681128"),
        4,
        INK,
    )
    q.line("M-24 19 L-24 505 M25 17 L25 511", "F2A04A", 3)
    for y in (59, 176, 439):
        q.bead(0, y, 11)
    q.path(
        "M0 237 Q8 260 28 274 L31 309 Q13 318 0 347 Q-15 316 -30 308 L-28 274 Q-7 255 0 237Z",
        (-19, 265, 66, 93, "FFF9B2", "FFCA50", "B65822"),
        3,
        INK,
    )
    q.oval(0, 289, 27, 29, "6F1726", 3, INK)
    q.bead(0, 291, 20, "249D87", "0A3F4D")
    p.path(
        "M-507 14 L-486 -15 L-12 -15 L18 13 L13 26 L-507 26Z",
        (-181, -6, 305, 38, "4DAB93", "1D6968", "143045"),
        4,
        INK,
    )
    p.line("M-505 18 L16 18 M-472 -10 L-25 -10", EDGE, 4)
    for j in range(13):
        q = p.at(-12 - 38 * j, 5)
        q.oval(0, 0, 16, 13, "153D49", 2.2, "7EBB9C")
        q.bead(0, 0, 6)
    p.path(
        "M-502 506 L8 506 L19 530 L-508 530Z",
        (-94, 505, 302, 39, "AC3730", "802127", "532437"),
        4,
        INK,
    )
    p.line("M-492 513 L10 513", EDGE, 3)
    return p


def door(img, f):
    # The door first gives a little. The blossom peeks out before the lion follows.
    u = rise(f, 20, 48)
    x = 488 - 33 * rise(f, 0, 12) + 12 * rise(f, 11, 18) - 502 * u
    if x < -30:
        return
    a = -18 * sin(2 * pi * u)
    stamp(img, panel, x, 57, front=True)
    stamp(img, loop, x - 35, 346, a, 0.9, front=True)
    stamp(img, tassel, x - 35 + 0.75 * a, 389, a * 1.4, 0.83, front=True)


def drifting():
    p = paper(-46, -84, 46, 14)
    # A warm rim and darker underside distinguish the petal from the pink muzzle.
    p.path(
        "M0 7 C-30 -13 -47 -56 -26 -68 Q-13 -79 0 -65 Q12 -81 27 -70 C48 -53 30 -6 0 7Z",
        "FFBD45",
        4.6,
        "95103C",
    )
    petal(p.at(0, 0, 0.93), True)
    p.path(
        "M-22 -60 Q-10 -64 -2 -51 Q6 -68 21 -61 Q9 -60 2 -25 L-8 -42Z",
        "FFF9CD",
        alpha=0.87,
    )
    p.path("M-23 -35 Q-5 -22 0 0 Q16 -11 25 -42 Q23 -15 1 3 Q-20 -8 -23 -35", "D72A54")
    return p


def _arc(*poses):
    return PchipInterpolator([k[0] for k in poses], [k[1:] for k in poses])


# The pointed end of this one petal is the hinge on the nose. Its broad lip turns in the air.
flight = _arc(
    (51, 515, 4, 114),
    (60, 635, 178, 194),
    (74, 783, 382, 235),
    (90, 846, 185, 327),
    (105, 916, 393, 450),
    (118, 850, 225, 564),
    (129, 978, 321, 633),
    (139, 1065, 434, 701),
    (147, 1029, 491, 836),
    (152, 993, 320, 795),
    (157, 862, 222, 740),
    (160, 790, 242, 724),
    (164, 778, 326, 780),
)
sneeze = _arc(
    (204, 728, 309, 54),
    (208, 894, 370, 151),
    (213, 1003, 298, 220),
    (220, 1067, 189, 323),
    (226, 1057, 230, 375),
    (239, 984, 407, 449),
)
curl = _arc(
    (164, 60, 0.54),
    (169, 82, 0.49),
    (174, 56, 0.55),
    (184, 67, 0.59),
    (192, 71, 0.60),
    (200, 45, 0.51),
    (204, 54, 0.57),
)


def petal_on_nose(img, f, info):
    if not 51 <= f <= 239:
        return
    s = 0.71
    alpha = rise(f, 51, 58) * (1 - rise(f, 226, 239))
    if f <= 164:
        x, y, a = flight(f)
        k = rise(f, 160, 164)
    elif f <= 204:
        k = 1
    else:
        x, y, a = sneeze(f)
        k = 1 - rise(f, 204, 208)
    if k < 1:
        width = 0.32 + 0.36 * cos(0.155 * f) ** 2
    if k > 0:
        q = min(204, max(164, f))
        angle, h = curl(q)
        nx, ny = info["nose"]
        dx = nx - 4 + info["face"][2] * 6
        dy = ny - 6
        s -= 0.13 * k
        angle += info["face"][3] * 0.5
        if k == 1:
            x, y, a, width = dx, dy, angle, h
        else:
            x += (dx - x) * k
            y += (dy - y) * k
            a += (angle + (720 if f < 164 else 0) - a) * k
            width += (h - width) * k
    stamp(img, drifting, x, y, a, width, height=s, front=True, opacity=alpha)


def spray():
    p = paper(-155, -95, 122, 121)
    # The flowering tip carries the letter. Its shorter counterbranch takes the top cord.
    p.path(
        "M-124 56 Q-94 49 -85 30 C-52 10 -29 40 -8 4 Q19 -30 84 -20 "
        "Q47 -21 32 -1 Q12 -4 -12 26 L21 31 Q-21 37 -48 30 Q-91 26 -124 56Z",
        (-4, -20, 103, 75, "E99849", "B4512D", "64302D"),
        3,
        "632036",
    )
    p.line(
        "M-70 20 Q-100 2 -109 -20 M39 -19 Q59 -42 76 -39 M-27 28 Q4 82 66 53 "
        "M-6 10 Q-48 -4 -46 -54 M45 50 L82 86",
        "752133",
        5,
    )
    p.line(
        "M-95 43 Q-88 29 -54 26 M-38 27 Q-18 17 -9 8 M10 9 Q35 -17 71 -19",
        "FFDD72",
        2.3,
    )
    for x, y, a in (
        (-49, -2, -66),
        (-52, 0, -31),
        (23, 45, 132),
        (-96, 12, -60),
        (51, -19, 57),
        (15, -15, 34),
        (51, 55, 88),
        (-36, 45, 163),
    ):
        leaf(p.at(x, y, 0.74, a))
    for x, y, s in (
        (-101, 21, 0.41),
        (57, -34, 0.44),
        (-51, -39, 0.33),
        (71, 76, 0.31),
        (-37, 35, 0.53),
        (19, 37, 0.32),
        (24, -7, 0.74),
    ):
        bloom(p.at(x, y, s, x), s > 0.42)
    p.bead(-59, 50, 10, "49C09B", "105050")
    p.bead(0, -3, 8, "E8361D", "A81932")
    return p


def bouquet(img, f, info):
    d = f - info["catch"]
    if info["knot"] is None or d > 32:
        return
    progress = rise(f, info["appear"], info["appear"] + 18)
    pull = rise(d, -20, 0) * (1 - rise(d, 1, 11))
    u = rise(d, 0, 32)
    x, y = info["knot"] if d <= 0 else info["release"]
    if d > 0:
        x += 207 * rise(d, 0, 18)
        y = y - (y + 68) * u
    if y < -10:
        return
    center = 1054 + 0.18 * (x - 1054) + 13 * u
    top = y - 122 - 330 * (1 - progress)
    angle = 5 * sin(0.15 * d) - 17 * pull + 14 * sin(d * 0.33) * sin(u * pi)
    a = radians(angle)
    stamp(img, spray, center, top, angle)
    hinge = (center - 59 * cos(a) - 50 * sin(a), top - 59 * sin(a) + 50 * cos(a))
    if d > 0:
        stamp(img, end, x, y)
    cord(img, hinge, (x, y), -10 * sin(pi * u), rise(progress, 0, 0.29))
    if top > 0:
        cord(img, (1050, -8), (center, top))


def pink(img, f, info):
    if f < 48:
        door(img, f)
    petal_on_nose(img, f, info)
    bouquet(img, f, info)
