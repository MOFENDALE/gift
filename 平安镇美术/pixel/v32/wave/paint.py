"""阿禾轻声打招呼。两条独立表演只借 F179 站姿，不取旧挥手的时间轴。"""

import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from v30.model import PAL, head, stamp
from v31.step.base import ellipse, off, record, ribbon
from v31.step.hands import CURL, FLAT, LIFT
from v31.step.keys import at, pose
from v31.step.paint import arm, coat, cuff, fingers, leg, line, local

# fmt: off
# 世界坐标：肩的抬高量，肘 x/y，腕 x/y，中指端的相对方向。腕先抬，指头稍迟才打开。
B=[(0,0,485,295,494,313,1,10),(16,0,485,295,494,313,1,10),
   (20,0,488,294,496,312,1,10),(23,1,490,292,501,309,3,10),
   (26,1,491,290,507,302,6,8),(28,2,492,288,511,294,9,5),
   (30,2,493,286,513,285,10,1),(32,3,493,284,511,276,11,-4),
   (34,3,494,284,508,269,9,-10),(37,3,494,284,505,265,3,-14),
   (40,3,494,284,503,265,0,-15),(44,2,495,285,506,266,3,-15),
   (48,2,495,285,508,268,6,-14),(51,2,495,285,506,267,4,-14),
   (55,2,494,286,504,267,1,-15),(58,2,493,287,504,269,2,-14),
   # 回程先放松肩肘，腕走内弧，指尖稍迟再松开，不沿来路落回。
   (61,1,492,289,505,273,6,-12),(63,1,489,291,506,280,8,-8),
   (65,0,487,293,506,289,10,-3),(67,0,486,294,505,299,10,2),
   (69,0,485,295,501,307,6,7),(72,0,485,295,497,312,4,10),
   (76,0,485,295,493,314,1,10),(81,0,485,295,494,313,1,10)]
# C 不把手举到脸旁。肘靠肋，手腕立在衣襟外，招呼只做一次指腹回折。
C=[(0,0,485,295,494,313,1,10),(20,0,485,295,494,313,1,10),
   (24,0,485,295,496,312,1,10),(27,0,486,294,501,307,5,9),
   (30,1,487,293,506,299,8,5),(32,1,488,293,508,292,10,1),
   (34,1,488,293,506,285,11,-4),(36,1,488,293,502,279,9,-10),
   (39,1,488,293,498,275,4,-13),(42,1,488,293,497,275,2,-14),
   (46,1,488,293,497,275,1,-12),(49,1,488,293,497,275,1,-11),
   (53,1,488,293,498,275,2,-13),(56,1,488,293,499,276,3,-13),
   (59,1,488,293,501,278,6,-11),(62,1,487,293,504,282,9,-8),
   (65,0,487,294,507,290,11,-3),(68,0,486,295,505,300,9,4),
   (71,0,485,295,500,308,6,8),(75,0,485,295,494,313,2,10),
   (79,0,485,295,494,313,1,10)]
# 颏 x/y、视线、发绳。微笑靠眉眼和嘴角，不把笑眼当眨眼。
LOOK_B=[(0,466,266,-1,0),(4,466,266,-1,0),(7,466,266,1,0),
        (11,467,266,1,-1),(17,468,265,1,0),(22,468,265,1,1),
        (29,468,265,1,0),(40,468,265,1,0),(53,468,265,1,0),
        (65,467,266,1,1),(73,467,266,1,0),(89,467,266,1,0)]
LOOK_C=[(0,466,266,-1,0),(7,466,266,-1,0),(10,466,266,1,0),
        (17,467,266,1,-1),(24,467,266,1,0),(36,467,266,1,0),
        (42,467,267,1,0),(50,467,267,1,0),(56,467,266,1,0),
        (89,467,266,1,0)]
# fmt: on

# 手指高低错落，拇根在脸侧。B 张开到掌尖略向外，C 从并指到指腹回折。
OPEN = """
.......YY
....YY.YVY
....YVYYVYYYY
....YVYUVYYVY
....YVUVVUUVYYY
....YVUVVUVUYVY
.YY.YUUVVVVUVVY
.YVYYUVVVVVUVY
.YVYUVVUUUUVUY
.YUVUVVZZUUVUY
..YUVZUUUVUUY
..YUVUZUVVVUY
...YUUZUVUUY
....YUUUUUY
.....YZUUUY
.....YZZUUY
"""
BANK = """
.........YY
......YY.YVY
.....YVYYVVYYY
.....YVYUVYYVY
....YVVUVVUVVYYY
....YVUVVUVVYUVY
..YYYVUVVVUVUVY
.YVVYUVVVVVUVUY
.YVUVVUUZZUVUY
.YVUVZUUUUVUUY
.YUVVUZUVVVUY
..YVVUUUVUUY
...YUUUVVUY
....YUUUUUY
....YZUUUY
....YZZUUY
"""
OUT = """
...........YY
........YYYVVY
.......YVVYVYYY
......YVVYUVYVY
.....YVYUVVUVUYYY
....YVUVVUUVUYUVY
.YY.YVUVVVUVUUVY
YVVYYUVVVVVVUUY
YUVVVUUUZZUVVUY
YUVVVZUUUUVUUY
.YVVVUZUVVVUY
..YUUVUUVUUY
..YUUUUVUUY
...YUUUUYY
...YZZUUY
"""
SOFT = """
........YY
.....YYYVVY
....YVYUVYYY
....YVUVVYVY
....YVUVUUVYYY
.YY.YVUVUVVUVY
.YVYYVVVVVUUY
.YVYUVVUUUUUY
.YUVVUUZZUVUY
.YUVVVZUUVUY
..YUVUUUVUUY
...YUUUUUUY
....YZUUUY
....YZZUUY
"""
CLOSE = """
.......YY
.....YYVVYYY
....YVYVUVVY
....YVVUUVUYY
YY..YVUVZVUVY
YVY.YVUVVUUVY
YVY.YUVVUUUY
YVVYUVVZZUVY
.YUVVUZUVVUY
..YUVVUVVUY
...YUUUUUY
....YZUUUY
....YZZUUY
"""
FOLD = """
......YYY
....YYVVYUY
....YVYUVVVY
....YUVZUVUYY
YY..YUVVZUUVY
YVY.YVVVUUUY
YVVYUVVUUVUY
.YUVVUUZZUY
..YVVZUVVUY
...YUUUUUY
....YUUUY
....YZUUY
"""
# 手肘先垂，半收指组随腕垂向地面。
REST = """
.........YY
.......YYVVYY
.....YYVVUVVVY
....YVVVUUVVVY
.YYYVVVVUVVVY
.YVUVVUUUVVUY
.YUVUUZZUUUY
.YUVVVUUUY
.YUUUUYY
.YZUUY
"""
RELAX = """
....YYYYYYY
..YYVVVVVVVYY
.YVVVVUUUVVVVY
.YUVVVVUVVVVVY
.YUVVUUUUUUUY
.YUUZZUVVVYY
.YZUUUYYYY
"""
HANG = """
.YYYYYY
.YUVVVVYYY
.YUVVVVVVVYY
.YUUVVUUVVVVY
.YUUUVVVUUVVY
..YZZUUVVUVY
...YYYUUUVVY
......YYYYY
"""
# 斜举时两指一组折向掌背，拇丘留在镜头这侧。
DIAGONAL = """
...........YYYY
.........YYVVVVY
......YYYVVVUYY
...YY.YVVVUYVVYY
..YVVYVYUVVUVVVY
..YUVVVVUVVUUUY
.YUVVVVUUUUUUYY
.YVVUUZZUVVVY
.YUUUZUVUVYY
.YUVVUUUUY
.YUUUUUYY
.YZUUUY
"""
SIDE = """
............YY
.........YYYVVY
........YVVYVYYY
..YY...YVVUVYVVY
.YVVY.YVVUVUUVUYY
.YUVYYUVVUVVUVVVY
.YUVVVVVVUVVUUUY
.YUUVUVVVUUUUUY
..YVVUUZZUUVYY
..YUVVZUVVUY
..YUVVVUUUY
..YUVUUUUY
..YZUUUUY
..YZUUY
"""
EDGE = """
...........YYY
........YYYVVVY
.......YVVVUYVYY
...YY.YVVUVYUVVY
..YVYYVVUVVUVVVY
..YUVVVVVUUUUUY
.YUVUVVVVVUUUYY
.YUVVUUUZZUVY
.YUVVUUZUUUY
..YUVVUUUUY
..YUUUUUYY
..YZUUUY
"""


def state(variant, f):
    p = pose(179)  # 只借站姿，固定腿、袄摆和空臂；旧画步态的时钟不参与表演。
    lift, ex, ey, wx, wy, dx, dy = at(B if variant == "B" else C, f)
    x, y, gaze, swing = at(LOOK_B if variant == "B" else LOOK_C, f)
    p["far"].update(
        shoulder=(478, 275 - lift),
        elbow=(ex, ey),
        wrist=(wx, wy),
        tip=(wx + dx, wy + dy),
    )
    p.update(chin=(x, y), lean=0, gaze=gaze, swing=swing, variant=variant, frame=f)
    return p


def expression(p):
    f = p["frame"]
    b = p["variant"] == "B"
    onset, smile = (9, 20) if b else (14, 27)
    blink = f - 71 if not b else -1
    lid = (1, 2, 3, 3, 2, 1)[blink] if 0 <= blink < 6 else 0
    face = head(
        "A",
        4,
        "warm" if f >= smile - 4 else "rest",
        gaze=p["gaze"],
        blink=lid,
        swing=p["swing"],
    )
    if onset <= f < smile - 3:
        stamp(face, 60, 48, "..XXXXX/.XVVVVVX/XVVVVVVVY")
    # B 先弯外眼角，笑纹从外向内，留瞳心看人。
    if b and 44 <= f <= 64:
        stamp(face, 60, 56, "Y./VY/VVV")
        stamp(face, 81, 56, "YV/YV/VV")
    if b and 47 <= f <= 59:
        stamp(
            face,
            59,
            52,
            "....bb..../kbkkkkkkb./.kkL0bkbLk/.bLbbbkbbL/.YLbbbkgbL/.VYYXXgXLV/.VVVVVVVVV",
        )
        stamp(
            face,
            76,
            52,
            "..bb..../.bkkkkbk/kL0bkbkV/LbbbkbbV/LbbkgXYV/VLXXYYVW/VVVVVVVW",
        )
        stamp(face, 59, 59, "VnnV")
        stamp(face, 78, 59, "nnV")
    # 先收中线，再挑一边嘴角。B 始终看人，C 在落手时眨眼。
    mouth = "VVVVVVV/VYXXYVV"
    if f >= onset:
        mouth = "VVVVVYV/VXXXXVV"
    if f >= onset + 3:
        mouth = "YVVVVYV/VXjjXVV"
    if f >= smile - 2:
        mouth = "XVVVVVY/VXjjjXV/VVnVVVV"
    if b and 25 <= f < 60:
        mouth = "XVVVVVX/VXqqqjV/VVninVV"
        stamp(face, 59, 60, ".nVnn/nnUnn")
        stamp(face, 78, 60, "nVnn/nUnn")
    if f >= (72 if b else 61):
        mouth = "YVVVVYV/VXXjXVV/VVVVVVV"
    stamp(face, 70, 65, mouth)
    return face


def palm(im, d, p):
    a = p["far"]
    w = a["wrist"]
    f = p["frame"]
    dx, dy = (i - j for i, j in zip(a["tip"], w))
    if p["variant"] == "B" and 63 <= f <= 67:
        if f <= 64:
            g, x, drop = REST, 3, dy + 9
        elif f <= 66:
            g, x, drop = RELAX, 3, dy + 4
        else:
            g, x, drop = HANG, 3, 4
    elif dy >= 3:
        fingers(im, d, a, 0, False)
        return
    elif dy >= 0:
        g, x, drop = CURL, 3, dy + 3
    elif dy >= -3:
        g, x, drop = FLAT, 3, dy + 5
    elif dy >= -6:
        g, x, drop = LIFT, 3, dy + 6
    elif dy >= -9:
        g, x, drop = DIAGONAL, 3, dy + 11
    elif dy >= -11 and dx >= 5:
        g, x, drop = EDGE, 4, dy + 11
    elif dx >= 5 and (f < 39 or f > 56):
        g, x, drop = SIDE, 5, 0
    elif p["variant"] == "C" and (f <= 39 or f >= 55):
        g, x, drop = BANK, 7, 1
    elif p["variant"] == "C":
        g, x, drop = (
            (FOLD, 7, 0) if dy >= -11 else (CLOSE, 7, 0) if dy == -12 else (SOFT, 7, 0)
        )
    elif dx >= 5:
        g, x, drop = OUT, 6, max(0, dy + 14)
    elif dx >= 2:
        g, x, drop = BANK, 7, max(0, dy + 15)
    else:
        g, x, drop = OPEN, 8, 0
    rows = g.strip().splitlines()
    ellipse(d, w, 3, 3, PAL["X"])
    ellipse(d, w, 2, 2, PAL["U"])
    stamp(im, w[0] - x, w[1] - len(rows) + 1 + drop, rows)


def sleeve(im, d, a):
    s, e, w = a["shoulder"], a["elbow"], a["wrist"]
    # 肩襻藏在领后，臂弯时让靠镜的前臂压住上袖，肘暗褶不停留在腕上。
    for i, c in enumerate("qarm"):
        ellipse(d, s, 9 - i, 9 - i, PAL[c])
        ellipse(d, e, 8 - i, 8 - i, PAL[c])
        ribbon(
            d,
            s,
            e,
            [(0, i - 10, 9 - i), (0.45, i - 9, 9 - i), (1, i - 8, 8 - i)],
            PAL[c],
        )
    ribbon(d, s, e, [(0.05, 1, 6), (0.52, 1, 6), (0.88, 3, 5)], PAL["c"])
    for i, c in enumerate("qarm"):
        ribbon(
            d,
            e,
            w,
            [(-0.12, i - 8, 8 - i), (0.38, i - 8, 8 - i), (0.86, i - 7, 7 - i)],
            PAL[c],
        )
    ribbon(d, e, w, [(0.05, -2, 4), (0.35, 0, 6), (0.7, 1, 5)], PAL["c"])
    axis = local(e, w)
    line(d, axis, "a", [(-6, 0), (-4, 2), (0, 3)])
    line(d, axis, "c", [(-4, 4), (-1, 5), (1, 4)])
    cuff(im, w, e, True)


def draw(p):
    im = Image.new("RGBA", (960, 540))
    d = ImageDraw.Draw(im)
    for side in ("far", "near"):
        leg(d, p[side], p["open"], side == "near")
    palm(im, d, p)
    sleeve(im, d, p["far"])
    coat(im, d, p)
    arm(im, d, p["near"], 179, True)
    im.alpha_composite(expression(p), off(p["chin"], -64, -70))
    return im


def row(p):
    return {**record(p), "frame": p["frame"], "gaze": p["gaze"]}


def export(root):
    for v in ("B", "C"):
        name = "wave" + v
        folder = root / name
        folder.mkdir(parents=True, exist_ok=True)
        with (HERE / (name + ".csv")).open("w", newline="") as fh:
            for f in range(90):
                p = state(v, f)
                data = row(p)
                if not f:
                    writer = csv.DictWriter(fh, fieldnames=data, lineterminator="\n")
                    writer.writeheader()
                writer.writerow(data)
                draw(p).save(folder / f"{f:03}.png", compress_level=2)


if __name__ == "__main__":
    export(Path(sys.argv[1]))
