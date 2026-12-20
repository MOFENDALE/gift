"""Rebuild historical reference windows, silhouette checks and detail studies."""

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

BOOK = Path(__file__).resolve().parent
CLIPS = {
    "06": {"01": 0, "03": 132, "04": 55, "05": 169, "06": 166},
    "rest": {"02": 52},
    "roll": {"07": 0, "08": 126},
    "head": {
        "front": 33,
        "reverse": 49,
        "left": 62,
        "rearL": 76,
        "back": 93,
        "rearR": 108,
        "right": 123,
        "angle": 138,
    },
}


def animal(im):
    # Paper is connected to the frame. Do not cut holes through eyebrows.
    fg = (np.array(im)[:, :, 1] < 180).astype("uint8")
    _, labels, stats, _ = cv2.connectedComponentsWithStats(fg)
    n = 1 + np.argmax(stats[1:, 4])
    x, y, w, h = map(int, stats[n, :4])
    return labels == n, (x, y, w, h)


def archive(out):
    for clip, keys in CLIPS.items():
        cap = cv2.VideoCapture(str(BOOK.parent / "v49" / (clip + ".mp4")))
        for key, f in keys.items():
            cap.set(cv2.CAP_PROP_POS_FRAMES, f)
            ok, frame = cap.read()
            if not ok:
                raise OSError(clip)
            im = Image.fromarray(frame[:, :, ::-1])
            _, (x, y, w, h) = animal(im)
            # Use original pixel scale, padding instead of clipping a tail at the edge.
            size = int(max(w, h) * 1.12)
            paper = Image.new("RGB", (size, size), im.getpixel((0, 0)))
            paper.paste(im, ((size - w) // 2 - x, (size - h) // 2 - y))
            paper.save(out / (key + ".png"))
        cap.release()


def wallpaper(out):
    # Extend the blank paper only. Leave space above the horn for the lock screen.
    for n in range(1, 9):
        name = f"{n:02}.png"
        pic = Image.open(BOOK / "art" / name).convert("RGB")
        face = pic.resize((1440, 1440), Image.Resampling.LANCZOS)
        page = Image.new("RGB", (1440, 3120))
        for y, top, h in [(0, 0, 1000), (1439, 2440, 680)]:
            edge = face.crop((0, y, 1440, y + 1))
            assert edge.getchannel("G").getextrema()[0] > 195
            page.paste(edge.resize((64, 1)).resize((1440, h)), (0, top))
        page.paste(face, (0, 1000))
        page.save(out / name)


def sheet(out):
    mask = Image.new("RGB", (2400, 1200), "#fff7eb")
    for n in range(8):
        im = Image.open(BOOK / "art" / f"{n + 1:02}.png").convert("RGB")
        a = np.array(im)
        foreground = (a[:, :, 1] < 200).astype("uint8")
        # Close small ink breaks at the white wrist and brow before filling paper.
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))
        foreground = cv2.morphologyEx(foreground, cv2.MORPH_CLOSE, kernel)
        cv2.floodFill(foreground, None, (0, 0), 2)
        matte = Image.fromarray(np.where(foreground == 2, 0, 255).astype("uint8"))
        mask.paste(
            "#371f19",
            ((n % 4) * 600, (n // 4) * 600, (n % 4 + 1) * 600, (n // 4 + 1) * 600),
            matte.resize((600, 600), Image.Resampling.LANCZOS),
        )
    mask.save(out / "ink.png")
    for key, src, x, y in [
        ("eyes", "01", 0.53, 0.37),
        ("mouth", "01", 0.68, 0.57),
        ("limb", "03", 0.32, 0.77),
        ("pads", "08", 0.24, 0.43),
        ("coat", "07", 0.37, 0.46),
        ("tail", "04", 0.22, 0.45),
    ]:
        pic = Image.open(BOOK / "art" / (src + ".png"))
        side = 810
        left = max(0, min(pic.width - side, int(x * pic.width - side / 2)))
        top = max(0, min(pic.height - side, int(y * pic.height - side / 2)))
        pic.crop((left, top, left + side, top + side)).save(out / (key + ".png"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    jobs = {"old": archive, "detail": sheet, "wall": wallpaper}
    parser.add_argument("group", choices=jobs)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    jobs[args.group](args.out)
