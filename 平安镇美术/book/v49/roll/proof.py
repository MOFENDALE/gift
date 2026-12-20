"""Decode both masters, validate the contact poses, print the two review plates."""

import os
import re
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from motion import FAR, LOWER, NEAR, UPPER, joints, turns
from PIL import Image, ImageDraw, ImageFont, ImageOps
from turn49 import N, frames

# fmt: off
KEYS={
    0:'侧卧，颊落在掌边',33:'抬眼，耳尖先动',48:'胸肩翻起，髋仍贴地',
    60:'屈腕，远后掌露出',70:'背部接重，合眼',78:'腰背轻弹，后趾翻开',
    92:'前腕回勾',127:'近腿轻轻一蹬',141:'蹭地，眼弯成月',
    164:'松爪，仰卧呼吸',191:'收膝，髋先带回',208:'转胸，肘向下探',
    228:'掌尖迎地',240:'托住下颌，耳尖迟落',269:'侧卧，慢慢松下来',
}
UPRIGHT=(0,70,164,228)
DETAIL=(
    ('前肢   /   肩收进颏绒，肘先带腕，掌心后翻',(48,62,82,136),(765,94,1243,936)),
    ('后肢   /   膝向腹部收，飞节反折，蹬开后回软',(55,76,127,164),(257,101,820,926)),
)
# fmt: on
CHECK = (0, 60, 70, 127, 164, 208, 269)
PAPER = "#fff9ef"


def read(root, name, keys):
    p = str(root / (name + ".mp4"))
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-hide_banner",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-i",
        p,
        "-vf",
        "showinfo",
        "-f",
        "null",
        "-",
    ]
    log = subprocess.run(cmd, stderr=subprocess.PIPE, check=True).stderr.decode(
        "utf8", "replace"
    )
    info = [
        line for line in log.splitlines() if "iskey:" in line and "showinfo" in line
    ]
    assert (
        len(info) == N
        and "Video: h264" in log
        and "30 fps" in log
        and "Audio:" not in log
    )
    cap = cv.VideoCapture(p, cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    samples = {}
    gaps = []
    prev = None
    for f, line in enumerate(info):
        assert ("type:P" if f % 15 else "type:I") in line and "fmt:yuv420p" in line, f
        assert abs(float(re.search(r"pts_time:\s*(\S+)", line)[1]) - f / 30) < 0.00001
        ok, bgr = cap.read()
        assert ok and bgr.shape == (1080, 1920, 3)
        l, t, w, h = cv.boundingRect(cv.inRange(bgr, (0, 0, 0), (255, 160, 255)))
        assert w > 1000 and min(l, t, 1920 - l - w, 1080 - t - h) > 35, (
            name,
            f,
            l,
            t,
            w,
            h,
        )
        img = cv.resize(bgr, (480, 270), interpolation=cv.INTER_AREA)
        if prev is not None:
            gaps.append(cv.absdiff(prev, img).mean())
        prev = img
        if f in keys:
            samples[f] = Image.fromarray(cv.cvtColor(bgr, cv.COLOR_BGR2RGB))
    assert not cap.grab()
    cap.release()
    print(
        name,
        len(info),
        "max adjacent MAE",
        round(max(gaps), 2),
        "at",
        np.argmax(gaps) + 1,
        flush=True,
    )
    assert max(gaps) < 12
    return samples


def verify(bare, roll):
    assert turns(48)[0] > turns(48)[1] and turns(201)[0] > turns(201)[1]
    for chain in (NEAR, FAR, UPPER, LOWER):
        path = np.array([joints(f, chain)[0] for f in range(N)])
        assert np.isfinite(path).all()
        assert np.linalg.norm(np.diff(path, axis=0), axis=2).max() < 26
    for f in CHECK:
        samples = (np.asarray(bare[f]), np.asarray(roll[f]))
        errs = []
        for ref, actual, other in zip(frames(f), samples, samples[::-1]):
            diff = cv.absdiff(ref, actual)
            assert max(cv.mean(diff)[:3]) < 6
            # Use the same abdominal window for both, reject a swapped stream
            # even if the joint and head animation is identical.
            spot = np.s_[462:742, 737:926]
            error = cv.absdiff(ref[spot], actual[spot]).mean()
            swap = cv.absdiff(ref[spot], other[spot]).mean()
            assert error < 9 and swap > error + 9, (f, error, swap)
            if f in (70, 164):
                root_error = diff[360:460, 950:1020].mean()
                assert root_error < 8, (f, root_error)
                print("shoulder", f, round(float(root_error), 2))
            errs.append((round(float(error), 2), round(float(swap), 2)))
        print(f, errs, flush=True)
    # Check the sole on the leg that actually kicks, including its three toes.
    for frameset in (bare, roll):
        r, g, b = cv.split(np.asarray(frameset[164])[588:749, 399:539])
        pads = np.uint8((r > 175) & (g > 100) & (b > 85) & (g < 181))
        areas = cv.connectedComponentsWithStats(pads)[2][1:, cv.CC_STAT_AREA]
        print("pads", areas[areas > 90], flush=True)
        assert sum(areas > 90) == 4, areas


def label(board, x, y, text, size=34, bold=False):
    file = "msyhbd.ttc" if bold else "msyh.ttc"
    font = ImageFont.truetype("C:/Windows/Fonts/" + file, size)
    ImageDraw.Draw(board).text(
        (x, y), text, font=font, fill="#9d281e" if bold else "#503226", anchor="lm"
    )


def header(h, title, sub):
    board = Image.new("RGB", (2400, h), PAPER)
    label(board, 78, 104, title, 70, True)
    label(board, 1930, 103, "平安镇    /    4.9", 44, True)
    label(board, 80, 199, sub, 38)
    ImageDraw.Draw(board).line((80, 260, 2320, 260), fill="#b78751", width=3)
    return board


def fit(board, img, x, y, w, h):
    tile = ImageOps.contain(img, (w, h), Image.Resampling.LANCZOS)
    board.paste(tile, (x + (w - tile.width) // 2, y + (h - tile.height) // 2))


def plates(root, bare, roll):
    board = header(
        2720,
        "金绣翻身   /   九秒里的十五姿",
        "从左至右，每排三格。先看肩与髋的先后，再看回身时先收哪一只脚。",
    )
    for i, (f, title) in enumerate(KEYS.items()):
        x, y = 66 + i % 3 * 760, 289 + i // 3 * 482
        fit(board, roll[f].crop((196, 36, 1796, 964)), x, y, 746, 393)
        label(board, x + 54, y + 413, f"F{f:03}", 33, True)
        label(board, x + 182, y + 413, title)
    board.save(root / "roll.jpg", quality=96, subsampling=0)
    board = header(
        3110,
        "四肢与掌垫   /   转正看",
        "上排将无衣原片向左旋转九十度。以下两排保留相同方向，分别看两臂和两腿。",
    )
    for i, f in enumerate(UPRIGHT):
        x = 62 + i * 570
        fit(
            board,
            bare[f].crop((215, 32, 1800, 955)).transpose(Image.Transpose.ROTATE_90),
            x,
            295,
            555,
            856,
        )
        label(board, x + 212, 1203, f"F{f:03}", 35, True)
    for j, (line, keys, box) in enumerate(DETAIL):
        y = 1322 + j * 846
        label(board, 81, y, line, 40, True)
        for i, f in enumerate(keys):
            x = 64 + i * 570
            im = bare[f].crop(box).transpose(Image.Transpose.ROTATE_90)
            fit(board, im, x, y + 87, 550, 344)
            fit(
                board,
                roll[f].crop(box).transpose(Image.Transpose.ROTATE_90),
                x,
                y + 445,
                550,
                344,
            )
            label(board, x + 14, y + 62, f"F{f:03}", 29)
    label(
        board,
        80,
        3040,
        "每格上方看裸身，下方看同帧穿衣。画面编号从 F000 起，每秒三十格。",
        34,
    )
    board.save(root / "limbs.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    keys = (
        set(KEYS)
        | set(UPRIGHT)
        | set(CHECK)
        | {f for _, group, _ in DETAIL for f in group}
    )
    bare = read(root, "bare", keys)
    roll = read(root, "roll", keys)
    verify(bare, roll)
    plates(root, bare, roll)
