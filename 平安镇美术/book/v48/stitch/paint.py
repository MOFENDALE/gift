"""Draw the three flat patterns in full. Uses V46 brush coordinates."""

from pathlib import Path

import cv2 as cv
import numpy as np
from brush import path, rgb
from PIL import Image

HERE = Path(__file__).resolve().parent
SHAPES = {
    "A": "26 21/190 32 434 12 614 21/613 67 601 98 621 142/638 194 591 249 539 244/521 332 432 346 395 309/364 396 253 387 232 318/164 353 106 303 100 260/38 258 3 214 21 148/35 101 28 59 26 21",
    "B": "320 123/370 170 416 154 462 134/465 213 518 258 604 278/552 331 522 328 500 398/475 491 393 492 320 546/258 500 165 488 140 398/120 333 76 325 36 278/107 263 174 222 178 134/214 151 275 168 320 123",
    "C": "26 20/165 26 462 14 614 20/613 127 647 206 609 242/560 286 513 232 493 280/466 327 506 406 435 464/399 494 350 501 320 546/285 499 233 494 200 460/135 401 177 332 142 277/114 234 71 286 27 237/2 197 27 108 26 20",
}
TIES = "27 19/112 45 124 164 213 181"


# Two samples per axis. Screen-light stays fixed when a sprig is mirrored.
Y, X = np.mgrid[:1120, :1280].astype("f") * 0.5
GOLD = ["692018", "9d431d", "cd7026", "ed9c35", "ffbe55", "ffda80", "ffecaa", "fff6ce"]
LAC = ["48101a", "67121c", "8e1921", "bc2620", "d93823", "f75731", "ff7540", "ffc286"]


def ramp(k, colours):
    table = np.array([rgb(c) for c in colours])
    f = np.clip(k, 0, len(colours) - 1.001)
    i = f.astype("uint8")
    return table[i] + (table[i + 1] - table[i]) * (f - i)[..., None]


def mask(p, w=0):
    m = np.zeros(X.shape, "uint8")
    if w:
        cv.polylines(m, [p], False, 255, round(2 * w))
    else:
        cv.fillPoly(m, [p], 255)
    return m


def distance(m):
    return cv.distanceTransform(m, cv.DIST_L2, 5) * 0.5


def silk(d, tone):
    # Alternating bias of satin folds under the collar and over the two hips.
    u = X + 0.00075 * (X - 320) * (Y - 180) + 13 * np.sin(Y * 0.015 + X * 0.018)
    k = (
        3.62
        + tone
        + 1.16 * np.cos((X - 278) * 0.009)
        + 0.52 * np.cos((Y - 136) * 0.022)
        + 0.47 * np.cos(u * 0.046)
        + 0.16 * np.sin(u * 0.113 + Y * 0.008)
        - 1.05 * np.exp(-d * 0.042)
    )
    return ramp(k, LAC)


def gold(x, y):
    return (
        3.92
        + 0.80 * np.sin(0.037 * x + 0.011 * y)
        + 0.52 * np.cos(0.056 * y - 0.016 * x)
        + 0.32 * np.sin(0.113 * x + 0.064 * y)
        + 0.15 * np.sin(x * 1.77 + y + 0.9 * np.cos(0.18 * y))
    )


class Brush:
    def __init__(self, im, x=0, y=0, s=1, angle=0, flip=False):
        self.im = im
        a = np.deg2rad(angle)
        c, b = np.cos(a), np.sin(a)
        self.origin = [x, y]
        self.tx = np.array([[c, b], [-b, c]]) * s
        if flip:
            self.tx[0] *= -1

    def curve(self, p):
        pts = path(p) if isinstance(p, str) else p
        return np.rint((pts @ self.tx + self.origin) * 2).astype("i")

    def dab(self, p, col=None, k=1, w=0, soft=0):
        pts = self.curve(p)
        pad = int(8 + w + 6 * soft)
        x, y = np.maximum(pts.min(0) - pad, 0)
        r, b = np.minimum(pts.max(0) + pad, X.shape[::-1])
        local = pts - [x, y]
        m = np.zeros((b - y, r - x), "uint8")
        if w:
            cv.polylines(m, [local.astype("i")], False, 255, round(w * 2), cv.LINE_AA)
        else:
            cv.fillPoly(m, [local.astype("i")], 255, cv.LINE_AA)
        tile = self.im[y:b, x:r]
        if col is None:
            # The raised purl catches a sliver of light on the upper left.
            d = distance(m)
            dy, dx = np.gradient(cv.GaussianBlur(d, (5, 5), 1))
            col = ramp(
                gold(X[y:b, x:r], Y[y:b, x:r]) + 2.3 * dy + 1.5 * dx - 0.9 * np.exp(-d),
                GOLD,
            )
            shade = cv.GaussianBlur(np.roll(m, 3, axis=0), (9, 9), 2)
            tile += (rgb("59111c") - tile) * (shade * (0.45 / 255))[..., None]
        if soft:
            m = cv.GaussianBlur(m, (0, 0), soft * 2)
        tile += ((rgb(col) if isinstance(col, str) else col) - tile) * (m * (k / 255))[
            ..., None
        ]

    def dot(self, x, y, r, col=None):
        a = np.arange(40) * np.pi / 20
        self.dab(np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1), col)


def binding(im, d, width):
    # Rolled edge with a copper underside, a bright fold, and a separate couching thread.
    k = gold(X, Y) + 0.43 * np.sin(d * 1.1)
    k += 1.48 * np.exp(-(((d - 5.8) / 1.8) ** 2)) - 2.1 * np.exp(
        -(((d - 3.7) / 1.4) ** 2)
    )
    k -= 1.2 * np.exp(-(((d - width + 1) / 1.35) ** 2))
    welt = ramp(k, GOLD)
    im[d < width + 3] = rgb("6d1516")
    im[(d > 3.2) & (d < width)] = welt[(d > 3.2) & (d < width)]
    seam = (d > width + 6) & (d < width + 8)
    im[seam] = welt[seam] * 0.96


def finish(im, m):
    # Fine diagonal twill and broader streaks follow the bias of the silk.
    phase = X * 2.31 + Y * 2.98 + 0.7 * np.sin(0.083 * X + 0.07 * Y)
    bias = X - 33 * np.cos(Y * 0.015 + X * 0.008)
    # Modulate the red ground more than the threads.
    ground = np.clip((im[:, :, 0] - im[:, :, 1] - 50) / 90, 0, 1)
    k = (
        0.047 * np.cos(bias * 0.072)
        + 0.023 * np.sin(bias * 0.16)
        + 0.018 * np.cos(bias * 0.229)
    )
    im *= 1 + (k * ground)[..., None]
    im += (np.sin(phase) * 5.1 + np.sin(Y * 4 - X * 0.62) * 1.9)[..., None]
    pic = cv.resize(
        np.clip(im, 0, 255).astype("uint8"), (640, 560), interpolation=cv.INTER_AREA
    )
    a = cv.resize(m, (640, 560), interpolation=cv.INTER_AREA)
    pic[a == 0] = rgb("701918")
    return np.dstack((pic, a))


def folds(w):
    d = w.dab
    for p in (
        "8 81/98 137 88 192 182 238/78 221 91 153 8 122",
        "635 82/527 100 590 184 403 243/581 227 574 148 635 126",
        "110 40/159 48 174 142 234 159/164 149 149 85 110 40",
        "499 48/422 95 474 144 352 211/479 172 466 109 499 48",
        "108 333/168 371 249 368 266 420/202 380 161 399 108 333",
        "531 304/460 346 391 380 387 430/426 364 485 385 531 304",
        "297 548/340 469 328 464 289 371/352 430 344 482 331 558",
    ):
        d(p, "550b19", 0.37, soft=3.2)
    for p in (
        "28 137/109 186 69 221 189 249/66 241 76 204 28 137",
        "580 180/517 230 460 245 357 249/504 268 511 244 580 180",
        "157 294/217 346 246 358 260 391/209 339 193 365 157 294",
        "528 273/408 345 413 370 378 398/409 339 428 313 528 273",
        "304 503/251 443 202 444 191 415/261 445 259 425 304 503",
    ):
        d(p, "ffae58", 0.41, soft=2.2)


def scroll(w):
    # Peaked leaf and three curling fronds. Sprig points out to the right.
    d = w.dab
    d(
        "0 4/16 8 35 5 43 -14/54 -43 2 -39 15 -17/21 -7 33 -18 24 -22/34 -28 39 -13 28 -10/5 -2 -2 -34 20 -39/51 -48 65 -15 41 4/64 -1 68 -16 77 -18/67 -4 73 8 39 11/15 14 10 10 0 4"
    )
    d(
        "51 -30/61 -49 82 -30 96 -51/96 -22 75 -18 67 -26/79 -25 80 -31 83 -33/72 -28 67 -38 51 -30"
    )
    d("46 -38/46 -51 57 -55 63 -56/56 -53 60 -42 46 -38")
    d(
        "75 0/86 -22 111 -7 132 -37/125 -10 114 -6 99 -7/100 6 82 8 80 6/96 0 91 -11 75 0"
    )
    d("73 -7/86 -25 102 -16 106 -32/108 -16 99 -19 73 -7", "ffda74")
    w.dot(64, -18, 3.2)


def cloud(w):
    d = w.dab
    d(
        "0 10/12 8 25 1 32 -17/45 -40 74 -35 76 -15/78 6 46 8 50 -10/53 -19 65 -16 62 -9/57 -13 53 -5 61 -5/74 -5 70 -29 53 -24/30 -17 40 9 0 10"
    )
    d(
        "26 12/64 3 79 15 84 -8/88 -31 53 -46 40 -30/45 -49 77 -47 88 -32/125 -45 132 6 103 0/88 -5 103 -22 109 -12/101 -15 100 -5 108 -6/122 -9 109 -37 92 -21/101 23 61 8 26 12"
    )
    d("82 -42/81 -56 95 -57 99 -63/103 -48 99 -40 82 -42")
    d(
        "70 22/89 2 130 28 138 -17/143 24 113 25 93 20/95 30 82 33 79 32/88 23 85 19 70 22"
    )
    w.dot(116, -32, 3.6)


def gem(w):
    d = w.dab
    d(
        "0 -36/9 -17 16 -11 33 0/15 10 7 21 0 36/-7 21 -15 10 -33 0/-16 -11 -9 -17 0 -36",
        "641420",
        w=0,
    )
    d("0 -31/8 -15 14 -9 29 0/14 9 8 15 0 31/-8 15 -14 9 -29 0/-14 -9 -8 -15 0 -31")
    d("0 -16/5 -8 9 -4 15 0/5 7 0 16/-6 5 -15 0/-7 -5 0 -16", "931722")
    d("0 -12/11 0/-4 6/-11 0", "fd5030")
    d("0 -12/-2 -3/-11 0", "ffdd84")
    w.dot(-3, -4, 2.4, "fff8bf")


def sprout(b):
    b.dab("0 0/12 -1 31 -13 44 -32/43 -13 34 -21 29 -8/26 -1 16 -2 0 0")
    b.dab("34 -2/41 -3 46 -10 48 -13/50 -1 42 1 34 -2")
    b.dot(52, -23, 3.3)


def cape(im):
    # Underlap first. The upper flounces throw an actual scalloped shadow.
    for sign in [-1, 1]:
        flip = sign < 0
        scroll(Brush(im, 314 + sign * 84, 280, 0.65, -sign * 14, flip))
        cloud(Brush(im, 312 + sign * 183, 220, 0.32, -sign * 14, flip))
    cloud(Brush(im, 264, 309, 0.72, 2))
    for line, width, tone in [
        (
            "0 164/56 190 119 151 156 198/195 243 241 237 275 218/294 245 333 263 375 229/407 202 440 187 472 199/539 229 573 161 647 160",
            17,
            0.02,
        ),
        (
            "2 77/81 72 97 134 167 114/243 88 257 166 320 155/379 147 413 87 468 114/521 142 555 69 647 77",
            14,
            0.4,
        ),
    ]:
        edge = path(line)
        m = mask(np.rint(np.vstack((edge, [[670, -50], [-20, -50]])) * 2).astype("i"))
        dist = distance(m)
        col = silk(dist, tone)
        folds(Brush(col))
        binding(col, dist, width)
        shadow = cv.GaussianBlur(np.roll(m, 21, axis=0), (31, 31), 7)
        im += (rgb("52111b") - im) * (shadow * (0.67 / 255))[..., None]
        im[m > 0] = col[m > 0]
        for side in (-1, 1):
            if width == 17:
                scroll(Brush(im, 317 + side * 53, 181, 0.68, -side * 17, side < 0))
                cloud(Brush(im, 315 + side * 183, 139, 0.385, -side * 10, side < 0))
            else:
                cloud(Brush(im, 320 + side * 35, 84, 0.61, -side * 9, side < 0))
                scroll(Brush(im, 320 + side * 148, 77, 0.52, -side * 1, side < 0))
    gem(Brush(im, 320, 124, 1.25))
    w = Brush(im)
    w.dab(
        "280 173/298 221 335 225 368 169/356 202 333 225 320 225/299 223 283 198 280 173"
    )
    for side in (-1, 1):
        b = Brush(im, 320, 175, 1, 0, side < 0)
        b.dab("1 22/1 3 9 -5 27 -11/16 -2 22 10 1 22")
    w.dot(321, 162, 4.1)
    for side in (-1, 1):
        f = side < 0
        sprout(Brush(im, 312 + side * 99, 245, 0.75, -side * 4, f))
        b = Brush(im, 320, 0, flip=f)

        b.dab("245 121/248 112 257 115 262 97/265 107 263 124 245 121")
        b.dot(176, 137, 3.6)

        b.dot(81, 240, 3)
        b.dot(40, 274, 2.9)
        b.dot(16, 63, 3.2)
        b.dab("8 77/13 64 7 57 0 56/2 62 -2 70 8 77")
    w.dab("302 242/316 255 333 251 344 245/332 266 320 265 302 242")


def paint(kind):
    m = mask(Brush(None).curve(SHAPES[kind]))
    d = distance(m)
    im = silk(d, {"A": -0.28, "B": -0.66, "C": -0.2}[kind])
    folds(Brush(im))
    if kind == "A":
        cape(im)
        binding(im, d, 15)
    elif kind == "B":
        binding(im, d, 16)
        im, m = dudou(im, m)
    else:
        binding(im, d, 14)
        lotus(im)
    return finish(im, m)


def dudou(im, m):
    # A narrow pair of silk cords behind the diamond. Bound ends sit in the folded tabs.
    arms = np.zeros_like(m)
    backing = np.full_like(im, rgb("651417"))
    for s in (-1, 1):
        b = Brush(backing, 0 if s == 1 else 640, 0, flip=s < 0)
        pts = b.curve(TIES)
        arms |= mask(pts, 16)
        for colour, width in [
            ("71151a", 16),
            ("eda23a", 12),
            ("b71c20", 8),
            ("ff5e31", 4),
        ]:
            b.dab(TIES, colour, w=width)
        b.dab("27 14/108 39 120 157 213 176", "ffdb83", w=1.35)
        for q in (22, 25, 28):
            x, y = path(TIES)[q]
            b.dab(np.array([[x - 6, y + 4], [x + 5, y - 5]]), w=2)
    im[m == 0] = backing[m == 0]
    for side in (-1, 1):
        f = side == -1
        b = Brush(im, 320, 0, flip=f)
        b.dab(
            "137 145/123 194 61 237 73 338/82 282 130 226 137 145",
            "640d1a",
            0.45,
            soft=2,
        )
        b.dab(
            "122 181/127 225 66 257 78 314/55 273 95 221 122 181",
            "f9954d",
            0.57,
            soft=2,
        )
        b.dab(
            "239 280/193 278 138 307 134 351/149 328 178 298 239 280",
            "6c1119",
            0.65,
            soft=2,
        )
        b.dab(
            "221 277/197 281 133 326 129 349/132 323 167 280 221 277",
            "ff9950",
            0.55,
            soft=1,
        )
        b.dab("10 486/64 442 133 447 133 359/126 420 58 438 10 486", "821720", 0.8)
        # Cloud fan blowing in towards the cash flower.
        cloud(Brush(im, 320 + side * 128, 306, 0.55, -side * 9, f))
        scroll(Brush(im, 320 + side * 74, 422, 0.52, -side * 12, f))
        b.dab("151 336/161 349 139 346 145 367/121 354 153 342 151 336")
        b.dab("74 210/76 193 89 185 115 182/116 205 95 211 74 210")
        b.dab("90 215/95 207 103 212 111 202/110 215 98 222 90 215")
        b.dot(98, 232, 3)
        b.dot(180, 323, 3)
        b.dab("156 262/158 249 148 248 143 236/151 244 165 239 156 262")

        b.dab("6 196/27 190 28 170 56 178/34 178 29 199 6 196", "ffd772", 0.82)
        b.dot(52, 472, 3)
        b.dab("8 457/44 437 51 466 82 435/75 462 36 450 8 457")
        b.dab("7 463/40 453 43 466 61 460/48 474 25 465 7 463")
        b.dab("4 215/23 173 62 210 81 177/75 209 35 185 4 215")
        # Braided loop crossing the corners of the flap.
        b.dab(
            "128 154/111 166 113 182 120 186/128 191 141 187 138 175/130 166 126 181 132 182",
            "69121b",
            w=12,
        )
        b.dab(
            "128 154/111 166 113 182 120 186/128 191 141 187 138 175/130 166 126 181 132 182",
            w=7,
        )
        b.dab(
            "126 155/145 163 141 184 128 185/112 186 119 170 130 171/139 172 135 180 130 179",
            "73111a",
            w=11,
        )
        b.dab(
            "126 155/145 163 141 184 128 185/112 186 119 170 130 171/139 172 135 180 130 179",
            w=6,
        )
        b.dot(126, 171, 6)
        b.dot(125, 170, 2.5, "fff2b7")
    c = Brush(im, 320, 320)
    for a in range(0, 360, 90):
        b = Brush(im, 320, 320, angle=a)
        b.dab(
            "0 -128/19 -105 49 -124 51 -92/49 -68 24 -80 0 -58/-24 -80 -49 -68 -51 -92/-49 -124 -19 -105 0 -128"
        )
        b.dab(
            "0 -117/15 -102 43 -113 44 -93/43 -75 19 -85 0 -65/-19 -85 -43 -75 -44 -93/-43 -113 -15 -102 0 -117",
            "b91e1e",
        )
        for flip in (False, True):
            f = Brush(im, 320, 320, angle=a, flip=flip)
            f.dab(
                "1 -73/2 -90 29 -78 32 -92/33 -101 19 -97 27 -90/13 -90 18 -107 31 -102/50 -90 33 -82 19 -82/12 -82 6 -78 1 -73"
            )
            f.dab(
                "41 -66/53 -82 67 -67 78 -79/78 -66 66 -67 57 -55/60 -65 64 -65 67 -69/58 -65 51 -72 41 -66"
            )
        b.dab("0 -110/12 -103 9 -95 0 -88/-9 -95 -12 -103 0 -110")
        b.dot(80, -55, 3)
    # Cast coin, cut square, paired retaining rings and four bright slits on the rim.
    c.dot(0, 1, 67, "71151a")
    c.dot(0, 0, 63)
    c.dot(0, 0, 54, "9c3218")
    c.dot(0, 0, 50)
    c.dab("-47 -5/-38 -42 6 -62 36 -33/7 -48 -26 -34 -47 -5", "fff3ac", 0.87)
    c.dab("-46 2/-42 34 3 65 45 13/29 55 -31 65 -46 2", "be511d", 0.75)
    c.dab("-22 -21/22 -21/22 22/-22 22", "a34019")
    c.dab("-18 -18/18 -18/18 18/-18 18", "73161c")
    c.dab("-18 -18/-15 14/15 14/18 -18/18 18/-18 18", "ffed99")
    c.dab("-15 -6/13 -11/15 12/-14 13", "ce291d")
    for a in range(0, 360, 90):
        b = Brush(im, 320, 320, angle=a)
        b.dab("-39 -43/-19 -61 15 -64 29 -49/6 -58 -14 -60 -39 -43", "fff5b5")
        b.dab(
            "-20 -36/-1 -47 18 -36 19 -35/5 -34 1 -24 0 -24/-3 -31 -10 -36 -20 -36",
            "a93819",
        )
        b.dot(28, -26, 3.5, "ffeb9d")
    gem(Brush(im, 320, 484, 0.64))
    gem(Brush(im, 320, 177, 0.54))
    return im, m | arms


def petal(b, colour):
    d = b.dab
    d(
        "0 0/-43 -22 -55 -62 -26 -96/-15 -109 -6 -115 0 -136/8 -116 15 -112 26 -96/58 -58 36 -24 0 0"
    )
    d(
        "0 -8/-30 -35 -49 -54 -22 -93/-16 -101 -4 -110 0 -120/5 -110 13 -106 20 -95/49 -55 28 -28 0 -8",
        colour,
    )
    d("-3 -19/-41 -59 -27 -80 -5 -102/-16 -79 -17 -55 -3 -19", "ffb54c", 0.77)
    d("-5 -17/0 -46 -16 -63 2 -100/5 -63 22 -60 -5 -17")
    d("3 -14/15 -31 30 -43 27 -70/38 -53 19 -27 3 -14", "fff29a", 0.8)


def lotus(im):
    c = Brush(im)
    for side in (-1, 1):
        f = side == -1
        b = Brush(im, 320, 0, flip=f)
        d = b.dab
        # The upper lap turns down and under, leaving the leg notch open.
        d(
            "1 141/95 126 149 39 278 56/233 98 284 181 195 211/145 229 107 166 51 215/-4 241",
            "50091b",
            0.48,
            soft=5,
        )
        d(
            "0 129/111 98 136 42 277 51/238 80 278 177 203 198/157 211 128 156 49 194/21 196 -4 225",
            "72101c",
        )
        d(
            "0 129/111 98 136 42 277 51/227 75 274 167 197 194/155 203 127 150 46 190/28 192 4 210 0 207"
        )
        d(
            "0 134/94 114 139 51 253 59/220 79 260 165 192 181/149 187 135 142 32 181/22 182 4 201 0 201",
            "bf241d",
        )
        d(
            "0 139/66 119 136 64 239 64/164 94 227 173 62 158/20 168 11 180 0 190",
            "ed4625",
            0.9,
            soft=2,
        )
        d("33 168/109 147 158 57 225 67/137 83 138 143 33 168", "ff9653", 0.68)
        d("174 178/213 169 218 141 211 109/238 167 184 181 174 178", "82121b", 0.81)
        d("37 104/88 73 114 55 168 53/132 48 85 59 37 104")
        d("163 214/191 205 207 228 250 200/218 228 184 230 163 214")
        scroll(Brush(im, 320 + side * 104, 143, 0.72, -side * 18, f))
        d("117 152/146 145 171 163 186 147/174 183 155 149 117 152")
        d("251 115/256 159 217 168 213 199/205 165 236 163 251 115")
        d("205 78/221 88 211 103 226 114/207 116 204 103 209 93/210 86 205 78")
        b.dot(192, 130, 3)
        # Broad curved lap seams shared with the heart's sides.
        d("0 206/63 146 165 193 140 293/118 380 155 416 0 511", "6e1021", 0.7, soft=2)
        d("0 200/70 129 161 200 136 290/120 371 152 418 0 506")
        d("0 218/68 142 143 205 126 292/111 368 136 422 0 489", "8f1523")
        d("0 226/74 158 134 206 117 291/109 346 133 408 0 480", "dc3524")
        d("0 232/54 184 111 194 111 292/104 332 71 385 0 413", "fb5a2d", 0.82, soft=2)
        d("0 482/111 403 74 359 123 289/118 424 30 458 0 482", "87101a", 0.54, soft=3)
        d("7 478/79 432 53 410 88 401/78 427 35 471 7 478")
        d("2 467/20 437 5 427 48 424/28 431 45 443 2 467")
        d("129 226/141 250 121 273 124 330/126 286 150 255 129 226", "fff7cc")
        d("139 293/148 308 148 338 140 355/141 333 132 316 139 293")
    # A crown clasp and two collar tendrils part above a bud.
    for side in (-1, 1):
        f = side == -1
        b = Brush(im, 320, 0, flip=f)
        b.dab(
            "11 97/38 50 61 92 101 52/77 91 49 66 41 96/60 79 71 107 86 86/77 122 45 85 11 128"
        )
        b.dab("17 141/31 122 76 109 113 97/82 117 62 114 17 141", "ffd16b")
        b.dab("10 187/26 137 72 156 85 124/82 167 53 148 10 187")
        b.dot(33, 62, 4)
        petal(Brush(im, 320 + side * 5, 343, 0.92, side * 28, f), "b21d27")
    petal(Brush(im, 320, 355, 0.98), "e33429")
    for side in (-1, 1):
        f = side == -1
        petal(Brush(im, 320, 369, 0.91, side * 55, f), "a61221")
        petal(Brush(im, 320, 381, 0.74, side * 89, f), "eb4c27")
        b = Brush(im, 320, 0, flip=f)
        b.dab("4 408/44 395 65 410 94 386/73 416 41 398 4 423/10 418 10 412 4 408")
        b.dot(97, 271, 4)
        b.dot(90, 258, 2)
        b.dab("10 228/26 216 38 200 66 202/36 206 38 221 10 228")
        b.dab(
            "75 218/93 217 100 232 99 248/94 235 88 241 77 234/66 228 67 222 56 218/65 215 81 221 85 225/82 221 80 220 75 218"
        )
        b.dab("61 225/69 233 64 240 76 248/60 246 52 238 61 225")
        b.dot(47, 229, 2.6)
        b.dab("148 283/141 254 148 233 163 224/154 227 137 219 148 283")
        b.dab("155 246/152 221 228 246 253 211/230 233 162 212 155 246", "ffcf64", 0.78)

        b.dot(109, 119, 2.8)
    gem(Brush(im, 320, 111, 1.38))
    gem(Brush(im, 320, 367, 0.93))
    c.dab("320 164/337 188 332 202 320 222/308 202 302 188 320 164")
    c.dab("320 172/327 190 326 198 320 208/314 198 313 190 320 172", "be201b")
    c.dot(320, 184, 3, "ffda6f")
    c.dot(320, 421, 4.4)
    c.dot(320, 437, 3)


def verify(kind, rgba):
    assert rgba.shape == (560, 640, 4) and rgba.dtype == np.uint8
    alpha = rgba[:, :, 3]
    x, y, w, h = cv.boundingRect(alpha)
    assert (x, y, w, h) == {
        "A": (16, 18, 609, 355),
        "B": (19, 11, 603, 536),
        "C": (16, 18, 612, 529),
    }[kind]
    assert cv.connectedComponents(np.uint8(alpha >= 128), connectivity=4)[0] == 2
    if kind == "B":
        assert alpha[19, 27] == alpha[19, 613] == 255
        assert not alpha[:120, 200:441].any()
    assert alpha[480, 320] == (0 if kind == "A" else 255)


if __name__ == "__main__":
    cv.setNumThreads(1)
    for kind in SHAPES:
        rgba = paint(kind)
        verify(kind, rgba)
        Image.fromarray(rgba).save(HERE / f"{kind}.png")
