"""Check unrounded camera-space handles independently of the decoded masks.
Use a fresh process for each revision to isolate vendor-module names.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "daily"), str(ROOT.parent / "v60/motion")]
import atelier60  # isort:skip
import dance, head56, letter56, tail  # isort:skip
from costume import chase_lift  # isort:skip

ROLL = {"snuggle", "bellyup", "curlback", "lieback", "siderub", "bellyrub"}


def longest(flag):
    edges = np.flatnonzero(np.diff(np.r_[0, flag, 0])).reshape(-1, 2)
    if not len(edges):
        return "-"
    a, b = max(edges, key=lambda pair: pair[1] - pair[0])
    return f"{a}-{b - 1} ({b - a})"


def project(p, pt):
    scale = getattr(p, "scale", 1.0)
    sign = getattr(p, "sign", 1)
    return (np.array(pt) - [640, 360]) * [scale * sign, scale] + [
        640 + sign * getattr(p, "dx", 0),
        360 + getattr(p, "dy", 0),
    ]


def poses(lion, key, n, modern):
    if key == "greet":
        if modern:
            from stage61 import pose
        else:
            pose = dance.pose
        return [pose(lion, i) for i in range(n)]
    if modern:
        from acting import pose

        return [pose(lion, key, i) for i in range(n)]
    return [atelier60.bake.pose(key, i) for i in range(n)]


def largest(row):
    return round(float(np.max(row)), 6)


def measure(lion, key, spec, modern, points):
    seq = poses(lion, key, spec["n"], modern)
    head = np.array([project(p, p.face[:2]) for p in seq])
    if key == "chase":
        head[:, 1] -= [chase_lift(p) * getattr(p, "scale", 1.0) for p in seq]
    chest = np.array([project(p, p.chest) for p in seq])
    hip = np.array([project(p, p.hip) for p in seq])
    feet = np.array([project(p, [pt for pt, _ in p.feet]) for p in seq])
    lifts = np.array([[h for pt, h in p.feet] for p in seq])
    pos = np.c_[head, chest, hip]
    assert np.isfinite(np.c_[pos, lifts]).all()
    same = (lifts[1:] == 0) & (lifts[:-1] == 0)
    steps = np.linalg.norm(np.diff(feet, axis=0), axis=2) * same
    r, j = np.unravel_index(steps.argmax(), steps.shape)
    advertised = np.array([v[:4] for v in spec["track"]])
    maxoff = np.abs(advertised - np.rint(np.c_[head, feet.mean(axis=1)])).max()
    result = {
        "id": lion,
        "clip": key,
        "n": len(seq),
        "track_px": int(maxoff),
        "support_pairs": int(same.sum()),
        "slip": float(steps.max()),
        "slip_f": r + 1,
        "paw": j,
        "no_floor": longest((lifts > 0).all(axis=1)),
        "pin_err": "",
    }
    if key in ROLL:
        for name in ("support_pairs", "slip", "slip_f", "paw", "no_floor"):
            result[name] = ""
    if key == "greet":
        if modern:
            from front61 import bite
            from stage61 import info
            from train61 import spine as centreline

            a, b = (spec["cues"][s] for s in ("take", "drop"))

            def anchor(f):
                return info(lion, f)["knot"]
        else:
            bite = head56.bite
            centreline = tail.spine
            a, b = 322, 478

            def anchor(f):
                return letter56.placement(f)[0]

        errs = [
            np.linalg.norm(project(seq[f], bite(seq[f])) - anchor(f))
            for f in range(a, b + 1)
        ]
        result["pin_err"] = float(max(errs))
        # Only the front-view festival brush uses this complete tail spine here.
        spine = np.array([project(p, centreline(p)[[0, -1], :2]) for p in seq])
        for f, p in enumerate(seq):
            points.writerow(
                [
                    lion,
                    f,
                    *np.round(
                        np.r_[
                            pos[f],
                            p.face[2:7],
                            p.lid,
                            p.ear,
                            spine[f].ravel(),
                            feet[f].ravel(),
                            lifts[f],
                        ],
                        5,
                    ),
                ]
            )
        for k, arr in {
            "head": head,
            "chest": chest,
            "hip": hip,
            "tip": spine[:, 1],
        }.items():
            for order, suffix in [(1, "v"), (2, "a")]:
                change = np.linalg.norm(np.diff(arr, n=order, axis=0), axis=1)
                result[k + "_" + suffix] = largest(change)
                result[k + "_" + suffix + "_f"] = int(np.argmax(change) + order)
        controls = np.array(
            [np.r_[p.face, p.ear, p.lid, p.load, p.hem, p.fan] for p in seq]
        )
        return result, {
            "face_table": advertised[:, :2],
            "centers_table": advertised,
            "all_table": np.array(
                [np.r_[t[:4], np.ravel(t[4])] for t in spec["track"]]
            ),
            "head_chest_hip": pos,
            "feet_lift": np.c_[feet.reshape(len(seq), 8), lifts],
            "actor": np.c_[controls, pos, feet.reshape(len(seq), 8), lifts],
        }
    return result, None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("library", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument(
        "--daily",
        action="store_true",
        help="Also check the shared daily body once, or six new tap/gift poses",
    )
    args = p.parse_args()
    library = json.loads(args.library.read_text("utf8"))
    modern = "cues" in library["red"]["greet"]
    args.out.mkdir(parents=True, exist_ok=True)
    data = []
    raw = []
    with (args.out / "centres.csv").open("w", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(
            [
                "lion",
                "f",
                "head_x",
                "head_y",
                "chest_x",
                "chest_y",
                "hip_x",
                "hip_y",
                "yaw",
                "roll",
                "gaze_x",
                "gaze_y",
                "jaw",
                "lid",
                "ear",
                "root_x",
                "root_y",
                "tip_x",
                "tip_y",
                *(f"p{i}_{d}" for i in range(4) for d in ("x", "y")),
                *(f"h{i}" for i in range(4)),
            ]
        )
        for lion, shots in library.items():
            row, group = measure(lion, "greet", shots["greet"], modern, w)
            raw.append(group)
            data.append(row)
            if args.daily and (modern or lion == "red"):
                for key in ("tap", "gift") if modern else atelier60.LIB:
                    data.append(measure(lion, key, shots[key], modern, w)[0])
    with (args.out / "motion.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, data[0])
        writer.writeheader()
        writer.writerows(data)
    common = min(len(e["face_table"]) for e in raw)
    print("Common frame index, no length normalization", common)
    for k in raw[0]:
        match = np.ptp([e[k][:common] for e in raw], axis=0)
        flags = (match < 1e-8).all(axis=1)
        print(k, int(flags.sum()), longest(flags), "F319", float(match[319].max()))
    for row in data:
        if (
            float(row["slip"] or 0) > 1e-8
            or row["track_px"]
            or float(row["pin_err"] or 0) > 1e-8
        ):
            print(
                row["id"],
                row["clip"],
                "slip",
                row["slip"],
                row["slip_f"],
                "table",
                row["track_px"],
                "pin",
                row["pin_err"],
            )


if __name__ == "__main__":
    main()
