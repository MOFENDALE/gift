"""30 fps 世界坐标，牵握盖在两只袖口后。"""

import csv
import sys
from pathlib import Path

from kid.timing import RELEASE, anchors
from palm import grip
from PIL import Image

from .paint import actor
from .rig import bridge, cycle, track

FIELDS = [
    "frame",
    "x",
    "y",
    "farX",
    "farY",
    "farLift",
    "nearX",
    "nearY",
    "nearLift",
    "farTilt",
    "nearTilt",
    "wristX",
    "wristY",
    "childX",
    "childY",
    "grip",
    "backToFront",
    "view",
    "chest",
    "mood",
    "gaze",
    "blink",
]
HERE = Path(__file__).resolve().parent


def pick(f, keys):
    return next(v for i, v in reversed(keys) if f >= i)


def play(f):
    view = pick(
        f,
        [
            (0, "between"),
            (61, "three"),
            (73, "down"),
            (103, "three"),
            (108, "between"),
            (112, "edge"),
            (116, "side"),
            (146, "edge"),
            (151, "between"),
            (155, "three"),
            (162, "down"),
            (183, "three"),
            (187, "oblique"),
            (191, "half"),
            (194, "bias"),
            (197, "front"),
            (201, "left-bias"),
            (205, "left-half"),
            (209, "left-oblique"),
            (214, "left-three"),
            (225, "left-down"),
            (253, "left-three"),
            (261, "left-oblique"),
            (265, "left-half"),
            (269, "left-bias"),
            (272, "front"),
            (276, "bias"),
            (279, "half"),
            (283, "oblique"),
            (287, "three"),
            (315, "oblique"),
            (318, "half"),
            (321, "bias"),
            (324, "front"),
            (327, "left-bias"),
            (330, "left-half"),
            (333, "left-oblique"),
            (336, "left-three"),
            (340, "left-down"),
            (354, "left-down"),
        ],
    )
    chest = pick(
        f,
        [
            (0, "between"),
            (72, "three"),
            (117, "between"),
            (123, "edge"),
            (154, "between"),
            (162, "three"),
            (189, "half"),
            (198, "front"),
            (285, "half"),
            (297, "three"),
            (325, "half"),
            (336, "front"),
        ],
    )
    mood = pick(
        f,
        [
            (0, "calm"),
            (49, "focus"),
            (63, "curious"),
            (82, "focus"),
            (90, "curious"),
            (98, "calm"),
            (112, "curious"),
            (141, "smile"),
            (156, "curious"),
            (181, "focus"),
            (221, "curious"),
            (244, "warm"),
            (266, "calm"),
            (282, "curious"),
            (307, "smile"),
            (319, "calm"),
            (334, "warm"),
            (340, "laugh"),
            (347, "smile"),
            (356, "warm"),
        ],
    )
    gaze = pick(
        f,
        [
            (0, 0),
            (37, 1),
            (55, 2),
            (96, 1),
            (119, 0),
            (127, 1),
            (148, 2),
            (185, -1),
            (201, 1),
            (209, 2),
            (256, -1),
            (272, 1),
            (290, 0),
            (311, -1),
            (327, 1),
            (335, 2),
        ],
    )
    blink = max(
        [
            1 if f - k in (0, 3) else 2 if f - k in (1, 2) else 0
            for k in [21, 49, 88, 135, 157, 196, 255, 293, 325]
        ]
    )
    lock, swing = track(
        f,
        [
            (0, 0, 0),
            (58, 0, 0),
            (66, 1, 1),
            (76, -1, -3),
            (83, 1, 2),
            (90, 0, 0),
            (103, 0, 1),
            (112, -2, -3),
            (119, 1, 2),
            (126, 0, 0),
            (150, 1, 2),
            (161, 0, -1),
            (184, 0, 0),
            (199, 2, 3),
            (207, 1, 2),
            (214, -1, -2),
            (223, 0, 0),
            (259, 0, 1),
            (274, -2, -3),
            (289, 0, 1),
            (301, 0, 0),
            (326, 1, 3),
            (339, 0, 1),
            (347, -1, -2),
            (358, 0, 0),
        ],
    )
    if f < 54:
        swing = bridge(f).swing
        lock = round(swing * 0.45)
    return view, chest, mood, blink, gaze, lock, swing


def row(f, r, wx, wy, state, view, chest, mood, blink, gaze):
    return [
        f,
        r.x,
        r.y,
        *[v for foot in [r.far, r.near] for v in (r.x + foot.x, r.y + foot.y - 240, foot.lift)],
        r.far.pitch,
        r.near.pitch,
        r.x + r.hold[0],
        r.y + r.hold[1] - 240,
        wx,
        wy,
        state,
        "kid/mom" if 185 <= f < 260 else "mom/kid",
        view,
        chest,
        mood,
        gaze,
        blink,
    ]


def frame(f):
    r = bridge(f)
    _, _, wx, wy = anchors(f)
    args = play(f)
    if 55 <= f <= 106:
        r.nod, r.neck = track(
            f,
            [
                (55, 0, 2),
                (59, 2, 2),
                (64, 4, 2),
                (68, 5, 3),
                (73, 6, 3),
                (77, 8, 5),
                (83, 5, 3),
                (87, 4, 2),
                (91, 7, 4),
                (95, 7, 4),
                (99, 4, 3),
                (104, 2, 2),
                (106, 2, 2),
            ],
        )
    a = actor(r, *args, offer=RELEASE <= f <= 177)
    m = Image.new("RGBA", (960, 540))
    m.paste(a, (r.x - 120, r.y - 240))
    g = Image.new("RGBA", m.size)
    state = pick(
        f,
        [
            (0, 0),
            (54, 1),
            (65, 2),
            (81, 1),
            (99, 0),
            (154, 1),
            (160, 0),
            *[(165 + i, 3 + i) for i in range(5)],
            (170, -1),
        ],
    )
    if state >= 0:
        g.paste(grip(state), (wx - 58, wy - 56))
    return m, g, row(f, r, wx, wy, state, *args[:5])


def walk(f):
    r = cycle(f)
    args = ("side", "side", "calm", 0, 0, round(r.swing * 0.5), r.swing)
    a = actor(r, *args)
    im = Image.new("RGBA", (480, 270))
    im.paste(a, (120, 15))
    return im, row(f, r, 0, 0, -1, *args[:5])


def export(work, n):
    assert not work.resolve().is_relative_to(HERE.parents[3])
    (work / "mom/grip").mkdir(parents=True, exist_ok=True)
    (work / "walk").mkdir(exist_ok=True)
    for name, size, fn in [("walk", 32, walk), ("mom", n, frame)]:
        rows = []
        for f in range(size):
            *layers, data = fn(f)
            rows.append(data)
            for folder, a in zip([name, "mom/grip"], layers):
                a.save(work / folder / f"{f:03}.png", compress_level=3)
        with (HERE / ("walk.csv" if name == "walk" else "exposure.csv")).open("w", newline="") as out:
            csv.writer(out, lineterminator="\n").writerows([FIELDS, *rows])


if __name__ == "__main__":
    export(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 360)
