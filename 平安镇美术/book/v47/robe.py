"""V47. A scalloped silk gusset laps the near side of the old cape, above bare fur."""

import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / v) for v in ("v46", "v45", "v44")]
import cv2 as cv
import film
import fur
import numpy as np
import studio
from brush import Wash, blend, rgb, thread
from fur import a, ease, turn


@lru_cache(None)
def panel():
    # Draw in the coordinate system of the original scroll border, x=300..560.
    y, x = np.mgrid[880:1075, 280:585].astype("f")
    u = x - 300
    v = y - 900
    m = studio.mask(
        "309 929/329 937 347 948 371 949/396 950 422 933 439 928/465 924 505 944 544 902/554 920 549 955 536 971/526 989 502 1001 494 1015/461 1065 384 1060 357 1028/334 1005 327 974 309 929"
    )[880:1075, 280:585]
    m = cv.max(
        m,
        studio.mask(
            "348 963/353 951 365 948 376 930/385 944 397 951 405 953/383 978 354 971 348 963"
        )[880:1075, 280:585],
    )
    im = np.full((*x.shape, 3), rgb("9c261e"), "f")
    w = Wash(im, u, v)
    d = w.dab
    blend(im, "ea4d2d", 0.94 * np.exp(-(((u - 136) / 80) ** 2) - ((v - 83) / 61) ** 2))
    d(
        "f75c33",
        0.74,
        "77 59/117 87 201 17 225 45/207 71 155 73 144 106/121 113 81 89 77 59",
        2.4,
    )
    d(
        "731411",
        0.58,
        "9 25/65 71 115 55 141 49/99 79 62 77 68 98/53 85 48 91 64 115/10 78",
        1,
    )
    d("742018", 0.53, "180 119/198 88 191 83 210 66/196 94 222 76 236 47/214 95", 1.0)
    d(
        "771c18",
        0.86,
        "6 20/44 62 91 57 131 31/163 14 205 50 263 -15/267 7/225 67 171 30 139 44/111 58 70 81 21 48",
    )
    d(
        "ffc061",
        0.93,
        "7 23/47 58 87 54 135 29/174 15 216 51 255 -12/257 -4/210 56 173 24 138 36/92 59 68 69 17 41",
    )
    d("fff1b4", 0.76, "95 50/121 42 123 29 158 30/133 33 132 40 95 50")
    # Turn B's cloud round the right rib. The gold line doubles back near the welt.
    t = (x - 328) * 1.27
    h = y - 968 + 0.0021 * (x - 426) ** 2 + 0.155 * (x - 431)
    emb = im.copy()
    thread(Wash(emb, t, h * 1.42))
    blend(im, emb, ease((t - 11) / 41) * ease((245 - t) / 54) * ease((v - 37) / 21))
    sole = Wash(im, u, v * 0.75)

    def dlow(c, k, p):
        def scale(segment):
            return " ".join(
                str(float(v) * (0.75 if i % 2 else 1))
                for i, v in enumerate(segment.split())
            )

        sole.dab(c, k, "/".join(map(scale, p.split("/"))))

    dlow(
        "721513",
        0.79,
        "20 66/55 144 102 146 143 136/185 130 182 105 215 86/237 66 246 35 253 2/292 75/205 192/26 177",
    )
    dlow(
        "f9a341",
        0.95,
        "29 76/53 131 99 146 143 132/171 124 185 97 198 92/218 78 238 64 251 12/250 28/237 77 199 90 190 110/160 153 99 160 62 128/47 120 32 91 29 76",
    )
    dlow("ffe59c", 0.96, "72 132/103 146 146 139 162 123/134 143 95 142 72 132")
    # Bias binding folds under the clasp. A red enamel heart inside four gold leaves.
    d("711813", 1, "14 32/35 32 64 37 84 53/108 77/77 93/49 79 25 63 14 32")
    d("ffbc54", 1, "22 36/46 36 66 46 81 54/92 72/79 86/44 72 30 59 22 36")
    d("cf3726", 1, "26 38/56 45 69 53 76 59/76 81/40 61 35 51 26 38")
    d(
        "67191a",
        1,
        "76 29/86 44 93 49 105 53/101 68 84 73 78 91/68 83 65 74 47 67/50 50 64 48 76 29",
    )
    d(
        "e69b35",
        1,
        "76 34/82 46 95 52 101 54/88 65 85 68 77 85/71 72 64 68 51 64/66 51 69 46 76 34",
    )
    d(
        "ffe193",
        1,
        "76 33/80 43 85 48 94 52/82 49 78 52 76 59/74 55 63 57 54 62/69 50 70 45 76 33",
    )
    d("fff1ad", 1, "55 63/66 61 74 58 77 81/68 69 63 66 55 63")
    d("a02a19", 1, "75 45/83 55 91 56/78 65 77 73/72 66 62 62/73 53 75 45")
    d("ff7540", 1, "76 50/84 56/75 65/68 61")
    d("ffefb3", 1, "76 52/78 56/71 60")
    pic = np.zeros_like(a.C)
    cut = np.zeros_like(a.CAPE)
    b = cv.GaussianBlur(
        cv.distanceTransform(np.uint8(m > 125), cv.DIST_L2, 5), (3, 3), 0.65
    )
    blend(im, "631911", ease((3.75 - b) / 1.8))
    pic[880:1075, 280:585] = np.uint8(im.clip(0, 255))
    cut[880:1075, 280:585] = m
    return pic, cut


@lru_cache(None)
def cloth():
    piece, alpha = panel()
    base = a.C.copy()
    m = film.CLOTH.copy()
    sh = cv.GaussianBlur(np.roll(alpha, (6, -4), (0, 1)), (17, 17), 3.1)
    shadow = (sh / 255.0)[..., None]
    base[:] = base * (1 - shadow * [0.25, 0.39, 0.40])
    base[:] = cv.blendLinear(
        piece, base, alpha.astype("f") / 255, 1 - alpha.astype("f") / 255
    )
    return base, cv.max(m, alpha)


@lru_cache(None)
def body(kind=None):
    return studio.undercoat("A", False)


class Stage(fur.Stage):
    def trunk(self, skin=None):
        super().trunk(body())

    def paint(self, pic, m, box, uv):
        if m is a.CAPE or m is film.CLOTH:
            pic, m = cloth()
            # Sample the new edge, including the clasp and lined lap.
            x0 = max(0, int(self.ox + box[0] * self.s))
            x1 = min(self.w, int(self.ox + box[2] * self.s))
            y0 = max(0, int(self.oy + max(440, box[1]) * self.s))
            y1 = min(self.h, int(self.oy + box[3] * self.s))
            if x0 < x1 and y0 < y1:
                y, x = np.mgrid[y0:y1:3, x0:x1:3].astype("f")
                u, v = uv((x - self.ox) / self.s - 3, (y - self.oy) / self.s - 9)
                sh = cv.remap(m, u.astype("f"), v.astype("f"), cv.INTER_LINEAR)
                sh = cv.GaussianBlur(sh, (9, 9), 1.45)
                area = self.rgb[y0:y1, x0:x1]
                k = cv.resize(sh, (x1 - x0, y1 - y0)) * (1 / 255.0)
                k *= (area[:, :, 1] < 239) | (area[:, :, 2] < 220)
                area[:] = area * (1 - k[..., None] * [0.24, 0.38, 0.39])
        super().paint(pic, m, box, uv)

    def coat(self):
        # Drape in cape coordinates. The lower fold gathers while the shoulders
        # lift, before the hips reach full height. The whole lap carries its print.
        p = self.p
        t = self.rest
        lag = self.lag

        def uv(x, y):
            span = ease((x - 236 - p.hx) / 423)
            move = p.hy + (p.cy - p.hy) * span
            u = x - p.hx * (1 - span) - p.cx * span
            v = y - move
            hem = ease((v - 739) / 237)
            slack = (p.hy - lag.hy) * (1 - span) + (p.cy - lag.cy) * span
            fold = ease((v - 740) / 219) * ease((u - 206) / 192)
            v += (
                p.breath * 3
                + hem * (13 + 0.37 * slack)
                + t * (41 + 13 * span + 3 * p.breath)
            )
            v += hem * t * (17 * ease((u - 267) / 122) - 10 * ease((u - 386) / 98))
            v += fold * ((1 - t) * 43 + 4 * t + 1.6 * getattr(p, "flank", lag.breath))
            u -= t * hem * (14 + 14 * span) + hem * 0.23 * (lag.hx - p.hx)
            xh, yh = turn(x - 775 - p.nx, y - 550 - p.ny + 4 * p.breath, p.roll)
            neck = (
                ease((u - 194) / 235)
                * ease((937 - v) / 266)
                * (1 - t * fur.smooth((p.ny - 108) / 127))
            )
            return u + (xh + 775 - u) * neck, v + (yh + 550 - v) * neck

        self.paint(a.C, a.CAPE, (-42, 315, 929, 1248), uv)


class Cub(film.Cub, Stage):
    """Keep the exact gait, head, time and folded leg of the approved shot."""


def frame(shot, f, width=1920):
    s = Cub(shot, f, width * 4 // 3 // 16 * 16)
    return cv.resize(s.compose(), (width, width * 9 // 16), interpolation=cv.INTER_AREA)


if __name__ == "__main__":
    for shot in sys.argv[1:] or film.LENGTH:
        n = film.LENGTH[shot]
        film.encode(HERE / (shot + ".mp4"), 1920, (frame(shot, f) for f in range(n)))
