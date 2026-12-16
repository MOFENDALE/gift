"""24 格/秒。按接触点写曝光；所有坐标为最终逻辑粒，不用浮点根运动。"""

from PIL import Image

from he.timing import anchors, track
from lin.pose import render
from palm import hand
from stage import floor, lion, shadow


def change(f, keys):
    return next(val for t, val in reversed(keys) if t <= f)


def blink(f, *events):
    return max((1, 2, 2, 1)[f - t] if t <= f < t + 4 else 0 for t in events)


def idle(f):
    shift, drop, hem, ear, handx = track(
        f,
        [
            (0, 0, 2, 0, 0, 0),
            (13, 0, 0, 0, 0, 0),
            (21, 1, 1, -1, 0, 0),
            (30, 2, 2, -1, -1, 1),
            (38, 2, 1, 1, 1, 2),
            (47, 1, 0, 1, 0, 1),
            (57, 0, 1, 1, 0, 0),
            (66, -1, 2, 1, 1, -1),
            (75, -1, 1, 0, -1, -1),
            (82, 0, 0, -1, 0, 0),
            (94, 0, 2, 0, 0, 0),
        ],
    )
    return render(
        change(f, [(0, "three"), (31, "half"), (59, "three")]),
        "smile" if 36 <= f < 68 else "calm",
        shift=shift,
        drop=drop,
        hem=hem,
        swing=ear,
        blink=blink(f, 24, 72),
        lock=change(f, [(0, 0), (25, -1), (31, 1), (37, 0), (57, 1), (64, -1), (68, 0)]),
        gaze=-1 if 21 <= f < 32 else int(54 <= f <= 60),
        near=(
            (-20 + shift, 61 + drop),
            (-24 + shift, 96 + drop),
            (-25 + handx, 136 + drop),
            change(f, [(0, "relax"), (30, "curl"), (33, "rest"), (60, "curl"), (63, "relax")]),
        ),
    )


# 上臂带动，前臂越过水平再展开掌根。手放下时用另一条弧。
ARC = [
    (0, 19, 62, 30, 96, 32, 132),
    (18, 19, 62, 30, 96, 32, 132),
    (24, 21, 61, 36, 94, 47, 129),
    (28, 22, 60, 40, 92, 60, 122),
    (32, 22, 59, 43, 90, 72, 110),
    (35, 23, 58, 46, 87, 81, 94),
    (38, 22, 57, 47, 84, 80, 72),
    (41, 21, 57, 47, 81, 73, 55),
    (45, 20, 59, 46, 81, 61, 46),
    (50, 20, 59, 46, 81, 59, 45),
    (55, 20, 60, 47, 81, 63, 47),
    (61, 20, 60, 46, 81, 60, 46),
    (66, 20, 61, 46, 82, 61, 47),
    (70, 20, 61, 45, 85, 66, 54),
    (74, 20, 61, 44, 87, 74, 67),
    (78, 20, 62, 42, 90, 78, 87),
    (81, 19, 62, 40, 92, 72, 110),
    (85, 19, 62, 35, 94, 54, 126),
    (90, 19, 62, 30, 96, 33, 132),
    (95, 19, 62, 30, 96, 32, 132),
]
PALMS = [
    (0, "far"),
    (24, "slope"),
    (28, "lift"),
    (34, "across"),
    (38, "lift2"),
    (41, "wave0"),
    (43, "wave1"),
    (45, "wave2"),
    (47, "wave3"),
    (49, "wave4"),
    (54, "wave5"),
    (56, "wave6"),
    (58, "wave7"),
    (61, "wave6"),
    (63, "wave5"),
    (65, "wave4"),
    (68, "wave3"),
    (70, "wave2"),
    (72, "wave1"),
    (73, "wave0"),
    (74, "lift2"),
    (77, "across"),
    (81, "lift"),
    (85, "slope"),
    (89, "far"),
]


def wave(f):
    sx, sy, ex, ey, wx, wy = track(f, ARC)
    face = change(
        f,
        [
            (0, "side"),
            (9, "edge"),
            (11, "between"),
            (14, "three"),
            (19, "half"),
            (25, "front"),
            (68, "half"),
            (85, "three"),
        ],
    )
    shift, lean, drop, ear, hem = track(
        f,
        [
            (0, 0, 0, 1, 0, 0),
            (9, 0, 0, 1, 0, 0),
            (16, 0, -2, 1, 2, 0),
            (22, -2, -1, 2, -1, 0),
            (29, -3, 0, 1, 1, 2),
            (38, -3, 1, 0, 0, 2),
            (58, -2, 1, 0, 0, 1),
            (76, -1, 1, 2, -1, 0),
            (87, 0, 0, 1, 1, -1),
            (95, 0, 0, 1, 0, 0),
        ],
    )
    (twist,) = track(
        f, [(0, 2), (14, 2), (21, 0), (25, -2), (26, 1), (37, -1), (66, -1), (77, 2), (78, -2), (90, 0)]
    )
    return render(
        face,
        change(f, [(0, "calm"), (9, "curious"), (29, "smile"), (83, "calm")]),
        gaze=-1 if 6 <= f <= 14 else int(64 <= f < 70),
        blink=blink(f, 16, 73),
        shift=shift,
        lean=lean,
        drop=drop,
        hem=hem,
        swing=ear,
        chest="front" if 26 <= f < 78 else "three",
        turn=twist,
        near=((-20 + shift + lean, 61 + drop), (-24 + shift, 96 + drop), (-25 + shift, 136 + drop), "relax"),
        far=((sx, sy), (ex, ey), (wx, wy), change(f, PALMS)),
    )


def step(f, start, end, a, b):
    return track(
        f,
        [
            (start, a, 0, 0),
            (start + 2, a + 3, 3, -14),
            (start + 5, round((a + b) / 2) - 3, 9, -17),
            (end - 3, b - 9, 6, 4),
            (end - 1, b - 2, 2, 9),
            (end, b, 0, 0),
        ],
    )


def walk(f):
    # 先立足再算裙下偏移，每一步至少保留一只承重鞋。
    (x,) = track(f, [(0, 184), (40, 296), (48, 313), (52, 317), (56, 318)])
    left = (
        step(f, 0, 12, 167, 234)
        if f <= 12
        else step(f, 24, 36, 234, 298)
        if f <= 36
        else track(f, [(48, 298, 0, 0), (50, 299, 2, -6), (52, 301, 4, -3), (54, 304, 2, 4), (56, 305, 0, 0)])
    )
    right = step(f, 12, 24, 201, 267) if f <= 24 else step(f, 36, 48, 267, 331)
    feet = [(p - x, y - h, t) for (p, h, t), y in [(right, 235), (left, 239)]]
    return x, feet


def pair(f):
    x, feet = walk(f)
    kid, y, wx, wy = anchors(f)
    shift, lean, ear = track(
        f,
        [
            (0, 0, 2, 0),
            (42, 0, 2, 0),
            (50, 1, 3, -1),
            (57, 0, 0, 1),
            (62, 0, 0, 0),
            (69, 2, 3, -1),
            (76, 2, 6, 2),
            (86, 1, 6, 0),
            (94, 0, 3, -2),
            (101, 0, 0, 1),
            (110, 0, 0, 0),
        ],
    )
    drop, hem, swing = (
        track(f % 24, [(0, 3, 0, 0), (6, 0, -4, -8), (12, 3, -1, 0), (18, 0, 3, 9), (24, 3, 0, 0)])
        if f < 48
        else track(
            f,
            [
                (48, 3, 0, 0),
                (51, 1, -1, -4),
                (56, 3, 2, 1),
                (62, 1, 0, 0),
                (69, 0, -1, 0),
                (76, 2, -1, 1),
                (89, 2, 0, 0),
                (100, 0, 1, 0),
                (115, 1, 0, 0),
            ],
        )
    )
    face = change(
        f,
        [
            (0, "between"),
            (51, "three"),
            (69, "down"),
            (94, "three"),
            (99, "between"),
            (101, "edge"),
            (103, "side"),
        ],
    )
    mood = change(f, [(0, "calm"), (60, "curious"), (73, "warm"), (97, "smile")])
    wrist = wx - 18 - x, wy - 16 - y + 240
    ex, ey = track(
        f, [(0, 24, 97), (44, 24, 97), (51, 23, 97), (61, 24, 98), (69, 23, 93), (76, 25, 97), (94, 23, 97)]
    )
    p = render(
        face,
        mood,
        lean=lean,
        shift=shift,
        hem=hem,
        drop=drop,
        feet=feet,
        swing=ear,
        blink=blink(f, 29, 66, 92),
        gaze=2 if 60 <= f < 91 else int(f >= 91),
        near=(
            (-18 + lean + shift, 62 + drop),
            (-24 + swing // 2, 97 + drop),
            (-27 + swing, 136 + drop),
            "relax",
        ),
        far=((18 + lean + shift, 62 + drop), (ex, ey), wrist, None),
    )
    return x, p, kid, wx, wy


def together(f, k):
    x, p, kid, wx, wy = pair(f)
    group = Image.new("RGBA", (960, 540))
    group.alpha_composite(hand("grip" + str(change(f, [(0, 1), (59, 2), (78, 1)]))), (wx - 58, wy - 56))
    group.alpha_composite(p, (x - 120, 152))
    group.alpha_composite(k)
    return group, x, kid


def bridge(f, k, with_layer=False):
    a = floor(f)
    g, x, kid = together(f, k)
    shadow(a, x, 392, 52)
    shadow(a, kid, 392, 35)
    a.paste(g, (0, 0), g)
    lion(a, "tilt", 637)
    return (a, g) if with_layer else a
