"""把三段表演和五段局部测试合成在同一片场。240 格演员原稿与 480 × 270 展映图层分开。"""

import csv, json, math, os, subprocess, sys, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from reference.board import text

root = Path(__file__).resolve().parent
work = Path(sys.argv[1])
dest = root / "film"
dest.mkdir(exist_ok=True)
size = (480, 270)
shots = {
    "lion": (
        240,
        [
            0,
            10,
            12,
            16,
            34,
            37,
            54,
            76,
            84,
            94,
            119,
            132,
            138,
            141,
            146,
            151,
            157,
            170,
            180,
            192,
            198,
            199,
            201,
            207,
            210,
            213,
            218,
            225,
            239,
        ],
    ),
    "door": (
        120,
        [0, 5, 20, 22, 25, 32, 40, 48, 56, 58, 61, 63, 66, 69, 72, 78, 80, 85, 88, 91, 96, 107, 118],
    ),
    "pair": (135, [0, 12, 23, 36, 46, 53, 61, 73, 87, 93, 96, 99, 106, 110, 112, 113, 124, 134]),
    "turn": (96, [0, 4, 5, 7, 14, 29, 44, 59, 74, 80, 81, 83, 84, 89]),
    "face": (60, [0, 6, 8, 9, 10, 12, 14, 18, 23, 25, 38, 45, 50, 52, 59]),
}


# 保留母片帧号。取固定整格，不逐帧跟手平移；三段共用母片的无损层。
details = {
    "wave": ("door", 72, 120, (208, 95, 160, 90), [72, 77, 81, 85, 88, 91, 96, 100, 102, 107, 113, 118]),
    "grip": ("pair", 36, 90, (159, 145, 96, 54), [36, 46, 48, 55, 61, 65, 74, 81, 87]),
    "point": ("pair", 87, 135, (224, 155, 96, 54), [87, 93, 94, 96, 98, 100, 102, 106, 109, 115, 124, 131]),
}


def rgba(path):
    with Image.open(path) as im:
        return im.convert("RGBA")


def tile(im, i, n, cols):
    x = i % cols * n
    y = i // cols * n
    return im.crop((x, y, x + n, y + n))


def expose(name):
    with (root / name / "exposure.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    items = []
    for row in rows:
        start = int(row.get("frame", row.get("f")))
        if start > len(items):
            items.extend([items[-1]] * (start - len(items)))
        assert start == len(items)
        items.append(row)
    return items + [items[-1]] * (shots[name][0] - len(items))


pose = expose("lion")
cels = rgba(root / "lion/cels.png")
up = rgba(root / "lion/listen.png")
balls = rgba(root.parent / "film/ball.png")


def cub(f):
    return tile(cels, int(pose[f]["cell"]), 240, 10)


def ramp(f, a, b):
    t = max(0, min(1, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def backdrop(name):
    if name in ("lion", "face"):
        bg = rgba(root.parent / "film/porch.png").crop((96, 0, 896, 450))
    else:
        bg = rgba(root.parent / "film/bridge.png")
    bg = bg.resize(size, Image.Resampling.BOX)
    if name == "pair":
        # F102–126 让出指尖轮廓：延续同高水纹与横档，撤下正对手腕的一根雪柱。
        bg.paste(bg.crop((277, 153, 290, 198)), (290, 153))
        # 横档的高亮雪边退到水纹亮度以下，避免牵手和展指时读成握栏。
        for y in (171, 190):
            bar = bg.crop((0, y, 480, y + 2))
            bg.paste(
                (58, 82, 116, 255),
                (0, y, 480, y + 2),
                bar.getchannel("R").point(lambda v: 255 if v > 100 else 0),
            )
    return Image.alpha_composite(bg, Image.new("RGBA", size, (23, 21, 49, 70 if name != "face" else 152)))


def shadow(a, x, y, rx, ry, alpha=115):
    ImageDraw.Draw(a).ellipse((x - rx, y - ry, x + rx, y + ry), fill=(16, 12, 34, alpha))


def ball(f):
    # 石板微斜。球在坡顶几乎停下，在起跳前就已开始沿原路回滚。
    if f <= 89:
        x = 207 - 230 * (1 - min(1, max(0, (f - 29) / 60))) ** 2
    elif f < 146:
        x = 207 - 61 * ((f - 89) / 57) ** 2
    else:
        x = 146 - 82 * (1 - (1 - min(1, (f - 146) / 76)) ** 2)
    x = round(x)
    y = 228 - round((x - 65) * 0.055)
    return (
        x,
        y,
        tile(balls, round(x * 28 / (2 * math.pi * 17)) % 28, 64, 7).resize((40, 40), Image.Resampling.BOX),
    )


def duet(a, source, x, ground, n, mirror=False):
    b = ImageOps.mirror(source) if mirror else source
    b = b.resize((n, n), Image.Resampling.NEAREST)
    shadow(a, x, ground - 3, round(n * 0.32), 5)
    a.alpha_composite(b, (x - n // 2, ground - round(n * 238 / 240)))


def scene(name, f, table):
    a = Image.new("RGBA", size)
    s = Image.new("RGBA", size)
    if name == "lion":
        t = pose[f]
        x = 344 + int(t["offset"])
        s.alpha_composite(cub(f), (x - 120, 1))
        shadow(a, x, 232, 81, 10, 86)
        for foot, lift, y in [
            ("fore", "lift", 239),
            ("far", "lift2", 227),
            ("hind", "lift3", 239),
            ("back", "lift4", 228),
        ]:
            h = int(t[lift])
            shadow(a, 344 + int(t[foot]) - 4, y - 1, 16 + (h // 6), 3, 177 - min(130, h * 6))
        bx, by, b = ball(f)
        shadow(a, bx, by + 16, 19, 4, 145)
        a.alpha_composite(b, (bx - 20, by - 20))
        assert bx < 0 or not np.any(
            np.asarray(s)[:, :, 3][by - 18 : by + 18, max(0, bx - 17) : bx + 18] > 0
        ), f
        if 146 <= f <= 161:
            d = ImageDraw.Draw(a)
            for i, (dx, dy) in enumerate([(-14, 13), (-7, 7), (22, 14), (13, 7), (31, 10), (8, 4)]):
                t = (f - 146 - i % 3) / 13
                if 0 < t < 1:
                    u = round(185 + t * dx)
                    v = round(237 - 4 * t * (1 - t) * dy)
                    d.rectangle((u, v, u + 2, v + 1), fill="#c2deeb")
    elif name == "door":
        s = rgba(work / name / "actor" / f"{f:03}.png")
        base = rgba(work / name / f"{f:03}.png")
        t = table[f]
        k = int(t["edge"]) - 221
        if k:
            d = ImageDraw.Draw(a)
            d.polygon(
                [(215, 215), (275, 219), (276, 237), (209 - k * 2, 253), (198 - k * 2, 241)],
                (255, 167, 76, round(k * 1.7)),
            )
        # 狮与门在剖面两侧；门框遮在光上。不要把纯人物第二次叠在门前。
        animal = Image.new("RGBA", size)
        i = sum(f >= k for k in [18, 21, 24, 27, 31, 35, 39, 61, 64, 65, 66, 68, 69, 71, 77, 88])
        duet(animal, tile(up, i, 240, 6), 139, 242, 165, True)
        if k:
            arr = np.array(animal)
            weight = np.clip((np.arange(480) - 101) / 95, 0, 1) * k / 55
            arr[:, :, :3] = np.clip(arr[:, :, :3] + weight[None, :, None] * np.array([52, 18, -12]), 0, 255)
            animal = Image.fromarray(arr)
        a.alpha_composite(animal)
        a.alpha_composite(base)
        sh = Image.new("RGBA", size)
        for key in ["near", "far"]:
            shadow(sh, int(t[key]), 232 if key == "near" else 229, 13, 2)
        sh.paste((0, 0, 0, 0), mask=s.getchannel("A"))
        a.alpha_composite(sh)
        return s, a
    elif name == "pair":
        s = rgba(work / name / f"{f:03}.png")
        t = table[f]
        for person in ("m", "g"):
            for foot in ("Near", "Far"):
                k = person + foot
                shadow(
                    a,
                    int(t[k + "X"]),
                    232,
                    12 if person == "m" else 9,
                    2,
                    130 if int(t[k + "Y"]) >= 230 else 50,
                )
        duet(a, cub(min(f // 2, 31)), 391, 228, 152)
    else:
        s.alpha_composite(rgba(work / name / f"{f:03}.png"), (120, 0 if name == "turn" else 15))
        if name == "turn":
            shadow(a, 240, 234, 73, 7)
    a.alpha_composite(s)
    return s, a


def sheet(ims, file):
    # 只存曝光变化的格。每部片两张无损透明层，不烧背景或标题。
    ids = {}
    frames = []
    unique = []
    for im in ims:
        key = hashlib.sha256(im.tobytes()).digest()
        if key not in ids:
            ids[key] = len(unique)
            unique.append(im)
        frames.append(ids[key])
    out = Image.new("RGBA", (4800, 270 * math.ceil(len(unique) / 10)))
    for i, im in enumerate(unique):
        out.paste(im, (i % 10 * 480, i // 10 * 270))
    out.save(file, lossless=True, method=3)
    with Image.open(file) as check:
        check.load()
        for i, im in enumerate(unique):
            x = i % 10 * 480
            y = i // 10 * 270
            test = check.crop((x, y, x + 480, y + 270))
            assert test.getchannel("A").tobytes() == im.getchannel("A").tobytes()
            assert Image.alpha_composite(bg, im).tobytes() == Image.alpha_composite(bg, test).tobytes()
    return frames


def movie(name, frames):
    ff = os.environ.get("FFMPEG", "ffmpeg")
    args = [
        ff,
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "480x270",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-vf",
        "scale=1920:1080:flags=neighbor,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-crf",
        "15",
        "-preset",
        "fast",
        "-movflags",
        "+faststart",
        str(dest / f"{name}.mp4"),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
        for im in frames:
            proc.stdin.write(im.convert("RGB").tobytes())
        proc.stdin.close()
        assert not proc.wait()
    # 同一组曝光拉长时间戳，不补帧、不做光流。
    subprocess.run(
        [
            ff,
            "-v",
            "error",
            "-y",
            "-i",
            dest / f"{name}.mp4",
            "-c",
            "copy",
            "-bsf:v",
            "setts=pts=2*PTS:dts=2*DTS:duration=2*DURATION",
            "-movflags",
            "+faststart",
            dest / f"{name}-half.mp4",
        ],
        check=True,
    )


def panel(name, frames, solo, keys, start=0):
    out = Image.new("RGB", (1520, 90 + math.ceil(len(keys) / 3) * 360), "#1b233a")
    text(
        out,
        26,
        18,
        "回灯渡   /   "
        + dict(
            lion="小狮子与绣球",
            pair="娘，快看",
            door="外婆开门",
            face="眉眼与下颌",
            turn="换脚转身",
            wave="招手 · 翻掌与收指",
            grip="牵手 · 拉紧与回落",
            point="指向 · 展指与放松",
        )[name],
        34,
    )
    for i, f in enumerate(keys):
        x = i % 3 * 500 + 20
        y = i // 3 * 360 + 78
        out.paste(frames[f - start], (x, y))
        text(out, x, y + 281, f"F{f:03}    {f / 30:.2f} s")
        matte = solo[f - start].getchannel("A").resize((113, 64), 0)
        out.paste("#090e1b", (x + 367, y + 274, x + 480, y + 338))
        out.paste("#f5dbb4", (x + 367, y + 274, x + 480, y + 338), matte)
    out.save(dest / f"{name}-keys.png")


if __name__ == "__main__":
    for name in sys.argv[2:] or shots:
        bg = backdrop(name)
        count, keys = shots[name]
        table = expose(name) if name in ("pair", "door") else None
        solo, fg = zip(*(scene(name, f, table) for f in range(count)))
        frames = [Image.alpha_composite(bg, im) for im in fg]
        panel(name, frames, solo, keys)
        print(name, count, flush=True)
        if os.environ.get("STILLS"):
            continue
        bg.save(dest / (name + ".png"))
        idx = [
            sheet(ims, dest / (name + suffix + ".webp")) for ims, suffix in [(fg, "-scene"), (solo, "-actor")]
        ]
        (dest / f"{name}.js").write_text(
            f"films.{name}=" + json.dumps(dict(keys=keys, layers=idx), separators=(",", ":")) + ";\n",
            encoding="utf8",
        )
        movie(name, frames)
        for clip, (parent, start, end, rect, marks) in details.items():
            if parent != name:
                continue
            x, y, w, h = rect
            assert 0 <= start < end <= count and 480 % w == 270 % h == 0 and 480 // w == 270 // h
            assert (
                x >= 0 and y >= 0 and x + w <= 480 and y + h <= 270 and all(start <= k < end for k in marks)
            )

            def cut(ims):
                return [im.crop((x, y, x + w, y + h)).resize(size, 0) for im in ims[start:end]]

            close = cut(frames)
            panel(clip, close, cut(solo), marks, start)
            meta = dict(parent=parent, start=start, end=end, rect=rect, keys=marks)
            (dest / f"{clip}.js").write_text(
                f"films.{clip}=" + json.dumps(meta, separators=(",", ":")) + ";\n", encoding="utf8"
            )
            movie(clip, close)
