"""独立核验 O 对位。轨迹只在此处用于反查，不驱动画师的笔。"""

import csv
import sys
from hashlib import sha256
from math import atan2, cos, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageFilter

root = Path(__file__).resolve().parent
pixel = root.parents[1]
sys.path[:0] = [str(root.parent), str(pixel)]
from reference.board import old

from fine import _anchors, refine

POSES = (("stand", 180, "站定"), ("tilt", 300, "歪头"), ("ball", 217, "探球"), ("up", 324, "仰看"), ("joy", 339, "合帘"))
# scene.drawEyes 的十四个斜面眉帘取并集，向外扩一个原画像素。
art = pixel.parents[1] / "醒狮拜年小程序/miniprogram/assets/eyes.png"
with Image.open(art) as atlas:
    alpha = np.array(atlas.getchannel("A"))[:132].reshape(2, 66, 7, 144).max((0, 2))
eye = np.array(Image.fromarray(alpha).filter(ImageFilter.MaxFilter(3)))


def guard(a, b, anchors, pose):
    assert a.mode == b.mode == "RGBA" and b.size == (384, 384)
    diff = ImageChops.difference(a, b)
    assert diff.getchannel("A").getbbox() is None
    y, x = np.nonzero(np.asarray(diff.convert("RGB")).any(2))
    assert len(x) > 1000 and np.min(np.asarray(a)[y, x, 3]) == 255
    mirror, cap = anchors[:2]
    if pose and "deg" in pose:
        # track 回投上游头支点 (49,71)，不依赖 refine 自动找出的额镜中心。
        angle = radians(float(pose["deg"]))
        px = 167.5 + 8 / 3 * float(pose["headX"])
        py = 250 + 1 / 6 + 8 / 3 * float(pose["headY"])
        mx = px - 19.3 * cos(angle) + 110.5 * sin(angle)
        my = py - 19.3 * sin(angle) - 110.5 * cos(angle)
        assert np.hypot(mx - mirror[0], my - mirror[1]) < 3
    else:
        mx, my = mirror
        angle = atan2(cap[0] - mx, my - cap[1]) - 0.15
    u = (x - mx) * cos(angle) + (y - my) * sin(angle)
    v = (y - my) * cos(angle) - (x - mx) * sin(angle)
    i = np.floor((u + 100.7) * 9 / 16).astype(int)
    j = np.floor((v + 46.83) * 9 / 16).astype(int)
    inside = (i >= 0) & (j >= 0) & (i < 144) & (j < 66)
    assert not eye[j[inside], i[inside]].any(), "碰帘"
    assert not (
        ((u + 49) ** 2 / 24**2 + (v - 27) ** 2 / 24**2 < 1) | ((u - 51) ** 2 / 32**2 + (v - 33) ** 2 / 28**2 < 1)
    ).any(), "碰眼"
    assert not (((u + 8) / 46) ** 2 + ((v - 101) / 26) ** 2 < 1).any(), "碰口"
    # 父格里至少一对新子像素不同：不将换色后整块双倍当作增加精度。
    rgb = np.asarray(b).view(np.uint32).reshape(384, 384)
    split = (rgb[::2, ::2] != rgb[1::2, ::2]) | (rgb[::2, ::2] != rgb[::2, 1::2]) | (rgb[::2, ::2] != rgb[1::2, 1::2])
    assert split.sum() > 500
    return len(x), int(split.sum())


def check(im, pose=None):
    original = im.tobytes()
    anchors = _anchors(im)
    assert all(anchors)
    base = im.resize((384, 384), 0)
    images = [refine(im, g) for g in "BC"]
    stats = [guard(base, b, anchors, pose) for b in images]
    assert stats[1][1] > stats[0][1] and im.tobytes() == original
    return images, stats


def stills():
    for name, f, _ in POSES:
        im = Image.open(pixel / f"v25/O/{name}.png")
        assert old(f).tobytes() == im.tobytes()
        images, stats = check(im)
        for g, b in zip("BC", images, strict=True):
            saved = Image.open(root / g / f"{name}.png")
            assert saved.tobytes() == b.tobytes() == refine(im, g).tobytes()
        print(name, stats, flush=True)


def run(folder):
    expected = {"garden": 1080, "bridge": 480, "gate": 210, "encounter": 360}
    with (folder / "track.csv").open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == expected[folder.name]
    seen = {}
    counts = []
    hashes = [sha256(), sha256()]
    previous = None
    for n, row in enumerate(rows):
        assert int(row["frame"]) == n
        with Image.open(folder / f"{n:03}.png") as im:
            # 旧图集 hold 的 track 仍在插值；回投取实际曝光首格而不是理论位置。
            key = sha256(im.tobytes()).digest()
            if key != previous or row.get("source") == "layer":
                pose = row
            previous = key
            try:
                images, stats = check(im, pose)
            except AssertionError:
                print(folder.name, n, flush=True)
                raise
            counts.append(stats)
            ids = []
            for h, b in zip(hashes, images, strict=True):
                h.update(b.tobytes())
                ids.append(sha256(b.tobytes()).digest())
            assert seen.setdefault(key, ids) == ids
    print(
        folder.name,
        len(rows),
        len(seen),
        len({ids[0] for ids in seen.values()}),
        len({ids[1] for ids in seen.values()}),
        "mins",
        np.min(counts, axis=0).tolist(),
        "maxs",
        np.max(counts, axis=0).tolist(),
        [h.hexdigest()[:16] for h in hashes],
        flush=True,
    )


if __name__ == "__main__":
    stills()
    for arg in sys.argv[1:]:
        run(Path(arg))
