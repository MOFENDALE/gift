"""A · 30Hz，240×256。XY 原点在画布左上，角度从向右顺时针。"""

import itertools
from bisect import bisect_right
from math import cos, dist, floor, radians, sin

N = 165

# fmt: off
# 髋的水平移、沉；腹与胸相对髋前探；左肩升量；胸转；颈伸、点头。
BODY = [
 (0,0,0,0,0,0,4,0,0), (12,0,0,0,0,0,4,0,0),
 (21,0,0,0,0,0,4,0,0), (25,0,0,0,0,0,4,-1,-1),
 (31,-1,1,0,1,0,4.5,-2,-3),(39,0,2,1,4,0,6,0,1),
 (46,2,2,1,4,0,6,1,4),(53,1,1,1,2,0,6,-1,1),
 (56,0,0,1,2,0,6,-2,-2),(62,2,3,2,6,0,6,0,3),
 (66,3,4,2,7,0,6,1,5),(70,2,5,2,6,0,6,1,3),
 (74,1,6,1,3,1,5.8,0,1),(81,3,2,1,4,3,5,-1,-3),
 (87,4,0,1,5,4,5,-2,-4),(93,4,1,1,5,3,5,0,-2),
 (98,3,3,2,6,2,5,0,2),(105,4,1,1,4,3,5,-1,-2),
 (112,3,3,2,6,2,5,0,2),(119,4,1,1,5,3,5,-1,-1),
 (125,3,2,1,4,2,5,0,0),(133,1,4,1,3,0,6,1,3),
 (139,0,3,1,2,0,6,0,1),(146,1,1,1,3,0,6,-1,-1),
 (155,2,2,1,4,0,6,0,1),(164,2,2,1,4,0,6,0,1)]
# 真人手背过脸会挡眼，远手摆幅缩在身外。肘先领，手腕后追，第二圈略小。
WAVE = [(0,64,59),(20,64,59),(33,63,59),(46,64,65),(54,59,61),
 (65,66,64),(69,68,66),(73,61,65),(76,51,55),(79,37,32),
 (82,26,1),(85,20,-29),(88,17,-51),(91,17,-56),
 (97,22,-79),(104,17,-54),(111,21,-76),(117,18,-57),
 (121,19,-64),(124,21,-60),(127,26,-47),(131,40,-10),
 (134,53,21),(138,57,57),(142,61,62),(148,61,63),(155,62,65),(164,62,65)]
OTHER = [(0,129,110),(21,129,110),(33,128,116),(44,137,120),(53,132,115),
 (60,137,125),(66,144,119),(70,146,108),(74,145,105),(80,144,121),(86,138,129),(91,138,122),(99,144,123),
 (106,138,122),(114,142,123),(122,137,121),(135,132,119),(143,132,116),
 (151,139,119),(160,138,119)]
# 视线、表情、手指轮廓是离散曝光，不把手位图随前臂旋转。
EYES = [(0,4,-1,0),(21,4,0,0),(22,4,2,0),(25,5,2,0),(28,6,1,0),(31,7,1,0),
 (38,7,1,-1),(47,7,2,0),(56,7,2,1),(61,7,1,0),(73,6,2,0),
 (82,5,2,0),(106,5,2,1),(120,5,2,0),(128,6,2,0),(142,6,1,-1),(148,6,2,0)]
MOOD = [(0,'rest'),(25,'focus'),(30,'curious'),(53,'focus'),(57,'surprise'),(69,'warm'),(80,'happy'),(91,'laugh'),(99,'happy'),(111,'laugh'),(118,'happy'),(129,'warm'),(143,'curious'),(151,'warm')]
BLINK = [(0,0),(12,1),(13,3),(15,2),(16,0),(49,1),(50,3),(52,1),(53,0),
 (90,1),(91,0),(99,1),(100,0),(110,1),(111,0),(118,1),(119,0),(135,1),(136,3),(138,2),(139,0)]
PALM = [(0,'rest'),(75,'half'),(77,'lift'),(79,'droop'),(80,'level'),(81,'fall'),(83,'rise'),(85,'slant'),
 (87,'edge'),(88,'side'),(89,'root'),(90,'turn'),(91,'wave'),(92,'nudge'),(93,'out'),
 (94,'nudge'),(95,'wave'),(96,'sway'),(97,'in'),(99,'sway'),(100,'wave'),
 (102,'nudge'),(104,'out'),(106,'nudge'),(107,'wave'),(109,'sway'),(111,'in'),
 (113,'sway'),(114,'wave'),(116,'nudge'),(117,'out'),(119,'nudge'),(120,'wave'),
 (123,'turn'),(125,'root'),(126,'side'),(127,'edge'),(129,'slant'),(131,'rise'),
 (133,'fall'),(135,'droop'),(136,'lift'),(138,'half'),(141,'rest')]
QUIET = [(0,'far'),(34,'loose'),(56,'fist'),(73,'loose'),(85,'far'),(128,'loose'),(149,'far')]
# fmt: on


def index(keys, f):
    return max(0, bisect_right(keys, f, key=lambda r: r[0]) - 1)


def hold(keys, f):
    return keys[index(keys, f)][1]


def curve(keys, f):
    """共享切线的分段三次曲线；反向停，等值区不来回鼓包。"""
    i = index(keys, f)
    if f <= 0 or i == len(keys) - 1:
        return keys[i][1:]
    a, p, q, b = (
        keys[max(0, i - 1)],
        keys[i],
        keys[i + 1],
        keys[min(len(keys) - 1, i + 2)],
    )
    h = q[0] - p[0]
    t = (f - p[0]) / h

    def at(k):
        def slope(x, y):
            return (y[k] - x[k]) / max(1, y[0] - x[0])

        def join(l, r):
            return 0 if l * r <= 0 else 2 * l * r / (l + r)

        s = slope(p, q)
        l = join(slope(a, p), s)
        r = join(s, slope(q, b))
        return p[k] + h * (
            t * t * (3 - 2 * t) * s + t * (1 - t) * ((1 - t) * l - t * r)
        )

    return tuple(map(at, range(1, len(p))))


def reach(origin, angle, length):
    x, y = origin
    a = radians(angle)
    return x + length * cos(a), y + length * sin(a)


def sequence():
    # 所有子节点吃未取整的父坐标，只在最终贴图界面落一次格。
    last = {}

    def pin(k, x):
        n = last.get(k)
        if n is None or abs(x - n) > 0.60:
            last[k] = floor(x + 0.5)
        return last[k]

    def point(name, p):
        return tuple(pin(name + i, v) for i, v in zip("XY", p))

    for keys in (BODY, WAVE, OTHER, EYES, MOOD, BLINK, PALM, QUIET):
        assert keys[0][0] == 0 and all(b[0] > a[0] for a, b in itertools.pairwise(keys))
    for f in range(N):
        dx, d, belly, lean, rise, twist, neck, tilt = curve(BODY, f)
        # 呼吸由胸与颈分配，鞋底不跟着走。
        air = curve(
            [(0, 0), (10, -1.25), (20, 0), (146, 0), (154, -0.6), (164, 0.3)], f
        )[0]
        hx = 120 + dx
        hy = 181 + d
        cx = hx + lean
        cy = hy - 42 + air + d * 0.12
        yaw, gaze, up = EYES[index(EYES, f)][1:]
        next_index = index(MOOD, f) + 1
        to = None
        mix = 0
        if next_index < len(MOOD):
            when, dest = MOOD[next_index]
            if 0 < when - f <= 3:
                to = dest
                mix = (4 + f - when) / 4
        lag = curve(BODY, f - 4)
        p = {
            "frame": f,
            "hip": point("hip", (hx, hy)),
            "waist": point("waist", (hx + belly, hy - 26)),
            "chest": point("chest", (cx, cy)),
            "head": point("head", (cx + lean * 0.28, cy + neck - 9)),
            "turn": pin("turn", twist),
            "yaw": yaw,
            "gaze": gaze,
            "up": up,
            "tilt": pin("tilt", tilt),
            "swing": pin(
                "swing", max(-3, min(3, (lag[0] + lag[3] - dx - lean) * 0.62))
            ),
            "blink": hold(BLINK, f),
            "mood": hold(MOOD, f),
            "to": to,
            "mix": mix,
            "hand": hold(PALM, f),
            "idle": hold(QUIET, f),
            "hem": pin("hem", lag[0] - dx),
            "rise": pin("rise", rise),
        }
        for side, sign, keys in [("near", -1, OTHER), ("far", 1, WAVE)]:
            shoulder = (
                cx
                + 0.5
                + sign * (15.5 - 0.8 * (twist - 4))
                + (0.6 * rise if sign > 0 else 0),
                cy + (-rise if sign > 0 else 0.25 * rise) + (1 if sign > 0 else 0),
            )
            upper, lower = curve(keys, f)
            elbow = reach(shoulder, upper, 20)
            wrist = reach(elbow, lower, 19)
            foot = (120 + sign * 12, 239 if sign < 0 else 234)
            thigh = (hx + sign * 9, hy - sign)
            knee = (
                (thigh[0] + foot[0]) / 2 + 1.5 + d * 0.81,
                (thigh[1] + foot[1] - 9) / 2 - d * 0.25,
            )
            for label, v in [
                ("Shoulder", shoulder),
                ("Elbow", elbow),
                ("Wrist", wrist),
                ("Hip", thigh),
                ("Knee", knee),
                ("Foot", foot),
            ]:
                p[side + label] = point(side + label, v)
            s, e, w = (p[side + i] for i in ("Shoulder", "Elbow", "Wrist"))
            assert abs(dist(s, e) - 20) < 1.7 and abs(dist(e, w) - 19) < 1.7
        yield p
