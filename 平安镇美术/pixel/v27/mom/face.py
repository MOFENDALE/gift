"""沿用海棠簪与绾发画稿；脸上重新布点，不缩放旧成片。坐标 x48，B 颏底 y59。"""

from functools import lru_cache

from PIL import Image
from portrait import COLORS, KNOT, PIN, PLAIT, POSES, REAR, stamp
from portrait.features import DROP, LIDS, MOUTH, STUD

# 颅高、髻高、肩、腰、坐胯、罩袄下沿、横向余量
CUT = {
    "A": (41, 14, 69, 111, 134, 171, 1.03),
    "B": (45, 15, 73, 116, 138, 174, 1.10),
    "C": (50, 15, 78, 121, 142, 177, 1.16),
}


# 斜向间插：跨过面中线的髻、额发与耳，分开换位。
EXTRA = {
    "bias": ("front", 36, 35),
    "oblique": ("half", 33, 37),
    "rear": ("side", 31, 46),
}


@lru_cache(None)
def ground(view, left=False):
    source, bun, _ear = EXTRA.get(view, (view, None, None))
    code = POSES[source][0]
    bun = bun or POSES[source][1]
    im = Image.new("RGBA", (96, 86))

    def layer(x, y, code, high=None):
        rows = code.strip().replace("/", "\n").splitlines()
        a = Image.new("RGBA", (max(map(len, rows)), len(rows)))
        stamp(a, 0, 0, code)
        im.alpha_composite(
            a.resize((round(a.width * 9 / 7), high or round(a.height * 9 / 7)), 0),
            (round((x - 48) * 9 / 7) + 48, y),
        )

    layer(bun, 0, KNOT, 19)
    layer(bun + 8, 12, PLAIT)
    layer(32, 15, code)
    if view == "back":
        layer(48, 11, REAR)
    elif left:
        # 转往画左时仍在同侧的金簪逐渐缩入髻后，不能把簪花镜翻到另一边。
        cap = Image.new("RGBA", (96, 36))
        distance = {"bias": 1, "half": 2, "oblique": 4, "three": 5, "down": 6}[view]
        stamp(cap, 27 - distance, 10, PIN[47])
        im.alpha_composite(cap.transpose(0))
    else:
        stamp(im, round((bun - 53) * 9 / 7) + 48, 10, PIN[47])
    if view == "bias":
        stamp(
            im,
            44,
            23,
            "bbbbppppuk/bbpbbbppppka/bbaaabbpppppk/axhhllxakbbppk/hhllllllxakbbpk/llllllllllhakbbk/llllllllllllhakk",
        )
        stamp(
            im,
            35,
            47,
            "kbax/kbbka/bkbka/bkbkk/kbkbk/pkbbk/pkbbk/bkbk/k.kbk/...kbk/...kbk/....kk/....bk",
        )
    if view == "oblique":
        stamp(
            im,
            31,
            30,
            "kkbppbk/kbppbka/bpbkkad/pbkbkadh/bkbpkadh/kbbpkadh/bbkbkadh/bakbkadh/ahkbkadh/dhkbkadh/hdkkkadh/hxkbkadh/axkbkadd/kbkbkadd/kbkbkadd/kbkbkkad/kbkbkkad/kbkbbkad/kbkbbka/kbkbbka/kbkbpkk/kbkbpk/kbkbpk/pbkkbk/pbk.kbk",
        )
        stamp(
            im,
            60,
            35,
            "lhdak/lhhda/lhhhd/lhhhd/lhhhd/lhhhd/lhhhd/lhhhd/lhhhd/lhhhd/lhhhd/lhhda/hhhda/hhda/hhdak",
        )
    if view == "rear":
        im.paste((0, 0, 0, 0), (48, 18, 96, 78))
        im.paste((0, 0, 0, 0), (32, 37, 48, 62))
        layer(32, 15, POSES["back"][0])
        im.paste((0, 0, 0, 0), (55, 30, 90, 78))
        for y, r in enumerate(
            [
                65,
                65,
                65,
                65,
                65,
                65,
                65,
                64,
                64,
                64,
                64,
                64,
                64,
                63,
                63,
                63,
                62,
                62,
                62,
                61,
                60,
                60,
                59,
                58,
                57,
                55,
                53,
                51,
            ],
            30,
        ):
            stamp(im, 47, y, "bbpppkka" + "d" * (r - 55) + "a")
        stamp(
            im,
            44,
            36,
            "bbbak/bbaah" + "/bakad/kaxhhd/kahhhx/kadhdx/kaxadx/kbxhxa/bbaaxa/kbkaa",
        )
        stamp(
            im,
            53,
            33,
            "bbppk/bbpk/kbk/bbk/bbk/bpk/bpk/bpk/bpk/bpk/bbk/kbk/kbk/kbk/.kbk/.kbk/.kbk/.kbk/..kbk/..kbk/..kbk/..kbk/..kbk/..kbk/...kbk/...kbk/....kk",
        )
        stamp(
            im,
            50,
            28,
            "ppppppppbbbk/pppppppppbbbk/ppppbbppppbbbk/ppbbbpbppppbbbk/bbbbpbbbbpppbbk/bbbkppkkbbbbbbk/bbkbpppbkkkbbbk/bkbpppbkadhhakk/kbppbbkahhhhdak/bpbbbkaxdhhhdak/bbbbkaaddhhhaak/bbbkakaddhhhaak/bbkakxdddhhhaak/bkkakxdddhhhaak/kbakbxdddhhhda/kbpkaxxdddddda/bbpkbaxddddda/bbpkbaxdddda/bbpkbaaxdda/bbpkbaaxda/bbpkbbaxa/bbpkbbka/bbpkbbk/bppkkbk/bppkkbk/bppkkkbk",
        )
        stamp(im, 62, 38, "ax/ak/ax/hx")
    return im


# 左眼角、右眼角、鼻、唇、下颌心。斜角无高光的细缝退到鼻梁后面。
MARKS = {
    "front": (35, 51, 48, 45, 48),
    "bias": (36, 52, 50, 46, 49),
    "half": (38, 54, 51, 48, 51),
    "oblique": (40, 56, 53, 50, 53),
    "three": (41, 57, 55, 52, 55),
    "down": (41, 56, 54, 51, 54),
    "between": (45, 60, 61, 56, 57),
    "edge": (48, 62, 63, 57, 58),
    "side": (50, 0, 64, 58, 59),
}


def eyes(a, left, y, far, mood, blink, gaze, mirror=False):
    cx = left + int(not far)
    up = int(mood in ("surprise", "laugh") or mood == "curious" and not far)
    brow = "...xaax/.aa..dx/x" if far else "...xaaax/.aa...dxax/x........d"
    if mood == "focus":
        brow = "...xaa/.ax/d" if far else "..axaax/ax...dax/.......dx"

    def paint(x, py, dots):
        if mirror:
            rows = dots.split("/")
            dots = "/".join(row.ljust(11, ".")[::-1] for row in rows)
            x = left - (x - left)
        stamp(a, x, py, dots)

    paint(cx, y - 4 - up, brow)
    slit = blink if mood not in ("closed", "laugh") else 2
    if slit:
        paint(
            left,
            y + int(slit == 2) + 1,
            LIDS[41][far][2 if mood == "laugh" else slit - 1],
        )
        return
    near = "....xxxa/abkkkkkkax/.akWWWWWWWx/..dWWWWWWL/...hWWWWL/....hdxd"
    small = "...xax/..akkkkb/.aWWWWWx/.LWWWWWh/..LWWWd/....dh"
    if mood in ("warm", "smile"):
        near = "...xxxa/abkkkkkkax/.akWWWWWWax/..dWWWWWWL/...hxxdd"
        small = "...xax/..akkkkb/.aWWWWWx/.LWWWWd/..hxxd"
    if mood == "surprise":
        near = "....xxxa/.bkkkkkkax/akWWWWWWWka/.xWWWWWWWWL/..hWWWWWWL/....hxxx"
    off = (3 if far else 4) + (0 if gaze == 2 else gaze) * (-1 if mirror else 1)
    low = gaze == 2 or mood == "warm" and not gaze
    pupil = ("aIII", "kFWk", "kiik") if low else ("kkWk", "kIIk", "kiiI")
    for j, row in enumerate((small if far else near).split("/")):
        line = ""
        for i, key in enumerate(row):
            if key == "W" and 0 <= i - off < 4:
                key = pupil[j - 2][i - off]
            line += key
        paint(left, y + j, line)


def ear(a, x, y, swing):
    stamp(a, x - 2, y, STUD[47])
    prev = x
    for i in range(4):
        end = x + round(swing * (i + 1) / 4)
        stamp(a, min(prev, end), y + 4 + i, "yg"[i % 2] * (abs(end - prev) + 1))
        prev = end
    stamp(a, prev - 2, y + 8, DROP[47])


def jaw(a, v, c):
    # 颧肉收进柔颏：由颊最宽处逐行错开，不让嘴角越过颊线。
    profile = v in ("side", "edge", "between")
    curve = {
        "front": (62, 61, 61, 60, 59, 58, 57, 56, 55, 54, 52, 50),
        "bias": (63, 62, 62, 61, 60, 59, 58, 57, 56, 55, 53, 51),
        "half": (63, 63, 62, 62, 61, 60, 59, 58, 57, 56, 55, 53),
        "oblique": (64, 64, 64, 63, 63, 62, 61, 60, 59, 58, 57, 55),
        "three": (66, 65, 65, 64, 64, 63, 62, 61, 60, 59, 58, 57),
        "down": (65, 65, 64, 64, 63, 63, 62, 61, 60, 59, 58, 56),
    }
    if not profile:
        for i, r in enumerate(curve[v]):
            y = 48 + i
            for x in range(r + 1, 69):
                if a.getpixel((x, y)) in [COLORS[m] for m in "dhaxl"] or v in (
                    "oblique",
                    "three",
                    "down",
                ):
                    a.putpixel((x, y), (0, 0, 0, 0))
            line = (
                "llhha"
                if i < 2
                else "hhhda"
                if i < 10
                else "dddaa"
                if i == 10
                else "aaaaa"
            )
            stamp(a, r - 4, y, line)
    if profile:
        stamp(a, 62, 47, "ha/ha/ha/ha/xa/ha/ha")
    l = {
        "front": 39,
        "bias": 39,
        "half": 40,
        "oblique": 41,
        "three": 42,
        "down": 42,
        "between": 43,
        "edge": 44,
        "side": 45,
    }[v]
    for i in range(6):
        x = round(l + (c - 2 - l) * [0, 0.1, 0.25, 0.45, 0.68, 1][i])
        y = 54 + i
        if i == 5:
            line = "a" * (5 + int(profile))
            x = c - 2
        else:
            line = (
                "axdd" + "h" * max(0, c - x - 4)
                if i < 4
                else "aadd" + "d" * max(0, c - x - 4)
            )
        for p in range(l - 2, x):
            if a.getpixel((p, y)) not in (COLORS["k"], COLORS["p"]):
                a.putpixel((p, y), (0, 0, 0, 0))
        stamp(a, x, y, line)


@lru_cache(256)
def portrait(view, mood, blink, gaze, swing, lock):
    left = view.startswith("left-")
    view = view.removeprefix("left-")
    a = ground(view, left).copy()
    down = view == "down"
    profile = view in ("between", "edge", "side")
    if view not in ("back", "rear"):
        x, r, n, m, c = MARKS[view]
        y = 37 + 3 * down
        jaw(a, view, c)
        eyes(a, x, y, 0, mood, blink, gaze)
        if view in ("front", "bias", "half"):
            eyes(a, r, y, 0, mood, blink, gaze, True)
        elif not profile:
            eyes(a, r, y + down, 1, mood, blink, gaze)
        elif r:
            shut = blink or mood in ("closed", "laugh")
            stamp(a, r, 34, "..ax/.x" if view == "between" else "x")
            stamp(
                a,
                r,
                38,
                "..ak/.WkI/.xii/..d"
                if not shut and view == "between"
                else ".ak/.i"
                if not shut
                else "ax",
            )
        stamp(a, x + 1, y + 6, "..ddhhd/.hnnonnh/ddhnhd")
        if not profile:
            stamp(a, min(r + 2, 61), y + 6 + down, "hnn/nh")
        if profile:
            stamp(a, n - 1, 43, ".L/.LL/.hL/.xd")
        else:
            stamp(
                a,
                n,
                43 + 2 * down,
                ".L/.L/.LL/..Ld/..Lx/.dx"
                if view not in ("front", "bias")
                else "L/L/L/.L/.Ld/dx",
            )
        mouth = MOUTH[mood][41 if profile else 47]
        if profile:
            width = 63 - m
            mouth = "/".join(s[:width] for s in mouth.split("/"))
        stamp(a, m, 50 + 2 * down - int(mood == "laugh"), mouth)
    if lock:
        for y in range(54, 70):
            piece = a.crop((22, y, 41, y + 1))
            a.paste((0, 0, 0, 0), (22, y, 41, y + 1))
            a.alpha_composite(piece, (22 + round(lock * (y - 53) / 7), y))
    stud = EXTRA[view][2] if view in EXTRA else POSES[view][2]
    ear(a, round(48 + (stud - 48) * 9 / 7), 44 - 3 * down, swing)
    if view in ("front", "back", "bias"):
        ear(a, 66, 44, swing)
    if view == "half":
        stamp(a, 65, 45, "gy/cg/gg/gg/gc/gg/gc/gg/tv/tj/te/tt")
    return a


def face(style, view, mood, blink, gaze, swing, nod, lock):
    n, h = CUT[style][:2]
    a = portrait(view, mood, blink, gaze, swing, lock)
    if style != "B":
        w = 2 * round(48 * n / 45)
        im = Image.new("RGBA", (120, 86))
        im.paste(a.crop((0, 0, 96, 15)).resize((w, h), 0), (60 - w // 2, 0))
        im.paste(
            a.crop((0, 15, 96, 78)).resize((w, round(63 * n / 45)), 0), (60 - w // 2, h)
        )
        a = im
        if view == "three" and mood == "calm" and not blink:
            if style == "A":
                stamp(a, 54, 35, "abkkkkkax/.akWkkWkW/..dWkIIkL/...hkiiI/....hdd")
                stamp(a, 69, 35, ".akkkkb/aWWkWkx/LWWkIih/.hWiix")
                stamp(a, 63, 46, "hhnmnoh/xcccccx/.hoonF")
            else:
                stamp(
                    a,
                    53,
                    40,
                    "abkkkkkkkax/.akWWkkWkW/..dWWkIIkW/..hWWkiiIW/...hWiiiW/....hddd",
                )
                stamp(a, 71, 40, "..akkkkb/.aWWkkWk/.LWWkIIk/..WkiiIh/...hxd")
    if nod:
        a = a.rotate(-nod, center=(a.width // 2, n + h - 4))
    return a
