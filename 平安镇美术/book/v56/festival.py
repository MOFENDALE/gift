"""V5.6 motion lab and delivery master. Run score.py first."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np

from score import N, pose, screen, produce  # isort: skip
import tail
import tail55

import body56
import head56

PAPER = produce.PAPER
shadow = produce.movie.paint.shadow
cv.setNumThreads(1)


def sight(t):
    p = pose(t)
    tail55.setup(p)
    return p


def layer(t, w=1280, bg=PAPER, mode="lab"):
    p = sight(t)
    # Give the ears headroom before the depth projection. Draw in the same units
    # during flight, independent of the parabolic displacement of the body.
    ratio = w / 1280
    pad = round(220 * ratio) if 285 <= t <= 351 or (mode != "lab" and t <= 410) else 0
    dy = pad / ratio
    img = np.full((w * 9 // 16 + pad, w, 3), bg, np.uint8)
    off = [0, dy]
    p.hip += off
    p.chest += off
    p.face[1] += dy
    p.feet = [(pt + off, lift) for pt, lift in p.feet]
    p.ground = np.array(p.ground) + dy
    air = max(0, (t - 312) * (332 - t) / 100)
    shadow(
        img,
        (p.hip[0] + p.chest[0]) / 2,
        dy + 609,
        308 - 55 * air,
        45 - 16 * air,
        0.17 - 0.09 * air,
    )
    for i, (pt, h) in enumerate(p.feet):
        shadow(img, pt[0], p.ground[i], 72 + 17 * h, 13 + 16 * h, 0.38 - 0.32 * h)
    if mode == "film":
        import letter56 as envelope

        envelope.cord(img, t, p.scale, pad)
    tail.brush(img, p)
    for i in (0, 1, 2):
        body56.legs(img, p, i)
    body56.trunk(img, p)
    body56.legs(img, p, 3)
    if mode != "lab":
        head56.face(img, p)
    mat = cv.getRotationMatrix2D((w / 2, w * 9 / 32), 0, p.scale)
    mat[1, 2] -= pad * p.scale
    img = cv.warpAffine(
        img, mat, (w, w * 9 // 16), borderValue=tuple(np.broadcast_to(bg, 3).tolist())
    )
    if mode == "lab":
        for i, (pt, h) in enumerate(p.feet):
            x, y = screen(pt - off, p.scale)
            c = (25, 117, 100) if not h else (201, 121, 58)
            base = int(ratio * (670 + 16 * (i // 2)))
            cv.line(
                img,
                (int((x - 16) * ratio), base),
                (int((x + 16) * ratio), base),
                c,
                max(2, int(4 * ratio)),
                cv.LINE_AA,
            )
            if not h:
                cv.circle(
                    img,
                    (int(x * ratio), int((y + 4) * ratio)),
                    max(1, int(4 * ratio)),
                    c,
                    -1,
                    cv.LINE_AA,
                )
    if mode == "film":
        import letter56 as envelope

        p.face[1] -= dy
        envelope.draw(img, p)
    return img


def sample(path, mode, w):
    proc = produce.encoder(path, width=w)
    try:
        for n, img in enumerate(
            produce.stream(lambda t: layer(t, w, PAPER, mode), range(N))
        ):
            proc.stdin.write(img)
            if not n % 100:
                print(mode, n, flush=True)
    finally:
        proc.stdin.close()
        assert proc.wait() == 0


if __name__ == "__main__":
    sample(Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]))
