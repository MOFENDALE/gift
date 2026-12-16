"""同一表演，经一次采样上桥。细节片原格 2× / 1× 并排，画幅不追外接框。"""

import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from fine import refine
from PIL import Image, ImageDraw

sys.path.append(str(Path(__file__).resolve().parent.parent))
from reference.board import text
from stage import ball, encode, ff, load, night, root, spot, table

poses = [("stand", "站定"), ("tilt", "歪头"), ("ball", "探球"), ("up", "抬头"), ("joy", "笑眼")]
labels = ["A    原格 192", "B    保形 384", "C    加针 384"]
# 四条独立连续镜头。追球时留出脚下旅行的空间，不以透明框对正。
takes = [
    (0, 135, "呼吸　·　侧听　·　歪头　·　眨眼", 274),
    (226, 316, "探掌　·　看球　·　回收", 302),
    (447, 543, "蓄势　·　扑球　·　接重", 330),
    (700, 781, "昂首　·　小步　·　摆尾", 384),
]
shots = [(n, f) for n, (lo, hi, *_) in enumerate(takes) for f in range(lo, hi)]


def versions(p):
    base = p.resize((384, 384), 0)
    yield base
    for k in "BC":
        hd = refine(p, k)
        assert hd.getchannel("A").tobytes() == base.getchannel("A").tobytes()
        yield hd


def stills():
    sheet = Image.new("RGB", (1780, 1930), "#151c2e")
    text(sheet, 40, 25, "回灯渡   /   同景同高", 39)
    text(sheet, 1110, 45, "192 与 384 各自直取 250 格　·　不改光色", 22)
    a = night(0)
    for i, (name, title) in enumerate(poses):
        src = Image.open(root.parent / "v25" / "O" / (name + ".png")).convert("RGBA")
        for j, p in enumerate(versions(src)):
            if j:
                assert (
                    Image.open(root / "fine" / "ABC"[j] / (name + ".png")).convert("RGBA").tobytes()
                    == p.tobytes()
                )
            b = a.copy()
            spot(b, 678, 394, 66)
            s = (p if j else src).resize((250, 250), 0)
            b.paste(s, (553, 147), s)
            x, y = 38 + j * 574, 117 + i * 356
            text(sheet, x, y, title + "     " + labels[j], 23)
            sheet.paste(b.crop((398, 123, 956, 429)), (x, y + 37))
    sheet.save(root / "same.png")
    a = Image.new("RGB", (1700, 1110), "#151c2e")
    text(a, 42, 32, "细节应该长在哪里？", 40)
    text(a, 845, 52, "同一站姿　 /　 主镜尺寸 250 × 250　 /　 局部 5×", 24)
    for i, (title, k) in enumerate(
        [("原格 192 → 250", 0), ("B 384 → 250", 0), ("B 双线性", 2), ("C 384 → 250", 0)]
    ):
        raw = Image.open(root.parent / "v25/O/stand.png").convert("RGBA")
        p = (raw if not i else refine(raw, "C" if i == 3 else "B")).resize((250, 250), k)
        x = 38 + i * 412
        text(a, x, 135, title, 24)
        a.paste(p, (x + 60, 185), p)
        for j, box in enumerate([(57, 84, 133, 140), (121, 143, 197, 199)]):
            z = p.crop(box).resize((380, 280), 0)
            a.paste(z, (x, 465 + j * 303), z)
    a.save(root / "sampling.png")


@lru_cache(None)
def strip(n):
    a = Image.new("RGB", (1536, 448), "#242d42")
    d = ImageDraw.Draw(a)
    for j, name in enumerate(labels):
        x = j * 512
        d.rectangle((x, 0, x + 509, 447), fill="#313c50")
        d.line((x, 413, x + 510, 413), fill="#506079")
        text(a, x + 18, 12, name, 21)
        text(a, x + 18, 416, takes[n][2], 18)
    return a


def panel(work, t):
    n, f = shots[t]
    a = strip(n).copy()
    origin = takes[n][-1]
    folder = work / "lion/garden"
    row = table(folder / "track.csv")[f]
    frame = load(folder, f)
    for j, p in enumerate(versions(frame)):
        b = a.crop((512 * j, 0, 512 * j + 510, 448))
        for foot, dy in [("near", 0), ("far", -9), ("hind", 0), ("back", -8)]:
            spot(b, origin + 2 * float(row[foot + "X"]), 412 + dy * 2, 28, 2 * float(row[foot + "Lift"]))
        x = origin + round(float(row["root"]) * 2) - 192
        assert x + p.getbbox()[0] >= 0 and x + p.getbbox()[2] < 510, (f, x, p.getbbox())
        b.paste(p, (x, 32), p)
        dx = round(2 * float(row["ballX"]))
        dy = round(2 * float(row["ballY"]))
        q = ball(round(dx * 0.16) % 28).resize((58, 58), 0)
        # 吊球在镜外时，吊绳也不能从三栏左上角单独露头。
        if 680 <= f <= 895 and origin + dx + 29 > 0:
            ImageDraw.Draw(b).line((origin + dx, 412 + dy, 5, 44), "#ed945c", 2)
        b.paste(q, (origin + dx - 29, 412 + dy - 29), q)
        text(b, 403, 12, f"F{f:03}", 20)
        a.paste(b, (j * 512, 0))
    return a


def audit(work):
    """取实片与无损画布同格对读，排除切镜；不以运动量代替闪烁判断。"""
    cmd = [
        ff,
        "-v",
        "error",
        "-xerror",
        "-i",
        str(root / "film/precision.mp4"),
        "-vf",
        "scale=1536:448:flags=neighbor",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    changes, errors = [], []
    last = None
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for t, (take, _) in enumerate(shots):
            src = np.asarray(panel(work, t), dtype=np.int16)
            raw = proc.stdout.read(src.size)
            decoded = np.frombuffer(raw, dtype=np.uint8).reshape(src.shape)
            # 每栏去掉标号、分镜名与分隔线。固定镜位下用同一块窗口。
            bands = src[43:411].reshape(368, 3, 512, 3)[:, :, :510]
            error = np.abs(decoded[43:411].reshape(368, 3, 512, 3)[:, :, :510] - bands)
            errors.append(error.mean(axis=(0, 2, 3)))
            if last is not None and shots[t - 1][0] == take:
                still = (bands[:, 0] == last[:, 0]).all(axis=2)
                altered = np.max(np.abs(bands[:, 1:] - last[:, 1:]), axis=3) >= 32
                changes.append((t, *np.count_nonzero(altered & still[:, None], axis=(0, 2))))
            last = bands
        assert not proc.stdout.read() and not proc.wait()
    assert len(changes) == len(shots) - len(takes)
    print("RGB MAE", np.mean(errors, axis=0).round(3))
    for grade, values in zip("BC", np.array(changes).T[1:]):
        print(
            grade,
            "static A / delta >=32: median, P95, peak, peak frame",
            np.percentile(values, [50, 95, 100]).round(1),
            changes[values.argmax()][0],
        )


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert not work.is_relative_to(root.parents[2])
    if "--audit" in sys.argv:
        audit(work)
        sys.exit(0)
    stills()
    encode(work, "precision", len(shots), lambda f: panel(work, f))
