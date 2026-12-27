"""霜雪。蓝釉雪铃、延迟撞壁的金铃舌，掌陷入积雪后留下的底纹。"""

from .brush import paper, rise, stamp


def bell():
    p = paper(-84, -18, 84, 137)
    p.oval(0, 0, 10, 13, None, 9, "542039")
    p.oval(0, 0, 10, 13, None, 4, "FFC441")
    p.oval(0, 105, 68, 17, (-23, 93, 75, 33, "FFF6C6", "FDBE53", "8E351A"), 3, "532038")
    p.oval(0, 109, 59, 11, (2, 120, 67, 13, "97454E", "2B2042"), 2, "742331")
    p.path(
        "M-69 103 C-41 88 -63 17 -11 13 L11 13 C65 17 41 89 69 103 Q0 87 -69 103Z",
        (-18, 38, 70, 77, "FFFFFF", "C5F2FA", "47B2E6", "2165AB", "27356F"),
        3.3,
        "342341",
    )
    p.path(
        "M-20 24 Q-36 46 -34 64 Q-24 54 -22 46 L-25 63 Q11 9 30 54 Q30 31 7 23Z",
        "F8FEFB",
        alpha=0.81,
    )
    p.path(
        "M-51 73 Q-41 89 -29 67 Q-23 92 0 77 Q11 86 24 69 Q32 84 48 67 L52 80 Q9 70 -54 84Z",
        "1E558A",
    )
    p.line("M-52 76 Q-29 98 0 60 Q21 92 53 76", "7C301D", 8)
    p.line("M-52 76 Q-29 98 0 60 Q21 92 53 76", "FFF2A2", 4.5)
    p.line("M-61 94 Q-5 84 61 94", "AFF8FA", 4)
    p.path(
        "M-71 96 Q0 80 71 96 L74 107 Q0 93 -74 107Z",
        (-21, 90, 87, 21, "FFFAAC", "FFC341", "9C461B"),
        3,
        "7A2D28",
    )
    p.oval(
        0, 57, 23, 24, (-7, -21, 34, 43, "1CAECA", "1B6FB1", "202757"), 2.5, "FFDB78"
    )
    for i in range(6):
        q = p.at(0, 57, 1, i * 60)
        q.line("M0 1 L0 -20 M-5 -14 L0 -9 L5 -14", "FFFEE5", 3)
    p.bead(0, 57, 6)
    for sign in (-1, 1):
        q = p.at(0, 0, sign, 0, 1)
        q.path(
            "M4 14 C33 -11 46 -1 45 12 Q42 33 4 24Z",
            (24, 7, 22, 20, "FFE067", "FF5F2A", "A72128"),
            2.7,
            "662136",
        )
        q.path("M16 18 Q46 3 35 19 Q29 22 16 18", "8E153B")
        q.line("M14 19 Q33 10 36 12", "FCA330", 2.6)
        q.bead(42, 87, 4)
    p.bead(0, 16, 12, "43BFD8", "1E406A")
    return p


def clapper():
    p = paper(-20, -6, 20, 73)
    p.line("M0 0 L0 49", "611535", 8)
    p.line("M0 0 L0 49", "FFBE46", 4)
    p.bead(0, 48, 16)
    p.bead(0, 61, 7, "F33E1C", "9D1835")
    return p


def print_pad():
    p = paper(-50, -32, 50, 32)
    # Chipped upper lip in blue shade, lower edge lit by snow.
    p.path(
        "M-41 -8 Q-42 -19 -25 -17 Q-14 -27 -6 -23 Q10 -29 21 -19 "
        "Q43 -16 37 -6 L44 1 L37 5 Q42 16 24 14 L17 22 L-4 19 Q-17 26 -29 14 "
        "Q-51 15 -37 2 L-47 -3Z",
        (-5, -9, 52, 27, "BEDFF5", "EAF3FF", "FDFEFE"),
        1.3,
        "B7CDE2",
    )
    p.oval(0, 6, 23, 10, (-4, 9, 36, 14, "A1CEE2", "638BBE", "405791"))
    for x, y, r, a in ((-20, -6, 8, -39), (0, -12, 9, 0), (20, -6, 8, 39)):
        q = p.at(x, y, 1, a)
        q.oval(0, 0, r, 9, (-3, 3, 14, 13, "8CBDDA", "557DB7", "294077"))
    p.line(
        "M-34 -1 Q-39 -16 -20 -16 M17 -20 Q39 -17 34 -4 M-21 11 Q-12 22 17 16",
        "FFFFFF",
        3,
    )
    return p


def trail(img, f, prints):
    for b, x, y, i in reversed(prints):
        age = f - b
        if 0 <= age < 93:
            s = 0.83 if b < 148 else 0.94
            stamp(
                img,
                print_pad,
                x,
                y - 4,
                (11 if i < 2 else -10) + (9 if b < 148 else -2),
                s,
                height=0.69 * s,
                opacity=rise(age, -1, 3) * (1 - rise(age, 49, 93)),
            )
