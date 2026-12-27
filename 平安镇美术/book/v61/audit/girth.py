"""转正时的腹线、腰腹与披边错拍、正式片同窗。用 --board 库外路径抽六狮图。"""

import argparse
import sys
from copy import copy
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage61 as stage

import girth61  # isort: skip
import wrist61  # isort: skip

# 每场各选一处胸髋投影重合、一处能同时看到腹线与梢尖的动作。
PROBES = {
    "red": (396, 211),
    "black": (264, 174),
    "gold": (442, 49),
    "white": (375, 161),
    "jade": (280, 141),
    "pink": (344, 129),
}


def plate(p, old=False):
    q = copy(p)
    x, y = p.chest - p.hip
    if old:
        x = max(6, abs(x))
        q.turn = abs(p.turn)
    q.chest = np.array([640 + x / 2, 360 + y / 2])
    q.hip = np.array([640 - x / 2, 360 - y / 2])
    paper = np.full((720, 1280, 3), 255, np.uint8)
    (wrist61.body56.trunk if old else wrist61.trunk)(paper, q)
    return paper[140:560, 384:896]


def step(p, old=False):
    ink = plate(p, old)[:, 224:289, 1] < 235
    assert ink.any(axis=0).all()
    return int(np.abs(np.diff(ink[::-1].argmax(axis=0))).max())


def inspect(lion, f):
    poses, _ = stage.build(lion)
    half, _ = stage.build(lion, 2)
    g = np.array([p.girth for p in poses])
    np.testing.assert_allclose(g, [p.girth for p in half[::2]], atol=1e-9, rtol=0)
    assert np.ptp(g[:, 0]) > 4 and np.ptp(g[:, 1]) > 4
    p = poses[f]
    prior, now = step(p, True), step(p)
    assert prior > 4 >= now, (lion, f, prior, now)

    # 同一幅拆身稿让肩心从髋左穿到髋右，隔离掉换步与前臂的遮挡。
    def cross(dx):
        q = copy(p)
        q.chest = p.chest.copy()
        q.chest[0] = p.hip[0] + dx
        return plate(q).astype(np.int16)

    delta = np.abs(cross(-1e-5) - cross(1e-5))
    assert np.count_nonzero(delta > 10) < 20, (lion, delta.max())
    print(
        lion,
        f,
        "step",
        prior,
        now,
        "cross MAD",
        round(delta.mean(), 4),
        "abdomen / hem",
        g.min(axis=0).round(1),
        g.max(axis=0).round(1),
        flush=True,
    )


def board(dest):
    rows = Image.new("RGB", (1440, 6 * 460), "#fff2da")
    draw = ImageDraw.Draw(rows)
    font = ImageFont.load_default(size=18)
    for i, (lion, (_, f)) in enumerate(PROBES.items()):
        p = stage.pose(lion, f)
        x, y = stage.screen(p, 0.65 * p.hip + 0.35 * p.chest) * 0.75
        # 玄雷立起时把前后两掌和角尖都留在框内。
        w, h = (792, 506) if lion == "black" else (648, 414)
        left, top = round(x - w * 0.46), round(y - h * 0.64)
        for k, filename in enumerate(
            (f"review/flow/{lion}.webm", f"films/{lion}/greet.webm")
        ):
            frames = stage.atelier60.read(stage.ROOT / filename)
            frame = next(fr for j, fr in enumerate(frames) if j == f)
            frames.close()
            assert round(frame.time * 30) == f
            im = Image.fromarray(frame.to_ndarray(format="rgba"))
            cut = im.crop((left, top, left + w, top + h)).resize(
                (720, 460), Image.Resampling.LANCZOS
            )
            rows.paste(cut, (k * 720, i * 460), cut)
        draw.text((20, 460 * i + 16), f"{lion.upper()}   /   F{f:03d}", "#783c29", font)
        draw.line((0, 460 * i, 1440, 460 * i), "#d8b581")
    draw.line((720, 0, 720, rows.height), "#d8b581")
    rows.save(dest, lossless=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=Path)
    args = parser.parse_args()
    assert wrist61.trunk is girth61.trunk
    for lion, (f, _) in PROBES.items():
        inspect(lion, f)
    if args.board:
        board(args.board)
