"""Ink at delivery scale. Live curves for the spine, cuffs, hem and tail."""

import math
import sys
from functools import lru_cache
from pathlib import Path

import aggdraw
import cv2 as cv
import numpy as np
from chart import Pose, key
from PIL import Image
from pins import register

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "v51"))
from studio import Desk


def ink(w, h):
    d = Desk.__new__(Desk)
    d.origin(scale=2)
    d.image = Image.new("RGB", (2048, 2048), (22, 255, 11))
    return d


def finish(d, w, h):
    a = np.array(d.image.crop((0, 0, w * 2, h * 2)))
    m = np.clip((a[:, :, 0].astype(float) - a[:, :, 1] + 233) / 228, 0, 1)
    m = np.where(a[:, :, 1] > a[:, :, 0] + 5, m, 1)
    return np.uint8(
        np.dstack([np.clip(a - (1 - m[:, :, None]) * [22, 255, 11], 0, 255), m * 255])
    )


@lru_cache(None)
def coat():
    d = ink(476, 316)
    p = d.paint
    # The flank tucks behind the leading sleeve, the red belly stays visible below.
    p(
        "M49 149 Q42 40 193 44 L352 52 C485 40 487 254 381 259 Q283 293 165 261 L174 270 Q69 256 49 149Z",
        (209, 193, 139, 98, "ea4726", "89131b"),
        1,
        5,
    )
    p(
        "M160 230 Q254 231 313 212 L296 230 Q335 211 397 204 Q350 230 367 243 L344 240 Q273 267 237 255 L246 260 Q194 255 160 230",
        "7c1a16",
        0.67,
    )
    # Same two gilded scallops as 01. Keep the front return under the collar.
    p(
        "M13 214 C32 170 34 98 90 62 Q121 33 234 31 Q331 21 380 38 Q424 49 425 136 Q407 238 317 228 L328 235 Q283 248 239 234 Q167 271 143 245 Q46 268 13 214Z",
        (162, 100, 200, 125, "fc572a", "9b171a"),
        1,
        5.4,
    )
    p(
        "M57 165 C97 160 157 136 161 83 Q201 154 269 111 Q322 155 380 88 Q344 174 257 149 Q169 176 152 124 Q99 177 57 165",
        "8d1419",
        0.58,
    )
    p(
        "M43 159 Q71 190 130 158 Q185 205 241 160 Q296 182 362 140 L366 159 Q307 200 242 180 Q183 228 127 181 Q74 217 36 179Z",
        (216, 169, 193, 39, "fff29d", "d77c31"),
        1,
        4,
    )
    p(
        "M46 181 Q87 215 127 181 Q182 227 243 180 L303 191 Q277 197 245 188 Q177 234 127 191 Q83 221 46 181",
        "6d1516",
        0.54,
    )
    p(
        "M68 98 Q128 132 163 79 Q221 118 280 84 Q339 110 381 58 L392 83 Q330 138 281 104 Q222 145 164 103 Q104 154 59 117Z",
        (188, 109, 187, 44, "fff3a7", "df832c"),
        1,
        4,
    )
    p(
        "M65 111 Q108 147 163 95 Q208 132 262 104 Q217 140 164 104 Q105 156 65 111 M136 170 Q181 212 234 173 Q190 217 136 170",
        "fff9d0",
        0.85,
    )
    p(
        "M133 47 C64 44 89 117 124 96 C157 74 111 59 110 81 Q111 90 122 82 Q116 77 125 77 C135 81 120 98 107 88 Q83 61 133 47 M151 77 Q157 49 208 48 Q257 69 240 87 Q221 103 197 83 Q214 95 223 78 Q231 54 206 57 Q172 56 151 77 M283 80 C255 68 303 31 314 62 C321 88 281 85 293 63 C291 85 315 68 302 61 Q290 53 283 80",
        "ffdb75",
    )
    p(
        "M60 153 Q70 130 101 139 C133 152 75 183 81 151 C91 137 109 153 91 156 Q105 146 88 151 Q83 166 106 151 Q85 133 60 153 M136 148 Q163 107 200 153 C224 192 149 188 168 151 Q180 135 191 155 Q195 165 178 162 Q190 157 181 152 Q165 170 189 170 C218 163 169 109 136 148 M218 159 Q259 153 259 122 Q267 142 285 149 Q271 145 254 151 Q245 161 218 159 M107 201 Q121 194 125 191 Q142 211 169 214 Q148 241 98 222 L107 226 Q67 222 56 199 Q84 216 109 214 L100 210 Q135 220 139 213Z M209 217 Q250 189 274 199 C306 209 281 227 270 219 Q258 212 274 206 Q268 217 279 213 Q271 195 209 217",
        "ffcf63",
    )
    p(
        "M75 78 Q98 39 202 36 Q98 38 75 78 M266 43 Q327 28 369 42 Q296 36 266 43",
        "ff9f59",
        0.9,
    )
    p(
        "M12 207 Q58 237 122 220 Q176 256 230 212 Q338 239 365 163 L418 157 Q403 223 339 233 L347 236 Q304 255 257 244 L267 250 Q245 251 230 245 Q174 287 115 248 L124 258 Q84 260 49 245 L55 251 Q13 240 19 228 L11 229 L17 222Z",
        (189, 224, 143, 47, "fffcdf", "e4a481"),
        1,
        4.7,
    )
    p(
        "M17 214 Q73 241 122 223 Q177 260 234 216 Q302 236 349 194 Q338 222 288 233 L308 235 Q277 242 232 232 Q176 273 119 235 Q67 254 17 214",
        "fff7e1",
    )
    p(
        "M326 83 Q315 143 273 164 Q289 252 347 224 Q405 208 435 132 L388 53Z",
        (340, 131, 56, 89, "ffefcf", "da9577"),
        1,
        4.3,
    )
    p(
        "M327 88 Q331 153 290 163 Q302 211 357 198 Q404 161 415 109 L357 58Z",
        (341, 154, 64, 60, "ec4824", "95131a"),
        1,
        4,
    )
    p(
        "M301 160 Q336 197 359 162 Q367 135 340 145 Q329 154 345 156 Q340 145 352 151 C359 174 308 181 327 147 Q341 122 395 148 Q356 123 354 99 Q357 121 345 131 Q321 123 301 160",
        "ffcd64",
    )
    return finish(d, 476, 316)


@lru_cache(None)
def limb(front):
    d = ink(200, 278)
    p = d.paint
    # Arm axis (100,20) to (100,209). A single sleeve includes the folded elbow.
    p(
        "M34 76 Q37 16 94 11 Q172 11 164 101 L154 172 Q168 199 149 220 Q165 266 111 267 Q30 276 42 215 L37 210 L42 194 Q24 155 34 76Z",
        (93, 88, 71, 136, "f5542b", "85141a"),
        1,
        5,
    )
    p(
        "M45 77 Q49 116 77 113 L67 108 C96 119 113 76 150 87 L154 96 Q133 92 115 112 Q79 153 43 120Z",
        "a0211c",
    )
    p(
        "M34 98 Q47 137 82 116 Q114 80 164 103 L163 121 Q122 103 96 135 Q55 163 31 119Z",
        (95, 113, 57, 33, "fff1a0", "dc8435"),
        1,
        4,
    )
    p(
        "M46 119 Q74 146 106 106 Q126 93 156 108 Q133 93 104 122 Q69 157 46 119",
        "fffedf",
        0.67,
    )
    if front:
        p(
            "M54 154 C122 171 106 110 137 125 C160 149 106 154 128 132 Q129 141 136 138 Q134 123 119 141 C102 166 93 177 54 154 M44 80 Q85 47 96 87 C102 116 54 110 67 84 Q80 72 87 89 Q78 78 74 91 Q81 108 90 87 Q87 66 44 80",
            "ffce63",
        )
    p(
        "M37 153 C54 161 59 182 93 169 Q121 141 155 158 L160 178 Q128 167 107 189 Q67 213 37 175Z",
        (82, 166, 76, 21, "ffe99a", "d78834"),
        1,
        4.2,
    )
    # Toes overlap rather than separating at the middle of the wrist.
    p(
        "M49 203 Q52 177 134 183 C158 205 179 209 173 238 Q168 256 148 256 Q133 271 99 265 Q72 273 51 262 C22 252 31 216 49 203Z",
        (106, 223, 67, 43, "f06033", "961d1b"),
        1,
        4.8,
    )
    p(
        "M42 238 Q59 211 85 227 Q109 202 141 221 Q150 215 167 218 Q150 196 141 194 L55 196Z",
        "75131a",
        0.55,
    )
    p(
        "M48 254 Q63 264 80 257 Q65 232 86 224 Q74 239 90 260 Q86 270 61 265Z M92 263 Q130 269 128 242 Q126 223 107 223 Q131 220 132 240 Q138 266 117 266Z M139 220 Q151 225 152 251 Q169 224 139 220",
        "781315",
    )
    p(
        "M42 242 Q55 220 73 230 Q54 228 42 242 M83 242 Q89 213 114 230 Q94 225 83 242 M129 221 Q145 216 149 234 Q141 220 129 221",
        "ffad64",
        0.7,
    )
    p(
        "M35 173 Q81 208 112 172 Q125 166 157 172 L165 178 L161 180 Q178 189 164 199 L168 201 Q146 211 124 201 L132 206 Q109 203 91 217 Q58 234 37 220 L44 219 Q28 216 36 204 L31 207 Q23 190 35 173Z",
        (84, 190, 62, 33, "fffbde", "cf886a"),
        1,
        4.5,
    )
    p(
        "M36 177 Q79 212 114 176 L145 174 Q136 181 135 189 L141 184 Q138 193 155 196 Q140 200 122 193 L126 198 Q103 196 94 207 L97 200 Q68 227 40 214 L51 213 Q30 204 36 177",
        "fff6e2",
    )
    return finish(d, 200, 278)


@lru_cache(None)
def brush():
    d = ink(204, 198)
    p = d.paint
    p(
        "M22 88 Q46 35 104 29 L96 39 Q140 38 172 11 Q171 60 149 75 L160 69 Q180 64 184 59 C195 119 160 168 101 170 L111 176 Q65 183 29 153 L32 162 Q10 143 10 117 Q8 96 25 72Z",
        (114, 76, 89, 97, "f17542", "9e1c1b"),
        1,
        4.6,
    )
    p(
        "M16 114 Q37 70 78 57 L71 64 Q114 56 158 33 Q148 52 125 68 L135 65 Q100 83 92 92 L94 83 Q63 78 41 109 L46 97Z",
        "ff9255",
        0.53,
    )
    p(
        "M50 77 Q81 46 121 49 L107 54 Q140 50 158 34 Q132 60 101 62 L113 57Z M79 122 Q104 106 139 90 L125 102 L169 82 Q148 123 103 131 L111 126 L69 143Z",
        "fa834e",
        0.62,
    )
    p(
        "M20 122 Q42 165 93 165 L84 159 Q149 165 174 108 Q137 144 95 142 L112 132 Q48 155 20 122",
        "911f1e",
        0.69,
    )
    p(
        "M28 110 Q38 77 67 68 Q52 72 28 110 M39 108 Q74 70 111 64 Q63 82 39 108 M71 148 Q103 124 142 114 Q90 132 71 148",
        "ffc78a",
        0.65,
    )
    return finish(d, 204, 198)


def splat(img, tex, box, fn, shade=1):
    scale = img.shape[1] / 1280
    x0, y0, x1, y1 = np.int32(np.array(box) * scale)
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, img.shape[1]), min(y1, img.shape[0])
    if x0 >= x1 or y0 >= y1:
        return
    # Compute smooth surface coordinates on a finer grid than the deformation.
    w, h = x1 - x0, y1 - y0
    x, y = np.meshgrid(
        np.linspace(x0, x1 - 1, w // 4 + 1, dtype="f") / scale,
        np.linspace(y0, y1 - 1, h // 4 + 1, dtype="f") / scale,
    )
    u, v = fn(x, y)
    m = cv.resize(
        np.float32(np.stack([u, v], axis=-1)) * 2, (w, h), interpolation=cv.INTER_LINEAR
    )
    pix = cv.remap(tex, m, None, cv.INTER_LINEAR)
    rgb = img[y0:y1, x0:x1]
    rgb[:] = np.clip(
        pix[:, :, :3] * np.float32(shade)
        + rgb * (np.float32(255 - pix[:, :, 3:]) / 255),
        0,
        255,
    ).astype("uint8")


def shadow(image, x, y, w, h, strength):
    s = image.shape[1] / 1280
    x, y, w, h = x * s, y * s, w * s, h * s
    l, r = max(0, int(x - 2 * w)), int(x + 2 * w)
    a, b = max(0, int(y - 2 * h)), int(y + 2 * h)
    rgb = image[a:b, l:r]
    u, v = np.ogrid[a : a + len(rgb), l : l + rgb.shape[1]]
    k = (strength * np.exp(-1.7 * (((u - y) / h) ** 2 + ((v - x) / w) ** 2)))[
        :, :, None
    ]
    rgb[:] = rgb + (np.float32([134, 53, 24]) - rgb) * k


def tail(img, p, front=False):
    # Bowed spine, paired cubic spans. The darker fold travels down the outside.
    from scipy.interpolate import CubicSpline

    pts = np.array([p.root, *p.tail])
    # Tuck the shaft behind the haunch, lower sweep then crosses in front of feet.

    lag = key(
        p.f, (0, 0), (57, 0), (73, 1), (86, 1), (95, 0), (108, 0), (112, 1), (116, 0)
    )[0]
    pts[-2:, 0] -= lag * 36
    pts[-2:, 0] -= key(
        p.f,
        (0, 0),
        (91, 0),
        (94, 62),
        (98, 140),
        (101, 137),
        (105, 153),
        (110, 90),
        (114, 0),
    )[0]
    pts[-1, 1] += key(p.f, (0, 0), (96, 0), (105, 55), (109, 25), (112, 0))[0]
    pts[1:3, 0] -= lag * 20
    pts[1, 0] -= key(p.f, (0, 0), (82, 0), (95, 47), (108, 74), (112, 0))[0]
    # The tuft curves past the tip of the hock; keep the inside radius wider than the hair.
    pounce = key(p.f, (0, 0), (88, 0), (98, 1), (109, 1), (117, 0))[0]
    pts[1, 1] += pounce * 19
    pts[1, 0] -= pounce * 31
    pts[2] += pounce * (pts[2] * -1 + [pts[4, 0] - 177, pts[4, 1] - 26])
    pts[3] += pounce * (pts[3] * -1 + [pts[4, 0] - 78, pts[4, 1] + 4])
    pts[4, 0] = max(172, pts[4, 0])
    pts[4, 1] = min(594, pts[4, 1])
    pts[2:4, 1] = np.minimum(pts[2:4, 1], 602)
    # The swing is driven by the shaft rather than the screen-facing tip.
    pts[3] = 0.55 * pts[3] + 0.45 * (0.42 * pts[2] + 0.58 * pts[4])
    # Keep the inner edge open as the tip slips around the hind foot.
    if 109 < p.f < 117:
        pts[1:4] = key(
            p.f,
            (109, 420, 514, 537, 589, 638, 597),
            (110, 416, 496, 482, 588, 581, 596),
            (111, 405, 478, 421, 574, 508, 597),
            (112, 391, 466, 372, 555, 437, 593),
            (113, 401, 452, 352, 540, 402, 587),
            (114, 448, 456, 374, 521, 397, 575),
            (115, 511, 458, 404, 505, 407, 560),
            (116, 553, 462, 433, 498, 412, 528),
            (117, 568, 455, 469, 468, 424, 472),
        ).reshape(3, 2)
    dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    t = np.linspace(0, dist[-1], 82)
    arc = CubicSpline(dist, pts, bc_type="natural")
    q = arc(t)
    n = arc(t, 1)[:, ::-1] * [-1, 1]
    n /= np.linalg.norm(n, axis=1)[:, None]
    w = np.interp(t / t[-1], [0, 0.21, 0.65, 0.9, 1], [24, 30, 36, 32, 24])
    s = img.shape[1] / 1280

    def ribbon(i, j, a, b, col):
        if front:
            i = max(i, cut)
        if i >= j - 1:
            return
        left = (q + n * (w * a)[:, None])[i:j]
        right = (q + n * (w * b)[:, None])[i:j]
        cv.fillPoly(
            img, [np.int32(np.vstack((left, right[::-1])) * s * 16)], col, cv.LINE_AA, 4
        )

    cut = int(np.searchsorted(t, dist[1])) + 5
    ribbon(0, 82, -1, 1, (88, 18, 20))
    ribbon(0, 82, -0.91, 0.91, (159, 35, 28))
    ribbon(7, 81, -0.73, 0.76, (192, 49, 31))
    k = np.sin(np.linspace(0, np.pi, 82))
    ribbon(1, 81, -0.16 - k * 0.39, -0.16 + k * 0.46, (218, 73, 43))
    ribbon(
        27,
        76,
        0.26,
        0.26 + 0.15 * np.sin(np.clip((t / t[-1] - 0.33) * 5.3, 0, np.pi)),
        (242, 108, 61),
    )
    # Taper the clumps along the tangent, well clear of the tightest bend.
    for i, j, direction in [
        (14, 27, 1),
        (28, 39, -1),
        (44, 55, 1),
        (50, 65, -1),
        (56, 66, 1),
    ]:
        if front and i < cut:
            continue
        run = np.linspace(0, 1, j - i)
        half = np.sin(run * np.pi) * (0.20 if direction == 1 else 0.25)
        stripe = 0.31 + run * 0.5
        ribbon(
            i,
            j,
            np.pad((stripe - half) * direction, (i, 82 - j)),
            np.pad((stripe + half) * direction, (i, 82 - j)),
            (247, 124, 66) if direction == 1 else (177, 39, 29),
        )
    x, y = pts[-1]
    theta = np.deg2rad(
        key(
            p.f,
            (0, -41),
            (8, -67),
            (20, -22),
            (28, -43),
            (39, -74),
            (51, -42),
            (59, -109),
            (64, -167),
            (70, -278),
            (76, -322),
            (83, -333),
            (90, -310),
            (95, -332),
            (101, -338),
            (106, -352),
            (112, -307),
            (117, -214),
            (122, -131),
            (128, -73),
            (138, -17),
            (147, -65),
            (155, -68),
            (161, -35),
        )[0]
    )
    c, r = math.cos(theta) * 1.055, math.sin(theta) * 1.055
    splat(
        img,
        brush(),
        (x - 142, y - 142, x + 142, y + 142),
        lambda u, v: (96 + (u - x) * c + (v - y) * r, 101 + (v - y) * c - (u - x) * r),
    )


def legs(img, p, i):
    foot, h = p.feet[i]
    front = i % 2
    start = (p.chest if front else p.hip) + np.array(
        [
            (-28 if i == 3 else 13) if front else (71 if i == 0 else 0),
            -6 if i < 2 else -4,
        ]
    )
    if i == 1:
        start[0] += key(
            p.f, (0, 20), (71, 35), (101, 52), (113, 95), (132, 78), (151, 34)
        )[0]
    # Paw flex leads into the tuck. Turn only the airborne wrist.
    r = foot - start
    dist = max(68, np.linalg.norm(r))
    dx, dy = r / dist
    width = (0.89 if i < 2 else 1.02) * (0.95 if not front else 1)
    # The elbow takes up the change in reach. Do not bend the toe box.
    angle = np.clip(np.arctan2(dx, dy), -1.62, 1.62) * min(1, h * 1.38)
    if i == 1:
        angle += key(p.f, (0, 0), (104, 0), (107, 0.54), (110, 0))[0]
    c, s = np.cos(angle), np.sin(angle)
    bend = (1 if front else -1) * (6 + np.clip((158 - dist) * 0.15, 0, 13))

    def coord(x, y):
        a, b = x - foot[0], y - foot[1]
        v = a * s + b * c
        u = a * c - b * s
        k = np.clip((-v - 65) / max(70, dist * c * dy + dist * s * dx - 65), 0, 1)
        u -= k * ((-r[0]) * c + r[1] * s)
        v -= np.minimum(0, v + 65) * (1 - np.clip(175 / max(58, dist - 65), 0.88, 1.6))
        return 99 + u / width + bend * np.sin(np.pi * k), v + 267

    bounds = [
        min(start[0], foot[0]) - 154,
        min(start[1], foot[1]) - 142,
        max(start[0], foot[0]) + 141,
        max(start[1], foot[1]) + 136,
    ]
    splat(img, limb(front), bounds, coord, 1 if i >= 2 else [0.80, 0.71, 0.72])


def trunk(img, p):
    x, y = p.hip
    c, d = p.chest
    # Cloth across the back. The hem trails the pressure at the shoulders.
    trail = key(
        p.f,
        (0, 0),
        (39, 4),
        (68, -10),
        (82, 0),
        (93, -8),
        (99, 21),
        (107, -10),
        (114, -18),
        (120, 9),
        (128, 0),
        (147, 7),
        (158, 0),
    )[0]

    def coord(a, b):
        k = np.clip((a - x) / (c - x), 0, 1)
        bottom = y + (d - y) * k
        v = b - bottom
        z = np.clip((v + 90) / 240, 0, 1)
        tuck = key(
            p.f, (0, 0), (52, 0), (76, 1), (92, 1), (99, 0), (117, 0.48), (135, 0)
        )[0]
        return (a - x) * 302 / (c - x) + 102 + z * (trail * 0.5 - 18 * tuck), v * (
            1.1 + 0.16 * tuck
        ) + 154 - np.sin(k * np.pi) * (z * trail - 8 * tuck)

    splat(img, coat(), (x - 185, min(y, d) - 188, c + 159, max(y, d) + 172), coord)


# Perspective keys use whole inked heads, including the jaw and the cheek.
heads = {
    "01": (
        (475, 325),
        0.86,
        0,
        [(405, 301, 45, 52), (625, 281, 31, 42)],
        "M180 10 L790 10 L768 521 L652 568 L592 551 L552 612 L545 622 L485 580 L482 586 L439 555 L441 565 L416 548 L399 515 L408 467 L373 470 L325 454 L300 432 L291 386 L272 372 L197 365Z",
    ),
    "front": (
        (411, 325),
        0.872,
        0,
        [(311, 303, 39, 45), (526, 303, 40, 45)],
        "M124 13 L688 11 L680 357 L642 394 L627 430 L606 440 Q583 461 555 455 L552 455 L549 500 L544 518 L519 545 L520 533 L502 550 L500 549 L483 565 L475 551 L462 574 L438 589 L417 616 L389 583 L394 591 L367 565 L368 576 L341 562 L321 539 L318 534 L315 552 L304 539 L289 514 L287 492 L294 453 L271 455 L278 449 Q246 454 227 436 L229 434 Q208 423 206 383 L213 388 L220 370 L225 361 L219 367 L212 366 L212 356 Q189 349 192 309 Q194 284 212 281 L230 264 L195 245 L158 206Z",
    ),
    "05": ((442, 338), 1.15, -24),
    "06": ((498, 313), 1.45, 24),
}


@lru_cache(None)
def portrait(n):
    path = ROOT.parent / ("v51" if n in ["01", "05"] else "v52") / "art" / f"{n}.png"

    a = np.array(
        Image.open(path).convert("RGB").resize((1600, 1600), Image.Resampling.LANCZOS)
    )
    matte = Image.new("L", (1600, 1600))
    g = aggdraw.Draw(matte)
    g.settransform((2, 0, 0, 0, 2, 0))
    g.symbol((0, 0), aggdraw.Symbol(heads[n][-1]), None, aggdraw.Brush("white"))
    g.flush()
    _, _, blue = cv.split(a)
    # Only flood from paper. No white fur or pupil highlights are keyed out.
    m = cv.erode(
        np.uint8((blue > 161) & (a[:, :, 1] > 189) & (a[:, :, 0] > 215)),
        np.ones((3, 3), np.uint8),
    )
    cv.floodFill(m, None, (0, 0), 2)
    alpha = cv.GaussianBlur(
        np.array(matte) * cv.erode(np.uint8(m != 2), np.ones((3, 3), np.uint8)),
        (3, 3),
        0.62,
    )
    if n in ("01", "front"):
        inner = cv.erode(alpha, np.ones((5, 5), np.uint8))
        edge = (alpha - inner)[:, :, None] / 255.0
        a = np.uint8(a + edge * ([100, 25, 19] - np.float32(a)) * 0.85)
    return np.dstack((np.uint8(a * (alpha[:, :, None] / 255)), alpha))


def blink(n, lid):
    src = portrait(n)
    if lid < 0.025:
        return src
    dst = src.copy()
    for ex, ey, rx, ry in heads[n][3]:
        rx *= 1.09
        ry *= 1.03
        l, r, t, b = np.int32(
            [
                2 * (ex - rx * 1.22),
                2 * (ex + rx * 1.22),
                2 * (ey - ry * 1.23),
                2 * (ey + ry * 1.21),
            ]
        )
        x, y = np.meshgrid(
            (np.arange(l, r) / 2 - ex) / rx, (np.arange(t, b) / 2 - ey) / ry
        )
        edge = -1.20 + 2.45 * lid - 0.12 * x * x
        disk = 1.04 - x * x
        limit = np.minimum(disk - y * y, edge - y)
        if n == "01" and ex > 500:
            limit = np.minimum(limit, x + 0.80 - 0.18 * y)
        mix = np.clip(limit * 32, 0, 1)[:, :, None]
        k = (0.49 + 0.27 * y + 0.22 * x * x)[:, :, None]
        cream = [255, 246, 216] + k * [-37, -87, -89]
        shade = (
            np.clip((y - np.minimum(0.35, edge) + 0.08 + 0.24 * x * x) * 16, 0, 1)[
                :, :, None
            ]
            * np.clip((np.minimum(0.35, edge) + 0.08 - 0.24 * x * x - y) * 18, 0, 1)[
                :, :, None
            ]
        )
        pixels = dst[t:b, l:r, :3]
        pixels[:] = pixels * (1 - mix) + mix * (cream + shade * ([88, 19, 18] - cream))
    return dst


def face(img, p):
    x, y, w, r, gx, gy, jaw = p.face
    n = "front" if abs(w) < 0.32 else "01"

    (ox, oy), s, base, eyes, _ = heads[n]
    flip = n == "01" and w < 0
    direction = -1 if flip else 1
    theta = np.radians(r - base)
    cos, sin = np.cos(theta) / s, np.sin(theta) / s
    y -= key(
        p.f,
        (0, 0),
        (54, 0),
        (67, 39),
        (90, 44),
        (96, 20),
        (102, 22),
        (110, 65),
        (118, 66),
        (132, 49),
        (144, 0),
    )[0]
    jaw = (
        key(p.f, (0, 0), (52, 0), (72, 0.88), (90, 0.88), (97, 0))[0] * (1 - jaw) + jaw
    )
    tex = blink(n, p.lid)
    correct = register(n, w, p.f, heads, key)

    def coord(a, b):
        u = ox + direction * ((a - x) * cos + (b - y) * sin)
        v = oy + (b - y) * cos - (a - x) * sin
        if correct is not None:
            du, dv = cv.remap(
                correct,
                np.float32(u / 7),
                np.float32(v / 7),
                cv.INTER_LINEAR,
                borderMode=cv.BORDER_REPLICATE,
            ).transpose(2, 0, 1)
            u += du
            v += dv
        # Offset features according to depth, keeping the far cheek behind the nose.
        if n in ["01", "front"]:
            t = max(direction * w - 1, 0) if n == "01" else 0
            du = (u - ox) / 245
            u = u - t * (85 - 72 * np.minimum(1.16, du**2))
            v = v - t * du * 8
            # Compress the jaw only below the moustache
            v += np.clip((v - 397) / 80, 0, 1) * (1 - jaw) * 51
            v += (
                p.ear
                * np.clip((225 - v) / 133, 0, 1)
                * np.clip((abs(u - ox) - 87) / 77, 0, 1)
            )
            u += (
                p.ear
                * 1.05
                * np.clip((228 - v) / 128, 0, 1)
                * np.clip((ox - u - 71) / 70, 0, 1)
            )
            v += (
                np.clip((v - 380) / 76, 0, 1)
                * np.clip((495 - v) / 54, 0, 1)
                * du
                * p.ear
                * 0.36
            )

        for ex, ey, rx, ry in eyes:
            q = ((u - ex) / (rx * 1.13)) ** 2 + ((v - ey) / (ry * 1.04)) ** 2
            k = np.clip(1.38 - q, 0, 1)
            u -= k * gx * direction * rx * 0.36 * (1 - p.lid)
            v -= k * gy * ry * 0.19 * (1 - p.lid)

        return u, v

    splat(img, tex, (x - 391, y - 365, x + 391, y + 371), coord)


def render(f, width):
    p = Pose(f)
    img = np.full((width * 9 // 16, width, 3), [255, 248, 237], np.uint8)
    shadow(img, p.hip[0] + 142, 591, 356, 42, 0.14)
    for i, (pt, h) in enumerate(p.feet):
        shadow(
            img,
            pt[0],
            [601, 600, 632, 645][i] if h else pt[1],
            75 + h * 15,
            13 + 15 * h,
            0.37 * (1 - h * 0.87),
        )
    tail(img, p)
    for i in range(3):
        legs(img, p, i)
    trunk(img, p)
    legs(img, p, 3)
    if 61 <= f <= 113:
        # Redraw just the portion that actually crosses a paw, not the centre of a free span.
        over = img.copy()
        tail(over, p, True)
        mask = np.abs(img.astype(np.int16) - over).max(2) > 31
        img[mask] = over[mask]
    face(img, p)
    return img


def contact(out, frames, cols=4, width=416):
    result = np.vstack(
        [
            np.hstack([render(f, width) for f in frames[i : i + cols]])
            for i in range(0, len(frames), cols)
        ]
    )
    Image.fromarray(result).save(out, quality=94)


if __name__ == "__main__":
    contact(
        sys.argv[1],
        [
            0,
            20,
            26,
            30,
            32,
            39,
            49,
            59,
            64,
            66,
            78,
            90,
            94,
            96,
            99,
            104,
            107,
            111,
            115,
            120,
            129,
            140,
            148,
            161,
        ],
    )
