"""IS-Net 抠图修复后的概念层 → 有限色块 → 独立点修层。"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageFilter

R = Path(__file__).parent
SIZES = {
    "sweet": (120, 133),
    "pearl": (101, 143),
    "ember": (156, 165),
    "mist": (142, 173),
}
INK = "20182c 402137 63323a 8c4a44 af6854 d58b6a ffbc80 f9daab ffedcf fff9ea 51415a 76617a a58a96 c8aab0 e5c7bb f6e1d5 892737 c74432 f06b2c f79340 efac44 ffd66b fdeb93 9c5524 bd7639 da974a 34344c 475476 717d9e 99a4bd c1c8d5 e0e5ea 10384a 11606a 258891 46b1b2 9ce1d5 b25d66 e68b80 ffada1 ffc9b1"
PALETTE = np.array([ImageColor.getrgb("#" + x) for x in INK.split()], dtype="f")


def base(key):
    art = Image.open(R / "source" / f"{key}.png")
    w, h = SIZES[key]
    im = art.resize((w, h), Image.Resampling.LANCZOS)
    a = im.getchannel("A").point(lambda t: 255 if t >= 135 else 0)
    inner = a.filter(ImageFilter.MinFilter(3))
    rgb = np.array(
        im.convert("RGB").filter(ImageFilter.UnsharpMask(1, 90, 4)), dtype="f"
    )
    y, x = np.mgrid[:h, :w]
    s = x / w if key in ("sweet", "pearl") else 1 - x / w
    # 暗面走靛，受灯的脸侧留杏白；绒毛不用纯白铺平。
    v = np.clip(0.30 - s * 0.38 + 0.18 * (y / h) ** 2, 0, 0.5)[:, :, None]
    rgb = rgb * (1 - v) + v * [79, 78, 128] + [3, -3, -7]
    rgb[np.asarray(inner) == 0] = rgb[np.asarray(inner) == 0] * 0.28 + [48, 28, 45]
    dist = ((rgb[:, :, None, :] - PALETTE) ** 2 * [0.85, 1, 0.72]).sum(3)
    out = Image.fromarray(PALETTE[dist.argmin(2)].astype("uint8"))
    out.putalpha(a)
    img = Image.new("RGBA", out.size)
    img.alpha_composite(out)
    fixes = R / "source" / f"{key}-ink.png"
    img.alpha_composite(Image.open(fixes))
    # Clamp a few diagonal cutout remnants at the ear/tail tips; no global blur.
    for pos in {
        "ember": [(152, 149), (151, 150), (74, 9)],
        "mist": [(140, 101), (128, 127), (127, 126)],
        "pearl": [(9, 103)],
    }.get(key, []):
        img.putpixel(pos, (0, 0, 0, 0))
    assert set(np.unique(np.asarray(img)[:, :, 3])) == {0, 255}
    return img


if __name__ == "__main__":
    for key in SIZES:
        base(key).save(R / "sprites" / f"{key}.png")
