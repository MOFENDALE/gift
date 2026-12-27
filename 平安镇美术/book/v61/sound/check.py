"""从 v61 运行 python -B -m sound.check [--out 外部目录] [red black ...]。"""

import argparse
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

import stage61  # isort: skip

from . import ACTS, SR, STEP, mix, stems

# 打击和拟音各查一组需要露出起音的帧。第二组另加各自的取信、落信与开笺。
ACCENTS = {
    "red": ((14, 186, 207, 244, 391, 414), (229, 232, 236, 239)),
    "black": ((9, 33, 78, 101, 127, 177, 203, 207, 350), (101, 127, 203, 207)),
    "gold": ((306, 368, 442, 475), (136, 475)),
    "white": ((131, 149, 378), (15, 161, 171, 175, 181, 198)),
    "jade": (
        (24, 85, 141, 185, 231, 264, 297, 425),
        (100, 103, 109, 112, 157, 160, 165, 168, 285, 288, 294, 297),
    ),
    "pink": ((129, 234, 411, 431), (199, 206, 413)),
}


def levels(track):
    return 10 * np.log10(1e-10 + np.mean(track**2, axis=1))


def verify(lion, out):
    act = stage61.CAST[lion]
    poses, prints = stage61.build(lion)
    n = act["n"]
    _, catch, drop, opening = act["beats"]
    assert SR == 48000 and STEP == 1600 and len(poses) == n
    for f, x, y, i in prints:
        foot, h = poses[f].feet[i]
        assert poses[f - 1].feet[i][1] > 0 and h == 0, (lion, f, i)
        assert np.allclose(stage61.screen(poses[f], foot), [x, y])

    drums, foley = stems(lion)
    full = mix(lion)
    assert np.array_equal(drums + foley, full), "重建与分轨相加不一致"
    for track in (drums, foley, full):
        assert track.shape == (n * STEP, 2) and track.dtype == np.float32
        assert track.flags.c_contiguous and np.isfinite(track).all()
        assert not track[[0, -1]].any() and 0.1 < np.max(np.abs(track)) < 1
    assert abs(np.max(np.abs(full)) - 0.85) < 1e-6
    peak4 = np.abs(resample_poly(full, 4, 1, axis=0)).max()
    mono = 10 * np.log10(np.mean(full.mean(1) ** 2) / np.mean(full**2))
    assert peak4 < 1 and mono > -2

    db = np.column_stack([levels(t.reshape(n, -1)) for t in (drums, foley, full)])
    hits, moves = ACCENTS[lion]
    for col, cues in enumerate((hits, (*moves, catch, drop, opening))):
        for f in cues:
            assert db[f, col] - db[f - 1, col] > 3, (lion, f, db[f - 1 : f + 1])
    for f in (catch, drop, opening):
        assert db[f, 2] - db[f - 1, 2] > 4, (lion, f, db[f - 1 : f + 1])
    if lion == "pink":
        assert np.max(db[190:213, 0]) < -45, "喷嚏留空"
    points = sorted({catch, drop, opening, *hits, *moves})
    print(
        lion,
        n,
        "frames",
        len(prints),
        "steps",
        f"peak4={peak4:.4f} mono={mono:.2f} dB",
        sha256(full).hexdigest(),
        flush=True,
    )
    print(" ".join(f"F{f:03d}={db[f, 2]:.1f}" for f in points), "dBFS", flush=True)

    if out:
        for name, track in (("drum", drums), ("foley", foley), ("mix", full)):
            file = out / (lion + ("" if name == "mix" else "-" + name) + ".wav")
            wavfile.write(file, SR, track)
            sr, check = wavfile.read(file)
            assert sr == SR and np.array_equal(check, track)
        with (out / (lion + ".csv")).open(
            "w", encoding="utf-8-sig", newline=""
        ) as stream:
            writer = csv.writer(stream)
            writer.writerow(
                [
                    "frame",
                    "sample",
                    "drums_dBFS",
                    "foley_dBFS",
                    "mix_dBFS",
                    "paw",
                    "letter",
                ]
            )
            letters = dict(
                zip(act["beats"], ("appear", "catch", "drop", "open"), strict=True)
            )
            for f, row in enumerate(db):
                ids = " ".join(str(i) for t, _, _, i in prints if t == f)
                writer.writerow([f, f * STEP, *row.round(2), ids, letters.get(f, "")])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lions", nargs="*")
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
    for lion in args.lions or ACTS:
        verify(lion, args.out)
