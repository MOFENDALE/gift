"""Exact decoded frame windows. A JSON row is [lion, key, [frames], [x,y,width,height]]."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import cv2 as cv
import numpy as np
from scan import read


def paper(rgba, bg=(255, 242, 212)):
    color = cv.cvtColor(rgba, cv.COLOR_RGBA2mRGBA)
    alpha = cv.cvtColor(cv.bitwise_not(cv.extractChannel(color, 3)), cv.COLOR_GRAY2RGB)
    return cv.add(color[:, :, :3], cv.multiply(alpha, (*bg, 0), scale=1 / 255))


def grid(lib, plan, out, size, bg):
    ncol = max(len(fs) for _, _, fs, _ in plan)
    loc = defaultdict(lambda: defaultdict(list))
    heights = []
    y = 0
    for i, (lion, key, fs, crop) in enumerate(plan):
        x0, y0, w, h = crop
        if not (0 <= x0 < x0 + w <= 960 and 0 <= y0 < y0 + h <= 540):
            raise ValueError(crop)
        height = round(h * size / w)
        heights.append(height)
        for j, f in enumerate(fs):
            loc[lion, key][f].append((i, j * size, y))
        y += height + 24
    board = np.full((y, size * ncol, 3), (30, 35, 39), np.uint8)
    for (lion, key), req in loc.items():
        row = lib[lion][key]
        for frame, pixels in enumerate(read(row["src"], row["n"])):
            for i, x, y in req.pop(frame, []):
                x0, y0, w, h = plan[i][3]
                tile = paper(pixels[y0 : y0 + h, x0 : x0 + w], bg)
                height = heights[i]
                board[y + 24 : y + 24 + height, x : x + size] = cv.resize(
                    tile, (size, height), interpolation=cv.INTER_AREA
                )
                cv.putText(
                    board,
                    f"{lion} / {key}  F{frame:03}",
                    (x + 5, y + 17),
                    cv.FONT_HERSHEY_SIMPLEX,
                    min(0.47, size / 470),
                    (251, 220, 174),
                    1,
                    cv.LINE_AA,
                )
            if not req:
                break
        if req:
            raise ValueError((key, list(req)))
    out.write_bytes(
        cv.imencode(
            out.suffix,
            cv.cvtColor(board, cv.COLOR_RGB2BGR),
            [cv.IMWRITE_JPEG_QUALITY, 95],
        )[1].tobytes()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("library", type=Path)
    p.add_argument("plan", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("width", type=int)
    p.add_argument("--dark", action="store_true")
    args = p.parse_args()
    grid(
        json.loads(args.library.read_text("utf8")),
        json.loads(args.plan.read_text("utf-8-sig")),
        args.out,
        args.width,
        (20, 30, 50) if args.dark else (255, 242, 212),
    )
