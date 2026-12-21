"""梅花封与如意绳。信封附在齿间的结上，纸页无私人内容。"""

from functools import lru_cache

import cv2 as cv
import numpy as np

from score import key, pose, screen  # isort: skip
import body53
import head55


@lru_cache(None)
def silk():
    p = body53.canvas(240, 220)
    d = p.paint
    # The long pickup loop, with both ends passing into the back of the fold.
    d(
        "M119 11 Q88 21 78 76 L84 78 Q98 28 121 19 Q150 35 156 79 L162 76 Q154 26 119 11Z",
        "f9ae42",
        1,
        2,
    )
    d(
        "M116 15 Q86 40 82 69 Q89 37 116 15 M122 15 Q151 34 155 62 Q145 32 122 15",
        "ffefa6",
    )
    d(
        "M110 14 Q81 -1 84 17 Q90 32 117 20 L126 21 Q156 31 157 14 Q154 1 130 13 Q123 5 110 14Z",
        "b21c1b",
        1,
        2.5,
    )
    d(
        "M110 15 Q88 7 89 14 Q94 20 110 15 M130 16 Q148 7 151 13 Q151 20 130 16",
        "ffb143",
    )
    d(
        "M111 12 Q117 5 128 11 L129 22 Q119 28 111 21Z",
        (115, 14, 14, 12, "fff4ad", "dc5617"),
        1,
        2,
    )
    d(
        "M14 73 Q14 67 22 66 L217 66 Q226 66 225 73 L225 189 Q225 195 217 195 L22 195 Q14 195 14 188Z",
        (125, 83, 136, 115, "ee3520", "941121"),
        1,
        4,
    )
    d("M19 181 L19 78 Q63 102 103 124Z M222 178 L138 125 L222 74Z", "771526", 0.45)
    d(
        "M16 187 L107 120 Q119 111 134 121 L223 187 L222 192 L17 192Z",
        (144, 198, 143, 76, "f65426", "ae1220"),
        1,
        2,
    )
    d(
        "M23 182 L110 121 L109 126 L28 183 L210 183 L130 125 L130 121 L216 182 L216 187 L23 187Z",
        "f6ac49",
    )
    d("M17 70 L222 70 L222 85 L133 147 Q119 157 102 145 L17 86Z", "730d1a", 0.69)
    d(
        "M16 69 L222 69 L222 77 Q183 105 132 135 Q119 143 107 135 L16 77Z",
        (89, 75, 134, 67, "ff6531", "c81a19"),
        1,
        2.5,
    )
    d(
        "M21 71 L218 71 L218 76 L133 131 L126 130 L208 75 L31 75 L110 130 L104 130 L21 76Z",
        "ffce5f",
    )
    d(
        "M56 89 Q92 73 118 104 Q136 78 182 88 Q136 87 120 119 Q108 90 56 89",
        "ffca58",
        0.52,
    )
    d(
        "M120 105 C155 105 155 155 120 155 C86 155 86 105 120 105Z",
        (111, 113, 37, 35, "fff6ae", "dc6c1a"),
        1,
        2.7,
    )
    d("M120 111 C144 111 144 149 120 149 C95 149 95 111 120 111Z", "a3191b", 1, 1.9)
    d(
        "M120 123 C112 108 101 123 113 128 C99 130 111 145 119 134 C126 147 142 134 128 129 C141 120 123 112 120 123Z",
        "ffce6b",
    )
    d(
        "M111 161 Q84 148 70 161 Q81 160 83 167 Q70 176 52 169 Q65 185 85 174 Q111 151 120 179 Q131 153 155 174 Q174 185 188 169 Q170 177 158 167 Q162 160 171 161 Q156 148 131 161 Q141 160 145 166 Q130 158 120 170 Q108 158 94 166 Q99 159 111 161",
        "ffc95d",
    )
    return np.asarray(p.image.convert("RGBa"))


@lru_cache(None)
def leaf():
    p = body53.canvas(240, 220)
    d = p.paint
    d(
        "M21 194 Q27 117 16 26 Q111 11 223 26 Q207 82 218 194Z",
        (87, 70, 172, 154, "fffde0", "f1bd7a"),
        1,
        3,
    )
    d(
        "M29 187 L25 32 Q120 20 214 32 L208 185 L204 185 L210 35 Q120 24 29 35 L33 187Z",
        "da8a42",
    )
    d(
        "M33 41 Q47 39 49 31 Q51 48 33 53 M189 31 Q192 40 206 42 L206 54 Q189 49 189 31",
        "d77437",
    )
    d("M120 36 L191 106 L120 176 L49 106Z", "efa938", 1, 2, ink="c8491e")
    d("M120 42 L185 106 L120 170 L55 106Z", (114, 72, 64, 90, "fc4c1d", "99122a"))
    d("M116 48 L60 106 L66 112 L63 105Z M178 103 L121 165 L132 149Z", "fff3a1")
    # Carved brush radicals of 福, always public, without a personal name.
    d(
        "M92 79 Q102 78 106 84 L100 90 Q97 84 92 79 M80 96 L105 89 L111 93 L100 108 L109 112 L107 119 L99 113 L100 135 L92 131 L94 113 Q83 124 73 123 Q91 110 98 97 L84 102Z",
        "ffed94",
    )
    d(
        "M111 79 L143 74 L150 80 L114 85Z M114 88 L146 85 L150 90 L146 102 L116 104Z",
        "fff2a1",
    )
    d("M121 92 L140 90 L139 97 L121 98Z", "c9281b")
    d("M110 108 L149 103 L155 107 L149 133 L142 130 L118 134 L114 139Z", "ffe181")
    d(
        "M118 112 L127 111 L127 116 L118 117Z M133 110 L146 109 L145 114 L133 115Z M118 122 L127 121 L127 127 L118 128Z M133 120 L144 119 L143 125 L133 126Z",
        "b5291b",
    )
    return np.asarray(p.image.convert("RGBa"))


@lru_cache(None)
def pin(f):
    p = pose(f)
    return screen(head55.bite(p), p.scale)


# Tilt around the loop, not the paper centre. The light paper swings past the
# jaw after the catch and again after the two pairs of feet take weight.
# fmt: off
SWING=((167,8),(198,-9),(215,7),(241,-5),(264,4),(285,-2),(305,1),
       (315,-18),(322,-8),(330,-10),(336,-15),(346,13),(356,-8),(368,5),
       (382,-6),(393,-2),(411,8),(428,4),(441,-5),(454,2),(471,-7),(478,-3),
       (489,3),(500,0))
# fmt: on
def placement(f):
    if f < 322:
        x, y = pin(322)
        pt = key(
            f,
            (151, 1008, -179),
            (166, 1005, -154),
            (202, 979, 261),
            (214, 1004, 243),
            (240, 989, 281),
            (265, 1006, 263),
            (288, 1003, 258),
            (304, 985, 258),
            (312, 951, 248),
            (317, 920, 236),
            (320, 899, 234),
            (322, x, y),
        )
    else:
        pt = pin(min(f, 478))
    tilt = key(f, *SWING)[0]
    size, fold = key(
        f,
        (160, 0.71, 1),
        (321, 0.71, 1),
        (365, 0.72, 1),
        (410, 0.84, 1),
        (455, 0.97, 1),
        (466, 0.98, 1),
        (478, 0.98, 0.88),
        (492, 0.98, 0.38),
        (499, 0.98, 0.43),
        (504, 0.98, 0.4),
    )
    if f > 478:
        # The bottom edge stays at the paving as the flap tips towards camera.
        pt = pt + key(f, (478, 0, 0), (485, 28, 0), (497, 104, 0), (505, 101, 0))
        pt[1] += (650 - pt[1] - 179 * 0.98 * fold) * min(1, (f - 478) / 5)
    return pt, tilt, size, fold


def cord(img, t, s, pad):
    if not 154 <= t <= 339:
        return
    r = img.shape[1] / 1280
    x, y = placement(min(t, 322))[0]
    if t > 322:
        x, y = key(t, (322, x, y), (330, 961, 84), (339, 999, -30))
    a = np.array([640.0, 360.0]) + np.array([368, -381]) / s + [0, pad / r]
    b = np.array([640.0, 360.0]) + np.array([x - 640, y - 360]) / s + [0, pad / r]
    c = (a + b) / 2 + [12 * min(1, max(0, (t - 304) / 13)), 8]
    k = np.linspace(0, 1, 18)[:, None]
    pts = np.int32(((1 - k) ** 2 * a + 2 * k * (1 - k) * c + k * k * b) * r * 16)
    for color, width in [((119, 36, 26), 6), ((255, 187, 57), 3)]:
        cv.polylines(img, [pts], False, color, max(1, round(width * r)), cv.LINE_AA, 4)
    if t > 322:
        cv.circle(
            img, tuple(np.int32(b * r)), round(6 * r / s), (202, 52, 21), -1, cv.LINE_AA
        )


def patch(img, tex, at, angle, sx, sy, origin):
    r = img.shape[1] / 1280
    m = cv.getRotationMatrix2D((0, 0), -angle, 1)
    m[:, :2] *= np.array([sx, sy]) * r / 2
    m[:, 2] = r * at - m[:, :2] @ (np.array(origin) * 2)
    box = m @ np.array([[0, 480, 0, 480], [0, 0, 440, 440], [1, 1, 1, 1]])
    l, t = np.maximum(0, np.floor(box.min(axis=1) - 1).astype(int))
    h, w = img.shape[:2]
    e, d = np.minimum([w, h], np.ceil(box.max(axis=1) + 1).astype(int))
    if e <= l or d <= t:
        return
    m[:, 2] -= [l, t]
    lay = cv.warpAffine(tex, m, (e - l, d - t))
    out = img[t:d, l:e]
    out[:] = cv.add(
        lay[:, :, :3],
        cv.multiply(out, cv.merge([255 - lay[:, :, 3]] * 3), scale=1 / 255),
    )


def draw(img, p):
    f = p.t
    if f < 160:
        return
    pt, tilt, size, fold = placement(f)
    if f > 460:
        from paint import shadow

        shadow(img, pt[0] + 8, 650, 132, 19, min(0.35, 0.016 * (f - 460)))
    if f > 552:
        k = key(f, (552, 0), (557, 0.05), (574, 1.05), (584, 0.96), (594, 1))[0]
        patch(
            img, leaf(), np.array([pt[0], pt[1] + 56]), -2, 1.02, k * 1.12, (120, 190)
        )
    patch(img, silk(), pt, tilt, size, fold * size, (120, 16))
