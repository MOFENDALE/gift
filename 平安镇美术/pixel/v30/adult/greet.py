"""独立五秒：视线落到画右，右腿送重、左脚向前半步，演员左手招呼。"""

import csv
import sys
from dataclasses import replace
from hashlib import sha256
from math import cos, dist, radians, sin
from pathlib import Path

from v29.mom import clothes, paint
from v29.mom.export import row, verify
from v29.palm import fingers, hand

from . import HERE
from .export import connected, save, write_table
from .solve import articulate, bind, curve, old, snap

SIZE = (480, 270)


def lever(p, a, length):
    return p[0] + sin(radians(a)) * length, p[1] + cos(radians(a)) * length


FORE = [(50, 11), (79, 161), (91, 166), (99, 160), (134, 12)]


def cue(f):
    # 手的指向与小臂分开。翻掌先见小指缘，展掌后拇指始终在画左（朝脸）。
    up = curve(f, [(47, 0), (79, 1), (100, 1), (137, 0)])[0]
    fore = curve(f, FORE)[0]
    if fore < 70:
        return "rest", round(fore * 0.91)
    if fore < 80:
        return "drag" if f < 90 else "lowSide", 0
    if fore < 90:
        return "lowSide" if f < 90 else "droop", 0
    if fore < 100:
        return "level" if f < 90 else "return", 0
    if fore < 110:
        return "bank", 0
    if fore < 120:
        return "climb", 0
    if fore < 130:
        return "slice", 0
    if fore < 139:
        return "rise", 0
    if fore < 145:
        return "edge" if f < 90 else "exit", 0
    if fore < 150:
        return "side", 0
    if fore < 154:
        return "root", 0
    if fore < 158:
        return "turn", 0
    a = old.pick(
        f,
        [
            (0, "fan"),
            (77, "open"),
            (82, "fan"),
            (84, "fold"),
            (86, "bend"),
            (88, "tuck"),
            (90, "roll"),
            (92, "loosen"),
            (94, "bend"),
            (96, "fold"),
            (98, "fan"),
            (101, "open"),
            (103, "fan"),
        ],
    )
    return a, round((fore - 159) * up)


def palm(f):
    name, angle = cue(f)
    if name == "rest":
        im = hand("relax")
    else:
        im = fingers.draw(name)
    return im.rotate(angle, center=(40, 40))


def pose(f):
    hip = curve(f, [(0, 31), (27, 31), (47, 48), (79, 46), (121, 47), (142, 44)])[0]
    chest = curve(
        f, [(0, 37), (20, 37), (39, 45), (53, 55), (76, 51), (104, 48), (137, 52)]
    )[0]
    yaw, tilt = curve(
        f,
        [
            (0, 39, 0),
            (17, 39, 0),
            (30, 54, 8),
            (44, 64, 14),
            (61, 61, 11),
            (80, 59, 9),
            (93, 60, 14),
            (111, 62, 9),
            (132, 60, 13),
            (148, 60, 10),
        ],
    )
    sway, drop, bow = curve(
        f,
        [
            (0, -2, 0, 2),
            (20, -2, 0, 2),
            (30, -5, 2, 7),
            (37, 0, 1, 15),
            (46, 8, 5, 21),
            (57, 8, 2, 16),
            (76, 9, 1, 13),
            (95, 10, 3, 21),
            (110, 8, 2, 16),
            (136, 6, 2, 12),
            (149, 6, 1, 10),
        ],
    )
    # 不把贯穿的动作窗口当作行走循环。踩稳后脚、先提跟再迈小步。
    x, y, yaw0, lift, pitch = curve(
        f,
        [
            (0, 251, 250, 46, 0, 0),
            (27, 251, 250, 46, 0, 0),
            (30, 251, 250, 46, 0, -5),
            (36, 256, 249, 56, 6, -2),
            (39, 259, 248, 62, 4, 2),
            (43, 262, 248, 65, 0, 4),
            (47, 262, 248, 65, 0, 0),
        ],
    )
    feet = [old.Foot(x, y, yaw0, lift, pitch), old.Foot(225, 254, 29)]
    rise = curve(f, [(43, 0), (71, 1), (91, 0.88), (101, 0.94), (137, 0)])[0]
    p = articulate(
        f,
        (238, 255),
        feet,
        (hip, chest, yaw),
        bow,
        drop,
        sway,
        -rise * 2,
        tilt,
        1.08 * sin(f / 13),
        2 if f >= 14 else 1,
        old.pick(
            f,
            [
                (0, "calm"),
                (14, "focus"),
                (26, "curious"),
                (41, "warm"),
                (73, "smile"),
                (86, "warm"),
                (114, "smile"),
                (128, "warm"),
                (136, "smile"),
            ],
        ),
        old.blink(f, [23, 91, 133]),
        1.6 * sin((f - 4) / 7),
        reach=2 - rise * 6,
        hem=2 * sin((f - 12) / 8),
    )
    far, near = p.legs
    upper = curve(
        f,
        [
            (0, 15),
            (21, 15),
            (35, 11),
            (46, 17),
            (63, 35),
            (73, 49),
            (80, 48),
            (91, 45),
            (102, 50),
            (111, 42),
            (120, 26),
            (134, 15),
            (140, 12),
            (149, 15),
        ],
    )[0]
    fore = curve(f, FORE)[0]
    # 手向孩子转入景深，过发髻时上臂更贴身。展掌时回原长。
    depth = curve(f, [(51, 0), (64, 1), (76, 0), (104, 0), (117, 1), (133, 0)])[0]
    far.elbow = lever(far.shoulder, upper, 39 - 2 * depth)
    far.wrist = lever(far.elbow, fore, 36 - rise * 1.6 - 4 * depth)
    far.tip = lever(far.wrist, fore, 20)
    relax = curve(
        f,
        [
            (0, -15),
            (24, -15),
            (39, -22),
            (52, -18),
            (81, -22),
            (102, -19),
            (132, -14),
            (149, -16),
        ],
    )[0]
    near.elbow = lever(near.shoulder, relax, 39)
    near.wrist = lever(near.elbow, relax * 0.43 + 6 * rise, 37)
    near.tip = lever(near.wrist, relax * 0.43, 21)
    return snap(p)


def arm(im, d, p, i, far):
    if i == 0:
        x, y = p.legs[i].wrist
        im.alpha_composite(palm(p.frame), (x - 40, y - 40))
        # 已绘手，沿用衣袖而不让旧掌重复盖在背面。
        p = replace(p, grip=0)
    clothes.arm(im, d, p, i, far)
    if i == 0 and 63 <= p.frame <= 119:
        # 屈肘侧外翻的夹袄布兜，盖住两段袖片相交处的硬边。
        x, y = p.legs[0].elbow
        r = round(
            curve(p.frame, [(63, 5), (67, 9), (74, 10), (108, 10), (115, 9), (119, 5)])[
                0
            ]
        )
        d.chord((x - r, y - r, x + r, y + r), 0, 180, clothes.ink["C"])
        d.arc((x - r, y - r, x + r, y + r), 42, 139, clothes.ink["O"])
        clothes.patch(
            d,
            "C",
            [
                (x - r + 1, y - r + 2),
                (x + 1, y - r - 1),
                (x + r + 1, y - r + 2),
                (x + r - 1, y + 4),
                (x - r + 1, y + 4),
            ],
        )
        clothes.stroke(
            d, "A", [(x - r + 2, y + 1), (x - 2, y + r - 2), (x + 3, y + r - 3)], 2
        )
        clothes.stroke(d, "D", [(x - 3, y - 3), (x + 3, y - 1), (x + 5, y + 3)])


render = bind(paint.actor, dict(vars(paint), arm=arm))


def export(root, check=False):
    rows = []
    sig = sha256()
    prev = None
    for f in range(150):
        p = pose(f)
        a = render(p, SIZE)
        data = row(p)
        name, angle = cue(f)
        data.update(palm=name, palmAngle=angle)
        assert a.getbbox()[3] == 255
        if f in (63, 119):
            assert a.getbbox()[2] <= {63: 335, 119: 331}[f]
        if f == 77:
            assert name == "open"
        verify(p, {"mom": a}, prev)
        connected(a, p)
        if prev:
            assert dist(p.legs[0].wrist, prev.legs[0].wrist) < 8
        prev = p
        rows.append(data)
        sig.update(a.tobytes())
        save(root / "adult", f, a, check)
    if not check:
        write_table(HERE / "adult.csv", rows)
    with (HERE / "adult.csv").open() as file:
        assert list(csv.DictReader(file)) == [
            {k: str(v) for k, v in d.items()} for d in rows
        ]
    print("adult", sig.hexdigest())


if __name__ == "__main__":
    export(Path(sys.argv[1]), "check" in sys.argv)
