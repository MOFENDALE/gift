"""沈阿婆：认了一会儿，招一次手，等小狮走过来再俯身回礼。只读旧版画纸。"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "v28/elder"))
from cloth import Paper, stage
from countenance import CLOSE, DISTANT, LIPS, portrait
from dress import SKIRT, fabric, far_leg, near_leg, trousers
from motion28 import key, pose, solve
from stitch import arm, tube

# 眼神往门外低处，收远眼白，嘴角先松、颊面才抬。
CLOSE.update(
    meet="...ZYXXXXY/.YXIIIIIIXY/XIIIIILLLUY/XILIIILZUY/.YIIILZYZZ/..ZYYZZZ/.....ZZZ",
    warm="....ZZZZZ/..YXXXXXXY/.XIIIIIILXY/XILIIILLZ..Z/.YIIIYYZ.Z/..ZZZZZ",
    glow="...ZZZZZ/..YXXXXXZY/.XIIIIIIXY/.YIIILZYYZ/..ZZYYZZZ/......ZZ",
)
DISTANT.update(
    meet="..YYX/YIIIX/XLIIY/XIIIZ/.YjZ/..Z",
    warm="..ZZZ/.YXXY/YIIIL/XIIIZ/.YYZ",
    glow="..ZZZ/.YXY/YIIIX/XIIY/.YZ",
)
LIPS.update(
    fond=".........Z/.ZZ....ZjY/..YjjjjY/...ZooZ/....W",
    round="...ZYZ/..YjXjZ/..YIojZ/...YoZ/....W",
    smile="Z.......YZ/.YjYYYjjZ/..YjXXoY/...ZooZ/....WW",
)

# 收指从小指起，食指晚一拍，拇丘在外。不要把整掌折成小拳。
CURL = [
    """
......YY
...YY.YVY
..YUVYYUY
..YUVZVUY
.YYUVYUVYY
YUVYUYUVYVY
YUVZUUUVYUY
.YVZUVUVZUY
.YUVVUUVUUY..YY
.YVVUUUUUVY.YVY
.YUVZZUUVUYYUUY
.YVUUUZZUVZUVUY
.YVUVUUUZUUUUY
..YVUUZUUUVVUY
..YUUUUZUVVUY
...YZUUVUVUY
....YUUUUZY
....YVUUUZY
....YVUUUUY
.....YUUVUY
.....YUUUY""",
    """
........YY
.....YYYVVY
....YUVYUVY
...YUVZYUVY
..YUYVYUVZY
..YUUZVVVY
.YVUVZUVUY
.YUZZUVUUVY..YY
.YVUZUUVUUY.YVY
.YVUZZUUVUYYUUY
.YUVUUZZUVZUVUY
.YVUVUUUZUUUUY
..YVUUZUUUVVUY
..YUUUUZUVVUY
...YZUUVUVUY
....YUUUUZY
....YVUUUZY
....YVUUUUY
.....YUUVUY
.....YUUUY""",
    """
.........YYY
......YYYVVUY
....YYUVYYUUY
...YVYUVZZYY
..YUUZVVVVY
..YUZUZZVUY
..YVZUVVUVY..YY
.YUVUUUVUUY.YVY
.YVUZZUUVUYYUUY
.YUVUUZZUVZUVUY
.YVUVUUUZUUUUY
..YVUUZUUUVVUY
..YUUUUZUVVUY
...YZUUVUVUY
....YUUUUZY
....YVUUUZY
....YVUUUUY
.....YUUVUY
.....YUUUY""",
]


def draw(f):
    # 保留开门足印。把两次频密招呼换成一次长弧，第二拍让给望向来客。
    t = (
        key(f, [(0, 0), (107, 107), (113, 111), (127, 119), (144, 128), (149, 131)])[0]
        if 107 < f < 145
        else f
    )

    r = pose(t)
    r["frame"] = f
    if 135 < f < 145:
        target = pose(145)
        for k, v in r.items():
            if k != "frame" and type(v) == int:
                r[k] = round(v + (target[k] - v) * (f - 135) / 10)
    if 24 <= f <= 72:
        assert r["wristX"] == r["edge"] + 11 and r["wristY"] == 264
    if f >= 65:
        nod, look, settle = key(
            f,
            [
                (65, 0, 0, 0),
                (72, 5, -2, 1),
                (85, 3, -2, 1),
                (92, 2, 0, 1),
                (107, 5, 0, 2),
                (126, 0, -2, 1),
                (143, 6, 0, 2),
                (157, 6, -3, 2),
                (173, 2, 0, 1),
                (184, -7, 3, 0),
                (194, -2, 0, 1),
                (201, 1, -1, 2),
                (209, 2, -1, 1),
            ],
        )
        r["headX"] += look
        r["tilt"] += nod
        r["headY"] += settle
        r["nearShoulderY"] += settle
        r["nearWristY"] += settle
        r["nearElbowY"] += settle
    r["knot"], r["swing"] = key(t, SKIRT)
    p = Paper()
    trousers(p, r, "far", far_leg)
    trousers(p, r, "near", near_leg)
    if 102 <= f <= 153:
        lift, reach = key(
            f,
            [
                (102, 0, 0),
                (109, 7, 4),
                (115, 7, 4),
                (127, 10, 9),
                (132, 10, 8),
                (140, 6, 3),
                (146, 4, 2),
                (153, 0, 0),
            ],
        )
        r["shoulderY"] += round(lift * 0.32)
        r["wristX"] += reach
        r["wristY"] += lift
        s = r["shoulderX"], r["shoulderY"]
        w = r["wristX"], r["wristY"]
        e = solve(s, w)
        r["elbowX"], r["elbowY"] = e
    if 109 <= f <= 146:

        def local(q):
            return q[0] - r["hip"] + 120, q[1] - 152

        x, y = local(w)
        i = key(
            f, [(109, 0), (116, 0), (121, 1), (126, 2), (130, 2), (137, 1), (143, 0)]
        )[0]
        glyph = CURL[i].strip().splitlines()
        for j, line in enumerate(glyph):
            p.dots(
                x - 8 + round((j - len(glyph) + 3) * 0.13), y - len(glyph) + 3 + j, line
            )
        tube(p, local(s), local(e), False, True)
        tube(p, local(e), local(w), False, False)
        u, v = local(e)
        p.dots(
            u + 2,
            v - 4,
            "ddeedcba/dddddcba/ddcccba/cccbbba/bbbbacc/aaabcddc/.abcddc/..bccc/..bcc/...b",
        )
    else:
        arm(p, t, r, False)
    fabric(p, r)
    arm(p, t, r, True)
    face = portrait(
        f
        if f < 110 or f > 145
        else key(
            f, [(110, 110), (119, 116), (124, 120), (131, 122), (138, 124), (145, 125)]
        )[0],
        r,
    )
    p.im.paste(face, (r["headX"] - r["hip"] + 11, r["headY"] - 206), face)
    a = stage(r)
    a.alpha_composite(p.im, (r["hip"] - 120, 152))
    assert a.size == (960, 540)
    for part in ["near", "far"]:
        if r[part + "Lift"] == 0:
            assert p.im.getpixel((r[part + "X"] - r["hip"] + 120, r[part + "Y"] - 152))[
                3
            ]
    return a


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve() / "elder"
    assert not folder.is_relative_to(root.parents[2])
    folder.mkdir(exist_ok=True)
    preview = Image.new("RGB", (4 * 438, 4 * 476), "#283249")
    d = ImageDraw.Draw(preview)
    keys = [22, 48, 69, 76, 83, 88, 103, 110, 117, 122, 128, 140, 148, 164, 184, 205]
    for f in range(210):
        a = draw(f)
        a.save(folder / f"{f:03}.png", compress_level=2)
        if f in keys:
            i = keys.index(f)
            x = i % 4 * 438
            y = i // 4 * 476
            p = a.crop((442, 156, 681, 403)).resize((438, 476), 0)
            preview.paste(p, (x, y), p)
            d.text(
                (x + 9, y + 8),
                f"F{f:03}",
                font=ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 22),
            )
    preview.save(root / "elder.png")
