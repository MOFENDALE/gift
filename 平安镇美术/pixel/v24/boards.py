"""Static evidence from the same RGBA calls as cut.py. Run after the actors and film are locked."""

from cut import Image, ImageOps, root, load, work, scene, sample, actor, text, table, digest
from reference.board import old
import json
from time import perf_counter

navy = "#172338"


def place(canvas, im, x, y, side):
    im = im.resize((side, side), 0)
    canvas.paste(im, (x, y), im)


def past():
    oldsheet = Image.open(root.parent / "lion/cels.png").convert("RGBA")
    rows = table("../lion/exposure.csv")

    def prev(f):
        k = int(next(r for r in reversed(rows) if int(r["frame"]) <= f)["cell"])
        x, y = k % 10 * 240, k // 10 * 240
        return oldsheet.crop((x, y, x + 240, y + 240))

    im = Image.new("RGB", (1540, 1690), navy)
    for i, title in enumerate(["V2.1    /    192", "V2.3.1    /    240", "V2.4    /    480"]):
        text(im, 42 + i * 504, 25, title, 32)
    for row, (orig, k) in enumerate([(217, 84), (238, 146), (260, 201)]):
        for col, ink in enumerate([old(orig), prev(k), load("pounce", k)]):
            x, y = 25 + col * 504, 90 + row * 528
            im.paste("#33455c", (x, y, x + 480, y + 480))
            place(im, ink, x, y, 480)
            text(im, x + 10, y + 2, "F%03d" % (orig if not col else k), 20)
    text(im, 34, 1640, "按动作配对，非同一时钟。三栏统一方格；左栏用最近邻取样，原格看 V2.1 基准板。", 22)
    im.save(root / "identity.png")


def ensemble():
    im = scene("pair", 174)
    actor(im, ImageOps.mirror(load("granny/actor", 91)), -232)
    im.save(root / "world.png")
    a = Image.new("RGB", (1536, 1570), navy)
    for j, width in enumerate((480, 720, 960)):
        im = sample(width, 114)
        s = width / 960
        y = (0, 375, 870)[j]
        text(a, 24, y + 10, f"F114    /    {width} × {im.height}    ·    狮格 {width // 2}", 24)
        a.paste(im, (25, y + 60))
        box = tuple(round(i * s) for i in (320, 263, 622, 407))
        crop = im.crop(box)
        n = [3, 2, 1][j]
        a.paste(crop.resize((crop.width * n, crop.height * n), 0), (1030, y + 71))
        text(a, 1030, y + 331, f"同一取窗 ×{n}", 19)
    text(
        a,
        25,
        1490,
        "三档整人原格，阿婆镜像置左；演员不共用放大底稿。右列保留整数倍率，屏占比在放映台对照。",
        22,
    )
    a.save(root / "scale.png")


def black():
    a = Image.new("RGB", (1440, 1224), "#ffe7b9")
    for j, (name, marks) in enumerate(
        [
            ("family", [24, 78, 114, 209, 239, 254]),
            ("granny/actor", [22, 38, 101]),
            ("pounce", [84, 140, 146]),
        ]
    ):
        for i, f in enumerate(marks):
            x = i % 3 * 480
            y = 306 * (i // 3 + (0 if j == 0 else j + 1))
            src = load(name, f)
            if name == "pounce":
                cel = Image.new("RGBA", (960, 540))
                cel.paste(src, (448 + int(table("pounce/exposure.csv")[f]["offset"]) * 2, 2))
                src = cel
            if not j:
                lion = load("cub", f).resize((320, 320), 0)
                src.alpha_composite(lion, (622, 145))
            a.paste("#182033", (x, y, x + 480, y + 270), src.getchannel("A").resize((480, 270), 0))
            text(a, x + 14, y + 270, f"{name.split('/')[0]}   F{f:03}", 18, navy)
    a.save(root / "silhouette.png")


def pack():
    # Offline trial: trim an entire six-cel batch to the same box; retain its registration.
    report = {}
    for name, n in [
        ("family", 312),
        ("cub", 312),
        ("granny/actor", 180),
        ("cubdoor", 180),
        ("pounce", 240),
        ("spin", 144),
    ]:
        ids = {}
        groups = []
        png = 0
        total = 0
        peak = 0
        frames = []
        for f in range(n):
            im = load(name, f)
            png += (work / name / f"{f:03}.png").stat().st_size
            frames.append(ids.setdefault(digest(im), f))
            if frames[-1] == f:
                groups.append(im)
            if len(groups) == 6 or f == n - 1 and groups:
                boxes = list(zip(*(b.getbbox() for b in groups)))
                box = tuple((min if i < 2 else max)(axis) for i, axis in enumerate(boxes))
                l, t, r, b = box
                w, h = r - l, b - t
                atlas = Image.new("RGBA", (2 * w, 3 * h))
                peak = max(peak, atlas.width * atlas.height * 4)
                assert max(atlas.size) <= 2048
                for i, a in enumerate(groups):
                    atlas.paste(a.crop(box), (i % 2 * w, i // 2 * h))
                dest = work / "atlas.webp"
                atlas.save(dest, lossless=True, exact=True, method=1)
                if name in ("family", "cub") and peak == atlas.width * atlas.height * 4:
                    (work / f"{name}-peak.webp").write_bytes(dest.read_bytes())
                total += dest.stat().st_size
                with Image.open(dest) as read:
                    assert digest(read.convert("RGBA")) == digest(atlas)
                groups.clear()
        report[name] = dict(canvas=list(im.size), frames=n, unique=len(ids), png=png, webp=total, peak=peak)
        print(name, report[name], flush=True)
    start = perf_counter()
    both = [Image.open(work / f"{name}-peak.webp").convert("RGBA") for name in ("family", "cub")]
    ms = (perf_counter() - start) * 1000
    size = sum(im.width * im.height * 4 for im in both)
    assert size == report["family"]["peak"] + report["cub"]["peak"]
    print("Co-resident RGBA", [im.size for im in both], size, round(ms, 2), "ms")
    (work / "actors.json").write_text(json.dumps(report, indent=1), "utf8")


if __name__ == "__main__":
    past()
    ensemble()
    black()
    pack()
