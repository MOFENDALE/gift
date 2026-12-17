"""两岸同一底稿；空镇不包含旧人物、舞队、艄公。输出在临时工作目录。"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
HD = ROOT.parents[1] / "hd"
sys.path.insert(0, str(HD))
import lanterns as h


def lightmap(im, near=False):
    # 朝阳与天光分开铺；背阴瓦面保留蓝灰，熄去远窗橘光。
    for top in range(0, 2160, 180):
        a = np.array(im.crop((0, top, 3840, top + 180)), dtype="f")
        y = np.arange(top, top + 180, dtype="f")[:, None, None]
        sun = np.clip((a[:, :, 0:1] - a[:, :, 2:3] - 6) / 90, 0, 1)
        q = (a * 0.94 + [22, 26, 21]) if near else a * 0.83 + [53, 65, 57]

        q += np.clip((y - 1510) / 120, 0, 1) * ([48, 46, 36] if not near else [9, 7, 0])
        q -= sun * ([28, 19, 2] if near else [67, 24, -8])
        im.paste(Image.fromarray(np.clip(q, 0, 255).astype("uint8")), (0, top))


def street(u, day):
    plate = h.highland("C", day)
    if day:
        sky = np.asarray(plate.crop((0, 0, 3840, 900)), dtype="f")
        v = np.arange(900)[:, None, None] / 900
        sky = sky * (0.6 + 0.4 * v) + np.clip((1 - v) * 1.6, 0, 1) * (
            [40, 116, 112] + v * [130, 30, -46]
        )
        plate.paste(Image.fromarray(np.clip(sky, 0, 255).astype("uint8")), (0, 0))
    im = h.make_scene("C", empty=True, backdrop=plate)
    h.granite(im, 1566, 1566, 505)
    h.promenade(im)
    if day:
        lightmap(im)
    for side, x in [("left", 0), ("right", 1920)]:
        shop = Image.open(u / (side + ".png"))
        if day:
            rgb = shop.convert("RGB")
            lightmap(rgb, True)
            im.paste(rgb, (x, 0), shop)
        else:
            im.paste(shop, (x, 0), shop)
    h.rng.seed(234)
    h.garland(
        im,
        [(393, -189), (1600, 146), (2073, -33), (2736, -140)],
        [(14, 74), (21, 63), (28, 52), (35, 42), (42, 35), (49, 28)],
    )
    h.plum(im, 3820, -47, 0.60, -1)
    if not day:
        im = h.finish(im)
    im = im.resize((1920, 1080), Image.Resampling.LANCZOS)
    name = "day" if day else "night"
    im.save(u / (name + ".png"))
    im.resize((960, 540)).save(u / (name + ".jpg"), quality=96)


if __name__ == "__main__":
    for day in (False, True):
        street(Path(sys.argv[1]), day)
