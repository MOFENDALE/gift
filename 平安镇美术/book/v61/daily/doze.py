"""枕掌听声。由同一组黑白底原画逐款着色，脚位、触区与三槽接 V5.8 down。"""

import argparse
import json
from copy import copy
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryFile
from types import FunctionType, SimpleNamespace

import av
import cv2 as cv
import numpy as np

import draw  # isort: skip
import silk
from atelier60 import IDS, LIB, catalog, read
from chart import key
from driver import head56, produce
from encode import encode
from ornaments61 import _beard, smooth
from rest58 import head, resting

N = 192
OUT = draw.ROOT / "films"
EYES = head56.old.eyes


def sequence():
    # 吸气肩先开，肋下稍迟。听清时屏住，重新埋头后才长呼一口气。
    t = np.arange(N)
    # fmt: off
    breath = key(t, (0,0), (10,.34), (35,-.81), (61,1), (78,.05),
                 (87,.12), (100,.16), (125,-1), (152,.82), (180,-.26), (191,0))[:,0]
    # 颊先寻近掌，重新落下时往腕窝再挪一点。第四列为头倾角，第五列为颏绒承压量。
    skull = key(t, (0,754,438,4,1), (9,751,435,3.5,.93), (17,735,437,.8,.95),
                (30,711,449,-5,1.18), (38,709,450,-5.6,1.2), (61,711,448,-5.1,1.15),
                (78,710,449,-5.3,1.18), (85,712,448,-5.6,1.13), (97,729,420,-8,.58),
                (105,731,421,-7.1,.59), (116,726,432,-5,.79), (129,703,450,-4,1.21),
                (139,706,449,-5.4,1.18), (157,710,447,-5,1.12), (169,712,448,-4.6,1.14),
                (182,743,437,2.4,.95), (191,754,438,4,1))
    # 耳先转，远耳迟四拍，眼只开一线。抬颏时没有第二次张口。
    ears = key(t, (0,-6,-6), (17,-8,-6), (33,-14,-11), (48,-12,-10), (74,-13,-11),
               (80,7,-9), (84,3,-1), (94,4,-4), (100,1,-5), (116,-8,-6),
               (130,-14,-12), (142,-12,-10), (166,-12,-10), (182,-5,-6), (191,-6,-6))
    gaze = key(t, (0,0,0,0), (9,-.04,.35,.12), (18,-.26,.51,.54),
               (26,0,0,1), (81,0,0,1), (88,.12,-.1,.69), (94,.5,-.35,.43),
               (100,.48,-.33,.47), (105,.28,-.04,.52), (110,.1,.1,.7), (119,0,0,1),
               (167,0,0,1), (176,-.12,.29,.69), (184,-.09,.28,.16), (191,0,0,0))
    seal = key(t, (0,0), (6,.04), (22,1), (173,1), (184,.18), (191,0))[:,0]
    gain = key(t, (0,0), (20,1), (170,1), (191,0))[:,0]
    # fmt: on
    poses = []
    for f in t:
        p = resting("down")
        # 两端直接取旧趴姿，防止插值余量令画笔误入换层分支。
        p.flow_gain = p.seal = 0.0
        p.far_ear = p.ear
        if 0 < f < N - 1:
            p.flow_gain = gain[f]
            p.seal = float(seal[f])
            x, y, r, p.nest = skull[f]
            p.face[:4] = x, y, 1, r
            p.face[4], p.face[5], p.lid = gaze[f]
            p.ear, p.far_ear = ears[f]
            inhale = breath[f]
            flank = breath[max(0, f - 5)] * p.flow_gain
            lift = 1 - p.nest
            p.chest += [0.24 * (x - 754), -7 * inhale - 15 * lift]
            p.hip += [-2.2 * flank, -3.5 * flank]
            p.root[:] = p.hip - (25, 12)
            p.load -= 0.055 * inhale + 0.22 * lift
            p.hem = -4.5 * flank
        poses.append(p)
    draw.girth61.prepare("red", poses, 1)
    return silk.prepare("red", "doze", poses)


@lru_cache(1)
def lip():
    # 01 双倍底稿局部的横坐标、须底、下齿根与合口线。嘴角留在原处。
    # fmt: off
    return key(np.arange(80, 514),
               (80,220,220,220), (94,216,216,216), (119,204,247,221),
               (160,190,277,224), (190,178,293,224), (246,148,307,221),
               (285,132,310,216), (333,111,305,209), (349,105,301,206),
               (375,116,296,202), (410,125,285,196), (450,140,266,187),
               (477,147,242,178), (490,149,211,171), (506,157,157,157),
               (513,160,160,160)).astype("f").T
    # fmt: on


def mouth(tex, close):
    if not close:
        return tex
    upper, lower, line = lip()
    y, x = np.mgrid[0:390, 80:514].astype("f")
    a = upper + close * (line - upper)
    b = lower + close * (line - lower)
    # 上须覆下，齿弧抬入须后。边沿以外保留鼻卷和颏尖。
    v = np.where(
        y < a,
        y - (a - upper) * np.clip((y - 52) / (a - 52), 0, 1),
        np.where(
            y >= b,
            y + (lower - b) * np.clip((375 - y) / (375 - b), 0, 1),
            upper + (y - a) * (lower - upper) / np.maximum(b - a, 0.01),
        ),
    )
    tex[700:1090, 840:1274] = cv.remap(tex, x + 760, v + 700, cv.INTER_LINEAR)
    return tex


def bind(fn, **layers):
    return FunctionType(
        fn.__code__, dict(fn.__globals__, **layers), fn.__name__, fn.__defaults__
    )


def face(img, p):
    """沿用 head56.face 的画布与姿态，斜前 01 稿可用 p.seal 从 0 收口到 1。"""
    close = float(getattr(p, "seal", 0))
    delay = getattr(p, "far_ear", p.ear) - p.ear
    if not (close or delay) or not 0.76 <= p.face[2] <= 1:
        return head56.face(img, p)

    def expression(name, *args):
        tex = EYES.expression(name, *args)
        return mouth(tex, close) if name == "01" else tex

    def projection(*args):
        mesh = EYES.face53.projection(*args)
        if not delay:
            return mesh
        # 远耳在 01 稿画右。沿原耳根衰减，额镜和颊上的钱不跟耳尖走。
        moved = mesh.copy()
        v, u = np.indices(mesh.shape[:2], dtype="f") * 7
        sway = delay * np.clip((228 - v) / 133, 0, 1) * np.clip((u - 562) / 77, 0, 1)
        moved[:, :, 0] += sway * (475 - u) / 205
        moved[:, :, 1] += sway
        return moved

    # 只处理本次采样。保留 V54 眼帘与 V58 压颏，不改公用画笔。
    if p.face[2] < 0.93:
        # 闻嗅时下颌仍沿斜前稿转，避免 0.76 附近正面牙床重新露出。
        p = copy(p)
        p.turn_ink = lambda w, u, v, front, angled: angled
    brush = bind(EYES.face53.face, expression=expression, projection=projection)
    awake = bind(EYES.face, face53=SimpleNamespace(face=brush))
    return awake(img, p)


pillow = bind(head, head56=SimpleNamespace(face=face))
layer = silk.bind(bind(draw.layer, head=pillow))


def master(p):
    black, white = (layer(np.full((720, 1280, 3), c, np.uint8), p) for c in (0, 255))
    return produce.composite(black, white)[1]


def tint(lion, p, rgba):
    if lion == "red":
        return rgba
    # 合唇后，原先用于保留牙齿的暖色窗中出现了上须。只压回穿白的绒毛。
    close = smooth(getattr(p, "seal", 0), 0, 0.42) if lion == "black" else 0
    if close:
        box, hair, ink = _beard(rgba, p)
    floor = rgba[405:]
    old = floor.copy()
    draw.tint(rgba, p, lion, "doze", draw.paint_pink if lion == "pink" else draw.paint)
    if close:
        win = rgba[box][:, :, :3]
        pale = np.clip((win.astype("f") - [130, 118, 69]) / [42, 37, 44], 0, 1)
        weight = hair * close * pale.prod(axis=2, keepdims=True)
        win[:] = win + (np.minimum(ink, win) - win) * weight + 0.5
    shadow = old[:, :, 3] < 160
    floor[shadow] = old[shadow]
    return rgba


def metadata(poses):
    shot = {
        "n": N,
        "title": "枕掌听声",
        "from": "down",
        "to": "down",
        "track": [catalog.track("doze", p) for p in poses],
    }
    data = json.dumps(shot, ensure_ascii=False, separators=(",", ":"))
    return f";(() => {{\n  const shot = {data}\n  for (const lion of Object.values(window.Daily61)) lion.doze = shot\n}})()\n"


def check(poses):
    down = resting("down")
    for p in poses:
        for (xy, lift), (anchor, _) in zip(p.feet, down.feet, strict=True):
            assert not lift and np.array_equal(xy, anchor)
        row = catalog.track("doze", p)
        assert len(row[4]) == 3 and all(len(slot) == 5 for slot in row[4])
        assert [slot[-1] for slot in row[4]] == [1, 0, 1]
    for p in (poses[0], poses[-1]):
        assert (
            catalog.track("doze", p)
            == LIB["settle"]["track"][-1]
            == LIB["rise"]["track"][0]
        )
        for bg in (0, 255):
            plate = np.full((720, 1280, 3), bg, np.uint8)
            assert np.array_equal(
                layer(plate.copy(), p), draw.original_layer(plate, down)
            )
    assert poses[80].lid == 1 and poses[80].ear > poses[80].far_ear
    assert poses[94].lid < 0.5 and poses[129].nest > 1
    assert all(p.seal == 1 for p in poses[22:174])
    tail = np.stack([silk.spine(p) for p in poses])
    assert np.allclose(
        np.linalg.norm(np.diff(tail, axis=1), axis=2), silk.LENGTH / len(silk.T)
    )
    tip = tail[:, -1, :2] - tail[:, 0, :2]
    swing = np.linalg.norm(tip - tip[0], axis=1)
    assert swing.max() > 5 and 96 <= swing.argmax() <= 118
    assert max(swing[:75].max(), swing[140:].max()) < 0.01
    print("doze", len(poses), "tail", swing.argmax(), round(swing.max(), 2), flush=True)


def verify(path, refs):
    with av.open(path) as video:
        s = video.streams.video[0]
        assert len(video.streams) == 1 and s.name == "vp9" and s.average_rate == 30
        assert [i for i, p in enumerate(video.demux(s)) if p.is_keyframe] == list(
            range(0, N, 15)
        )
    assert np.array_equal(refs[0], refs[N - 1])
    errors = []
    prev = None
    for i, frame in zip(range(N), read(path), strict=True):
        assert abs(30 * frame.time - i) < 0.016
        rgba = frame.to_ndarray(format="rgba")
        assert rgba.shape == (540, 960, 4)
        assert not np.array_equal(prev, rgba), (path, "duplicate", i)
        prev = rgba
        a = rgba[:, :, 3]
        assert max(a[[0, -1]].max(), a[:, [0, -1]].max()) < 5, (path, i)
        if i in refs:
            ref = refs[i]
            mask = ref[:, :, 3] > 224
            assert cv.absdiff(ref[:, :, 3], a).mean() < 1
            errors.append(cv.absdiff(rgba[mask, :3], ref[mask, :3]).mean())
    assert max(errors) < 10 and len(errors) == len(refs), errors
    print(path.parent.name, path.stat().st_size, round(max(errors), 3), flush=True)


def run(folder):
    poses = sequence()
    check(poses)
    marks = (0, 18, 36, 80, 94, 107, 129, 178, N - 1)
    if not folder:
        assert Path(__file__).with_suffix(".js").read_text("utf8") == metadata(poses)
        samples = {i: master(poses[i]) for i in marks}
        for lion in IDS:
            verify(
                OUT / lion / "doze.webm",
                {i: tint(lion, poses[i], a.copy()) for i, a in samples.items()},
            )
        return

    folder.mkdir(parents=True, exist_ok=True)
    # 单一无损缓冲，六色只算一次双底。每次仅保留一款的抽查窗和一个编码器。
    with TemporaryFile(dir=folder) as source:
        for i, p in enumerate(poses):
            source.write(master(p))
            if i % 48 == 47:
                print("matte", i + 1, flush=True)

        def frames(lion, refs):
            source.seek(0)
            for i, p in enumerate(poses):
                raw = np.fromfile(source, np.uint8, 540 * 960 * 4).reshape(540, 960, 4)
                rgba = tint(lion, p, raw)
                if i in marks:
                    refs[i] = rgba
                yield rgba

        for lion in IDS:
            refs = {}
            path = folder / lion / "doze.webm"
            encode(path, frames(lion, refs), 17 if lion == "jade" else 20)
            verify(path, refs)
    (folder / "doze.js").write_text(metadata(poses), encoding="utf8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="库外重建目录，省略则检验正式片")
    args = parser.parse_args()
    if args.out and args.out.resolve().is_relative_to(draw.ROOT.parents[2]):
        parser.error("请使用库外目录重建")
    run(args.out)
