"""解码两镜，量门槛、阶雪和未受光的外墙；从出片帧重建联系表。"""

from hashlib import sha256
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = Path(os.environ.get("PINGAN_FRAMES") or Path(os.environ["TEMP"]) / "pingan21/v22")
KEYS = {0: "门闩响", 5: "门缝透光", 8: "暖光铺阶", 11: "照到薄雪", 15: "望见团圆桌", 29: "切外婆前"}


def check(folder, size, sill, snow, wall):
    files = sorted((OUT / folder).glob("*.png"))
    assert [p.name for p in files] == [f"{f:03}.png" for f in range(30)], folder
    x, y = sill
    keys, digests, widths, snow_r, wall_rgb = {}, [], [], [], []
    for f, path in enumerate(files):
        with Image.open(path) as im:
            assert im.size == size and im.mode == "RGB" and im.format == "PNG", path
            im.load()
            digests.append(sha256(im.tobytes()).digest())
            # A thin band across the projected threshold. R is encoded intensity, not lux.
            band = np.asarray(im.crop((x - 285, y - 12, x + 355, y + 12)))[:, :, 0].mean(axis=0)
            if not f:
                baseline = band
            widths.append(int(np.count_nonzero(band - baseline > 35)))
            snow_r.append(np.asarray(im.crop(snow))[:, :, 0].mean())
            wall_rgb.append(np.asarray(im.crop(wall)).mean(axis=(0, 1)))
            if f in KEYS:
                keys[f] = im.resize((672, 378) if size[0] > size[1] else (324, 576), Image.Resampling.LANCZOS)
    assert len(set(digests)) == 24 and len(set(digests[:4])) == len(set(digests[26:])) == 1
    assert not any(widths[:5]) and 0 < widths[5] < widths[8] < widths[11] < widths[25]
    assert abs(snow_r[5] - snow_r[0]) < 8 and snow_r[11] - snow_r[0] > 40
    assert all(b > r + 15 for r, g, b in wall_rgb), wall_rgb[-1]
    print(folder, "sill width px", widths, "snow R", np.round(snow_r).astype(int).tolist())
    print("wall RGB first/last", np.round([wall_rgb[0], wall_rgb[-1]], 1))
    return keys


def sheet(wide, tall):
    out = Image.new("RGB", (2160, 1814), "#101b2a")
    draw = ImageDraw.Draw(out)
    gold, chalk, blue = "#fac57e", "#fff0d5", "#acc6db"

    def label(x, y, text, size=24, color=chalk):
        font = ImageFont.truetype("msyhbd.ttc" if size > 28 else "msyh.ttc", size)
        draw.text((x, y), text, font=font, fill=color, anchor="lt")

    label(48, 42, "平安镇   /   西院留灯", 50)
    label(638, 59, "门闩响后，第一道光从门槛落到阶雪。", 27, gold)
    label(1606, 59, "V2.2     F402 – 431     /     30 fps", 26, blue)
    for i, (f, cue) in enumerate(KEYS.items()):
        x, y = 48 + (i % 3) * 696, 132 + (i // 3) * 454
        out.paste(wide[f], (x, y))
        label(x, y + 393, f"{f:03}    {cue}", 25, gold)
        label(x + 430, y + 393, f"F{402 + f}    {(402 + f) / 30:.3f} s", 23, blue)
        x = 48 + i * 348
        out.paste(tall[f], (x, 1074))
        label(x, 1670, f"{f:03}    /    F{402 + f}", 23, blue)
    draw.line((48, 1730, 2112, 1730), fill="#405065", width=2)
    label(48, 1754, "横镜  1920 × 1080     /     竖镜  1080 × 1920      ·      独立机位，等比缩览", 23, blue)
    label(1560, 1754, "门扇遮光测试    /    非合成定稿", 23, gold)
    out.save(ROOT / "contact.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    wide = check("gate", (1920, 1080), (982, 779), (924, 956, 962, 982), (542, 646, 645, 723))
    tall = check("gate-v", (1080, 1920), (579, 1200), (478, 1480, 512, 1500), (160, 973, 202, 1040))
    sheet(wide, tall)
