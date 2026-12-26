"""Compare the stationary print, actual films and the delivery on three local backgrounds."""

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageStat
from projection import ROOT, decode

PAPER = "#fff3dd"


def samples(path, indices):
    wanted = set(indices)
    out = {}
    for i, img in enumerate(decode(path)):
        if i in wanted:
            out[i] = img
            if not wanted.difference(out):
                break
    assert wanted == out.keys(), (path, wanted - out.keys())
    return out


def card(pic, bg, side=360):
    # Ignore the gentle floor shadow and show the head near the same size.
    if pic.mode == "RGBA":
        a = pic.getchannel("A").point(lambda x: 255 if x > 115 else 0)
        pic = pic.crop(a.getbbox())
    img = Image.new("RGB", (side, side), bg)
    pic.thumbnail((side - 12, side - 12), Image.Resampling.LANCZOS)
    img.paste(
        pic,
        ((side - pic.width) // 2, (side - pic.height) // 2),
        pic if pic.mode == "RGBA" else None,
    )
    return img


def poster(path, first):
    # Compare visible colour on both ends of the luminance range. This catches
    # a first frame from another lion as well as an opaque paper background.
    with Image.open(path) as image:
        assert image.size == first.size and image.mode == first.mode == "RGBA"
        for shade in ("black", "white"):
            bg = Image.new("RGBA", first.size, shade)
            a = Image.alpha_composite(bg, first).convert("RGB")
            b = Image.alpha_composite(bg, image).convert("RGB")
            error = max(ImageStat.Stat(ImageChops.difference(a, b)).mean)
            assert error < 6, (path, shade, error)


def panel(path, base, lion, act):
    grid = Image.new("RGB", (1440, 4 * 380), "#18172a")
    pen = ImageDraw.Draw(grid)

    def row(column, title, image, bg=PAPER):
        x, y = column % 4 * 360, column // 4 * 380
        grid.paste(card(image, bg), (x, y))
        pen.text((x + 11, y + 361), title, fill="#f8d680")

    with Image.open(ROOT / "art" / (lion + ".png")) as source:
        source.thumbnail((400, 400))
        row(0, lion + " / art", source.copy())
    initial = samples(base / "idle.webm", [0])[0]
    poster(base / "idle.webp", initial)
    poster(base / "greet.webp", act[0])
    row(1, "idle 000", initial)
    row(2, "greet 000", act[0].crop((0, 62, 960, 540)))
    row(3, "greet 599", act[599])
    for i, (key, f) in enumerate(
        [
            ("tap", 35),
            ("wash", 59),
            ("chase", 93),
            ("bellyup", 41),
            ("turn", 22),
            ("away", 60),
            ("probe", 19),
            ("gift", 94),
        ]
    ):
        row(
            i + 4,
            f"{key} {f:03}",
            samples(base / (key + ".webm"), [f])[f],
            ["#fffdfb", "#1f2645", "#ffefcb", "#ede2dc"][i % 4],
        )
    for i, f in enumerate([243, 322, 346, 522]):
        row(i + 12, f"greet {f:03}", act[f], "#11222b" if i % 2 else "#fff8ec")
    grid.save(path / "identity.jpg", quality=95, subsampling=0)


def door(path, act):
    """Reproduce the 390x844 CSS stage coordinates, without any interactive UI."""
    w, h = 390, 844
    top, strip = 180, 460
    sw = round(min(w * 1.17, h * 0.66))
    sh = round(sw * 9 / 16)
    x, y = round((w - sw) / 2), round(h * 0.68 - sh * 0.89)
    board = Image.new("RGB", (4 * w, strip * 3))
    for i, name in enumerate("ABC"):
        with Image.open(ROOT.parent / "v57" / name / "scene.webp") as scene:
            bg = scene.resize((w, h), Image.Resampling.LANCZOS).crop(
                (0, top, w, top + strip)
            )
        for j, f in enumerate([243, 322, 346, 599]):
            tile = bg.copy()
            if f <= 338:
                cx = round(x + sw * 0.789)
                ImageDraw.Draw(tile).line(
                    (cx, round(h * 0.16) - top, cx, y - top + 1), "#e7aa50", 1
                )
            body = act[f].resize((sw, sh), Image.Resampling.LANCZOS)
            tile.paste(body, (x, y - top), body)
            board.paste(tile, (j * w, i * strip))
    board.save(path / "door.jpg", quality=96, subsampling=0)


def main(dest, lion, root):
    path = dest / lion
    path.mkdir(exist_ok=True)
    base = root / lion
    act = samples(base / "greet.webm", [0, 243, 322, 346, 522, 599])
    panel(path, base, lion, act)
    door(path, act)
    print(lion, "16 identity and 12 courtyard views")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("lion")
    parser.add_argument("--root", type=Path, default=ROOT / "films")
    args = parser.parse_args()
    main(args.out, args.lion, args.root)
