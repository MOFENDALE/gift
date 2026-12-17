"""第三镜阿禾原画、基础结构、伸掌前景，同号透明画幅。"""

import csv
import sys
from math import dist
from pathlib import Path

from .ink import layers, pose_hand
from .keys import draw_key
from .study import base

FILE = Path(__file__).with_name("invite.csv")
NAMES = ("invite", "inviteBase", "invitePalm")


def record(p, m):
    row = {
        "frame": p.frame,
        "x": p.hip[0],
        "y": 373,
        "nearX": p.near[0],
        "nearY": p.near[1],
        "nearLift": p.step,
        "farX": p.far[0],
        "farY": p.far[1],
        "farLift": p.lift,
        "nearHeel": p.heel,
        "farPitch": p.pitch,
    }
    for name in (
        "hip",
        "waist",
        "chest",
        "neck",
        "shoulder",
        "elbow",
        "wrist",
        "back",
        "free",
        "palm",
        "knee",
        "farKnee",
    ):
        row[name + "X"], row[name + "Y"] = getattr(p, name)
    row["hand"], row["turn"] = pose_hand(p.frame)
    tip = m.getbbox()[2] - 1
    ys = m.crop((tip, 0, tip + 1, m.height)).getbbox()
    row.update(tipX=tip, tipTop=ys[1], tipBottom=ys[3] - 1)
    row.update(
        upper=round(dist(p.shoulder, p.elbow), 3),
        lower=round(dist(p.elbow, p.wrist), 3),
        otherUpper=round(dist(p.back, p.free), 3),
        otherLower=round(dist(p.free, p.palm), 3),
    )
    return row


def frames():
    for f in range(180):
        p = draw_key(f)
        a, m = layers(p)
        yield record(p, m), (a, base(p), m)


def export(root):
    if root.resolve().is_relative_to(FILE.resolve().parents[4]):
        raise ValueError("请用仓库外的本轮临时目录。")
    for name in NAMES:
        (root / name).mkdir(parents=True, exist_ok=True)
    rows = []
    for row, images in frames():
        for name, im in zip(NAMES, images):
            im.save(root / name / f"{row['frame']:03}.png", compress_level=3)
        rows.append(row)
    with FILE.open("w", encoding="utf-8", newline="") as out:
        w = csv.DictWriter(out, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    export(Path(sys.argv[1]))
