"""Recover review sheets from the actual MP4s, not production PNGs. Optional local master check."""

import os
import sys
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plates import board, fit, text, save, GOLD, ICE

FF = os.environ.get("FFMPEG", "ffmpeg")
KEYS = {
    0: "河灯未眠",
    102: "船过桥前",
    145: "揭笼",
    161: "母亲低头",
    209: "指向右边",
    240: "入巷",
    308: "抬掌",
    329: "腾空",
    334: "近掌落地",
    339: "压肩",
    401: "回头",
    407: "门缝出光",
    425: "堂灯",
    463: "招手",
    522: "收口回望",
}
BEATS = {212: "试探", 233: "扑出", 238: "接地", 243: "压肩", 301: "望门"}


def decode(file, filters, limit):
    run = subprocess.run(
        [
            FF,
            "-nostdin",
            "-hide_banner",
            "-nostats",
            "-xerror",
            "-threads",
            "3",
            "-filter_threads",
            "2",
            "-i",
            str(file),
            "-an",
            "-vf",
            filters,
            "-frames:v",
            str(limit + 1),
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "pipe:1",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    log = run.stderr.decode("utf8", "replace")
    assert run.returncode == 0, log
    return run.stdout, log


def sample(file, numbers, size, count):
    # Include and count the last frame, so both early EOF and extra frames fail the check.
    todo = sorted(set(numbers) | {count - 1})
    choose = "+".join([f"eq(n,{f})" for f in todo[:-1]] + [f"gte(n,{count - 1})"])
    raw, log = decode(file, f"select='{choose}'", len(todo))
    step = size[0] * size[1] * 3
    assert len(raw) == step * len(todo) and "%dx%d" % size in log and "30 fps" in log, log
    if count == 540:
        assert "Duration: 00:00:18.00" in log and "Audio: aac" in log and "48000 Hz, stereo" in log, log
    return {
        f: Image.frombytes("RGB", size, memoryview(raw)[i * step : (i + 1) * step])
        for i, f in enumerate(todo)
    }


def story(wide, tall):
    page = board(
        3136,
        2740,
        "雪夜归狮   /   两台相机的同一刻",
        "横 1920 × 1080     竖 1080 × 1920     /     30 fps     ·     直接取自随库试剪",
    )
    for j, (f, label) in enumerate(KEYS.items()):
        x, y = 32 + (j % 3) * 1030, 106 + (j // 3) * 526
        fit(page, wide[f], x, y, 754, 424)
        fit(page, tall[f], x + 765, y, 239, 424)
        text(page, x + 3, y + 463, f"F{f:03}    {f / 30:05.2f} s", 23, GOLD)
        text(page, x + 999, y + 463, label, 26, anchor="rm")
    save(page, HERE / "story.jpg")


def contact(wide, tall):
    page = board(
        2790,
        1650,
        "扑空   /   原尺寸连看十二格",
        "每格左横右竖   ·   F334 近掌  /  F336 远掌  /  F339 压肩  /  F341 四足落齐",
    )
    for i, f in enumerate(range(332, 344)):
        x, y = 30 + i % 3 * 914, 105 + i // 3 * 384
        page.paste(wide[f].crop((231, 766, 743, 1078)), (x, y))
        page.paste(tall[f].crop((4, 1184, 369, 1496)), (x + 519, y))
        text(page, x + 1, y + 342, f"F{f}    {f / 30:.3f} s", 23, GOLD if f in (334, 336, 339, 341) else ICE)
    save(page, HERE / "contact.jpg")


def compare(wide, folder):
    old = sample(folder / "平安镇·雪夜归狮.mp4", BEATS, (1600, 900), 360)
    grey = sample(HERE.parent / "beast/motion.mp4", [n - 90 for n in BEATS], (960, 540), 270)
    page = board(
        2630, 2790, "同一拍，三种画法", "左列对动作，不对机位。中、右两列共用骨架和横镜，试剪时钟晚 96 帧。"
    )
    for i, label in enumerate(
        ("V2.1   /   800 × 450 画布", "V2.2   /   960 × 540 灰模", "V2.2   /   1920 × 1080 试剪")
    ):
        text(page, 32 + i * 864, 126, label, 27)
    for j, (f, name) in enumerate(BEATS.items()):
        y = 169 + j * 522
        for i, key in enumerate([old[f], grey[f - 90], wide[f + 96]]):
            x = 32 + i * 864
            fit(page, key, x, y, 836, 470)
            text(page, x, y + 495, f"F{f if i < 2 else f + 96}    {name}", 22, GOLD)
    save(page, HERE / "match.jpg")


def revision(wide, tall, first):
    page = board(
        2004,
        2050,
        "两次试剪   /   目光在哪里相接",
        "左 初剪     ·     右 返修     /     同机位，同帧号，均从影片解码",
    )
    previous = sample(first / "landscape.mp4", [339, 463, 522], (1920, 1080), 540)
    feet = sample(first / "portrait.mp4", [201], (1080, 1920), 540)
    for i, (f, old, new, rect, why) in enumerate(
        [
            (201, feet, tall, (60, 1460, 1020, 1910), "竖镜   /   鞋底留接触影，收去脚边的重黑圈"),
            (339, previous, wide, (224, 630, 1184, 1080), "横镜   /   雪从落掌处散开，不从后腿喷起"),
            (463, previous, wide, None, "横镜   /   外婆向左下招手，接前镜向右望门的狮子"),
            (522, previous, wide, None, "横镜   /   狮子向右上回应；三维与二维之间仍有造型落差"),
        ]
    ):
        y = 100 + i * 485
        for x, src in [(36, old), (1008, new)]:
            if rect:
                page.paste(src[f].crop(rect), (x, y))
            else:
                fit(page, src[f], x, y, 960, 450)
        text(page, 38, y + 465, f"F{f}    {why}", 21, GOLD)
    save(page, HERE / "revision.jpg")


def encoding(wide, tall, frames):
    from cut import Cut

    # 1:1 PNG avoids adding a third, undocumented JPEG pass to the comparison.
    page = board(
        1672,
        1900,
        "细纹能留下多少",
        "每组左：合成原像素   /   右：随库视频解码   ·   局部 1:1，标注 RGB 平均绝对差",
    )
    for i, (movie, samples) in enumerate(
        (
            (
                wide,
                [
                    (102, 1080, 116),
                    (201, 945, 90),
                    (334, 600, 430),
                    (401, 695, 362),
                    (463, 852, 126),
                    (522, 928, 167),
                ],
            ),
            (
                tall,
                [
                    (102, 572, 121),
                    (201, 318, 956),
                    (334, 265, 915),
                    (401, 291, 847),
                    (463, 340, 510),
                    (522, 607, 944),
                ],
            ),
        )
    ):
        cut = Cut(frames, i == 1)
        x = 32 + 814 * i
        for j, (f, u, v) in enumerate(samples):
            rect = (u, v, u + 396, v + 250)
            y = 110 + j * 296
            source = cut.frame(f).crop(rect)
            decoded = movie[f].crop(rect)
            error = np.abs(np.asarray(source, dtype="int16") - np.asarray(decoded)).mean()
            assert error < 15, (cut.name, f, error)
            label = "竖" if i else "横"
            print(label, f, round(error, 3), flush=True)
            text(
                page, x, y + 271, f"{label}镜 F{f}     ·     ({u}, {v})     ·     {error:.2f} / 255", 21, ICE
            )
            page.paste(source, (x, y))
            page.paste(decoded, (x + 402, y))
    page.save(HERE / "detail.png")


def inspect(folder, movie, tall):
    def thumbnails(file, half=False):
        raw, log = decode(file, "scale=90:160:flags=area" if tall else "scale=160:90:flags=area", 540)
        assert ("15 fps" if half else "30 fps") in log and ("Audio:" not in log) == half, log
        assert ("1080x1920" if tall else "1920x1080") in log
        assert ("00:00:36.00" if half else "00:00:18.00") in log
        return np.frombuffer(raw, np.uint8).reshape(540, 90 * 160 * 3).astype("int16")

    name = "平安镇·雪夜归狮V2·" + ("竖" if tall else "横")
    master = thumbnails(folder / (name + ".mp4"))

    # Read both AAC tracks. Compare with the source after decoding and allow final frame padding.
    def pcm(path):
        samples = subprocess.check_output(
            [
                FF,
                "-v",
                "error",
                "-xerror",
                "-i",
                str(path),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "48000",
                "-f",
                "f32le",
                "pipe:1",
            ]
        )
        a = np.frombuffer(samples, np.float32)
        assert 864000 <= len(a) < 865024, (path, len(a))
        return a[:864000]

    ref = pcm(HERE.parent / "music/home.mp3")
    track = pcm(movie)
    assert np.array_equal(track, pcm(folder / (name + ".mp4")))
    for t in [4.015, 10.70, 11.15, 13.40, 16.20, 17.25]:
        k = round(48000 * t)
        lag = np.correlate(track[k - 1024 : k + 6000 + 1024], ref[k : k + 6000], "valid").argmax() - 1024
        assert abs(lag) <= 2, (t, lag)
    print(movie.name, "six sound cues within 2 samples")
    for file, half in [(movie, False), (folder / (name + "·半速静音.mp4"), True)]:
        diff = np.abs(master - thumbnails(file, half)).mean(axis=1)
        print(
            file.name,
            file.stat().st_size,
            "bytes / 540 frames; thumbnail RGB MAE mean/max",
            round(diff.mean(), 3),
            round(diff.max(), 3),
            "@",
            diff.argmax(),
            flush=True,
        )
        assert diff.max() < 6, "frame mismatch"


if __name__ == "__main__":
    numbers = set(KEYS) | {201} | set(range(332, 344)) | {n + 96 for n in BEATS}
    a, b = HERE / "landscape.mp4", HERE / "portrait.mp4"
    wide = sample(a, numbers, (1920, 1080), 540)
    tall = sample(b, numbers, (1080, 1920), 540)
    story(wide, tall)
    contact(wide, tall)
    if len(sys.argv) > 1:
        folder = Path(sys.argv[1])
        compare(wide, folder)
        inspect(folder, a, False)
        inspect(folder, b, True)
    if len(sys.argv) > 2:
        frames = Path(sys.argv[2])
        encoding(wide, tall, frames)
        if (frames / "firstcut").is_dir():
            revision(wide, tall, frames / "firstcut")
