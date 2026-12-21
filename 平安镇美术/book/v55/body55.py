"""V5.5 金狮。肢体轴与掌底均在未施加镜头倍率的 1280 世界格。"""

from functools import lru_cache

import numpy as np
from score import produce

body53 = produce.body53
paint = produce.movie.paint


@lru_cache(None)
def paw(front):
    # Radial bulges and undercuts on the three toes. Local ground (96, 148).
    d = body53.canvas(192, 166)
    p = d.paint
    p(
        "M44 104 C25 65 59 39 103 45 Q149 44 160 98 Q175 126 144 138 Q107 150 59 141 Q30 140 44 104Z",
        (99, 86, 68, 45, "ef4929", "8b1114"),
        1,
        5,
    )
    p(
        "M75 89 C41 81 22 102 30 128 C35 144 57 146 80 142 Q100 123 75 89Z",
        (50, 101, 31, 41, "f55b34", "9b1718"),
        1,
        4.5,
    )
    p(
        "M113 92 C142 74 165 89 168 111 Q174 138 145 141 Q131 143 113 140Z",
        (150, 106, 36, 35, "ee542d", "94151a"),
        1,
        4.8,
    )
    p(
        "M85 84 C65 87 54 117 64 136 C71 151 110 149 120 138 Q138 112 114 91 Q105 84 85 84Z",
        (95, 105, 41, 39, "f6522a", "af1a16"),
        1,
        4.8,
    )
    p(
        "M31 121 Q39 138 62 133 L66 142 Q34 147 31 121 M66 128 Q79 145 119 132 C110 150 69 149 66 128 M126 132 Q156 135 166 116 Q161 141 122 140",
        "7d1517",
        0.82,
    )
    p(
        "M32 114 Q39 89 65 95 Q45 98 38 108 L42 101 Q36 107 32 114 M69 118 Q68 92 97 92 Q79 97 76 109 L77 103 Q72 107 69 118 M128 99 Q140 87 157 101 Q143 94 128 99",
        "ff9c5d",
    )
    p(
        "M45 81 C50 96 78 110 111 96 L105 100 Q141 86 158 101 Q151 67 113 66Z",
        "74161a",
        0.72,
    )
    # Heavy fore cuff falls forward, hock pile slips back toward the heel.
    if front:
        p(
            "M27 39 Q53 74 112 46 Q144 24 164 43 L161 45 Q184 65 164 88 L166 80 Q159 94 134 89 L143 94 Q114 90 100 98 L103 94 Q73 112 44 100 L54 99 Q13 95 19 65 L26 72 Q19 57 27 39Z",
            (87, 70, 97, 44, "fff8e1", "ca7e63"),
            1,
            4.6,
        )
        p(
            "M29 50 Q67 79 119 48 Q103 63 99 81 L104 74 Q97 98 59 97 L72 94 Q42 99 28 80 L43 86 Q25 71 29 50 M117 71 Q128 43 151 45 Q166 48 169 70 L160 61 Q163 73 151 78 Q127 59 117 71",
            "fff1d7",
        )
        p(
            "M37 60 Q67 79 107 59 Q97 67 91 77 L94 70 Q85 91 54 90 L66 84 Q48 84 37 60 M124 59 Q151 31 162 64 L151 56 Q153 62 150 68 Q143 53 124 59",
            "fffdf0",
        )
        p(
            "M106 91 Q121 68 139 81 Q126 79 120 86 L129 84 Q114 85 106 91 M27 77 Q36 95 60 97 Q32 97 27 77",
            "df9b7c",
        )
    else:
        p(
            "M34 40 Q93 77 145 43 Q159 45 161 64 L167 57 Q173 79 154 90 L161 90 Q139 100 111 92 L120 98 Q81 99 60 90 L66 96 Q40 95 26 79 L27 85 Q13 64 34 40Z",
            (64, 59, 82, 46, "fff7df", "d2886a"),
            1,
            4.6,
        )
        p(
            "M31 50 Q65 75 111 59 Q98 81 134 89 Q95 96 74 85 L85 93 Q59 91 49 75 L56 88 Q23 76 31 50 M119 60 Q134 58 147 50 Q161 64 143 77 Q129 76 119 60",
            "fff1da",
        )
        p(
            "M38 59 Q69 74 98 65 Q81 77 91 83 Q76 85 60 74 L69 81 Q46 80 38 59 M129 61 Q147 52 147 58 L142 69Z",
            "fffdef",
        )
    tex = np.asarray(d.image.convert("RGBa"))
    m = tex[:, :, 3] >= 128
    col = np.flatnonzero(m.any(axis=0))
    row = m.shape[0] - 1 - m[::-1, col].argmax(axis=0)
    return tex, col / 2 - 96, row / 2 - 148


def trunk(img, p):
    x, y = p.hip
    c, d = p.chest
    yaw = p.turn
    foreshorten = max(0, 1 - yaw)
    # Let the rear dome turn out of view while the chest comes towards us.
    left = x - 81 - 33 * foreshorten
    right = c + 54 + 65 * foreshorten
    span = c - x

    def map_coat(a, b):
        u = (a - left) / (right - left)
        k = np.clip((a - x) / span, 0, 1)
        k = k + 0.32 * k * (1 - k) * (2 * k - 1)
        depth = b - y - (d - y) * k
        z = np.clip((depth + 87) / 202, 0, 1)
        flank = np.sin(np.pi * u)
        v = (depth + 10 * flank) * (1.08 + 0.09 * p.load) + 154
        v -= z * p.hem * flank
        return 454 * u - foreshorten * 58 * u * (1 - u) + z * 0.46 * p.hem, v

    paint.splat(
        img,
        body53.mantle(),
        (left - 46, min(y, d) - 182, right + 50, max(y, d) + 163),
        map_coat,
    )


def legs(img, p, i):
    foot, lift = p.feet[i]
    front = i % 2 == 1
    side = min(p.turn, 1)
    near = i >= 2
    phase = p.phase[i]
    size = (0.84, 0.89, 0.94, 1.0)[i]
    depth = (1 - side) * (0.04 if front else -0.04)
    size += depth
    shade = np.ones(3) if near else np.array((0.83, 0.74, 0.74))
    if i != 3:
        # The approaching forepaw casts a soft occlusion on crossed feet.
        offset = p.feet[3][0] - np.asarray(foot)
        overlap = np.exp(-((offset[0] / 117) ** 2 + (offset[1] / 119) ** 2))
        shade -= overlap * np.array((0.20, 0.24, 0.20))
    reach = lift * np.sin(phase * np.pi)
    # Curl first, splay before landing. The raised testing paw rolls outward.
    theta = (
        lift * ((phase - 0.46) * 1.95 + (0.14 if front else -0.21)) * (0.5 + 0.5 * side)
    )
    if i == 3 and 224 <= p.t <= 261:
        # Show the toe faces in the reach, then return knuckles first.
        theta = lift * np.interp(
            phase,
            [0, 0.16, 0.30, 0.53, 0.62, 0.83, 1],
            [-0.18, -0.27, 0.28, 1.08, 1.04, 0.21, 0],
        )
    elif 304 <= p.t < 342:
        if front:
            theta = lift * np.interp(
                phase,
                [0, 0.25, 0.48, 0.65, 0.82, 1],
                [-0.52, -0.46, 0.08, 0.43, 0.25, 0],
            )
        else:
            theta = lift * np.interp(
                phase,
                [0, 0.22, 0.45, 0.68, 0.88, 1],
                [-0.49, -0.79, -0.64, -0.28, 0.12, 0],
            )
    c, s = np.cos(theta), np.sin(theta)
    weight = (1 - lift) * p.load
    w = size * (1 + 0.102 * weight - 0.085 * lift)
    h = size * (1 - 0.117 * weight + 0.045 * lift)
    tex, tx, ty = paw(front)
    floor = (ty * h * c - tx * w * s).max()
    origin = foot - np.array((0, floor - 0.55))
    wrist = origin - np.array((s, c)) * h * 79
    # The shoulder blade travels on the rib cage; the two sides open to camera.
    root = np.array(p.chest if front else p.hip, float)
    root[0] += side * (41, 21, 0, -35)[i] + (1 - side) * (71, 75, -19, -65)[i]
    root[0] += (foot[0] - root[0]) * (0.17 if front else 0.1)
    root[1] -= 12 + 10 * weight + 15 * reach
    # Keep the joint hidden in the chest even when the paw rises above it.
    # Fold the upper limb into the rib cage instead of crushing the gold bands.
    clearance = (76, 90, 92, 107)[i]
    root[1] -= np.logaddexp(0, (clearance - wrist[1] + root[1]) / 11) * 11
    axis = wrist - root
    length = max(1.0, np.linalg.norm(axis))
    dx, dy = axis / length
    bend = np.clip((188 - length) / 120, 0, 1)
    flex = (bend + 0.4 * lift) * (0.52 + 0.48 * side)

    def arm(a, b):
        along = (a - root[0]) * dx + (b - root[1]) * dy
        t = along / length
        k = np.clip(t, 0, 1)
        cross = (a - root[0]) * dy - (b - root[1]) * dx
        arch = np.sin(k * np.pi)
        if front:
            bow = -(10 + 14 * flex) * arch**2
        else:
            bow = (8 + 9 * flex) * arch**2 + (13 + 4 * flex) * arch * np.sin(
                2 * np.pi * k
            )
        width = size * (1.04 + 0.045 * bend - 0.19 * k)
        return 100 + (cross - bow) / width, 48 + 170 * t

    lo = np.minimum(root, wrist) - 146
    hi = np.maximum(root, wrist) + 146
    paint.splat(img, body53.sleeve(front), (*lo, *hi), arm, shade)

    def pad(a, b):
        x, y = a - origin[0], b - origin[1]
        v = (x * s + y * c) / h
        u = (x * c - y * s) / w
        return 96 + u + (0.24 * side + 0.06 * lift) * np.clip(v + 42, -50, 0), 148 + v

    paint.splat(img, tex, (*origin - 167, *origin + 167), pad, shade)
