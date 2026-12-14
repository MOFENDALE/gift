"""Render the two continuous edits from the same 30 fps clock. No audio, retime or repeated pose."""

from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reel"))
from carmine import shade
from proof import FF, GOLD, board, decode, fit, sample, save, text

FORMATS = {"": (1920, 1080), "-v": (1080, 1920)}


def collar(mask):
    # Regression probe for the cord breaking through the ivory ruff, in these two reverse shots only.
    box = (420, 963, 726, 1273) if mask.width == 1080 else (864, 437, 1170, 747)
    r, g, b, a = np.asarray(mask.crop(box)).transpose(2, 0, 1)
    ivory = (r > 200) & (g > 190) & (b > 155) & (a > 210)
    trim = (r < 60) & (g > 80) & (b > 66) & (a > 225)
    return int(
        np.sum(
            trim[12:-12, 12:-12]
            & ivory[:-24, 12:-12]
            & ivory[24:, 12:-12]
            & ivory[12:-12, :-24]
            & ivory[12:-12, 24:]
        )
    )


def develop(root, name):
    folder = root / "print" / name
    folder.mkdir(parents=True, exist_ok=True)
    margins = []
    for f in range(306, 332 if name.startswith("yard") else 360):
        path = Path(name) / f"{f}.png"
        with Image.open(root / "shot" / path) as image, Image.open(root / "masks" / path) as mask:
            assert mask.size == FORMATS["-v" if name.endswith("-v") else ""]
            x, y, r, b = mask.getchannel("A").getbbox()
            margins.append((x, y, mask.width - r, mask.height - b))
            assert min(margins[-1]) > 16, (path, margins[-1])
            if name.startswith("answer"):
                assert collar(mask) < 10, (path, "check teal cord at throat")
            shade(image, mask).save(root / "print" / path, compress_level=1)
    print(name, "min clearance", np.min(margins, axis=0), flush=True)


def encode(root, suffix, cut):
    size = FORMATS[suffix]
    small = (320, 180) if not suffix else (180, 320)
    name = ("home" if cut else "light") + suffix
    tmp = HERE / f"{name}.part.mp4"
    cmd = [
        FF,
        "-y",
        "-v",
        "error",
        "-filter_threads",
        "2",
        "-f",
        "image2pipe",
        "-framerate",
        "30",
        "-c:v",
        "png",
        "-threads",
        "2",
        "-i",
        "pipe:0",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-crf",
        "16",
        "-preset",
        "fast",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-movflags",
        "+faststart",
        str(tmp),
    ]
    originals = []
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for f in range(306, 360):
            camera = ("yard" if cut and f < 332 else "answer") + suffix
            path = root / "print" / camera / f"{f}.png"
            with Image.open(path) as image:
                assert image.size == size
                originals.append(np.asarray(image.resize(small, Image.Resampling.BOX)))
            proc.stdin.write(path.read_bytes())
        proc.stdin.close()
    assert not proc.returncode
    raw, log = decode(tmp, "scale=%d:%d:flags=area" % small, 54)
    assert all(k in log for k in ["00:00:01.80", "%dx%d" % size, "30 fps"]) and "Audio:" not in log, log
    frames = np.frombuffer(raw, np.uint8).reshape(54, small[1], small[0], 3).astype("int16")
    delta = np.abs(frames - originals).mean(axis=(1, 2, 3))
    assert delta.max() < 4 and np.any(np.diff(frames, axis=0), axis=(1, 2, 3)).all(), name
    print(name, "source vs decode, mean/max", delta.mean(), delta.max(), flush=True)
    tmp.replace(HERE / f"{name}.mp4")


def greeting(root):
    # The hand is only a few pixels in the wide shot. Keep this study at the same speed and crop the original.
    output = HERE.parent / "grandmother/answer.mp4"
    tmp = output.with_suffix(".part.mp4")
    args = [
        FF,
        "-y",
        "-v",
        "error",
        "-filter_complex_threads",
        "2",
        "-framerate",
        "30",
        "-start_number",
        "306",
        "-i",
        str(root / "resident/%03d.png"),
        "-filter_complex",
        "color=c=0xf7edda:s=1200x3000:r=30,format=rgb24[bg];[bg][0:v]overlay=shortest=1:format=rgb,"
        "crop=1188:2112:6:90,scale=1080:1920:flags=lanczos:out_color_matrix=bt709,format=yuv420p",
        "-frames:v",
        "26",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-crf",
        "16",
        "-colorspace",
        "bt709",
        "-movflags",
        "+faststart",
        str(tmp),
    ]
    subprocess.run(args, check=True)
    shots = sample(tmp, [0, 14, 25], (1080, 1920), 26)
    assert np.mean(np.abs(np.asarray(shots[25], dtype="i") - np.asarray(shots[14]))) > 1
    tmp.replace(output)


def contact():
    page = board(
        2184, 2588, "回灯渡   /   进来吧", "横与竖为独立机位     ·     四条试镜原片解码     /     30 fps"
    )
    poses = {
        306: "门还关着",
        317: "望向外婆",
        320: "穿过门缝的光",
        331: "招手与抬掌",
        332: "反打接入",
        346: "落掌",
        348: "压肩",
        359: "收势",
    }
    for suffix, size in FORMATS.items():
        for name in ("home", "light"):
            keys = [f for f in poses if f < 332 or name == "home"]
            frames = sample(HERE / f"{name}{suffix}.mp4", [f - 306 for f in keys], size, 54)
            for j, f in enumerate(keys):
                if f < 332:
                    col, row = int(name == "light"), j
                else:
                    col, row = j % 2, 4 + (j - 4) // 2
                x, y = 30 + col * 1066, 100 + row * 415
                if suffix:
                    fit(page, frames[f - 306], x + 628, y, 195, 346)
                else:
                    fit(page, frames[f - 306], x, y, 615, 346)
                    text(page, x + 850, y + 137, f"骨架 {f}", 23, GOLD)
                    text(page, x + 850, y + 178, poses[f], 22)
                    text(page, x + 850, y + 219, "望门" if f < 332 and not col else "反打", 21)
    save(page, HERE / "reply.jpg")


def exposure(root):
    page = board(
        2316,
        1982,
        "一盏灯   /   三种开度",
        "固定骨架 320 与灯位，只动门扇    ·    上 横镜    /    下 竖镜    ·    原片取样 1 : 1",
    )
    for suffix, crop, regions, top in [
        (
            "",
            (521, 87, 1261, 901),
            [(826, 815, 871, 847), (929, 507, 963, 532), (833, 264, 864, 295), (1522, 168, 1549, 193)],
            104,
        ),
        (
            "-v",
            (101, 565, 841, 1379),
            [(409, 1325, 462, 1360), (516, 1001, 561, 1036), (412, 752, 450, 780), (665, 432, 700, 468)],
            1046,
        ),
    ]:
        values = []
        for i, (stem, label) in enumerate([("hold0", "闭门"), ("320", "门帧 014"), ("hold29", "全开")]):
            path = root / "shot" / ("answer" + suffix) / (stem + ".png")
            with Image.open(path) as im:
                assert im.size == FORMATS[suffix] and im.mode == "RGB"
                values.append([np.array(im.crop(r)).mean((0, 1)).round().astype(int) for r in regions])
                x = 32 + 756 * i
                page.paste(im.crop(crop), (x, top))
                a, b, c, d = values[-1]
                text(page, x, top + 847, label, 23, GOLD)
                text(
                    page,
                    x + 740,
                    top + 847,
                    f"爪尖 R {a[0]}    白须 R {b[0]}    额镜 G {c[1]}    远景 R {d[0]}",
                    22,
                    anchor="rm",
                )
        v = np.array(values)
        print("answer" + suffix, "toe, whiskers, mirror, background (RGB)", v.tolist())
        assert np.all(v[2, :2, 0] - v[0, :2, 0] > 45) and np.ptp(v[:, 3], axis=0).max() < 4
    save(page, HERE / "light.jpg")


def margins(root):
    page = board(
        2216,
        1684,
        "尾尖   /   竖镜重新取景",
        "骨架 306，左侧两列望门、右侧两列反打    ·    上整幅    /    下原尺寸",
    )
    for j, (cam, box) in enumerate([("yard-v", (0, 920, 520, 1400)), ("answer-v", (560, 725, 1080, 1205))]):
        for i, base in enumerate([root / "first", root]):
            x = 32 + (2 * j + i) * 540
            with Image.open(base / "shot" / cam / "306.png") as im:
                fit(page, im, x, 100, 520, 925)
                page.paste(im.crop(box), (x, 1116))
            a, _, b, _ = Image.open(base / "masks" / cam / "306.png").getchannel("A").getbbox()
            n = 1080 - b if j else a
            text(page, x, 1068, ("重拍" if i else "初拍") + f"    /    尾尖侧留白 {n} px", 24, GOLD)
    save(page, HERE / "margins.jpg")


def revision(root):
    page = board(
        1940,
        1908,
        "西院   /   谁在门里",
        "左   初拍     /     右   返修    ·    同机位同姿势时刻，取自未勾线竖镜",
    )
    for j, (cam, f, box, why) in enumerate(
        [
            ("yard-v", 331, (421, 585, 885, 831), "门里   ·   外婆不再望向空处，低眼认人后抬手相迎"),
            ("answer-v", 320, (210, 893, 674, 1139), "迎光   ·   收进颈绒下的青色滚边"),
            ("answer-v", 346, (235, 989, 699, 1235), "落掌   ·   白须与披被分开"),
        ]
    ):
        y = 100 + j * 596
        for i, folder in enumerate((root / "previous", root)):
            with Image.open(folder / "shot" / cam / f"{f}.png") as im:
                page.paste(im.crop(box).resize((928, 492), Image.Resampling.NEAREST), (32 + i * 948, y))
        text(page, 32, y + 536, f"骨架 {f}    /    {why}    ·    2×", 26, GOLD)
    save(page, HERE / "revision.jpg")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for suffix in FORMATS:
        for camera in ("yard", "answer"):
            develop(root, camera + suffix)
        for cut in (True, False):
            encode(root, suffix, cut)
    greeting(root)
    contact()
    exposure(root)
    if (root / "first").is_dir():
        margins(root)
    if (root / "previous").is_dir():
        revision(root)
