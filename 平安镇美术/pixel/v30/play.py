"""《阿禾第一次遇见醒狮》续演。动作与支点为本镜设计，不作为居民模板。"""

import csv
import itertools
import sys
from math import hypot, pi, sin
from pathlib import Path

import numpy as np
from direct import FOOT, ROOT, cast, s, stand
from model import PAL, head, stamp
from model.figure import boots
from PIL import Image, ImageDraw
from rig.draw import arm, jacket, paper, trousers
from rig.motion import curve, hold, reach, sequence

# fmt: off
# 先偷跑五步，被球拦住；狮子走近，孩子才把后脚从地上提起来。
# 每一条弧有起、落两期。跑步有四次单格腾空，后半靠近没有。
NEAR=[(0,0,324,403,0),(177,188,365,403,14),(196,208,406,403,17),(217,230,443,403,17),(311,324,497,413,12),(340,350,516,413,6)]
FAR=[(0,0,348,398,0),(186,198,386,398,17),(206,219,424,398,13),(295,309,467,402,12),(325,339,539,407,12)]
ROOTS=[(0,336,404),(172,336,404),(178,339,404),(187,357,404),(198,378,404),(208,398,404),(219,418,404),(229,431,404),(295,431,404),(309,455,408),(324,484,413),(339,520,414),(349,526,414)]
# 盆移、压身、胸前探、颈伸、颏下转、肩抬、转襟。主动的停顿留足几格。
WEIGHT=[(0,2,2,4,-9,1,0,6),(164,2,2,4,-9,1,0,6),
(170,-2,4,6,-10,4,0,6),(176,4,7,8,-10,7,0,7),(184,2,-2,8,-8,1,1,7),
(187,0,-3,9,-8,-1,2,7),(191,0,4,7,-11,3,1,6),(197,1,-4,8,-7,0,1,7),(201,1,4,8,-11,4,0,7),(207,1,-4,8,-7,1,1,6),(211,1,4,6,-11,4,0,6),(218,1,-2,6,-8,1,0,7),(222,2,6,4,-10,2,0,7),(224,1,6,4,-10,2,0,7),(228,-2,2,3,-9,0,0,6),(233,3,6,9,-10,6,0,6),(239,4,3,9,-10,9,0,6),(246,1,1,4,-9,6,0,6),
(254,0,3,6,-7,13,0,6),(261,-3,5,7,-7,16,1,6),(269,-5,2,2,-10,6,2,5),(277,-4,1,2,-11,-4,2,5),(286,-3,2,4,-10,-3,1,6),(294,1,4,6,-10,2,0,6),
(301,2,0,6,-9,1,0,6),(312,0,5,8,-10,4,1,7),(318,1,0,7,-9,2,1,7),(326,0,5,7,-11,4,0,6),(332,1,0,6,-9,2,1,7),(341,1,4,3,-10,0,1,7),(347,1,2,4,-9,2,0,6),(352,2,5,6,-9,4,0,6),
(360,-1,4,5,-10,1,1,6),(365,-3,8,7,-9,4,1,6),(375,-8,17,12,-10,9,0,7),(381,-9,19,14,-10,8,1,7),(387,-10,18,11,-11,4,2,7),(393,-9,18,13,-10,5,2,7),(399,-8,18,13,-10,6,2,7),
(405,-6,18,13,-10,4,2,7),(415,-8,20,12,-10,1,2,7),(420,-6,18,12,-10,-1,2,7),(431,-4,15,13,-9,-4,4,7),(437,-5,16,12,-10,-2,3,7),(445,-8,20,12,-10,2,1,7),(451,-7,18,12,-11,1,2,7),(459,-4,15,13,-9,-2,3,7),(463,-4,15,12,-9,-2,3,7),
(471,-6,14,10,-8,4,2,6),(478,-4,6,5,-9,-3,1,6),(485,1,0,3,-11,-6,1,5),(492,2,3,4,-10,-1,0,5),(500,1,1,4,-10,-2,0,6),(509,1,1,4,-10,-2,0,6)]
# 近臂两角；远臂腕相对肩的位移。肩领摆、手掌留在最后一拍，不在每个转折时翻面。
ARMS=[(0,134,122,18,35),(164,134,122,18,35),(173,121,93,20,31),(178,111,59,17,32),
(188,138,119,32,12),(198,75,5,-12,27),(208,137,115,32,10),(219,77,12,-11,28),(229,117,99,23,26),(236,106,83,26,25),(245,117,95,17,34),(257,126,91,18,33),(268,109,80,22,24),(280,99,48,25,14),(293,101,55,24,17),
(309,83,36,16,31),(324,127,103,26,16),(339,93,53,15,27),(350,109,84,16,32),(360,105,83,21,26),(369,98,60,21,13),(379,86,52,26,0),(387,87,54,21,1),(393,85,51,27,-1),
(416,80,46,28,-2),(431,85,49,28,-2),(445,80,46,28,0),(460,82,48,29,-2),(466,84,51,25,0),(473,100,62,18,14),(480,110,86,18,23),(486,125,99,20,32),(495,128,103,18,34),(503,129,108,19,33)]
# 狮先压进来，腕从 574 让到 571；第一下等掌根，第二下让指腹，末段手指离开。
TOUCH=[(0,566,329),(379,569,326),(386,563,326),(391,568,321),(396,572,318),(399,572,318),(406,574,317),(413,571,317),(416,571,317),(421,574,314),(430,576,311),(436,575,313),(441,572,317),(445,571,319),(451,574,316),(457,577,313),(461,579,312),(464,576,313),(470,567,321)]
MOOD=[(0,'warm'),(174,'happy'),(234,'curious'),(245,'focus'),(256,'surprise'),(267,'shy'),(281,'curious'),(304,'warm'),(328,'focus'),(345,'curious'),(358,'shy'),(376,'focus'),(385,'shy'),(394,'curious'),(402,'surprise'),(411,'warm'),(420,'happy'),(428,'laugh'),(439,'happy'),(455,'warm'),(469,'curious'),(478,'happy'),(484,'laugh'),(496,'happy'),(503,'warm')]
LOOK=[(0,6,2,0),(176,7,1,0),(213,7,2,0),(229,6,2,-1),(247,6,1,-2),(260,6,0,-2),(266,6,2,1),(275,5,2,1),(291,6,2,0),(302,7,1,0),(351,6,2,1),(367,7,2,0),(378,7,1,-1),(385,7,1,1),(394,7,1,-1),(407,7,1,1),(432,6,2,1),(448,7,2,1),(463,6,1,-1),(471,6,2,1),(482,5,2,1),(500,6,2,0)]
RIGHT=[(0,'rest'),(175,'half'),(181,'lift'),(185,'test'),(192,'lift'),(195,'half'),(203,'lift'),(206,'test'),(212,'lift'),(216,'half'),(241,'rest'),(266,'half'),(272,'lift'),(297,'half'),(318,'lift'),(328,'half'),(346,'rest'),(355,'half'),(361,'lift'),(368,'test'),(376,'reach'),(399,'touch'),(404,'stroke'),(412,'give'),(420,'rub'),(438,'stroke'),(443,'give'),(451,'rub'),(458,'ease'),(464,'back'),(468,'retreat'),(473,'test'),(476,'lift'),(480,'half'),(491,'rest')]
LEFT=[(0,'far'),(173,'loose'),(179,'fist'),(193,'half'),(196,'test'),(201,'lift'),(204,'loose'),(215,'lift'),(217,'test'),(221,'lift'),(222,'loose'),(234,'far'),(269,'loose'),(277,'lift'),(312,'half'),(317,'loose'),(324,'far'),(341,'loose'),(366,'half'),(378,'lift'),(462,'half'),(470,'loose'),(481,'fist'),(492,'loose'),(500,'far')]


# fmt: on


def foot(steps, f):
    px, py = steps[0][2:4]
    for a, b, x, y, lift in steps[1:]:
        if f <= a:
            break
        if f < b:
            t = (f - a) / (b - a)
            h = t * t * (3 - 2 * t)
            v = round(lift * sin(pi * t))
            return (
                round(px + (x - px) * h),
                round(py + (y - py) * h),
                v,
                round(17 * sin(pi * 2 * t)),
            )
        px, py = x, y
    return px, py, 0, 0


def rp(*a):
    return tuple(round(v) for v in a)


def continuation(f):
    x, y = rp(*curve(ROOTS, f))
    hip, down, bow, neck, tilt, lift, yaw = curve(WEIGHT, f)
    hx, hy = 120 + hip, 181 + down
    cx, cy = hx + bow, hy - 42 + max(0, down - 8) * 0.19
    a, b, dx, dy = curve(ARMS, f)
    angle, gaze, up = LOOK[
        next(i for i in range(len(LOOK) - 1, -1, -1) if LOOK[i][0] <= f)
    ][1:]
    lag = curve(WEIGHT, f - 3)
    mood = hold(MOOD, f)
    to, mix = next(((m, (f - t + 5) / 5) for t, m in MOOD if f < t < f + 5), (None, 0))
    p = {
        "frame": f,
        "hip": rp(hx, hy),
        "chest": rp(cx, cy),
        "waist": rp(hx + 0.4 * bow, hy - 26),
        "head": rp(cx + bow * 0.23, cy + neck),
        "turn": round(yaw),
        "hem": round((lag[0] - hip) * 0.75),
        "rise": round(lift),
        "yaw": angle,
        "gaze": gaze,
        "up": up,
        "tilt": round(tilt),
        "mood": mood,
        "to": to,
        "mix": mix,
        "hand": hold(RIGHT, f),
        "idle": hold(LEFT, f),
        "swing": round(
            max(
                -3, min(3, (lag[0] - hip + lag[2] - bow) * 0.68 - 1.5 * (177 < f < 222))
            )
        ),
        "blink": next(
            (
                v
                for t in (237, 317, 360, 467)
                for j, v in enumerate((1, 2, 3, 3, 2, 1))
                if f == t + j
            ),
            0,
        ),
    }
    # 过腿时两肩先向侧面收窄，后摆臂由肘带到背后，不穿过胸襟。
    across = curve([(0, 0), (188, 0), (198, 1), (208, 0), (219, 1), (229, 0)], f)[0]
    for side, sgn, steps in [("near", -1, NEAR), ("far", 1, FAR)]:
        fx, fy, h, pitch = foot(steps, f)
        p[side + "Foot"] = (fx - x + 120, fy - y + 240 - h)
        p[side + "Lift"] = h
        p[side + "Pitch"] = pitch
        hx0 = (
            hx
            + sgn
            * curve(
                [
                    (0, 9),
                    (173, 9),
                    (187, -5),
                    (199, 5),
                    (208, -5),
                    (219, 5),
                    (231, -7),
                    (295, -7),
                    (309, 5),
                    (324, -5),
                    (339, 7),
                ],
                f,
            )[0]
        )
        hy0 = hy - sgn
        p[side + "Hip"] = rp(hx0, hy0)
        tx, ty = p[side + "Foot"]
        push = 9 if side == "near" else 4
        p[side + "Knee"] = rp(
            0.51 * tx + 0.49 * hx0 + 2 + max(0, down) * 0.78 + h * 0.77,
            0.47 * (ty - 9) + 0.53 * hy0 - max(0, down - 9) * push / 19 - h * 0.28,
        )
        sx, sy = (
            cx + 0.5 + sgn * (15.5 - 0.8 * (yaw - 4) - 10 * across),
            cy + (1 - lift if sgn > 0 else 0.25 * lift),
        )
        p[side + "Shoulder"] = rp(sx, sy)
        if sgn < 0:
            ex, ey = reach((sx, sy), a, 20)
            wx, wy = reach((ex, ey), b, 19)
        else:
            qx, qy = curve(TOUCH, f)
            r = max(0, min(1, (f - 370) / 9, (473 - f) / 8))
            r = r * r * (3 - 2 * r)
            dx += r * (qx - x + 120 - sx - dx)
            dy += r * (qy - y + 240 - sy - dy)
            wx, wy = sx + dx, sy + dy
            length = hypot(dx, dy)
            assert 9 < length < 42, (f, length)
            d = min(17, max(0, 19.5**2 - length**2 / 4) ** 0.5)
            ex, ey = sx + dx * 0.5 - d * dy / length, sy + dy * 0.5 + d * dx / length
        p[side + "Elbow"] = rp(ex, ey)
        p[side + "Wrist"] = rp(wx, wy)
    return p, x, y


def leg(p, side):
    # 原地时沿用试镜的裤腿。两只鞋各自在离地那一拍才切至跑动稿。
    if p["frame"] <= (177 if side == "near" else 186):
        # 试镜的鞋纹取样以固定脚轴为基准，先换到鞋的局部坐标。
        dx = p[side + "Foot"][0] - (108 if side == "near" else 132)
        q = dict(p)
        for name in ("Hip", "Knee", "Foot"):
            a, b = p[side + name]
            q[side + name] = (a - dx, b)
        out = paper()
        out.paste(trousers(q, side), (dx, 0))
        return out
    im = paper()
    d = ImageDraw.Draw(im)
    near = side == "near"
    x, y = p[side + "Hip"]
    k, j = p[side + "Knee"]
    a, b = p[side + "Foot"]
    t = p[side + "Pitch"]
    # 大腿搭在胫段上，滚边不随膝盖横移。
    for i, c in enumerate("kAeF" if near else "kAe"):
        m = 10 - i
        n = 8 - i
        d.polygon(
            [
                (x - m, y - 2),
                (x + m, y - 2),
                (k + m, j - 1),
                (k + m - 2, j + 6),
                (a + n, b - 9),
                (a - n, b - 9),
                (k - m, j + 3),
            ],
            PAL[c],
        )
    if near:
        d.polygon(
            [(x - 5, y + 3), (k + 4, j - 3), (k + 2, j + 2), (k - 6, j - 1)], PAL["G"]
        )
        d.line([(k - 5, j + 2), (k + 4, j + 5), (k + 6, j + 4)], PAL["e"])
        d.line([(k - 6, j + 4), (k - 3, j + 6)], PAL["K"])
    stamp(
        im,
        a - 7,
        b - 15,
        "DDDDDDDDDDDDDDD/DgyTTJHTTJJJyyD/DgfJTTTTTJTJfyD/DgggffyyffyyggD/kkkkkkkkkkkkkkk",
    )
    shoe = Image.new("RGBA", (32, 28))
    boots(shoe, "A", 14, 19, near, True)
    if t:
        shoe = shoe.rotate(-t, center=(14, 13))
    im.alpha_composite(shoe, (a - 14, b - 19))
    return im


def draw(p):
    kid = leg(p, "far")
    kid.alpha_composite(leg(p, "near"))
    palm, far = arm(p, "far")
    # 小臂向上时让袖缘沿肘腕方向退半道，掌仍留在解剖腕点。
    f = p["frame"]
    cuff = curve(
        [
            (0, 0),
            (369, 0),
            (375, 3),
            (390, 3),
            (398, 0),
            (462, 0),
            (468, 3),
            (472, 2),
            (476, 0),
        ],
        f,
    )[0]
    if cuff:
        ex, ey = p["farElbow"]
        wx, wy = p["farWrist"]
        _, far = arm(
            {
                **p,
                "farWrist": rp(wx + (ex - wx) * cuff / 19, wy + (ey - wy) * cuff / 19),
            },
            "far",
        )
    off, near = arm(p, "near")
    coat = jacket(p)
    if 370 <= f <= 469:
        # 掌下的裾边落进暖暗面，保留手的外轮廓。
        dye = coat.load()
        for x, y in np.argwhere(np.asarray(off)[:, :, 3].T > 0):
            for dy in (1, 2):
                if dye[x, y + dy] in (PAL["f"], PAL["h"], PAL["y"], PAL["w"], PAL["L"]):
                    dye[x, y + dy] = PAL["g"]
    # 让近掌落在袄面前，远袖仍由胸口遮挡。
    for layer in (palm, far, coat, off, near):
        kid.alpha_composite(layer)
    face = head(
        "A",
        *[p[k] for k in ("yaw", "mood", "gaze", "up", "blink", "swing", "tilt")],
        to=p["to"],
        mix=p["mix"],
    )
    hx, hy = p["head"]
    kid.alpha_composite(face, (hx - 64, hy - 66))
    palm.putalpha(
        Image.fromarray(
            np.where(
                (np.asarray(kid) == np.asarray(palm)).all(axis=2),
                np.asarray(palm)[:, :, 3],
                0,
            ).astype("uint8")
        )
    )
    return kid, palm


def actor(u, f):
    if f < 165:
        return s.load(u / "rig", f), None, None, *FOOT
    p, x, y = continuation(f)
    kid, palm = draw(p)
    return kid, palm, p, x, y


def shot(u, f, log=None):
    bg = s.scene(u, f, empty=True)
    kid, palm, p, x, y = actor(u, f)
    if not p:
        stand(bg, x, y)
    else:
        for side in ("near", "far"):
            ax, ay = p[side + "Foot"]
            h = p[side + "Lift"]
            s.spot(bg, 2 * (x + ax - 117), 2 * (y + ay + h - 239), 21, h)
    cast(bg, kid, x, y)
    if 370 <= f <= 480:
        r = s.row("lion", f)
        l = s.lion(u, f, "B")
        hand = Image.new("RGBA", (960, 540))
        hand.paste(palm, (x - 120, y - 240))
        count, tuft = s.fringe(bg, hand, l, r)
        if log is not None:
            log.append((f, count, tuft))
    return bg


if __name__ == "__main__":
    u = Path(sys.argv[1])
    prefix = list(sequence())
    rows = []
    checks = []
    for line in (WEIGHT, ROOTS, MOOD, TOUCH, NEAR, FAR, ARMS, LOOK, RIGHT, LEFT):
        assert all(a[0] < b[0] for a, b in itertools.pairwise(line))
    for f in range(510):
        kid, palm, p, x, y = actor(u, f)
        p = p or prefix[f]
        r = s.row("lion", f)
        mask0 = kid.getchannel("A")
        ImageDraw.floodfill(mask0, p["chest"], 0)
        assert not mask0.getbbox(), f
        for side in ("near", "far"):
            assert (
                17 <= hypot(*(np.subtract(p[side + "Wrist"], p[side + "Elbow"]))) <= 22
            ), f
            assert (
                17
                <= hypot(*(np.subtract(p[side + "Elbow"], p[side + "Shoulder"])))
                <= 22
            ), f
            assert (
                x - 120 + p[side + "Foot"][0],
                y - 240 + p[side + "Foot"][1] + p.get(side + "Lift", 0),
                p.get(side + "Lift", 0),
            ) == foot(NEAR if side == "near" else FAR, f)[:3]
            ax, ay = p[side + "Foot"]
            if not p.get(side + "Lift", 0):
                assert kid.getpixel((ax, ay))[3], (side, f, ax, ay)
                if f >= 165:
                    leg_layer = leg(p, side)
                    assert leg_layer.getbbox()[-1] == ay + 1, (side, f, ay)
        l = s.lion(u, f, "B")
        ax = int(r["x"]) - 125 - x + 120
        ay = int(r["y"]) - 247 - y + 240
        mask = np.asarray(l)[::2, ::2, 3] > 0
        box = (ax, ay, ax + 250, ay + 250)
        hit = mask & (np.asarray(kid.crop(box))[:, :, 3] > 0)
        if palm is not None:
            skin = np.asarray(palm.crop(box))[:, :, 3] > 0
            t = int((hit & skin).sum())
        else:
            t = 0
        other = int(hit.sum()) - t
        assert not other, (f, other)
        if t:
            checks.append(f)
        rows.append(
            [
                f,
                x,
                y,
                *p["head"],
                *p["hip"],
                *p["nearFoot"],
                *p["farFoot"],
                *p["farShoulder"],
                *p["farElbow"],
                *p["farWrist"],
                p["hand"],
                p["mood"],
                p.get("nearLift", 0),
                p.get("farLift", 0),
                t,
                other,
            ]
        )
    assert checks == list(range(399, 462))
    print("contact", len(checks))
    with (ROOT / "play.csv").open("w", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(
            [
                "frame",
                "x",
                "y",
                "headX",
                "headY",
                "hipX",
                "hipY",
                "nearX",
                "nearY",
                "farX",
                "farY",
                "shoulderX",
                "shoulderY",
                "elbowX",
                "elbowY",
                "wristX",
                "wristY",
                "hand",
                "mood",
                "nearLift",
                "farLift",
                "touch",
                "other",
            ]
        )
        writer.writerows(rows)
