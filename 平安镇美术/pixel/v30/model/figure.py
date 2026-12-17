"""同脚线三种剪裁，自然站姿与方向稿。"""

from PIL import Image

if "." in __package__:
    from ..hand import hand
else:
    from hand import hand
from pathlib import Path

from .face import CHIN, Pen, head
from .palette import BLOOM, CUFF, LEAF, TOGGLE
from .robes import mantle, peach, skirt

ROOT = Path(__file__).parent
POSES = ("front", "three", "side", "rest", "wave", "smile", "look")


def boots(im, s, x, y, near, side):
    p = Pen(im, x, y)
    q = p.fill
    # 锁底后起绣面。C 的束脚云履，B 的团花圆鞋。
    toe = 12 if side else 9
    q("k", -7, -10, 4, -10, 6, -7, toe - 1, -5, toe, -3, toe - 1, 0, -5, 0, -8, -3)
    q("g", -7, -5, toe - 2, -5, toe - 1, -2, toe - 3, -1, -6, -1)
    q("q", -7, -8, 3, -9, toe - 1, -4, toe - 2, -2, -4, -2, -7, -3)
    q("r", -6, -8, 4, -8, toe - 2, -4, 3, -3, -6, -4)
    p.line("f", -6, -3, 0, -2, toe - 2, -2)
    if near:
        p.line("h", 1, -2, 6, -2)
    p.dot(-4, -9, "amvcmrr/mcyfyrc/vyfhfy/cyfcyfy/ryr..rr")
    if s == "C":
        p.dot(-7, -8, "..yy/.yg/.yggg/..gg")


def leg(im, s, x, y, k, far, side):
    p = Pen(im, x, y)
    q = p.fill
    top = {"A": -59, "B": -54, "C": -60}[s]
    m = top // 2 - 3
    w = {"A": 9, "B": 11, "C": 8}[s]
    q(
        "k",
        -w + k,
        top,
        w + k,
        top,
        w + k + 1,
        m,
        w - 2,
        -10,
        6,
        -7,
        -7,
        -7,
        -8,
        -10,
        k - w,
        m,
    )
    q("A", -w + k + 1, top, w + k - 1, top, w + k, m, w - 3, -10, -7, -9, k - w + 1, m)
    q("e", k - w + 2, top, w + k - 3, top, w + k - 1, m, 5, -12, -5, -10, k - w + 2, m)
    if not far:
        q(
            "F",
            k - w + 3,
            top,
            w + k - 4,
            top,
            w + k - 3,
            m,
            1,
            -10,
            -4,
            -11,
            k - w + 3,
            m,
        )
        q(
            "G",
            k - w + 4,
            top + 9,
            k,
            top + 12,
            k + 4,
            m,
            k - 1,
            m - 3,
            2,
            -15,
            -2,
            -15,
            k - w + 4,
            m,
        )
        p.line("K", k - w + 3, m - 7, k - w + 3, m - 4, k - w + 5, m - 2)
    p.line("e", k - w + 3, m - 2, k + 3, m + 1, k + 1, m + 2)
    p.line("A", -6, -19, 0, -16, 5, -17)
    q("D", -8, -15, 6, -14, 6, -9, -6, -8, -8, -10)
    p.dot(-7, -13, "gfyTJTTJJTTgg/gyTTJHTTJJJyy/gggffyyffygg")
    if s == "C":
        p.line("y", -6, -23, 1, -21, 6, -22)
    boots(im, s, x, y, not far, side)


def coat(im, t, lean):
    start = CHIN["A"] + 61
    d = 192 - start
    p = Pen(im, 120, start)
    q = p.fill
    line = p.line
    side = t == 8
    R = 23 if side else 28
    r = R - 9
    k = min(r - 3, round(t * 2.2))
    u = lean
    q(
        "q",
        -R,
        d - 6,
        -r - 3,
        23,
        -r - 4,
        11,
        -r + 2 + u,
        4,
        u,
        0,
        r - 2 + u,
        4,
        r + 2 + u,
        12,
        r + 2,
        24,
        R,
        d - 6,
        R - 4,
        d - 2,
        0,
        d,
        -R + 5,
        d - 2,
    )
    q(
        "a",
        -R + 2,
        d - 8,
        -r - 1,
        22,
        -r - 2,
        11,
        -r + 4 + u,
        5,
        r - 4 + u,
        6,
        r + 1 + u,
        12,
        r,
        23,
        R - 2,
        d - 6,
        R - 8,
        d - 4,
        0,
        d - 3,
    )
    q(
        "r",
        -R + 7,
        d - 8,
        -r + 4,
        21,
        -r + 5 + u,
        7,
        r - 7 + u,
        5,
        r - 2,
        18,
        r - 2,
        23,
        R - 5,
        d - 7,
        0,
        d - 4,
    )
    q(
        "m",
        -R + 9,
        d - 8,
        -r + 9,
        22,
        -r + 8 + u,
        6,
        r - 9 + u,
        6,
        r - 5,
        17,
        R - 9,
        d - 8,
        5,
        d - 5,
    )
    q("c", -r + 10, 10, 4, 12, 8, 24, -r + 8, 22, -r + 12, 18)
    q("c", -r + 10, 27, -r + 13, 30, 4, 28, 7, d - 9, -r + 6, d - 8)
    q("r", -r + 7, 23, -3, 26, -r, 25)
    # 领及斜襟
    q("Y", -8 + u, -9, 9 + u, -9, 11 + u, 6, 2 + u, 15, -9 + u, 7)
    q("Z", -7 + u, -5, 9 + u, -5, 8 + u, 6, u, 12)
    for i, c in [(1, "q"), (0, "Z"), (-1, "w"), (-3, "L")]:
        q(
            c,
            -16 + u,
            5,
            -10 + u,
            0,
            u + k // 2,
            7,
            r - 8 + u,
            1,
            r - 4 + u,
            5,
            k // 2 + u,
            15 + i,
            -8 + u,
            11 + i,
            -14 + u,
            10 + i,
        )
    p.dot(u + k // 2 - 3, 10, "..gyg/.gfHfg/gyJHJyg/.gTJfg/..gyg")
    line("a", u + k // 2, 13, k + 3, 17, k + 6, d - 5)
    line("y", u + k // 2, 14, k + 2, 17, k + 5, d - 5)
    for i in range(3):
        p.dot(k - 3 + i, 15 + i * ((d - 30) // 2), TOGGLE)
    # 小梅斜挑
    b = k - 17
    by = d - 19
    line("g", b - 5, by + 4, b + 5, by - 4, b + 6, by - 9)
    line("y", b - 5, by + 3, b + 5, by - 5, b + 6, by - 10)
    p.dot(b - 2, by - 9, LEAF)
    p.dot(b - 4, by - 3, BLOOM)
    p.dot(b + 4, by - 9, ".fy.y/yhfhf/.fgf/yy.hy/..g")
    for x in range(-R + 1, R):
        e = d - round(3 * (abs(x) / R) ** 2) - 1
        for j, c in enumerate("qgwLwyTJgf"):
            p.line(c, x, e - j, x, e - j)
        if x % 8 == 0:
            p.dot(x - 1, e - 8, ".f/fhf/.y")


def arm(im, s, x, y, far, pose):
    p = Pen(im, x, y)
    q = p.fill
    sign = 1 if far else -1
    W = 10 if s == "B" else 9
    wave = far and pose == "wave"
    relax = pose in ("rest", "smile", "look")
    l = 38 if s == "C" else 35
    dx = sign * (
        (23 if s == "B" else 18) if far else (24 if s == "B" else 18) if relax else 15
    )
    dy = l + (1 if far else -2)
    if s == "B":
        dx = (21 if far else -21) if relax else (20 if far else -19)
    if s == "C" and pose != "side":
        dx = 19 if far else -20
    if pose == "look":
        dx += 2 if far else -1
        dy -= 2
    if pose == "side":
        dx = -4 if not far else 4
    if far and pose == "look":
        # 好奇伸去试，指头尚未伸开。
        q("q", -5, 1, 5, -5, 15, 8, 27, 1, 36, 13, 17, 27, 9, 27, 3, 21)
        q("a", -4, 0, 4, -4, 15, 10, 26, 3, 34, 13, 17, 25, 10, 25, 4, 20)
        q("r", 0, 0, 5, -2, 16, 11, 26, 4, 30, 14, 15, 22, 10, 22)
        q("m", 12, 13, 26, 5, 27, 10, 18, 17, 14, 18)
        im.alpha_composite(hand("test"), (x + 30 - 24, y + 6 - 24))
        q("D", 21, 4, 27, 0, 36, 13, 29, 17)
        p.line("f", 26, 1, 34, 13)
        p.line("y", 21, 4, 29, 16)
        p.line("J", 23, 4, 30, 14)
        p.dot(26, 6, "..y/.gfy/.hy")
        return
    if wave:
        dx = 30
        dy = -7
        im.alpha_composite(hand("wave"), (x + dx - 24, y + dy - 27))
        p.oval("q", -6, -7, 16, 17)
        p.oval("a", -5, -6, 14, 14)
        q("q", -4, 1, 9, -5, 18, 7, 24, -12, 39, -6, 30, 20, 23, 23, 16, 22, 1, 13)
        q("a", -3, 1, 8, -3, 18, 9, 25, -10, 38, -5, 29, 18, 22, 22, 15, 20, 2, 12)
        q("r", 1, 1, 8, -3, 17, 8, 25, -10, 36, -5, 26, 16, 19, 18, 3, 9)
        q("m", 20, 10, 26, -8, 32, -6, 26, 9, 21, 14)
        q("D", 22, -7, 25, -12, 39, -7, 37, 0)
        p.line("f", 25, -11, 38, -6)
        p.line("y", 23, -7, 36, -2)
        p.line("m", 14, 11, 18, 13, 25, 6)
        p.line("r", 14, 12, 18, 15)
        p.line("J", 24, -9, 37, -4)
        p.line("h", 29, -5, 32, -4)
        return
    elbow = dx // 2 + (3 if far else 0) - (4 if not far and relax else 0)
    if s == "B":
        elbow += 2 * sign
    im.alpha_composite(
        hand(
            "half"
            if s == "B" and far
            else "loose"
            if s == "B"
            else "rest"
            if far
            else "far"
        ),
        (x + dx - 24, y + dy - 24),
    )
    for i, c in [(0, "q"), (1, "a"), (3, "r"), (5, "m")]:
        if far and i == 5:
            break
        a = W - i
        p.oval(c, -a, -a, a * 2 + 1, a * 2 + 1)
        q(
            c,
            -a,
            0,
            a,
            0,
            elbow + a,
            17,
            dx + a - 1,
            dy - 2,
            dx - a + 1,
            dy - 2,
            elbow - a,
            16,
        )
    if far:
        p.line("m", 2, -6, elbow + 3, 14, dx + 3, dy - 10)
    if not far:
        q("c", -4, -3, 0, -6, 4, -4, elbow + 2, 10, elbow - 4, 15, elbow, 9)
        q("c", elbow - 4, 19, elbow + 1, 18, dx + 1, 27, dx - 4, 28)
        p.line("r", elbow - 6, 14, elbow + 3, 18, elbow + 6, 16)
        p.dot(-4, -3, BLOOM)
        if s == "C":
            p.dot(elbow - 4, 8, LEAF)
    if s == "B":
        q(
            "r",
            elbow - 6,
            14,
            elbow + 5,
            12,
            elbow + 7,
            20,
            dx + 5,
            26,
            dx - 5,
            26,
            elbow - 6,
            21,
        )
        q("m", elbow - 5, 15, elbow + 3, 9, elbow + 4, 18, dx + 3, 26, dx - 4, 25)
        p.line("a", elbow - 5, 17, elbow + 1, 19, elbow + 5, 18)
        p.line("c", elbow - 4, 17, elbow, 18)
        p.line("c", dx - 4, 23, dx - 1, 26)
    if s == "C":
        q("a", elbow - 7, 19, dx - 12, dy - 3, dx + 9, dy - 1, elbow + 6, 18)
        q("r", elbow - 6, 18, dx - 9, dy - 6, dx + 5, dy - 4, elbow + 3, 19)
        p.line("y", dx - 5, dy - 11, dx, dy - 9, dx + 5, dy - 10)
        p.dot(dx - 3, dy - 15, ".h./ghf/.y")
    q("q", dx - W + 1, dy - 8, dx + W - 1, dy - 8, dx + W - 1, dy, dx - W + 1, dy)
    p.dot(dx - 6, dy - 7, CUFF)
    p.line("f", dx - 7, dy - 1, dx + 6, dy - 1)


def laugh(im, s):
    # 笑时含胸收肘，双掌在身前轻覆，肩膀仍隔着一层冬衣。
    y = CHIN[s] + 69
    w = 10 if s == "B" else 8
    p = Pen(im, 120, y)
    q = p.fill
    for side in [1, -1]:
        i = side
        x = 16 * i
        p.oval("q", x - w, -w, 2 * w + 1, 2 * w + 1)
        p.oval("a", x - w + 1, -w + 1, 2 * w - 1, 2 * w - 1)
        for inset, c in enumerate(("q", "a", "r", "m")):
            a = w - inset
            q(
                c,
                (16 - a) * i,
                0,
                (16 + a) * i,
                0,
                (21 + a) * i,
                18,
                22 * i,
                27 - inset,
                11 * i,
                25 - inset,
                9 * i,
                10 + inset,
                13 * i,
                11,
            )
        p.line("c", x, 2, 18 * i, 10, 21 * i, 13)
        p.line("r", x, 10, 20 * i, 16, 26 * i, 17)
        p.line("c", 21 * i, 18, 17 * i, 17, 15 * i, 18)
        if i < 0:
            p.dot(-19, -2, BLOOM)
    im.alpha_composite(hand("shy"), (120 + 9 - 24, y + 18 - 24))
    for i in [1, -1]:
        q("D", 10 * i, 9, 16 * i, 10, 13 * i, 26, 7 * i, 25)
        p.line("f", 10 * i, 10, 8 * i, 24)
        p.line("J", 12 * i, 10, 10 * i, 25)
        p.line("y", 16 * i, 11, 13 * i, 25)
        p.dot(12 * i - 1, 15, ".y/fhf/.y")


def picture(s, pose="rest"):
    if pose not in POSES:
        raise ValueError(pose)
    im = Image.new("RGBA", (240, 256))
    t = {"front": 0, "three": 4, "side": 8, "look": 6, "wave": 3, "smile": 2}.get(
        pose, 4
    )
    shift = 5 if pose == "look" else 0
    lean = shift - 1
    sep = {"side": 9, "wave": 10, "smile": 8, "look": 15, "three": 10}.get(
        pose, 12 if s != "B" else 13
    )
    leg(
        im,
        s,
        120 + sep,
        239 - (0 if not t else 5),
        3 if pose == "look" else 2,
        True,
        t >= 4,
    )
    leg(im, s, 120 - sep, 239, 6 if pose == "look" else 3 if t else 2, False, t == 8)
    if not t:
        x = 120 - sep
        shoe = im.crop((x - 10, 230, x + 11, 240))
        im.paste(shoe.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (x - 10, 230))
    sy = CHIN[s] + 69
    if pose != "smile":
        arm(im, s, 120 + (17 if t < 7 else 7) + lean, sy + 1, True, pose)
    if s == "C":
        skirt(im, t, lean)
    elif s == "B":
        peach(im, t, lean)
    else:
        coat(im, t, lean)
    if pose == "smile":
        laugh(im, s)
    else:
        arm(im, s, 120 + (-17 if t < 7 else -1) + 3 * (t >= 4) + lean, sy, False, pose)
    if s == "C":
        mantle(im, t, lean)
        if pose == "smile":
            im.alpha_composite(hand("shy"), (105, sy - 6))
    mood = {"smile": "laugh", "wave": "happy", "look": "curious"}.get(pose, "rest")
    h = head(s, t, mood, gaze=2 if pose == "look" else 0, up=1 if pose == "look" else 0)
    im.alpha_composite(h, (56 + shift, 64))
    return im
