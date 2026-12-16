"""从 v28 启动：python -B -m kid.export <临时目录>。"""

import csv
from pathlib import Path
from sys import argv

from .acting import pose
from .paint import frame


def row(f, p):
    return [
        f,
        p.x,
        p.y,
        p.wx if f < 170 else "",
        p.wy if f < 170 else "",
        *p.far,
        *p.near,
        p.chest,
        p.drop,
        p.hip,
        p.twist,
        *p.elbow,
        *p.wrist,
        *p.pull,
        p.yaw,
        p.gaze,
        p.up,
        p.hx,
        p.hy,
        p.blink,
        p.mood,
        p.bead,
        p.finger,
        int(185 <= f < 260),
    ]


def export(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with Path(__file__).with_name("exposure.csv").open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(
            [
                "frame",
                "x",
                "y",
                "gripX",
                "gripY",
                "farX",
                "farY",
                "farLift",
                "farShape",
                "nearX",
                "nearY",
                "nearLift",
                "nearShape",
                "shoulderX",
                "bob",
                "hipX",
                "turn",
                "elbowX",
                "elbowY",
                "wristX",
                "wristY",
                "pullX",
                "pullY",
                "yaw",
                "gaze",
                "up",
                "headX",
                "headY",
                "blink",
                "mood",
                "bead",
                "finger",
                "behind",
            ]
        )
        for f in range(360):
            p = pose(f)
            frame(p).save(folder / f"{f:03}.png", compress_level=2)
            w.writerow(row(f, p))


if __name__ == "__main__":
    export(Path(argv[1]))
