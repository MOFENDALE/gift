"""Extract relative directions, foot pitch and trunk offsets from CMU 07_01. Optional; see README."""

import csv
import hashlib
import sys
from pathlib import Path

import c3d
import numpy as np


def take(file):
    assert (
        hashlib.sha256(file.read_bytes()).hexdigest()
        == "995a448a7cc362a192186a12a60ee2adc0743e9b4dca0448b720eacff5aa9060"
    )
    with file.open("rb") as fp:
        src = c3d.Reader(fp)
        assert src.point_rate == 120
        data = np.stack([points for _, points, _ in src.read_frames()])
        assert data.shape == (316, 41, 5) and data[:, :, 3].min() >= 0
        d = {
            k.split(":")[-1].strip(): a[:, :3].astype(float)
            for k, a in zip(src.point_labels, data.swapaxes(0, 1))
        }

    # Forward, toward camera, up. Subtract the slight rise of the laboratory floor.
    def mean(*names):
        return np.mean([d[k] for k in names], 0)

    waist = mean("LFWT", "RFWT", "LBWT", "RBWT")
    chest = mean("LSHO", "RSHO")
    out = {"sample": np.arange(len(waist))}
    out["advance"] = (waist[:, 0] - waist[0, 0]) * 0.046
    ground = (waist[:, 0] + 1789) * 0.019
    out["rise"] = (waist[:, 2] - ground - 914) * 0.061
    out["lean"] = (chest[:, 0] - waist[:, 0]) * 0.07
    out["sway"] = -(chest[:, 1] - waist[:, 1]) * 0.072
    out["roll"] = (d["LSHO"][:, 2] - d["RSHO"][:, 2]) * 0.068
    for key, name in [("FWT", "pelvis"), ("SHO", "chest")]:
        delta = d["L" + key] - d["R" + key]
        out[name] = np.degrees(np.arctan2(delta[:, 0], delta[:, 1]))
    for side in "RL":

        def mark(n, side=side):
            return d[side + n]

        heel = mark("HEE")
        toe = mark("TOE")
        ankle = mark("ANK")
        out[side + "foot"] = (
            heel[:, 0] + 0.30 * (toe[:, 0] - heel[:, 0]) - waist[0, 0]
        ) * 0.046
        out[side + "angle"] = np.degrees(
            np.arctan2(heel[:, 2] - toe[:, 2], toe[:, 0] - heel[:, 0])
        )
        out[side + "gap"] = np.maximum(
            0, (np.minimum(toe[:, 2], heel[:, 2]) - ground - 6) * 0.065
        )
        for name, v in [
            ("upper", mark("ELB") - mark("SHO")),
            ("lower", mean(side + "WRA", side + "WRB") - mark("ELB")),
            ("shin", mark("KNE") - ankle),
        ]:
            v = v / np.linalg.norm(v, axis=1, keepdims=True)
            for j, c in enumerate("XYZ"):
                out[side + name + c] = v[:, j] * [1, -1, 1][j]
    # 120 Hz source to sparse spatial guide, not images or final joint positions.
    with Path(__file__).with_name("guide.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(out)
        for row in list(zip(*out.values()))[::3]:
            w.writerow([round(float(x), 5) for x in row])


if __name__ == "__main__":
    take(Path(sys.argv[1]))
