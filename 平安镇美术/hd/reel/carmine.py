"""朱墨试色。Use each pose's material plate to ink the character, never the background."""

from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageFilter

from proof import board, fit, save, text, HERE, GOLD


def ramp(stops):
    colors = np.array([list(bytes.fromhex(k)) for k in stops.split()])
    levels = np.linspace(0, 255, len(colors))
    return np.stack([np.interp(np.arange(256), levels, q) for q in colors.T], axis=1)


# Ink, vermilion, brass, kingfisher and warm ivory. No adaptive palette jumps on turns.
DYES = np.array(
    [
        ramp("1e122b 2f1738 59203d 893d43 b56246 db9662 ffce7c fff2cb fffdf6"),
        ramp("310e30 661434 ac1d39 da3030 f65329 ff8953 ffc073 ffd78c fff9bd"),
        ramp("32102b 4b1a39 7e2735 c95027 ec792f fda53d ffc866 ffe890 fffedf"),
        ramp("190f29 282044 192f51 10516b 087686 31a79d 6ccac0 a6efe3 fffffa"),
        ramp("250f30 522045 844058 a5585c c98168 e8aa81 f9d5ac ffebcf fffcf2"),
    ],
    dtype="f",
)
WASH = [round(v * k + offset) for k, offset in [(0.76, 6), (0.81, 6), (0.91, 12)] for v in range(256)]


def shade(image, matte):
    assert image.size == matte.size and image.mode == "RGB" and matte.mode == "RGBA"
    result = image.point(WASH)
    # Leave room for the line, clamped where the ball passes the bottom of frame.
    l, t, r, b = matte.getchannel("A").getbbox()
    box = (max(0, l - 6), max(0, t - 6), min(r + 6, image.width), min(b + 6, image.height))
    mask, source = matte.crop(box), image.crop(box)
    rgb, material = np.asarray(source, dtype="f"), np.asarray(mask, dtype="f")
    r, g, b = rgb.transpose(2, 0, 1)
    u, h, k = material[:, :, :3].transpose(2, 0, 1)
    value = np.asarray(source.convert("L"))
    light = value.astype("f")
    dye = np.zeros(value.shape, "u1")
    dye[(r > g * 1.32) & (r > b * 1.15)] = 1
    dye[(g > 1.25 * b) & (g > r * 0.45) & (r > g)] = 2
    dye[(g > r * 1.16) & (g > b * 0.75)] = 3
    dye[(h > 190) & (u > 205) & (k > 155)] = 4
    dark = (u < 80) & (h < 60) & (k < 90)
    dye[dark] = 0
    steps = np.minimum(255, ((light + 11) // 22) * 22).astype("u1")
    color = rgb * 0.28 + (DYES[dye, value] * 0.40 + DYES[dye, steps] * 0.60) * 0.72

    alpha = mask.getchannel("A")
    outside = np.asarray(alpha.filter(ImageFilter.MaxFilter(5)), dtype="f") / 255
    # A second broad stroke would fill in the tiny gaps between individual lashes.
    lash = Image.fromarray((dark & (material[..., 3] > 120)).astype("u1") * 255)
    near_ink = (
        np.asarray(lash.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.BoxBlur(1)), dtype="f") / 255
    )
    inside = np.asarray(alpha.filter(ImageFilter.MinFilter(5)), dtype="f") / 255
    # The wider silhouette is independent of scene contrast. Folds are inked on the shaded side only.
    seams = np.zeros_like(light)
    folds = np.zeros_like(light)
    # Compare both ways within the image; a ball at a screen edge has no opposite-edge neighbour.
    for a, b in [(np.s_[2:, :], np.s_[:-2, :]), (np.s_[:, 2:], np.s_[:, :-2])]:
        gap = np.max(abs(material[a] - material[b]), axis=2)
        for p, q in [(a, b), (b, a)]:
            seams[p] = np.maximum(seams[p], gap)
            folds[p] = np.maximum(folds[p], light[q] - light[p])
    edge = np.clip((seams - 20) / 115, 0, 1) * np.clip(0.72 - (light - 128) / 210, 0.32, 0.88)
    edge = np.maximum(edge, np.clip((folds - 22) / 102, 0, 0.55))
    line = edge * inside * (1 - 0.32 * near_ink)
    rim = (outside - inside) * (0.87 - 0.81 * near_ink)
    edge = np.maximum(line, rim)[..., None]
    shine = ((u > 242) & (h > 242) & (k > 242))[..., None]
    edge[shine] = 0
    a = material[..., 3:] / 255
    plate = color * a + np.asarray(result.crop(box), dtype="f") * (1 - a)
    inked = plate * (1 - edge) + np.array([42, 17, 47], dtype="f") * edge
    result.paste(Image.fromarray(inked.clip(0, 255).astype("u1")), box)
    return result


def develop(source, plates, out):
    assert out.resolve() not in (source.resolve(), plates.resolve())
    out.mkdir(parents=True, exist_ok=True)
    masks = sorted(plates.glob("[0-9][0-9][0-9].png"))
    assert [int(m.stem) for m in masks] in ([185, 238, *range(261, 306)], [185, 238, 261, 285, 301, 305]), (
        plates
    )
    for mask in masks:
        with Image.open(source / mask.name) as im, Image.open(mask) as matte:
            frame = shade(im, matte)
            assert frame.size in [(1920, 1080), (1080, 1920)]
            frame.save(out / mask.name, compress_level=1)


def compare(original, ink, portrait):
    sheet = board(
        2580,
        2120,
        "西堍   /   朱墨试色",
        "同一帧   ·   三维原片     /     朱墨勾线     /     竖镜另拍    ·    未加飘雪",
    )
    for i, (f, label) in enumerate([(238, "扑空"), (285, "循声"), (305, "收口")]):
        y = 100 + i * 670
        for x, folder, w in [(32, original, 1060), (1108, ink, 1060), (2184, portrait, 336)]:
            with Image.open(folder / f"{f}.png") as im:
                fit(sheet, im, x, y, w, 596)
        text(sheet, 32, y + 630, f"骨架 {f}     /     全片 F{f + 96}     ·     {label}", 25, GOLD)
    save(sheet, HERE / "carmine.jpg")
    with Image.open(ink / "305.png") as im:
        save(im, HERE / "look.jpg")


if __name__ == "__main__":
    develop(*map(Path, sys.argv[1:]))
