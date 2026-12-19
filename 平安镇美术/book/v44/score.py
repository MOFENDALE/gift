"""Layout sheet. Keys in C drawing units except camera-space supports (1920x1080)."""

from functools import lru_cache
from math import pi, sin
from types import SimpleNamespace

from scipy.interpolate import PchipInterpolator


@lru_cache(None)
def spline(knots):
    x, *y = zip(*knots)
    return PchipInterpolator(x, list(zip(*y)))


def at(f, *keys):
    out = spline(keys)(min(max(f, keys[0][0]), keys[-1][0]))
    return float(out[0]) if len(out) == 1 else tuple(map(float, out))


def smooth(t):
    t = max(0, min(t, 1))
    return t * t * (3 - 2 * t)


def beat(f, a, b, c, d):
    return smooth((f - a) / (b - a)) * smooth((d - f) / (d - c))


# Z order: the dark back pair are actually the far hind and far fore.
FEET = {
    "near": (762, 1204),
    "far": (1005, 1150),
    "hind": (240, 1172),
    "back": (497, 1116),
}


def camera(f):
    # Fixed lens: the closer rows of the same ground plane project farther apart.
    d = at(
        f,
        (0, 0),
        (218, 0),
        (238, 25),
        (266, 118),
        (307, 292),
        (339, 410),
        (363, 476),
        (382, 494),
        (539, 494),
    )
    return 655 + d, 771 + 0.402 * d, 0.572 + 0.000434 * d


# Lift-off, touchdown, stride height in drawing units. A shortened last stride
# lets the spine continue for a few frames beyond the front footfall.
RUN = {
    "hind": [
        (215, 227, 47),
        (254, 267, 66),
        (288, 301, 61),
        (322, 335, 60),
        (360, 372, 44),
    ],
    "near": [
        (225, 238, 59),
        (263, 276, 80),
        (297, 310, 75),
        (331, 344, 70),
        (369, 382, 46),
    ],
    "back": [(234, 247, 56), (272, 285, 65), (306, 318, 65), (340, 352, 54)],
    "far": [(244, 257, 70), (280, 293, 75), (315, 327, 81), (350, 363, 54)],
}


def stamp(k, f):
    x, y, s = camera(f)
    u, v = FEET[k]
    return x + (u - 640) * s, y + (v - 1200) * s


def stride(f, k, cam, draft):
    x, y, s = cam
    a, b = stamp(k, 0)
    lift = pitch = 0
    for i, (off, down, rise) in enumerate(RUN[k]):
        if f <= off:
            break
        end = RUN[k][i + 1][0] if i + 1 < len(RUN[k]) else 401
        u, v = stamp(k, (down + end) * 0.5 if end < 401 else end)
        if not draft and end < 401:
            # Stagger the two tracks in depth, rather than splaying the legs
            # in the passing pose. Set the print once, before weight transfer.
            u += {"near": -17, "far": 13, "hind": -5, "back": 6}[k]
            bdepth = {"near": 3, "far": -3, "hind": 2, "back": -1}[k]
            v += bdepth
        if f >= down:
            a, b = u, v
            continue
        t = (f - off) / (down - off)
        # Pass, folded wrist, reach, flatten; the toes trail the elbow.
        q = at(t, (0, 0), (0.18, 0.047), (0.52, 0.51), (0.85, 0.959), (1, 1))
        lift = rise * at(t, (0, 0), (0.23, 0.55), (0.51, 1), (0.79, 0.55), (1, 0))
        pitch = at(t, (0, 0), (0.32, 16), (0.58, 7), (0.82, -6), (1, 0))
        a += (u - a) * q
        b += (v - b) * q
        break
    return [(a - x) / s + 640, (b - y) / s + 1200, lift, pitch]


def pose(f, draft=False):
    x, y, s = camera(f)
    # hip, shoulder blade, skull carried on its own neck arc, head roll
    hx, hy, cx, cy, nx, ny, roll = at(
        f,
        (0, -36, 151, -28, 161, -40, 244, 2),
        (39, -36, 151, -28, 161, -40, 244, 2),
        (52, -36, 151, -26, 161, -38, 239, 1),
        (67, -36, 151, -20, 156, 0, 180, -1),
        (83, -35, 151, -18, 150, 11, 164, 6.8),
        (96, -35, 151, -16, 150, 14, 162, 7),
        (112, -34, 149, -11, 144, 22, 116, 1.4),
        (122, -39, 153, -22, 156, 13, 127, -1),
        (131, -51, 157, -32, 145, 0, 108, -2.2),
        (141, -42, 148, -12, 92, 6, 32, -2.9),
        (150, -20, 120, 22, 44, 27, 5, -1.5),
        (158, 11, 76, 43, 34, 52, 24, 1.3),
        (167, 8, 16, 29, 17, 34, 21, 2.6),
        (176, -4, -6, 4, -8, 3, -14, -0.4),
        (185, 0, 6, -5, 7, -4, 4, -1.4),
        (198, 0, 0, 0, 0, 4, -3, 0),
        (210, 0, 0, 0, 0, 6, -3, 0.6),
    )
    breath = sin((f + 2) * pi / 40) * (1 - 0.82 * beat(f, 100, 125, 180, 205))
    ear = beat(f, 30, 36, 37, 48) * 0.92 + beat(f, 80, 84, 85, 94) * 0.27
    farEar = beat(f, 36, 41, 43, 56)
    blink = max(
        beat(f, 12, 17, 19, 27),
        beat(f, 101, 105, 106, 111),
        beat(f, 170, 174, 175, 181),
    )
    smile = at(
        f,
        (0, 0),
        (67, 0),
        (93, 0.10),
        (115, 0.68),
        (131, 0.36),
        (154, 0.61),
        (179, 0.88),
        (206, 0.78),
    )
    gx, gy = at(
        f,
        (0, -6, 8),
        (42, -6, 8),
        (49, 9, -6),
        (61, 9, -6),
        (72, 0, -6),
        (94, -2, -7),
        (117, -4, -6),
        (150, -4, 2),
        (172, -3, 4),
        (190, -5, -6),
    )
    feet = {k: [float(a), float(b), 0.0, 0.0] for k, (a, b) in FEET.items()}
    # rear legs fold separately under the haunches
    for key, offset, x0 in [("hind", 0, 62), ("back", 13, 366)]:
        t = f - offset
        if not draft:
            # A folded hind foot moves under cover of the supporting pelvis;
            # the other must not leave until its partner is down.
            t = (
                at(f, (0, 0), (124, 127), (143, 153), (180, 190))
                if key == "hind"
                else at(f, (0, 0), (146, 127), (164, 153), (205, 190))
            )
        ax, ay = FEET[key]
        feet[key] = [
            at(t, (0, x0), (127, x0), (138, x0 + 29), (149, ax - 10), (153, ax)),
            ay,
            at(t, (0, 0), (127, 0), (139, 47), (148, 18), (153, 0)),
            at(t, (0, 0), (127, 0), (142, 23), (151, 3), (154, 0)),
        ]
    feet["far"][0] = at(f, (0, 1074), (111, 1074), (126, 1005))
    feet["far"][2] = at(f, (0, 0), (111, 0), (119, 32), (126, 0))
    tail = at(
        f,
        (0, -45),
        (36, -45),
        (54, -37),
        (78, -32),
        (101, -38),
        (122, -30),
        (150, -22),
        (171, 8),
        (183, 16),
        (201, -17),
        (217, 12),
    )
    offer = 0.0
    if f >= 210:
        feet = {k: stride(f, k, (x, y, s), draft) for k in FEET}
        # Two lines of action, one through the shoulder blades and a later one
        # through the hips. Compress on load, never at the apex of the swing.
        for k, spans in RUN.items():
            side = -1 if k in ("near", "hind") else 1
            for off, down, rise in spans:
                amp = rise / 77
                pass_by = beat(f, off - 3, off + 5, off + 6, down + 1) * amp
                load = beat(f, down - 3, down + 3, down + 4, down + 12) * amp
                drive = beat(f, off - 9, off - 2, off, off + 6) * amp
                if k in ("near", "far"):
                    cx += side * (15 * pass_by - 9 * drive)
                    cy += 14 * load - 11 * pass_by
                    roll += side * (1.6 * load - 0.7 * pass_by)
                    nx += side * (6 * pass_by - 4 * drive)
                    ny += (
                        12 * beat(f, down - 2, down + 4, down + 5, down + 13) * amp
                        - 10 * pass_by
                    )
                    if k == "far":
                        offer = 0.22 * pass_by if pass_by else offer
                else:
                    hx -= side * (10 * drive - 14 * pass_by)
                    hy += 11 * load - 14 * pass_by
        ny += at(
            f,
            (210, 0),
            (222, 10),
            (236, 0),
            (267, -6),
            (292, 3),
            (318, -9),
            (338, -5),
            (362, -13),
            (378, -22),
        )
        nx += at(
            f, (210, 0), (222, 11), (246, 13), (290, 6), (326, 17), (355, 19), (377, 17)
        )
        roll += at(
            f, (210, 0), (222, 1.4), (245, -1.1), (310, 0.8), (359, -1.8), (378, -1.6)
        )
        smile = at(
            f,
            (210, 0.78),
            (222, 0.68),
            (248, 0.88),
            (293, 0.93),
            (330, 0.82),
            (369, 0.8),
            (392, 0.69),
        )
        gx, gy = at(
            f,
            (210, -5, -6),
            (218, 3, 3),
            (238, 1, 2),
            (256, -5, -3),
            (298, -6, -4),
            (323, -2, -3),
            (355, -6, -7),
            (385, -7, -9),
        )
        blink = max(beat(f, 221, 225, 226, 231), beat(f, 307, 311, 312, 317))
        ear = 0.49 * beat(f, 234, 243, 246, 260) + 0.25 * beat(f, 340, 344, 345, 354)
        farEar = 0.35 * beat(f, 243, 248, 251, 265)
        tail = at(
            f,
            (201, -17),
            (217, 12),
            (235, -12),
            (252, 14),
            (273, -6),
            (294, 18),
            (313, -11),
            (332, 13),
            (357, -9),
            (378, 10),
            (397, -4),
        )
    if f >= 375:
        # Braking: the feet finish before the nose. Transfer onto the near
        # shoulder, then fold the other wrist and present its pads.
        bx, by, tx, ty, look = at(
            f,
            (375, 0, 0, 0, 0, 0),
            (384, 15, 12, 9, 15, 1.1),
            (391, 6, 5, 14, 19, 1.5),
            (406, -6, -7, -12, -12, -2.8),
            (422, -15, 0, -20, -3, -3.2),
            (435, -32, 9, -39, 13, -1.5),
            (452, -30, -5, -46, 4, 1.9),
            (471, -19, -11, -32, -3, 4.4),
            (494, -20, -7, -30, 1, 3.8),
            (507, -12, 1, -26, 18, 1.6),
            (518, 0, 6, -13, 23, -0.2),
            (532, 0, 0, -17, 14, -0.6),
            (539, 0, 0, -17, 14, -0.6),
        )
        cx += bx
        cy += by
        nx += tx
        ny += ty
        roll += look
        hx += at(f, (375, 0), (387, 8), (405, 0), (436, -9), (474, -6), (520, 0))
        hy += at(
            f, (375, 0), (388, 6), (401, 0), (435, 5), (457, 0), (518, 2), (529, 0)
        )
        if f >= 435:
            reach, lift, pitch, offer = at(
                f,
                (435, 0, 0, 0, 0),
                (442, -5, 23, 8, 0.09),
                (449, 11, 69, 13, 0.22),
                (454, 34, 91, 6, 0.42),
                (461, 73, 105, -1, 0.77),
                (472, 95, 109, 0, 1),
                (489, 91, 107, 0, 1),
                (498, 81, 98, 1, 0.95),
                (506, 40, 69, 9, 0.56),
                (512, 8, 26, 8, 0.21),
                (518, 0, 0, 0, 0),
            )
            feet["far"] = [1005 + reach, 1150, lift, pitch]
        smile = at(
            f,
            (369, 0.8),
            (392, 0.69),
            (414, 0.48),
            (436, 0.46),
            (465, 0.94),
            (485, 1),
            (507, 0.93),
            (528, 0.78),
            (539, 0.77),
        )
        gx, gy = at(
            f,
            (355, -6, -7),
            (385, -7, -9),
            (405, -6, -9),
            (427, -4, -6),
            (450, -5, -7),
            (490, -6, -8),
            (516, -5, -5),
        )
        blink = max(beat(f, 391, 396, 397, 403), beat(f, 486, 493, 498, 505))
        ear = 0.54 * beat(f, 405, 411, 413, 426) + 0.25 * beat(f, 487, 492, 494, 510)
        farEar = 0.28 * beat(f, 410, 416, 418, 431)
        tail = at(
            f,
            (357, -9),
            (378, 10),
            (397, -4),
            (419, 8),
            (443, -10),
            (466, 17),
            (489, -8),
            (507, 9),
            (530, -3),
            (539, -2),
        )
    if not draft:
        # Set the chin down on the near paw and let the gaze move before the neck.
        pillow = 1 - smooth((f - 46) / 32)
        ny += 56 * pillow
        nx -= 21 * pillow
        # Hold the eyes on the owner through footfall. The second look, below
        # the camera, leads the lifted paw rather than following its whole arc.
        if f >= 375:
            gx, gy = at(
                f,
                (355, -6, -7),
                (385, -7, -9),
                (405, -6, -9),
                (421, -6, -9),
                (428, 0, 3),
                (434, 0, 3),
                (444, -5, -8),
                (490, -6, -8),
                (516, -5, -5),
            )
            smile = at(
                f,
                (369, 0.8),
                (392, 0.69),
                (416, 0.57),
                (434, 0.53),
                (462, 0.94),
                (483, 1),
                (510, 0.98),
                (533, 0.87),
            )
            roll -= 1.8 * beat(f, 403, 416, 420, 437)
            nx += 6 * beat(f, 382, 392, 395, 407)
            ny += 7 * beat(f, 383, 392, 394, 404)
        # Carpus leads the toes; leave the pads visible as it starts to settle.
        if 435 < f < 518:
            xoff, high, angle = at(
                f,
                (435, 0, 0, 0),
                (444, -6, 6, 5),
                (450, -6, 9, 6),
                (459, 1, 5, 0),
                (472, 0, 0, 0),
                (492, 1, 2, 0),
                (501, 5, 5, 1),
                (512, 0, 0, 0),
            )
            feet["far"][0] += xoff
            feet["far"][2] += high
            feet["far"][3] += angle
    return SimpleNamespace(
        draft=draft,
        f=f,
        x=x,
        y=y,
        s=s,
        feet=feet,
        hx=hx,
        hy=hy,
        cx=cx,
        cy=cy,
        nx=nx,
        ny=ny,
        roll=roll,
        breath=breath,
        ear=ear,
        farEar=farEar,
        smile=smile,
        blink=blink,
        gx=gx,
        gy=gy,
        tail=tail,
        offer=offer,
    )
