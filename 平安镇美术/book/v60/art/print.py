"""单狮或全套交付，逐张生成，复查时不写回正式目录。"""

import argparse
import re
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from art.brush import motif, palette
from art.portraits import BOOK, paint

IDS = ("red", "black", "gold", "white", "jade", "pink")
VIEWS = (("front", "正面"), ("01", "右斜前"), ("03", "右侧"), ("back", "正背"))
SHEET = (3648, 3936)
RED = BOOK / "v51/art/01.png"


def label(draw, x, y, text, size, fill, anchor="lm"):
    font = ImageFont.truetype("simkai.ttf", size)
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor)


def sheet(lion):
    # Use the same 1728-square window in every panel. Never fit a tight crop
    # around the individual silhouette, including the tail or the ear tips.
    family = (ROOT.parent / "family.js").read_text("utf-8")
    title, name = re.search(
        rf"\b{lion}\s*:[^\n]*?title:\s*\x27([^\x27]+)\x27,\s*name:\s*\x27([^\x27]+)",
        family,
    ).groups()
    page = Image.new("RGB", SHEET, "#F7EDD8")
    d = ImageDraw.Draw(page)
    ink = "#" + palette(lion)["ink"]
    d.rounded_rectangle((80, 75, 222, 217), 12, fill="#AC3426")
    label(d, 151, 114, "丁未", 57, "#FFF2D9", "mm")
    label(d, 151, 178, "新春", 57, "#FFF2D9", "mm")
    label(d, 273, 148, name, 159, ink)
    label(d, 667, 151, title.replace("·", " · "), 88, ink)
    label(d, 3560, 149, "平安镇　／　六狮迎春", 83, ink, "rm")
    d.line((80, 266, 3568, 266), fill="#BD8651", width=3)
    for n, (view, caption) in enumerate(VIEWS):
        art = paint(lion, view)
        assert art.mode == "RGB" and art.size == (2048, 2048)
        x, y = 72 + (n % 2) * 1776, 324 + (n // 2) * 1788
        page.paste(art.resize((1728, 1728), Image.Resampling.LANCZOS), (x, y))
        del art
        d.rectangle((x, y, x + 1727, y + 1727), outline="#DBBB8E", width=2)
        d.line((x + 58, y + 70, x + 58, y + 146), fill="#B34022", width=8)
        label(d, x + 89, y + 110, caption, 75, ink)
    return page


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_stamps(lion):
    if lion == "red":
        assert digest(RED).startswith("cfed983dd034")
        return
    kinds = ["crown", "ear", "bib", "tip"]
    if lion != "pink":
        kinds += ["brow", "mirror"]
    if lion == "black":
        kinds += ["moustache"]
    for kind in kinds:
        art = motif(lion, kind)
        assert art.shape == (256, 256, 4) and art.dtype == np.uint8
        alpha = art[:, :, 3]
        assert np.count_nonzero(alpha > 200) > 240, (lion, kind)
        assert not (alpha[[0, -1], :].any() or alpha[:, [0, -1]].any()), (lion, kind)


def build(lion, dest, mode, verify):
    if mode != "thumb":
        check_stamps(lion)
    targets = []
    source = RED if lion == "red" else ROOT / (lion + ".png")
    if mode in (None, "print") and lion != "red":
        path = dest / (lion + ".png")
        art = paint(lion)
        assert art.size == (2048, 2048) and art.mode == "RGB"
        art.save(path)
        del art
        targets.append((path, (2048, 2048)))
        source = path
    if mode in (None, "thumb"):
        path = dest / "thumb" / (lion + ".webp")
        path.parent.mkdir(exist_ok=True)
        with Image.open(source) as original:
            assert original.mode == "RGB" and original.size == (2048, 2048)
            preview = original.resize((320, 320), Image.Resampling.LANCZOS)
        preview.save(path, quality=90)
        targets.append((path, preview.size))
    if mode in (None, "turn"):
        path = dest / (lion + "-turn.jpg")
        board = sheet(lion)
        board.save(path, quality=95, subsampling=0)
        del board
        targets.append((path, SHEET))
    for path, size in targets:
        with Image.open(path) as im:
            assert im.mode == "RGB" and im.size == size
            im.load()
        h = digest(path)
        if verify:
            assert digest(ROOT / path.relative_to(dest)) == h, path.name
        print(path.name, h[:12], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lion", nargs="?", choices=IDS)
    parser.add_argument("--only", choices=("turn", "print", "thumb"))
    out = parser.add_mutually_exclusive_group()
    out.add_argument("--out", type=Path, default=ROOT)
    out.add_argument("--check", action="store_true")
    args = parser.parse_args()
    cv.setNumThreads(1)
    for lion in [args.lion] if args.lion else IDS:
        if args.check:
            with TemporaryDirectory() as temp:
                build(lion, Path(temp), args.only, True)
        else:
            args.out.mkdir(parents=True, exist_ok=True)
            build(lion, args.out, args.only, False)


if __name__ == "__main__":
    main()
