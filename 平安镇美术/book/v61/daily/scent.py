"""闻闻你的手。视线先落在画左的手，胡须靠前，第二口轻嗅后用颊侧蹭过。"""

import json
import sys
from pathlib import Path

import numpy as np

import doze  # isort: skip
import girth61
import silk
from acting import resting, track
from atelier60 import IDS, LIB, read
from chart import key
from drive import ease
from encode import encode

N = 96


def pose(f):
    p = resting("stand")
    p.flow_gain = float(ease(min(f, N - 1 - f) / 10))
    if not p.flow_gain:
        return p
    # 眼球先行，头两下嗅闻长短不同，沿着手心抬颊，不在中途回正。
    # fmt: off
    gx, gy, p.ear, p.lid = key(
        f, (0,0,0,0,0), (4,-.78,.55,9,0), (8,-.82,.57,3,0),
        (14,-.74,.46,1,0), (21,-.5,.43,5,.05), (28,-.46,.37,1,.08),
        (34,-.37,.41,2,.1), (41,-.36,.28,-4,.21), (46,-.2,.22,-6,.94),
        (49,0,0,-8,1), (62,0,0,-11,1), (66,0,0,-8,.97),
        (73,-.45,-.44,1,.17), (77,-.5,-.41,4,0), (84,-.55,-.41,0,0),
        (89,-.14,-.08,1,0), (94,0,0,0,0))
    x, y, yaw, angle, jaw = key(
        f, (0,698,301,1,0,.91), (3,698,301,1,0,.9),
        (10,685,294,.94,-4,.57), (16,667,318,.86,-7,.31),
        (26,637,350,.78,-5,.14), (30,633,345,.77,-4,.17),
        (35,624,353,.76,-3,.13), (39,622,350,.76,-3,.16),
        (47,608,344,.8,-8,.21), (58,615,311,.89,-16,.24),
        (64,630,302,.92,-17,.26), (73,657,306,.95,-10,.41),
        (80,679,297,.95,-5,.63), (90,698,304,1,1,.9), (95,698,301,1,0,.91))
    hx, hy, cx, cy, p.load, hem = key(
        f, (0,403,433,651,445,.08,0), (5,404,433,651,445,.08,0),
        (14,400,431,644,446,.11,-1), (26,394,426,626,467,.38,2),
        (35,395,425,621,474,.46,5), (41,395,426,619,472,.44,4),
        (51,386,430,607,466,.36,7), (64,388,434,617,442,.19,1),
        (74,394,435,630,449,.25,-3), (84,402,434,646,442,.09,1),
        (90,404,432,652,445,.08,2), (95,403,433,651,445,.08,0))
    # fmt: on
    p.face[:] = x, y, yaw, angle, gx, gy, jaw
    p.hem += hem
    p.seal = float(
        key(
            f,
            (0, 0),
            (10, 0.08),
            (24, 0.94),
            (29, 0.87),
            (35, 1),
            (63, 1),
            (74, 0.72),
            (90, 0),
        )[0]
    )
    p.far_ear = float(
        key(
            f,
            (0, 0),
            (5, 1),
            (11, 6),
            (24, 0),
            (41, -2),
            (56, -10),
            (69, -5),
            (78, 3),
            (94, 0),
        )[0]
    )
    p.hip[:] = hx, hy
    p.chest[:] = cx, cy
    p.root[:] = hx - 25, hy - 12
    p.mood = "pet"
    return p


def sequence():
    poses = [pose(f) for f in range(N)]
    girth61.prepare("red", poses, 1)
    return silk.prepare("red", "scent", poses)


def build(folder):
    poses = sequence()
    rows = [track(p) for p in poses]
    assert rows[0] == rows[-1] == LIB["idle"]["track"][0]
    assert all(
        np.array_equal(xy, poses[0].feet[i][0]) and not lift
        for p in poses
        for i, (xy, lift) in enumerate(p.feet)
    )
    data = dict(n=N, title="闻闻你的手", track=rows, **{"from": "stand", "to": "stand"})
    sources = [doze.master(p) for p in poses]
    assert np.array_equal(sources[0], sources[-1])
    for lion in IDS:
        assert np.array_equal(
            doze.tint(lion, poses[0], sources[0].copy()),
            doze.tint(lion, poses[-1], sources[-1].copy()),
        )
        frames = (
            doze.tint(lion, p, src.copy())
            for p, src in zip(poses, sources, strict=True)
        )
        path = folder / lion / "scent.webm"
        encode(path, frames, 17 if lion == "jade" else 23)
        for f, (raw, p) in enumerate(zip(read(path), poses, strict=True)):
            assert abs(raw.time * 30 - f) < 0.016
            rgba = raw.to_ndarray(format="rgba")
            assert rgba[:, :, 3].max() == 255
            if f in (0, 26, 44, 47, 58, 71, 76, 95):
                ref = doze.tint(lion, p, sources[f].copy())
                mask = ref[:, :, 3] > 224
                assert np.abs(ref[mask, :3].astype(int) - rgba[mask, :3]).mean() < 10
        assert f == N - 1
        print(lion, path.stat().st_size, flush=True)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (folder / "scent.js").write_text(
        "for(const cat of Object.values(window.Daily61)) cat.scent=" + payload + ";\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    build(Path(sys.argv[1]))
