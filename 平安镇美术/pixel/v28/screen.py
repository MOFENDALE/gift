"""同景、表情原粒和事件同步。旧片只在比较镜内重排，新片始终一格对一格。"""

import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from stage import crowd, encode, encounter, ff, load, root, table

sys.path.append(str(root.parent))
from reference.board import text

# 以发现、停步、牵高、指向、遇目、躲藏、再探、还礼重排对照，不给原片补帧。
SYNC = [
    (0, 0),
    (38, 90),
    (57, 116),
    (70, 128),
    (101, 184),
    (116, 208),
    (139, 236),
    (170, 263),
    (216, 306),
    (256, 350),
    (281, 375),
    (290, 403),
    (319, 432),
    (359, 479),
]


def compare(work):
    frames = np.rint(np.interp(range(360), *zip(*SYNC))).astype(int)
    assert all(frames[i] == j for i, j in SYNC) and min(np.diff(frames)) >= 0
    cmd = [
        ff,
        "-v",
        "error",
        "-xerror",
        "-i",
        str(root.parent / "v27/film/bridge.mp4"),
        "-vf",
        "scale=960:540:flags=neighbor",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        index = -1
        old = None

        def panel(f):
            nonlocal index, old
            while index < frames[f]:
                old = Image.frombytes("RGB", (960, 540), proc.stdout.read(960 * 540 * 3))
                index += 1
            a = Image.new("RGB", (1440, 410), "#151c2e")
            for j, (p, tag) in enumerate(
                [
                    (old, f"V2.7   /   事件对齐   F{index:03}"),
                    (encounter(work, f), f"V2.8   /   原速   F{f:03}"),
                ]
            ):
                a.paste(p.crop((96, 84, 814, 448)), (720 * j, 46))
                text(a, 18 + 720 * j, 7, tag, 23)
            return a

        encode(work, "compare", 360, panel, 1)
    assert index == 479 and proc.returncode == 0


def faces(work):
    a = Image.new("RGB", (1880, 1240), "#18253a")
    text(a, 42, 26, "目光先到，笑意后到", 44)
    text(a, 1160, 52, "镜头内原格   /   面部四倍   /   同拍常寸", 24)
    for j, (role, f, tag) in enumerate(
        [
            ("mom", 8, "松弛"),
            ("kid", 41, "被球吸引"),
            ("mom", 66, "察觉牵力"),
            ("mom", 77, "低头问询"),
            ("kid", 98, "快看"),
            ("kid", 116, "回头确认"),
            ("mom", 141, "会意微笑"),
            ("kid", 173, "害羞"),
            ("kid", 345, "开心"),
            ("elder", 70, "意外"),
            ("elder", 86, "认出后笑"),
            ("elder", 184, "慈爱俯身"),
        ]
    ):
        p = load(work / ("elder/actor" if role == "elder" else role), f)
        r = table(root / role / "exposure.csv")[f]
        if role == "kid":
            x, y = int(r["x"]) + int(r["headX"]), int(r["y"]) - 240 + int(r["headY"]) + 118
        elif role == "mom":
            x, y = int(r["x"]) + 4, p.getbbox()[1] + 34
        else:
            x, y = int(r["headX"]), int(r["headY"])
        xx = 36 + 460 * (j % 4)
        yy = 122 + 368 * (j // 4)
        q = p.crop((x - 42, y - 37, x + 42, y + 41))
        b = q.resize((336, 312), 0)
        a.paste(b, (xx, yy), b)
        a.paste(q, (xx + 336, yy + 152), q)
        text(
            a,
            xx + 12,
            yy + 314,
            {"mom": "晚娘", "kid": "阿禾", "elder": "阿婆"}[role] + f"   F{f:03}    {tag}",
            22,
        )
    a.save(root / "expressions.png")
    board = Image.new("RGB", (1800, 1440), "#1d293e")
    text(board, 35, 20, "两种步幅   /   一双手", 40)
    for j, f in enumerate([9, 38, 57, 62, 70, 77, 101, 116, 165, 204, 241, 277]):
        p = crowd(work, f)
        x = round((p.getbbox()[0] + p.getbbox()[2]) / 2)
        m = p.crop((x - 155, 133, x + 155, 415))
        x = 28 + j % 3 * 592
        y = 104 + j // 3 * 329
        board.paste(m, (x, y), m)
        stamp = Image.new("RGB", m.size, "#8ca9ae")
        stamp.paste("#12182a", (0, 0, *m.size), m)
        board.paste(stamp.crop((26, 0, 284, 282)), (x + 307, y))
        text(
            board,
            x + 6,
            y + 286,
            f"F{f:03}  "
            + [
                "错步",
                "眼先动",
                "童停",
                "腕低蓄力",
                "腕到顶",
                "母收重",
                "指向",
                "回望",
                "松握",
                "让身",
                "再探",
                "抬手",
            ][j],
            21,
        )
    board.save(root / "weight.png")
    encounter(work, 101).save(root / "meeting.png")


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    assert not folder.is_relative_to(root.parents[2])
    faces(folder)
    if "--pictures" not in sys.argv:
        compare(folder)
