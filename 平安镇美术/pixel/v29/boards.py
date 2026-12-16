"""同一事件两次排演、主片原粒、接触窗、脸与编码前后。"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from shoot import load, neutral, prev, root, row, scene

sys.path.append(str(root.parent))
from reference.board import text

SYNC = [
    (0, 0),
    (40, 38),
    (55, 57),
    (68, 70),
    (100, 77),
    (110, 85),
    (145, 101),
    (169, 116),
    (190, 139),
    (209, 149),
]


def read(path, n):
    cmd = [
        prev.ff,
        "-v",
        "error",
        "-xerror",
        "-i",
        str(path),
        "-frames:v",
        str(n),
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for _ in range(n):
            yield Image.frombytes(
                "RGB", (1920, 1080), proc.stdout.read(1920 * 1080 * 3)
            )
    assert not proc.returncode


def compare(work):
    order = np.rint(np.interp(range(210), *zip(*SYNC))).astype(int)
    old = iter(read(root.parent / "v28/film/bridge.mp4", 150))
    idx = -1
    frames = {}

    def side(f):
        nonlocal idx
        while idx < order[f]:
            idx += 1
            frames.clear()
            frames[idx] = next(old).resize((960, 540), 0)
        p = frames[idx]
        now = scene(work, f).resize((960, 540), 0)
        a = Image.new("RGB", (1600, 410), "#182338")
        for j, (im, tag) in enumerate(
            [
                (p, f"V2.8   ·   事件对齐   F{idx:03}"),
                (now, f"V2.9   ·   原速   F{f:03}"),
            ]
        ):
            a.paste(im.crop((80, 76, 880, 442)), (j * 800, 44))
            text(a, 20 + 800 * j, 5, tag, 23)
        if f == 100:
            lean(work, p, now)
        return a

    prev.root = root
    prev.encode(work, "compare", 210, side, 1)
    assert next(old, None) is None


def lean(work, old, new):
    a = Image.new("RGB", (2176, 788), "#152034")
    text(a, 34, 20, "俯下身，等她看过来", 44)
    for j, (p, x, title) in enumerate(
        [
            (old, 267, "V2.8   /   F077"),
            (neutral(load(work / "baseMom", 100)), 211, "F100   /   胸腰与支撑"),
            (neutral(load(work / "mom", 100)), 211, "F100   /   裙褶与领口"),
            (new, 252, "F100   /   母女同景"),
        ]
    ):
        a.paste(
            p.crop((x, 125, x + 254, 420)).resize((508, 590), 0), (26 + j * 538, 148)
        )
        text(a, 32 + j * 538, 96, title, 26)
    a.save(root / "bend.png")


def plates(work):
    scenes = {}

    def src(f):
        if f not in scenes:
            scenes[f] = scene(work, f)
        return scenes[f]

    src(430).save(root / "cover.png")
    src(145).save(root / "point.png")
    src(493).save(root / "night.png")
    a = Image.new("RGB", (2016, 1960), "#182337")
    text(a, 36, 24, "第一次摸醒狮　 /　谁先动？", 44)
    text(a, 1280, 48, "左侧为全片帧号，右侧为本镜帧号   ·   30 fps", 22)
    for j, (f, name) in enumerate(
        [
            (395, "等手"),
            (398, "初触"),
            (412, "贴颊"),
            (428, "向上蹭"),
            (443, "回压"),
            (460, "松开"),
        ]
    ):
        y = 115 + j * 304
        text(a, 36, y, name, 26)
        for i in range(5):
            p = src(f + i)
            x = 30 + i * 394
            text(a, x, y + 43, f"F{f + i:03}    /    {f + i - 210:03}", 22, "#a8cfca")
            a.paste(p.crop((984, 498, 1368, 710)), (x, y + 82))
    a.save(root / "contact.png")
    a = Image.new("RGB", (2040, 1560), "#162339")
    text(a, 40, 27, "看与被看　 /　同拍原格与局部", 43)
    for i, (role, f, label) in enumerate(
        [
            ("mom", 14, "过桥"),
            ("kid", 44, "绣球"),
            ("mom", 66, "感到牵力"),
            ("kid", 92, "抬眼"),
            ("mom", 100, "等她说"),
            ("kid", 108, "想告诉娘"),
            ("kid", 145, "快看"),
            ("mom", 195, "会意"),
            ("kid", 260, "脚边"),
            ("kid", 281, "有些怕"),
            ("mom", 292, "去吧"),
            ("kid", 376, "试试看"),
            ("kid", 415, "碰到了"),
            ("kid", 430, "笑开"),
            ("mom", 480, "欣慰"),
            ("kid", 507, "放松"),
        ]
    ):
        p = load(work / role, f)
        r = row(role, f)
        x, y = 20 + i % 4 * 505, 117 + i // 4 * 352
        cx = int(r["skullX"]) if role == "mom" else int(r["x"]) + int(r["headX"])
        top = p.getbbox()[1] - 2
        crop = p.crop((cx - 47, top, cx + 47, top + 72))
        a.paste(
            crop.resize((376, 288), 0),
            (x, y),
            crop.getchannel("A").resize((376, 288), 0),
        )
        a.paste(crop, (x + 377, y + 205), crop)
        text(a, x + 24, y + 290, f"F{f:03}　{label}", 27)
    a.save(root / "expressions.png")
    a = Image.new("RGB", (1240, 1060), "#172033")
    text(a, 22, 18, "390 宽　 /　桥面、蹭手与烟花", 32)
    for j, f in enumerate([100, 145, 190, 257, 281, 372, 393, 415, 430, 461, 481, 495]):
        x = 18 + j % 3 * 407
        y = 75 + j // 3 * 244
        a.paste(
            src(f).resize((390, 219), Image.Resampling.BOX),
            (x, y),
        )
        text(a, x, y + 220, f"F{f:03}", 16)
    a.save(root / "small.png")


def samples(work):
    a = Image.new("RGB", (1840, 1520), "#182338")
    text(a, 30, 20, "同一盏灯下　 /　左 A、中 B、右 B 视频回读", 36)
    err = []
    diff = []
    key = [100, 147, 190, 399, 430]
    for film, start, n in [("bridge", 0, 210), ("touch", 210, 300)]:
        for j, p in enumerate(read(root / "film" / (film + ".mp4"), n)):
            f = j + start
            r = row("lion", f)
            x, y = int(r["x"]) * 2, int(r["y"]) * 2
            box = (x - 250, y - 494, x + 250, y + 6)
            clean = scene(work, f).crop(box)
            decoded = p.crop(box)
            base = scene(work, f, "A").crop(box)
            err.append(
                float(
                    np.abs(np.asarray(clean, dtype="i2") - np.asarray(decoded)).mean()
                )
            )
            diff.append(
                int(np.any(np.asarray(clean) != np.asarray(base), axis=-1).sum())
            )
            if f in key:
                yy = 98 + key.index(f) * 282
                for i, s in enumerate([base, clean, decoded]):
                    a.paste(
                        s.crop((36, 163, 332, 288)).resize((592, 250), 0),
                        (22 + i * 602, yy),
                    )
                    text(a, 36 + i * 602, yy + 7, f"F{f:03}", 19)
    a.save(root / "sampling.png")
    stats = {
        "frames": len(err),
        "rgbMAE": round(float(np.mean(err)), 4),
        "rgbP95": round(float(np.percentile(err, 95)), 4),
        "ABChangedRange": [min(diff), max(diff)],
    }
    print(stats)
    (root / "sampling.json").write_text(
        json.dumps(stats, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    w = Path(sys.argv[1]).resolve()
    assert not w.is_relative_to(root.parents[2])
    for task in sys.argv[2:]:
        {"compare": compare, "plates": plates, "samples": samples}[task](w)
