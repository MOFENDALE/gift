"""Produce static full-frame and face atlases from a scan, never a PNG sequence."""

import argparse
import csv
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from scan import read
from windows import paper


def select(scene, summary):
    ids = set(scene["cues"]["keys"])
    ids.add(scene["n"] - 1)
    close = set()
    for key in ("mad_f", "local_f", "excess_f", "return_f", "slot_v_f"):
        f = int(summary[key])
        close.update([f - 1, f, f + 1])
    cues = scene["cues"]
    for k in ("take", "drop", "endLine"):
        f = cues[k]
        ids.update([f - 1, f, f + 1])
        if k != "endLine":
            close.update([f - 1, f, f + 1])
    for i, row in enumerate(scene["track"]):
        if any(
            col[4] > 0 and (not i or not scene["track"][i - 1][4][j][4])
            for j, col in enumerate(row[4])
        ):
            ids.update([i - 1, i, i + 2, i + 4])

    def valid(group):
        return sorted(i for i in group if 0 <= i < scene["n"])

    return valid(ids), valid(close)


def draw(out, name, shot, summary):
    selected, heads = select(shot, summary)
    full = np.full((((len(selected) + 4) // 5) * 196, 1600, 3), 30, np.uint8)
    face = np.full((((len(heads) + 5) // 6) * 232, 1296, 3), 30, np.uint8)
    for i, rgba in enumerate(read(shot["src"], shot["n"])):
        if i not in selected and i not in heads:
            continue
        rgb = paper(rgba, (245, 222, 181))
        for board, ids, cols, w, h in [
            (full, selected, 5, 320, 180),
            (face, heads, 6, 216, 216),
        ]:
            if i not in ids:
                continue
            r, c = divmod(ids.index(i), cols)
            x, y = c * w, r * (h + 16)
            src = rgb
            if board is face:
                px, py = shot["track"][i][:2]
                a, b = (
                    int(np.clip(px * 0.75 - 162, 0, 636)),
                    int(np.clip(py * 0.75 - 162, 0, 216)),
                )
                src = rgb[b : b + 324, a : a + 324]
            board[y + 16 : y + h + 16, x : x + w] = cv.resize(
                src, (w, h), interpolation=cv.INTER_AREA
            )
            cv.putText(
                board,
                f"{name} F{i:03}",
                (x + 4, y + 12),
                cv.FONT_HERSHEY_SIMPLEX,
                0.41,
                (252, 202, 144),
                1,
                cv.LINE_AA,
            )
    for tag, board in [("show", full), ("face", face)]:
        (out / f"{name}-{tag}.jpg").write_bytes(
            cv.imencode(
                ".jpg",
                cv.cvtColor(board, cv.COLOR_RGB2BGR),
                [cv.IMWRITE_JPEG_QUALITY, 96],
            )[1].tobytes()
        )
    return selected


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("library", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    data = json.loads(args.library.read_text("utf8"))
    chosen = {}
    for line in csv.DictReader((args.out / "films.csv").open()):
        if line["key"] == "greet":
            key = line["lion"]
            chosen[key] = draw(args.out, key, data[key]["greet"], line)
            print(key, len(chosen[key]), flush=True)
    (args.out / "chosen.json").write_text(json.dumps(chosen), "utf8")
