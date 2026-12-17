"""Route II. Respace a measured 3-D gait; change to a planted quarter-turn and a reaching wave."""

import sys
from math import cos, radians, sin
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "v30"))
from rig.motion import curve

G = np.genfromtxt(ROOT / "guide.csv", delimiter=",", names=True)
# fmt: off
# root x, pelvis height, spine x, elevation of chest, depth roll, chest and belt yaw to viewer
SETTLE=[(55,412,56,2,0,1,3,-6),(60,425,58,1,0,1,0,0),
 (65,437,60,2,0,1,-4,6),(69,446,57.7,3,0,1,-1,9),(72,452,55.6,4,-1,0,5,10),
 (78,462,58,3,0,0,21,14),(84,466,56,2,-.4,-2,32,23),(89,464,55,2,-1,-2,39,29),
 (96,462,58.4,0,0,-1,43,31),(102,461,57,1,-.7,-.3,39,30),
 (108,459,54,4,-1,1,33,27),(114,463,56,4,0,2,38,29),(122,465,60,2,1,3,44,31),
 (128,466,59,1,0,2,45,32),(135,464,57,2,-.6,1,40,30),(142,465,59,1,.5,2,43,32),
 (148,465,58,1,0,2,44,32),(155,463,56,3,-1,1,39,32),(162,460,55,3,-1,0,37,30),
 (169,461,58.4,1,.3,-1,39,30),(179,462,58,1.4,0,-1,39,30)]
# End of walking observation. L foot finishes in front; R shortens its recovery and opens.
PLANT={'L':[(54,118,12,0),(56,119,16,0),(59,120,34,0),(61,126,48,2),(64,143,30,4),(67,170,2,3),(69,190,-13,1),(70,195,-12,0),(73,195,0,0)],
 'R':[(55,151,-10,0),(59,151,0,0),(66,151,0,0),(70,151,9,0),(73,152,22,0),(76,159,26,2),(80,171,9,3),(83,175,-4,1),(84,176,-3,0),(86,176,0,0)]}
# Forearm elevation is in world space, depth toward viewer positive. The elbow leads, wrist drifts back after the apex.
REACH=[(52,78,44,-6,-4),(58,70,42,-6,-5),(64,95,68,-7,-8),(69,112,89,-8,-5),(74,115,92,-13,-6),(81,83,65,-17,-8),(88,73,59,-22,-8),(96,76,63,-21,-8),(103,70,54,-23,0),
 (108,92,46,-20,11),(111,87,28,-15,15),(115,68,-10,-7,25),(119,45,-47,2,21),(124,32,-67,10,11),
 (128,28,-52,12,8),(133,31,-65,8,12),(138,30,-52,11,9),(144,35,-64,8,10),(149,42,-67,3,16),
 (154,55,-44,-5,24),(159,70,12,-12,18),(164,71,51,-22,6),(169,70,57,-19,-5),(175,74,63,-18,-3),(179,71,60,-18,-4)]
FREE=[(53,115,89,12,2),(57,118,91,10,4),(64,91,70,13,5),(70,71,46,15,5),(76,80,58,16,4),(84,114,94,19,10),(91,115,91,24,9),(100,114,90,19,8),(107,106,88,21,2),(115,115,96,26,4),(124,119,95,24,3),(131,112,88,21,4),(140,115,86,25,0),(149,112,86,19,0),(161,104,78,27,16),(170,120,96,23,4),(179,119,94,20,6)]
LOOK=[(0,8,1,0,1),(60,8,1,0,0),(66,8,0,1,-2),(70,7,0,1,-3),(77,4,0,2,-5),(82,3,1,1,-2),(88,3,1,1,1),(95,4,1,1,-2),(103,4,1,1,-2),(110,4,1,1,3),(121,3,1,1,-5),(131,3,1,1,-3),(141,3,1,1,-5),(152,4,1,1,-2),(162,4,1,1,2),(172,4,1,1,-2),(179,4,1,1,-1)]
MOOD=[(0,'rest'),(67,'curious'),(88,'surprise'),(105,'warm'),(118,'happy'),(132,'laugh'),(145,'happy'),(160,'warm')]
PALMS=[(0,'rest'),(104,'half'),(108,'lift'),(113,'droop'),(115,'level'),(117,'rise'),(118,'slant'),(119,'edge'),(120,'side'),(121,'root'),(122,'turn'),(123,'wave'),(126,'nudge'),(128,'out'),(130,'nudge'),(131,'wave'),(132,'sway'),(133,'in'),(135,'sway'),(136,'wave'),(137,'nudge'),(138,'out'),(140,'nudge'),(141,'wave'),(142,'sway'),(144,'in'),(146,'sway'),(148,'wave'),(150,'turn'),(151,'root'),(152,'side'),(153,'edge'),(154,'slant'),(155,'rise'),(157,'level'),(159,'droop'),(161,'lift'),(164,'half'),(168,'rest')]
# fmt: on


def blend(a, b, w):
    return np.asarray(a) * (1 - w) + np.asarray(b) * w


def ease(f, start, end):
    t = min(1, max(0, (f - start) / (end - start)))
    return t * t * (3 - 2 * t)


def direction(angle, depth):
    a, b = map(radians, (angle, depth))
    return np.array([cos(a) * cos(b), sin(b), -sin(a) * cos(b)])


def project(p):
    x, y, z = p
    return np.array([x, 369.5 - z + 0.135 * y])


def unit(v):
    return v / np.linalg.norm(v)


def xy(v):
    return tuple(map(round, v))


def pose(f):
    sample = np.interp(f, [0, 14, 28, 42, 56, 65], [0, 62, 128, 195, 260, 301])
    g = {k: np.interp(sample, G["sample"], G[k]) for k in G.dtype.names}
    stop = ease(f, 55, 65)
    x, z, lean, air, roll, twist, belt = blend(
        [
            275 + g["advance"],
            57.4 + g["rise"] * 1.55,
            3.0 + g["lean"],
            0,
            g["roll"] - 1.1,
            g["chest"],
            g["pelvis"],
        ],
        curve(SETTLE, f),
        stop,
    )
    center = np.array([x, 0, z])
    chest = center + [lean, g["sway"] * (1 - stop), 39 + air]
    yaw, gaze, up, tilt = map(round, curve(LOOK, f))
    top = chest + [lean * 0.32 + 1.1, 0, 10.4 - 0.09 * (z - 58)]
    p = {
        "frame": f,
        "hip": project(center),
        "chest": project(chest),
        "head": project(top),
        "yaw": yaw,
        "tilt": tilt,
        "gaze": gaze,
        "up": up,
        "twist": twist,
        "belt": belt,
    }
    for sign, side in [(-1, "R"), (1, "L")]:

        def cross(a, sign=sign):
            return np.array([sin(radians(a)), -cos(radians(a)), 0]) * sign

        hip = center + cross(belt) * 15 + [0, 0, -sign * 0.45 * roll]
        shoulder = chest + cross(twist) * 16 + [0, 0, sign * roll]
        fl, al, dl, el = curve(FREE if sign < 0 else REACH, f)
        e = shoulder
        for seg, angle, depth, l in [("upper", fl, dl, 21), ("lower", al, el, 20.4)]:
            v = np.array([g[side + seg + k] for k in "XYZ"])
            v[0] *= 1.6 if seg == "upper" else 0.78
            v[1] = v[1] * 0.63 - 0.08 * sign
            if seg == "upper":
                v[0] -= 0.27
            else:
                v[0] = v[0] * 0.79 - 0.05
            e = e + unit(blend(unit(v), direction(angle, depth), ease(f, 52, 61))) * l
            p[side + ("elbow" if seg == "upper" else "wrist")] = project(e)
        p[side + "shoulder"] = project(shoulder)
        p[side + "hip"] = project(hip)
        px, angle, gap = blend(
            [
                g[side + "foot"],
                np.clip(g[side + "angle"] * 0.78, -22, 55),
                g[side + "gap"] * 1.45,
            ],
            curve(PLANT[side], f),
            ease(f, 54, 58),
        )
        for a, b, at in (
            [(0, 13, 14.6), (28, 41, 82), (56, 71, 151)]
            if sign < 0
            else [(14, 27, 49), (42, 55, 118)]
        ):
            if a <= f <= b:
                px, gap = at, 0
        for lo, hi in (
            [(14, 27), (42, 55), (72, 83)]
            if side == "R"
            else [(0, 13), (28, 41), (56, 69)]
        ):
            if lo <= f <= hi:
                gap = max(gap, min(6.7, (hi + 1 - f) * 1.5, (f - lo + 1) * 1.3))
        if abs(angle) < 3:
            angle = 0

        ground = 371 if sign < 0 else 368
        pitch = radians(angle)
        # Roll about the heel at initial contact and the ball before lift-off.
        pivot = -6 if angle < 0 else 10
        o = np.array([275 + px + pivot, ground - gap])
        ank = o + np.array(
            [-pivot * cos(pitch) + 8 * sin(pitch), -pivot * sin(pitch) - 8 * cos(pitch)]
        )
        H = project(hip)
        v = ank - H
        d = np.linalg.norm(v)
        normal = np.array([v[1], -v[0]]) / d
        # Set the plane of the knee from the measured tibial direction. Foreshorten when facing the camera.
        bend = max(0, 25.15**2 - (d * 0.5) ** 2) ** 0.5
        knee = H + 0.50 * v + normal * bend * max(0.1, 1 - abs(belt) / 33)
        observed = ank + np.array([g[side + "shinX"], -g[side + "shinZ"]]) * 25
        p[side + "knee"] = blend(knee, observed, 0.16 * (1 - stop))
        p[side + "ank"] = ank
        p[side + "sole"] = (o, pitch, pivot, ground, ground - round(ground - gap))
    return p
