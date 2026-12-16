"""只借 V2.4 的空景。绝不导入其演员，也不给 O 画光或重采样。"""

import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
sys.path.insert(1, str(root.parent))
from v24.river import river, tint


@lru_cache(None)
def original(key):
    return Image.open(root.parent / "v25/O" / f"{key}.png").convert("RGBA")


def floor(f=0):
    a = river(f)
    # 留出脚前整级铺石，把人放在水栏前而非栏上。
    a.paste(a.crop((0, 151, 960, 403)).resize((960, 195), 0), (0, 151))
    a.paste(a.crop((0, 403, 960, 540)).resize((960, 194), 0), (0, 346))
    tint(a, 389, 413, 385, 68, (31, 11, 3))
    return a


def shadow(a, x, y, w):
    q = ImageDraw.Draw(a, "RGBA")
    q.ellipse((x - w, y - 7, x + w, y + 4), (12, 10, 35, 104))
    q.ellipse((x - w // 2, y - 3, x + w // 2, y + 2), (9, 6, 27, 126))


def person(a, p, x, y=392):
    shadow(a, x, y, 51)
    a.paste(p, (x - 120, y - 240), p)


def lion(a, key, x, y=392, right=False):
    p = original(key)
    if right:
        p = p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    shadow(a, x, y - 1, 76)
    a.paste(p, (x - 96, y - 190), p)


def first():
    a = floor()
    person(a, Image.open(root / "lin/bend.png"), 392)
    lion(a, "up", 558)
    a.save(root / "visit.png")


if __name__ == "__main__":
    first()
