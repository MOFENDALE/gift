from PIL import Image

from .features import CHEEK, DROP, EXPRESS, EYES, LIDS, MOUTH, NOSE, STUD
from .thread import (
    BACK,
    BETWEEN,
    DOWN,
    EDGE,
    FRONT,
    HALF,
    KNOT,
    PIN,
    PLAIT,
    REAR,
    SIDE,
    THREE,
)

INK = {
    "k": "180f21",
    "b": "271b30",
    "p": "37283e",
    "u": "514058",
    "s": "736081",
    "w": "967785",
    "a": "633940",
    "x": "a75c52",
    "d": "da896d",
    "h": "f2af86",
    "l": "ffd1a3",
    "L": "ffe1b3",
    "c": "753638",
    "g": "c06a32",
    "y": "ffb744",
    "f": "fff3a4",
    "r": "ff6550",
    "m": "b12d3b",
    "t": "19424a",
    "v": "249584",
    "e": "bdffe1",
    "j": "52d7ba",
    "W": "fff5d6",
    "I": "412031",
    "i": "894031",
    "o": "db6654",
    "n": "f79878",
    "F": "ffe5cd",
}
COLORS = {key: (*bytes.fromhex(rgb), 255) for key, rgb in INK.items()}


TOP = {23: 39, 33: 25, 35: 23, 41: 14, 47: 7}


def stamp(im, x, y, patch):
    for j, line in enumerate(patch.strip().replace("/", "\n").splitlines()):
        for i, ink in enumerate(line):
            if ink != ".":
                im.putpixel((x + i, y + j), COLORS[ink])


# 颅稿、髻、耳珠、近远眼、鼻尖、唇左缘（皆以 35 格定位）。
ANGLES = {
    "front": (FRONT, 37, 35, 38, 51, 47, 45),
    "half": (HALF, 34, 36, 40, 54, 50, 48),
    "three": (THREE, 31, 39, 43, 56, 54, 51),
    "between": (BETWEEN, 29, 40, 46, 59, 58, 54),
    "side": (SIDE, 27, 41, 50, 0, 59, 55),
    "down": (DOWN, 30, 38, 43, 55, 53, 51),
    "back": (BACK, 38, 34, 0, 0, 0, 0),
}


# edge 只作转面中间稿，不进入七向静态板。
POSES = {**ANGLES, "edge": (EDGE, 28, 41, 48, 0, 59, 54)}


def head(view="three", mood="calm", size=35, blink=0, gaze=0, swing=0):
    template, bun, stud, near, far, nose, lip = POSES[view]
    im = Image.new("RGBA", (96, 96))

    def x(n):
        return 48 + round((n - 48) * size / 35)

    def y(n):
        return 70 + round((n - 70) * size / 35)

    def base(left, top, patch):
        rows = patch.strip().replace("/", "\n").splitlines()
        w, h = max(map(len, rows)), len(rows)
        layer = Image.new("RGBA", (w, h))
        stamp(layer, 0, 0, patch)
        start = TOP[size] if top == 23 else y(top)
        shape = x(left + w) - x(left), y(top + h) - start
        im.alpha_composite(layer.resize(shape, Image.Resampling.NEAREST), (x(left), start))

    base(bun, 23, KNOT)
    base(bun + 8, 33, PLAIT)
    base(32, 35, template)
    if view == "back":
        base(48, 32, REAR)
    elif size in (23, 47):
        stamp(im, x(bun - 5), y(32), PIN[size])
    else:
        base(bun - 5, 32, PIN[35])
    down = view == "down"
    swing = round(swing) - int(view == "edge")  # 耳根先转，坠珠晚一格。

    def jewel(cx, cy, pattern):
        stamp(im, cx - max(map(len, pattern.split("/"))) // 2, cy, pattern)

    for ear in [stud, 62] if view in ("front", "back") else [stud]:
        ex, ey = x(ear), 58 - 2 * down
        jewel(ex, y(ey), STUD[size])
        start, stop = y(ey + 2), y(ey + 6)
        prev = ex
        for n in range(start, stop):
            tip = ex + round(swing * (n - start) / (stop - start))
            stamp(im, min(prev, tip), n, "yg"[n % 2] * (1 + abs(tip - prev)))
            prev = tip
        stamp(im, min(prev, ex + swing), stop - 1, "g" * (1 + abs(ex + swing - prev)))
        jewel(ex + swing, stop, DROP[size])
    if view == "back":
        return im

    def eye(pos, second):
        reverse = second and view == "front"
        small = int(second and not reverse)
        brow, socket, iris, offset = EYES[size][small]
        left = x(pos)
        tilt = down * (2 + second)
        top = y(53 + tilt)
        width = max(map(len, socket.split("/")))
        thin = second and view == "between"
        if thin:
            left = x(62) - width

        def dot(i, j, key):
            if thin and left + i < x(59):
                return
            px = left + (width - 1 - i if reverse else i)
            if key != "." and im.getpixel((px, j))[3]:
                im.putpixel((px, j), COLORS[key])

        raised = mood in ("surprise", "laugh") or (mood == "curious" and not second)
        for j, row in enumerate(brow.split("/")):
            for i, ink in enumerate(row):
                move = (mood == "focus") * int(i >= width // 2) - raised
                dot(i + 1 - small, y(50 + tilt) + j + move, ink)
        if size == 35 and mood in EXPRESS:
            socket = EXPRESS[mood][small]
        phase = 2 if mood in ("closed", "laugh") else blink
        if phase:
            socket = LIDS[size][small][2 if mood == "laugh" else phase - 1]
            top += 1 if phase == 1 or mood == "laugh" else 2
        pupil = iris.split("/")
        if view == "front":
            offset = (width - len(pupil[0]) + 1) // 2
        if view == "half" and not second:
            offset -= 1
        if thin:
            stamp(im, x(59), y(50) - raised, "aa/x" if size > 23 else "a")
        lower = down or gaze == 2 or (mood == "warm" and gaze == 0)
        if size == 35 and mood in ("warm", "smile", "focus") and not small:
            offset -= 1
        if gaze in (-1, 1):
            offset += -gaze if reverse else gaze
        if thin:
            offset = width - 3 + int(gaze == 1)
        for j, line in enumerate(socket.split("/")):
            for i, key in enumerate(line):
                if key == "W":
                    iy = j - 2
                    ix = i - offset
                    if lower and j == 2 and not phase:
                        key = "I" if 0 <= ix < 3 else "h"
                    elif 0 <= iy < len(pupil) and 0 <= ix < len(pupil[iy]):
                        key = pupil[iy][ix]
                        if phase or (gaze == 1 and not reverse and key == "W"):
                            key = "I"
                        elif lower:
                            key = "F" if iy == ix == 1 and size > 23 else "I"
                if thin:
                    # 远眦让一粒给颧侧肤色，瞳光改赭，不在外轮廓上留白。
                    if i == width - 1:
                        continue
                    if key in ("W", "F", "L"):
                        key = "d"
                dot(i, top + j, key)
        if second and not reverse and not thin and not down and size > 23:
            dot(width - 3, y(59), "n")
            dot(width - 2, y(59), "n")
        if not small:
            for j, row in enumerate(CHEEK[size].split("/")):
                for i, ink in enumerate(row):
                    dot(i + 1, y(58 + tilt) + j, ink)
            if mood in ("warm", "smile", "laugh"):
                dot(2, y(59 + tilt), "n")
                dot(3, y(59 + tilt), "o")

    eye(near, False)
    if far:
        eye(far, True)
    elif view == "edge":
        # 远眦从鼻梁后只露一线，半眨与全闭继续收短。
        slit = 2 if mood in ("closed", "laugh") else blink
        stamp(im, x(60), y(54), ("a/I/i", "./a/i", "./a")[slit])
    if view in ("between", "edge", "side"):
        stamp(im, x(nose), y(58), "L/.h/.d" if size > 23 else "L")
    else:
        stamp(im, x(nose), y(57 + down * 2), NOSE[size])
    stamp(im, x(lip) - int(view == "side" and size < 41), y(63 + down), MOUTH[mood][size])
    return im
