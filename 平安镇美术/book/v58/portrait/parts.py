"""V52 后脑、耳背与耳钱，按原路径拆成独立的预乘色片。"""

import re
from functools import lru_cache

import face53
import numpy as np
from v52.behind import mane

PAIR = re.compile(r"(-?[\d.]+) +(-?[\d.]+)")


class Brush:
    right = True

    def __init__(self, size, offset):
        self.d = face53.desk(np.zeros((size * 2, size * 2, 4), np.uint8))
        self.x, self.y = offset

    def at(self, x=0, y=0, w=1, h=1):
        x += self.x
        y += self.y

        def pen(path, colour, alpha=1, edge=0, soft=0.52, ink="571315"):
            def move(m):
                return f"{x + w * float(m[1]):.2f} {y + h * float(m[2]):.2f}"

            if not isinstance(colour, str):
                a, b, c, d, r, s = colour
                colour = x + w * a, y + h * b, abs(w * c), abs(h * d), r, s
            self.d.paint(PAIR.sub(move, path), colour, alpha, edge * 1.61, soft, ink)

        return pen

    def glow(self, *_):
        pass

    def rgba(self):
        return np.asarray(self.d.image.convert("RGBa"))


class Nape(Brush):
    # 仅取 V52 正背的后脑毛束。两耳、钱环和独角单独走位。
    def at(self, *args):
        if args:
            return lambda *_args, **_kwargs: None
        return super().at(0, 0, 0.84, 0.84)


@lru_cache
def nape():
    paper = Nape(528, (264 - 518 * 0.84, 264 - 338 * 0.84))
    mane.back(paper)
    return paper.rgba()


@lru_cache
def ear(far):
    brush = Brush(208, (103, 169))
    mane.ear(brush.at(0, 0, 0.81 if far else -0.81, 0.81), far)
    return brush.rgba()


@lru_cache
def horn():
    import cv2 as cv
    from head55 import side_plate

    src = side_plate()[80:334, 960:1220].copy()
    band = Brush(130, (0, 0))
    band.d.paint(
        "M8 90Q13 73 32 75Q36 64 40 59Q43 44 54 44Q67 28 77 29L83 27Q96 17 115 24L121 44 108 60Q111 64 108 70Q114 78 112 83L112 96Q120 98 120 111Q119 124 91 119Q25 109 8 90Z",
        "ffffff",
        edge=1.4,
        ink="681013",
    )
    rim = np.array(band.d.image.convert("RGBa"))[:254]
    result = cv.multiply(src, cv.merge([rim[:, :, 3]] * 4), scale=1 / 255)
    result[:, :, :3] = cv.min(result[:, :, :3], rim[:, :, :3])
    return result


@lru_cache
def cheek():
    class Cheek(Brush):
        def at(self, x=0, y=0, w=1, h=1):
            draw = super().at(248 - x, y - 397, -w, h)

            def tuft(path, *args, **kw):
                if path.startswith(
                    ("M314 467", "M208 458", "M198 483", "M202 481", "M215 501")
                ):
                    draw(path, *args, **kw)

            return tuft

    brush = Cheek(384, (112, 204))
    mane.cheek(brush)
    return brush.rgba()


@lru_cache
def temple():
    brush = Brush(470, (0, 0))
    p = brush.at()
    p(
        "M37 228 Q26 87 175 49 C347 18 414 127 405 233 Q389 369 277 367 L175 351 Q38 336 37 228Z",
        (241, 96, 174, 245, "e96337", "951823"),
        edge=3.1,
    )
    p("M208 58Q305 41 374 127Q363 111 339 111L357 123Q295 82 242 92Z", "ff984e", 0.71)
    return brush.rgba()


@lru_cache(32)
def front_ear(fold):
    # 同一扇耳。耳尖转过耳根，内侧金绒先窄成一道，再由朱红外沿压住。
    brush = Brush(208, (103, 169))
    # 内扇从 03 的侧耳轮廓转向背面，外轮廓共用后耳的 20 个控制点。
    point = [
        (12, 8),
        (41, -17),
        (52, -42),
        (31, -75),
        (32, -71),
        (28, -84),
        (14, -98),
        (-14, -110),
        (-5, -102),
        (-37, -113),
        (-49, -134),
        (-72, -153),
        (-76, -94),
        (-72, -64),
        (-88, -26),
        (-16, 20),
        (-4, 14),
        (15, 5),
        (16, 7),
        (12, 8),
    ]
    rim = None

    def outline(path, colour, alpha=1, edge=0, soft=0.52, ink="571315"):
        nonlocal rim
        if edge:
            pts = iter(point)

            def move(m):
                x, y = next(pts)
                return f"{x + (-0.81 * float(m[1]) - x) * fold:.2f} {y + (0.81 * float(m[2]) - y) * fold:.2f}"

            brush.at()(
                PAIR.sub(move, path), (-24, -98, 92, 110, "fb7746", "a51e1c"), edge=edge
            )
            rim = brush.d.image.getchannel("A")
        else:
            # 背毛从耳尖卷出，只在耳翼外翻后显露。
            s = 0.70 + 0.30 * fold
            brush.at(-114 * (1 - s), -15 * (1 - s), -0.81 * s, 0.81 * s)(
                path, colour, alpha * (0.45 + 0.55 * fold)
            )

    mane.ear(outline, False)
    if fold < 0.94:
        p = brush.at(-21 + 56 * fold, 3, 1.06 * (1 - fold), 1.02 - 0.29 * fold)
        p(
            "M-24 -99 Q-13 -71 16 -39 Q27 -29 22 -22 L24 -27 Q27 -21 28 -4 Q-7 -13 -24 -39 Q-41 -73 -24 -99Z",
            (0, -45, 60, 82, "ffce6b", "d47829"),
            edge=2 * (1 - fold**3),
        )
        p(
            "M-26 -87 L-15 -68 -22 -71 Q-13 -43 14 -32 L7 -34 22 -14 Q2 -22 -10 -37 L-10 -33 Q-31 -51 -26 -87Z",
            "ffcf67",
            0.84,
        )
        p(
            "M-24 -96 Q-17 -82 -8 -72 L-16 -75 Q2 -57 18 -34 Q-6 -58 -14 -59Z",
            "dc762d",
            0.7,
        )
    brush.d.image.putalpha(rim)
    return brush.rgba()


@lru_cache
def gold():
    import cv2 as cv
    from head55 import side_plate

    src = side_plate()[490:752, 680:940].copy()
    circ = Brush(131, (0, 0))
    circ.d.paint(
        "M23 65 C23 8 92 -9 106 59 C116 138 24 132 23 65Z",
        "ffffff",
        edge=4.3,
        ink="6c0e0e",
    )
    rim = np.array(circ.d.image.convert("RGBa"))[:, :260]
    result = cv.multiply(src, cv.merge([rim[:, :, 3]] * 4), scale=1 / 255)
    result[:, :, :3] = cv.min(result[:, :, :3], rim[:, :, :3])
    return result
