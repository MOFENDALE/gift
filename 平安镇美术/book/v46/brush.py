"""Abdominal paint only. Local brush shapes in the plane of the ribs; no character generator."""

import itertools
from functools import lru_cache

import cv2 as cv
import numpy as np


def path(data):
    """Start xy, then / separates straight, quadratic or cubic brush segments."""
    start, *parts = data.split("/")
    points = [np.fromstring(start, sep=" ")]
    t = np.linspace(0, 1, 32)[1:, None]
    for part in parts:
        coords = np.fromstring(part, sep=" ").reshape(-1, 2)
        if len(coords) == 1:
            points.append(coords[0])
            continue
        assert len(coords) in (2, 3)
        row = [points[-1], *coords]
        while len(row) > 1:
            row = [a * (1 - t) + b * t for a, b in itertools.pairwise(row)]
        points.extend(row[0])
    return np.asarray(points)


def rgb(hexcode):
    return np.float32(list(bytes.fromhex(hexcode)))


def blend(ground, colour, opacity):
    c = rgb(colour) if isinstance(colour, str) else colour
    ground += (c - ground) * np.clip(opacity, 0, 1)[..., None]


@lru_cache(None)
def dab(stroke, blur):
    # 4 samples / unit for the receding tips of the brush.
    m = np.zeros((720, 1520), "uint8")
    cv.fillPoly(
        m, [np.rint((path(stroke) + [40, 40]) * 4).astype("i")], 255, cv.LINE_AA
    )
    if blur:
        m = cv.GaussianBlur(m, (0, 0), blur * 4)
    return m


class Wash:
    def __init__(self, image, u, v):
        self.image = image
        self.x = (u + 40) * 4
        self.y = (v + 40) * 4

    def dab(self, col, k, shape, blur=0.46):
        a = cv.remap(
            dab(shape, blur), self.x.astype("f"), self.y.astype("f"), cv.INTER_LINEAR
        )
        blend(self.image, col, a * (k / 255))


def fire(w):
    # Smoke-coloured root, two broken tongues in the direction of the tail.
    d = w.dab
    d(
        "8d211f",
        0.40,
        "28 42/51 47 53 22 79 26/66 27 63 39 65 44/78 25 106 23 130 44/109 32 93 44 99 53/104 61 116 56 116 50/117 66 91 70 86 54/83 49 84 44 86 40/62 62 49 46 28 42",
        0.68,
    )
    d(
        "ff955e",
        0.54,
        "77 65/98 76 117 69 124 55/129 44 118 33 108 38/101 41 103 52 112 50/102 62 88 47 98 35/109 20 136 25 145 45/152 60 164 57 177 46/168 64 149 69 138 59/126 76 99 82 77 65",
        0.67,
    )
    d(
        "ff945a",
        0.48,
        "133 30/150 40 143 19 163 14/152 25 162 33 172 27/153 49 145 46 133 30",
        0.7,
    )
    d(
        "ff9554",
        0.51,
        "166 69/189 61 182 40 209 35/202 39 201 44 200 48/222 28 246 41 264 25/253 45 227 48 217 60/221 51 226 48 226 48/200 69 191 57 166 69",
        0.79,
    )
    d(
        "9d2621",
        0.40,
        "190 73/217 72 234 57 240 49/239 62 230 70 225 71/244 69 253 55 273 58/247 64 247 84 190 73",
        0.86,
    )
    d("ffc46c", 0.51, "145 71/154 72 158 68 163 67/158 76 150 78 145 71", 1)


def thread(w):
    # Single-line coil, a turned-back ruyi and an interrupted double hem.
    d = w.dab
    d(
        "852119",
        0.74,
        "-15 32/55 18 56 72 128 75/211 81 234 64 267 47/300 30 322 57 335 69/332 79/294 48 288 51 270 58/217 86 185 90 121 85/62 81 54 35 -15 42",
    )
    d(
        "eeb14f",
        1,
        "-15 31/55 17 56 69 128 72/211 78 234 61 267 44/300 27 322 54 335 66/332 73/294 43 289 44 270 51/212 80 185 85 121 79/62 75 54 29 -15 38",
    )
    d("ffe096", 0.61, "61 46/101 80 177 83 238 58/200 77 104 92 61 46")
    d(
        "ffbd53",
        0.86,
        "64 42/83 55 104 66 120 63/136 60 140 46 132 36/123 24 102 29 104 44/105 54 119 56 121 46/123 40 115 38 112 43/112 32 128 34 128 45/128 63 99 67 97 45/94 21 124 13 139 31/156 50 137 78 108 68/82 60 76 51 64 42",
    )
    d(
        "f7b74d",
        0.87,
        "135 22/145 22 153 29 155 39/164 26 184 25 191 39/198 56 174 68 165 54/161 48 165 41 172 42/167 46 170 53 177 51/193 48 180 25 161 43/156 48 154 58 142 60/152 45 146 32 135 22",
    )
    d(
        "ffcf71",
        0.94,
        "140 18/141 12 148 6 157 5/159 13 157 20 153 25/148 20 145 19 140 18",
    )
    d(
        "ffc764",
        0.88,
        "197 58/211 48 199 30 221 23/214 35 219 43 228 36/225 50 210 45 197 58",
    )
    d("ffcb62", 0.86, "93 31/79 29 75 19 75 13/91 14 96 20 93 31")
    d("efac4c", 0.9, "197 22/203 14 208 13 212 13/211 18 205 24 197 22")


def light(w):
    d = w.dab
    d(
        "ff6c46",
        0.22,
        "27 37/76 31 117 5 150 22/129 20 122 26 113 31/165 15 215 47 255 24/228 56 210 60 181 73/170 77 166 77 158 80/168 71/147 81 114 78 85 67/93 67 96 64 97 62/68 63 42 51 27 37",
        0.74,
    )
    d(
        "ff885b",
        0.16,
        "54 41/85 44 89 20 136 27/129 27 116 31 112 36/133 27 155 28 173 39/162 35 152 39 149 41/171 38 194 47 208 53/189 52 181 59 165 65/176 54/145 72 125 61 84 57/99 56 102 50 103 49/81 57 65 48 54 41",
        0.58,
    )


def apricot(w):
    d = w.dab
    d(
        "f57b4c",
        0.73,
        "29 47/52 54 80 14 117 23/112 17 101 13 91 12/133 10 136 26 168 23/227 21 258 35 290 4/281 19 273 35 262 45/277 39 283 35 293 22/277 62 241 83 211 82/217 85 220 85 226 86/174 98 127 92 78 78/90 79 94 77 98 76/51 71 38 55 29 47",
        2.2,
    )
    d(
        "ffac6f",
        0.77,
        "62 52/94 55 95 33 133 36/123 33 116 27 116 27/145 32 167 16 201 35/194 29 190 24 190 24/213 30 229 47 258 30/242 49 221 55 221 55/227 55 231 55 237 55/213 72 190 69 172 78/179 70/140 81 115 69 95 64/107 64 109 61 109 61/90 62 80 61 62 52",
        0.6,
    )
    d(
        "ffcf8c",
        0.55,
        "103 48/127 45 136 30 167 38/162 38 155 39 151 42/170 38 190 49 207 45/195 54 191 56 181 58/163 62 154 65 151 65/159 58/139 62 114 58 103 48",
        0.52,
    )

    d(
        "ffdda0",
        0.52,
        "136 44/151 39 164 52 189 46/181 50 177 53 166 54/169 51/160 53 149 56 141 51/148 51 152 49 152 49/142 48 132 49 125 52/130 46 133 46 136 44",
        0.45,
    )
    d(
        "f49156",
        0.56,
        "70 43/79 42 86 35 89 30/89 36 85 40 82 44/93 39 100 39 105 40/98 40 85 51 70 43",
        0.65,
    )
    d(
        "ffbf7c",
        0.68,
        "161 31/174 19 191 25 197 29/189 29 181 28 177 31/174 32 170 32 161 31",
        0.78,
    )


def paint(ink, col, u, v, scheme):
    w = Wash(ink, u, v)
    # Faint broken locks running into the darker flank. Leave the belly centre quiet.
    w.dab(
        "7b1a1a",
        0.22,
        "14 19/51 46 68 49 88 51/75 52 65 52 58 50/69 56 76 59 84 61/52 59 27 44 14 19",
        0.72,
    )
    w.dab(
        "ff976b",
        0.24,
        "43 25/66 32 69 10 95 14/88 15 83 18 79 23/92 18 97 19 100 19/80 24 73 41 43 25",
        0.76,
    )
    w.dab(
        "9b2122",
        0.24,
        "153 84/196 84 225 60 239 58/235 64 231 65 228 69/246 63 246 61 269 47/249 73 201 92 153 84",
        0.48,
    )
    w.dab("ff9966", 0.34, "205 24/224 25 234 14 253 2/246 12 241 23 205 24", 0.7)
    if scheme == "B":
        layer = ink.copy()
    {"A": light, "B": thread, "C": fire, "D": apricot}[scheme](w)
    # Tone and occlusion are applied to the pigment, not painted over the gold.
    if scheme == "B":
        # Lose the band into shadow at both ends, never a horizontal strap.
        amount = np.clip((u + 13) / 39, 0, 1) * np.clip((329 - u) / 51, 0, 1)
        ink[:] = ink * amount[..., None] + layer * (1 - amount[..., None])
        w.dab("ffedac", 0.62, "107 23/121 14 134 22 137 29/126 21 116 20 107 23", 0.36)
        w.dab("ffdc83", 0.67, "164 34/173 26 186 31 188 36/179 31 175 30 164 34", 0.45)
    if scheme == "C":
        w.dab(
            "ae311c",
            0.46,
            "121 45/114 53 126 61 138 58/134 56 131 52 131 50/140 55 146 56 151 55/137 50 130 41 121 45",
            1.1,
        )
        w.dab(
            "ffbf75",
            0.42,
            "199 58/218 58 221 44 245 39/234 46 228 53 225 54/230 49/214 58 210 60 199 58",
            0.5,
        )
    ink *= col[..., None]
