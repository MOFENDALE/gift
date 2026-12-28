"""左向的角尖、三个角箍和角座共用一条转轴。"""

from functools import lru_cache

import cv2 as cv
import front61
import numpy as np
from head56 import smooth
from scipy.interpolate import RBFInterpolator
from v58.portrait.angle import curve
from v58.portrait.parts import Brush

# 头心 (200,500) 的 2× 冠窗。左两列为左转 22.5°，右两列为镜向 45°。
# fmt: off
RINGS = np.float64([
    (137,70,101,46),(157,48,113,37),(184,43,136,34),(201,48,157,38),
    (213,78,176,45),(213,95,187,58),(204,109,181,82),(180,116,156,99),
    (156,112,134,103),(141,98,117,93),
    (151,86,114,42),(157,67,128,44),(168,57,146,49),(189,47,171,68),
    (126,86,121,100),(124,108,123,119),(142,129,139,125),(179,138,173,120),
    (214,132,203,98),(229,116,212,75),(221,96,201,51),
    (121,114,124,121),(121,132,128,130),(142,147,141,143),(178,155,170,146),
    (213,150,209,130),(227,136,233,112),(226,126,237,83),
    (108,134,121,138),(112,156,121,151),(145,169,141,163),(182,175,178,167),
    (230,169,218,157),(247,152,249,142),(238,126,259,106),
    (112,157,118,152),(122,182,124,176),(152,196,138,187),(187,199,175,193),
    (226,196,220,188),(254,182,253,176),(249,156,271,155),
    (108,162,110,156),(96,184,96,182),(109,210,111,203),(155,223,155,216),
    (190,226,190,221),(238,221,229,216),(274,205,269,199),(280,184,294,173),
    (265,165,281,144),
    (78,177,78,171),(64,187,64,175),(67,232,63,232),(136,245,119,239),(232,245,203,243),
    (306,234,305,226),(313,186,313,174),(332,193,332,179),
])
# fmt: on


@lru_cache(13)
def rings(i):
    a = RINGS[:, :2]
    delta = RINGS[:, 2:] - a
    fit = RBFInterpolator(a + (i / 12) * delta, delta, smoothing=11)
    v, u = np.mgrid[-12:281:4, 40:353:4]
    return np.float32(fit(np.c_[u.ravel(), v.ravel()]).reshape(*u.shape, 2))


@lru_cache(1)
def oblique():
    return front61.eyes.expression("01", 0, 0, 0)


def point(t):
    # 角尖盖住背光面的第一圈，弧光沿同一根漆线转到左上。
    br = Brush(180, (-71, -8))
    pen = br.at()

    def shape(a, b, color, edge=0):
        pen(curve(a, b, t), color, edge=edge * 1.78)

    shape(
        "M121 119 C120 104 129 93 147 91 C190 77 235 102 226 131 C219 169 119 160 121 119Z",
        "M123 118 C120 98 132 67 162 57 C215 37 252 81 231 113 C206 153 126 163 123 118Z",
        (173 + 12 * t, 129 - 11 * t, 65, 26, "e44b23", "9c1515"),
        2.3,
    )
    shape(
        "M124 107 C122 87 133 60 150 66 C187 65 226 81 228 108 C233 151 128 147 124 107Z",
        "M122 112 C118 76 137 43 177 42 C208 43 226 62 204 99 C187 128 125 137 122 112Z",
        (175 - 14 * t, 114 - 17 * t, 54, 44, "fffbea", "edb698"),
        2.3,
    )
    shape(
        "M138 72 C150 49 171 40 193 44 C205 46 215 77 214 90 C214 125 145 127 138 85 Q135 77 138 72Z",
        "M101 46 C111 31 147 28 176 47 C201 61 184 87 159 98 C124 117 102 83 102 54 Q100 49 101 46Z",
        (166 - 41 * t, 62 - 20 * t, 56, 57, "ff7633", "ad1a15"),
        2.6,
    )
    shape(
        "M149 91 C150 67 167 47 195 47 Q166 57 154 91 L154 82 Z",
        "M112 42 C134 37 158 49 174 66 Q149 50 115 45 L123 42 Z",
        "ffbb41",
    )
    shape(
        "M152 83 Q161 51 190 49 Q168 58 152 83Z",
        "M116 42 Q147 35 170 65 Q141 45 116 42Z",
        "fff2b1",
    )
    return br.rgba()


def cap(img, p, plate):
    y0, x0, ink = plate
    x, y, w, roll = map(float, p.face[:4])
    k = img.shape[1] / 1280
    c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll))
    u = np.array([60, 60, 330, 330]) - 200
    v = np.array([0, 265, 0, 265]) - 500
    dx, dy = (u * c - v * s) / 2, (u * s + v * c) / 2
    i0, j0 = max(0, int((x + dx.min()) * k) - x0), max(0, int((y + dy.min()) * k) - y0)
    dst = ink[
        j0 : int((y + dy.max()) * k) - y0 + 1, i0 : int((x + dx.max()) * k) - x0 + 1
    ]
    if not dst.size:
        return
    ay, ax = np.indices(dst.shape[:2], dtype="f")
    ax, ay = (ax + i0 + x0) / k - x, (ay + j0 + y0) / k - y
    t = float(-2 * w - 1)
    t *= 1 + 0.55 * (1 - t) * (2 * t - 1)
    # 镜头在 x=宽度−1 处转为左向，接到同一像素中心。
    ax += t / k
    u = np.float32(200 + 2 * (ax * c + ay * s))
    v = np.float32(500 + 2 * (ay * c - ax * s))
    j = min(int(t * 12), 11)
    field = cv.addWeighted(rings(j), 1 - (t * 12 - j), rings(j + 1), t * 12 - j, 0)
    dx, dy = cv.split(
        cv.remap(
            field,
            (u - 40) / 4,
            (v + 12) / 4,
            cv.INTER_CUBIC,
            borderMode=cv.BORDER_REPLICATE,
        )
    )
    a, b = u - t * dx, v - t * dy
    h = 330 + (b - 500) / 1.72
    lean = np.clip(145 - h, 0, 98) * 0.52 + np.clip(97 - h, 0, 41) * 0.61
    r = (a - 200) / 1.72 + 0.5 * lean
    sx, sy = 417 + r / 1.08, h + 0.245 * (r - 7) * (1 - smooth(h, 92, 151))
    source = cv.remap(front61._frontal(), 2 * sx, 2 * sy, cv.INTER_LINEAR)
    sx, sy = 475 - (a + dx - 200) / 1.72, 325 + (b + dy - 500) / 1.72
    goal = cv.remap(oblique(), 2 * sx, 2 * sy, cv.INTER_LINEAR)
    # 让三圈错时换笔。
    mix = 0.435 + 0.22 * smooth(v, 111, 216)
    patch = front61.rim(source, goal, smooth(t, mix - 0.075, mix + 0.075))
    top = cv.remap(point(t), 2 * (u - 71), 2 * (v - 8), cv.INTER_LINEAR)
    hand = smooth(t, 0, 0.23) * (1 - smooth(t, 0.81, 1))
    mask = 1 - smooth(v + np.maximum(u - 125, 0) * 0.22 * t, 96, 108)
    drawn = cv.add(
        top, cv.multiply(patch, cv.merge([255 - top[:, :, 3]] * 4), scale=1 / 255)
    )
    patch = front61.rim(patch, front61.mix(drawn, top, mask), np.full_like(u, hand))
    alpha = (
        smooth(u, 65, 92)
        * (1 - smooth(u, 300, 329))
        * (1 - smooth(v, 230, 252))
        * smooth(t, 0, 0.06)
    )
    # 角座与额绒共用一条轮廓。
    dst[:] = front61.rim(dst, patch, np.float32(alpha))
