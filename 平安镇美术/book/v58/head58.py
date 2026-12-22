"""金绣。右向 0…2 沿用正侧原画，2…4 逐件绕向背面。"""

import math

import cv2 as cv
import head56
import numpy as np
from v58.portrait.parts import cheek, ear, front_ear, gold, horn, nape, temple

old = head56.old


def smooth(x, a, b):
    z = np.clip((x - a) / (b - a), 0, 1)
    return z * z * (3 - 2 * z)


def face(img, p):
    x, y, w, roll = map(float, p.face[:4])
    if (
        1.51 < w < 1.855
        and getattr(p, "yaw", 2) < 2
        and getattr(p, "t", None) == 0
        and not p.lid
        and not getattr(p, "grip", 0)
    ):
        from v58.portrait.angle import turn

        turn(img, p)
        return
    if w <= 2:
        head56.face(img, p)
        return
    t = min(2, w - 2)
    k = img.shape[1] / 1280
    x0, y0 = max(0, int((x - 314) * k)), max(0, int((y - 320) * k))
    x1, y1 = (
        min(img.shape[1], int((x + 314) * k)),
        min(img.shape[0], int((y + 320) * k)),
    )
    if x0 >= x1 or y0 >= y1:
        return
    height, width = y1 - y0, x1 - x0
    a = math.radians(roll)
    c, s = math.cos(a), math.sin(a)
    X, Y = np.meshgrid(
        (np.arange(1, width + 3, 3, dtype="f") + x0) / k - x,
        (np.arange(1, height + 3, 3, dtype="f") + y0) / k - y,
    )
    u, v = 264 + X * c + Y * s, 264 + Y * c - X * s
    dst = img[y0:y1, x0:x1]

    def full(z):
        return cv.resize(np.float32(z), (u.shape[1] * 3, u.shape[0] * 3))[
            :height, :width
        ]

    def layer(src, xx, yy, mask=None, line=False):
        # 局部取窗，原画以 2 倍绘制。
        good = (
            (xx >= -3)
            & (yy >= -3)
            & (xx < src.shape[1] / 2 + 3)
            & (yy < src.shape[0] / 2 + 3)
        )
        iy, ix = np.where(good)
        if ix.size == 0:
            return
        l, r = max(ix.min() - 1, 0), min(ix.max() + 2, u.shape[1])
        b, e = max(iy.min() - 1, 0), min(iy.max() + 2, u.shape[0])
        patch = dst[b * 3 : e * 3, l * 3 : r * 3]
        uv = cv.resize(
            np.float32(np.stack((xx[b:e, l:r], yy[b:e, l:r]), axis=2) * 2),
            ((r - l) * 3, (e - b) * 3),
        )
        ink = cv.remap(
            src, uv[: patch.shape[0], : patch.shape[1]], None, cv.INTER_LINEAR
        )
        if mask is not None:
            m = full(mask)[b * 3 : e * 3, l * 3 : r * 3]
            if line:
                edge = np.uint8(np.clip((2.5 - m) * 0.72, 0, 1) * ink[:, :, 3])
                ink[:, :, :3] = cv.add(
                    cv.multiply(
                        ink[:, :, :3], cv.merge([255 - edge] * 3), scale=1 / 255
                    ),
                    cv.merge([edge // 3, edge // 15, edge // 14]),
                )
            m = np.clip(m * k + 0.5, 0, 1)
            ink = cv.multiply(ink, cv.merge([m] * 4), dtype=cv.CV_8U)
        patch[:] = cv.add(
            ink[:, :, :3],
            cv.multiply(patch, cv.merge([255 - ink[:, :, 3]] * 3), scale=1 / 255),
        )

    def key(*values):
        return float(np.interp(t, np.linspace(0, 2, len(values)), values))

    ex = key(250, 189, 133, 107, 109)
    ey = key(265, 229, 206, 211, 214) - p.ear
    if t > 0.12:
        layer(ear(True), (u - ex) / key(0.55, 0.76, 0.92, 0.98, 1) + 103, v - ey + 169)
    if t > 0.48:
        qx = key(201, 188, 146, 110, 90)
        qy = key(270, 274, 282, 296, 304)
        layer(cheek(), (qx + 8 - u) / 0.41 + 112, (v - qy) / 0.56 + 204)
        shift = 10 * np.clip(1 - ((v - qy) / 44) ** 2 - ((u - qx) / 37) ** 2, 0, 1)
        layer(
            gold(),
            (qx - u - shift) / key(0.33, 0.4, 0.54, 0.72, 0.84) + 66,
            (v - qy) / 0.89 + 68,
        )
    # 头旋沿球面转出，鬓毛压住远侧耳根，晚于近眉离开。
    left = key(147, 82, 49, 23, 16)
    right = key(310, 330, 340, 352, 405, 457, 479, 496, 512)
    top = key(132, 90, 75, 87, 96)
    base = key(289, 385, 417, 433, 459)
    a, b = 16 + (u - left) * 496 / (right - left), 96 + (v - top) * 363 / (base - top)
    # 从旧侧稿的分界裁出角并绕底座转动，留一整套色光和三道金箍。
    hx = key(315, 365, 400, 386, 359, 344, 320, 289, 257)
    hy = key(34, 31, 32, 43, 51)
    lift = smooth(t, 0, 1.75)
    H = v - hy + 34
    G = 315 + (u - hx) + (85 - H) * 0.54 * lift
    U, V = project(G, H)
    # 在角与鬓毛交界下垫一片朱绒。
    rx = key(252, 277, 282, 268, 264)
    ry = key(212, 212, 222, 226, 231)
    layer(
        temple(),
        (u - rx) / key(0.55, 0.76, 0.85, 0.84, 0.84) + 222,
        (v - ry) / key(0.61, 0.81, 0.86, 0.81, 0.71) + 203,
        key(290, 345, 390, 416, 424) + 0.18 * (u - rx) - v,
    )

    # 近耳与钱环各有自己的半径。
    ex = key(175, 230, 288, 348, 391, 412, 424, 424, 419)
    ey = key(187, 190, 198, 205, 214) + p.ear
    cx = key(180, 237, 299, 365, 416, 430, 437, 440, 438)
    cy = key(261, 261, 261, 263, 269, 284, 296, 301, 304)

    def near(mask=None):
        layer(
            front_ear(round(smooth(t, 0.115, 0.56), 3)),
            (u - ex) / key(1, 0.94, 0.96, 1, 1) + 103,
            (v - ey) / key(1, 0.91, 0.99, 1, 1) + 169,
            mask,
        )

    def disk():
        w = key(0.91, 0.92, 0.88, 0.85, 0.84)
        shift = (
            10
            * smooth(t, 0.78, 1.58)
            * np.clip(1 - ((v - cy) / 44) ** 2 - ((u - cx) / 37) ** 2, 0, 1)
        )
        layer(gold(), (u - cx - shift) / w + 66, (v - cy) / 0.89 + 68)

    if t > 0.66:
        layer(horn(), U - 480, V - 40)
    if t >= 1.2:
        near()
    if t > 0.55:
        fall = smooth(t, 0.84, 1.32)
        dx = cx + 1 - 9 * fall
        layer(
            cheek(),
            (u - dx) / key(1, 0.69, 0.71, 0.54, 0.41) + 112,
            (v - cy) / key(0.43, 0.50, 0.66, 0.62, 0.56) + 204,
        )
    layer(nape(), a, b)
    if t < 1.18:
        side(u, v, t, p, layer, key, cx)
    if 0.041 < t < 1.26:
        layer(horn(), U - 480, V - 40, v * -1 + 157 - 108 * smooth(t, 0.76, 1.26))
    if t > 0.44:
        disk()
        if t > 0.72:
            layer(nape(), a, b, np.minimum(u - cx + 108, v - cy + 96))
    if 0.115 < t < 1.52:
        reveal = None
        if t >= 1.2:
            reveal = ey + 34 - 139 * smooth(t, 1.2, 1.52) - v
        near(reveal)


def project(xx, yy):
    U = 475 + (xx - 264) / 0.86
    V = 325 + (yy - 264) / 0.86
    d = cv.remap(
        old.grid(1.0),
        np.float32(U / 6),
        np.float32(V / 6),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )
    return U + d[:, :, 2], V + d[:, :, 3]


def side(u, v, t, p, layer, key, cx):
    # 近额、眼、鼻与下颌依次绕向背面。
    target = [
        key(*row)
        for row in (
            (103, 147, 222, 286, 330, 344, 350, 350, 350),
            (180, 237, 299, 365, 416, 432, 439, 441, 442),
            (230, 288, 349, 409, 447, 454, 456, 456, 456),
            (320, 371, 409, 441, 465, 473, 482, 490, 530),
            (376, 420, 442, 462, 478, 491, 504, 516, 550),
            (422, 452, 465, 479, 490, 506, 521, 550, 585),
            (473, 492, 493, 495, 504, 522, 543, 577, 609),
        )
    ]
    xx = np.float32(
        np.interp(u, [0, *target, 634], [-200, 103, 180, 230, 320, 376, 422, 473, 700])
    )
    yy = (
        v
        + (v - 247) * smooth(t, 0.12, 1.09) * (0.10 + 1.18 * smooth(v, 295, 467))
        + 85 * smooth(t, 0.67, 0.92) * smooth(v, 299, 428)
    )
    # 侧面最右轮廓先见鼻，后见颊须。
    radius = key(565, 540, 509, 487, 467, 423, 410, 407, 400)
    border = radius - ((v - 290) / 144) ** 2 * key(0, 8, 29, 44, 50)
    keep = border - u
    # 冠口切线。耳内的绒面随耳背转动逐步压窄。
    U, V = project(xx, yy)
    # 手划剪口在金箍内沿和近耳扇下方。
    cut = np.full_like(v, 300)
    if t > 0.003:
        # 额冠沿金箍下沿走，远耳退到额侧。
        arch = (
            91
            + 0.0019 * (xx - 298) ** 2
            + 18 * smooth(xx, 265, 326)
            + 19 * smooth(t, 0.29, 0.54)
        )
        far = 31 * smooth(t, 0.08, 0.48) * smooth(U, 610, 670)
        cut = np.maximum(v - arch - far + 96 * (1 - smooth(t, 0.003, 0.175)), 492 - U)
    if t > 0.115:
        cut = np.minimum(
            cut, np.maximum(V - 223 + np.clip((U - 428) * 1.18, 0, 68), U - 462)
        )
    inner = cx - key(170, 80, 39, 22, -10) + 0.00069 * (v - 260) ** 2
    outer = np.minimum(np.minimum(keep, cut), u - inner)
    if t > 0.78:
        outer = np.minimum(
            outer, 517 - 142 * smooth(t, 0.78, 1.22) - u - 0.0038 * (v - 259) ** 2
        )
    tex = head56.texture(p, 1, U, V, True)
    layer(
        old.collar(),
        (xx - 264) / 0.86 + 144,
        (yy - 264) / 0.86 - 65 + 92 * smooth(t, 0.28, 0.81),
        outer,
    )
    layer(tex, U, V, outer, True)
