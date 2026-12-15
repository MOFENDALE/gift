"""30 fps，单一绝对帧号。只在镜头调度层放置整张演员，手、眼和换脚来自各自原稿。"""

import csv, os, sys, math, hashlib, json, subprocess
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageOps, ImageChops
import numpy as np
from river import root, film, river, tint

sys.path.insert(0, str(root.parent))
from reference.board import text

out = root / "film"
work = Path(sys.argv[1])
shots = {
    "pair": (
        "娘，快看",
        312,
        [
            0,
            36,
            64,
            78,
            88,
            93,
            96,
            101,
            114,
            125,
            144,
            150,
            154,
            174,
            186,
            190,
            209,
            223,
            239,
            253,
            265,
            275,
            289,
            303,
            311,
        ],
    ),
    "door": (
        "外婆开门",
        180,
        [0, 20, 25, 40, 56, 69, 80, 85, 91, 102, 110, 118, 126, 136, 143, 155, 163, 172, 179],
    ),
    "lion": (
        "小狮子与绣球",
        240,
        [
            0,
            12,
            34,
            54,
            76,
            84,
            119,
            132,
            141,
            145,
            146,
            151,
            170,
            192,
            195,
            198,
            199,
            202,
            208,
            210,
            217,
            218,
            220,
            239,
        ],
    ),
    "turn": ("换脚转身", 144, [0, 5, 14, 28, 37, 44, 52, 59, 74, 81, 95, 103, 113, 120, 121, 122, 132, 143]),
}
balls = Image.open(film / "ball.png").convert("RGBA")


def key(f, *points):
    for (i, a), (j, b) in zip(points, points[1:]):
        if f <= j:
            return round(a + (b - a) * max(0, f - i) / (j - i))
    return points[-1][1]


@lru_cache(None)
def table(file):
    with (root / file).open(encoding="utf-8-sig") as src:
        return list(csv.DictReader(src))


def load(folder, f):
    with Image.open(work / folder / f"{f:03}.png") as im:
        return im.convert("RGBA")


def ball(f, small):
    if small:
        # Stone falls to the right. The ball slows to the crest, comes back under
        # the raised far paw; toe passes above it, drops on the left, then sweeps.
        if f <= 36:
            x = 619
        elif f <= 57:
            x = 600 + round(19 * ((57 - f) / 21) ** 2)
        elif f <= 96:
            x = 600 + round(61 * ((f - 57) / 39) ** 2)
        else:
            x = key(f, (96, 661), (99, 674), (106, 716), (115, 765), (132, 843), (153, 927), (171, 995))
        return x, 438 + round((x - 600) * 0.082), 20
    if f <= 89:
        x = 207 - 230 * (1 - max(0, (f - 29) / 60)) ** 2
    elif f < 146:
        x = 207 - 61 * ((f - 89) / 57) ** 2
    else:
        x = 146 - 82 * (1 - (1 - min(1, (f - 146) / 76)) ** 2)
    x = round(x)
    return 2 * x, 456 - 2 * round((x - 65) * 0.055), 35


def prop(im, f, small):
    x, y, r = ball(f, small)
    k = round((x - (619 if small else 0)) * 28 / (2 * math.pi * r)) % 28
    a, b = k % 7 * 64, k // 7 * 64
    n = round(64 * r / 28)
    img = balls.crop((a, b, a + 64, b + 64)).resize((n, n), 0)
    ImageDraw.Draw(im, "RGBA").ellipse((x - r, y + r - 5, x + r, y + r + 4), (13, 9, 27, 145))
    im.paste(img, (x - n // 2, y - n // 2), img)


def actor(im, art, x=0, y=0, heat=0, landing=None, paws=None):
    # Contact shadow follows individual soles, not the horizontal centre of the cel.
    l, u, r, b = art.getbbox()
    a = art.crop((l, u, r, b))
    x += l
    y += u
    d = ImageDraw.Draw(im, "RGBA")
    w, h = a.size
    mask = a.getchannel("A")
    feet = np.array(mask.crop((0, max(0, h - 38), w, h))) > 0
    if landing:
        d.ellipse((x - 7, 448, x + w + 8, 484), (20, 15, 41, 78))
        for foot, lift, v in [
            ("fore", "lift", 478),
            ("far", "lift2", 454),
            ("hind", "lift3", 478),
            ("back", "lift4", 456),
        ]:
            u = 688 + int(landing[foot]) * 2
            h = int(landing[lift])
            r = 32 + h // 3
            d.ellipse((u - r, v - 6, u + r, v + 5), (13, 10, 32, max(30, 170 - h * 6)))
    elif paws:
        px = [v[0] for v in paws]
        py = [v[1] for v in paws]
        d.ellipse((min(px) - 27, min(py) - 4, max(px) + 27, max(py) + 6), (20, 15, 41, 72))
        for u, v, lift, r in paws:
            d.ellipse((u - r, v - 5, u + r, v + 4), (13, 10, 32, 160 if not lift else max(20, 89 - 3 * lift)))
    else:
        spans = np.flatnonzero(np.diff(np.r_[False, feet.any(0), False])).reshape(-1, 2)
        for group in np.split(spans, np.flatnonzero(spans[1:, 0] - spans[:-1, 1] > 81) + 1):
            d.ellipse(
                (x + int(group[0, 0]) - 15, y + h - 15, x + int(group[-1, 1]) + 16, y + h + 8),
                (20, 15, 41, 82),
            )
        for i, j in spans:
            if j - i < 5:
                continue
            bottom = feet.shape[0] - np.nonzero(feet[:, i:j])[0].max() - 1
            if bottom > 23:
                continue
            v = y + h - bottom
            d.ellipse((x + i - 5, v - 4, x + j + 5, v + 3), (12, 9, 30, 155 - 3 * int(bottom)))
    # Rim on the lamp side only. The lower edge remains dark where the foot meets stone.
    edge = ImageChops.subtract(mask, ImageChops.offset(mask, 2 if x + w // 2 < 480 and not heat else -2, 2))
    a.paste((255, 194, 120, 255), mask=edge.point(lambda n: n * 0.36))
    if heat:
        arr = np.array(a)
        t = (np.clip((np.arange(w) + x - 163) / 259, 0, 1) * heat)[None, :, None]
        arr[:, :, :3] = np.clip(arr[:, :, :3] + t * np.array([42, 16, -6]), 0, 255)
        a = Image.fromarray(arr)
    im.paste(a, (x, y), mask)


def doorLion(f):
    a = load("cubdoor", f)
    rx = int(table("cub/door.csv")[f]["root"])
    return ImageOps.mirror(a), 216 - round(rx * 2 / 3)


def prints(file, f, x, y, scale):
    row = table(file)[f]
    feet = ("LF", "RF", "LH", "RH") if scale == 1 else ("farFront", "farBack", "nearFront", "nearBack")
    for leg in feet:
        u, v, h = [int(row[leg + "_" + axis]) for axis in ("x", "y", "lift")]
        yield (
            x + round(u * scale),
            y + round((v + h) * abs(scale)),
            round(h * abs(scale)),
            round(31 * abs(scale)),
        )


def scene(name, f):
    im = river(f, name == "lion")
    if name == "pair":
        actor(im, load("family", f))
        a = load("cub", f)
        actor(im, a.resize((320, 320), 0), 622, 145, paws=list(prints("cub/main.csv", f, 622, 145, 2 / 3)))
        prop(im, f, True)
    elif name == "door":
        im.paste(
            Image.blend(im.crop((434, 0, 552, 360)), Image.new("RGB", (118, 360), "#182748"), 0.5), (434, 0)
        )
        light = (int(table("granny/exposure.csv")[f]["edge"]) - 442) / 110
        if light:
            t = round(256 * light)
            mask = Image.new("L", im.size)
            ImageDraw.Draw(mask).polygon(
                [(442, 436), (552, 445), (553, 471), (427 - t, 524), (399 - t, 483)], 255
            )
            ray = Image.fromarray(
                np.repeat(
                    (np.clip((np.arange(960) - 133) / 307, 0, 1) * light * 108).astype("uint8")[None, :],
                    540,
                    axis=0,
                )
            )
            im.paste("#ffa342", (0, 0, *im.size), ImageChops.multiply(mask, ray))
            tint(im, 442, 440, 276, 151, (round(39 * light), round(12 * light), 1))
        a, x = doorLion(f)
        assert x - 160 + round(a.getbbox()[2] * 2 / 3) <= 424
        actor(
            im,
            a.resize((320, 320), 0),
            x - 160,
            164,
            light,
            paws=list(prints("cub/door.csv", f, x + 160, 164, -2 / 3)),
        )
        layer = load("granny", f)
        im.paste(layer, (0, 0), layer)
    elif name == "lion":
        row = table("pounce/exposure.csv")[f]
        x = 448 + int(row["offset"]) * 2
        prop(im, f, False)
        actor(im, load("pounce", f), x, 2, landing=row)
        if 146 <= f < 162:
            for i, (dx, dy) in enumerate([(-27, 26), (-11, 18), (44, 29), (26, 13), (63, 20), (17, 8)]):
                t = (f - 146 - i % 3) / 13
                if 0 < t < 1:
                    u = round(379 + t * dx)
                    v = round(476 - 4 * t * (1 - t) * dy)
                    ImageDraw.Draw(im).rectangle((u, v, u + 3, v + 1), "#bad1dd")
    elif name == "turn":
        actor(im, load("spin", f), 240, 2, paws=list(prints("spin/exposure.csv", f, 240, 2, 1)))
    return im


def sample(width, f):
    s = width / 960
    dims = (width, round(540 * s))
    suffix = str(width) if width < 960 else ""
    im = river(f).resize(dims, 0)
    for folder, x, y, side in [
        ("granny" + suffix if suffix else "granny/actor", -232, 0, 0),
        ("family" + suffix, 0, 0, 0),
        ({480: "cub240", 720: "cub360", 960: "cub"}[width], 622, 145, 320),
    ]:
        a = load(folder, f)
        if side:
            a = a.resize((round(side * s),) * 2, 0)
        else:
            assert a.size == dims, (folder, a.size)
        if x < 0:
            a = ImageOps.mirror(a)
        im.paste(a, (round(x * s), round(y * s)), a)
    return im


def strip(name, source, marks, dest):
    img = Image.new("RGB", (1440, math.ceil(len(marks) / 3) * 306), "#111c30")
    for i, f in enumerate(marks):
        x = i % 3 * 480
        y = i // 3 * 306
        im = source(f)
        img.paste(im.resize((480, 270), 0), (x, y))
        text(img, x + 12, y + 274, f"F{f:03}    ·    {f / 30:.2f} s", 17)
    img.save(dest / f"{name}-keys.png")


def digest(im):
    return hashlib.sha256(im.tobytes()).hexdigest()


def export(name):
    title, count, marks = shots[name]
    folder = out / name
    folder.mkdir(exist_ok=True, parents=True)
    strip(name, lambda f: scene(name, f), marks, out)
    # One independent delta per frame relative to an immutable first plate: scrubbing never replays a chain.
    bg = river(0, name == "lion")
    bg.save(folder / "base.png")
    ff = os.environ.get("FFMPEG", "ffmpeg")
    dst = out / f"{name}.mp4"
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
        "960x540",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-vf",
        "scale=1920:1080:flags=neighbor,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-crf",
        "15",
        "-preset",
        "veryfast",
        "-movflags",
        "+faststart",
        str(dst),
    ]
    fingerprints = []
    with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
        for j in range(0, count, 6):
            atlas = Image.new("RGBA", (1920, 1620))
            for i in range(6):
                f = j + i
                im = scene(name, f)
                fingerprints.append(digest(im))
                proc.stdin.write(im.tobytes())
                if (name, f) in [
                    ("pair", 254),
                    ("pair", 174),
                    ("pair", 114),
                    ("door", 102),
                    ("lion", 146),
                    ("turn", 81),
                ]:
                    im.save(out / f"{name}-{f}.png")
                r, g, b = ImageChops.difference(im, bg).split()
                mask = ImageChops.lighter(ImageChops.lighter(r, g), b).point([0] + [255] * 255)
                atlas.paste(im, (i % 2 * 960, i // 2 * 540), mask)
            path = folder / f"{j // 6:02}.webp"
            atlas.save(path, lossless=True, exact=True, method=1)
            with Image.open(path) as check:
                assert check.convert("RGBA").tobytes() == atlas.tobytes()
        proc.stdin.close()
        assert not proc.wait()
    (folder / "frames.sha256").write_text(
        "".join(f"{value}  {i:03}\n" for i, value in enumerate(fingerprints)), encoding="ascii"
    )
    print(
        name,
        count,
        len(set(fingerprints)),
        sum(a.stat().st_size for a in folder.glob("*.webp")),
        dst.stat().st_size,
        flush=True,
    )


if __name__ == "__main__":
    out.mkdir(exist_ok=True)
    for name in sys.argv[2:] or shots:
        if name == "sample":
            for width in (480, 720, 960):
                for f in range(96, 120):
                    im = sample(width, f)
                    if f == 96:
                        base = im.copy()
                        base.save(out / f"{width}.png")
                    r, g, b = ImageChops.difference(im, base).split()
                    mask = ImageChops.lighter(ImageChops.lighter(r, g), b).point([0] + [255] * 255)
                    im.putalpha(mask)
                    im.save(out / f"{width}-{f}.webp", lossless=True, method=1)
        elif name.startswith("test-"):
            n = name[5:]
            strip(n, lambda f: scene(n, f), shots[n][2], work)
        else:
            export(name)
    (out / "shots.js").write_text(
        "const cuts=" + json.dumps(shots, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf8"
    )
