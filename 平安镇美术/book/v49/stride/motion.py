"""Orthographic ground rig. +Z towards camera, radial spin about a moving pivot."""

from functools import lru_cache
from math import cos, pi, radians, sin
from types import SimpleNamespace

import numpy as np
from score import at, beat, smooth


def fw(deg):
    t = radians(deg)
    return np.array([sin(t), cos(t)])


def floor(v):
    return 905 + 0.171 * v[1]


def point(v, h):
    return np.array([v[0], floor(v) - h])


# frame, heading at waist, spine half-bend, XZ of orbit centre, radius,
# sink of chest and pelvis, in pixels
# fmt: off
TURN=[
(0,59,4,932,-12,120,0,0),
(16,59,4,932,-12,120,4,3),
(28,57,11,921,-9,117,-9,0),
(38,47,23,899,-5,126,14,8),
(51,21,30,876,6,146,27,14),
(61,-6,31,866,12,160,3,12),
(78,-55,30,873,18,172,11,4),
(100,-126,18,911,21,181,6,12),
(112,-166,10,938,20,182,4,6),
(118,-186,15,951,20,184,10,4),
(137,-247,32,971,31,171,9,10),
(150,-282,28,975,43,160,16,14),
(157,-295,25,972,42,148,42,42),
(164,-309,28,953,65,134,-6,6),
(172,-332,34,900,118,135,68,6),
(178,-342,31,884,124,128,98,19),
(188,-343,28,880,120,124,79,36),
(201,-340,26,890,105,120,46,27),
(213,-326,19,908,68,117,11,22),
(228,-312,8,926,30,116,-9,2),
(244,-309,6,927,22,115,7,3),
(259,-309,6,927,22,115,-3,1),
(269,-309,6,927,22,115,0,0)]
# frame, gaze heading, tilt, down, ear, smile
LOOK=[
(0,52,1,1,0,.57),(12,53,1,2,0,.53),(19,49,4,0,11,.44),
(27,37,8,-18,-5,.13),(34,15,4,0,2,.08),(40,0,0,6,3,.12),
(49,-32,-7,19,6,.24),(56,-48,-12,26,10,.3),
(70,-88,-8,12,-4,.41),(86,-136,-4,-4,-8,.48),
(101,-180,1,-6,0,.5),(119,-240,6,-5,-5,.5),
(136,-279,6,5,-9,.44),(150,-303,9,16,5,.18),
(157,-315,6,12,11,.21),(164,-342,2,-13,-7,.72),
(172,-369,-9,10,-14,.9),(178,-384,-16,29,15,.16),
(184,-381,-14,23,5,.06),(194,-371,-4,17,-3,.02),
(205,-398,-12,4,15,.06),(212,-399,-15,-8,7,.04),
(218,-391,-9,-4,0,.12),(234,-343,12,0,4,.28),
(245,-333,5,6,11,.89),(254,-331,4,-3,-4,.97),
(269,-330,1,0,0,.73)]
# fmt: on
@lru_cache(None)
def trunk(f):
    a, b, x, z, r, dc, dh = at(f, *TURN)
    run = beat(f, 37, 64, 146, 156)
    m = np.array([x, z]) + r * fw(a + 90)
    v = fw(a) * 172
    dc += run * 10 * cos((f - 44) * pi / 3.5)
    dh += run * 8 * cos((f - 42) * pi / 3.5)
    return ((m + v, a - b, dc), (m - v, a + b, dh))


def rest(f, i):
    pos, angle, _ = trunk(f)[i // 2]
    side = 1 - 2 * (i % 2)
    jump = beat(f, 158, 174, 193, 220)
    spread = 139 + 49 * jump if i < 2 else 128
    reach = 44 + 92 * jump if i < 2 else -34
    return pos + fw(angle + 90) * side * spread + fw(angle) * reach, angle + side * 6


# Alternating diagonal pairs in the turn, separate timing on the pounce.
def chart(i):
    reverse = i in (1, 2)
    timing = [(29, 39), (46, 53)] if reverse else [(39, 46)]
    for t in range(60 if reverse else 53, 151, 14):
        timing.append((t, t + 7))
    timing += (
        [(157, 172), (197, 211), (220, 231)],
        [(161, 175), (193, 206), (210, 223)],
        [(152, 159), (173, 184), (206, 218)],
        [(159, 168), (179, 192), (223, 234)],
    )[i]
    return timing


@lru_cache(None)
def steps(i):
    moves = chart(i)
    result = []
    for j, (a, b) in enumerate(moves):
        t = (b + moves[j + 1][0]) / 2 if j + 1 < len(moves) else 245
        xy, yaw = rest(t, i)
        if i == 1 and b == 175:
            xy += (-105, 65)
        result.append((a, b, xy, yaw))
    return result


def limb(f, i):
    xy, yaw = rest(0, i)
    for a, b, dest, rot in steps(i):
        if f >= b:
            xy, yaw = dest, rot
            continue
        if f <= a:
            break
        u = (f - a) / (b - a)
        arch = sin(pi * u)
        t = smooth(u - 0.05 * arch)
        high = 132 if i < 2 and 157 <= a <= 161 else 63 if i % 2 == 0 else 49
        mid = xy * (1 - t) + dest * t
        angle = yaw * (1 - t) + rot * t
        # follow the arc rather than the chord of an outside step
        mid += fw(angle + 90) * arch**2 * (29 if i % 2 == 0 else -12)
        return mid, angle, high * arch**1.3, arch * (24 * cos(pi * u) - 5)
    return xy, yaw, 0, 0


@lru_cache(270)
def pose(f):
    if not 0 <= f < 270:
        raise ValueError(f)
    (c, ca, dc), (h, ha, dh) = trunk(f)
    a, roll, down, ear, smile = at(f, *LOOK)
    head = c + fw(a) * 75 + fw(ca) * 33
    low = beat(f, 159, 175, 190, 212)
    head[0] += 44 * low
    down -= low * 52
    blink = max(
        beat(f, *k)
        for k in (
            (8, 10, 11, 14),
            (169, 175, 181, 187),
            (222, 224, 225, 228),
            (239, 244, 252, 258),
        )
    )
    gx, gy = at(
        f,
        (0, 0.14, 0.04),
        (15, 0.1, 0.04),
        (20, -0.93, 0.38),
        (45, -1, 0.63),
        (72, -0.65, 0.42),
        (101, 0, 0),
        (126, 0.92, 0.65),
        (146, 0.18, 0.7),
        (154, -0.93, 0.75),
        (169, -0.7, 0.94),
        (183, -0.35, 0.95),
        (191, -0.12, 0.95),
        (197, -1, 0.24),
        (214, -0.93, 0.03),
        (229, 0, 0),
        (269, 0.09, 0.02),
    )
    return SimpleNamespace(
        f=f,
        x=float(head[0]),
        y=float(floor(head) - 456 + dc + down),
        s=1.0,
        yaw=(a + 180) % 360 - 180 if a != -180 else 180.0,
        roll=roll,
        ear=ear,
        smile=smile,
        gx=gx,
        gy=gy,
        blink=blink,
        chest=c,
        hip=h,
        ca=ca,
        ha=ha,
        dc=dc,
        dh=dh,
        feet=tuple(limb(f, i) for i in range(4)),
    )


def tail(p):
    # projected plume from the rump ring. Change depth on the back half turn.
    start = point(p.hip - 122 * fw(p.ha), 252 - p.dh)
    side = beat(p.f, 82, 92, 95, 107) - beat(p.f, 137, 148, 152, 157)
    start[0] += 73 * side
    dx, dy = at(
        p.f,
        (0, -158, -148),
        (10, -193, -78),
        (21, -138, -184),
        (32, -221, -102),
        (44, -289, 12),
        (52, -294, 89),
        (63, -128, 95),
        (76, 118, -5),
        (89, 197, -88),
        (100, 202, -153),
        (114, 72, -174),
        (123, -111, -152),
        (136, -220, -24),
        (149, -219, 97),
        (156, -182, 111),
        (163, -143, 164),
        (168, -120, 199),
        (171, -231, 153),
        (176, -296, 58),
        (183, -308, -47),
        (192, -236, -156),
        (202, -282, -66),
        (210, -278, -22),
        (216, -254, -118),
        (227, -140, -179),
        (243, -195, -89),
        (258, -163, -157),
        (269, -174, -130),
    )
    return start, start + [dx - 65 * side, dy]


def bones(p, i):
    v, yaw, lift, _pitch = p.feet[i]
    center, a, d = trunk(p.f)[i // 2]
    side = 1 - 2 * (i % 2)
    joint = center + fw(a + 90) * side * (118 if i < 2 else 107)
    top = point(joint, 281 - d if i < 2 else 263 - d)
    bottom = point(v, lift)
    sign = 1 if i < 2 else -1
    wrist = bottom - [sin(radians(yaw)) * sign * (24 + lift * 0.15), 75]
    mid = (top + wrist) * 0.5 - fw(a)[0] * sign * np.array(
        [41 + lift * 0.24 + d * 0.45, 0]
    )
    return top, mid, wrist, bottom
