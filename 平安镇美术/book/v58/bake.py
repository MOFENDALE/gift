"""Run from v58 with Python -B bake.py OUT KEY... . Master + transparent + optional feet."""

import os
import sys
import time
from pathlib import Path

import cv2 as cv
import numpy as np

import drive
import stage
from driver import PAPER, produce

LAB = {
    "lantern",
    "turn",
    "square",
    "right",
    "center",
    "walk",
    "run",
    "passby",
    "dash",
    "brake",
    "halt",
    "approach",
    "away",
    "back",
    "seek",
    "hop",
    "probe",
    "stretch",
    "sit",
    "settle",
    "wash",
    "rise",
    "chase",
    "bellyup",
}
OLD = {"idle": 900, "pet": 90, "gift": 120, "tap": 75}


def group(key):
    if key in drive.clips:
        return drive
    if key == "chase":
        import hunt58

        return hunt58
    if key == "probe" or key in OLD:
        return None
    import rest58

    if key in rest58.clips:
        return rest58
    import roll58

    return roll58


def meta(key):
    lib = group(key)
    if lib:
        return lib.clips[key]
    return (
        (OLD.get(key, 162 if key == "chase" else 38), "stand", "stand")
        if key != "probe"
        else (38, "show", "show")
    )


def pose(key, f):
    lib = group(key)
    if lib:
        return lib.pose(key, f)
    if key == "probe":
        import festival

        p = festival.sight(f + 224)
        # Alternate take: wait on the rear pair, turn wrist past the whisker and withdraw.
        probe = drive.bell(f, 4, 19, 29)
        p.feet[3][0][:] += np.array([19, -6]) * probe
        p.chest[0] += 7 * probe
        p.ear += 9 * drive.bell(f, 1, 7, 22)
        p.face[3] -= 2.4 * drive.bell(f, 6, 16, 26)
        p.face[5] += 0.21 * drive.bell(f, 1, 8, 28)
        p.hem -= 3 * drive.bell(f, 9, 22, 32)
        return p
    return produce.pose(key, f)


def frame(key, p, w, bg, lab=False):
    lib = group(key)
    if lib is drive:
        return stage.render(p, w, bg, lab)
    if lib:
        img = np.full((w * 9 // 16, w, 3), bg, np.uint8)
        lib.layer(img, p, lab=lab)
        return img
    if key == "probe":
        import body56
        import head56
        import letter56
        import tail

        from driver import shadow

        pad = round(220 * w / 1280)
        img = np.full((w * 9 // 16 + pad, w, 3), bg, np.uint8)
        dy = pad * 1280 / w
        p.hip[1] += dy
        p.chest[1] += dy
        p.face[1] += dy
        shadow(img, (p.hip[0] + p.chest[0]) / 2, dy + 609, 308, 45, 0.17)
        for i, (pt, h) in enumerate(p.feet):
            pt[1] += dy
            shadow(
                img, pt[0], p.ground[i] + dy, 72 + 17 * h, 13 + 16 * h, 0.38 - 0.32 * h
            )
        if not lab:
            letter56.cord(img, p.t, p.scale, pad)
        tail.brush(img, p)
        for i in (0, 1, 2):
            body56.legs(img, p, i)
        body56.trunk(img, p)
        body56.legs(img, p, 3)
        if not lab:
            head56.face(img, p)
        m = cv.getRotationMatrix2D((w / 2, w * 9 / 32), 0, p.scale)
        m[1, 2] -= pad * p.scale
        img = cv.warpAffine(
            img, m, (w, w * 9 // 16), borderValue=tuple(np.broadcast_to(bg, 3).tolist())
        )
        if not lab:
            letter56.draw(img, p)
        return img
    if key in OLD:
        import companion

        return companion.layer(companion.standing(p), w, bg)
    import eyes

    return produce.layer(p, w, bg, stage.blank if lab else eyes.face)


def draw(key, f, w):
    p = pose(key, f)
    black, white = (frame(key, drive.deepcopy(p), w, bg) for bg in (0, 255))
    paper, mobile = produce.composite(black, white)
    return paper, mobile


def bake(out, key):
    w = int(os.environ.get("MASTER", "1280"))
    enc = {}
    n = meta(key)[0]
    begin = time.monotonic()
    try:
        for mode, width in [("hd", w), ("mobile", 960), ("lab", 768)]:
            if mode == "lab" and key not in LAB:
                continue
            path = out / mode / (key + (".webm" if mode == "mobile" else ".mp4"))
            path.parent.mkdir(parents=True, exist_ok=True)
            enc[mode] = produce.encoder(path, width=width)
        for f in range(n):
            paper, mobile = draw(key, f, w)
            enc["hd"].stdin.write(paper)
            enc["mobile"].stdin.write(mobile)
            if "lab" in enc:
                enc["lab"].stdin.write(frame(key, pose(key, f), 768, PAPER, True))
            if f % 30 == 0:
                print(key, f, round(time.monotonic() - begin, 1), flush=True)
    finally:
        for proc in enc.values():
            proc.stdin.close()
        status = [proc.wait() for proc in enc.values()]
        if any(status):
            raise RuntimeError(key)
    print(key, n, "done", round(time.monotonic() - begin, 1), flush=True)


if __name__ == "__main__":
    for name in sys.argv[2:]:
        bake(Path(sys.argv[1]), name)
