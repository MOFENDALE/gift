"""python -B -m kid.export E:/礼临时工作区/V29"""

import csv
from pathlib import Path
from sys import argv

from .acting import cheeks, pose
from .draft import draft
from .paint import draw, frame
from .timing import RELEASE, anchors


def row(p):
    grip = anchors(p.f)[2:] if p.f < RELEASE else ("", "")
    return (
        p.f,
        p.x,
        p.y,
        *grip,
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
        *(p.tip if p.tip else ("", "")),
    )


def export(work):
    dest = [work / k for k in ("baseKid", "kid", "kidPalm")]
    for folder in dest:
        folder.mkdir(exist_ok=True)
    targets = cheeks()
    with Path(__file__).with_name("exposure.csv").open("w", newline="") as file:
        table = csv.writer(file, lineterminator="\n")
        table.writerow(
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
                "tipX",
                "tipY",
            ]
        )
        for f in range(510):
            p = pose(f, targets)
            table.writerow(row(p))
            for folder, layer in zip(dest, (draft(p), *draw(p))):
                frame(p, layer).save(folder / f"{f:03}.png", compress_level=2)


if __name__ == "__main__":
    export(Path(argv[1]))
