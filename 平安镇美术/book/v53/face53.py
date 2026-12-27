"""金绣转面。两张 800 方画稿分别测形，鼻镜先转，耳与颏绒迟回。"""

from functools import lru_cache

import cv2 as cv
import numpy as np
import paint
from chart import key
from PIL import Image
from scipy.interpolate import RBFInterpolator

# 斜面、正面、反向正面的同名点。第三组仍用画面坐标，耳、眼与须并不对称。
POINTS = np.array(
    [
        # 角绣和三圈金箍。角尖跨中线时保留原画的受光方向。
        (526, 60, 439, 69, 429, 69),
        (489, 83, 401, 87, 446, 87),
        (532, 83, 443, 87, 398, 87),
        (455, 79, 385, 92, 451, 92),
        (438, 102, 372, 103, 458, 103),
        (521, 121, 447, 123, 376, 123),
        (420, 118, 360, 125, 457, 129),
        (535, 130, 460, 127, 355, 134),
        (480, 161, 409, 170, 409, 170),
        (450, 123, 385, 134, 428, 134),
        (500, 132, 436, 138, 385, 138),
        # 额镜
        (525, 218, 418, 229, 418, 229),
        (480, 218, 373, 229, 462, 229),
        (566, 218, 462, 229, 373, 229),
        (529, 263, 418, 273, 418, 273),
        (522, 177, 418, 187, 418, 187),
        (503, 241, 395, 253, 442, 251),
        (551, 236, 442, 251, 395, 253),
        # 两耳
        (258, 84, 226, 92, 590, 80),
        (649, 59, 590, 80, 226, 92),
        (258, 122, 220, 127, 596, 115),
        (660, 94, 596, 115, 220, 127),
        (231, 161, 199, 164, 623, 144),
        (687, 118, 623, 144, 199, 164),
        (220, 159, 191, 157, 633, 139),
        (693, 112, 633, 139, 191, 157),
        (259, 236, 220, 245, 610, 234),
        (691, 170, 610, 234, 220, 245),
        (334, 110, 290, 119, 539, 112),
        (603, 97, 539, 112, 290, 119),
        (381, 149, 323, 160, 498, 158),
        (562, 135, 498, 158, 323, 160),
        (232, 213, 198, 209, 630, 204),
        (697, 169, 630, 204, 198, 209),
        # 近耳钱，斜面远侧藏到绒后
        (248, 317, 193, 316, 635, 304),
        (258, 291, 200, 286, 619, 281),
        (263, 359, 200, 348, 623, 349),
        (282, 274, 227, 267, 606, 270),
        (284, 378, 220, 358, 606, 352),
        (305, 324, 232, 319, 601, 319),
        (709, 315, 635, 304, 193, 316),
        (698, 279, 617, 271, 212, 278),
        (707, 362, 606, 352, 220, 358),
        # 眉峰、眉尾、绒缘
        (319, 177, 249, 184, 567, 163),
        (361, 160, 292, 171, 573, 153),
        (292, 194, 227, 202, 607, 190),
        (311, 244, 238, 248, 580, 249),
        (335, 263, 255, 263, 567, 261),
        (481, 269, 368, 280, 468, 280),
        (664, 138, 573, 153, 292, 171),
        (671, 169, 584, 173, 249, 184),
        (697, 184, 608, 191, 227, 202),
        (671, 228, 580, 249, 238, 248),
        (695, 253, 604, 273, 231, 270),
        (577, 268, 468, 280, 368, 280),
        # 眼圈、瞳心和上睫
        (331, 296, 252, 298, 587, 298),
        (399, 237, 291, 244, 532, 242),
        (396, 352, 298, 347, 533, 345),
        (345, 294, 264, 298, 577, 298),
        (457, 302, 350, 302, 492, 303),
        (414, 299, 311, 302, 528, 299),
        (413, 250, 314, 262, 528, 260),
        (403, 343, 310, 342, 527, 340),
        (679, 283, 587, 298, 252, 298),
        (638, 218, 532, 242, 291, 244),
        (635, 330, 533, 345, 298, 347),
        (606, 283, 490, 295, 347, 296),
        (670, 283, 576, 298, 264, 298),
        (630, 283, 528, 299, 311, 302),
        (631, 244, 528, 260, 314, 262),
        (626, 324, 527, 340, 310, 342),
        (301, 311, 230, 313, 605, 312),
        (697, 307, 605, 312, 230, 313),
        (381, 370, 288, 363, 541, 363),
        (635, 345, 541, 363, 288, 363),
        # 鼻、鬃须
        (487, 298, 373, 299, 469, 297),
        (581, 289, 469, 297, 373, 299),
        (462, 349, 341, 350, 494, 346),
        (609, 336, 494, 346, 341, 350),
        (524, 313, 403, 316, 430, 316),
        (558, 307, 430, 316, 403, 316),
        (547, 358, 417, 365, 417, 365),
        (555, 403, 417, 406, 417, 406),
        (292, 385, 212, 374, 622, 377),
        (719, 371, 622, 377, 212, 374),
        (294, 407, 207, 384, 631, 386),
        (728, 360, 631, 386, 207, 384),
        (315, 437, 231, 429, 608, 424),
        (707, 399, 608, 424, 231, 429),
        (375, 467, 273, 455, 561, 455),
        (663, 437, 561, 455, 273, 455),
        (393, 398, 304, 387, 534, 386),
        (641, 376, 534, 386, 304, 387),
        (441, 452, 344, 435, 503, 429),
        (612, 422, 503, 429, 344, 435),
        # 颏绒与下颌
        (478, 473, 369, 465, 481, 456),
        (600, 454, 481, 456, 369, 465),
        (532, 455, 416, 451, 416, 451),
        (526, 496, 416, 491, 416, 491),
        (527, 520, 416, 515, 416, 515),
        (409, 468, 294, 454, 552, 455),
        (653, 434, 552, 455, 294, 454),
        (400, 510, 289, 497, 546, 494),
        (679, 484, 546, 494, 289, 497),
        (418, 534, 301, 522, 541, 521),
        (667, 507, 541, 521, 301, 522),
        (444, 549, 314, 542, 519, 537),
        (636, 537, 519, 537, 314, 542),
        (546, 612, 417, 610, 417, 610),
        (477, 577, 367, 573, 469, 564),
        (606, 558, 469, 564, 367, 573),
        (175, 8, 111, 8, 723, 8),
        (775, 8, 711, 8, 123, 8),
        (175, 669, 111, 669, 723, 669),
        (775, 669, 711, 669, 123, 669),
    ],
    dtype="f",
)


@lru_cache(8)
def projection(w, accents=()):
    anchors = np.vstack([POINTS, np.float32(accents)]) if accents else POINTS
    src, left, right = np.hsplit(anchors, 3)
    flat = (left if w >= 0 else right).copy()
    flat[:, 0] = 475 + (flat[:, 0] - 417) * (1 if w >= 0 else -1)
    w = abs(w)
    h = min(w, 1)
    target = flat + h * (src - flat)
    target[:, 1] += np.sin(h * np.pi) * np.clip((flat[:, 1] - 250) / 46, 0, 1) * 3
    if w > 1:
        x = (src[:, 0] - 475) / 244
        target[:, 0] += (w - 1) * (99 - 85 * np.minimum(1.1, x * x))
        target[:, 1] -= (w - 1) * x * 5
    mesh = RBFInterpolator(
        target, np.hstack((src - target, flat - target)), smoothing=132
    )
    v, u = np.mgrid[0:805:7, 0:805:7]
    return np.float32(
        mesh(np.column_stack((u.ravel(), v.ravel()))).reshape(u.shape + (4,))
    )


def face(img, p):
    x, y, w, r, gx, gy, jaw = p.face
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
    jaw += key(p.f, (0, 0), (52, 0), (72, 0.88), (90, 0.88), (97, 0))[0] * (1 - jaw)
    side = 1 if w >= 0 else -1
    grid = projection(float(w), getattr(p, "accents", ()))
    c, t = np.cos(np.radians(r)) / 0.86, np.sin(np.radians(r)) / 0.86
    ratio = img.shape[1] / 1280
    x0, y0, x1, y1 = np.int32(np.array((x - 390, y - 360, x + 390, y + 375)) * ratio)
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, img.shape[1]), min(y1, img.shape[0])
    W, H = x1 - x0, y1 - y0
    if W <= 0 or H <= 0:
        return
    a, b = np.meshgrid(
        (np.arange(1, W + 3, 3, dtype="f") + x0) / ratio - x,
        (np.arange(1, H + 3, 3, dtype="f") + y0) / ratio - y,
    )
    u = 475 + side * (a * c + b * t)
    v = 325 + (b * c - a * t)

    delta = cv.remap(
        grid,
        np.float32(u / 7),
        np.float32(v / 7),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )
    surprise = key(p.f, (0, 0), (115, 0), (122, 1), (130, 1), (137, 0))[0]

    def sample(n):
        i = 0 if n == "01" else 2
        U = u + delta[:, :, i]
        V = v + delta[:, :, i + 1]
        sway = np.clip((228 - V) / 133, 0, 1) * np.clip((abs(U - 475) - 87) / 77, 0, 1)
        V += p.ear * sway
        U += p.ear * sway * (475 - U) / 205
        if n == "01":
            j = np.clip((U - 550) / 114, -1, 1)
            top = 402 + 35 * abs(j) ** 1.55 - 12 * j
            lower = 485 - 9 * j
            sign = side
        else:
            # 远钱先卷到颊后，随后由鬓绒遮住。
            tuck = np.clip((h - 0.15) / 0.32, 0, 1)
            U += (
                np.clip((U - 656) / 41, 0, 1) ** 1.4
                * tuck
                * 26
                * np.clip((76 - abs(V - 312)) / 30, 0, 1)
            )
            U = 417 + side * (U - 475)
            if w < 0:
                cap = np.clip((155 - V) / 96, 0, 1) * np.clip(
                    (92 - abs(U - 416)) / 28, 0, 1
                )
                U += cap * min(1, -w * 2.4) * 26
            if surprise:
                off = U - 417
                mouth = np.clip((V - 374) / 51, 0, 1) * np.clip((555 - V) / 111, 0, 1)
                U += (
                    surprise
                    * mouth
                    * off
                    * 0.81
                    * np.maximum(0, 1 - (off / 172) ** 2) ** 2
                )
            j = np.clip((U - 417) / 117, -1, 1)
            top = 400 + 42 * abs(j) ** 1.5
            lower = 485
            sign = 1
        k = np.clip((V - top) / np.maximum(11, lower - top - 45 * (1 - jaw)), 0, 1)
        V += (1 - jaw) * 53 * k * (1 - 0.24 * j * j)
        tex = expression(n, float(gx) * sign, float(gy), float(p.lid))
        if n == "front" and surprise:
            throat(tex, surprise)
        m = cv.resize(
            np.float32(np.stack([U, V], axis=2)) * 2,
            (u.shape[1] * 3, u.shape[0] * 3),
            interpolation=cv.INTER_LINEAR,
        )
        return cv.remap(tex, m[:H, :W], None, cv.INTER_LINEAR)

    h = abs(w)
    if h <= 0.26:
        ink = sample("front")
    elif h >= 0.93:
        ink = sample("01")
    elif hasattr(p, "turn_ink"):
        ink = p.turn_ink(w, u, v, sample("front"), sample("01"))
    else:
        # 由颞侧先换，接着眉眼、口鼻和下巴；沿同名点的切面换笔。
        work = sample("front")
        tilt = sample("01")

        def ramp(d):
            return np.clip(d, 0, 1)

        # 上缘靠眉毛、下缘贴双须，分开两侧，避免整脸同一帧换色。
        near = ramp((483 - u - 64 * ramp((283 - v) / 39)) / 17)
        crown = ramp((176 - v) / 18)
        chin = ramp((v - 398 - 12 * np.cos((u - 515) / 48)) / 20)
        # 额角和耳根以颅顶为界。鼻下不能用竖切线穿过金涡和须。
        horn = ramp((100 - abs(u - 479)) / 22)
        phase = 0.493 - (0.062 if w > 0 else 0.144) * near
        phase += crown * horn * ((0.614 if w > 0 else 0.433) - phase)
        phase += chin * (0.765 - phase)
        t = ramp(0.5 + (h - phase) / 0.021)
        mask = cv.resize(
            np.float32(t * t * (3 - 2 * t)), (u.shape[1] * 3, u.shape[0] * 3)
        )[:H, :W, None]
        # 轮廓用单层墨线，不能在白纸上留下第二道边。
        contour = (work[:, :, 3:] + np.int16(tilt[:, :, 3:])) < 509
        mask = np.where(contour, np.rint(mask), mask)
        ink = np.uint8(work + (np.float32(tilt) - work) * mask + 0.5)
    dst = img[y0:y1, x0:x1]
    dst[:] = np.minimum(
        255, ink[:, :, :3] + dst * np.float32(255 - ink[:, :, 3:]) / 255
    ).astype("uint8")


# Local coordinates. The inner corner of the far eye disappears behind the nose curl.
EYES = (
    (
        320,
        220,
        140,
        144,
        "M24 75 C24 12 91 3 119 56 C147 110 98 132 72 130 C45 128 24 111 24 75Z",
        "M39 78 C39 43 65 24 86 30 C119 33 128 69 122 90 C110 131 45 141 39 78Z",
    ),
    (
        580,
        207,
        108,
        136,
        "M24 69 C26 36 52 7 77 39 C101 72 88 117 54 121 Q31 125 24 103 L22 100 Q29 86 24 69Z",
        "M24 69 C30 21 72 19 80 63 C88 111 38 133 22 100 Q29 86 24 69Z",
    ),
    (
        233,
        224,
        140,
        144,
        "M29 72 C26 14 82 2 109 53 C130 92 98 123 66 121 Q22 116 29 72Z",
        "M42 75 C41 32 87 16 107 53 Q129 99 83 116 Q44 124 42 75Z",
    ),
    (
        466,
        224,
        140,
        144,
        "M27 68 C44 3 103 12 111 62 C121 123 50 142 30 95Z",
        "M26 75 C36 19 91 27 97 68 C103 118 42 145 26 80Z",
    ),
)


def desk(img):
    d = paint.Desk.__new__(paint.Desk)
    d.origin(scale=2)
    d.image = Image.fromarray(img)
    return d


@lru_cache(4)
def eye_layers(i):
    x, y, w, h, edge, ring = EYES[i]
    src = paint.portrait("01" if i < 2 else "front")[
        2 * y : 2 * (y + h), 2 * x : 2 * (x + w), :3
    ].copy()
    d = desk(np.zeros_like(src))
    d.paint(edge, "ffffff")
    mask = np.float32(np.asarray(d.image)[:, :, 0:1]) / 255
    d = desk(np.zeros_like(src))
    d.paint(ring, "ffffff", edge=2, ink="ffffff")
    iris = np.float32(np.asarray(d.image)[:, :, 0:1]) / 255
    return src, mask, iris


def eye(tex, i, gx, gy, lid):
    x, y, w, h, *_ = EYES[i]
    src, mask, iris = eye_layers(i)
    a, b = (15, 9) if i == 1 else (17, 10)
    if (gx or gy) and lid < 0.92:
        move = np.float32([[1, 0, 2 * gx * a], [0, 1, 2 * gy * b]])
        shifted = cv.warpAffine(src, move, (2 * w, 2 * h))
        cover = cv.warpAffine(iris, move, (2 * w, 2 * h))[:, :, None]
        light = np.clip((np.arange(2 * h)[:, None, None] / 2 - 30) / 25, 0, 1)
        white = [232, 183, 160] + light * [23, 66, 74]
        # No edge pop when a sightline departs the inked neutral.
        weight = np.clip(np.hypot(gx, gy) * 3, 0, 1)
        src = np.uint8(
            shifted * cover + (src * (1 - weight) + white * weight) * (1 - cover)
        )
    if lid > 0.001:
        src = curtain(src, lid, i)
    patch = tex[2 * y : 2 * (y + h), 2 * x : 2 * (x + w), :3]
    patch[:] = np.uint8(patch + mask * (np.float32(src) - patch))


def curtain(src, h, i):
    # A lower roll of fur rises to the lash, keeping the socket fixed.
    d = desk(src)
    if i == 1:
        d.origin(0, 0, 1.76)
    h = min(h * 1.09, 1.0)
    outer = 42 + 83 * h
    mid = -4 + 81 * h
    inner = 42 + 81 * h
    ctrl = 2 * mid - (outer + inner) * 0.5
    low = 155 - 70 * h
    d.paint(
        f"M12 147 L12 {low + 29} Q72 {low - 33} 131 {low + 31} L131 151Z",
        (60, 91, 63, 41, "fff7de", "c08257"),
    )
    d.paint(
        f"M26 {low + 18} Q49 {low + 8} 58 {low + 10} L52 {low + 5} Q70 {low + 12} 106 {low + 9} Q82 {low + 20} 41 {low + 13}Z",
        "fff6dd",
        0.9,
    )
    line = f"M8 {outer} Q70 {ctrl} 132 {inner}"
    # Lacquered upper socket, warm fold and hanging white hairs.
    d.paint(line + " L135 0 L7 0Z", (61, mid + 8, 63, 53, "c86e39", "73191a"))
    d.paint(
        f"M14 {outer - 15} Q68 {ctrl - 34} 129 {inner - 24} Q84 {ctrl - 65} 46 {mid - 28}Z",
        "e28c48",
        0.84,
    )
    d.paint(
        f"M18 {outer - 21} Q68 {ctrl - 32} 125 {inner - 20} Q121 {mid - 7} 110 {mid - 15} L114 {mid - 21} Q94 {mid - 33} 88 {mid - 34} L92 {mid - 29} Q72 {mid - 43} 46 {mid - 37} L52 {mid - 35} Q21 {mid - 32} 18 {outer - 21}Z",
        (57, mid - 19, 53, 31, "fff2cf", "df9160"),
    )
    d.paint(
        f"M19 {outer - 19} Q24 {mid - 12} 52 {mid - 21} L44 {mid - 14} Q64 {mid - 30} 81 {mid - 21} L76 {mid - 25} Q100 {mid - 24} 115 {inner - 26} Q106 {mid - 3} 79 {mid - 7} L88 {mid - 3} Q69 {mid - 6} 58 {mid - 13} L63 {mid - 6} Q42 {mid - 9} 35 {mid + 1} L39 {mid - 6}Z",
        "fff9e6",
    )
    d.paint(
        f"M30 {mid + 3} Q53 {mid - 13} 63 {mid - 1} Q53 {mid - 7} 30 {mid + 3}Z",
        "fff0cc",
    )
    d.paint(line + f" Q74 {ctrl + 23} 8 {outer}Z", "4a0b10")
    d.paint(
        f"M21 {outer - 19} Q32 {mid + 15} 50 {mid + 2} Q39 {mid + 13} 24 {outer - 13} L27 {outer - 17} L21 {outer - 15}Z",
        "401012",
    )
    return np.asarray(d.image)


def expression(n, gx, gy, lid):
    tex = paint.portrait(n).copy()
    if gx or gy or lid:
        for i in [0, 1] if n == "01" else [2, 3]:
            eye(tex, i, gx, gy, lid)
    return tex


def throat(tex, amount):
    # 收起整排齿上方的舌面，留舌尖和一弯瓷色牙。
    patch = tex[800:950, 680:990, :3]
    d = desk(np.ascontiguousarray(patch))
    d.paint(
        "M13 34 Q53 18 78 8 Q111 23 143 32 Q127 69 78 69 Q27 68 13 34Z",
        (78, 62, 80, 47, "a82824", "4f0c13"),
    )
    d.paint(
        "M36 61 Q58 43 78 53 Q98 43 121 60 Q86 75 36 61Z",
        (71, 62, 48, 17, "ff9670", "d7483f"),
    )
    d.paint("M43 60 Q56 49 71 55 Q55 53 43 60", "ffcc99")
    patch[:] = cv.addWeighted(patch, 1 - amount, np.asarray(d.image), amount, 0)
