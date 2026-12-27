"""从 v61 运行 python -B -m sound.check [--out 外部目录] [--films 片根目录] [red black ...]。"""

import argparse
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

import stage61  # isort: skip

from . import ACTS, SR, STEP, mix, stems
from .timbre import Foley, Stage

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


class Meter(Stage):
    """在直达声上逐击计量，防止同拍锣声、相邻脚步和院响遮掉错误。"""

    def play(self, f, x, *args):
        start = round(f * STEP)
        dry = self.mix[start : start + len(x)]
        dry.fill(0)
        super().play(f, x, *args)
        # V55 有起音包络，首样为零，下一样已发声。
        assert not dry[0].any() and dry[1].any(), f
        assert dry[:, 0] @ dry[:, 1] > 0, f
        energy = dry**2
        left, right = energy.sum(axis=0)
        pan = (right - left) / (right + left)
        power = np.cumsum(np.r_[0, energy.mean(axis=1)])
        w = SR // 50
        db = 10 * np.log10((power[w:] - power[:-w]).max() / w)
        self.hits.append((start, db, pan))


def check_steps(lion, poses, prints, out):
    # 探桩中段的试触仍在一次摆掌内。只收摆掌结束、离地量归零的落点。
    contacts = {
        (f, i)
        for f, p in enumerate(poses)
        if f
        for i, (_, lift) in enumerate(p.feet)
        if not lift and not p.phase[i] and poses[f - 1].feet[i][1] > 0
    }
    planned = {(t, i) for t, _, _, i in prints}
    assert len(contacts) == len(prints) and contacts == planned, (
        lion,
        contacts ^ planned,
    )
    room = Meter(ACTS[lion][2] + 1, len(poses))
    room.hits = []
    Foley(room).footsteps(lion)
    hits = iter(room.hits)
    act = stage61.CAST[lion]
    _, catch, drop, _ = act["beats"]
    fronts = {
        (land, i)
        for kick, moves, _ in act["air"]
        if catch < kick < drop
        for i, _, land in moves
        if i % 2
    }
    rows = []
    for f, x, y, i in prints:
        p = poses[f]
        assert np.allclose(stage61.screen(p, p.feet[i][0]), [x, y])
        near = i in ((0, 1) if p.turn < 0 else (2, 3))
        g = (-27 if i % 2 else -30) + (y - 570) / 37 - int(not near)
        if (f, i) in fronts:
            # 首掌前一帧仍完全腾空，第二掌落下时已有支撑。
            g += 3 if all(h for _, h in poses[f - 1].feet) else 1
        if drop - 2 <= f <= drop:
            g -= 7
        wood = None
        if lion == "red" and 229 <= f <= 239:
            g = -21 - 0.4 * (f - 229)
        elif lion == "black" and f in (101, 127, 203, 207):
            g, wood = -21, -23
        elif lion == "white" and 171 <= f <= 183:
            g = -22 - 0.44 * (f - 171)
        elif lion == "jade" and 100 <= f <= 254:
            g, wood = -26, -20 if i % 2 else -23
        elif lion == "jade" and 285 <= f <= 297:
            g = -21 - 0.4 * (f - 285)
        elif lion == "pink":
            if 141 <= f <= 149:
                g = -26 - 0.54 * (f - 141)
            elif f < 45 or 164 < f < 200:
                g -= 6
        paw = g - 9 if lion == "white" else g
        parts = [("paw", paw), ("cloth", paw - 13)]
        if wood is not None:
            parts.insert(0, ("wood", wood))
        if lion == "white":
            parts.append(("snow", g - 3))
        for name, level in parts:
            hit = next(hits, None)
            assert hit is not None, (lion, f, i, name)
            sample, db, pan = hit
            want = f * STEP + (336 if name == "cloth" else 0)
            assert (
                sample == want
                and abs(db - level) < 1e-6
                and abs(640 + 800 * pan - x) < 1e-6
            ), (lion, f, i, name, (sample, db, pan), (want, level, (x - 640) / 800))
            rows.append(
                (
                    f,
                    i,
                    round(x, 3),
                    round(y, 3),
                    int(near),
                    name,
                    sample,
                    round(db, 4),
                    round(pan, 6),
                )
            )
    assert next(hits, None) is None, lion
    if out:
        with (out / f"{lion}-steps.csv").open(
            "w", encoding="utf-8-sig", newline=""
        ) as stream:
            writer = csv.writer(stream)
            writer.writerow(
                ["frame", "paw", "x", "y", "near", "part", "sample", "dry_dBFS", "pan"]
            )
            writer.writerows(rows)


def check_film(file, pcm):
    """与 finish61.compose 同机同版编码器比对包体。只读合片，不写声轨。"""
    import av

    opus = av.CodecContext.create("libopus", "w")
    opus.sample_rate, opus.bit_rate, opus.thread_count = SR, 128000, 1
    opus.layout, opus.format = "stereo", "s16"
    frame = av.AudioFrame.from_ndarray(
        pcm.reshape(1, -1), format="flt", layout="stereo"
    )
    frame.sample_rate = SR
    ref = opus.encode(frame) + opus.encode()
    count = 0
    with av.open(file) as src:
        audio = src.streams.audio[0].codec_context
        audio.thread_count = 1
        assert audio.extradata == opus.extradata, file
        packets = (p for p in src.demux(audio=0) if p.size)
        for i, (p, q) in enumerate(zip(packets, ref, strict=True)):
            assert bytes(p) == bytes(q), (file, i, count // STEP)
            for block in p.decode():
                dt = float(block.pts * block.time_base) - count / SR
                assert abs(dt) <= 0.001, (file, i, dt)
                count += block.samples
    assert count == len(pcm), (file, count, len(pcm))
    print(file, len(ref), "Opus packets OK", flush=True)


def verify(lion, out, films=None):
    act = stage61.CAST[lion]
    poses, prints = stage61.build(lion)
    n = act["n"]
    _, catch, drop, opening = act["beats"]
    assert SR == 48000 and STEP == 1600 and len(poses) == n
    check_steps(lion, poses, prints, out)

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

    if films:
        check_film(films / lion / "greet.webm", full)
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
    p.add_argument("--films", type=Path, help="可选，逐包核对根目录下各狮的 greet.webm")
    args = p.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
    for lion in args.lions or ACTS:
        verify(lion, args.out, args.films)
