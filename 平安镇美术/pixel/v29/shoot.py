"""回灯渡，30 fps。场地一格，出片两粒。人物与狮始终用自己的原稿。"""

import sys
from functools import lru_cache
from math import cos, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "v28"))
import stage as prev
from stage import ball, load, night, spot, table, tint

sys.path.pop(0)


def row(name, f):
    return table(root / name / ("track.csv" if name == "lion" else "exposure.csv"))[f]


def burst(a, f):
    # 飞花从山脊上方升起，远于檐角；不盖住表演。
    age = f - 456
    if age < 0:
        return
    x, y = 382, 53
    if age < 17:
        py = y + round(42 * (1 - age / 17) ** 1.6)
        ImageDraw.Draw(a).line((x, py, x, py + 3), "#f4b179")
        return
    t = (age - 17) / 41
    tint(a, x, y, 85, 75, tuple(round(v * (1 - t) ** 2) for v in (49, 17, 4)))
    d = ImageDraw.Draw(a, "RGBA")
    for i in range(41):
        angle = i * tau / 41
        r = (34 if i % 3 == 0 else 56 + 6 * sin(4 * i)) * (1 - (1 - t) ** 3)
        u = x + round(r * cos(angle))
        v = y + round(r * 0.78 * sin(angle) + 19 * t * t)
        if v > 99:
            continue
        alpha = round(220 * (1 - t**2))
        d.line(
            (
                u,
                v,
                u - round(cos(angle) * (1 - t) * 6),
                v - round((sin(angle) - t) * (1 - t) * 5),
            ),
            (250, 138, 83, alpha // 2),
        )
        d.rectangle((u, v, u + 1, v + 1), (255, 224 if i % 2 else 176, 134, alpha))
    for j in range(6):
        u = x + round(10 * sin(j + f * 0.12))
        v = 277 + j * 5
        d.line((u, v, u + 7, v), (248, 147, 87, round(65 * (1 - t))))


@lru_cache(1)
def stone():
    # 近岸两截望柱，石栏向下方出画。中间保持通透。
    p = Image.new("RGBA", (960, 540))
    d = ImageDraw.Draw(p)
    for x, s in [(91, -1), (882, 1)]:

        def face(points, c, x=x, s=s):
            d.polygon([(x + i * s, 461 + j) for i, j in points], c)

        face([(18, 4), (120, 29), (120, 70), (18, 35)], "#252035")
        face([(18, 5), (120, 29), (120, 37), (18, 13)], "#514356")
        face([(18, 4), (120, 29), (120, 32), (18, 8)], "#938092")
        face([(-19, -4), (22, -4), (22, 90), (-19, 90)], "#242139")
        face([(-16, 7), (5, 7), (5, 77), (-16, 77)], "#39334b")
        face([(7, 7), (19, 7), (19, 77), (7, 77)], "#30273e")
        for y, w, c in [
            (-5, 26, "#252037"),
            (-10, 29, "#665365"),
            (-15, 27, "#a98d8e"),
            (-18, 22, "#657188"),
            (-21, 18, "#8991a3"),
        ]:
            face([(-w, y), (w, y), (w, y + 5), (-w, y + 5)], c)
        face(
            [
                (-8, -22),
                (17, -22),
                (22, -20),
                (25, -17),
                (15, -17),
                (14, -15),
                (4, -15),
                (4, -17),
                (-8, -17),
            ],
            "#c8bfba",
        )
        face([(-10, 13), (-2, 13), (-2, 56), (-10, 56)], "#29273e")
    return p


def scenery(f):
    a = night(f)
    tint(a, 495, 235, 255, 130, (-19, -16, -16))
    tint(a, 495, 405, 280, 58, (35, 12, 1))
    p = stone()
    a.paste(p, (0, 0), p)
    burst(a, f)
    return a


# 先固定 192→250 母格边界，再把各母格的两粒细稿分到本格的 2 或 4 个输出点。
# 不对 384 直接取整，否则同一眼线、绒缘在切档时也会跳动。
PARENT = np.repeat(((np.arange(250) + 0.5) * 192 / 250).astype(int), 2)
FINE = np.concatenate(
    [np.repeat([2 * i, 2 * i + 1], n // 2) for i, n in enumerate(np.bincount(PARENT))]
)


def lion(work, f, grade):
    p = load(work / ("fine" if grade == "B" else "lion"), f)
    t = FINE if grade == "B" else PARENT
    assert p.size == (int(t.max()) + 1,) * 2
    return Image.fromarray(np.asarray(p)[t[:, None], t])


def people(work, f, body=False):
    g = load(work / "grip", f) if f < 308 else Image.new("RGBA", (960, 540))
    actors = ["mom", "kid"]
    for name in sorted(actors, key=lambda k: int(row(k, f)["y"])):
        g.alpha_composite(load(work / ("base" + name.title() if body else name), f))
    return g


def fringe(im, hand, l, r):
    # 手在颊前。只挑回原来就在手下的两绺亮毛压住指腹，不涂皮肤，也不另造毛边。
    cx, cy = int(r["cheekX"]), int(r["cheekY"])
    box = (cx - 12, cy - 12, cx + 15, cy + 13)
    skin = np.asarray(hand.crop(box))[:, :, 3] > 0
    x, y = cx - int(r["x"]) + 125, cy - int(r["y"]) + 247
    detail = l.crop(((x - 12) * 2, (y - 12) * 2, (x + 15) * 2, (y + 13) * 2))
    pix = np.asarray(detail)[::2, ::2]
    overlap = skin & (pix[:, :, 3] > 0)
    i, j = np.ogrid[-12:13, -12:15]
    if overlap.any():
        # 让毛尖随指腹所在行，不随手掌包围框位移。
        i = i - (round(float(np.nonzero(overlap)[0].mean())) - 12)
        j = j - np.nonzero(overlap)[1].max() + 12
    tuft = (
        overlap
        & (pix[:, :, 1] > 142)
        & (pix[:, :, 0] > 171)
        & (((i == 2) & (j >= -4)) | ((i == 1) & (j >= -2)) | ((i == -2) & (j >= -2)))
    )
    im.paste(
        detail,
        ((cx - 12) * 2, (cy - 12) * 2),
        Image.fromarray((tuft * 255).astype("uint8")).resize(detail.size, 0),
    )
    return int(overlap.sum()), int(tuft.sum())


def scene(work, f, grade="B", body=False, empty=False, measure=None):
    a = Image.new("RGB", (960, 540), "#333447") if body else scenery(f)
    if not empty:
        for name, radius in [("mom", 15), ("kid", 11)]:
            p = row(name, f)
            for foot in ("near", "far"):
                spot(
                    a,
                    int(p[foot + "X"]) + 3,
                    int(p[foot + "Y"])
                    + 1
                    + (int(p[foot + "Lift"]) if name == "kid" else 0),
                    radius,
                    float(p[foot + "Lift"]),
                )
    r = row("lion", f)
    for foot in ("near", "far", "hind", "back"):
        spot(a, int(r[foot + "X"]), int(r[foot + "Y"]), 17, float(r[foot + "Lift"]))
    bx, by = int(r["ballX"]), int(r["ballY"])
    spot(a, bx, by + 17, 16)
    a = a.resize((1920, 1080), 0)
    l = lion(work, f, grade)
    a.paste(l, ((int(r["x"]) - 125) * 2, (int(r["y"]) - 247) * 2), l)
    if not empty:
        p = people(work, f, body)
        box = p.getbbox()
        rgb = p.crop(box).convert("RGB")
        if not body:
            tint(rgb, 167 - box[0], 224 - box[1], 170, 214, (16, 7, 1))
            if box[2] > 340:
                tint(rgb, 504 - box[0], 326 - box[1], 164, 100, (10, 4, 0))
        size = (rgb.width * 2, rgb.height * 2)
        a.paste(
            rgb.resize(size, 0),
            (box[0] * 2, box[1] * 2),
            p.getchannel("A").crop(box).resize(size, 0),
        )
        if not body and 370 <= f <= 480:
            # 伸出的是远手，掌心从绒边翻出；袖缘在脸颊后。手掌本身仍按指腹分前后。
            hand = load(work / "kidPalm", f)
            left, top = int(r["x"]) - 125, int(r["y"]) - 247
            region = (left, top, left + 250, top + 250)
            visible = np.asarray(hand.crop(region))[:, :, 3] == 0
            fur = visible & (np.asarray(l)[::2, ::2, 3] > 0)
            a.paste(l, (left * 2, top * 2), Image.fromarray(fur).resize(l.size, 0))
            result = fringe(a, hand, l, r)
            if measure is not None:
                measure.append((f, *result))
    b = ball(int(r["ballCell"])).resize((78, 78), 0)
    a.paste(b, ((bx - 19) * 2, (by - 19) * 2), b)
    return a


def neutral(p):
    a = Image.new("RGB", p.size, "#34364a")
    a.paste(p, (0, 0), p)
    return a


def render(work, key, f):
    if key == "turn":
        a = Image.new("RGB", (960, 360))
        for x, k in enumerate(["momTurn", "kidTurn"]):
            a.paste(neutral(load(work / k, f)), (480 * x, 0))
        return a
    if key == "wave":
        p = load(work / "wave", f)
        a = Image.new("RGB", p.size, "#34364a")
        r = row("palm", f)
        for side in ("near_", "far_"):
            spot(
                a,
                int(r[side + "ankleX"]) + 3,
                int(r[side + "footY"] or 254) + 1,
                16,
                0 if int(r[side + "plant"]) else 13,
            )
        a.paste(p, (0, 0), p)
        return a
    if key == "gate":
        a = prev.compose(work, key, f)
        tint(a, 519, 221, 27, 23, (-25, -13, -6))
        door = load(work / "elder", f)
        a.paste(door, (0, 0), door)
        return a
    if key == "hands":
        return scene(work, 365 + f).crop((872, 454, 1392, 806))
    if key == "duet":
        a = Image.new("RGB", (1512, 588))
        for i, g in enumerate("AB"):
            a.paste(scene(work, f, g).crop((934, 286, 1690, 874)), (i * 756, 0))
        return a
    return scene(
        work,
        f + (210 if key.startswith("touch") else 0),
        "A" if key.endswith("A") or key == "body" else "B",
        key == "body",
    )


lengths = {
    "bridge": 210,
    "touch": 300,
    "bridgeA": 210,
    "touchA": 300,
    "body": 510,
    "duet": 510,
    "hands": 117,
    "wave": 150,
    "turn": 240,
    "gate": 210,
}
if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert work.is_dir() and not work.is_relative_to(root.parents[2])
    prev.root = root
    for key in sys.argv[2:]:
        prev.encode(
            work,
            key,
            lengths[key],
            lambda f, key=key: render(work, key, f),
            2 if key in ["wave", "turn", "hands", "gate"] else 1,
        )
