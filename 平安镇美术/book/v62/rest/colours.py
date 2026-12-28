"""撑起又趴下和两处触摸回正。读取金绣原谱、复用双底原画，只出另五款。"""

import argparse
from copy import copy
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import hesitation as h
import numpy as np

from costume import shade_fur, smooth, tint  # isort: skip
from ornaments61 import _local, _patch  # isort: skip

MARKS = {
    0: (0, 13, 21, 29, 37, 50, 55, 63, 75, 84, 94, 110, 119),
    21: (0, 3, 6, 8, 10, 12),
    50: (0, 3, 10, 16, 17, 19, 21, 24),
}


def paint(lion, p, raw):
    image = h.doze.tint(lion, p, raw.copy())
    # 合口后，旧保牙区的下沿压在玄雷颏绒上。只在下唇外沿还原冷灰绒色。
    if lion == "black" and p.seal > 0.08:
        box, u, v = _patch(p, *_local(p, 47, 80), 68)
        src = raw[box][:, :, :3]
        fur = shade_fur(src, tint(src, lion, "body"), lion)
        lower = 6 - 13 * p.seal - 0.0026 * (u + 22) ** 2
        weight = np.clip((src[:, :, 1].astype("f") - 88) / 48, 0, 1)
        weight *= (v > lower) & (v < 20) & (np.abs(u) < 61)
        weight *= smooth(p.seal, 0.08, 0.26)
        face = image[box][:, :, :3]
        face[:] = face + (fur.astype("f") - face) * weight[:, :, None] + 0.5
    assert np.array_equal(image[:, :, 3], raw[:, :, 3])
    return image


def sequences():
    full = h.sequence()
    h.check(full)
    shots = {0: full}
    data = h.metadata(full)
    for at in h.CUTS:
        shots[at] = h.release(full, at)
        h.check_release(full, at, shots[at])
        data += h.metadata(shots[at], f"{h.NAME}{at}")
    assert (h.ROOT / "rest/data.js").read_text("utf8") == data
    return shots


def masters(shots, folder):
    # 不读已压缩的金绣成片换色。校验时只重画抽查格，出片时暂存三段无损 RGBA。
    frames = {}
    for at, poses in shots.items():
        if not folder:
            frames[at] = {i: h.doze.master(poses[i]) for i in MARKS[at]}
            continue
        path = folder / f"{h.NAME}{at or ''}.npy"
        shape = (len(poses), 540, 960, 4)
        raw = np.lib.format.open_memmap(path, mode="w+", dtype=np.uint8, shape=shape)
        for i, p in enumerate(poses):
            raw[i] = h.doze.master(p)
        frames[at] = raw
    return frames


def detail(lion, i, p, raw, ref, frame):
    # 支起、压肘和落颊时沿胸轴取同一扇窗，防止误用金绣母稿。
    x, y = np.rint(p.chest * 0.75).astype(int)
    chest = np.s_[y - 22 : y + 90, x - 98 : x + 80, :3]
    assert cv.absdiff(frame[chest], ref[chest]).mean() < 9
    if i in (63, 75, 110):
        # 原画眼帘不变，只关染瞳。比较露出的虹膜，同时检查睫毛和眼白。
        off = copy(p)
        off.lid = 1
        x, y = np.rint(p.face[:2] * 0.75).astype(int)
        eye = np.s_[y - 67 : y + 28, x - 123 : x + 152, :3]
        base = paint(lion, off, raw)[eye]
        difference = cv.absdiff(base, ref[eye])
        iris = difference.max(axis=2) > 12
        assert iris.sum() > 40 and difference[raw[eye][:, :, 2] >= 108].max() <= 1
        assert (
            cv.absdiff(frame[eye], ref[eye])[iris].mean()
            < cv.absdiff(frame[eye], base)[iris].mean()
        )
    if lion == "black" and i in (50, 94):
        # 同一角度的牙列和合口后颏绒，随头倾角取样。
        point = (43, 76) if i == 50 else (44, 89)
        x, y = np.rint(_local(p, *point)).astype(int)
        r, g, b = frame[y - 2 : y + 3, x - 4 : x + 5, :3].mean(axis=(0, 1))
        if i == 50:
            assert r > g > 180 and b > 155
        else:
            assert b > r + 10 and g < 140


def cast(lion, shots, frames, output):
    full = {}
    joins = {}
    for at, poses in shots.items():
        name = f"{h.NAME}{at or ''}"
        path = (output or h.ROOT) / "films" / lion / (name + ".webm")
        raw = frames[at]
        refs = {i: paint(lion, poses[i], raw[i]) for i in MARKS[at]}
        last = len(poses) - 1
        if at:
            assert np.array_equal(refs[0], full[at])
            assert np.array_equal(refs[last], full[0])
        if output:
            images = (
                refs[i] if i in refs else paint(lion, p, raw[i])
                for i, p in enumerate(poses)
            )
            h.doze.encode(path, images, 17 if lion == "jade" else 20)
        if at:
            ends = {0: joins[at], last: joins[0]}
            error = h.doze.bind(h.doze_cuts.verify, N=len(poses))(path, refs, ends)
            print(lion, name, "max error", round(error, 3), flush=True)
        else:
            h.doze.bind(h.doze.verify, N=len(poses))(path, refs)
            full = refs
            for i, f in enumerate(h.read(path)):
                if i in shots:
                    joins[i] = f.to_ndarray(format="rgba")
                if i in (50, 63, 75, 94, 110):
                    detail(
                        lion, i, poses[i], raw[i], refs[i], f.to_ndarray(format="rgba")
                    )
        h.check_contact(path, poses)


def run(output, temp):
    shots = sequences()
    frames = masters(shots, temp)
    for lion in h.doze.IDS[1:]:
        cast(lion, shots, frames, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="库外重建目录，省略则只读复验")
    out = parser.parse_args().out
    if out:
        if out.resolve().is_relative_to(h.ROOT.parents[2]):
            parser.error("请使用库外目录重建")
        out.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=out) as scratch:
            run(out, Path(scratch))
    else:
        run(None, None)
