"""从 v32 目录运行：python -B -m walk E:/礼临时工作区/V32 [--check]。"""

import argparse
import csv
import sys
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from v31.step import paint
from v31.step.base import off, record
from v31.step.keys import GAIT, Shoe, at

# 交替着地，最后一脚只收十三粒。y沿用旧片的双轨。
BEATS = [0, 16, 32, 48, 65, 82, 100]
SHOES = [256, 293, 330, 367, 404, 441, 476, 454]
# fmt: off
TRAVEL=[(0,275),(16,311),(32,348),(48,385),(65,422),(74,442),(82,456),(88,462),(95,465),(179,465)]
# 步中不逐步抬头：只有两粒压重传到胸口。过脚时膝折，不靠拔高整个人让路。
# 髋高、胸前移/高、颏前移/高。听见、慢下、看清、试探、安定。
BODY=[(0,59,3,97,6,104),(4,58,3,96,6,104),(10,60,3,98,6,105),
      (16,59,3,97,6,105),(20,58,3,96,6,104),(27,60,3,98,6,105),
      (32,59,3,97,6,105),(36,58,3,97,6,104),(43,60,3,98,6,105),
      (48,59,3,97,6,105),(52,58,3,96,6,104),(59,60,3,98,6,105),
      (65,59,3,97,6,105),(69,58,4,97,7,105),(76,60,4,98,8,106),
      (82,59,4,97,8,106),(86,57,5,96,9,105),(92,59,4,97,7,105),
      (100,59,3,97,5,105),(104,58,2,96,4,104),(112,60,1,98,4,106),
      (124,60,1,98,4,106),(135,59,2,97,5,105),(142,59,3,97,7,105),
      (150,59,3,97,7,105),(163,60,2,98,6,106),(175,60,2,98,6,106)]
# 足底先贴后跟、再压前掌；对脚接稳后才离地。相位在一双步内归一为 0..32。
ROLL=[(0,0,-10,0),(1,0,-8,0),(3,0,0,0),(12,0,0,0),(14,0,6,0),
      (16,0,17,0),(18,0,27,0),(19,1,31,2),(21,5,33,13),(23,9,26,32),
      (24,10,18,45),(25,9,11,57),(27,6,1,78),(29,3,-8,93),(31,1,-11,99),(32,0,-10,100)]
# 末步只倒一次脚，不再按走路相位抬膝。近髋、近膝、远髋、远膝。
STOP=[(82,-3,-2,33,3,11,33),(86,-4,-1,32,4,12,32),(91,-4,1,33,5,12,33),
      (95,-5,-3,34,6,12,33),(100,-6,-7,33,6,12,33),(104,-6,-6,32,6,13,32),
      (111,-6,-8,34,6,12,34),(130,-6,-8,34,6,12,34),(142,-6,-7,33,6,13,33),(163,-6,-8,34,6,12,34)]
# 两条袖子低垂，腕和掌尖比肩晚。走动中近手经过衣身，远手常被遮住。
# 近肩、近肘、近腕、远肩、远肘、远腕的横向投影（相对胸口）。
SLEEVES=[(0,-3,-12,-17,3,10,19),(3,-3,-12,-18,3,10,20),(10,-2,-4,-7,2,2,10),
         (16,0,4,13,1,-6,0),(19,0,3,15,1,-6,-1),(26,-2,-7,0,2,2,7),
         (32,-3,-12,-16,3,9,19),(35,-3,-11,-17,3,10,20),(42,-2,-3,-6,2,1,9),
         (48,0,4,12,1,-6,1),(51,0,3,14,1,-6,0),(58,-2,-7,-1,2,3,7),
         (65,-3,-11,-15,3,9,17),(68,-3,-10,-16,3,9,18),(75,-2,-4,-7,3,2,10),
         (82,-1,1,7,3,-1,5),(85,-1,0,8,4,0,6),(93,-4,-8,-4,6,7,14),
         (101,-7,-12,-11,9,15,24),(107,-7,-13,-14,9,16,25),(115,-7,-14,-17,9,15,24),
         (128,-7,-14,-17,9,15,24),(143,-7,-14,-19,9,16,25),(163,-7,-14,-18,9,15,24)]
# fmt: on


def shoe(f, i, near, phase):
    if f >= 82:
        if near:
            x, lift, angle = at(
                [
                    (82, 441, 0, 17),
                    (85, 441, 0, 22),
                    (87, 442, 1, 23),
                    (92, 447, 4, 12),
                    (97, 453, 2, 0),
                    (99, 454, 1, -5),
                    (100, 454, 0, -5),
                    (103, 454, 0, 0),
                ],
                f,
            )
        else:
            x, lift, angle = 476, 0, at([(82, -10), (85, 0)], f)[0]
    else:
        lift, angle, pct = at(ROLL, phase)
        j = i + 1 if phase < 16 else i
        x = SHOES[j] + round((SHOES[j + 2] - SHOES[j]) * pct / 100)
    return Shoe(x, 371 if near else 368, lift, angle)


def pose(f):
    i = max(j for j, b in enumerate(BEATS[:-1]) if f >= b)
    t = min(1, (f - BEATS[i]) / (BEATS[i + 1] - BEATS[i]))
    x = at(TRAVEL, f)[0]
    hip, c, ch, n, chin = at(BODY, f)
    sleeve = at(SLEEVES, f)
    trailing = at(SLEEVES, f - 2)
    turn = at([(0, 0), (77, 0), (84, 1), (92, 3), (101, 5)], f)[0]
    p = {
        "f": f,
        "x": x,
        "hip": (x, 372 - hip),
        "chest": (x + c, 372 - ch),
        "chin": (x + n, 372 - chin),
        "open": turn,
        "lean": 0,
        "yaw": 8 if f < 74 else 7 if f < 82 else 6,
        "gaze": 0 if f < 64 else 1 if f < 66 else 2,
    }
    for near, key in enumerate(("far", "near")):
        j = 0 if near else 3
        phase = (t + int(i % 2 == near)) * 16
        if f < 82:
            hx, kx, ky = at(GAIT, phase * 28 / 32)[:3]
        else:
            hx, kx, ky = at(STOP, f)[j : j + 3]
        s, e, w = sleeve[j : j + 3]
        # 肩保留微差，手不随躯干转成亮掌。
        y = 372 - ch + int(not near)
        # 肘先换向，前臂在摆到身前时弯起，手指比腕迟一拍。
        ey = y + 20 - round((e - s) ** 2 / 40)
        wy = ey + 20 - round((w - e) ** 2 / 40)
        lag = trailing[j + 2] - w
        p[key] = {
            "hip": (x + hx, 372 - hip),
            "knee": (x + kx, 372 - ky),
            "shoe": shoe(f, i, near, phase),
            "shoulder": (x + c + s, y),
            "elbow": (x + c + e, ey),
            "wrist": (x + c + w, wy),
            "tip": (x + c + w + round((w - e + lag) / 3), wy + 10),
        }
    return p


def portrait(p):
    f = p["f"]
    mood = "rest"
    dest = None
    mix = 0
    for a, b, m in [
        (61, 69, "focus"),
        (74, 83, "curious"),
        (121, 130, "focus"),
        (135, 144, "curious"),
        (157, 171, "warm"),
    ]:
        if f < a:
            break
        if f < b:
            dest = m
            mix = (f - a) / (b - a)
            break
        mood = m
    blink = next(
        (
            v[f - t]
            for t, v in ((28, [1, 2, 3, 3, 2, 1]), (122, [1, 2, 3, 3, 2, 1]))
            if 0 <= f - t < len(v)
        ),
        0,
    )
    up = at(
        [
            (0, -1),
            (60, -1),
            (64, 0),
            (67, 1),
            (93, 1),
            (117, 1),
            (121, 0),
            (124, -1),
            (129, 0),
            (134, 1),
            (179, 1),
        ],
        f,
    )[0]
    swing = at([(0, -1), (62, -1), (69, 0), (78, -1), (86, 1), (96, 0)], f)[0]
    face = paint.head(
        "A",
        p["yaw"],
        mood,
        gaze=p["gaze"],
        up=up,
        blink=blink,
        swing=swing,
        to=dest,
        mix=mix,
    )

    # 专注只动眉口，保留睁眼的瞳与睑，眨眼仍用同一闭合档。
    if "focus" in (mood, dest) or "warm" in (mood, dest):
        eyes = paint.head(
            "A", p["yaw"], "curious", gaze=p["gaze"], up=up, blink=blink, swing=swing
        )
        face.paste(eyes.crop((63, 52, 84, 60)), (63, 52))
    # 原正斜稿间的远眼、发冠分开露。近睑连眉在太阳穴上多走一格。
    if 72 <= f <= 73 or 78 <= f <= 81:
        left, right = (69, 79) if f < 74 else (67, 77)
        face.paste(face.crop((left, 49, right, 63)), (left - 1, 49))
        face.paste(paint.C["V"], (right - 1, 49, right, 63))
    if 76 <= f <= 78:
        paint.stamp(face, 70, 29, ".kkk/.pbbk/.pupbk/..pubk/....bk")
    if 79 <= f <= 81:
        paint.stamp(
            face, 70, 28, ".kkkk/.pupukk/.uubbbk/.pbbpbkk/..pkupbk/...ppkbbk/.....pbk"
        )
    if 77 <= f <= 78:
        paint.stamp(face, 81, 53, ".Xk/.bk/.bX/.bX/.XV/.VV")
    if 79 <= f <= 81:
        paint.stamp(face, 81, 52, ".kk/.bk/.bb/.bb/.bX/.Xg/.VX/.VV")
    if 82 <= f <= 83:
        paint.stamp(face, 79, 52, "VVkk/Vb0k/Vbkb/Vbkb/Vbkb/Vbgb/VVXg/VVbV")
    return face


def coat(im, p, hem):
    # 单画下摆：后缝顺臀落下，前缘跟抬膝错开。绒边在掌后转暗。
    layer = Image.new("RGBA", im.size)
    paint.coat(layer, ImageDraw.Draw(layer), {**p, "f": hem})
    x, y = p["hip"]
    back, front, tuck, lift = (
        at(paint.HEM, hem % 28) if hem < 70 else at(paint.SETTLE, hem)
    )
    left = -19 - back // 3 - p["open"] // 3
    right = 19 + front // 3 + p["open"] // 3
    wx, wy = p["near"]["wrist"]
    tx, ty = p["near"]["tip"]
    edge = [
        (left, 10 - tuck // 2),
        (left + 4, 13 - tuck // 2),
        (-9, 14),
        (-2, 15),
        (7, 14),
        (right - 4, 13 - lift // 2),
        (right, 10 - lift // 2),
    ]
    px = layer.load()
    # 从原画侧缝接出弧边，不留旧版外挑的水平端面。
    line = [i for i in range(-26, 27) if px[x + i, y - 5][3]]
    layer.paste((0, 0, 0, 0), (x - 28, y - 4, x + 29, y + 17))
    heights = {i: at(edge, i)[0] for i in range(-27, 28)}
    for h in range(-4, 16):
        reach = max(0, (4 - h) / 9)
        start = left + round((line[0] - left) * reach)
        end = right + round((line[-1] - right) * reach)
        hand = wx + round((tx - wx) * max(0, min(1, (y + h - wy) / (ty - wy))))
        for i in range(start, end + 1):
            side = min(i - start, end - i)
            j = heights[i] - h
            if j < 0:
                continue
            if side == 0 or not j:
                col = "q"
            elif j <= 10:
                dx = abs(x + i - hand) + max(0, y + h - ty) * 2
                if dx <= 6:
                    col = "qgggqTDDgaq"[j]
                elif side < 3 or dx <= 8:
                    col = "qgwwgDTDgyq"[j]
                else:
                    col = "qwLLyJTDfyq"[j]
            elif i < start + 5:
                col = "a" if i == start + 4 else "r"
            elif i > end - 4:
                col = "r"
            else:
                col = "m" if i < -8 or i > 10 else "c"
                if i == 8 + h // 2:
                    col = "m"
                if i == -8 - h // 3:
                    col = "v"
                if i == 15 - p["open"] // 2:
                    col = "y"
            px[x + i, y + h] = paint.C[col]
    im.alpha_composite(layer)


def draw(p):
    im = Image.new("RGBA", (960, 540))
    d = ImageDraw.Draw(im)
    for side in ("far", "near"):
        paint.leg(d, p[side], p["open"], side == "near")
    # 旧 arm 的 f 只用来选招手与高光，固定在自然垂手。衣摆另给减速相。
    paint.arm(im, d, p["far"], 0, False)
    hem = at(
        [(0, 0), (16, 14), (32, 28), (48, 42), (65, 56), (82, 70), (96, 81), (108, 83)],
        p["f"],
    )[0]
    coat(im, p, hem)
    paint.arm(im, d, p["near"], 0, True)
    im.alpha_composite(portrait(p), off(p["chin"], -64, -70))
    return im


def check(poses, path, dest):
    from v31.step.check import verify

    with path.open(newline="") as fh:
        rows = csv.DictReader(fh)
        assert rows.fieldnames[:9] == [
            "frame",
            "x",
            "y",
            "nearX",
            "nearY",
            "nearLift",
            "farX",
            "farY",
            "farLift",
        ]
        for p, row in zip(poses, rows, strict=True):
            assert {k: int(v) for k, v in row.items()} == record(p), p["f"]
    assert poses[0]["x"] == 275 and poses[-1]["x"] == 465
    land = []
    for f, p in enumerate(poses):
        if f:
            assert 0 <= p["x"] - poses[f - 1]["x"] <= 3, f
        assert p["yaw"] == 6 if f >= 82 else p["yaw"] in (7, 8)
        assert min(p[s]["shoe"].lift for s in ("near", "far")) == 0, f
        for side in ("near", "far"):
            a = p[side]
            z = a["shoe"]
            if z.lift == 0:
                if not f or poses[f - 1][side]["shoe"].lift:
                    land.append((f, side, z.x))
                else:
                    assert poses[f - 1][side]["shoe"].x == z.x, (f, side)
            if f >= 103:
                assert z.lift == z.angle == 0, (f, side)
            for j, k in [("shoulder", "elbow"), ("elbow", "wrist")]:
                assert 19 <= dist(a[j], a[k]) <= 21 and a[j][1] < a[k][1], (f, j)
    assert land == [
        (0, "near", 293),
        (0, "far", 256),
        (16, "far", 330),
        (32, "near", 367),
        (48, "far", 404),
        (65, "near", 441),
        (82, "far", 476),
        (100, "near", 454),
    ], land
    for key, limit in [("hip", 2), ("chest", 2), ("chin", 1)]:
        heights = [p[key][1] for p in poses[:64]]
        assert max(heights) - min(heights) <= limit, key
    wrists = [p["near"]["wrist"][0] - p["chest"][0] for p in poses[:64]]
    assert 30 <= max(wrists) - min(wrists) <= 36

    # 在合层原格里看近手是否被绒边吞掉、专注时上睑是否又压低。
    def checked(p):
        im = draw(p)
        x, y = p["near"]["wrist"]
        skin = im.crop((x - 9, y - 1, x + 10, y + 13)).getcolors()
        visible = sum(n for n, c in skin if c in (paint.C["U"], paint.C["V"]))
        assert visible >= 44, p["f"]
        if p["f"] in (68, 139):
            x, y = off(p["chin"], -64, -70)
            eyes = [(69, 79)] if p["yaw"] == 8 else [(64, 74), (79, 83)]
            for a, b in eyes:
                assert any(
                    im.getpixel((x + i, y + 52)) == paint.C["k"] for i in range(a, b)
                ), p["f"]
        return im

    verify(dest, checked, poses)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    poses = [pose(f) for f in range(180)]
    dest = (args.root / "walk").resolve()
    path = HERE / "walk.csv"
    if not args.root.is_dir() or dest.is_relative_to(HERE.parents[3]):
        ap.error("请传入已存在的仓库外临时工作区路径")
    if args.check:
        check(poses, path, dest)
        return
    dest.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=record(poses[0]), lineterminator="\n")
        writer.writeheader()
        for p in poses:
            writer.writerow(record(p))
            draw(p).save(dest / f"{p['f']:03}.png", compress_level=2)


if __name__ == "__main__":
    main()
