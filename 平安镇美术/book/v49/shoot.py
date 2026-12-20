"""Rebuild the undecorated turn study and chase from shared head art."""

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from film import encode
from jinxiu import head
from score import at, beat

HERE = Path(__file__).resolve().parent
COUNTS = {"head": 240, "06": 270}


def testpose(f):
    yaw = at(
        f,
        (0, 36),
        (13, 38),
        (33, 0),
        (56, -69),
        (79, -144),
        (93, -180),
        (115, -246),
        (144, -330),
        (162, -372),
        (183, -418),
        (193, -418),
        (217, -360),
        (239, -324),
    )
    return SimpleNamespace(
        x=960.0,
        y=489.0,
        s=1.26,
        yaw=yaw,
        roll=at(
            f,
            (0, 0),
            (58, -3),
            (96, 0),
            (136, 4),
            (160, 1),
            (181, -7),
            (198, -6),
            (233, 0),
        ),
        ear=6 * beat(f, 8, 14, 16, 27) - 4 * beat(f, 172, 177, 181, 193),
        blink=max(
            beat(f, 17, 20, 21, 25),
            beat(f, 156, 166, 183, 195),
            beat(f, 214, 220, 224, 232),
        ),
        gx=at(
            f,
            (0, 0),
            (12, -0.75),
            (50, -0.52),
            (87, 0),
            (117, 0.51),
            (154, -0.31),
            (182, -0.42),
            (207, 0.66),
            (236, 0.1),
        ),
        gy=at(
            f, (0, 0.1), (54, 0.23), (127, 0), (171, 0.35), (197, -0.42), (235, 0.08)
        ),
        smile=at(
            f,
            (0, 0.13),
            (32, 0.18),
            (56, 0.52),
            (120, 0.57),
            (152, 0.36),
            (180, 0.06),
            (192, 0.11),
            (215, 0.94),
            (228, 1),
            (239, 0.83),
        ),
    )


def render(shot, f):
    assert 0 <= f < COUNTS[shot]
    if shot == "head":
        rgb = np.full((1080, 1920, 3), (255, 248, 238), np.uint8)
        return head(rgb, testpose(f))
    from stride import body, foreground, pose

    p = pose(f)
    rgb = body(p)
    head(rgb, p)
    foreground(rgb, p)
    return rgb


if __name__ == "__main__":
    shot = sys.argv[1]
    target = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE
    encode(
        target / (shot + ".mp4"), 1920, (render(shot, f) for f in range(COUNTS[shot]))
    )
