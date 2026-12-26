"""Small practical props in the transparent stage. Distances are 1280x720."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from PIL import Image

import atelier60  # noqa: F401  # isort: skip
from art.pen import Pen
from art.silk import bloom
from dance import bell, ease
from score import key, screen


@lru_cache(None)
def prop(kind):
    tile = Image.new("RGBA", (216, 216))
    p = Pen(tile).at(108, 108)
    if kind == "peach":
        p.path(
            "M-80 60 C-69 42 -71 -21 -41 -49 Q-3 -96 17 -64 L23 -46 C68 -90 101 -31 68 8 Q19 69 -80 60Z",
            (-36, 28, 107, 110, "FFF7CD", "FFAEAB", "F5577C"),
            4,
            "B3314B",
        )
        p.path(
            "M-75 57 Q-42 5 12 -31 Q-29 -19 -46 4 Q-26 -40 -4 -56 Q-43 -45 -55 -10 Q-65 21 -75 57",
            "FFFCDB",
        )
        p.line("M-74 57 Q-37 22 31 9 Q56 4 68 -14", "FFC884", 4)
        p.line("M-67 57 C-2 36 14 37 59 1", "E53563", 4)
    elif kind == "flower":
        bloom(p.at(0, 0, 1.76), False)
    elif kind == "leaf":
        p.path(
            "M-93 69 Q-70 -34 103 -66 Q45 -48 14 24 Q-7 60 -93 69",
            (-58, 18, 134, 84, "D6FE8E", "39BC81", "0E7165"),
            4,
            "145449",
        )
        p.line("M-92 68 Q-54 10 42 -37", "FCEC91", 6)
        p.line("M-70 46 Q-49 38 -10 24 M-44 22 L-20 -13", "91DF83", 4)
    elif kind == "chime":
        p.line("M2 -53 Q45 -58 0 -91 Q-41 -70 2 -53", "83442D", 14)
        p.line("M2 -53 Q45 -58 0 -91 Q-41 -70 2 -53", "FCD375", 7)
        p.oval(0, 48, 18, 23, "3B7297", 6, "502949")
        p.path(
            "M-70 45 Q-50 32 -47 -9 C-39 -78 39 -78 47 -9 Q50 32 70 45 Q-3 61 -70 45",
            (-18, -26, 88, 76, "FFFEFB", "9BDEF2", "385795"),
            5,
            "843735",
        )
        p.line("M-55 26 Q0 40 55 26", "FFF295", 9)
        p.line("M-71 47 Q-3 64 71 47", "E69735", 9)
        p.oval(-19, -18, 11, 18, "FFFEDA")
        p.path(
            "M-8 -58 Q-104 -101 -81 -47 Q-82 -23 -7 -54 Q85 -25 81 -53 Q80 -95 -8 -58",
            "FE7756",
            5,
            "843735",
        )
        p.bead(0, -57, 11)
    elif kind == "coin":
        p.oval(
            0,
            0,
            87,
            87,
            (-37, -53, 147, 165, "FFFFD9", "EDAE43", "BE5E19"),
            6,
            "8E3C1E",
        )
        p.oval(
            0,
            0,
            69,
            69,
            (-39, -43, 104, 133, "FFF7AF", "E78C24", "995123"),
            5,
            "FFE696",
        )
        p.path("M-31 -31 L31 -31 L31 31 L-31 31Z", "147F75", 9, "FFE596")
        for i in range(4):
            p.at(0, 0, 1, 90 * i).line("M-15 -49 Q0 -66 15 -49", "FFEEAA", 6)
    elif kind == "ember":
        p.path(
            "M-95 0 C-21 -46 -53 -90 95 0 C-53 90 -21 46 -95 0",
            (-34, -11, 111, 40, "FFF9CF", "FFAF1F", "DB3820"),
            4,
            "A33619",
        )
        p.path("M-63 -3 Q-21 -29 36 -4 Q-26 15 -63 -3", "FFFFD8")
    elif kind == "snow":
        for i in range(6):
            q = p.at(0, 0, 1, 60 * i)
            for size, color in [(17, "4674B2"), (10, "D2FCFF")]:
                q.line("M0 0 L0 -89 M-25 -70 L0 -47 L25 -70", color, size)
        p.bead(0, 0, 22, "C4EBFF", "5196C8")
    elif kind == "glint":
        p.path(
            "M0 -96 Q8 -5 64 0 Q6 2 0 94 Q-3 5 -64 0 Q-10 -4 0 -96",
            "FFF6AF",
            4,
            "FDAD33",
        )
    else:
        raise ValueError(kind)
    return tile


def pin(img, kind, x, y, width, angle=0, opacity=1, fold=1, behind=False):
    """Resolve depth against the current actor, including the jumping silhouette."""
    w, h = round(width * 0.75), round(width * 0.75 * fold)
    if min(w, h) < 2 or opacity < 0.015:
        return
    icon = (
        prop(kind)
        .resize((w, h), Image.Resampling.LANCZOS)
        .rotate(-angle, Image.Resampling.BICUBIC, expand=True)
    )
    if opacity < 1:
        icon.putalpha(icon.getchannel("A").point(lambda a: a * opacity))
    l, t = round(x * 0.75 - icon.width / 2), round(y * 0.75 - icon.height / 2)
    x0, y0 = max(0, l), max(0, t)
    x1, y1 = min(960, l + icon.width), min(540, t + icon.height)
    if x1 <= x0 or y1 <= y0:
        return
    icon = icon.crop((x0 - l, y0 - t, x1 - l, y1 - t))
    dst = img[y0:y1, x0:x1]
    old = Image.fromarray(dst)
    dst[:] = (
        Image.alpha_composite(icon, old) if behind else Image.alpha_composite(old, icon)
    )


def blossom(img, f):
    # One petal drifts onto the nose, rises on the sneeze and leads her to the seal.
    if f <= 179:
        x, y, a = key(
            f,
            (0, 712, 37, -19),
            (9, 740, 207, 48),
            (15, 716, 326, 91),
            (21, 646, 396, 32),
            (27, 598, 392, -25),
            (31, 597, 389, -33),
            (35, 647, 367, 15),
            (45, 771, 217, 105),
            (65, 814, 253, 215),
            (89, 948, 205, 326),
            (108, 974, 244, 451),
            (127, 905, 169, 491),
            (145, 838, 189, 556),
            (167, 1009, 101, 665),
            (179, 1062, 84, 755),
        )
        pin(
            img,
            "peach",
            x,
            y,
            59,
            a,
            1 - ease((f - 165) / 14),
            0.55 + 0.45 * cos(f * 0.136) ** 2,
        )
    if 233 <= f <= 325:
        x, y = key(
            f,
            (233, 1026, 384),
            (246, 981, 462),
            (259, 920, 437),
            (276, 915, 389),
            (292, 990, 343),
            (309, 1018, 252),
            (325, 1101, 221),
        )
        pin(
            img,
            "peach",
            x,
            y,
            38,
            22 + f * 4,
            bell(f, 233, 272, 325),
            0.44 + 0.55 * sin(f * 0.19) ** 2,
            True,
        )
    if 541 <= f:
        for i, (x, y, size) in enumerate(
            [(994, 621, 49), (1047, 588, 36), (1002, 656, 31)]
        ):
            k = ease((f - 541 - 5 * i) / (44 + 2 * i))
            pin(
                img,
                "flower" if i == 0 else "peach",
                x + 44 * sin(3 * pi * k + i) * (1 - k),
                y - 465 * (1 - k),
                size,
                (-210 + i * 88) * (1 - k) + i * 41,
                min(1, k * 4),
                1 - 0.6 * sin(2 * pi * k) ** 2,
            )


def pulse(img, p):
    for t, i in [(12, 3), (23, 1), (165, 3), (292, 3), (514, 3), (535, 1), (574, 3)]:
        dt = p.t - t
        if not 0 <= dt <= 14:
            continue
        x, y = screen(p.feet[i][0], p.scale)
        k = dt / 14
        for n in range(5):
            direction = -1 if n < 2 else 1
            span = (43 + 44 * k + n * 11) * direction
            dy = (22 + 6 * n) * k * (1 - k) * 4
            pin(
                img,
                "ember",
                x + span,
                y - 11 - dy,
                32 - 16 * k,
                (-16 + 32 * k) * direction,
                1 - k,
                0.52,
                True,
            )
            pin(
                img,
                "glint",
                x + span * 1.4,
                y - 21 - dy * 1.6,
                18,
                dt * 7,
                1 - k,
                0.92,
                True,
            )


def sun(img, p):
    # One brass disc rises on each greeting and returns edge-on.
    for t, x, y in [
        (24, 756, 289),
        (154, 853, 240),
        (498, 328, 291),
        (525, 300, 262),
        (575, 949, 261),
    ]:
        dt = p.t - t
        if not -7 <= dt < 21:
            continue
        k = (dt + 7) / 28
        pin(
            img,
            "coin",
            x + 28 * sin(pi * k),
            y - 71 * k,
            62,
            dt * 2,
            min(1, 5 * k, 4 - 4 * k),
            0.20 + 0.80 * abs(sin(pi * k)),
            True,
        )
        for i in range(4):
            a = pi / 2 * i - k
            pin(
                img,
                "glint",
                x + 55 * sin(a) + 18,
                y - 71 * k + 49 * cos(a),
                22,
                a * 32,
                sin(pi * k),
                1,
                True,
            )


def chime(img, p):
    f = p.t
    if f <= 67:
        # A tiny blue bell swings out of the top-left. The nearer ear answers first.
        t = 2.6 * sin(f * 0.23) * np.exp(-f / 44)
        a = 23 * t
        x = 329 + 67 * sin(a * pi / 180)
        y = 161 - 11 * t * t - 66 * ease((f - 37) / 30)
        pin(img, "chime", x, y, 95, a, 1 - ease((f - 40) / 27))
        for j in range(3):
            dt = f - (2 + j * 11)
            if 0 < dt < 28:
                pin(img, "glint", 350 + dt * 3, 142 + dt * 2, 22, dt * 4, 1 - dt / 28)
    for t in (123, 262, 500):
        if t <= f < t + 100:
            for i in range(7):
                k = (f - t - i * 5) / 66
                if 0 < k < 1:
                    x = (253 + 62 * i if t == 500 else 1044 - 50 * i) + 30 * sin(
                        k * 7 + i
                    )
                    pin(
                        img,
                        "snow",
                        x,
                        43 + 494 * k,
                        36 - 3 * i,
                        85 * k + i * 17,
                        sin(pi * k),
                        1,
                        True,
                    )


def wind(img, p):
    f = p.t
    for start, end, reverse in [
        (0, 45, -1),
        (19, 88, 1),
        (129, 193, -1),
        (232, 318, 1),
        (537, 599, 1),
    ]:
        if not start <= f <= end:
            continue
        for i in range(5):
            t = (f - start - i * 3) / (end - start - 12)
            if not 0 < t < 1:
                continue
            a = 2 * pi * t + 0.63 * i
            x = 614 + reverse * (t - 0.5) * 923
            y = 329 + 132 * sin(a) - 19 * i
            pin(
                img,
                "leaf",
                x,
                y,
                64 - 6 * i,
                46 * cos(a) + 90 * i,
                min(1, 7 * t, 7 - 7 * t),
                0.27 + 0.73 * cos(a) ** 2,
                True,
            )


def perform(img, lion, p):
    if lion == "pink":
        blossom(img, p.t)
    else:
        {"black": pulse, "gold": sun, "white": chime, "jade": wind}[lion](img, p)
    return img
