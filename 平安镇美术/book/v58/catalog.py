"""Project wearable slots and touch targets in exactly the same camera as the master."""

import json
import math
from pathlib import Path

import numpy as np

import bake
from drive import clips, ease, project

NAMES = {
    "quiet": "静看你",
    "lantern": "侧身望桥灯",
    "meet": "转身望你",
    "home": "收步归位",
    "right": "向右转身",
    "center": "右侧回正",
    "turn": "向左转身",
    "square": "左侧回正",
    "run": "向右轻跑",
    "dash": "向左轻跑",
    "walk": "向右慢走",
    "passby": "向左慢走",
    "brake": "右行收步",
    "halt": "左行收步",
    "away": "转背走远",
    "back": "回头换步",
    "seek": "远处回正",
    "approach": "迎面走来",
    "watch": "循声张望",
    "sniff": "低头轻嗅",
    "hello": "见到你了",
    "nose": "轻点鼻尖",
    "petface": "贴近掌心",
    "hop": "雀跃",
    "idle": "静听庭院",
    "pet": "摸摸脑袋",
    "gift": "谢谢你的礼物",
    "tap": "凑过来瞧",
    "probe": "探一探福信",
    "settle": "趴下收爪",
    "rise": "撑掌起身",
    "sit": "坐下",
    "up": "坐姿起立",
    "stretch": "伸个懒腰",
    "wash": "拭爪洗脸",
    "yawn": "困了",
    "nuzzle": "蹭一蹭",
    "stroke": "伏地受抚",
    "peek": "枕爪偷看",
    "chase": "追着尾巴扑空",
    "snuggle": "侧卧依偎",
    "bellyup": "翻身露腹",
    "curlback": "蜷身回侧",
    "lieback": "回到趴卧",
    "siderub": "侧卧轻蹭",
    "bellyrub": "安心露腹",
}


def track(key, p):
    x, y, w, r = map(float, p.face[:4])
    sign = getattr(p, "sign", 1)
    s = getattr(p, "scale", 1.0)

    def xy(point):
        a, b = (
            project(p, point)
            if hasattr(p, "dx")
            else (np.array(point) - [640, 360]) * s + [640, 360]
        )
        return (a if sign == 1 else 1280 - a), b

    def mark(a, b, theta, z, show):
        return [
            *map(round, xy((a, b))),
            round(theta * sign, 1),
            round(z * s, 3),
            round(float(np.clip(show, 0, 1)), 2),
        ]

    if hasattr(p, "slots"):
        items = [mark(*m) for m in p.slots]
    else:
        # The collars move with the ears. Foreshortening hides the far one.
        items = []
        t = abs(w)
        floor = max(pt[1] for pt, _ in p.feet)
        for side in (-sign, sign):
            near = side * w <= 0
            h = np.interp(
                t,
                [0, 1, 2, 3, 4],
                [171, 181, 99, 150, 167] if near else [171, 134, 118, 120, 140],
            )
            v = np.interp(t, [0, 1, 2, 3, 4], [85, 65, 69, 83, 100])
            a = math.radians(r)
            cx = x + side * h * math.cos(a) - v * math.sin(a)
            cy = y + side * h * math.sin(a) + v * math.cos(a)
            vis = (
                1 - ease((t - 2.28) / 0.79)
                if near
                else 1
                - ease(
                    (
                        (t if key == "chase" else max(t, abs(getattr(p, "yaw", w))))
                        - 0.43
                    )
                    / 0.27
                )
            )
            length = np.clip((floor - cy - 19) / 176, 0.38, 0.88)
            vis *= ease((floor - cy - 45) / 67)
            if key == "wash" and near and getattr(p, "wipe", 0):
                vis *= ease((np.linalg.norm(p.feet[3][0] - [cx, cy]) - 85) / 55)
            items.append(mark(cx, cy, -side * 10 + r * 0.52, length, vis))
        # The third gift sits on the mantle. At the back it clears the tail root.
        hip = p.hip
        turn = abs(getattr(p, "yaw", w))
        t = ease(turn / 0.9)
        z = ease((turn - 2) / 1.85)
        ax = (
            (x - 140 * math.sin(math.radians(r))) * (1 - t) + (hip[0] + 14) * t + z * 68
        )
        ax -= 32 * getattr(p, "sitting", 0.0)
        ay = (y + 169) * (1 - t) + (hip[1] - 16) * t + z * 28
        items.append(
            mark(
                ax, ay, 0, 0.82, 1 - ease((t - 0.015) / 0.15) + ease((t - 0.84) / 0.16)
            )
        )
    legs = np.mean([pt for pt, _ in p.feet], axis=0)
    return [*map(round, xy((x, y))), *map(round, xy(legs)), items]


def build(keys, path):
    lib = {}
    for key in keys:
        n, a, b = bake.meta(key)
        old = key in bake.OLD
        points = [track(key, bake.pose(key, i)) for i in range(n)]
        lib[key] = dict(
            n=n,
            title=NAMES[key],
            src=("../v56/" if old else "") + "mobile/" + key + ".webm",
            track=points,
            lab=key in bake.LAB,
            hd=not old,
            **{"from": a, "to": b},
        )
    path.write_text(
        "window.Library="
        + json.dumps(lib, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        "utf8",
    )


if __name__ == "__main__":
    import sys

    build(
        list(clips) + list(bake.OLD) + ["probe"]
        if "--early" in sys.argv
        else list(NAMES),
        Path("library.js"),
    )
