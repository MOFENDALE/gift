"""Four independent footprint clocks. Units are in the projected 1280 × 720 stage."""

from copy import deepcopy
from functools import lru_cache

import numpy as np
from scipy.interpolate import PchipInterpolator

from driver import stand

BASE = stand()
# Facing in eighth turns, distance, horizontal offset and ground perspective.
STATES = {
    "left": (2, 0.84, -95, 6),
    "stand": (1, 1, 0, 0),
    "front": (0, 1, 0, 0),
    "right": (2, 0.84, -95, 6),
    "east": (2, 0.84, 201, 6),
    "away": (4, 0.64, 31, -21),
    "distant": (2, 0.64, 31, -21),
    "far": (0, 0.64, 31, -21),
}
ROUTES = {
    "lantern": (108, "left", "left"),
    "meet": (51, "stand", "front"),
    "home": (54, "front", "stand"),
    "right": (69, "front", "right"),
    "center": (63, "right", "front"),
    "run": (45, "right", "east"),
    "walk": (82, "right", "east"),
    "brake": (70, "east", "front"),
    "away": (120, "right", "away"),
    "back": (96, "away", "distant"),
    "seek": (62, "distant", "far"),
    "approach": (102, "far", "front"),
    "quiet": (243, "front", "front"),
    "watch": (186, "front", "front"),
    "sniff": (84, "front", "front"),
    "hello": (66, "front", "front"),
    "nose": (49, "front", "front"),
    "petface": (72, "front", "front"),
    "hop": (57, "front", "front"),
}
LEFT = {
    "turn": "right",
    "square": "center",
    "dash": "run",
    "passby": "walk",
    "halt": "brake",
}
LSTATE = {"right": "left", "east": "west", "front": "front"}
clips = ROUTES | {
    k: (ROUTES[v][0], *[LSTATE[x] for x in ROUTES[v][1:]]) for k, v in LEFT.items()
}

# Local axes at a full step. Clockwise from the viewer. Far hind, fore, near hind, fore.
SHAPE = np.array(
    [
        [638, 406, 642, 445, 640, 297, 732, 566, 726, 643, 548, 566, 554, 643],
        [403, 433, 651, 445, 698, 301, 533, 604, 761, 597, 389, 635, 661, 643],
        [440, 433, 743, 445, 852, 301, 484, 601, 769, 601, 408, 639, 713, 639],
        [528, 450, 744, 412, 798, 269, 610, 634, 803, 560, 460, 649, 692, 598],
        [640, 458, 640, 391, 640, 257, 722, 645, 710, 569, 558, 645, 570, 569],
    ]
)
shape = PchipInterpolator(np.arange(5), SHAPE)


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def bell(t, a, b, c):
    return ease((t - a) / (b - a)) * ease((c - t) / (c - b))


def project(p, pt):
    return (np.array(pt) - [640, 360]) * p.scale + [640 + p.dx, 360 + p.dy]


def local(p, pt):
    return (pt - [640 + p.dx, 360 + p.dy]) / p.scale + [640, 360]


def swings(key, n):
    slots = [[] for _ in range(4)]
    if key == "hop":
        for i, (a, b) in enumerate([(20, 37), (16, 32), (21, 36), (14, 31)]):
            slots[i].append((a, b))
    elif key == "lantern":
        for i, a in zip(
            (1, 2, 3, 0, 1, 3, 0, 1, 2, 3), (6, 13, 21, 28, 35, 59, 66, 75, 82, 89)
        ):
            slots[i].append((a, a + 11))
    elif key == "run":
        for j in range(5):
            a = 2 + 7 * j
            slots[3 if j % 2 == 0 else 1].append((a, a + 9))
            slots[0 if j % 2 == 0 else 2].append((a + 1, a + 10))
    elif key == "walk" or key == "approach":
        for j in range(10 if key == "walk" else 12):
            a = 3 + j * 7
            slots[(0, 1, 2, 3)[j % 4]].append((a, a + 12))
    elif key in ("away", "back", "meet", "home", "right", "center", "brake", "seek"):
        count = 14 if key == "away" else 12 if key == "back" else 6 if n < 60 else 8
        order = (
            (3, 0, 1, 2) if key in ("meet", "right", "away", "seek") else (1, 2, 3, 0)
        )
        for j, a in enumerate(np.linspace(5, n - 18, count).round().astype(int)):
            slots[order[j % 4]].append((a, a + 10))
    return slots


@lru_cache(None)
def plan(key):
    n, start, end = ROUTES[key]
    a, b = (np.array(STATES[x], float) for x in (start, end))
    slots = swings(key, n)
    frames = []
    for f in range(n):
        p = deepcopy(BASE)
        p.yaw, p.scale, p.dx, p.dy = a + (b - a) * ease((f - 6) / (n - 15))
        h = a[0] + (b[0] - a[0]) * ease((f - 3) / (n - 21))
        pelvis = a[0] + (b[0] - a[0]) * ease((f - 10) / (n - 16))
        shoulder = a[0] + (b[0] - a[0]) * ease((f - 5) / (n - 16))
        if key == "lantern":
            p.yaw += 1.07 * bell(f, 7, 49, 100)
            h += 1.19 * bell(f, 3, 42, 93)
            pelvis += 1.08 * bell(f, 12, 55, 101)
            shoulder += 1.1 * bell(f, 6, 49, 98)
            p.dx += 87 * bell(f, 6, 50, 102)
            p.dy -= 12 * bell(f, 6, 50, 102)
            p.scale -= 0.081 * bell(f, 6, 50, 102)
        p.turn = min(p.yaw, 2)
        p.hip = shape(pelvis)[:2]
        p.chest = shape(shoulder)[2:4]
        p.face[:3] = [*shape(h)[4:6], h]
        if p.chest[0] <= p.hip[0] + 6 and p.yaw < 1:
            p.hip[0] = p.chest[0] - 6
        p.floors = shape(p.yaw)[6:].reshape(4, 2)
        p.contact = np.zeros((4, 2))
        p.airy = 0.0
        frames.append(p)
    for i, steps in enumerate(slots):
        # Lock a step to the world, even if depth changes during that support.
        for j, (a, b) in enumerate(
            zip([0] + [s[1] for s in steps], [s[0] for s in steps] + [n - 1])
        ):
            ref = frames[0 if not j else n - 1 if b == n - 1 else (a + b) // 2]
            foot = project(ref, ref.floors[i])
            for f in range(a, b + 1):
                p = frames[f]
                xy = local(p, foot)
                p.feet[i] = (xy, 0.0)
                p.ground[i] = xy[1]
                # The short terminal stance has to finish unloading before
                # the next clip takes over, with the toes still planted.
                release = min(5, b - a) if b == n - 1 else 5
                push = min(4, b - a) if a == 0 and key in ("run", "walk") else 4
                p.contact[i] = [
                    max(0, 1 - (b - f) / push) if b < n - 1 else 0,
                    max(0, 1 - (f - a) / release) if a > 0 else 0,
                ]
        for a, b in steps:
            lo, hi = [project(frames[t], frames[t].feet[i][0]) for t in [a, b]]
            for f in range(a + 1, b):
                p = frames[f]
                u = (f - a) / (b - a)
                lift = np.sin(u * np.pi) ** 1.2
                z = (
                    88
                    if key in ("run", "hop")
                    else 52
                    if key in ("walk", "approach")
                    else 45
                ) * lift
                xy = local(p, lo + (hi - lo) * ease(u))
                p.phase[i] = u
                p.ground[i] = xy[1]
                xy[1] -= z
                xy[0] += lift * (u - 0.56) * (-40 if key == "hop" else 37)
                p.feet[i] = (xy, lift)
    for f, p in enumerate(frames):
        wave = bell(f, 0, n * 0.41, n - 1)
        for i, (pt, lift) in enumerate(p.feet):
            side = 1 if i < 2 else -1
            joint = p.chest if i % 2 else p.hip
            joint[0] += side * (9 if i % 2 else 7) * lift
            joint[1] += (
                5 * lift + 7 * np.prod([p.contact[i, 1], 1 - p.contact[i, 1]]) * 4
            )
            p.hem += side * lift * (4 if i % 2 else -3)
        if slots[0] and key != "hop":
            p.face[3] += 2.8 * (p.feet[3][1] - p.feet[1][1])
            p.face[1] += 0.45 * (p.chest[1] - shape(p.yaw)[3])
        if p.chest[0] <= p.hip[0] + 4 and p.yaw < 1:
            p.hip[0] = p.chest[0] - 4
        if key == "run":
            for t in (4, 11, 18, 25, 32):
                p.chest[1] -= 23 * bell(f, t - 3, t + 2, t + 6)
                p.hip[1] -= 21 * bell(f, t - 2, t + 3, t + 7)
                p.face[1] -= 17 * bell(f, t - 2, t + 3, t + 7)
            p.face[3] += 5 * wave
        if key in ("brake", "halt", "center"):
            p.chest[1] += 24 * bell(f, 0, 10, 22)
            p.face[1] += 28 * bell(f, 0, 13, 26)
            p.hip[0] += 21 * bell(f, 0, 9, 21)
        if key == "hop":
            p.airy = max(0, 1 - ((f - 26) / 5.0) ** 2)
            for j, z in enumerate([p.chest, p.hip, p.face]):
                z[1] += (
                    41 * bell(f, 3, 13 + j, 20 + j)
                    + 36 * bell(f, 31 + j, 36 + j, 49 + j)
                    - 42 * bell(f, 15 + j, 24 + j, 34 + j)
                )
            for i, (q, lift) in enumerate(p.feet):
                q[1] -= 40 * p.airy
                q[0] += (-1 if i < 2 else 1) * lift * 26
            p.lid = bell(f, 32, 35, 40)
            p.mood = "impact"
        if key in ("quiet", "watch", "sniff", "hello", "nose", "petface"):
            expression(p, key, f, n)
        else:
            p.face[4] = (
                np.sign(STATES[end][0] - STATES[start][0])
                * bell(f, 0, 6, n - 10)
                * 0.65
            )
            p.ear += 9 * bell(f, 1, 6, 17) - 5 * bell(f, 10, 17, 28)
            if key != "hop":
                p.lid = bell(f, n - 16, n - 13, n - 8) * 0.86
        if slots[0]:
            p.load += max(v for _, v in p.contact) * 0.36
            p.fan = (
                np.array(
                    [
                        bell(f - j, 1, n * 0.34, n - 10)
                        - 0.55 * bell(f - j, n * 0.38, n * 0.66, n - 10)
                        for j in (0, 1, 3, 5, 8)
                    ]
                )
                * 0.78
            )
            p.wag = p.fan[0]
    return frames


def expression(p, key, t, n):
    look, ear, lean, low, eye, smile = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    if key == "quiet":
        # A faint intake underneath an almost stationary gaze. The second
        # exhalation takes longer and the head follows the shoulder late.
        p.chest[1] -= (
            6 * bell(t, 0, 29, 72)
            + 5 * bell(t, 83, 109, 165)
            + 7 * bell(t, 175, 205, 240)
        )
        p.chest[0] += 4 * bell(t, 21, 58, 137)
        p.hip[0] -= 4 * bell(t, 34, 65, 152)
        low = (
            -2.6 * bell(t, 6, 31, 76)
            + 3.2 * bell(t, 95, 132, 162)
            - 2.2 * bell(t, 182, 208, 242)
        )
        eye = (
            bell(t, 44, 47, 52) + bell(t, 136, 139, 145) + 0.7 * bell(t, 148, 150, 154)
        )
        look = 0.34 * bell(t, 69, 78, 111) - 0.48 * bell(t, 164, 172, 210)
        ear = -6 * bell(t, 62, 67, 73) + 3.5 * bell(t, 71, 75, 82)
        lean = 2.7 * bell(t, 168, 188, 225)
        p.face[6] -= 0.17 * bell(t, 74, 100, 158)
        p.face[5] = -0.2 * bell(t, 66, 74, 94)
    if key == "watch":
        look = -bell(t, 28, 41, 80) + 0.8 * bell(t, 86, 108, 163)
        ear = 12 * bell(t, 15, 21, 32) - 7 * bell(t, 76, 80, 90)
        lean = -6 * bell(t, 34, 56, 89) + 5 * bell(t, 109, 132, 170)
        eye = max(bell(t, 6, 9, 14), bell(t, 92, 94, 99), bell(t, 161, 164, 170))
        p.face[2] = -0.43 * bell(t, 32, 53, 86) + 0.38 * bell(t, 94, 119, 169)
        p.face[0] += p.face[2] * 18
        low = 8 * bell(t, 50, 62, 88) - 8 * bell(t, 92, 117, 144)
    if key == "sniff":
        low = (
            33 * bell(t, 5, 32, 72) - 5 * bell(t, 32, 41, 50) - 5 * bell(t, 47, 54, 60)
        )
        lean = 6 * bell(t, 18, 41, 70)
        eye = bell(t, 59, 62, 67)
        p.face[5] = 0.84 * bell(t, 1, 21, 58)
        p.face[6] -= 0.31 * bell(t, 7, 24, 64)
    if key == "hello":
        lean = 11 * bell(t, 3, 24, 52)
        low = -18 * bell(t, 4, 16, 49)
        ear = 15 * bell(t, 0, 7, 21)
        smile = bell(t, 20, 26, 37)
    if key == "nose":
        low = -19 * bell(t, 3, 10, 28) + 9 * bell(t, 17, 26, 42)
        ear = -13 * bell(t, 0, 6, 16)
        eye = bell(t, 1, 4, 8)
        p.face[6] -= 0.53 * bell(t, 3, 14, 39)
        lean = -7 * bell(t, 12, 21, 43)
    if key == "petface":
        smile = ease((t - 6) / 9) * ease((61 - t) / 12)
        lean = -8 * bell(t, 9, 30, 57)
        low = 25 * bell(t, 6, 26, 56)
        ear = -13 * bell(t, 2, 23, 59)
    p.lid = max(eye, smile)
    if smile:
        p.mood = "pet" if key == "petface" else "thanks"
    p.face[1] += low
    p.face[3] = lean
    p.face[4] = look * 0.83
    p.ear = ear
    p.chest[1] += low * 0.36 + 3 * bell(t, 0, n * 0.26, n * 0.59)
    p.hip[1] += low * 0.12
    p.hem += 2 * bell(t, 8, n * 0.53, n - 1)
    p.fan = np.array(
        [0.77 * bell(t - i, 3, n * 0.54, n - 12) for i in (0, 1, 3, 6, 10)]
    )


def pose(key, f):
    p = deepcopy(plan(LEFT.get(key, key))[f])
    p.sign = -1 if key in LEFT or key == "lantern" else 1
    if key == "lantern":
        p.ear += 13 * bell(f, 37, 44, 57)
        p.face[1] -= 16 * bell(f, 36, 50, 69)
        p.face[3] -= 6 * bell(f, 37, 47, 60)
        p.face[4] = 0.82 * bell(f, 0, 7, 30) - 0.9 * bell(f, 48, 56, 85)
    return p
