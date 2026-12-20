"""Two fittings in C's cape coordinates, with the V4.7 home camera and gait."""

import sys
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import fitting
import numpy as np
import robe
from PIL import Image
from stitch import panel


@lru_cache(None)
def fasten(kind):
    rgb, alpha = panel(kind)
    # Match the softer gilt of the original coat, especially the edge facing the floor.
    y = np.arange(560, dtype="f")[:, None, None]
    k = 0.94 - 0.12 * robe.ease((y - 245) / 200)
    rgb = np.uint8(rgb * k)
    if kind != "B":
        return rgb, alpha
    alpha = alpha.copy()
    for x in [27, 613]:
        for r, col, delta in [
            (19, "631715", 0),
            (15, "eda13c", 0),
            (11, "ffe492", -2),
            (8, "b12b16", 0),
            (4, "ff9850", -2),
        ]:
            cv.circle(
                rgb,
                (x + delta, 19 + delta),
                r,
                tuple(bytes.fromhex(col)),
                -1,
                cv.LINE_AA,
            )
        cv.circle(alpha, (x, 19), 19, 255, -1, cv.LINE_AA)
    return rgb, alpha


@lru_cache(None)
def cape():
    # Extend the ink at the notch to keep C's white paper off the tucked knee.
    pic = robe.a.C.copy()
    corner = pic[1016:1023, 153:179]
    corner[corner[:, :, 1] > 110] = (89, 24, 16)
    return pic


class Dressed(robe.Cub):
    def __init__(self, kind, f, width):
        super().__init__("home", f, width)
        self.silk = kind

    def pattern(self, u, v):
        # Fit the band over the last red scallop. Let the lower point turn
        # under the rib cage, leaving the floor-bearing red belly exposed.
        t = self.rest
        dx = u - 428
        dy = v - 905 - 16 * t + 0.135 * dx + 0.00065 * dx**2
        if self.silk == "B":
            dy -= 16 * t * robe.ease(dx / 73) * robe.ease((86 - dy) / 61)
            fall = dy / (202 + 20 * t)
            bulge = robe.ease(fall / 0.52)
            centre = 420 - 24 * t + (41 - 2 * t) * bulge
            width = 2.80 + 0.15 * t - (0.03 + 0.39 * t) * bulge
            return 320 + (u - centre) * width, 546 * fall
        a = self.silk == "A"
        dy = v - 876 + 0.137 * dx + 0.00072 * dx**2
        dy += (
            17 * robe.ease((366 - u) / 45) - 9 * np.cos((u - 355) * 0.026)
        ) * robe.ease((96 - dy) / 97)
        fall = dy / ((162 if a else 185) + 28 * t)
        bulge = robe.ease(fall / 0.64)
        centre = 422 - 9 * t + (29 - 7 * t) * bulge
        width = 2.51 + 0.27 * bulge - 0.25 * t
        return 320 + (u - centre) * width, (372 if a else 546) * fall

    def trunk(self):
        # Close the narrow wedge behind the folded knee, below the white trim.
        if self.rest:
            cv.ellipse(
                self.rgb,
                (round(self.ox + 151 * self.s), round(self.oy + 1106 * self.s)),
                (round(38 * self.s), round(29 * self.s)),
                0,
                0,
                360,
                (104, 23, 18),
                -1,
            )
        super().trunk()

    def paint(self, pic, m, box, uv):
        if m is robe.a.near[1]:

            def elbow(x, y):
                u, v = uv(x, y)
                u += (
                    10
                    * robe.ease((v - 776) / 120)
                    * robe.ease((990 - v) / 89)
                    * robe.ease((701 - u) / 94)
                )
                return u, v

            return super().paint(pic, m, box, elbow)
        if m is not robe.a.CAPE:
            return super().paint(pic, m, box, uv)
        rgb, alpha = fasten(self.silk)

        # Draw at the native pattern resolution. Both shadows follow the same
        # shoulder/hip warp used for the backing and the silk respectively.
        def layer(rgb, mask, bounds, warp):
            l, top, r, bot = bounds
            x0, x1 = (
                max(0, int(self.ox + l * self.s)),
                min(self.w, int(self.ox + r * self.s)),
            )
            y0, y1 = (
                max(0, int(self.oy + top * self.s)),
                min(self.h, int(self.oy + bot * self.s)),
            )
            y, x = np.mgrid[y0:y1:3, x0:x1:3].astype("f")
            u, v = warp((x - self.ox) / self.s - 3, (y - self.oy) / self.s - 8)
            sh = cv.remap(mask, u.astype("f"), v.astype("f"), cv.INTER_LINEAR)
            sh = cv.GaussianBlur(sh, (9, 9), 1.45)
            area = self.rgb[y0:y1, x0:x1]
            k = cv.resize(sh, (x1 - x0, y1 - y0)) / 255.0
            k *= (area[:, :, 1] < 239) | (area[:, :, 2] < 220)
            area[:] = area * (1 - k[..., None] * [0.24, 0.38, 0.39])
            robe.fur.Stage.paint(self, rgb, mask, bounds, warp)

        layer(cape(), robe.film.CLOTH, box, uv)
        l, r = round(self.ox + 210 * self.s), round(self.ox + 645 * self.s)
        top, bot = round(self.oy + 768 * self.s), round(self.oy + 1210 * self.s)
        area = self.rgb[top:bot, l:r]
        y, x = np.mgrid[top:bot, l:r].astype("f")
        x, y = (x - self.ox) / self.s, (y - self.oy) / self.s
        u, v = uv(x, y)
        i, j = self.pattern(u, v)
        # Minify the embroidery before sampling at movie scale.
        sigma = 1.45 / self.s

        def sample(im):
            return cv.remap(
                cv.GaussianBlur(im, (0, 0), sigma),
                i.astype("f"),
                j.astype("f"),
                cv.INTER_LINEAR,
            )

        face = sample(rgb)
        amount = sample(alpha).astype("f") / 255
        if self.silk == "B":
            # The last fold wraps behind the round belly, even as the chest rises.
            edge = (
                1192 - 0.0014 * (x - 427) ** 2
                if self.rest
                else 1028 - 0.002 * (x - 502) ** 2
            )
            d = edge - y
            face[:] = face * (0.44 + 0.56 * robe.ease(d / 43))[..., None]
        else:
            # Lower edge of the original wave binding, in C coordinates.
            wave = np.interp(
                u,
                [
                    270,
                    296,
                    315,
                    320,
                    332,
                    350,
                    369,
                    386,
                    409,
                    434,
                    450,
                    468,
                    496,
                    518,
                    545,
                    567,
                ],
                [
                    905,
                    891,
                    877,
                    888,
                    904,
                    914,
                    919,
                    917,
                    907,
                    886,
                    883,
                    880,
                    885,
                    887,
                    862,
                    846,
                ],
            )
            d = v - wave
            face[:] = face * (0.60 + 0.40 * robe.ease(d / 19))[..., None]
        visible = robe.ease(d / 2.5)
        amount *= visible
        offset = np.float32([[1, 0, 2 * self.s], [0, 1, 7 * self.s]])
        shadow = cv.GaussianBlur(
            cv.warpAffine(amount, offset, amount.shape[::-1]), (0, 0), 3 * self.s
        )
        area[:] = area * (1 - (shadow * visible)[..., None] * [0.22, 0.36, 0.38])
        cv.blendLinear(face, area, amount, 1 - amount, dst=area)


def still(kind, standing):
    if kind == "off":
        return fitting.still(standing, False)
    s = Dressed(kind, 205 if standing else 52, 2880)
    s.h = 2160
    s.rgb = np.full((2160, 2880, 3), robe.studio.PAPER, "uint8")
    s.s = 1.63 if standing else 2.07
    s.ox = 1440 - s.s * (635 if standing else 572)
    s.oy = (2020 if standing else 1980) - 1200 * s.s
    return Image.fromarray(
        cv.resize(s.compose(), robe.studio.SIZE, interpolation=cv.INTER_AREA)
    )


def frame(kind, f):
    s = Dressed(kind, f, 2560)
    return cv.resize(s.compose(), (1920, 1080), interpolation=cv.INTER_AREA)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for task in sys.argv[2:]:
        if task == "art":
            (out / "art").mkdir(exist_ok=True, parents=True)
            for pose in ("rest", "stand"):
                for kind in ("A", "B", "C", "off"):
                    still(kind, pose == "stand").save(
                        out / "art" / f"{pose}-{kind}.png"
                    )
        else:
            robe.film.encode(
                out / f"rest-{task}.mp4", 1920, (frame(task, f) for f in range(120))
            )
