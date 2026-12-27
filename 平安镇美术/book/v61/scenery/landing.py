"""玄雷的矮鼓与青岚的两组桩。原点是承掌平面的中心。"""

from math import cos, exp, pi, sin

from v60.art.regalia import flash

from .brush import paper, stamp

BRASS = (-24, 5, 75, 26, "FFF5AD", "FFB83C", "AF4520")
INK = "5F1B22"


def shade():
    p = paper(-106, -22, 106, 22)
    for j in range(12):
        p.oval(0, 0, 100 - j * 5, 19 - j, "471728", alpha=0.04)
    return p


def barrel():
    p = paper(-78, -24, 78, 80)
    p.oval(0, 57, 62, 14, (-20, 63, 79, 14, "FAB246", "A52E1C", "421326"), 3, INK)
    p.path(
        "M-66 0 Q-76 24 -63 55 C-62 73 62 73 63 55 Q76 24 66 0Z",
        (-29, 26, 92, 42, "FF9A4A", "EF331D", "AF0D1D", "570F27"),
        3.4,
        INK,
    )
    p.path(
        "M-63 49 Q-25 63 9 60 Q57 59 67 43 L63 56 Q22 76 -60 59Z", "510E23", alpha=0.7
    )
    p.line("M-64 46 C-60 64 60 64 64 46 M-60 58 C-34 72 35 72 60 57", "FFC254", 1.9)
    # Gilt thunder keys wrap both sides of the drum. The lightning is the lion's own crest.
    for sign in (-1, 1):
        q = p.at(0, 0, sign, 0, 1)
        q.path(
            "M14 49 L24 39 L39 38 L40 45 L31 46 L34 42 L28 43 L26 50 L45 48 L45 35 L56 33 L57 41 L53 42 L53 37 L49 38 L48 51 L20 54 L20 51 L29 42Z",
            "FFCA55",
        )
        q.line("M22 33 Q38 34 58 28", "FFAE3B", 2.1)
        q.line("M59 22 Q64 35 58 52", "791223", 2.5)
        q.bead(61, 31, 6)
    p.oval(0, 44, 18, 16, (-5, 34, 25, 24, "FFCD60", "D05218", "76202A"), 1.8, INK)
    p.oval(0, 44, 15, 13, (-4, 38, 18, 19, "553953", "28213C", "161428"), 1.5, "FFE089")
    flash(p.at(-1, 44, 0.168, -9))
    return p


def hide():
    p = paper(-75, -24, 75, 35)
    p.path(
        "M-67 0 L-67 10 C-65 34 64 34 67 9 L67 0Z",
        (-23, 14, 89, 17, "FFBC42", "B93718", "63202B"),
        2.8,
        INK,
    )
    for j in range(13):
        a = (j + 0.75) / 13.5 * pi
        p.bead(65 * cos(a), 17 * sin(a) + 5, 2.9)
    p.oval(0, 0, 67, 18, BRASS, 3, INK)
    p.oval(0, 0, 62, 15, (-14, -5, 74, 23, "FFEFBE", "FAC972", "CE7231"), 1.7, "8D361C")
    p.oval(0, 0, 54, 12, None, 1.7, "DA7432")
    p.line("M-61 -6 Q-39 -19 21 -15 M-45 8 Q-18 17 32 12", "FFFDCA", 2)
    p.oval(0, 0, 24, 6, "D9742A", alpha=0.24)
    return p


def ring():
    p = paper(-12, -7, 12, 39)
    p.oval(0, 11, 7, 12, None, 6, INK)
    p.oval(0, 11, 7, 12, None, 3, "FCAE40")
    p.line("M-4 21 Q1 27 6 17", "FFF693", 2)
    p.bead(0, 0, 5)
    return p


def drum(img, f):
    # Drum skin follows the beat. The two brass handles keep swinging after the hide settles.
    impact = swing = 0
    for t in (101, 127, 203, 207):
        d = f - t
        if 0 <= d < 20:
            impact += 3.6 * exp(-0.36 * d) * cos(0.95 * d)
            swing += 32 * exp(-0.14 * d) * sin(0.65 * d)
    stamp(img, hide, 712, 551 + impact, height=1 - 0.024 * impact)
    for sign in (-1, 1):
        stamp(img, ring, 712 + sign * 61, 582, sign * (-9 + swing))
    stamp(img, barrel, 712, 551)
    stamp(img, shade, 712, 618, 1.07, height=0.95)


def _post(p, h):
    p.oval(0, h - 6, 42, 9, "471928", 2.5, INK)
    p.path(
        f"M-37 -2 L37 -2 L40 {h - 7} Q0 {h + 8} -40 {h - 7}Z",
        (-16, h * 0.4, 55, h * 1.4, "F97139", "BC291C", "781523", "43142B"),
        3,
        INK,
    )
    p.path(
        f"M-29 16 L-26 {h - 16} L-19 {h - 13} L-22 16Z M20 12 L17 {h - 9} L24 {h - 16} L24 12Z",
        "FFAC3E",
        alpha=0.24,
    )
    # Receding base, two jade ferrules in gilt collars.
    q = p.at(0, h - 26)
    q.path(
        "M-39 0 Q0 14 39 0 L43 16 Q0 35 -43 16Z",
        (-15, 6, 57, 21, "398882", "17575C", "183546"),
        2,
        INK,
    )
    q.line("M-39 1 Q0 16 39 1 M-43 16 Q0 33 43 16", "E99B42", 3)
    q.line("M-29 6 L-31 19 M-24 6 L-24 20 M23 7 L25 20", "BDDE9E", 1.8)
    p.path(
        "M-51 0 L51 0 L39 39 Q0 56 -39 39Z",
        (-13, 34, 62, 21, "FDB749", "B83C19", "66142A"),
        3,
        INK,
    )
    p.line("M-39 37 Q0 53 39 37", "FFDC7B", 2.2)
    p.path(
        "M-64 0 L-63 12 C-54 35 54 35 63 12 L64 0Z",
        (-16, 12, 82, 28, "B4EEBA", "259482", "104054"),
        3,
        INK,
    )
    p.line("M-60 14 C-51 29 50 30 60 14", "FFE399", 2.6)
    p.oval(0, 0, 64, 21, BRASS, 3, INK)
    p.oval(0, 0, 58, 17, (-24, -7, 83, 30, "FFA053", "DB5124", "97201E"), 2, "91311E")
    p.line("M-52 -6 Q-32 -19 19 -16 M-38 12 Q-8 19 29 14", "FFF6AF", 2.3)
    for j in range(5):
        q = p.at(0, 0, 1, 0, 0.34).at(0, 0, 1, 72 * j)
        q.oval(0, -18, 11, 15, "FFCA5E")
    p.oval(0, 0, 10, 3, "B44B1F")
    p.oval(0, 35, 12, 12, "A83121", 2, INK)
    for j in range(5):
        q = p.at(0, 35, 1, 72 * j)
        q.oval(0, -6, 3.6, 5, "FFE381")
    p.bead(0, 35, 4, "FA5028", "AF1B18")
    return p


def low():
    return _post(paper(-70, -28, 70, 85), 72)


def high():
    return _post(paper(-70, -28, 70, 151), 136)


def posts(img):
    for x, y, design in (
        (418, 530, low),
        (546, 530, low),
        (678, 466, high),
        (807, 466, high),
    ):
        stamp(img, design, x, y, scale=0.96, height=1)
    for x in (418, 546, 678, 807):
        stamp(img, shade, x, 599, 0.0, 0.93, height=0.81)
