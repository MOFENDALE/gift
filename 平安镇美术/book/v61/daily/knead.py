"""小院 · 揉揉软垫。F000…161，原站姿往返。"""

import argparse
import json
from pathlib import Path
from types import FunctionType, SimpleNamespace

import av
import cv2 as cv
import numpy as np

import draw  # isort: skip
import silk
from acting import ROOT, resting, track
from atelier60 import IDS, read
from chart import key
from drive import bell, ease
from driver import body56, produce, shadow

N = 162

# 起腕、着垫、压到最深、卸力。近掌在画左。最后两拍只收掌。
# fmt: off
BEATS = (
    # paw     up/down/press/release     footprint   lift   reach   load
    (3,       10, 29, 34, 48,           642, 666,     56,     11,   .78),
    (1,       34, 47, 51, 64,           827, 620,     45,     13,   .63),
    (3,       50, 61, 65, 88,           654, 665,     46,     10,   .97),
    (1,       65, 75, 82, 103,          837, 623,     35,      8,   .84),
    (3,       90,101,105, 121,          646, 665,     33,      8,   .90),
    (1,      106,115,119, 135,          828, 620,     28,      5,   .72),
    (3,      123,134,137, 149,          661, 643,     35,    -10,   .41),
    (1,      136,147,150, 157,          761, 597,     31,      5,   .3),
)

# Hip, shoulder, load. The neck follows the weight shift, not the paw clock.
BODY = (
    (0,403,433,651,445,.08),(9,396,427,656,450,.17),
    (19,391,421,666,436,.11),(28,399,423,650,453,.28),
    (35,413,431,640,479,.62),(43,420,427,654,462,.31),
    (52,410,422,678,473,.46),(60,401,416,663,458,.32),
    (66,411,425,642,488,.79),(74,418,430,661,469,.46),
    (82,417,424,680,484,.63),(91,412,420,676,480,.55),
    (97,405,418,659,467,.32),(105,411,430,643,485,.67),
    (111,418,427,658,470,.41),(119,410,424,680,482,.59),
    (127,395,427,668,454,.20),(137,399,438,645,463,.39),
    (143,405,440,649,446,.21),(151,407,436,655,453,.22),
    (157,403,431,651,443,.06),(161,403,433,651,445,.08),
)
FACE = (
    (0,698,301,0,.91),(6,693,309,2,.58),(14,705,321,5,.31),
    (22,717,294,7,.41),(30,692,310,1,.37),(37,666,338,-7,.26),
    (45,681,321,-4,.39),(54,701,337,4,.46),(61,695,321,2,.47),
    (68,664,353,-6,.24),(76,675,339,-3,.19),(85,698,361,5,.09),
    (94,694,356,6,.12),(100,680,345,1,.26),(108,661,354,-6,.38),
    (115,680,340,-2,.3),(122,705,351,4,.19),(131,716,304,7,.47),
    (138,700,311,1,.68),(145,687,291,-4,.89),(152,699,305,-1,.96),
    (158,699,299,1,.93),(161,698,301,0,.91),
)
# Gaze leads the two test touches. Let one breath out with closed eyes.
LOOK = (
    (0,0,0,0,0),(4,-.56,.81,0,6),(12,-.78,.95,.1,1),
    (19,-.65,.9,0,9),(29,-.51,.88,.03,1),(34,.14,.75,.07,-3),
    (43,.36,.87,0,3),(51,.22,.81,.11,7),(59,-.36,.69,.17,1),
    (65,-.26,.38,.52,-5),(72,0,0,1,-7),(79,0,0,1,-2),
    (83,0,0,1,6),(88,0,0,1,-6),(92,0,0,.93,-7),
    (99,-.31,.5,.41,-1),(104,-.4,.65,.3,3),(112,-.14,.43,.62,-3),
    (116,0,0,1,-6),(122,0,0,1,-5),(128,.28,-.26,.16,8),
    (132,.29,-.28,0,12),(138,.06,-.07,0,2),(144,0,0,.04,-3),
    (150,0,0,0,6),(156,0,0,0,-1),(161,0,0,0,0),
)
# fmt: on


def pose(f):
    p = resting("stand")
    p.flow_gain = float(ease(min(f, N - 1 - f) / 12))
    p.press = np.zeros(4)
    p.peel = np.zeros(4)
    if not p.flow_gain:
        return p
    hx, hy, cx, cy, p.load = key(f, *BODY)
    p.hip[:] = hx, hy
    p.root[:] = hx - 25, hy - 12
    p.chest[:] = cx, cy
    p.hem += p.flow_gain * (0.22 * (key(f - 4, *BODY)[3] - cy) + 2 * np.sin(0.157 * f))
    x, y, r, jaw = key(f, *FACE)
    gx, gy, p.lid, p.ear = key(f, *LOOK)
    p.face[:] = (x, y, 1, r, gx, gy, jaw)
    p.mood = "pet"

    for i, start, land, peak, off, x, y, h, lead, load in BEATS:
        p.peel[i] += bell(f, start - 4, start, start + 4)
        if f <= start:
            continue
        pt = p.feet[i][0]
        if f >= land:
            pt[:] = x, y
            p.ground[i] = y
            p.press[i] += load * bell(f, land, peak, off)
            continue
        t = (f - start) / (land - start)
        # Roll the tips in, reach, then open them before the pad takes weight.
        lift = (4 * t * (1 - t)) ** 1.7
        pt += (np.array([x, y]) - pt) * ease(t)
        p.ground[i] = pt[1]
        pt += [lead * lift, -h * lift]
        p.feet[i] = (pt, lift * h / 70)
        p.phase[i] = t
    return p


def sequence():
    poses = [pose(f) for f in range(N)]
    draw.girth61.prepare("red", poses, 1)
    silk.prepare("red", "knead", poses)
    return poses


def action(p, i):
    ordinary = body56.action(p, i)
    front, side, press = ordinary[:3]
    if not front or not p.flow_gain:
        return ordinary
    t = p.phase[i]
    lift = p.feet[i][1]
    pad = p.press[i]
    press = min(1, press * (1 - 0.62 * p.flow_gain) + pad)
    curl = 1 - ease((t - 0.38) / 0.37)
    fold = 0.34 * p.peel[i] + 1.13 * lift * curl
    reach = lift * (1 - curl)
    angle = (
        lift * (-0.65 + 1.10 * ease((t - 0.28) / 0.57)) + 0.065 * pad - 0.13 * p.peel[i]
    )
    lag = lift * np.sin(2 * np.pi * t) - 0.35 * pad
    return front, side, press, fold, reach, 0.06 * reach, lag, angle


legs = FunctionType(body56.legs.__code__, dict(body56.legs.__globals__, action=action))
body = SimpleNamespace(legs=legs, trunk=draw.girth61.trunk)
layer = FunctionType(
    draw.layer.__code__,
    dict(draw.layer.__globals__, body56=body),
    argdefs=draw.layer.__defaults__,
)


def matte(p, bg, w=1280):
    img = np.full((w * 9 // 16, w, 3), bg, np.uint8)
    # Compress the existing mat under the weighted wrist.
    for i in (1, 3):
        pad = p.press[i]
        if pad:
            x, y = p.feet[i][0]
            shadow(img, x - 8, y - 4, 64 + 18 * pad, 9 + 5 * pad, 0.34 * pad)
    return layer(img, p)


def base(p):
    return produce.composite(matte(p, 0), matte(p, 255))[1]


def dress(lion, p, raw):
    if lion == "red":
        return raw
    paint = draw.paint_pink if lion == "pink" else draw.paint
    actor = draw.tint(raw.copy(), p, lion, "knead", paint)
    floor = raw[405:]
    shade = floor[:, :, 3] < 160
    actor[405:][shade] = floor[shade]
    return actor


def metadata(poses):
    rows = json.dumps([track(p) for p in poses], separators=(",", ":"))
    return f"""// 30 fps · F000–161 · 先载 daily/data.js
;(() => {{
  const track = {rows}
  for (const id of {json.dumps(IDS)}) {{
    window.Daily61[id].knead = {{ n: track.length, title: '揉揉软垫', from: 'stand', to: 'stand', track }}
  }}
}})()
"""


def build(root, poses):
    # One pair of mattes per pose. Keep the shared 320 MiB in RAM and run
    # only one VP9 encoder at a time.
    images = [base(p) for p in poses]
    for lion in IDS:
        path = root / "films" / lion / "knead.webm"
        frames = (dress(lion, p, a) for p, a in zip(poses, images, strict=True))
        draw.write_frames(path, frames, 17 if lion == "jade" else 23)
        print(lion, path.stat().st_size, flush=True)
    script = root / "daily/knead.js"
    script.parent.mkdir(exist_ok=True)
    script.write_text(metadata(poses), encoding="utf8", newline="\n")


def check_motion(poses):
    stand = resting("stand")
    for p in (poses[0], poses[-1]):
        assert track(p) == track(stand)
        for bg in (0, 255):
            img = matte(p, bg)
            ref = draw.original_layer(np.full_like(img, bg), stand)
            assert np.array_equal(img, ref), ("stand", bg)
    planted = {}
    contacts = 0
    for f, p in enumerate(poses):
        support = {}
        for i, (pt, lift) in enumerate(p.feet):
            if not lift:
                assert pt[1] == p.ground[i]
                if i in planted:
                    assert np.array_equal(pt, planted[i]), (i, f, "slip")
                support[i] = pt
            else:
                assert i % 2 == 1 and pt[1] < p.ground[i] and p.press[i] == 0
        assert len(support) >= 3
        contacts += len(support)
        planted = support
    for i, start, land, peak, _, x, y, _, _, load in BEATS:
        assert poses[start + 1].feet[i][1] and poses[land - 1].feet[i][1]
        assert np.array_equal(poses[land].feet[i][0], (x, y))
        assert poses[peak].press[i] == load
        assert action(poses[peak], i)[2] > action(poses[land], i)[2]
    line = np.stack([silk.spine(p) for p in poses])
    assert np.allclose(
        np.linalg.norm(np.diff(line, axis=1), axis=2), silk.LENGTH / len(silk.T)
    )
    tip = line[:, -1] - line[:, 0]
    step = np.max(np.linalg.norm(np.diff(tip, axis=0), axis=1))
    assert step < 24 and np.ptp(tip[:, 0]) > 20
    print(
        "support / tail range / peak step",
        contacts,
        np.ptp(tip, axis=0),
        step,
        flush=True,
    )


def check(root, poses):
    assert (root / "daily/knead.js").read_text("utf8") == metadata(poses)
    refs = {f: base(poses[f]) for f in (0, 19, 34, 40, 55, 70, 83, 95, 119, 141, N - 1)}
    for lion in IDS:
        path = root / "films" / lion / "knead.webm"
        with av.open(path) as src:
            v = src.streams.video[0]
            assert len(src.streams) == 1 and v.name == "vp9" and v.average_rate == 30
            assert [f for f, pkt in enumerate(src.demux(v)) if pkt.is_keyframe] == list(
                range(0, N, 15)
            )
        previous = None
        worst = np.zeros(3)
        for f, (frame, p) in enumerate(zip(read(path), poses, strict=True)):
            assert abs(frame.time * 30 - f) < 0.016
            raw = frame.to_ndarray(format="rgba")
            assert raw.shape == (540, 960, 4) and not np.array_equal(previous, raw)
            previous = raw
            alpha = raw[:, :, 3]
            assert max(alpha[[0, -1]].max(), alpha[:, [0, -1]].max()) <= 12
            assert np.sum(alpha > 224) > 85_000
            if f in refs:
                ref = dress(lion, p, refs[f])
                ink = ref[:, :, 3] > 224
                gap = cv.absdiff(alpha, ref[:, :, 3])
                rgb = cv.absdiff(raw[ink, :3], ref[ink, :3]).mean()
                x, y = np.rint(silk.spine(p)[61, :2] * 0.75).astype(int)
                fringe = gap[y - 58 : y + 58, x - 58 : x + 58].mean()
                assert gap.mean() < 1 and fringe < 3 and rgb < 10, (
                    lion,
                    f,
                    rgb,
                    fringe,
                )
                worst = np.maximum(worst, [gap.mean(), fringe, rgb])
        print(lion, N, "max alpha / tail / RGB mean error", worst, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT)
    parser.add_argument(
        "--check", action="store_true", help="only check existing files"
    )
    args = parser.parse_args()
    seq = sequence()
    check_motion(seq)
    if not args.check:
        build(args.out, seq)
    check(args.out, seq)
