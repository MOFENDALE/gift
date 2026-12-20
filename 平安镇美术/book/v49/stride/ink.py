"""Gouache edges and independent ink sources. Coordinates in V4.2 originals."""

from functools import lru_cache
from math import atan2, cos, pi, radians, sin
from pathlib import Path

import cv2 as cv
import numpy as np
from brush import path
from PIL import Image

from .motion import bones, fw, tail

PAPER = (255, 249, 239)
INK = (83, 18, 12)
ROOT = Path(__file__).resolve().parents[2] / "v42/art"


@lru_cache(None)
def art(key):
    with Image.open(ROOT / (key + ".png")) as image:
        return np.array(image.convert("RGB"))


def fill(im, pts, c, edge=0, ink=INK):
    p = np.rint(np.array(pts) * 8).astype("i")
    cv.fillPoly(im, [p], c, cv.LINE_AA, shift=3)
    if edge:
        cv.polylines(im, [p], True, ink, edge, cv.LINE_AA, shift=3)


def blend(dst, src, w):
    w = np.clip(w, 0, 1).astype("f")
    cv.blendLinear(src, dst, w, 1 - w, dst=dst)


def paste(im, tile, x, y, shade=1):
    rgb, ma = tile
    x, y = int(x), int(y)
    h, w = ma.shape
    if shade != 1:
        rgb = cv.convertScaleAbs(rgb, alpha=shade)
    dst = im[y : y + h, x : x + w]
    h, w = dst.shape[:2]
    blend(dst, rgb[:h, :w], ma[:h, :w].astype("f") * (1 / 255.0))


def patch(rgb, ma, uv):
    return cv.remap(rgb, uv, None, cv.INTER_CUBIC), cv.remap(
        ma, uv, None, cv.INTER_LINEAR
    )


def xygrid(w, h):
    y, x = np.indices((h, w), "f")
    return x, y


def uvmap(u, v, w, h):
    return cv.resize(
        cv.merge((u.astype("f"), v.astype("f"))), (w, h), interpolation=cv.INTER_LINEAR
    )


def plume(im, p):
    # rear2 plume, local axis from the tail root towards the tuft.
    a, b = tail(p)
    dx, dy = b - a
    length = np.hypot(dx, dy)
    theta = atan2(dy, dx)
    # The brush curls back as the base pivots over the spine.

    X, Y = xygrid(251, 251)
    X = X * 3 - 375
    Y = Y * 3 - 375
    u = (X * cos(theta) + Y * sin(theta)) * 221 / length
    v = (-X * sin(theta) + Y * cos(theta)) / 0.99
    v += 16 * sin(p.f * 0.19) * np.sin(np.clip(u / 230, 0, 1) * pi)
    U = 260 + (-152 * u + 158 * v) / 219
    V = 495 + (-158 * u - 152 * v) / 219
    rgb, ma = tail_art()
    paste(
        im, patch(rgb, ma, uvmap(U, V, 753, 753)), round(a[0]) - 376, round(a[1]) - 376
    )


@lru_cache(None)
def tail_art():
    src = art("rear2")
    m = np.zeros(src.shape[:2], "uint8")
    fill(
        m,
        path(
            "113 342/113 371 153 396 156 394/156 373/199 394 181 444 231 455/254 463 293 447 292 495/292 522 269 535 241 521/194 537 121 542 92 491/114 492/77 485 65 449 73 409/92 426/77 399 97 352 113 342"
        ),
        255,
        2,
        255,
    )
    src = src.copy()
    src[src[:, :, 1] > 113] = INK
    return src, m


@lru_cache(None)
def sleeve():
    # Master between shoulder centre (96,76) and cuff (96,288).
    x, y = xygrid(192, 344)
    radial = np.maximum(0, 1 - ((x - 98) / 71) ** 2 - ((y - 161) / 180) ** 2)
    a = np.uint8([148, 26, 19] + radial[..., None] * [86, 36, 17])
    m = np.zeros(x.shape, "uint8")

    def brush(data, col, w=0):
        fill(a, path(data), col, w)

    arm = "29 247/34 214 21 186 29 154/20 113 18 95 28 55/44 -4 145 -5 162 63/182 115 152 165 161 214/165 241 154 278 141 291/50 293/27 278 29 247"
    fill(m, path(arm), 255, 4, 255)
    cv.polylines(a, [path(arm).astype("i")], True, INK, 4, cv.LINE_AA)
    brush("30 127/43 196 53 177 83 197/66 196 43 210 34 200/34 166", (161, 31, 21))
    brush("147 103/120 172 136 181 85 220/143 206 146 183 147 103", (255, 98, 48))
    brush("48 194/54 220 106 247 158 193/156 228 129 246 60 244", (161, 27, 17))
    for y0 in (186, 246):
        pts = path(
            "31 0/64 5 88 -18 97 -17/108 -17 142 2 158 0/171 2 165 25 159 24/135 25 110 12 97 6/80 13 48 31 29 22/20 19 21 3 31 0"
        )
        pts[:, 1] += y0
        fill(a, pts, (255, 176, 77), 4)
        fill(m, pts, 255, 3, 255)

        fill(
            a,
            path(
                "62 -5/77 -8 90 -16 97 -15/107 -15 132 0 146 1/130 1 110 -5 96 -9/78 -2 70 -2 62 -5"
            )
            + [0, y0],
            (255, 230, 142),
        )
    brush(
        "64 220/79 243 116 218 97 211/81 206 84 225 96 217/89 218 91 212 95 214/101 218 92 226 86 222/77 215 88 200 99 207/120 224 78 246 64 220",
        (255, 182, 91),
    )
    # Ivory tufts between the two gold bindings and the toes.
    fur = "31 268/54 278 78 256 98 253/122 264 132 271 160 271/162 282 169 290 176 293/172 296 168 297 164 295/169 304 161 312 148 315/151 309/134 318 113 321 101 315/106 323/62 326 52 311/54 318/33 317 19 305 24 296/12 295/30 280 31 268"
    fill(m, path(fur), 255, 4, 255)
    brush(fur, (220, 160, 132), 4)
    brush(
        "40 272/61 272 77 259 98 256/127 271 145 273 158 274/162 286 166 290 169 293/158 290/157 305 145 307 132 310/138 301/124 312 103 307 86 297/94 308/71 306 51 295 40 272",
        (255, 241, 217),
    )
    brush(
        "79 268/94 260 97 258 110 266/118 278 130 284 147 287/115 290 101 280 89 278/97 287/83 282 79 268",
        (255, 251, 231),
    )
    return a, m


def toe(im, p, i, shade):
    _v, yaw, _lift, pitch = p.feet[i]
    *_, w, foot = bones(p, i)
    # Three toe lobes go around the forefoot. Occluded toes disappear round
    # the far contour, while the heel is a single rounded pad in back.
    sx, cz = fw(yaw)
    x, y = np.rint(foot).astype(int)
    radius = 70 if i < 2 else 65
    ox = x - 118
    oy = y - 130
    a = im[oy : oy + 145, ox : ox + 236]
    k = sin(radians(pitch)) * sx
    X, Y = xygrid(236, 145)
    q = (X - 118) / radius
    tip = 130 - (X - 118) * k
    Y0 = tip - Y
    front = np.clip(cz * 1.3 + 0.55, 0, 1)
    r = (q - (w[0] - x) / radius * np.clip((Y0 - 20) / 90, 0, 1)) ** 2 + (
        (Y0 - 47) / 47
    ) ** 2
    # begin with the whole heel
    glow = np.clip(1 - ((X - 126) / 66) ** 2 - ((Y0 - 41) / 48) ** 2, 0, 1)
    rgb = np.uint8(([134, 20, 17] + glow[..., None] * [96, 33, 15]) * shade)
    for k0 in (-0.36, 0.36):
        mid = (
            k0 + sx * 0.37 - sx * (Y0 / 64) ** 2 * 0.33 + k0 * 0.31 * np.sin(Y0 * 0.058)
        )
        size = np.maximum(0, 1 - abs(mid) * 0.86)
        crease = np.abs(q - mid)
        r += 0.22 * front * np.maximum(0, 1 - crease * 6) * np.maximum(0, 1 - Y0 / 20)
        depth = np.clip((52 * size + 27 - Y0) * 0.053, 0, 1)
        depth *= np.maximum(0, 1 - (crease * 7) ** 2) * 0.43 + np.clip(
            (0.049 - crease) * 43, 0, 1
        )
        blend(rgb, np.full_like(rgb, INK), front * depth)
    blend(
        rgb,
        np.full_like(rgb, (255, 94, 45)),
        np.clip(1 - ((mid - q - 0.31) / 0.17) ** 2 - ((Y0 - 43) / 20) ** 2, 0, 1)
        * 0.6
        * front,
    )
    blend(a, np.full_like(a, INK), (1.13 - r) * 12)
    blend(a, rgb, (0.98 - r) * 14)


def leg(im, p, i, shade):
    u, v, w, _d = bones(p, i)
    toe(im, p, i, shade)
    # Quadratic centre line, with artwork sampled along local sleeve normals.
    dx, dy = w - u
    length = np.hypot(dx, dy)
    t = (w - u) / length
    n = np.array([t[1], -t[0]])
    offset = (v - (u + w) / 2) @ n
    origin = np.floor(np.minimum(u, w) - 145).astype("i")
    W, H = np.ceil(np.abs(w - u) + 290).astype("i")
    x, y = xygrid(W // 3, H // 3)
    x = (x + 0.5) * W / (W // 3) - 0.5 + origin[0] - u[0]
    y = (y + 0.5) * H / (H // 3) - 0.5 + origin[1] - u[1]
    a = x * t[0] + y * t[1]
    q = np.clip(a / length, 0, 1)
    b = x * n[0] + y * n[1] - offset * 0.8 * 4 * q * (1 - q)
    # pull the knuckles back under the cuff for a bent elbow
    m = 76 + np.minimum(a, 0) + 212 * q + np.maximum(0, a - length)
    tex, mask = sleeve()
    paste(im, patch(tex, mask, uvmap(b + 96, m, W, H)), *origin, shade)
