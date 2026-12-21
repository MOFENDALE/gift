"""V5.3 mantle and articulated legs. Input poses use the V5.2 world grid."""

from functools import lru_cache

import numpy as np
import paint
from chart import key
from PIL import Image


def canvas(w, h):
    # Composite glazes over transparent paper, premultiply only for splat.
    d = paint.ink(w, h)
    d.image = Image.new("RGBA", (2 * w, 2 * h))
    return d


def trunk(img, p):
    x, y = p.hip
    c, d = p.chest
    f = p.f
    trail = key(
        f,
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
    )[0] + getattr(p, "hem", 0.0)
    tuck = key(f, (0, 0), (52, 0), (76, 1), (92, 1), (99, 0), (117, 0.48), (135, 0))[0]

    def mapping(a, b):
        k = np.clip((a - x) / (c - x), 0, 1)
        v = b - y - (d - y) * k
        z = np.clip((v + 90) / 240, 0, 1)
        return (
            (a - x) * 302 / (c - x) + 102 + z * (trail * 0.5 - 18 * tuck),
            v * (1.1 + 0.16 * tuck) + 154 - np.sin(k * np.pi) * (z * trail - 8 * tuck),
        )

    paint.splat(
        img, mantle(), (x - 185, min(y, d) - 188, c + 159, max(y, d) + 172), mapping
    )


@lru_cache(None)
def mantle():
    # Preserve the original saddle's vermilion underpainting and two scallops.
    # Embroider the cloud tips and break the lower pile into overlapping locks.
    d = canvas(476, 316)
    base = paint.coat().copy()
    # The inherited cel uses a colour key. Restore its narrow antialiased ink edge.
    edge = (base[:, :, 1] > base[:, :, 0]) & (base[:, :, 3] > 0)
    base[edge, :3] = np.uint16(base[edge, 3:]) * [88, 23, 16] // 255
    d.image = Image.frombytes("RGBa", d.image.size, base.tobytes()).convert("RGBA")
    p = d.paint
    p(
        "M91 73 Q86 99 111 103 Q135 105 137 77 Q131 98 112 98 Q93 98 91 73 M150 80 Q177 51 221 60 Q184 45 150 80 M201 88 Q231 103 247 78 Q244 105 201 88 M140 153 Q177 108 194 151 Q164 121 140 153 M165 165 Q189 190 207 158 Q199 193 165 165",
        "991820",
        0.78,
    )
    p(
        "M152 74 C136 80 142 56 117 63 Q128 56 137 62 Q143 66 152 74 M130 56 Q145 45 178 45 Q147 41 130 56 M176 68 Q200 57 211 74 Q197 67 192 75 Q186 69 176 68 M248 72 Q256 80 271 71 Q258 71 256 62 Q254 69 248 72 M114 141 Q136 129 141 119 Q140 133 114 141 M210 147 Q218 151 227 144 Q224 135 216 139 Q221 141 216 145 Q206 142 212 136 C225 127 244 146 224 151 Q214 154 210 147 M38 194 Q41 201 54 200 Q41 207 50 218 C41 209 38 207 38 194 M176 218 Q181 217 185 210 Q187 216 195 218 L186 222 L183 228 Q181 222 176 218",
        "ffcf66",
    )
    p(
        "M139 49 Q111 46 99 71 Q105 51 139 49 M226 63 Q243 77 217 88 Q237 75 226 63 M69 102 Q112 125 162 84 Q109 132 69 102 M48 168 Q72 192 115 170 Q72 197 48 168 M190 145 Q204 157 187 166 Q199 159 190 145 M126 202 Q136 213 161 216 Q140 218 126 202",
        "fff4a6",
    )
    p(
        "M70 116 Q114 144 164 100 Q116 147 70 116 M50 180 Q78 207 122 183 Q80 212 50 180 M133 179 Q183 221 241 171 Q187 227 133 179",
        "c76b28",
        0.7,
    )
    # The undercut shadow falls into the hind sleeve. Keep a narrow lit ridge.
    p(
        "M20 223 Q47 241 87 236 Q68 242 54 240 Q95 248 119 230 L135 236 Q152 253 183 245 Q167 251 161 254 Q206 248 231 223 Q263 235 289 225 L306 234 Q287 246 244 237 L260 245 Q242 246 229 241 Q214 254 194 258 L206 251 Q181 267 136 262 L142 258 Q129 256 118 247 Q107 255 91 256 L95 252 Q66 257 46 244 L55 245 Q30 239 20 223",
        "c37453",
        0.72,
    )
    p(
        "M17 215 C47 231 85 235 121 223 Q112 240 89 247 L94 242 Q74 252 49 242 L61 243 Q29 238 17 215 M95 232 Q115 228 120 222 Q163 252 229 216 Q222 231 210 235 L219 233 Q202 253 176 255 L185 250 Q143 263 119 239 Q112 245 95 245 L105 240 L89 240 M228 215 Q265 225 293 218 L279 224 L294 225 Q284 238 254 231 L261 236 Q235 236 222 224",
        "fff7e4",
    )
    p(
        "M18 222 Q34 240 68 237 L54 238 Q64 244 84 240 Q69 249 33 235 M91 248 L118 231 Q123 239 147 241 L127 242 Q132 250 163 255 Q138 258 114 244 M190 245 Q207 240 226 221 Q207 249 185 251 L195 245 M230 222 Q246 227 271 225 Q249 233 230 222",
        "f8d4b4",
    )
    p(
        "M33 226 Q79 240 112 227 Q92 242 46 234 M125 227 Q169 251 225 221 Q211 236 185 241 L199 236 Q162 252 135 238 M237 219 Q256 224 290 220 Q273 229 237 219",
        "fffef3",
    )
    p(
        "M22 217 Q61 237 103 226 Q63 241 22 217 M96 254 Q108 251 121 238 Q113 252 96 254 M129 257 Q154 265 171 260 L160 265 Q181 265 212 252 Q174 278 129 257 M225 245 Q247 243 254 247 Q240 247 233 245",
        "9a4333",
        0.9,
    )
    p(
        "M283 167 Q292 207 333 205 Q316 218 294 201 L301 211 Q279 194 283 167 M312 216 Q349 219 377 188 Q369 209 351 213 L359 213 Q341 226 312 216",
        "ffefd4",
    )
    return np.asarray(d.image.convert("RGBa"))


@lru_cache(None)
def sleeve(front):
    # Shoulder (100,48) -> wrist (100,218). Shoulder is buried beneath the saddle.
    d = canvas(204, 260)
    p = d.paint
    p(
        "M34 79 C36 13 88 2 128 23 Q168 42 164 106 L155 162 Q161 198 150 222 C142 249 51 249 41 217 L36 174 Q27 138 34 79Z",
        (78, 100, 79, 127, "eb522b", "8c1517"),
        1,
        4.7,
    )
    p(
        "M49 109 Q68 141 114 111 Q137 102 160 121 L154 170 Q126 161 102 186 Q60 214 40 163Z",
        "ad181a",
        0.78,
    )
    p(
        "M45 73 Q48 37 93 31 Q70 35 55 64 L68 54 Q53 67 43 94Z M89 37 Q134 23 154 76 Q134 40 89 37",
        "ff8851",
        0.67,
    )
    p(
        "M34 108 Q55 143 88 122 Q129 87 163 114 L161 132 Q133 113 100 140 Q51 179 33 130Z",
        (84, 135, 67, 42, "fff1a0", "dc8435"),
        1,
        3.6,
    )
    p(
        "M37 134 Q61 166 98 138 Q129 115 157 132 L158 141 Q129 124 101 147 Q61 179 37 134",
        "761315",
        0.72,
    )
    p(
        "M40 121 Q59 146 87 128 Q62 152 40 121 M94 141 Q132 103 157 126 Q131 111 94 141",
        "fffbd6",
    )
    if front:
        p(
            "M42 91 C57 55 111 65 96 95 C84 119 57 105 69 90 Q78 78 86 92 Q79 88 76 95 C95 103 88 53 42 91 M58 165 Q81 174 105 153 Q138 126 149 151 C157 173 109 175 126 153 Q127 164 137 157 C125 139 99 190 58 165",
            "ffd56f",
        )
    else:
        p(
            "M69 104 C48 76 105 50 119 79 Q127 93 112 99 Q98 102 100 88 Q111 95 112 85 C112 69 69 79 69 104 M83 181 Q109 142 136 148 Q128 164 116 161 Q99 163 83 181",
            "ffbd54",
        )
    p(
        "M38 165 Q72 207 114 174 Q138 157 155 165 L154 187 Q131 178 112 199 Q76 228 39 188Z",
        (76, 186, 74, 34, "ffe898", "cf7029"),
        1,
        3.8,
    )
    p(
        "M47 187 Q73 211 106 189 Q76 219 47 187 M119 177 Q133 163 153 170 Q137 167 119 177",
        "fff7b6",
    )
    return np.asarray(d.image.convert("RGBa"))


@lru_cache(None)
def paw():
    # The fore edge flattens at local y=152. Three toe bulbs overlap the sole.
    d = canvas(208, 166)
    p = d.paint
    p(
        "M44 88 C32 55 142 41 153 78 Q179 91 174 122 Q171 139 151 140 Q141 153 112 149 Q91 155 69 149 C33 150 16 127 44 88Z",
        (110, 102, 75, 55, "f46033", "a32018"),
        1,
        4.4,
    )
    p(
        "M39 105 Q55 124 76 127 Q82 108 112 110 L109 103 Q142 109 157 97 L147 98 Q125 78 51 85Z",
        "761417",
        0.68,
    )
    p(
        "M37 117 Q47 142 69 137 Q62 111 93 108 Q65 114 78 142 Q93 148 113 140 Q109 110 134 103 Q117 112 120 140 Q143 144 148 127 L150 135 Q170 130 172 111 Q174 138 151 138 Q132 153 113 146 Q86 154 69 146 Q35 148 37 117",
        "861316",
        0.86,
    )
    p(
        "M68 149 Q58 110 94 108 Q64 116 75 149 M111 148 Q104 110 137 102 Q113 112 117 150 M153 138 Q164 116 147 100 Q169 111 153 138",
        "691313",
    )
    p(
        "M40 118 Q47 99 68 110 Q48 103 40 118 M78 130 Q80 108 111 117 Q85 115 78 130 M122 125 Q123 102 145 107 Q127 108 122 125",
        "ff9961",
        0.92,
    )
    p("M53 145 Q58 152 95 151 Q141 153 152 137 Q107 148 53 145", "71171a", 0.86)
    p(
        "M33 48 Q65 73 103 60 Q127 42 155 45 L153 50 Q176 57 170 72 L165 67 Q173 84 159 94 L161 88 Q152 96 132 92 L137 97 Q110 93 86 107 Q63 117 37 103 L42 104 Q24 96 27 79 L31 82 Q25 60 33 48Z",
        (75, 67, 83, 43, "fffbe5", "d78368"),
        1,
        4.5,
    )
    p(
        "M32 57 Q65 78 102 65 Q131 48 149 51 Q132 61 133 76 L139 67 Q142 79 158 85 L145 86 Q116 79 95 95 L102 85 Q71 112 43 101 L61 98 Q25 95 32 57",
        "fff2d7",
    )
    p(
        "M35 60 Q71 86 118 60 Q100 65 87 83 L91 75 Q74 98 47 90 L57 85 Q41 82 35 60 M133 62 Q139 50 155 56 Q166 62 163 77 L159 69 Q149 78 148 64 L141 72Z",
        "fffef0",
    )
    p(
        "M89 103 Q103 88 122 86 L111 92 Q140 85 157 95 Q118 90 89 103 M40 99 Q52 108 73 104 Q57 111 40 99",
        "b5664b",
    )
    p(
        "M36 69 Q42 96 72 90 L65 95 Q87 94 109 76 Q91 100 68 102 L75 98 Q39 103 36 69 M107 82 Q112 65 132 61 L124 69 Q120 68 107 82 M135 80 Q147 89 162 81 Q158 92 135 80",
        "ffedcf",
    )
    p(
        "M41 75 Q49 88 57 88 L54 84 Q63 88 79 84 L73 89 Q97 82 102 75 Q82 96 63 91 L65 90 Q55 94 41 75 M116 69 Q125 54 149 54 Q131 56 116 69",
        "fffeed",
    )
    p(
        "M33 92 Q40 106 72 106 L65 109 Q99 105 106 91 Q88 112 60 111 Q36 107 33 92 M151 90 Q163 91 168 75 Q167 94 151 90",
        "974030",
    )
    p(
        "M38 125 Q39 107 68 108 Q52 107 46 117 L47 114 Q42 116 38 125 M78 136 Q80 107 111 116 Q98 114 90 123 L93 117 Q83 122 78 136 M123 124 Q131 104 149 108 Q138 106 135 113 L136 110 Q127 114 123 124",
        "ffae68",
    )
    p(
        "M39 131 Q46 146 68 142 L71 150 Q50 149 39 131 M76 142 Q86 148 111 142 L112 147 Q85 155 76 142 M118 144 Q141 144 150 131 Q146 149 118 144",
        "731219",
    )
    return np.asarray(d.image.convert("RGBa"))


@lru_cache(None)
def sole():
    # For every column take the lowest ink on the three round toes.
    # Its support after flexion anchors the silhouette to the supplied foot.
    mask = paw()[:, :, 3] >= 128
    col = np.flatnonzero(mask.any(axis=0))
    bottom = mask.shape[0] - 1 - mask[::-1, col].argmax(axis=0)
    return col / 2 - 100, bottom / 2 - 152


def legs(img, p, i):
    f = p.f
    foot, h = p.feet[i]
    front = i % 2
    far = i < 2
    start = (p.chest if front else p.hip) + [(54, 19, -3, -32)[i], -8]
    shade = (0.81, 0.71, 0.72) if far else 1
    size = (0.83, 0.89, 0.95, 1.0)[i]
    # The toe curls under before the elbow opens. A planted pad does not rotate.
    roll = key(
        f,
        (0, 0, 0, 0, 0),
        (87, -0.4, 0.5, -0.3, 0.2),
        (94, -0.24, 0.97, -0.28, 0.16),
        (99, -0.42, 1.19, -0.16, 0.42),
        (104, -0.66, 1.08, -0.5, 0.56),
        (107, -0.68, 0.82, -0.64, 0.34),
        (110, -0.42, 0.18, -0.53, 0.08),
        (114, -0.2, 0, -0.22, 0),
        (119, 0, 0, 0, 0),
    )[i]
    a = (roll if 87 <= f <= 119 else 0.46 if front else -0.36) * np.sin(
        min(1, h) * np.pi / 2
    )
    c, s = np.cos(a), np.sin(a)
    width = size * (1 - 0.075 * h)
    height = size * (1 + 0.06 * h)
    tx, ty = sole()
    tip = foot - [0.0, max(0.0, (ty * height * c - tx * width * s).max() - 0.5)]
    wrist = tip - np.array([s, c]) * height * 74
    # In a crouch the shoulder blade rises along the rib cage. Preserve the
    # elbow's vertical clearance when its projected distance to the wrist closes.
    if i == 2:
        start[0] += 23 * np.clip((235 - (p.chest[0] - p.hip[0])) / 50, 0, 1)
    gap = wrist[1] - start[1]
    target = (58, 48, 84, 95)[i]
    start[1] -= np.logaddexp(0, (target - gap) / 10) * 10
    axis = wrist - start
    length = max(np.linalg.norm(axis), 1)
    dx, dy = axis / length
    # Bend a smooth centreline between the two joints without shearing the paw.
    flex = np.clip((166 - length) / 118, 0, 1)
    elbow = -(11 + 14 * flex) * dy if front else (10 + 7 * flex) * dy

    def joint(x, y):
        u = (x - start[0]) * dy - (y - start[1]) * dx
        t = ((x - start[0]) * dx + (y - start[1]) * dy) / length
        k = np.clip(t, 0, 1)
        bow = elbow * np.sin(np.pi * k) ** 2
        if not front:
            bow += (12 + 4 * flex) * np.sin(2 * np.pi * k) * np.sin(np.pi * k) * dy
        radius = size * (1 + 0.08 * flex - 0.14 * k) * (1 - 0.14 * (1 - dy))
        return 100 + (u - bow) / radius, 48 + t * 170

    lo = np.minimum(start, wrist) - 150
    hi = np.maximum(start, wrist) + 150
    paint.splat(img, sleeve(front), (*lo, *hi), joint, shade)

    def pad(x, y):
        a, b = x - tip[0], y - tip[1]
        return 100 + (a * c - b * s) / width, 152 + (a * s + b * c) / height

    paint.splat(img, paw(), (*tip - 159, *tip + 159), pad, shade)
