"""枕掌中途被轻触。首格仍是原片触点，末格回到 down。"""

import argparse
import json
from copy import deepcopy
from pathlib import Path

import cv2 as cv
import numpy as np

import doze  # isort: skip
import girth61
import relax
from atelier60 import IDS, LIB, catalog, read
from drive import ease
from encode import encode

STOPS = (44, 96, 144)
N = 18


def release(source, f):
    # 先按原动作多走几格，再把各部位带回趴姿。半睁时保留原来的颈部上扬。
    poses = deepcopy(source[f : f + N])
    down = source[0]
    poses[-1] = deepcopy(down)
    for i, p in enumerate(poses[1:-1], 1):

        def settle(a, b, start, end, tick=i):
            return a + (b - a) * ease((tick - start) / (end - start))

        # 近耳先拂起，远耳晚两格。第二次枕掌更沉，眼帘晚一格才动。
        p.ear = settle(settle(p.ear, max(2, p.ear + 5), 0, 4), down.ear, 4, 16)
        p.far_ear = settle(settle(p.far_ear, -1, 2, 7), down.ear, 7, 17)
        p.lid = settle(p.lid, 0, 3 if f == 144 else 2, 15)
        glance = np.array([0.17 if f == 96 else -0.15, -0.09])
        p.face[4:6] = settle(settle(p.face[4:6], glance, 1, 7), 0, 7, 16)
        p.face[:4] = settle(p.face[:4], down.face[:4], 2, 17)
        lift = np.sin(np.pi * max(0, i - 2) / 15) ** 2
        p.face[1] -= 6 * lift
        p.nest = settle(p.nest, 1, 2, 17) - 0.12 * lift
        p.seal = settle(p.seal, 0, 8, 17)
        p.chest = settle(p.chest, down.chest, 2, 16)
        p.chest[1] -= 3 * lift
        p.load = settle(p.load, down.load, 2, 16) - 0.05 * lift
        p.hip = settle(p.hip, down.hip, 4, 17)
        p.root[:] = p.hip - (25, 12)
        p.hem = settle(p.hem, 0, 5, 17)
        p.flow_gain = settle(1, 0, 3, 17)

    # 带入触摸前的承重记录。首格沿用原披边，尾尖的余势由同一条原谱给出。
    girth61.prepare("red", deepcopy(source[f - 9 : f]) + poses, 1)
    poses[0].girth = source[f].girth.copy()
    return relax.prepare(source, f, poses)


def track(source, f, poses):
    rows = [catalog.track("doze", p) for p in poses]
    assert rows[0] == catalog.track("doze", source[f])
    assert rows[-1] == LIB["rise"]["track"][0] == LIB["settle"]["track"][-1]
    assert poses[2].ear > poses[0].ear and poses[2].lid == source[f + 2].lid
    assert poses[14].lid < 0.02
    for p, row in zip(poses, rows, strict=True):
        assert [item[-1] for item in row[4]] == [1, 0, 1]
        for (xy, lift), (foot, _) in zip(p.feet, source[0].feet, strict=True):
            assert not lift and np.array_equal(xy, foot)
    return {"title": "枕掌回望", "n": N, "from": "down", "to": "down", "track": rows}


def verify(path, refs, joins):
    errors = []
    prev = None
    for i, frame in zip(range(N), read(path), strict=True):
        pic = frame.to_ndarray(format="rgba")
        assert pic.shape == (540, 960, 4) and abs(frame.time * 30 - i) < 0.016
        assert not np.array_equal(prev, pic)
        prev = pic
        alpha = pic[:, :, 3]
        assert max(alpha[[0, -1]].max(), alpha[:, [0, -1]].max()) < 5
        if i in refs:
            for ref in [refs[i], joins[i]] if i in joins else [refs[i]]:
                assert cv.absdiff(ref[:, :, 3], alpha).mean() < 1
                mask = ref[:, :, 3] > 224
                errors.append(cv.absdiff(ref[mask, :3], pic[mask, :3]).mean())
    assert max(errors) < 10, (path, errors)
    return max(errors)


def run(folder):
    source = doze.sequence()
    data = {}
    files = folder or doze.OUT
    joins = {
        lion: {
            i: frame.to_ndarray(format="rgba")
            for i, frame in enumerate(read(doze.OUT / lion / "doze.webm"))
            if i in (0, *STOPS)
        }
        for lion in IDS
    }
    down = doze.master(source[0])
    for f in STOPS:
        name = f"doze{f}"
        poses = release(source, f)
        data[name] = track(source, f, poses)
        marks = (0, 4, 9, 13, N - 1)
        raw = {i: doze.master(poses[i]) for i in (range(N) if folder else marks)}
        assert np.array_equal(raw[0], doze.master(source[f]))
        assert np.array_equal(raw[N - 1], down)
        errors = []
        for lion in IDS:
            path = files / lion / (name + ".webm")
            refs = {i: doze.tint(lion, poses[i], raw[i].copy()) for i in marks}
            for i, p in ((0, source[f]), (N - 1, source[0])):
                assert np.array_equal(refs[i], doze.tint(lion, p, raw[i].copy()))
            if folder:
                frames = (
                    refs[i] if i in refs else doze.tint(lion, p, raw[i].copy())
                    for i, p in enumerate(poses)
                )
                encode(path, frames, 17 if lion == "jade" else 20)
            ends = {0: joins[lion][f], N - 1: joins[lion][0]}
            errors.append(verify(path, refs, ends))
        print(name, "6 x", N, "max error", round(max(errors), 3), flush=True)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    text = f";for(const lion of Object.values(window.Daily61))Object.assign(lion,{payload})\n"
    if folder:
        (folder / "doze_cuts.js").write_text(text, encoding="utf8", newline="\n")
    else:
        assert Path(__file__).with_suffix(".js").read_text("utf8") == text


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="库外重建目录，省略则检验正式片")
    args = parser.parse_args()
    if args.out and args.out.resolve().is_relative_to(doze.draw.ROOT.parents[2]):
        parser.error("请使用库外目录重建")
    run(args.out)
