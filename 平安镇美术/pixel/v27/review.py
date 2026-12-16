"""现场复查：独立演员的世界坐标、同格手部、缩放和编码前对照。"""

import json
import sys
from itertools import pairwise
from math import dist
from pathlib import Path

from film import load, night, people, root, scene, table
from PIL import Image, ImageChops
from plates import sprite, text


def boards(work):
    for key, f, target in [("bridge", 184, "meeting"), ("garden", 473, "garden")]:
        a = load(work / "frames" / key, f)
        assert not ImageChops.difference(a, scene(work, key, f)).getbbox()
        a.save(root / (target + ".png"))
    a = Image.new("RGB", (1800, 1730), "#242339")
    text(a, 52, 36, "先看轮廓，再看接触   /   桥上遇见你", 40)
    for j, (title, fs) in enumerate(
        [
            ("孩子收步，母亲接住", [60, 116, 128, 184]),
            ("藏在裙后，从另一边出来", [289, 306, 341, 380]),
        ]
    ):
        y = 116 + 361 * j
        text(a, 52, y, title, 26, "#8fdfca")
        for i, f in enumerate(fs):
            p = people(work, f).crop((152, 130, 562, 414))
            x = 52 + 430 * i
            a.paste("#ece3da", (x, y + 49, x + 410, y + 333))
            a.paste("#121726", (x, y + 49, x + 410, y + 333), p.getchannel("A"))
            text(a, x + 11, y + 53, f"F{f:03}", 20, "#844b46")
    for j, (title, fs, box) in enumerate(
        [
            ("牵引与松手 · 4×", [116, 128, 257, 260, 263, 265], (364, 252, 433, 315)),
            ("后撤脚线 · 3×", [283, 290, 294, 298, 302, 307], (314, 340, 406, 401)),
            ("翻掌回收 · 3×", [361, 364, 365, 367, 406, 408], (191, 276, 283, 358)),
        ]
    ):
        y = [842, 1172, 1430][j]
        text(a, 52, y, title, 24, "#8fdfca")
        for i, f in enumerate(fs):
            x = 52 + i * 286
            p = people(work, f).crop(box)
            p = p.resize((276, 276 * p.height // p.width), 0)
            a.paste(p, (x, y + 41), p)
            text(a, x + 212, y - 1, f"F{f:03}", 20)
    a.save(root / "details.png")
    a = Image.new("RGB", (1780, 1460), "#30283f")
    text(a, 48, 29, "同一抬掌   /   取自 192 原格，局部 4×", 40)
    text(
        a,
        48,
        105,
        "固定起点与全格尺寸；上下两行比毛边宽度，下两行比重采样。坐标随原格走，不追透明边。",
        24,
    )
    for i, f in enumerate([470, 473, 474, 475, 478]):
        p = load(work / "lion/garden", f)
        for j, (title, w) in enumerate(
            [
                ("130% 固定", 250),
                ("140% 固定", 269),
                ("先放 2× 再取 130%", 250),
                ("130% 双线性", 250),
            ]
        ):
            y = 181 + 310 * j
            if not i:
                text(a, 30, y + 121, title, 21, "#93dbc5")
            q = sprite(p, 140 if j == 1 else 130)
            if j == 2:
                q = p.resize((384, 384), 0).resize((250, 250), 0)
            if j == 3:
                q = p.resize((250, 250), 2)
            cx = round(39 * w / 192)
            cy = round(161 * w / 192)
            part = q.crop((cx - 36, cy - 33, cx + 36, cy + 33)).resize((288, 264), 0)
            x = 233 + i * 307
            a.paste(part, (x, y), part)
            text(a, x + 101, y + 264, f"F{f:03}", 20)
    a.save(root / "sampling.png")


def check(work):
    a, b = [load(work / "frames/garden", f) for f in (0, 1079)]
    assert not ImageChops.difference(a, b).getbbox()
    rows = {k: table(root / k / "exposure.csv") for k in ["mom", "kid", "elder"]}
    report = {}
    for k, rs in rows.items():
        for leg in ["near", "far"]:
            pairs = [(float(r[leg + "X"]), float(r[leg + "Lift"])) for r in rs]
            assert all(h or i or x == y for (x, h), (y, i) in pairwise(pairs)), k
            report[k + "_" + leg + "MaxX"] = max(
                abs(x - y) for (x, _), (y, _) in pairwise(pairs)
            )
    for m, k in zip(rows["mom"][:263], rows["kid"][:263], strict=True):
        assert (m["childX"], m["childY"]) == (k["gripX"], k["gripY"])
    for rate in [24, 30]:
        r = table(root / "wave" / f"exposure{rate}.csv")
        for part in [
            "upper",
            "lower",
            "thigh",
            "shin",
            "shoulderStep",
            "elbowStep",
            "wristStep",
            "kneeStep",
            "ankleStep",
        ]:
            data = [float(x[s + part]) for x in r for s in ("near_", "far_")]
            report[f"wave{rate}_{part}"] = [min(data), max(data)]
    report["momWristMaxStep"] = round(
        max(
            dist(
                [float(r["wristX"]), float(r["wristY"])],
                [float(s["wristX"]), float(s["wristY"])],
            )
            for r, s in pairwise(rows["mom"])
        ),
        2,
    )
    print(report)
    (root / "joints.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf8"
    )


def water():
    # 轻量背景排练。保留同景的灯与水纹，不重复过船。
    frames = []
    for f in range(0, 228, 3):
        a = night(f)
        a.paste(night(0).crop((0, 263, 300, 316)), (0, 263))
        frames.append(a)
    frames[0].save(
        root / "pages/water.webp",
        save_all=True,
        append_images=frames[1:],
        lossless=True,
        method=1,
        duration=100,
        loop=0,
    )


if __name__ == "__main__":
    if "--water" in sys.argv:
        water()
    else:
        base = Path(sys.argv[1])
        boards(base)
        check(base)
