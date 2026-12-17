"""阿禾 · 颈点对齐的正、斜、侧原画。坐标都是终稿像素。"""

from PIL import Image, ImageDraw

from .palette import PAL, PLUM, stamp

CHIN = {"A": 70, "B": 79, "C": 67}
MOODS = ("rest", "curious", "focus", "surprise", "shy", "warm", "happy", "laugh")


class Pen:
    def __init__(self, im, x=0, y=0):
        self.d = ImageDraw.Draw(im)
        self.im = im
        self.x = x
        self.y = y

    def pts(self, p):
        return [(self.x + x, self.y + y) for x, y in zip(p[::2], p[1::2])]

    def fill(self, c, *p):
        self.d.polygon(self.pts(p), PAL[c])

    def line(self, c, *p):
        self.d.line(self.pts(p), PAL[c])

    def dot(self, x, y, s):
        stamp(self.im, self.x + x, self.y + y, s)

    def oval(self, c, x, y, w, h):
        self.d.ellipse(
            (self.x + x, self.y + y, self.x + x + w - 1, self.y + y + h - 1), PAL[c]
        )


def bun(im, x, y, w, far, style):
    p = Pen(im, x - w // 2, y)
    q = p.fill
    r = w - 1
    m = w // 2
    p.oval("k", 0, 0, w, w - 1)
    p.oval("b", 1, 1, w - 2, w - 4)
    p.oval("p", 2, 1, w - 5, m + 2)
    q("b", 1, m, 3, m - 3, m, 2, r - 3, 2, m + 1, 4, 3, m + 3)
    q("u", 1, m - 1, 3, 4, m, 1, m + 2, 1, 6, 4, 4, 7)
    p.line("k", 3, r - 4, 6, m + 1, m + 4, m - 3, r - 2, m - 3)
    p.line("u", 4, m + 3, m + 1, m - 2, r - 4, 4)
    p.line("p", m, m + 5, m + 4, m + 1, r - 1, m - 1)
    p.dot(3, 4, "..s/.su/us")
    p.line("a", 1, m + 3, 4, m + 6, r - 2, m + 4)
    if style == "C":
        p.dot(1, 7, "...yf/..yf./.g/...ss")
    if far:
        p.dot(m + 1, m + 2, "..rr/qmccra/.yfym/a.fy")


def eye(p, x, y, w, h, mood, gaze, up, blink, far, style, brow_mood):
    # 远眼入侧时从外眦向内掩，绝不等比缩放整张脸。
    if w < 2:
        return
    brow = {
        "curious": -1 if far else -2,
        "focus": 1,
        "surprise": -2,
        "shy": -1,
        "warm": 0,
        "happy": -1,
    }.get(brow_mood, 0)
    j = y - 4 + brow
    if w >= 4:
        if brow_mood == "shy":
            p.line("X", x, j + (0 if far else 2), x + w - 1, j + (2 if far else 0))
        elif brow_mood == "focus":
            p.line("X", x, j + int(far), x + w - 1, j + int(not far))
        else:
            p.line("X", x, j + 1, x + w // 3, j, x + w - 2, j, x + w - 1, j + 1)
    if mood == "laugh" or blink == 3:
        n = y + h // 2
        if mood == "laugh":
            p.line("k", x, n + 1, x + w // 3, n - 1, x + w - 3, n - 1, x + w - 1, n + 1)
            p.line("b", x + 2, n, x + w - 3, n)
        else:
            p.line("b", x, n, x + w // 2, n + 1, x + w - 1, n)
        return
    top = y + int(mood in ("shy", "focus")) - int(mood in ("surprise", "curious"))
    base = y + h - 1 - int(mood in ("warm", "happy", "shy"))
    top += round((base - top) * (0.0, 0.32, 0.72)[blink])
    p.oval("L", x, top, w, base - top + 1)
    iw = min(w, max(4, h - 1 + (style == "B")))
    a = x + min(w - iw, max(0, round((w - iw) * 0.55 + gaze * 0.83)))
    lo = base - max(0, up)
    hi = top + max(0, -up - int(blink > 0))
    if lo >= max(top, hi):
        p.oval("b", a, max(top, hi), iw, lo - max(top, hi) + 1)
        p.line("k", a + iw // 2, max(top, hi), a + iw // 2, max(top, hi, lo - 2))
        if lo - top >= 3 and iw >= 4:
            p.line("X", a + 1, lo - 1, a + iw - 2, lo - 1)
            p.line("g", a + iw // 2, lo - 1, a + iw - 2, lo - 2)
            if style != "A":
                p.line("y", a + iw // 2, lo - 1, a + iw - 2, lo - 1)
            p.dot(a + 1, max(hi, top) + 1, "00/0" if iw > 6 else "0")
            if style == "C":
                p.dot(a + iw - 2, lo - 2, "L")
    p.line("k", x, top + 1, x + min(2, w // 3), top, x + w - 2, top, x + w - 1, top + 1)
    if style == "B" and lo - top >= 5 and iw >= 6:
        p.dot(a + 1, top + 1, "00/00")
        p.dot(a + iw - 2, lo - 2, "W")
    if style == "C" and w >= 5:
        p.line("k", x, top + 1, x + w - 2, top + 1)
        if lo - top > 4:
            p.dot(a + 1, top + 2, "00/0")
    if w > 5:
        start = x + w - 1 if far else x
        p.line("b", start, top + 2, start, top)
        p.line(
            "k",
            start + (1 if far else -1),
            top,
            start,
            top + 1,
            start + (0 if far else 1),
            top + 1,
        )
        if style != "B":
            p.line("Y", start, base - 1, start + (-2 if far else 2), base)


def head(
    style="B",
    yaw=4,
    mood="rest",
    gaze=0,
    up=0,
    blink=0,
    swing=0,
    tilt=0,
    *,
    to=None,
    mix=0.0,
):
    """128×128 RGBA。yaw 从正面 0 到右侧 8；眼、簪和俯仰不改变颈锚。"""
    # 眉先松、眼随后、口型最后落下，过渡不做透明叠化。
    if to is not None and (to not in MOODS or not 0 <= mix <= 1):
        raise ValueError((to, mix))
    brow = to if to and mix >= 0.23 else mood
    lips = to if to and mix >= 0.72 else mood
    if to and mix >= 0.46:
        mood = to
    if style not in CHIN or mood not in MOODS or not 0 <= yaw <= 8:
        raise ValueError((style, yaw, mood))
    t = round(yaw)
    chin = CHIN[style]
    B = style == "B"
    C = style == "C"
    im = Image.new("RGBA", (128, 128))
    p = Pen(im, 64, chin)
    q = p.fill
    # 户外逆光一侧拖长发脚；髻向耳后退，并由发冠吃进远髻。
    R = {"A": 22, "B": 25, "C": 21}[style]
    r = R - 2 - (1 if B else 0)
    h = {"A": 42, "B": 50, "C": 40}[style]
    m = round(t * 1.65)
    hairX = -round(t * 0.42)
    w = 23 if B else (18 if not C else 16)
    bx = -R + 4 + round(t * t * 0.12)
    fx = R - 4 - round(t * t * 0.27)
    if t < 8:
        bun(im, 64 + fx, 23 + max(0, t - 4) * 2, w - 2, True, style)
    p.oval("k", -R + hairX, -h + 1, 2 * R + 1, h - 3)
    p.oval("b", -R + 1 + hairX, -h + 2, 2 * R - 1, h - 6)
    q(
        "k",
        -R + hairX,
        -h // 2,
        -R + 2 + hairX,
        -10,
        -R + 6 + hairX,
        -6,
        -R + 4 + hairX,
        -9,
        -R + 9 + hairX,
        -5,
        -R + 15 + hairX,
        -3,
        4,
        -3,
        2,
        -17,
    )
    bun(im, 64 + bx, 22, w, False, style)
    left = -r + round(m * (1.12 if B else 0.96))
    right = r + min(2, t // 2)
    ch = round(t * 1.9)
    N = right
    eyeY = {"A": -17, "B": -19, "C": -16}[style]
    eh = {"A": 7, "B": 9, "C": 7}[style]
    # 轮廓分颊、鼻、颏；侧相鼻尖超过面缘。
    nose = 1 if t == 8 else 0
    q(
        "X",
        left,
        -26,
        right - 3,
        -26,
        N - 1,
        -20,
        N - 1,
        -13,
        N + nose,
        -10,
        N,
        -8,
        N - 1,
        -5,
        ch + 5,
        -1,
        ch + 2,
        0,
        ch - 4,
        0,
        left + 7,
        -4,
        left + 2,
        -8,
        left,
        -14,
    )
    q(
        "Z",
        left,
        -25,
        N - 4,
        -25,
        N - 2,
        -17,
        N - 1,
        -10,
        N - 2,
        -6,
        ch + 3,
        -1,
        ch - 4,
        -1,
        left + 8,
        -5,
        left + 1,
        -11,
    )
    q(
        "U",
        left + 1,
        -24,
        N - 4,
        -24,
        N - 2,
        -19,
        N - 1,
        -9,
        N - 2,
        -6,
        ch + 4,
        -2,
        ch - 3,
        -1,
        left + 7,
        -6,
        left + 2,
        -11,
    )
    q(
        "V",
        left + 4,
        -21 - int(B) * 4,
        N - 5,
        -23 - int(B) * 4,
        N - 2,
        -19,
        N - 2,
        -12,
        N + nose - 1,
        -10,
        N - 1,
        -8,
        N - 3,
        -5,
        ch + 4,
        -2,
        ch - 3,
        -1,
        left + 9,
        -6,
        left + 4,
        -11,
    )
    if t < 7:
        p.line("W", N - 3, -13, N - 2, -9, N - 4, -6)
    ear = left - 2
    if B:
        # 婴儿肥在颧下聚圆，耳侧留短鬓，不让颊托出方角。
        q(
            "V",
            left + 6,
            -15,
            N - 4,
            -16,
            N - 3,
            -7,
            ch + 5,
            -3,
            ch - 3,
            -2,
            left + 8,
            -6,
        )
    # 瓦青色发帽与梳纹
    top = -h + 2
    a = hairX
    p.oval("p", a - R + 3, top, 2 * R - 6, h // 2 - 1)
    q(
        "p",
        a - R + 2,
        top + h // 4,
        a - R + 7,
        top + 5,
        a + 5,
        top + 1,
        a + R - 6,
        top + 9,
        a + R - 4,
        -23,
        left,
        -21,
        a - R + 2,
        -17,
    )
    q(
        "u",
        a - R + 2,
        top + 15,
        a - R + 9,
        top + 6,
        a + 5,
        top + 2,
        a + 13,
        top + 5,
        a + 4,
        top + 6,
        a - 10,
        top + 12,
    )
    q(
        "b",
        a - R + 1,
        -18,
        a - 1,
        top + 8,
        a + 12,
        top + 4,
        a + R - 3,
        -24,
        a + 10,
        -23,
        left + 2,
        -18,
        a - R + 3,
        -12,
    )
    for i in range(3):
        j = top + 6 + i * 3
        p.line("p", a - R + 5, j + 7, a - 7 + i * 4, j, a + 6, j - 3)
    p.dot(a - 10, top + 7, "....uuss/..usu.uu/.su..s/u...u")
    # 三套不同额发：A偏分，B桃瓣，C细碎交叉挑染
    part = min(N - 6, round(t * 1.32) + (-4 if B else 4))
    q(
        "b",
        left - 4,
        -26,
        part,
        -28,
        part + 1,
        -25,
        left + 6,
        -20,
        left + 1,
        -14,
        left,
        -8,
        left - 3,
        -16,
    )
    q("b", part - 2, -28, N - 4, -27, N - 1, -17, N - 6, -21, part + 2, -23)
    if B:
        q(
            "b",
            left,
            -25,
            part + 3,
            -33,
            part + 10,
            -30,
            N - 3,
            -27,
            N - 3,
            -22,
            part + 12,
            -24,
            part + 14,
            -21,
            part + 4,
            -24,
            part + 2,
            -27,
            part - 3,
            -23,
            left + 6,
            -21,
            left + 11,
            -24,
            left + 2,
            -20,
        )
        q("p", left - 5, -25, part + 2, -35, part - 1, -29, part - 6, -25, left, -21)
        p.line("u", part + 2, -32, part + 6, -29, min(N - 6, part + 12), -27)
    else:
        q("p", left - 4, -22, part, -33, part + 1, -29, part - 7, -23, left, -18)
        q(
            "b",
            left,
            -21,
            part,
            -29,
            part + 2,
            -26,
            part - 6,
            -21,
            part - 3,
            -25,
            left + 4,
            -18,
        )
        p.line("u", left + 2, -24, part - 2, -31)
        if C:
            p.line("s", left + 3, -25, left + 7, -27)
            p.line("p", left + 1, -17, part - 4, -26)
            p.line("X", part, -26, part - 2, -22, part - 5, -20)
            p.line("p", N - 10, -28, N - 4, -23, N - 2, -18)
            p.line("b", left, -15, left + 2, -8, left + 4, -6)
    p.line("k", left - 4, -16, left - 3, -12, left - 2, -11)
    p.dot(ear - 2, -15, "..XX/.XUUX/XVWWU/XWZYU/XUZVU/.XUVU/..XYU/...X")
    p.dot(ear, -8, "gy/yh/.g")
    # 额角分绺，掀开眉梢
    browY = eyeY - 6
    q(
        "V",
        left + 6,
        eyeY - 1,
        left + 9,
        browY + 1,
        min(N - 5, part),
        browY - 2,
        N - 4,
        browY + 1,
        N - 3,
        eyeY + 1,
    )
    if t < 7:
        p.line("b", part, browY - 3, part - 3, browY, part - 6, browY + 1)
        p.line("b", part, browY - 3, part + 3, browY, part + 4, browY)
    if C:
        p.line("p", left - 1, -18, left + 1, -13, left + 1, -9)
    # 梅簪与坠珠
    flower = bx - (3 if t < 5 else 4)
    fy = 22 - chin + w - 8
    p.dot(flower - 5, fy, PLUM)
    p.dot(flower - 6, fy + 6, "..gy./yfgh/y..g/..TJH/..HJ/...T")
    length = 10 if C else 6
    p.line("g", flower - 3, fy + 11, flower - 3 + swing, fy + 11 + length)
    p.dot(flower - 4 + swing, fy + 10 + length, "..g/.JT/HJJ/.T/.g")
    if C:
        # 画屏式岫玉压鬓：横簪三枚珠头，梅芯拴一长一短两挂流苏。
        sx, sy = flower - 8, fy + 1
        p.line("g", sx - 6, sy - 1, flower + 9, sy + 6)
        p.line("h", sx - 5, sy - 2, flower + 8, sy + 4)
        p.dot(sx - 8, sy - 3, "..y/.yhy/gyHfg/.gfg/..g")
        p.dot(sx - 4, sy + 1, "..y/...hf/.yhhfy/.yygy/..g")
        p.dot(sx - 2, sy - 6, "......T/...D.JH/...JJHJ/.TJHJTT/DTHTT/..Ty")
        p.dot(sx + 4, sy - 1, PLUM)
        p.dot(sx, sy + 4, "...fyf/..ghhfg/.Jfygyf/DHJg.g/.TT..y/.f")
        for n, length in [(0, 23), (5, 17)]:
            x = sx + n
            y = sy + 9
            p.line("g", x, y, x + swing, y + length)
            for z in (2, 7, 12):
                xx = x + round(swing * z / length)
                p.dot(xx - 1, y + z, ".f/yhg/.y")
            p.dot(
                x + swing - 1,
                y + length - 2,
                ".y/.f/JHJ/THJ/DJT/.T/.f/.g" if not n else ".g/gfy/yhg/.g",
            )
        p.line("s", part - 10, -30, part - 6, -32, part, -33)
        p.line("p", left, -17, left + 2, -12, left + 1, -7)
        p.line("p", left - 3, -18, left - 3, -7, left - 1, -4)
        p.line("p", left - 3, -6, left - 1, -5)
    if B:
        p.dot(flower - 6, fy, PLUM)
        p.dot(flower + 1, fy + 5, "..J/.JHH/.TJ/.y")
        # 圆刘海压住一点额角，正中两粒绒尖。
        q(
            "b",
            part - 3,
            -29,
            part + 3,
            -29,
            part + 5,
            -26,
            part + 2,
            -27,
            part + 1,
            -25,
            part,
            -27,
        )
        p.line("u", part + 1, -35, part + 5, -33, part + 7, -30)

    # 近、远眼分别布点
    W = {"A": 9, "B": 11, "C": 10}[style]
    xx = -W - 5 + round(t * (2.79 if B else 2.56))
    yy = eyeY - round(up * 0.42)
    farx = 5 + round(t * (2.03 if B else 1.91))
    fw = min(W - int(t >= 2), N - 2 - farx)
    farx -= int(t >= 2)
    blush = yy + eh + 1
    p.dot(
        xx - 1,
        blush,
        "..nnnn/.nUjnUnn/..n.nn"
        if B or mood in ("shy", "laugh", "happy")
        else ".n.nn/nUnUnn",
    )
    if t <= 5:
        p.dot(min(N - 6, farx + 2), blush, "n.nn/nUnn")
    eye(p, xx, yy, W, eh, mood, gaze, up, blink, False, style, brow)
    if t < 7:
        eye(p, farx, yy, fw, eh, mood, gaze, up, blink, True, style, brow)
    mx = min(N - 6, round(t * (2.25 if B else 2)))
    my = -7 if B else -5
    if t < 7:
        p.dot(min(N - 2, mx + 1), -11 if B else -9, "W/Y")
    mood = lips
    mouth = {
        "rest": "Y...Y/.XXX",
        "curious": ".YX/.XY",
        "focus": "YXXY",
        "surprise": ".XjqY/XqljY/.ijj/..Z",
        "shy": "..YXX/.Y..Y",
        "warm": "X....Y/.XjjX/..n",
        "happy": "Y....X/.jqqj/.niiY/..n",
        "laugh": "X.....Y/.qlljq/.jiij/..nn",
    }[mood]
    if to and 0.38 <= mix < 0.72:
        mouth = (
            ".XY/..Y" if to in ("curious", "surprise", "shy", "focus") else "Y...Y/.XjX"
        )
    p.dot(mx - 2, my - 1 if mood in ("laugh", "happy", "surprise") else my, mouth)
    if B and mood == "rest" and (not to or mix < 0.38 or mix >= 0.72):
        p.dot(mx - 2, my, "X...X/.jij/..n")
    if t == 7:
        p.dot(N - 3, yy + 1, "b/b/X" if blink < 2 and mood != "laugh" else "b")
    # 后颈碎发收成一束，右上短挑和后脑相接。
    p.line("k", a - R + 6, -7, a - R + 7, -7)
    if tilt:
        return im.rotate(
            -tilt, center=(64, chin - 4), resample=Image.Resampling.NEAREST
        )
    return im
