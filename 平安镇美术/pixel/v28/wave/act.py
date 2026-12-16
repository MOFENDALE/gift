"""从仓库根运行 act.py 工作区；--check 只读回已有序列。"""

import csv
import hashlib
import sys
from math import dist
from pathlib import Path

from acting import HERE, PIX, pose, pt
from gesture import cell, keys
from PIL import Image, ImageDraw
from silk import body, legs, sleeve


def frame(f):
    r = pose(f)
    r["near_hand"], r["far_hand"] = keys(f)
    a = Image.new("RGBA", (480, 270))
    legs(a, r)
    coat = body(r)
    left = r["rootX"] - 120
    # 裤管起笔处到金边上方须被裙片遮实，避免追步时侧边露出平切裤块。
    shin = a.crop((0, 219, 480, 226)).getchannel("A")
    shin.paste(0, (left, 0, left + 240, 7), coat.crop((0, 204, 240, 211)).getchannel("A"))
    assert shin.getbbox() is None, (f, "exposed shin", shin.getbbox())
    sleeve(a, r, False)
    a.alpha_composite(coat, (left, 15))
    sleeve(a, r, True)
    alpha = a.getchannel("A")
    ImageDraw.floodfill(alpha, (r["rootX"], 125), 127)
    debris = alpha.point([0] * 255 + [255])
    r["spur"] = debris.histogram()[255]
    if r["spur"]:
        a.paste((0, 0, 0, 0), mask=debris)
    m = cell(r["far_hand"]).getchannel("A")
    i, j = max(
        ((x - 40, y - 40) for x in range(80) for y in range(80) if m.getpixel((x, y))),
        key=lambda q: q[0] ** 2 + q[1] ** 2,
    )
    r["tipX"], r["tipY"] = i + r["far_wristX"], j + r["far_wristY"]
    return a, r


# 实取各张左掌的虎口空隙 (相对腕心)，其右侧两粒应为拇尖。
WEB = {
    "splay": (8, -12),
    "fork": (8, -13),
    "palm": (9, -13),
    "toward": (6, -12),
    "soft": (7, -11),
    "beckon": (8, -10),
    "gather": (7, -9),
    "fan": (9, -12),
}


def check(a, r, prev):
    f = r["frame"]
    assert r["spur"] < 20, (f, r["spur"])
    assert a.mode == "RGBA" and a.size == (480, 270) and a.getbbox()[3] == 255
    mask = a.getchannel("A")
    assert len(mask.getcolors()) == 2
    ImageDraw.floodfill(mask, (r["rootX"], 125), 0)
    assert mask.getbbox() is None
    common = False
    for s in ["near_", "far_"]:
        if r[s + "plant"]:
            assert a.getpixel(pt(r, s + "foot"))[3] == 255
            if prev and prev[s + "plant"]:
                assert pt(r, s + "foot") == pt(prev, s + "foot")
                common = True
        for joint in ["shoulder", "elbow", "wrist", "hip", "knee", "ankle"]:
            name = s + joint
            delta = round(dist(pt(r, name), pt(prev, name)), 2) if prev else 0
            r[name + "Step"] = delta
            assert delta < 10, (f, name, delta)
    assert not prev or common
    if 81 <= f <= 115:
        x, y = pt(r, "far_wrist")
        key = r["far_hand"]
        if key in WEB:
            dx, dy = WEB[key]
            # 掌身、指缝和拇尖按从左到右排列；往返均查合袖后的原色层。
            assert [a.getpixel((x + dx + i, y + dy))[3] for i in (-2, 0, 1, 2)] == [255, 0, 255, 255], (
                f,
                key,
            )
        else:
            assert key in ("side", "thumb")
            assert a.getpixel((x + 8, y - 9))[3] == (255 if key == "thumb" else 0), (f, key)
    if 58 <= f <= 136:
        assert a.getpixel(pt(r, "tip"))[3], (f, r["far_hand"])
        assert abs(r["tipY"] - prev["tipY"]) <= 11, (f, r["tipY"], prev["tipY"])


def bake(work, read=False):
    dest = (work / "wave").resolve()
    assert not dest.is_relative_to(PIX.parents[1])
    dest.mkdir(parents=True, exist_ok=True)
    frames = []
    hashes = {}
    stream = hashlib.sha256()
    for f in range(150):
        a, r = frame(f)
        check(a, r, frames[-1] if frames else None)
        file = dest / f"{f:03}.png"
        if not read:
            a.save(file)
        with Image.open(file) as b:
            raw = b.tobytes()
            assert b.size == a.size and b.mode == "RGBA" and raw == a.tobytes(), f
        stream.update(raw)
        digest = hashlib.sha256(raw).hexdigest()
        r["cell"] = hashes.setdefault(digest, len(hashes))
        r["sha256"] = digest
        r["hold"] = 1
        frames.append(r)
    for i in range(149, 0, -1):
        if frames[i]["cell"] == frames[i - 1]["cell"]:
            frames[i - 1]["hold"] += frames[i]["hold"]
            frames[i]["hold"] = 0
    file = HERE / "exposure.csv"
    if not read:
        with file.open("w", newline="", encoding="utf8") as fp:
            w = csv.DictWriter(fp, fieldnames=frames[0], lineterminator="\n")
            w.writeheader()
            w.writerows(frames)
    with file.open(encoding="utf8") as fp:
        assert list(csv.DictReader(fp)) == [{k: str(v) for k, v in r.items()} for r in frames]
    print(len(hashes), stream.hexdigest(), max(r["spur"] for r in frames))


if __name__ == "__main__":
    bake(Path(sys.argv[1]), "--check" in sys.argv)
