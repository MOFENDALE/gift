"""同 V31 的鞋轴、掌缘与关节表；不再沿用 V31 的手型时间。"""

import csv
import sys
from pathlib import Path

from .draw import draw, record

HERE = Path(__file__).resolve().parent


def frames(take):
    for f in range(180):
        p, active, a, m = draw(take, f)
        row = record(p, m, active)
        yield row, a, m


def export(u):
    if u.resolve().is_relative_to(HERE.parents[3]):
        raise ValueError("序列请写到仓库外")
    for take in "BC":
        body = u / ("touch" + take)
        hand = u / ("palm" + take)
        for folder in (body, hand):
            folder.mkdir(exist_ok=True, parents=True)
        rows = []
        for r, a, m in frames(take):
            rows.append(r)
            name = f"{r['frame']:03}.png"
            a.save(body / name, compress_level=3)
            m.save(hand / name, compress_level=3)
        with (HERE / f"touch{take}.csv").open("w", encoding="utf8", newline="") as out:
            w = csv.DictWriter(out, rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(take, "ready", flush=True)


if __name__ == "__main__":
    export(Path(sys.argv[1]))
