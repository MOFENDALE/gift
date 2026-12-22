"""同姿同窗复画，复查眼光、挂点和叠底。参数为可选的临时对照目录。"""

import os
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from score import N, pose, produce  # isort: skip
import head55

import head56

SHOTS = (*range(48, 73), *range(82, 113))


def render(module, p, bg=produce.PAPER):
    image = np.full((720, 1280, 3), bg, np.uint8)
    pos = p.face.copy()
    module.face(image, p)
    assert np.array_equal(pos, p.face)
    return image[92:612, 375:905].copy()


def highlight(im):
    mask = np.uint8((im[:, :, 2] > 188) & (im[:, :, 0] > 238))
    _, _, stats, xy = cv.connectedComponentsWithStats(mask)
    ok = (
        (xy[:, 0] > 250)
        & (xy[:, 0] < 350)
        & (xy[:, 1] > 198)
        & (xy[:, 1] < 253)
        & (stats[:, 4] > 120)
        & (stats[:, 4] < 365)
    )
    assert ok.sum() == 1, (xy[ok], stats[ok])
    return xy[ok][0]


def compare(out, frames):
    out.mkdir(parents=True, exist_ok=True)
    target = out / "compare.mp4"
    args = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1060x520",
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "15",
        str(target),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
        for repeat in (1, 2, 4):
            for f, frame in frames.items():
                pair = frame.copy()
                for x, version in ((10, "V55"), (540, "V56")):
                    cv.putText(
                        pair,
                        f"{version} F{f:03d} {1 / repeat:g}x",
                        (x, 23),
                        cv.FONT_HERSHEY_SIMPLEX,
                        0.53,
                        (89, 44, 22),
                        1,
                        cv.LINE_AA,
                    )
                for _ in range(repeat):
                    proc.stdin.write(pair)
    assert proc.returncode == 0
    video = cv.VideoCapture(str(target))
    n = 0
    while video.read()[0]:
        n += 1
    video.release()
    assert n == len(frames) * 7, n
    print(target, n)


def check():
    cv.setNumThreads(1)
    for f in range(N):
        p = pose(f)
        for fn in ("anchor", "bite"):
            assert np.array_equal(getattr(head56, fn)(p), getattr(head55, fn)(p)), f
        a, b = head56.anchor(p), head56.bite(p)
        p.face[1] += 220
        assert np.allclose(head56.anchor(p), np.add(a, [0, 220, 0])), f
        assert np.allclose(head56.bite(p), np.add(b, [0, 220])), f

    frames = {}
    for f in (*SHOTS, 0, 165, 216, 234, 253, 297, 322, 338, 400, 478, 599):
        p = pose(f)
        p.face[:2] = (640, 360)
        old, new = render(head55, p), render(head56, p)
        if not (53 <= f <= 67 or 85 <= f <= 106):
            assert np.array_equal(new, old), f
        if f in SHOTS:
            frames[f] = np.hstack((old, new))
        if f in (55, 56, 57, 58, 59, 102, 103, 104):
            restored, _ = produce.composite(
                render(head56, p, 0), render(head56, p, 255)
            )
            assert cv.absdiff(new, restored).mean() < 0.012, f
    p = pose(57)
    p.face[:3] = (640, 360, 1)
    assert np.array_equal(render(head56, p), render(head55, p))

    for seq in (range(54, 60), range(101, 106)):
        lights = [highlight(frames[f][:, 530:]) for f in seq]
        print(seq, np.round(lights, 1))
        print("max shift", np.linalg.norm(np.diff(lights, axis=0), axis=1).max())
    for f in (56, 57, 59, 102, 104):
        d = cv.absdiff(frames[f], frames[f - 1])
        diff = (d[:, :530].mean(), d[:, 530:].mean())
        print(f"F{f - 1:03d}-{f:03d}", np.round(diff, 3))
        if f in (59, 102):
            assert diff[1] < diff[0]
    if len(sys.argv) > 1:
        compare(Path(sys.argv[1]), frames)


if __name__ == "__main__":
    check()
