"""West bank test: compare the same motion, not a slowed copy or duplicated frames."""

import sys
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops
from carmine import compare
from proof import board, text, fit, save, decode, FF, HERE, GOLD


def negative(folder, frame):
    with Image.open(folder / f"{frame}.png") as p:
        assert p.mode == "RGB" and p.size in [(1920, 1080), (1080, 1920)]
        p.load()
        return p


def movies(west, ink):
    # Split a single stream before encoding. Both versions use exactly the same whole-frame poses.
    names = ("listen30", "listen60", "listenInk")
    rates = (30, 60, 30)
    tests = [HERE / f"{name}.part.mp4" for name in names]
    args = [
        FF,
        "-v",
        "error",
        "-y",
        "-nostdin",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x1080",
        "-framerate",
        "60",
        "-i",
        "pipe:0",
        "-framerate",
        "30",
        "-start_number",
        "261",
        "-i",
        str(ink / "%03d.png"),
        "-filter_complex_threads",
        "2",
        "-filter_complex",
        "[0:v]scale=out_color_matrix=bt709,format=yuv420p,split=2[all][twice];"
        "[twice]select='not(mod(n,2))'[whole];[1:v]scale=out_color_matrix=bt709,format=yuv420p[dye]",
    ]
    for speed, stream, out in zip(rates, ("[whole]", "[all]", "[dye]"), tests):
        args += [
            "-map",
            stream,
            "-r",
            str(speed),
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-preset",
            "fast",
            "-crf",
            "16",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            str(out),
        ]
    prev = None
    with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
        for n in range(522, 612):
            frame = n / 2 if n % 2 else n // 2
            p = negative(west, frame)
            assert p.size == (1920, 1080)
            assert prev is None or ImageChops.difference(p, prev).getbbox(), frame
            enc.stdin.write(p.tobytes())
            prev = p
        enc.stdin.close()
    assert not enc.returncode
    decoded = []
    for file, fps in zip(tests, rates):
        raw, log = decode(file, "scale=320:180:flags=area", fps * 3 // 2)
        assert "1920x1080" in log and "00:00:01.50" in log and f"{fps} fps" in log and "Audio:" not in log, (
            log
        )
        decoded.append(np.frombuffer(raw, np.uint8).reshape(fps * 3 // 2, 180, 320, 3).astype("int16"))
    diff = np.abs(decoded[0] - decoded[1][::2]).mean(axis=(1, 2, 3))
    assert diff.max() < 2, diff.max()
    print("30 and 60 fps, mean/max of aligned frames", diff.mean(), diff.max())
    error = []
    for i, frame in enumerate(decoded[2]):
        original = negative(ink, i + 261).resize((320, 180), Image.Resampling.BOX)
        error.append(np.abs(frame - np.asarray(original)).mean())
    assert max(error) < 4, max(error)
    print("Ink source vs MP4, mean/max of aligned frames", np.mean(error), max(error))
    for src, name in zip(tests, names):
        src.replace(HERE / f"{name}.mp4")


def boardwalk(old, tall, west, portrait):
    for a, b in [(old, west), (tall, portrait)]:
        assert (a / "catch.csv").read_bytes() == (b / "catch.csv").read_bytes(), "camera mismatch"
    page = board(
        2340,
        2404,
        "西桥脚   /   听见门里有人",
        "同镜位、同一时点   ·   左 原窗景     /     右 回灯渡三维重拍     ·     均为加雪花前底片",
    )
    for i, (f, why) in enumerate([(185, "看球"), (238, "近掌落地"), (285, "循声回头"), (305, "望向门内")]):
        y = 105 + 573 * i
        for x, wide, phone in [(32, old, tall), (1180, west, portrait)]:
            fit(page, negative(wide, f), x, y, 830, 468)
            fit(page, negative(phone, f), x + 839, y, 263, 468)
        text(page, 34, y + 506, f"F{f + 96}   /   骨架 {f}     ·     {why}", 25, GOLD)
    save(page, HERE / "west.jpg")
    poses = [261, 267, 271, 273, 275, 278, 281, 284, 287, 289, 291, 293, 295, 297, 299, 301, 303, 305]
    sheet = board(
        2216,
        3290,
        "听声   /   眨眼到回望",
        "从 90 个真实时间采样中取 18 格    ·    标记骨架帧号   /   30 fps 时钟",
    )
    for i, f in enumerate(poses):
        x, y = 28 + (i % 3) * 724, 100 + (i // 3) * 531
        fit(sheet, negative(west, f).crop((130, 45, 1650, 1080)), x, y, 709, 483)
        text(sheet, x, y + 506, f"骨架 {f}     /     +{(f - 261) / 30:.3f} s", 21, GOLD)
    save(sheet, HERE / "turn.jpg")


def refit(previous, west):
    # Keep the work print before the height correction, without making it a dependency of the new cut.
    sheet = board(
        2016, 1990, "接地与收势   /   1 : 1", "左   桥头初拍    /    右   石板归位、尾尖让开眼睛、收颌"
    )
    for f, y, box, label in [
        (238, 110, (195, 740, 1163, 1080), "近掌落下   ·   石面高出旧脚底 14.5 毫米"),
        (301, 520, (545, 104, 1513, 754), "循声   ·   尾尖外摆，保留视线前的空隙"),
        (305, 1240, (545, 104, 1513, 754), "回望   ·   下颌由 10° 收到 5.1°"),
    ]:
        for x, folder in [(30, previous), (1018, west)]:
            sheet.paste(negative(folder, f).crop(box), (x, y))
        text(sheet, 30, y + box[3] - box[1] + 32, f"骨架 {f}     /     {label}", 24, GOLD)
    save(sheet, HERE / "refit.jpg")


if __name__ == "__main__":
    old, tall, west, portrait, ink, ink_v, *previous = map(Path, sys.argv[1:])
    boardwalk(old, tall, west, portrait)
    if previous:
        refit(previous[0], west)
    compare(west, ink, ink_v)
    movies(west, ink)
