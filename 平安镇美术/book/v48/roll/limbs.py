"""Draw complete paw silhouettes in the local coordinate systems of the V45 motion."""

from functools import lru_cache

import cv2 as cv
import numpy as np
from brush import blend, path, rgb
from fur import ease
from score import smooth
from studio import roll as r

# Curves in the local space of the four cut drawings. Do not clip at their old seams.
SHAPES = {
    "arm": "20 47/30 24 61 10 89 14/83 9/94 9 104 13 114 18/111 12/153 25 172 85 199 106/193 104/212 115 214 138 210 151/208 145/217 172 199 198 181 199/170 207 153 204 148 199/125 201 117 175 117 156/118 145 110 137 102 133/107 141/87 122 73 125 57 116/60 120/30 110 13 89 17 67/12 71/15 54 19 50 26 44/20 47",
    "curl": "38 15/45 0 65 0 86 8/102 16 126 20 145 32/142 26/156 33 166 42 174 53/173 47/192 67 208 76 212 95/221 133 183 142 139 134/146 139/114 136 103 108 92 99/95 106/89 102 84 92 79 89/61 97 33 96 28 80/17 78 9 66 14 54/7 44 14 35 22 31/20 20 28 15 38 15",
    "thigh": "53 220/24 204 9 167 23 129/15 134/28 103 48 90 64 72/55 76/76 54 98 44 124 40/118 37/136 27 158 31 174 39/170 32/225 56 207 145 165 194/169 184/156 204 130 214 132 235/161 246 184 245 207 271/222 288 217 312 199 318/189 334 177 338 160 332/143 335 118 323 106 313/77 292 32 282 37 251/38 240 44 230 53 220",
    "kick": "46 24/68 10 88 28 97 48/108 69 134 87 139 119/134 115/141 177 89 229 86 263/55 244 29 179 41 123/38 127/29 98 6 67 18 48/17 38 23 31 30 32/31 25 37 21 46 24",
}
# Interior toe creases and the fold where each paw meets its wrist.
INK = {
    "arm": [
        "146 198/158 196 156 175 155 167/161 180 158 195 150 200",
        "174 201/182 193 184 183 181 171/188 182 184 197 179 201",
        "190 195/194 188 195 182 193 177/198 183 195 192 194 194",
        "110 137/94 135 76 116 72 109/83 118 96 128 110 137",
    ],
    "curl": [
        "22 32/33 28 41 27 55 30/44 30 29 32 20 35",
        "37 16/44 12 53 13 62 18/49 15 44 16 37 16",
        "13 54/23 57 32 51 43 46/30 58 23 58 13 58",
        "27 80/32 72 36 69 44 68/36 72 32 77 30 83",
        "79 88/91 80 99 79 110 83/96 82 89 86 83 91",
    ],
    "thigh": [
        "49 227/73 195 66 178 84 161/71 181 72 200 49 227",
        "134 236/121 230 117 234 110 227/125 231 121 226 133 230",
    ],
    "kick": [
        "46 24/41 28 39 31 38 38/38 28 41 24 44 22",
        "30 31/28 37 29 40 32 44/26 43 26 36 27 32",
        "18 47/21 43 25 43 27 45/22 45 20 48 17 51",
        "40 113/46 119 52 128 54 139/48 126 44 120 40 118",
    ],
}
CREASES = [
    "162 332/178 321 173 302 159 292/177 302 180 323 166 336",
    "198 318/203 305 197 282 182 278/201 281 207 304 201 319",
]

# Broken highlights follow the direction of the hair on each joint.
GLOSS = {
    "thigh": [
        "75 110/108 68 157 55 174 67/156 66 135 73 118 88/129 82 147 83 151 84/119 86 112 101 88 113/97 106 99 100 102 96/94 97 86 101 75 110",
        "125 227/144 241 171 240 192 262/170 249 158 249 143 247/148 252/130 246 122 235 125 227",
        "57 241/63 216 78 205 87 190/84 206 75 216 69 220/76 217/67 227 61 226 57 241",
    ],
    "arm": [
        "69 46/108 42 142 60 154 84/133 63 115 65 103 59/108 66/91 53 82 51 69 46",
        "163 100/180 106 202 129 199 149/196 140 192 137 188 130/189 138/181 116 177 112 163 100",
    ],
    "curl": [
        "65 16/82 15 86 23 112 25/106 27 93 26 85 24/92 29/79 28 78 20 65 16",
        "123 50/145 56 159 70 163 82/155 71 147 70 143 66/147 74/133 59 130 57 123 50",
    ],
    "kick": [
        "92 78/111 88 117 99 120 118/114 105 109 105 104 97/105 104/99 96 99 89 92 78"
    ],
}
FOLD = {
    "thigh": [
        "33 136/28 159 39 188 57 200/50 186 51 177 49 170/55 181/52 162 45 167 33 136",
        "91 223/109 212 126 215 149 192/144 207 128 214 115 216/120 218/111 219 102 222 91 223",
        "49 249/58 275 98 285 114 308/98 294 57 287 49 249",
    ],
    "curl": [
        "52 68/82 66 93 54 124 66/101 63 95 70 91 73/102 72/81 79 68 80 52 68",
        "113 92/135 107 157 109 187 111/171 119 147 115 136 114/141 118/125 114 120 98 113 92",
    ],
    "arm": [
        "35 67/37 93 62 92 82 114/66 103 56 104 49 99/52 104/37 99 32 85 35 67",
        "117 108/119 126 141 133 134 154/133 137 113 135 117 108",
    ],
    "kick": [
        "62 117/86 121 96 140 94 155/90 142 83 136 75 131/80 139/68 132 72 127 62 117"
    ],
}


def brush(shape, dims):
    m = np.zeros(dims, "u1")
    cv.fillPoly(m, [np.rint(path(shape) * 16).astype("i")], 255, cv.LINE_AA, shift=3)
    return m


def beans(im, x, y, positions):
    # Local coordinates rotate with the ankle. Rim, reflected red, then a soft highlight.
    for cx, cy, rx, ry, a in positions:
        c, s = np.cos(a), np.sin(a)
        u = ((x - cx) * c + (y - cy) * s) / rx
        v = ((y - cy) * c - (x - cx) * s) / ry
        d = np.sqrt(u * u + v * v)
        edge = (1 - d) * min(rx, ry)
        blend(im, "721a1b", 0.5 * ease((edge + 4) / 5))
        blend(im, "52151b", ease((edge + 2.1) / 1.2))
        blend(im, "b74547", ease((edge + 0.5) / 1.3))
        blend(
            im,
            "f58b73",
            ease((edge + 0.5) / 1.5)
            * np.exp(-0.76 * ((u + 0.13) ** 2 + (v + 0.24) ** 2)),
        )
        blend(im, "ffb588", 0.69 * np.exp(-7 * (u + 0.33) ** 2 - 26 * (v + 0.46) ** 2))


@lru_cache(None)
def paint(name):
    orig, _, origin = r.part(name)
    h, w = orig.shape[:2]
    y, x = np.mgrid[0 : h + 10 : 0.5, 0 : w + 10 : 0.5].astype("f")
    m = brush(SHAPES[name], x.shape)
    margin = cv.distanceTransform(np.uint8(m > 112), cv.DIST_L2, 5) * 0.5
    im = np.full((*x.shape, 3), rgb("982322"), "f")

    def glaze(color, weight, cx, cy, rx, ry):
        blend(
            im, color, weight * np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2))
        )

    glaze("de402b", 1, w * 0.5, h * 0.42, w * 0.58, h * 0.8)
    if name == "thigh":
        glaze("fc693d", 0.63, 144, 114, 78, 94)
        glaze("f55532", 0.72, 135, 268, 88, 42)
        glaze("9a251b", 0.58, 91, 211, 44, 25)
    if name == "curl":
        glaze("ff6542", 0.7, 73, 31, 72, 42)
        glaze("9d1c1b", 0.72, 117, 117, 72, 37)
    if name == "arm":
        glaze("f95b32", 0.65, 130, 63, 107, 78)
        glaze("ff6a39", 0.56, 169, 148, 38, 51)
    if name == "kick":
        glaze("ff6032", 0.47, 55, 79, 66, 71)
    # Reuse only mid-tones, excluding the old black cuts and isolated fibres.
    grain = cv.remap(
        cv.GaussianBlur(orig, (5, 5), 1.1),
        x,
        y,
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )
    blend(
        im,
        grain,
        0.24 * ease((margin - 6) / 9) * ease((grain[..., 0].astype("f") - 130) / 54),
    )
    blend(im, "841b1a", 0.53 * ease((20 - margin) / 18))
    blend(
        im,
        "ff874e",
        0.41
        * ease((margin - 2) / 3)
        * ease((9 - margin) / 4)
        * np.maximum(0, cv.Sobel(margin, cv.CV_32F, 0, 1) * 0.25),
    )
    for color, amount, style in [("ffab63", 0.41, GLOSS), ("801815", 0.42, FOLD)]:
        for stroke in style[name]:
            blend(
                im,
                color,
                cv.GaussianBlur(brush(stroke, x.shape), (7, 7), 1.4) * (amount / 255),
            )
    for stroke in INK[name]:
        blend(im, "651715", brush(stroke, x.shape) * (0.94 / 255))
    if name == "kick":
        beans(
            im,
            x,
            y,
            [
                (28, 60, 7, 10, -0.42),
                (39, 42, 8, 10, -0.24),
                (58, 39, 9, 11, -0.22),
                (57, 77, 18, 21, -0.48),
            ],
        )
    blend(im, "57161a", ease((3.1 - margin) / 1.5))
    return im, m, origin


@lru_cache(3)
def foot(t):
    im, m, o = paint("thigh")
    im = im.copy()
    # Roll the pad from under the outer toe. The toe seams shorten as the sole is shown.
    patch = im[460:, 200:]
    y, x = np.mgrid[0 : patch.shape[0], 0 : patch.shape[1]].astype("f") * 0.5
    x += 100
    y += 230
    if t < 1:
        for shape in CREASES:
            blend(patch, "631413", (1 - t) * brush(shape, m.shape)[460:, 200:] / 255)
    if t > 0:
        v = 290 + (y - (317 - 27 * t)) / (0.08 + 0.92 * t)
        pad = patch.copy()
        beans(
            pad,
            x,
            v,
            [
                (194, 291, 11, 10, -0.6),
                (178, 266, 10, 10, -0.38),
                (179, 313, 10, 11, 0.1),
                (142, 290, 19, 21, -0.65),
            ],
        )
        for line in (
            "203 275/198 277 195 275 188 276/199 273 202 273 206 268",
            "205 311/201 307 196 305 189 303/195 303 203 304 208 309",
        ):
            blend(pad, "711717", brush(line, m.shape)[460:, 200:] / 255 * 0.88 * t)
        rim = cv.distanceTransform(np.uint8(m > 127), cv.DIST_L2, 5)[460:, 200:]
        blend(patch, pad, ease((rim - 7) / 5) * min(1, t * 6))
    return np.uint8(im), m, o


class Sheet(r.Sheet):
    def __init__(self, width, f):
        super().__init__(width)
        self.f = f

    def paint(self, image, alpha, source, target, offset=(0, 0), pad=35, depth=0):
        # V45 draws a temporary bridge before each limb (four-corner patch).
        # Omit the buried hip cap and soften the outline at the two shoulder sockets.
        if len(target) == 4 and depth == 0.34:
            if self.joint == "hip":
                return
            # A solid inked edge follows the deltoid, even at maximum extension.
            d = cv.GaussianBlur(
                cv.distanceTransform(np.uint8(alpha > 127), cv.DIST_L2, 5),
                (11, 11),
                1.95,
            )
            alpha = np.uint8(255 * ease((d - 0.6) / 1.2))
            image = cv.GaussianBlur(image, (7, 7), 1.2).astype("f")
            blend(image, "681818", ease((4.1 - d) / 1.8))
            image = np.uint8(image)
        super().paint(image, alpha, source, target, offset, pad, depth)

    def layer(self, art, source, target, **kw):
        if art is r.part("tail"):
            return super().layer(art, source, target, **kw)
        if art is r.part("sole"):
            return
        name = next(n for n in SHAPES if art is r.part(n))
        if name == "thigh":
            t = smooth((self.f - 57) / 25)
            target = target + [-57 * t, 26 * t]
            target[:5, 1] += [22 * t, 12 * t, 16 * t, 18 * t, 20 * t]
            target[:5, 0] -= [19 * t, 19 * t, 26 * t, 19 * t, 19 * t]
            target[6:14] += (
                np.float32(
                    [
                        [7, -4],
                        [-2, -6],
                        [-12, -7],
                        [-5, 1],
                        [0, 2],
                        [2, 2],
                        [5, 1],
                        [-1, -3],
                    ]
                )
                * t
            )
            image, m, origin = foot(smooth((self.f - 69) / 17))
        else:
            image, m, origin = paint(name)
        self.paint(np.uint8(image), m, (source - origin) * 2, target, **kw)
