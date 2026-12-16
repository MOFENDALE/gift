"""从 v27 目录运行 python -B -m kid.export <导出目录>。"""

import csv
from pathlib import Path
from sys import argv

from PIL import Image

from .action import acting, draw
from .body import stand
from .sleeves import point
from .timing import RELEASE

HERE = Path(__file__).parent


def frame(f):
    pose = acting(f)
    x, y, wx, wy, far, near, *other = pose
    a = draw(f, pose)
    im = Image.new("RGBA", (960, 540))
    im.paste(a, (x - 120, y - 240))
    row = [
        f,
        x,
        y,
        wx if f < RELEASE else "",
        wy if f < RELEASE else "",
        *far,
        *near,
        *other,
        point(f) if 160 <= f <= 232 else "",
        int(270 <= f <= 353),
    ]
    return im, row


def export(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for size in "ABC":
        stand(size).save(HERE / (size + ".png"))
    from io import StringIO

    with StringIO() as fh:
        rows = csv.writer(fh, lineterminator="\n")
        rows.writerow(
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
                "arm",
                "armY",
                "yaw",
                "gaze",
                "up",
                "headX",
                "headY",
                "blink",
                "mood",
                "fringe",
                "swing",
                "pointing",
                "behind",
            ]
        )
        for f in range(480):
            im, row = frame(f)
            im.save(folder / f"{f:03d}.png", compress_level=2)
            rows.writerow(row)
        (HERE / "exposure.csv").write_bytes(fh.getvalue().encode())


if __name__ == "__main__":
    export(Path(argv[1]))
