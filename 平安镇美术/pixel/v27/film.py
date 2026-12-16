"""原格表演与环境分开合成。用每条腿的足谱，不用人物外接框推接触。"""

import csv
import os
import shutil
import subprocess
import sys
from functools import lru_cache
from math import sin
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
from plates import root, sprite
from v24.river import river, tint

clips = {
    "wave": 150,
    "wave24": 120,
    "walk": 195,
    "gate": 210,
    "garden": 1080,
    "bridge": 480,
}
boxes = {"garden": (160, 104, 800, 464), "walk": (40, 116, 552, 404)}
ff = os.getenv("FFMPEG", "ffmpeg")


@lru_cache(None)
def table(file):
    with open(file, encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


@lru_cache(None)
def prop(name):
    return Image.open(root.parents[1] / "film" / (name + ".png")).convert("RGBA")


@lru_cache(None)
def ball(cell):
    x, y = cell % 7 * 64, cell // 7 * 64
    return prop("ball").crop((x, y, x + 64, y + 64)).resize((39, 39), 0)


@lru_cache(None)
def backdrop():
    a = river(0)
    a.paste(a.crop((0, 403, 960, 540)).resize((960, 194), 0), (0, 346))
    tint(a, 405, 403, 370, 53, (31, 11, 3))
    return a


def night(f, loop=False):
    # 船在栏后。流苏晚于灯身，来自上一拍的灯尾。
    phase = round(f * 912 / 1079) if loop else f
    b = river(phase)
    a = backdrop().copy()
    a.paste(b.crop((0, 0, 960, 151)))
    if loop or f > 5:
        prev = river(phase - 6)
        for x, y in [(64, 118), (873, 116), (193, 57), (782, 44)]:
            a.paste(prev.crop((x - 16, y, x + 17, y + 25)), (x - 16, y))
    boat = prop("boat").resize((87, 50), 0)
    x = (-15 + round(f * 0.8)) if loop else 85 + round(f * 0.49)
    y = 305 + round(sin(f * 0.09))
    for post in (23, 207, 667, 840, 935):
        if x - 17 < post < x + 104:
            boat = boat.copy()
            ImageDraw.Draw(boat).rectangle(
                (post - 17 - x, 333 - y, post + 17 - x, 50), (0, 0, 0, 0)
            )
    b.paste(boat, (x, y), boat)
    a.paste(b.crop((0, 151, 960, 403)).resize((960, 195), 0), (0, 151))
    return a


def spot(a, x, y, r, lift=0):
    d = ImageDraw.Draw(a, "RGBA")
    x, y = round(x), round(y)
    d.ellipse((x - r, y - 4, x + r, y + 3), (10, 9, 33, max(22, 100 - int(lift * 4))))
    if not lift:
        d.ellipse((x - r + 3, y - 2, x + r - 3, y + 1), (14, 9, 29, 148))


def load(folder, f):
    with Image.open(folder / f"{f:03}.png") as p:
        return p.copy()


def people(work, f):
    m, k, g = [load(work / folder, f) for folder in ("mom", "kid", "mom/grip")]
    # 露掌在袖外，腕根藏进各自的袖里。
    for p in (k, m) if 270 <= f < 354 else (m, k):
        g.alpha_composite(p)
    return g


def beast(work, key, f):
    folder = work / "lion" / key
    row = table(folder / "track.csv")[f]
    p = sprite(load(folder, f))
    s = p.width / 192
    x, y = {"garden": (552, 402), "gate": (226, 397), "bridge": (678, 394)}[key]
    sign = -1 if key == "gate" else 1
    if sign < 0:
        p = p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    cx = x + sign * round(float(row["root"]) * s)
    left = cx - p.width // 2
    top = y - round(190 * s)
    if key == "gate":
        assert left + p.getbbox()[2] < 432, (f, left, p.getbbox())
    return p, left, top, row, x, y, s, sign


def scene(work, key, f):
    if key.startswith("wave"):
        a = Image.new("RGB", (480, 270), "#363249")
        r = table(
            root / "wave" / ("exposure24.csv" if key == "wave24" else "exposure30.csv")
        )[f]
        for side in ("near_", "far_"):
            boot = r[side + "boot"]
            offset = {"east": 4, "left": -3, "r_left": 3, "rock": 5, "toe": 8}.get(
                boot, 0
            )
            spot(
                a,
                int(r[side + "ankleX"]) + offset,
                int(r[side + "footY"]) + 1 if r[side + "footY"] else 255,
                17,
                0 if int(r[side + "plant"]) else 13,
            )
        p = load(work / key, f)
        a.paste(p, (0, 0), p)
        return a
    a = night(f, key == "garden")
    if key == "gate":
        tint(a, 420, 392, 142, 56, (52, 19, 4))
        g = load(work / "elder", f)
        a.paste(g, (0, 0), g)
    if key in ("bridge", "walk"):
        for actor in ("mom", "kid"):
            r = table(root / actor / "exposure.csv")[f]
            for side in ("near", "far"):
                spot(
                    a,
                    int(r[side + "X"]) + 3,
                    int(r[side + "Y"]) + 1,
                    17 if actor == "mom" else 13,
                    float(r[side + "Lift"]),
                )
        g = people(work, f)
        if f < 115:
            # 左侧近灯只暖衣裳，不染原狮。随演员走出灯池自然收掉。
            rgb = g.convert("RGB")
            tint(rgb, 142, 225, 153, 198, (16, 7, 1))
            a.paste(rgb, (0, 0), g)
        else:
            a.paste(g, (0, 0), g)
    if key != "walk":
        p, left, top, r, x, y, s, sign = beast(work, key, f)
        for leg, dy in [("near", 0), ("far", -9), ("hind", 0), ("back", -8)]:
            spot(
                a,
                x + sign * float(r[leg + "X"]) * s,
                y + dy * s,
                18,
                float(r[leg + "Lift"]),
            )
        a.paste(p, (left, top), p)
        if r["ballX"]:
            dx = round(float(r["ballX"]) * s)
            dy = round(float(r["ballY"]) * s)
            q = ball(round(dx * 0.25) % 28)
            if key == "garden" and 680 <= f <= 895:
                # 线从画外牵上来，球离开地面时不画贴影。
                draw = ImageDraw.Draw(a)
                draw.line((x + dx, y + dy, 180, 65), "#85283b", 3)
                draw.line((x + dx, y + dy, 180, 65), "#ec945c")
                spot(a, x + dx, y, 14, 25)
            else:
                spot(a, x + dx, y + dy + 17, 17)
            a.paste(q, (x + dx - 19, y + dy - 19), q)
    return a.crop(boxes[key]) if key in boxes else a


def encode(work, key):
    out = work / "frames" / key
    out.mkdir(parents=True, exist_ok=True)
    dst = work / (key + ".mp4")
    target = root / "film"
    target.mkdir(exist_ok=True)
    w, h = scene(work, key, 0).size
    rate = 24 if key == "wave24" else 30
    cmd = [
        ff,
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        f"{w}x{h}",
        "-pix_fmt",
        "rgb24",
        "-r",
        str(rate),
        "-i",
        "-",
        "-vf",
        "scale=iw*2:ih*2:flags=neighbor",
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-preset",
        "veryfast",
        "-crf",
        "14",
        "-g",
        "12",
        "-bf",
        "0",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(dst),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        try:
            for f in range(clips[key]):
                a = scene(work, key, f)
                a.save(out / f"{f:03}.png", compress_level=1)
                proc.stdin.write(a.tobytes())
        finally:
            proc.stdin.close()
    assert not proc.returncode
    out = subprocess.check_output(
        [ff, "-v", "error", "-i", str(dst), "-f", "framemd5", "-"]
    )
    assert sum(line.startswith(b"0,") for line in out.splitlines()) == clips[key]
    shutil.copyfile(dst, target / dst.name)
    print(key, clips[key], dst.stat().st_size, flush=True)


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert work.is_dir() and not work.is_relative_to(root.parents[2])
    for key in sys.argv[2:] or clips:
        encode(work, key)
