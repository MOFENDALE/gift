"""Rebuild the edited paintings in an empty external directory from preserved intermediate images."""

import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
from paws import back_details, far_step, paws, revise_edge, toe
from PIL import Image, ImageDraw, ImageFilter, ImageOps


def detail():
    def edit(name):
        return np.array(Image.open(name + ".png").convert("RGB"))

    def save(pic, name):
        Image.fromarray(pic).save(name + ".png")

    def eye(name, cx, cy, R, drift):
        a = edit(name)
        v, u = np.mgrid[:832, :832].astype("f")
        x = (u - cx) / R
        k = np.clip((1 - x * x - ((v - cy) / 47) ** 2) * 1.8, 0, 1)
        k = k * k * (3 - 2 * k)
        q = cx + (u - cx) * 0.65 + drift
        b = cv2.remap(a, u * (1 - k) + k * q, v, cv2.INTER_CUBIC)
        r, g, z = b.astype("f").transpose(2, 0, 1)
        mix = (
            np.clip((g - z - 25) / 70, 0, 1)
            * np.clip((r - z - 100) / 90, 0, 1)
            * np.clip((r - g - 6) / 24, 0, 1)
            * k
        )
        b[:, :, 1] = (1 - mix * 0.53) * g
        b[:, :, 2] = np.clip(z + mix * 12, 0, 255)
        # Deepen the amber iris without staining the catchlights or the sclera.
        r, g, z = b.astype("f").transpose(2, 0, 1)
        weight = k * np.clip((r - z - 48) / 86, 0, 1) * np.clip((r - g - 15) / 46, 0, 1)
        shade = weight * np.clip((cy + 38 - v) / 36, 0, 1)
        b[:, :, 0] = np.uint8(r * (1 - 0.36 * shade))
        b[:, :, 1] = np.uint8(g * (1 - 0.48 * shade))
        b[:, :, 2] = np.uint8(z + 8 * weight)
        save(b, name + "iris")

    def clean(name, points):
        a = edit(name)
        mask = np.zeros(a.shape[:2], np.uint8)
        cv2.polylines(mask, [np.array(points)], False, 255, 8)
        b = cv2.inpaint(a, mask, 6, cv2.INPAINT_TELEA)
        if name in ["stand2", "bare1"]:
            v, u = np.mgrid[: len(a), : len(a)].astype("f")
            t = np.clip((98 - u) / 98, 0, 1) * np.clip((v - 530) / 85, 0, 1)
            t = t * t * (3 - 2 * t)
            b = np.uint8(
                b
                + t[:, :, None]
                * (np.float32(1) - b.astype("f") / 255)
                * [248, 241, 232]
            )
        save(b, name + "sole")

    eye("profile", 586, 301, 42, 13)
    eye("left", 211, 298, 34, -8)
    clean("stand2", [(544, 755), (555, 758), (563, 767), (566, 775), (565, 787)])
    far_step(Image.open("leftiris.png")).save("leftiris.png")
    for f in ["loaf2", "kneelwarm"]:
        clean(
            f, [(653, 627), (658, 644), (660, 661), (656, 675), (654, 681), (652, 684)]
        )


def coatless():
    a = cv2.imread("kneel.png")
    b, g, r = a.astype("f").transpose(2, 0, 1)
    v, u = np.mgrid[:832, :832]
    weight = (
        np.clip((r - g - 36) / 42, 0, 1)
        * np.clip((211 - r) / 37, 0, 1)
        * np.clip((b - g + 9) / 25, 0, 1)
        * np.maximum(np.clip((v - 442) / 54, 0, 1), np.clip((218 - u) / 32, 0, 1))
    )
    b = b + weight * (10 - b * 0.18)
    g = g + weight * (0.25 * r + 6)
    r = r + weight * (0.18 * (240 - r) + 12)
    a = np.uint8(np.clip(np.stack([b, g, r], axis=2), 0, 255))
    cv2.imwrite("kneelwarm.png", a)


def proofread():
    for name, key in [("loaf2sole", "watch"), ("kneelwarmsole", "plainwatch")]:
        a = np.array(Image.open(name + ".png").convert("RGB"))
        y, x = np.mgrid[:832, :832].astype("f")
        u = x.copy()
        v = y.copy()
        for c, d in [(339, 1), (582, -1)]:

            def fall(h, w, y0, x=x, y=y, c=c):
                q = np.clip(1 - ((x - c) / w) ** 2 - ((y - y0) / h) ** 2, 0, 1)
                return q * q * (3 - 2 * q)

            v += d * (x - c) * 0.27 * fall(90, 100, 322)
            v += 10 * fall(81, 83, 328) - 1 * fall(90, 96, 395)
            u += 11 * d * fall(70, 69, 381) * np.clip((abs(x - 457) - 80) / 20, 0, 1)
        toe(Image.fromarray(cv2.remap(a, u, v, cv2.INTER_LANCZOS4))).save(key + ".png")
    for name, key in [("stand2sole", "firm"), ("bare1", "plainfirm")]:
        a = np.array(Image.open(name + ".png").convert("RGB"))
        y, x = np.mgrid[: len(a), : len(a)].astype("f")
        m = np.uint8(a[:, :, 1] > 192)
        cv2.floodFill(m, None, (0, 0), 2)
        q = (
            np.clip((0.215 * len(a) - x) / 88, 0, 1)
            * np.clip((y / len(a) - 0.65) * 16, 0, 1)
            * cv2.GaussianBlur(
                cv2.erode(np.float32(m == 2), np.ones((3, 3), "uint8")), (3, 3), 0.6
            )
        )
        target = a[int(len(a) * 0.68), :100, :].mean(axis=0)
        Image.fromarray(np.uint8(a + (target[None, None, :] - a) * q[:, :, None])).save(
            key + ".png"
        )


def hem():
    im = Image.open("spun.png").convert("RGB")
    a = im.crop((480, 518, 569, 589)).resize((356, 284), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(a)
    d.polygon(
        [
            (22, 23),
            (118, 34),
            (169, 48),
            (184, 83),
            (205, 101),
            (225, 126),
            (244, 137),
            (253, 156),
            (193, 241),
            (39, 266),
        ],
        "#fffbf7",
    )
    d.line(
        [(38, 24), (118, 34), (166, 46), (177, 79), (209, 108), (239, 133), (250, 156)],
        "#4c130b",
        width=11,
        joint="curve",
    )
    im.paste(a.resize((89, 71), Image.Resampling.LANCZOS), (480, 518))
    im.save("coilfinal.png")


def feather():
    base = Image.open("reach.png").convert("RGB")
    patch = base.crop((151, 395, 210, 440)).resize((236, 180))
    ImageDraw.Draw(patch).line(
        [(22, 77), (57, 65), (98, 57), (167, 41), (219, 39)],
        fill="#591609",
        width=10,
        joint="curve",
    )
    base.paste(patch.resize((59, 45), Image.Resampling.LANCZOS), (151, 395))
    a = np.array(base)
    y, x = np.mgrid[:880, :880]
    r, g, b = a.astype("f").transpose(2, 0, 1)
    w = (
        np.clip((x - 437) / 75, 0, 1)
        * np.clip((y - 550) / 40, 0, 1)
        * np.clip((r - b - 22) / 54, 0, 1)
        * np.clip((g - 49) / 166, 0, 1)
    )
    bg = np.uint8(g > 180)
    cv2.floodFill(bg, None, (0, 0), 2)
    s = (
        np.clip((g - 53) / 155, 0, 1)
        * np.clip((x - 458) / 92, 0, 1)
        * np.clip((y - 599) / 32, 0, 1)
        * (bg != 2)
    )
    w = np.maximum(w, s)
    a[:, :, 1] = g * (1 - w * 0.47)
    a[:, :, 2] = b * (1 - w * 0.4)
    Image.fromarray(a).save("ember.png")


def wink():
    for name, key in [("sleep3", "cuddle"), ("free7", "cuddleoff")]:
        base = Image.open(name + ".png").convert("RGB")
        src = Image.open("peep.png").convert("RGB")
        k = base.width / 816
        if k == 1:
            a = np.array(base)
            m = np.zeros(a.shape[:2], "uint8")
            cv2.polylines(
                m,
                [np.array([(674, 498), (691, 503), (699, 505), (705, 501)])],
                False,
                255,
                11,
            )
            base = Image.fromarray(cv2.inpaint(a, m, 6, cv2.INPAINT_TELEA))

        def eye(points, x, y, scale=1, base=base, src=src, k=k):
            a = np.array(src)
            r, g, _b = a.astype("f").transpose(2, 0, 1)
            Y, X = np.mgrid[:832, :832]
            m = (
                (r - g > 48)
                & (g < 130)
                & (
                    Y
                    < np.where(X < 660, 402 + (X - 549) * 0.58, 459 - (X - 675) * 0.38)
                )
            )
            a[m] = [255, 233, 205]
            a[(g < 24) & (r > 68) & (Y < 451) & (X < 645)] = [68, 18, 7]
            mask = Image.new("L", src.size)
            ImageDraw.Draw(mask).polygon(points, 255)
            box = mask.getbbox()
            part = Image.fromarray(a).crop(box)
            mask = mask.crop(box).filter(ImageFilter.GaussianBlur(0.65))
            size = tuple(round(i * k * scale) for i in part.size)
            base.paste(
                part.resize(size, Image.Resampling.LANCZOS),
                (round(x * k), round(y * k)),
                mask.resize(size, Image.Resampling.LANCZOS),
            )

        eye(
            [
                (532, 389),
                (550, 401),
                (572, 405),
                (598, 419),
                (619, 437),
                (640, 466),
                (632, 467),
                (619, 495),
                (601, 495),
                (575, 489),
                (548, 470),
                (536, 450),
                (533, 428),
                (536, 409),
                (529, 396),
            ],
            529,
            391,
            0.99,
        )
        if k == 1:
            box = (672, 493, 713, 513)
            window = base.crop(box).resize((164, 80))
            d = ImageDraw.Draw(window)
            d.polygon(
                [(0, 0), (164, 0), (156, 24), (112, 36), (56, 27), (0, 21)], "#ffe7b6"
            )
            d.polygon(
                [(0, 25), (50, 30), (103, 37), (126, 41), (113, 80), (0, 80)], "#fcdfc3"
            )
            d.line(
                [(0, 21), (41, 26), (85, 29), (118, 29), (145, 24), (164, 16)],
                "#310d06",
                11,
                joint="curve",
            )
            base.paste(window.resize((41, 20), Image.Resampling.LANCZOS), box)
        eye(
            [
                (676, 455),
                (687, 440),
                (701, 435),
                (711, 434),
                (726, 432),
                (736, 428),
                (722, 450),
                (712, 468),
                (700, 477),
                (673, 481),
                (672, 467),
            ],
            667,
            456,
            0.89,
        )
        if k == 1:
            a = np.array(base)
            m = np.zeros(a.shape[:2], "uint8")
            cv2.line(m, (677, 512), (697, 512), 255, 4)
            base = Image.fromarray(cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA))
        if k != 1:
            m = Image.new("L", (816, 816))
            ImageDraw.Draw(m).polygon(
                [
                    (456, 313),
                    (489, 314),
                    (507, 231),
                    (491, 177),
                    (811, 150),
                    (807, 452),
                    (785, 551),
                    (743, 589),
                    (680, 583),
                    (653, 619),
                    (590, 615),
                    (563, 594),
                    (550, 552),
                    (495, 523),
                    (448, 495),
                    (442, 448),
                    (420, 385),
                ],
                255,
            )
            base.paste(
                Image.open("cuddle.png").resize(base.size, Image.Resampling.LANCZOS),
                (0, 0),
                m.filter(ImageFilter.GaussianBlur(1.25)).resize(base.size),
            )
        base.save(key + ".png")


def restore():
    a = Image.open("light.png").convert("RGB")
    b = Image.open("nude8.png").convert("RGB")
    m = Image.open("protect.png").convert("L")
    b = Image.composite(a, b, m.filter(ImageFilter.GaussianBlur(0.7)))
    for im, n in [(a, "lightpage"), (b, "undopage")]:
        m = Image.new("L", im.size)
        ImageDraw.Draw(m).rectangle((5, 5, 858, 858), 255)
        im = Image.composite(
            im,
            Image.new("RGB", im.size, (255, 253, 250)),
            m.filter(ImageFilter.GaussianBlur(2)),
        )
        ImageOps.expand(im, 48, (255, 253, 250)).save(n + ".png")


def revise():
    im = Image.open("obliqueR.png").convert("RGB")
    a = np.array(im)
    m = Image.new("L", im.size)
    ImageDraw.Draw(m).polygon(
        [
            (604, 73),
            (620, 71),
            (638, 80),
            (652, 102),
            (633, 111),
            (608, 111),
            (609, 95),
        ],
        255,
    )
    ImageDraw.Draw(m).polygon(
        [(596, 118), (619, 128), (666, 125), (672, 144), (594, 131)], 255
    )
    r, g, b = a.astype("f").transpose(2, 0, 1)
    col = np.stack([r, 0.27 * g + 0.55 * b, 0.70 * b + 6], axis=2)
    col = Image.fromarray(np.uint8(np.clip(col, 0, 255)))
    im.paste(col, (0, 0), m.filter(ImageFilter.GaussianBlur(0.9)))
    im.save("tint.png")


def paint(im, box):
    x0, y0, x1, y1 = box
    s = 5
    area = im.crop(box).resize(((x1 - x0) * s, (y1 - y0) * s), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(area)

    def line(points, fill="#4a100b", width=2.1, solid=False):
        path = [(round((x - x0) * s), round((y - y0) * s)) for x, y in points]
        if solid:
            d.polygon(path, fill)
        else:
            d.line(path, fill, width=int(s * width), joint="curve")

    def done():
        im.paste(area.resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS), (x0, y0))

    return line, done


def collar():
    im = Image.open("glimpse.png").convert("RGB")
    draw, done = paint(im, (300, 301, 381, 418))
    collar = [(305, 361), (316, 358), (330, 354), (341, 350), (349, 345), (356, 340)]
    jaw = [(349, 316), (351, 325), (355, 337), (361, 346), (365, 353)]
    draw(
        [
            (301, 318),
            (337, 310),
            *jaw,
            (353, 365),
            (347, 376),
            (330, 385),
            (311, 363),
            (302, 360),
        ],
        "#fffbf5",
        solid=True,
    )
    draw(
        [
            *collar,
            (359, 352),
            (364, 364),
            (360, 381),
            (346, 385),
            (338, 404),
            (311, 378),
        ],
        "#aa230e",
        solid=True,
    )
    draw(
        [
            (306, 363),
            (314, 366),
            (318, 376),
            (326, 383),
            (328, 387),
            (322, 375),
            (320, 369),
            (335, 363),
            (341, 357),
        ],
        "#ed6125",
        solid=True,
    )
    draw(
        [(314, 361), (326, 358), (338, 354), (328, 359), (318, 364)],
        "#ffbb4d",
        solid=True,
    )
    draw([(354, 337), (364, 354), (357, 359), (350, 349)], "#73120a", solid=True)
    draw(collar, "#52130a", 2.4)
    draw(jaw, "#40110a", 2.3)
    draw([(366, 353), (362, 356), (360, 361), (360, 367), (364, 381)], "#470705", 2.6)
    draw([(313, 359), (313, 369), (316, 379), (324, 389), (338, 406)])
    done()
    im.save("nose.png")


def hocks():
    im = Image.open("ember.png")
    draw, done = paint(im, (143, 356, 285, 526))
    top = [
        (215, 405),
        (222, 401),
        (229, 394),
        (233, 391),
        (241, 387),
        (249, 385),
        (257, 386),
    ]
    draw(
        [(213, 385), (219, 362), (248, 364), (252, 373), (257, 381), *top[::-1]],
        "#fff8ef",
        solid=True,
    )
    draw(top, "#4b1009", 2.6)
    draw(
        [(151, 414), (156, 412), (169, 412), (164, 419), (154, 419)],
        "#fff8ef",
        solid=True,
    )
    draw([(143, 406), (172, 407), (163, 417), (143, 422)], "#fff9ee", solid=True)
    draw(
        [
            (151, 423),
            (157, 420),
            (164, 417),
            (168, 414),
            (174, 411),
            (184, 408),
            (193, 406),
        ],
        "#4c1309",
        2.3,
    )
    draw(
        [
            (212, 498),
            (224, 498),
            (237, 494),
            (242, 489),
            (255, 492),
            (263, 490),
            (263, 513),
            (225, 517),
            (214, 512),
        ],
        "#aa0c09",
        solid=True,
    )
    draw([(216, 501), (228, 498), (239, 494), (250, 489), (263, 488)], "#430d09", 2.3)
    draw([(211, 502), (218, 497), (232, 496), (248, 489), (260, 487)], width=2.4)
    draw([(222, 504), (244, 496), (254, 493), (246, 498)], "#d63116", solid=True)
    draw(
        [(262, 489), (261, 497), (263, 503), (261, 507), (262, 515), (263, 520)],
        width=2.2,
    )
    draw(
        [
            (213, 512),
            (222, 508),
            (241, 503),
            (254, 497),
            (259, 499),
            (260, 511),
            (248, 516),
            (232, 529),
            (218, 535),
            (212, 532),
        ],
        "#a70c08",
        solid=True,
    )
    draw(
        [(206, 517), (213, 515), (221, 517), (225, 520), (218, 517), (212, 518)],
        "#540d0a",
        solid=True,
    )
    draw([(222, 536), (225, 529), (228, 526), (226, 533)], "#610808", solid=True)
    done()
    im.save("miss.png")


def ankle(name, out):
    im = Image.open(name + ".png").convert("RGB")
    im = im.crop((48, 48, 912, 912))
    a = np.array(im)
    # Repair only the clashing whiskers, then ink the rim of the folded paw.
    m = np.zeros(a.shape[:2], "uint8")
    for track in [
        [(393, 210), (425, 240), (444, 269), (461, 296), (475, 324), (480, 337)],
        [(478, 237), (504, 267), (521, 292)],
    ]:
        cv2.polylines(m, [np.array(track)], False, 255, 6)
    a = cv2.inpaint(a, m, 4, cv2.INPAINT_NS)
    im = Image.fromarray(a)
    bare = name == "undopage"

    brush, finish = paint(im, (392, 195, 505, 346))
    brush(
        [(394, 207), (427, 231), (423, 238), (425, 254), (414, 260), (395, 256)],
        "#fffdfc",
        solid=True,
    )
    brush(
        [
            (423, 238),
            (428, 246),
            (438, 254),
            (444, 266),
            (440, 276),
            (433, 270),
            (429, 256),
        ],
        "#b72015",
        solid=True,
    )
    brush([(423, 237), (425, 246), (428, 258), (432, 274)], width=2)
    brush(
        [(445, 260), (442, 266), (447, 278), (453, 286), (463, 291), (473, 290)],
        width=2,
    )
    brush([(479, 247), (484, 248), (491, 255), (493, 263), (493, 269)], width=2)
    brush(
        [
            (446, 308),
            (455, 313),
            (464, 315),
            (490, 309),
            (495, 307),
            (492, 315),
            (476, 321),
            (461, 322),
            (451, 317),
        ],
        "#fdc994",
        solid=True,
    )
    brush([(445, 312), (454, 316), (465, 317), (481, 315), (495, 310)], width=2)
    if bare:
        brush(
            [
                (456, 319),
                (465, 322),
                (478, 320),
                (493, 316),
                (490, 332),
                (482, 338),
                (466, 332),
            ],
            "#f4bc91",
            solid=True,
        )
    else:
        brush(
            [(457, 319), (471, 319), (491, 315), (486, 324), (471, 328), (459, 324)],
            "#760505",
            solid=True,
        )
        brush(
            [(461, 324), (470, 326), (494, 319), (492, 329), (473, 332), (465, 330)],
            "#ffb41a",
            solid=True,
        )
        brush([(461, 324), (472, 326), (493, 319)], width=1.4)
    brush([(462, 336), (474, 335), (484, 339), (493, 344)], width=2.4)
    finish()
    foot = im.crop((224, 157, 352, 259))
    mask = Image.new("L", foot.size)
    ImageDraw.Draw(mask).polygon(
        [
            (1, 3),
            (126, 3),
            (126, 88),
            (107, 90),
            (97, 85),
            (64, 83),
            (37, 87),
            (18, 93),
            (6, 91),
        ],
        255,
    )
    im.paste(foot, (216, 126), mask.filter(ImageFilter.GaussianBlur(0.65)))
    draw, done = paint(im, (207, 142, 359, 261))
    draw(
        [
            (211, 205),
            (236, 195),
            (244, 172),
            (248, 175),
            (242, 186),
            (237, 202),
            (235, 218),
            (238, 240),
            (226, 249),
            (211, 250),
        ],
        "#fffcfb",
        solid=True,
    )
    draw(
        [
            (319, 191),
            (321, 206),
            (337, 203),
            (349, 216),
            (348, 246),
            (326, 246),
            (307, 242),
            (310, 224),
            (317, 216),
        ],
        "#fffdfb",
        solid=True,
    )
    draw(
        [
            (236, 206),
            (237, 215),
            (245, 215),
            (256, 201),
            (279, 207),
            (301, 204),
            (319, 203),
            (315, 225),
            (248, 243),
            (237, 228),
        ],
        "#b61c11",
        solid=True,
    )
    draw([(237, 206), (236, 216), (237, 235)], "#550e0c", 2)
    top = [(237, 257), (237, 242), (237, 227), (236, 214), (237, 205)]
    bottom = [(319, 194), (318, 214), (311, 225), (307, 236), (307, 246)]
    draw(
        [*top, (266, 209), (285, 214), (303, 213), *bottom, (288, 242), (267, 246)],
        "#b72013",
        solid=True,
    )
    draw(
        [(240, 248), (245, 230), (252, 221), (275, 229), (289, 235), (262, 241)],
        "#e84120",
        solid=True,
    )
    draw(top, width=2.4)
    draw(bottom, width=2.6)
    if not bare:
        draw(
            [
                (241, 226),
                (238, 216),
                (252, 217),
                (262, 220),
                (273, 220),
                (282, 225),
                (298, 226),
                (315, 220),
                (309, 234),
                (290, 238),
                (278, 235),
                (267, 229),
                (258, 230),
            ],
            "#ffe8c6",
            solid=True,
        )
        draw(
            [
                (241, 226),
                (249, 229),
                (257, 230),
                (264, 228),
                (276, 235),
                (290, 238),
                (309, 234),
            ],
            "#5a170e",
            2,
        )
        draw(
            [
                (238, 215),
                (253, 214),
                (263, 219),
                (270, 217),
                (285, 224),
                (293, 224),
                (308, 221),
                (316, 216),
            ],
            "#4c1107",
            2.3,
        )
        draw(
            [(239, 242), (256, 234), (272, 238), (261, 238), (240, 246)],
            "#ffbc31",
            solid=True,
        )
        draw(
            [
                (227, 260),
                (239, 254),
                (259, 248),
                (276, 245),
                (290, 244),
                (308, 245),
                (327, 248),
            ],
            "#4c0c06",
            3,
        )
    else:
        draw(
            [
                (228, 253),
                (238, 245),
                (239, 250),
                (251, 242),
                (247, 249),
                (273, 239),
                (269, 244),
                (294, 238),
                (288, 243),
                (307, 234),
                (301, 243),
                (324, 245),
            ],
            "#680904",
            2.3,
        )

    draw(
        [(323, 186), (320, 198), (318, 214), (311, 225), (307, 236), (307, 244)],
        width=2.35,
    )
    draw([(238, 199), (236, 207), (236, 221)], width=2)
    done()
    if bare:
        a = np.array(im)
        b = cv2.bilateralFilter(cv2.medianBlur(a, 5), 11, 75, 5)
        _y, x = np.mgrid[:864, :864]
        mask = np.clip((418 - x) / 45, 0, 1) * np.clip(
            (a[:, :, 0].astype(float) - a[:, :, 1] - 68) / 56, 0, 1
        )
        r, g, blue = b.astype("f").transpose(2, 0, 1)
        b = np.clip(
            np.stack([r * 0.87 + 28, g * 0.75 + 0.23 * r, blue * 0.77 + 0.105 * r], 2),
            0,
            255,
        )
        im = Image.fromarray(np.uint8(a + mask[:, :, None] * (b - a)))
    # Carry the paper to the bleed without leaving a visible square around the pose.
    a = np.array(im)
    edge = np.minimum(np.arange(864), np.arange(863, -1, -1))
    fade = np.clip(np.minimum.outer(edge, edge) / 48, 0, 1)
    fade[a[:, :, 1] < 240] = 1
    fade = (fade * fade * (3 - 2 * fade))[:, :, None]
    im = Image.fromarray(np.uint8(np.rint(a * fade + (1 - fade) * [255, 253, 250])))
    im = ImageOps.expand(im, 48, (255, 253, 250))
    paws(im, bare).save(out + ".png")


def gather():
    im = Image.open("coilfinal.png").convert("RGB")
    a = np.array(im)
    y, x = np.mgrid[:832, :832].astype("f")
    # Taper the inner arc without moving the tip or rear toes.
    dist = np.hypot(223 - x, 535 - y)
    weight = (
        np.clip((x - 60) / 25, 0, 1)
        * np.clip((221 - x) / 42, 0, 1)
        * np.clip((y - 388) / 82, 0, 1)
        * np.clip((699 - y) / 53, 0, 1)
    )
    delta = (
        np.clip((dist - 43) / 22, 0, 1)
        * np.clip((164 - dist) / 26, 0, 1)
        * np.tanh((111 - dist) / 24)
    )
    delta *= weight
    im = Image.fromarray(
        cv2.remap(
            a,
            x + delta * (223 - x) * 0.15,
            y + delta * (535 - y) * 0.15,
            cv2.INTER_CUBIC,
        )
    )
    # Tapered footprint beneath each supporting foot, unpainted ground only.
    a = np.array(im)
    bg = np.uint8(a[:, :, 1] > 208)
    cv2.floodFill(bg, None, (0, 0), 2)
    shadow = np.zeros_like(x)
    for cx, cy, w in [(239, 517, 43), (354, 524, 34), (437, 619, 52), (639, 647, 52)]:
        shadow += np.exp(-(((x - cx) / w) ** 2) - ((y - cy) / 7) ** 2)
    shadow *= cv2.GaussianBlur(np.float32(bg == 2), (3, 3), 1)
    Image.fromarray(
        np.uint8(np.clip(a - shadow[:, :, None] * [23, 42, 43], 0, 255))
    ).save("curve.png")


def rear():
    im = Image.open("back.png").convert("RGB")
    a = np.array(im)
    r, g, b = a.astype("f").transpose(2, 0, 1)
    weight = 0.64 * np.clip((r - g - 45) / 90, 0, 1) * np.clip((b - g + 34) / 48, 0, 1)
    a[:, :, 0] = np.uint8(r + weight * (176 - r) * 0.13)
    a[:, :, 1] = np.uint8(g + weight * (r * 0.166 + 6))
    a[:, :, 2] = np.uint8(b * (1 - 0.31 * weight) + weight * 5)
    back_details(Image.fromarray(a)).save("ruddy.png")


def tender(name):
    # Ease up the inner ends of the eyelids, leaving the cheek, nose and lower lid in place.
    im = Image.open(name + ".png").convert("RGB")
    k = im.width / 816
    y, x = np.mgrid[: im.height, : im.width].astype("f") / k
    bend = np.zeros_like(y)
    for cx, cy, rx, ry, rise in [
        (607, 429, 63, 46, 9),
        (686, 463, 43, 29, 4),
        (541, 407, 33, 37, -2),
        (586, 471, 43, 19, -4),
    ]:
        w = np.clip(1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2, 0, 1)
        bend += rise * w * w * (3 - 2 * w)
    a = cv2.remap(
        np.array(im),
        x * k,
        (y + bend) * k,
        cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    zone = (
        np.clip((x - 510) / 26, 0, 1)
        * np.clip((738 - x) / 30, 0, 1)
        * np.clip((501 - y) / 21, 0, 1)
        * np.clip((y - 371) / 33, 0, 1)
    )
    ink = np.clip((125 - a[:, :, 0].astype("f")) / 82, 0, 1) * zone
    a = np.uint8(np.clip(a + ink[:, :, None] * [39, 9, 7], 0, 255))
    Image.fromarray(a).save(name + ".png")


def footing():
    # Colour only the connected ground. The airborne pose has a softer, wider penumbra.
    for name, spots in [
        (
            "profileiris",
            [
                (369, 733, 239, 33),
                (151, 774, 55, 9),
                (284, 714, 54, 7),
                (517, 761, 61, 9),
                (594, 714, 55, 7),
            ],
        ),
        (
            "cuddleoff",
            [
                (535, 743, 244, 28),
                (635, 778, 65, 9),
                (377, 778, 67, 9),
                (759, 751, 51, 8),
            ],
        ),
        (
            "cuddle",
            [
                (431, 589, 200, 22),
                (518, 619, 58, 9),
                (328, 625, 55, 8),
                (614, 600, 46, 7),
                (716, 573, 41, 6),
            ],
        ),
        ("watch", [(464, 640, 200, 24), (343, 689, 51, 6), (588, 687, 51, 7)]),
        ("plainwatch", [(464, 640, 200, 24), (343, 689, 51, 6), (588, 687, 51, 7)]),
        (
            "nose",
            [
                (409, 652, 187, 23),
                (177, 705, 59, 8),
                (297, 644, 47, 7),
                (524, 692, 54, 8),
                (605, 645, 49, 6),
            ],
        ),
        ("miss", [(384, 747, 159, 15), (511, 742, 115, 10)]),
    ]:
        pic = np.array(Image.open(name + ".png"))
        y, x = np.mgrid[: len(pic), : len(pic)]
        bg = np.uint8(pic[:, :, 1] > 200)
        cv2.floodFill(bg, None, (0, 0), 2)
        if name == "profileiris":
            # Remove the old squared-off block of shadow, preserving all four toes.
            paper = (bg == 2) & (y > 653) & (pic[:, :, 1] > 215)
            pic[paper] = (255, 250, 245)
        stain = sum(
            np.exp(-(((x - x0) / w) ** 2) - ((y - y0) / h) ** 2)
            for x0, y0, w, h in spots
        )
        weight = cv2.GaussianBlur(np.float32(bg == 2), (5, 5), 0.8) * stain
        if name == "miss":
            weight *= 0.49
        Image.fromarray(
            np.uint8(np.clip(pic - weight[:, :, None] * [18, 33, 36], 0, 255))
        ).save(name + ".png")


def main():
    root = Path(__file__).resolve().parents[1]
    work = Path(sys.argv[1]).resolve()
    if work.is_relative_to(root.parents[2]):
        raise SystemExit("Use a fresh directory outside the repository")
    work.mkdir(parents=True, exist_ok=False)
    os.chdir(work)
    manifest = json.loads((root / "process/recipes.json").read_text(encoding="utf8"))
    for name, (source, digest) in manifest["images"].items():
        if hashlib.sha256((root / source).read_bytes()).hexdigest() != digest:
            raise ValueError(source)
        shutil.copyfile(root / source, name + ".png")
    for step in (coatless, detail, proofread, hem, feather, wink, restore, revise):
        step()
    rear()
    collar()
    gather()
    hocks()
    tender("cuddle")
    tender("cuddleoff")
    footing()
    ankle("lightpage", "rollclad")
    ankle("undopage", "rollbare")
    for name in ("curve", "cuddleoff", "ruddy", "rollclad", "rollbare"):
        target = name + ".png"
        revise_edge(Image.open(target).convert("RGB"), name).save(target)
    for key, rec in json.loads((root / "prints.json").read_text())["prints"].items():
        target = Path(rec["painting"] + ".png")
        if hashlib.sha256(target.read_bytes()).hexdigest() != rec["input"]:
            raise ValueError(target)
        print(key, "OK")


if __name__ == "__main__":
    main()
