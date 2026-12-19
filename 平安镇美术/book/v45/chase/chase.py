"""06 · 追自己的尾巴。原格以 C 的 (640,1200) 为投影基准。"""

import math
import sys
from pathlib import Path
from types import SimpleNamespace

import cv2 as cv
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
sys.path[:0] = [str(BOOK / "v45"), str(BOOK / "v44")]
from fur import Stage
from portrait import draw, tail
from render import a, ease, paw, turn
from score import at, beat, smooth

N = 210
KEYS = [
    0,
    20,
    36,
    42,
    54,
    69,
    80,
    87,
    96,
    108,
    119,
    126,
    131,
    137,
    148,
    162,
    174,
    189,
    200,
    209,
]

# 髋与胸是相对 C 的位移，头心为绝对坐标；头领肩，肩先于臀。
# fmt: off
BODY = [
# f,hip x/y, chest x/y, skull x/y, angle to camera, roll, tail
(0,0,0, 0,0, 763,560, .87,1,32),
(14,0,3, 0,4, 765,566,.88,1,20),
(22,-2,0, 1,1, 766,560,.88,1,46),
(29,-3,-3, 7,-7, 777,542,.86,3,11),
(35,1,0, 4,-9, 755,528,.51,5,-13),
(41,7,6,-15,2, 686,558,-.11,0,-48),
(49,7,22,-43,18, 623,599,-.76,-7,-85),
(55,4,31,-52,37, 618,611,-.91,-11,-101),
(64,10,42,-63,41, 611,619,-.94,-12,-93),
(70,18,50,-55,29, 627,605,-.87,-13,-112),
(77,30,55,-89,7, 599,570,-.98,-9,-125),
(84,40,44,-139,-10, 548,558,-1,-10,-115),
(89,47,29,-171,29, 515,611,-1,-14,-74),
(95,51,21,-181,76, 504,659,-.92,-17,-57),
(102,59,17,-161,44, 514,602,-.99,-9,-76),
(110,68,40,-143,47, 534,615,-.98,-9,-102),
(118,81,71,-128,96, 526,663,-.97,-12,-121),
(122,86,57,-140,72, 517,624,-.96,-10,-124),
(127,97,-4,-208,-7, 462,549,-1,-7,-84),
(132,108,13,-237,85, 432,663,-1,-17,-69),
(137,107,97,-243,145, 425,782,-.92,-24,-56),
(141,95,118,-236,155, 422,793,-.85,-22,-44),
(149,77,107,-233,148, 437,757,-.73,-16,-24),
(156,64,110,-212,141, 449,743,-.64,-14,-51),
(162,52,103,-240,128, 476,711,-.78,-10,-5),
(171,34,82,-192,103, 529,662,-.35,-6,34),
(183,23,39,-122,40, 604,576,.07,4,8),
(191,17,27,-94,24, 654,554,.22,8,22),
(201,16,39,-91,30, 663,574,.22,6,39),
(209,15,31,-90,26, 666,559,.18,5,27),
]
# 各次离地和落点，首帧为交接而非腾空；同一只脚在落后和再提之间不走。
STEPS = {
  'near': [(0,0,762,1204,0),(70,92,456,1218,154),(118,131,165,1242,206),(163,182,566,1212,137)],
  'far': [(0,0,1005,1150,0),(39,55,915,1160,48),(97,112,780,1174,68),(131,138,710,1202,89),(182,195,933,1164,64)],
  'hind': [(0,0,240,1172,0),(58,70,301,1140,66),(105,118,393,1135,65),(148,161,267,1160,44)],
  'back': [(0,0,497,1116,0),(87,100,566,1105,53),(119,127,609,1091,58),(171,182,501,1116,36)]}
# fmt: on


def foot(k, f):
    for start, end, X, Y, h in STEPS[k]:
        if f >= end:
            x, y = X, Y
        elif f > start:
            t = (f - start) / (end - start)
            fwd = smooth(t - 0.08 * math.sin(math.pi * t))
            reach = math.sin(math.pi * t)
            pitch = reach * (20 * math.cos(math.pi * t) - 6) * (1 if X > x else -1)
            return x + (X - x) * fwd, y + (Y - y) * fwd, h * reach**1.25, pitch
        else:
            break
    return x, y, 0, 0


def pose(f):
    hx, hy, cx, cy, X, Y, yaw, roll, tail = at(f, *BODY)
    breath = math.sin(f * 0.118)
    blink = max(
        beat(f, *k)
        for k in [
            (7, 10, 11, 15),
            (93, 95, 96, 100),
            (130, 134, 139, 145),
            (186, 191, 196, 202),
        ]
    )
    gx, gy = at(
        f,
        (0, 3, 0),
        (21, 4, 1),
        (26, -10, 4),
        (36, -11, 4),
        (52, -10, 9),
        (100, -12, 10),
        (125, -9, 11),
        (147, -3, 12),
        (153, 0, 12),
        (157, -11, 7),
        (163, -12, -2),
        (168, -10, -1),
        (178, 0, 1),
        (209, 2, 0),
    )
    smile = at(
        f,
        (0, 0.61),
        (29, 0.46),
        (46, 0.21),
        (77, 0.1),
        (90, 0.36),
        (105, 0.17),
        (119, 0.22),
        (127, 0.71),
        (135, 0.16),
        (157, 0.19),
        (173, 0.32),
        (190, 0.94),
        (209, 0.73),
    )
    # Roll the outer hip past the cheek; the root stays behind the embroidered hem.
    wrap = beat(f, 118, 137, 157, 182)
    root = (
        171 + hx * 0.35 - 90 * beat(f, 112, 129, 151, 178) - 99 * wrap,
        798 + hy * 0.82 + 22 * wrap,
    )
    tip = tail * 0.27 + at(max(f - 3, 0), *BODY)[-1] * 0.73
    dx, dy = turn(-154 * 1.68, -138 * 1.68, -tip)
    return SimpleNamespace(
        f=f,
        wrap=wrap,
        root=root,
        tip=(root[0] + dx, root[1] + dy),
        draft=False,
        x=1032,
        y=937,
        s=0.757,
        hx=hx,
        hy=hy,
        cx=cx,
        cy=cy,
        X=X,
        Y=Y - 3 * breath,
        yaw=yaw,
        roll=roll,
        tail=tail,
        breath=breath,
        blink=blink,
        gx=gx,
        gy=gy,
        smile=smile,
        offer=0.0,
        feet={k: foot(k, f) for k in STEPS},
    )


def block(p):
    # 体积预演：肩髋到触地点，红线看鼻向，橙弧为尾根与尾端。
    img = np.full((720, 1280, 3), [255, 249, 239], "uint8")

    def pt(x, y):
        return np.rint([(x - 640) * 0.504 + 688, (y - 1200) * 0.504 + 625]).astype(
            "int32"
        )

    def vol(x, y, r, s, color, t=0):
        cv.ellipse(
            img,
            pt(x, y),
            (round(r * 0.504), round(s * 0.504)),
            t,
            0,
            360,
            color,
            -1,
            cv.LINE_AA,
        )

    red = (186, 66, 44)
    dark = (80, 49, 45)
    ivory = (255, 231, 180)
    ochre = (218, 130, 51)

    def line(points, ink, n):
        cv.polylines(
            img, [np.array([pt(*q) for q in points])], False, ink, n, cv.LINE_AA
        )

    def leg(k):
        x, y, l, t = p.feet[k]
        near = k in ("near", "hind")
        front = k in ("near", "far")
        c = red if near else (103, 100, 125)
        sx = (
            (700 + p.cx if near else 831 + 0.95 * p.cx)
            if front
            else ((240 if near else 485) + p.hx)
        )
        sy = 789 + (p.cy if front else p.hy)
        vol(x, y, 115, 17, (238, 215, 201))
        knee = (sx * 0.55 + x * 0.45 + (-62 if front else 59), (y - l + sy) * 0.5)
        line([(sx, sy), knee, (x, y - l - 53)], c, 67)
        vol(x, y - l - 44, 96, 48, c, t)
        vol(*knee, 46, 46, ivory)

    leg("back")
    leg("far")
    vol(349 + p.hx, 849 + p.hy, 230, 211, ochre)
    vol(716 + p.cx, 822 + p.cy, 253, 224, ochre)
    leg("hind")
    x, y = p.root
    tx, ty = p.tip
    line([(x, y), (tx, ty)], ochre, 60)
    vol(x * 0.23 + tx * 0.77, y * 0.23 + ty * 0.77, 92, 79, red)
    leg("near")
    vol(p.X, p.Y, 377, 320, (225, 108, 71), p.roll)

    def head(x, y):
        dx, dy = turn(x, y, -p.roll)
        return p.X + dx, p.Y + dy

    for side in [-1, 1]:
        vol(*head(262 * side - 43 * p.yaw, -230), 95, 121, red, p.roll + side * 32)
        x, y = head(167 * side + p.yaw * 101, -39)
        r = 85 * (1 - 0.17 * side * p.yaw)
        vol(x, y, r, 99, ivory, p.roll)
        vol(x + p.gx * 2, y + p.gy * 2, r * 0.65, 68 * (1 - p.blink) + 5, dark, p.roll)
    line([head(p.yaw * 75, -206), head(p.yaw * 155, 91)], red, 6)
    vol(*head(137 * p.yaw, 71), 75, 52, red)
    vol(*head(94 * p.yaw, 185), 141, 40, ivory, p.roll)
    return img


def board(fn, draw, frames=KEYS, w=400):
    grid = Image.new("RGB", (4 * w, math.ceil(len(frames) / 4) * (w * 9 // 16)))
    for i, f in enumerate(frames):
        img = cv.resize(draw(pose(f)), (w, w * 9 // 16), interpolation=cv.INTER_AREA)
        cv.putText(
            img,
            str(f),
            (13, 24),
            cv.FONT_HERSHEY_SIMPLEX,
            0.58,
            (109, 53, 27),
            1,
            cv.LINE_AA,
        )
        grid.paste(Image.fromarray(img), (w * (i % 4), w * 9 // 16 * (i // 4)))
    grid.save(fn, quality=95)


# The inside shoulder ducks under the muzzle as the paw reaches across the raised hip.
fore = (
    a.near[0],
    cv.min(
        a.near[1],
        a.mask(
            [
                (581, 994),
                (605, 880),
                (627, 826),
                (658, 797),
                (714, 779),
                (856, 793),
                (940, 1230),
                (588, 1230),
            ]
        ),
    ),
)

arm = np.asarray(paw(0.0))
far = (arm[:, :, :3], arm[:, :, 3])
back = (
    a.back[0],
    cv.min(
        a.back[1],
        a.mask(
            [
                (383, 1047),
                (431, 963),
                (458, 925),
                (482, 911),
                (504, 905),
                (533, 915),
                (554, 943),
                (577, 999),
                (599, 1077),
                (642, 1154),
                (628, 1201),
                (404, 1191),
            ]
        ),
    ),
)


class Scene(Stage):
    def __init__(self, p, width=768):
        p.nx = p.X - 775
        p.ny = p.Y - 550
        super().__init__(p, width)
        self.rest = 0.46 * beat(p.f, 130, 139, 147, 159)
        self.lag = pose(max(0, p.f - 3))

    def head(self):
        draw(self)

    def tail(self):
        p = self.p

        def uv(x, y):
            dx, dy = x - p.root[0], y - p.root[1]
            bend = ease((np.hypot(dx, dy) - 62) / 270)
            angle = p.tail + (self.lag.tail - p.tail) * 0.73 * bend
            u, v = turn(dx, dy, angle)
            return u / 1.68 + 259, v / 1.68 + 487

        self.paint(*tail, (-365 - 108 * p.wrap, 339, 765, 1369), uv)

    def coat(self):
        p = self.p

        def uv(x, y):
            reach = p.wrap * ease((546 - x) / 570)
            x = x + 258 * reach
            y = y + 98 * reach
            frac = ease((x - 219 - p.hx) / (465 + 0.5 * p.cx - p.hx))
            dx = p.hx * (1 - frac) + p.cx * frac
            dy = p.hy * (1 - frac) + p.cy * frac
            hem = ease((y - dy - 713) / 297)
            u = x - dx * 0.60
            v = y - dy + hem * (p.cy - self.lag.cy) * 0.35
            return u, v

        self.paint(a.C, a.CAPE, (-20 - 264 * p.wrap, 365 - 98 * p.wrap, 911, 1290), uv)

    def leg(self, key):
        if key == "hind":
            return super().leg(key)
        p = self.p
        x0, y0, lift, pitch = p.feet[key]
        y0 -= lift
        if key == "back":
            # Hide the original square cut behind the flank as it passes in depth.
            def uv(x, y):
                h = ease((y0 - y - 73) / 165)
                dx = (497 + 0.62 * p.hx - x0) * h + h * (1 - h) * lift
                u, v = turn(x - x0 - dx, y - y0, pitch * (1 - h))
                return 497 + u, 1160 + v - ease((y0 - y - 97) / 143) * (
                    p.hy * 0.35 + lift * 0.38
                )

            self.paint(*back, (x0 - 301, y0 - 405, x0 + 270, y0 + 89), uv)
            return
        if key == "far":
            # The original shoulder is already 146 units behind the toes. Rotate the
            # sleeve about its cuff; translating it with the ribcage would shear the gold.
            sx = 831 + 0.95 * p.cx
            aim = (
                math.degrees(math.atan2(sx - x0, max(193, y0 - 871 - p.cy * 0.42))) + 28
            )
            load = beat(p.f, 46, 78, 99, 114) + 0.7 * beat(p.f, 117, 126, 138, 165)

            def uv(x, y):
                dx, dy = x - x0, y - y0
                # Slide the upper sleeve under the cheek as the chest swings away.
                brace = beat(p.f, 66, 83, 97, 108) + 0.32 * beat(
                    p.f, 184, 195, 209, 224
                )
                reach = brace * ease((np.hypot(dx, dy) - 199) / 257)
                dx += 69 * reach
                dy += 56 * reach
                radius = np.hypot(dx, dy)
                h = ease((radius - 83) / 209)
                u, v = turn(dx, dy, pitch * (1 - h) + aim * h)
                d = ease((-v - 70) / 166)
                bow = (8 - 18 * load) * d * (1 - d) * 4
                w = 1 + 0.14 * d + 0.1 * load * ease((-v - 40) / 80) + 0.22 * reach
                return 256 + (
                    u + bow + 147 * d
                ) / w - 147 * d, 450 + v - 0.38 * d * p.cy

            self.paint(*far, (x0 - 477, y0 - 508, x0 + 293, y0 + 108), uv)
            return
        aim = (
            math.degrees(math.atan2(718 + p.cx - x0, max(250, y0 - 789 - p.cy * 0.71)))
            + 13
        )

        def uv(x, y):
            dx, dy = x - x0, y - y0
            h = ease((np.hypot(dx, dy) - 46) / 326)
            u, v = turn(dx, dy, aim * h + pitch * (1 - h))
            # Tuck the paw as it crosses the rear support. Keep the pin and cuff.
            u *= 1 + 0.15 * beat(p.f, 118, 121, 128, 131) * (1 - h)
            return 762 + (u + 81 * h) / (
                1 + 0.27 * h * max(0, aim / 57)
            ) - 65 * h, 1177 + v

        self.paint(*fore, (x0 - 295, y0 - 580, x0 + 564, y0 + 129), uv)

    def compose(self):
        p = self.p
        self.shade(556 + (p.hx + p.cx) * 0.43, 1157, 817, 139, 0.22 + p.hy * 0.0009)
        tx, ty = p.tip
        self.shade(tx + 36, 1180, 179, 47, 0.27 * math.exp(-max(1180 - ty, 0) / 74))
        for x, y, l, _ in p.feet.values():
            self.shade(
                x, y - 6, 166 + l * 0.25, 30 + l * 0.19, 0.54 * math.exp(-l / 43)
            )
        if 124 <= p.f <= 129:
            # Inside the tucked elbow, the C shoulder lining sits behind tail and jaw.
            # Both ends of this pass are hidden, including the entire edge of the patch.
            x, y = p.X - 275, p.Y + 301
            self.paint(
                a.C,
                a.EXTERIOR,
                (x - 71, y - 65, x + 46, y + 52),
                lambda u, v: (625 + (u - x) * 0.295, 919 + (v - y) * 0.220),
            )
        self.leg("back")
        self.leg("far")
        self.trunk()
        self.leg("hind")
        # The lifted forepaw casts a moving shadow over the planted hind toes.
        if 116 < p.f < 136:
            x, y, _, _ = p.feet["hind"]
            self.shade(x, y - 43, 164, 115, 0.49 * beat(p.f, 116, 121, 129, 136))
        self.tail()
        self.coat()
        self.leg("near")
        self.head()
        return self.rgb


def sample(p):
    return Scene(p).compose()


def encode(out, w):
    import os
    import subprocess as sp

    assert w in (704, 1920)
    cmds = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-filter_threads",
        "1",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{w * 9 // 16}",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-threads",
        "1",
        "-g",
        "15",
        "-sc_threshold",
        "0",
        "-bf",
        "0",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out),
    ]
    with sp.Popen(cmds, stdin=sp.PIPE) as ff:
        for f in range(N):
            if f % 40 == 0:
                print(f, flush=True)
            rgb = Scene(pose(f), w).compose()
            ff.stdin.write(rgb.tobytes())
        ff.stdin.close()
        assert ff.wait() == 0


if __name__ == "__main__":
    mode, path = sys.argv[1:]
    if mode == "block":
        board(path, block)
    elif mode == "poses":
        board(path, sample)
    elif mode in ("preview", "film"):
        encode(path, 704 if mode == "preview" else 1920)
    else:
        raise ValueError(mode)
