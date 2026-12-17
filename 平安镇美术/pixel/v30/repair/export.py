"""960×540 世界座标，原帧号，不加地影。"""

import csv
import sys
from pathlib import Path

from v29.kid.export import row
from v29.kid.paint import frame

from . import HERE
from .motion import pose, score
from .paint import draw


def export(work):
    dirs = [work / "kid", work / "kidPalm"]
    for folder in dirs:
        folder.mkdir(exist_ok=True)
    with (HERE / "exposure.csv").open("w", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow([*score()[0], "nearWristX", "nearWristY"])
        for f in range(510):
            p = pose(f)
            writer.writerow([*row(p), p.x + p.left[0], p.y - 240 + p.left[1]])
            for directory, part in zip(dirs, draw(p)):
                frame(p, part).save(directory / f"{f:03}.png", compress_level=2)


if __name__ == "__main__":
    export(Path(sys.argv[1]))
