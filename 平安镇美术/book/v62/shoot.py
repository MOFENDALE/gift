"""固定地面。一次绘制黑白底，复用未压缩的金绣原稿。"""

import argparse
import json
import sys
from copy import copy
from pathlib import Path
from types import FunctionType

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(1, str(ROOT.parent / "v61/daily"))
import gait  # isort:skip
from atelier60 import IDS, catalog, read  # isort:skip
from driver import produce  # isort:skip
from seams import brush, eyes  # isort:skip
from encode import encode  # isort:skip
import drive, girth61, silk, steps  # isort:skip

PROOF = {"turn": [32, 35, 36, 39, 41, 42, 43], "right": [36], "walk": [26]}
NAME = dict(catalog.NAMES, glanceL="在左边听风", glanceR="在右边听风")
paint = FunctionType(
    brush.repaint.__code__,
    dict(brush.repaint.__globals__, paint=silk.bind(brush.paint)),
)


def feather(key, seq):
    # 原先 82 格慢步的尾焰来不及随短步收势。按髋换重时点另排尾尖，
    # 最后十格留给末梢传力。侧听只轻卷梢尖。
    family = steps.LEFT.get(key, key)
    n = len(seq)
    peak = {
        "meet": 14,
        "home": 13,
        "glanceR": 29,
        "run": 8,
        "walk": 19,
        "brake": 14,
        "right": 29,
        "center": 20,
    }[family]
    sweep = {
        "meet": 0.24,
        "home": 0.32,
        "glanceR": 0.08,
        "run": 0.37,
        "walk": 0.46,
        "brake": 0.49,
        "right": 0.50,
        "center": 0.32,
    }[family]
    end = n - (8 if family == "run" else 14)
    notes = (
        (0, 0, 0, 0),
        (peak, sweep * 0.27, sweep, 0),
        ((end + peak) / 2, 0, sweep * 0.21, sweep * 0.53),
        (end, 0, 0, 0),
    )
    stroke = FunctionType(
        silk.prepare.__code__, dict(silk.prepare.__globals__, _NOTES={family: notes})
    )
    return stroke("red", family, seq)


def poses(key):
    n = steps.clips[key][0]
    seq = [steps.pose(key, f) for f in range(n)]
    girth61.prepare("red", seq, 1)
    for f, p in enumerate(seq):
        p.girth *= drive.ease(min(f, n - 1 - f) / 5)
        p.collar = float(drive.ease((p.turn - 1.15) / 0.7))
        p.flow_gain = float(drive.ease((p.turn - 0.24) / 0.72))
        if key in ("meet", "home"):
            p.flow_gain *= float(drive.ease(min(f, n - 1 - f) / 9))
        assert p.scale == 1 and p.dy == 0
    return feather(key, seq)


def actor(p):
    import head62

    draw = FunctionType(
        gait.render.__code__,
        dict(gait.render.__globals__, head58=head62),
        argdefs=gait.render.__defaults__,
    )
    return produce.composite(*(draw(p, 1280, bg) for bg in (0, 255)))[1]


def dress(a, p, lion, key):
    if lion == "red":
        return a
    tip = paint
    if lion == "pink" and p.sign < 0 and p.face[2] < 0.3:
        # 颊花沿原稿的非对称中心入位。左右近远眼的标点在正脸相差三粒。
        shift = 3 * (1 - drive.ease(p.face[2] / 0.3))

        def stamp(rgb, tex, x, *args, **kwargs):
            return brush.stamp(
                rgb,
                tex,
                x + (shift if tex is brush.plate("pink", "cheek") else 0),
                *args,
                **kwargs,
            )

        tip = FunctionType(paint.__code__, dict(paint.__globals__, stamp=stamp))
    rgba = eyes.daily(a.copy(), p, lion, key, tip)
    if p.sign < 0 and p.face[2] < 0.3 and p.lid < 0.91:
        # 正脸两眼大小相同。左转时沿用正稿的着色窗，直到近远关系展开。
        # 仅转移同一原画上的虹膜色差，不混合两副眼睛或眉饰。
        q = copy(p)
        q.face = p.face.copy()
        q.face[2] = -1e-9
        reference = eyes.daily(a.copy(), q, lion, key, paint)
        q.lid = 1
        reference_base = paint(a.copy(), q, lion, key)
        q.face = p.face
        base = tip(a.copy(), q, lion, key)
        y, x = round(p.face[1] * 0.75), round(480 - (p.face[0] - 640) * 0.75)
        eye = np.s_[y - 72 : y + 44, x - 132 : x + 132, :3]
        pigment = reference[eye].astype("f") - reference_base[eye]
        t = drive.ease(p.face[2] / 0.3)
        rgba[eye] = cv.addWeighted(
            rgba[eye], t, np.clip(base[eye] + pigment, 0, 255).astype("uint8"), 1 - t, 0
        )
    if lion == "black":
        import beard

        return beard.repair(rgba, a, p)
    return rgba


def iris(p):
    w, r, gx, gy = p.face[2:6]
    return [
        round(float(i), 4)
        for i in (w * p.sign, r * p.sign, p.lid, gx * p.sign, gy, p.scale)
    ]


def tracks():
    table = {}
    for key, (n, a, b) in steps.clips.items():
        seq = poses(key)
        table[key] = {
            "n": n,
            "title": NAME[key],
            "from": a,
            "to": b,
            "track": [catalog.track(key, p) for p in seq],
            "eyes": [iris(p) for p in seq],
            "move": round(seq[-1].sign * seq[-1].dx),
        }
    for path, name, data in [
        ("tracks.js", "Motion62", table),
        ("proof/data.js", "Proof62", {k: PROOF for k in IDS}),
    ]:
        dest = ROOT / path
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(
            "window."
            + name
            + "="
            + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            + ";\n",
            "utf8",
        )


def shoot(key, scratch, lions, rebuild=False):
    seq = poses(key)
    path = scratch / (key + ".npy")
    shape = (len(seq), 540, 960, 4)
    if not path.exists() or rebuild:
        tmp = path.with_suffix(".partial")
        frames = np.lib.format.open_memmap(tmp, mode="w+", dtype=np.uint8, shape=shape)
        for i, p in enumerate(seq):
            frames[i] = actor(p)
        del frames
        tmp.replace(path)
    rgb = np.load(path, mmap_mode="r")
    assert rgb.shape == shape
    for lion in lions:

        def images(lion=lion):
            for f, p in enumerate(seq):
                a = dress(rgb[f], p, lion, key)
                if f in PROOF.get(key, []):
                    target = ROOT / "proof" / f"{lion}-{key}-{f}.png"
                    target.parent.mkdir(exist_ok=True)
                    target.write_bytes(
                        cv.imencode(".png", cv.cvtColor(a, cv.COLOR_RGBA2BGRA))[
                            1
                        ].tobytes()
                    )
                yield a

        target = ROOT / "films" / lion / (key + ".webm")
        encode(target, images(), 16 if lion == "jade" else 20)
        verify(target, key, lion, seq, rgb)


def verify(target, key, lion, seq, rgb):
    lo, hi, error = 960, 0, 0
    for f, (frame, p, source) in enumerate(zip(read(target), seq, rgb, strict=True)):
        assert abs(float(frame.time) * 30 - f) < 0.03
        a = frame.to_ndarray(format="rgba")
        col = np.nonzero((a[:, :, 3] > 30).any(0))[0]
        lo, hi = min(lo, col[0]), max(hi, col[-1])
        if f in (0, len(seq) // 2, len(seq) - 1) or f in PROOF.get(key, []):
            ref = dress(source, p, lion, key)
            d = cv.absdiff(a, ref)
            error = max(error, np.mean(d[ref[:, :, 3] > 235, :3]))
    assert error < 9 and lo > 0 and hi < 959, (target, lo, hi, error)
    print(lion, key, len(seq), lo, hi, round(error, 2), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", type=Path)
    ap.add_argument("--tracks", action="store_true")
    ap.add_argument(
        "--reuse", action="store_true", help="只在同一版画笔和动作谱内复用临时母版"
    )
    ap.add_argument("--cast", choices=["red", "other", "all"], default="red")
    ap.add_argument("keys", nargs="*")
    args = ap.parse_args()
    if args.tracks:
        tracks()
    if args.keys:
        assert args.scratch and args.scratch.is_absolute()
        args.scratch.mkdir(parents=True, exist_ok=True)
        for k in args.keys:
            shoot(
                k,
                args.scratch,
                {"red": IDS[:1], "other": IDS[1:], "all": IDS}[args.cast],
                not args.reuse,
            )
