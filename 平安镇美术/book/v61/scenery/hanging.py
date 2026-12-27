"""三种实物各用一根绳。铃舌、灯穗、虎环单独绕各自的铰点画。"""

from math import cos, pi, radians, sin

from .brush import cord, paper, rise, stamp
from .greens import lettuce, sash
from .winter import bell, clapper

GOLD = (-14, -5, 64, 23, "FFFCD0", "FFCC55", "CD6620", "93351C")
RED = (-14, 0, 80, 82, "FFF9B2", "FFAE35", "FB4E17", "D5151F", "7A0E26")
INK = "671D24"


def lantern():
    p = paper(-104, -26, 104, 200)
    p.oval(0, -1, 12, 15, None, 7, INK)
    p.oval(0, -1, 12, 15, None, 3, "FFC65D")
    # The silk is brightest at the wick, warmer along the bamboo ribs.
    p.path(
        "M-35 8 C-111 24 -114 140 -33 161 Q0 170 33 161 C108 141 119 26 35 8Z",
        (-12, 81, *RED[2:]),
        4,
        INK,
    )
    for sign in (-1, 1):
        q = p.at(0, 0, sign, 0, 1)
        q.path(
            "M18 11 Q76 46 52 127 Q46 146 24 163 Q51 132 49 69 Q46 36 18 11",
            "B71B12",
            alpha=0.53,
        )
        q.path(
            "M36 12 Q96 49 68 120 Q60 147 39 158 Q84 103 58 43Z", "9C1720", alpha=0.58
        )
        q.path("M32 12 Q91 23 89 86 Q82 42 65 35 Q52 17 32 12", "FFAB34")
        q.line("M26 11 C85 50 77 120 29 161 M10 10 Q37 77 10 161", "8F1F19", 2.7, 0.75)
        q.line("M26 14 C79 52 73 120 29 158 M8 10 Q34 77 8 161", "FFBA47", 1.9)
        q.line("M33 19 Q75 33 81 55 M32 150 Q73 141 81 110", "FFDB6D", 2.8)
        q.path(
            "M39 19 Q74 32 79 63 Q67 47 59 59 Q54 30 39 19 M37 150 Q65 144 74 125 "
            "Q73 139 58 148 Q60 155 37 150",
            "FAB94A",
        )
    for y, sign in ((8, 1), (162, -1)):
        q = p.at(0, y, 1, 0, sign)
        q.path("M-39 -8 Q0 -17 39 -8 L41 9 Q0 1 -41 9Z", GOLD, 3, INK)
        q.path("M-38 -4 Q0 -12 38 -4 L38 2 Q0 -3 -38 3Z", "227578")
        q.line("M-38 -6 Q0 -14 38 -6", "FFF7BF", 2)
        for i in range(-2, 3):
            q.bead(14 * i, -5 + i * i, 3)
        q.path(
            "M-35 9 Q-31 32 -17 17 Q0 44 17 17 Q31 32 35 9 Q0 2 -35 9",
            GOLD,
            1.8,
            "B32B1B",
        )
        q.bead(0, 13, 8, "1EC5A2", "0E6456")
    p.oval(0, 86, 40, 43, (-4, 74, 49, 56, "F85211", "E3260C", "9D1A1A"), 3, "FFDF75")
    p.oval(0, 86, 35, 38, None, 1.8, "FFBC39")
    # Small seal script 福, kept open at phone scale.
    p.path(
        "M-19 64 L-9 67 L-11 74 L-21 69Z M-26 78 L-9 75 L-8 79 L-15 88 L-8 92 L-10 99 L-15 94 "
        "L-15 109 L-21 107 L-20 94 L-29 99 L-22 89 L-16 81 L-26 84Z M-5 65 L19 63 L24 68 L-4 70Z "
        "M-3 73 L20 71 L22 75 L20 85 L-2 86Z M-6 90 L23 87 L25 91 L22 108 L-5 110Z",
        "FFF39A",
    )
    p.path(
        "M3 77 L15 76 L15 81 L3 82Z M0 94 L7 93 L7 97 L0 98Z M12 93 L19 92 L19 96 L12 97Z "
        "M0 102 L7 101 L7 105 L0 106Z M12 101 L18 100 L18 104 L12 104Z",
        "C82C19",
    )
    p.bead(0, 177, 10, "37C8A0", "185861")
    return p


def hanging(img, lion, f, info):
    d = f - info["catch"]
    if info["knot"] is None or f == info["appear"] or d > 32:
        return
    # Lanyard runs through a fixed point above the shoulder of each prop.
    x, y = info["knot"] if d <= 0 else info["release"]
    length, outboard = {
        "red": (154, 154),
        "jade": (166, 174),
        "black": (180, 215),
        "gold": (248, 223),
        "white": (193, 296),
    }[lion]
    start_x = info["release"][0] + outboard
    u = rise(d, 0, 32)
    recoil = rise(d, 0, 18)
    if d > 0:
        x += (outboard + 19) * recoil - 20 * rise(d, 17, 32)
        y += 9 * rise(d, 0, 3) - (y + 48) * u
    if y < 0:
        return
    k = rise(f, info["appear"], info["appear"] + 18)
    sway = sin(d * 0.33) * sin(pi * u)
    pull = rise(d, -37, -2) * (1 - recoil)
    angle = 10 * pull + 10 * sway + 4 * sin(d * 0.17)
    a = radians(angle)
    # Lead with the lanyard, then lower the rest of the piece into view.
    ox = start_x + (0.5 - 0.42 * pull) * (x - start_x)
    y0 = y - (1 - k) * max(0, info["release"][1] - 145)

    def at(offset, side=0):
        return ox - (length - offset) * sin(a) + side * cos(a), y0 - length + (
            length - offset
        ) * cos(a) + side * sin(a)

    top = at(length)
    greens = lion in ("red", "jade")
    cheek = img[..., 3].copy() if greens and -22 <= d <= 12 else None
    if greens:
        s = length / 158
        stamp(img, sash, *at(length - 11 * s), angle - 7 * sway, s)
        stamp(img, lettuce, *top, angle + 4 * sin(d * 0.18) + 8 * sway, s)
        joint = top
    elif lion == "black":
        hinge = at(length - 80)
        ring_angle = angle + 13 * sway - 3 * sin(d * 0.22)
        stamp(img, loop, *hinge, ring_angle, 0.92)
        stamp(img, tiger, *top, angle, 0.91)
        joint = (
            hinge[0] - 44 * sin(radians(ring_angle)),
            hinge[1] + 44 * cos(radians(ring_angle)),
        )
    elif lion == "gold":
        for sign in (-1, 1):
            stamp(
                img,
                tassel,
                *at(length - 169, sign * 27),
                angle + sign * 5 + 24 * sway - 9 * sin(d * 0.15),
                0.75,
            )
        stamp(img, lantern, *top, angle)
        joint = at(length - 177)
    else:
        pivot = at(length - 82)
        b = angle + 18 * sin(d * 0.32) + 14 * sway
        stamp(img, bell, *top, angle)
        stamp(img, clapper, *pivot, b)
        joint = pivot[0] - 61 * sin(radians(b)), pivot[1] + 61 * cos(radians(b))
    sag = -18 * sin(pi * u)
    if greens:
        # 抽走绳头先向外让开眼眶，青叶稍后才随它上收。
        x += 104 * (rise(d, 0, 10) - recoil)
        sag += 10 * pull
    if d > 0:
        stamp(img, end, x, y, front=cheek is not None)
    cord(img, joint, (x, y), sag, rise(k, 0, 0.28), over=cheek)
    if top[1] > 0:
        cord(img, (start_x, -8), top)


def end():
    p = paper(-10, -10, 10, 10)
    p.bead(0, 0, 7, "F6411D", "8B0F1B")
    return p


def tiger():
    p = paper(-72, -18, 72, 114)
    p.oval(0, 0, 12, 12, None, 8, INK)
    p.oval(0, 0, 12, 12, None, 4, "FFE38B")
    p.path(
        "M-45 36 Q-56 15 -22 9 Q0 -3 22 9 Q56 15 45 36 L57 54 Q64 74 41 81 "
        "L31 93 L0 104 L-31 93 L-41 81 Q-68 68 -53 51Z",
        (-11, 26, 73, 69, "FFF9B3", "FBBF43", "AE4817", "59202A"),
        3,
        INK,
    )
    for sign in (-1, 1):
        q = p.at(0, 0, sign, 0, 1)
        q.path(
            "M23 15 Q49 -14 58 10 Q68 34 45 41 L33 26Z",
            (39, 5, 20, 47, "FFFDD2", "ED9520", "922C1C"),
            3,
            INK,
        )
        q.path("M36 22 Q54 -1 52 25 L44 33Z", "852129")
        q.path("M6 34 L14 20 L38 25 L45 38 L29 34 L18 46 L12 43Z", "963920")
        q.path("M2 44 Q14 51 19 40 Q30 20 51 40 Q38 31 30 46 Q22 61 9 56Z", "5B2120")
        q.path("M10 55 Q17 45 32 45 Q29 70 10 55", "FFFCBA")
        q.oval(19, 52, 5.5, 6, "161D33")
        q.line("M8 40 Q20 47 25 35 L40 32 M2 60 L10 45", "FFF09C", 2)
        q.path(
            "M48 42 L31 52 L38 54 L54 51Z M46 56 L34 62 L39 65 L54 59Z M43 69 L26 68 L42 78Z",
            "92331D",
        )
        q.oval(
            13,
            75,
            18,
            12,
            (-8, -5, 21, 18, "FFFDCF", "FFC666", "AE451D"),
            2.5,
            "742220",
        )
        q.line("M31 69 Q42 70 49 60 M28 80 Q39 84 49 76", "FFF2A5", 2)
    p.path(
        "M-14 16 L14 16 L11 20 L3 20 L3 25 L12 25 L12 29 L3 29 L0 41 L-3 29 L-12 29 L-12 25 L-3 25 L-3 20 L-11 20Z",
        "913221",
    )
    p.path("M-13 62 Q0 55 13 62 Q9 70 0 73 Q-9 70 -13 62Z", "492337", 2, INK)
    p.line("M-8 63 Q-4 61 1 62", "FFEE94", 2)
    p.oval(0, 88, 14, 7, "4A1725")
    return p


def loop():
    p = paper(-32, -11, 32, 66)
    for size, c in [(16, "581929"), (11, "D8711B"), (7, "FFCF57")]:
        p.oval(0, 23, 22, 23, None, size, c)
    p.line("M-18 9 Q-27 20 -19 34 M-5 46 Q7 48 13 41 M13 5 Q18 7 19 11", "FFFDCD", 4)
    p.bead(0, 0, 9, "FFB332")
    p.bead(0, 48, 8, "E93324", "891D27")
    return p


def tassel():
    p = paper(-19, -7, 19, 74)
    p.path(
        "M-5 6 Q-3 38 -14 60 L-9 58 L-10 67 L-6 64 L-2 70 L7 63 L11 66 L13 58 L9 13Z",
        (-5, 51, 19, 53, "FFBE48", "FE5127", "AB0D29"),
        2.1,
        INK,
    )
    p.line("M-6 59 Q-1 36 -1 19 M3 65 L4 20 M8 59 L8 41", "FFD766", 1.7)
    p.bead(0, 5, 9, "45C5AF", "0B5553")
    p.oval(0, 15, 9, 5, GOLD, 1.8, INK)
    return p
