"""腰腹的承重、余势与独立披边。坐标跟随胸髋，保持足谱和领扣原位。"""

from functools import lru_cache
from math import hypot

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d

import body56  # isort: skip


def prepare(lion, poses, samples):
    # 整、半拍共用同一次受力。相机推近时不能把景深变化当成肚子在弹。
    base = poses[::samples]
    mass = np.array([0.44 * p.hip[1] + 0.56 * p.chest[1] for p in base])
    load = np.array([p.load for p in base])
    span = np.array([p.chest[1] - p.hip[1] for p in base])
    t = np.arange(len(base))

    def lag(values, delay):
        return values[np.maximum(t - delay, 0)]

    # 起跳时腹绒落后，落地后先收、再下沉。披风比肋缘多走两拍。
    recoil = mass - 2 * lag(mass, 2) + lag(mass, 4)
    spring = {"black": 0.85, "white": 0.94, "pink": 1.09}.get(lion, 1)
    belly = 10 * spring * np.tanh((lag(mass, 2) - mass - 0.8 * recoil) / 33)
    belly += 8 * (lag(load, 3) - load)
    cloth = 8 * np.tanh((lag(span, 4) - span) / 34) + 0.6 * lag(belly, 2)
    values = gaussian_filter1d(
        np.column_stack((belly, cloth)), 1.15, axis=0, mode="nearest"
    )
    motion = CubicSpline(t, values)(np.minimum(np.arange(len(poses)) / samples, t[-1]))
    for p, pair in zip(poses, motion):
        p.girth = pair


@lru_cache(None)
def layers():
    # 从旧绣被的白边底线下刀，保留毛束间的暗线与前袖的滚边。
    cloth = body56.body53.mantle()
    y, x = np.ogrid[: cloth.shape[0], : cloth.shape[1]]
    edge = np.interp(
        x / 2,
        [0, 155, 177, 205, 229, 258, 268, 272, 304, 329, 346, 382, 413, 435, 460],
        [300, 277, 270, 259, 245, 249, 250, 246, 249, 244, 238, 223, 194, 164, 135],
    )
    hem = np.uint8(cloth * np.clip(edge * 2 - y, 0, 1)[..., None])
    d = body56.body53.canvas(476, 316)
    pen = d.paint
    pen(
        "M71 150 Q123 92 249 110 Q392 98 442 147 C443 214 398 257 350 269 L357 271 Q324 289 266 287 L273 291 Q236 290 211 279 L215 284 Q187 277 158 258 Q94 244 71 150Z",
        (299, 276, 160, 79, "d57243", "6b181d"),
        1,
        3.4,
    )
    pen(
        "M135 207 Q209 246 292 215 L420 173 Q402 232 362 249 Q340 260 308 261 L322 264 Q289 277 252 269 L266 275 Q216 270 181 243Z",
        (300, 265, 127, 58, "ffdb9a", "9f3627"),
    )
    pen(
        "M163 227 Q207 249 259 248 L244 251 Q279 261 301 250 L292 256 Q345 258 390 222 Q368 259 341 265 L352 265 Q315 282 276 278 L291 283 Q244 286 218 268 L224 275 Q184 263 163 227Z",
        (281, 264, 94, 41, "ffebc6", "c17758"),
    )
    pen(
        "M220 249 Q251 267 303 260 L290 266 Q318 267 345 256 Q315 274 281 271 L295 275 Q254 276 236 262 L242 268Z",
        "fff3d7",
    )
    pen(
        "M154 207 L402 165 Q381 218 333 240 L346 238 Q322 252 272 254 L281 258 Q234 257 211 249 L217 256 Q170 247 154 207Z",
        "712020",
        0.46,
    )
    return hem, np.asarray(d.image.convert("RGBa"))


def trunk(img, p):
    gain = getattr(p, "flow_gain", 1.0)
    if not gain:
        body56.trunk(img, p)
        return
    x, y = p.hip
    c, d = p.chest
    width, rise = c - x, d - y
    span = abs(width)
    short = max(0, 1 - abs(p.turn))
    half = (hypot(span, 28 * short) + 135 + 98 * short) / 2
    middle = (x + c) / 2 + (16 * short - 13.5) * width / max(span, 120)
    box = (middle - half - 46, min(y, d) - 182, middle + half + 46, max(y, d) + 191)
    sway, trail = getattr(p, "girth", (0, 0))
    hem, fur = layers()
    # 正面看见的是胸宽。左右两幅在胸骨上会合，绝不拿接近零的轴距作分母。
    crest = min(1, 0.5 + span / 176)
    run = max(178, span)
    lean = rise * width / (run * run)

    def project(a, b, coat):
        lateral = (a - middle) / (2 * half)
        u = 0.5 + (lateral if width >= 0 else -lateral)
        flank = np.sin(np.pi * u)
        depth = (
            b
            - (y + d) / 2
            - np.clip((a - (x + c) / 2) * lean, -abs(rise) / 2, abs(rise) / 2)
        )
        z = np.clip((depth + 87) / 202, 0, 1)
        v = (depth + 10 * flank) * (1.08 + 0.09 * p.load) + 154
        if coat:
            if crest < 1:
                u = np.minimum(u, np.maximum(0, 1 - u) * crest / (1 - crest)) * (
                    0.56 + 0.44 * crest
                )
            v -= z * (p.hem + gain * (trail - 8 - 5 * p.load)) * flank
            return 454 * u - short * 58 * u * (1 - u) + z * 0.46 * p.hem, v
        # 绒腹的亮面朝上方光源，不随披风左右翻折。侧转时露出胸侧与腹窝。
        v -= flank * (sway - 11 * p.load - 5 + 4 * short)
        return 454 * (0.55 + lateral * 0.96 - 0.05 * width / run), v

    # 日常片首尾接 V5.8 站姿，沿原披边逐步露出绒腹。
    if gain < 1:
        old = body56.body53.mantle()
        hem = np.uint8(hem * gain + old * (1 - gain) + 0.5)
        fur = np.uint8(fur * min(1, 3 * gain) + 0.5)
    splat = body56.paint.splat
    splat(img, fur, box, lambda a, b: project(a, b, False))
    splat(img, hem, box, lambda a, b: project(a, b, True))
