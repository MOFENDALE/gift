"""从 v58 运行 python -B -m portrait.check [库外输出目录]。"""

import os
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw

import drive
import head58
from driver import PAPER, head56

ANGLES = [
    0,
    0.25,
    0.5,
    0.75,
    1,
    1.25,
    1.4,
    1.48,
    1.536,
    1.589,
    1.639,
    1.688,
    1.733,
    1.776,
    1.815,
    1.852,
    1.91,
    2,
    2.003,
    2.05,
    2.085,
    2.12,
    2.20,
    2.28,
    2.38,
    2.48,
    2.59,
    2.73,
    2.86,
    2.96,
    3.1,
    3.25,
    3.43,
    3.62,
    3.83,
    4,
]


def render(p, fill, width=1280, paint=head58.face):
    im = np.full((width * 9 // 16, width, 3), fill, np.uint8)
    paint(im, p)
    return im


def frame(p, width=1280, paint=head58.face):
    k = width / 1280
    a = int(width * 0.5 - 280 * k)
    b = int(width * 9 / 32 - 280 * k)
    img = render(p, PAPER, width, paint)
    q = img[b : b + int(560 * k), a : a + int(560 * k)]
    return np.ascontiguousarray(q[:, ::-1] if getattr(p, "sign", 1) < 0 else q)


def audit(out):
    ref = drive.pose("right", 38)
    ref.face[:2] = (640, 360)
    ref.face[3] = 0
    sheet = Image.new("RGB", (6 * 240, 6 * 240))
    for i, w in enumerate(ANGLES):
        ref.face[2] = w
        ref.yaw = w
        shot = frame(ref)
        if w <= 1.51 or 1.855 <= w <= 2:
            assert np.array_equal(shot, frame(ref, paint=head56.face)), w
        if 1.51 < w < 1.855:
            ref.t = 200
            assert np.array_equal(frame(ref), frame(ref, paint=head56.face)), w
            ref.t = 0
        tile = Image.fromarray(shot).resize((240, 240))
        ImageDraw.Draw(tile).text((3, 3), f"{w:.3f}", fill="#52251a")
        sheet.paste(tile, (i % 6 * 240, i // 6 * 240))
        # 黑白底反算剪影，测分离的大片与角尖收缩。
        b = render(ref, 0, 640)
        a = render(ref, 255, 640)
        silhouette = np.uint8(np.max(cv.absdiff(a, b), axis=2) < 128)
        count, _, stats, _ = cv.connectedComponentsWithStats(silhouette)
        assert count > 1, w
        x, y, d, h, _ = stats[1 + np.argmax(stats[1:, 4])]
        assert x > 8 and x + d < 632 and y > 8 and y + h < 352, (
            w,
            x,
            y,
            d,
            h,
        )
        assert (stats[1:, 4] > 40).sum() == 1, (w, stats[1:])
        if 2 <= w <= 2.2:
            # 640×360 全画面的头心在 y=180，角尖比头心高约 115。
            assert abs(180 - y - 115) <= 1, (w, y)
        if w == 4:
            assert 202 < d < 267 and 168 < h < 233, (d, h)
    if out:
        sheet.save(out / "36.jpg", quality=95)
    print(f"{len(ANGLES)} poses, paper / black / white", flush=True)


def movies(out):
    path = out / "angle.mp4"
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        "768x384",
        "-framerate",
        "15",
        "-i",
        "-",
        "-threads",
        "1",
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        str(path),
    ]
    count = changed = 0
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for key in ("turn", "right", "center", "square", "brake", "halt", "seek"):
            for i in range(drive.clips[key][0]):
                p = drive.pose(key, i)
                w = p.face[2]
                if not 1.37 <= w <= 1.97:
                    continue
                p.face[:2] = (640, 360)
                a = frame(p, 960, head56.face)
                b = frame(p, 960)
                different = not np.array_equal(a, b)
                assert different == (1.51 < w < 1.855), (key, i)
                changed += different
                pair = cv.resize(
                    np.hstack([a, b]), (768, 384), interpolation=cv.INTER_AREA
                )
                for x, tag in [(5, "V56"), (389, "V58")]:
                    cv.putText(
                        pair,
                        f"{tag} {key} {i:03d}",
                        (x, 18),
                        cv.FONT_HERSHEY_SIMPLEX,
                        0.47,
                        (97, 36, 12),
                        1,
                        cv.LINE_AA,
                    )
                proc.stdin.write(pair)
                count += 1
    assert proc.returncode == 0
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    decoded = 0
    while cap.read()[0]:
        decoded += 1
    cap.release()
    assert count == decoded > 0
    print("matched frames", decoded, "changed", changed, flush=True)


if __name__ == "__main__":
    cv.setNumThreads(1)
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
    if out:
        if out.is_relative_to(Path(__file__).resolve().parents[4]):
            raise ValueError("请给出库外目录")
        out.mkdir(parents=True, exist_ok=True)
    audit(out)
    if out:
        movies(out)
