"""专场远鬓与玄雷髭须。原饰件按原尺寸入画，随转头从眉绒后遮入。"""

from copy import copy
from math import cos, radians, sin
from types import FunctionType, SimpleNamespace

import cv2 as cv
import numpy as np
from seams import eyes
from seams.brush import paint, plate, smooth, stamp

from costume import landmarks, plume  # isort: skip


def _local(q, u, v):
    x, y, _, roll = q.face[:4]
    a = radians(roll)
    s = float(q.scale)
    return (
        480 + s * ((x - 640) * 0.75 + u * cos(a) - v * sin(a)),
        270 + s * ((y - 360) * 0.75 + u * sin(a) + v * cos(a)),
    )


def _patch(q, x, y, radius):
    s = float(q.scale)
    a = radians(q.face[3])
    left = max(0, int(x - radius * s) - 2)
    t = max(0, int(y - radius * s) - 2)
    r = min(960, int(x + radius * s) + 3)
    b = min(540, int(y + radius * s) + 3)
    dx = (np.arange(left, r, dtype="f") - float(x)) / s
    dy = (np.arange(t, b, dtype="f")[:, None] - float(y)) / s
    return np.s_[t:b, left:r], dx * cos(a) + dy * sin(a), dy * cos(a) - dx * sin(a)


def _temple(rgb, q, lion, tex):
    # 角度越大，远耳越靠外。按眉骨弧切走内下沿，宝珠与花瓣保持原比例。
    t = abs(float(q.face[2]))
    side = -1 if q.face[2] < 0 else 1
    scale = float(q.scale)
    lift = getattr(q, "ear", 0)
    turn = smooth(t, 0.27, 1)
    x, y = _local(q, side * (104 - 8 * t + 25 * turn), -94 - 6 * t - 0.18 * lift)
    factor = 1 if side < 0 else 0.72
    box, u, v = _patch(q, x, y, 70 * factor)
    # 左簪大、右簪小，按各自的绣面坐标裁切，不在正面交换大小。
    unit = 0.72 / factor
    u *= side * unit
    v *= unit
    # 只在遮挡边缘留一个屏幕像素的抗锯齿。
    edge = (
        0.64 * u - v - 0.008 * u * u - (t - 0.75) * 114 - 290 * max(t - 0.755, 0) ** 2
    )
    visible = np.clip(edge * (scale / unit) + 0.5, 0, 1)[:, :, None]
    win = rgb[box]
    prev = win.copy()
    pin = eyes.embroidery.pin if lion == "pink" else stamp
    pin(
        rgb,
        tex,
        x,
        y,
        -side * 93 * factor * scale,
        94 * factor * scale,
        q.face[3] + side * (7 + 0.38 * lift),
    )
    win[:] = prev + (win.astype("f") - prev) * visible + 0.5


def _beard(src, q):
    # 旧画笔的暖口椭圆盖住了须下沿。只取鼻下连通的奶绒，不给牙列着墨。
    t = abs(float(q.face[2]))
    side = -1 if q.face[2] < 0 else 1
    x, y = _local(q, 15 * side, 45)
    box, u, v = _patch(q, x, y, 184)
    u = u * side + 15
    v += 45
    r, g, b, a = cv.split(src[box])
    flax = (a > 170) & (r > 185) & (g > 149) & (b > 109) & (v > 10) & (v < 91)
    # 先断开嘴角贴到上须的细牙弧，再把连通的须片扩回毛边。
    d = round(q.scale * 5)
    core = cv.erode(
        flax.astype("uint8"),
        cv.getStructuringElement(cv.MORPH_ELLIPSE, (d * 2 + 1, d * 2 + 1)),
    )
    _, labels = cv.connectedComponents(core)
    bridge = np.interp(t, [0, 1, 1.4, 1.6, 1.8, 2], [3, 41, 79, 104, 127, 132])
    picks = np.unique(labels[(abs(u - bridge) < 20) & (v > 29) & (v < 45)])
    hair = np.isin(labels, picks[picks != 0]).astype("uint8")
    hair = cv.dilate(
        hair, cv.getStructuringElement(cv.MORPH_ELLIPSE, (d * 2 + 5, d * 2 + 5))
    )
    mask = (
        hair
        * np.clip((g.astype("f") - 82) / 50, 0, 1)
        * np.clip((b.astype("f") - 49) / 50, 0, 1)
    )
    ramp = np.clip((g.astype("f") - 150) / 105, 0, 1)
    ink = np.float32([39, 34, 55]) + ramp[:, :, None] * np.float32([66, 68, 82])
    return box, cv.GaussianBlur(mask, (3, 3), 0.48)[:, :, None], ink


def _mantle(q, spine):
    """旧绣笔以髋在胸左为正向。只换笔的局部坐标，实画始终在原世界。"""
    if q.turn >= 0:
        return q, spine

    def reflect(point):
        return np.array([1280 - point[0], point[1]])

    p = copy(q)
    p.sign = -1
    p.turn = -q.turn
    p.hip, p.chest = reflect(q.hip), reflect(q.chest)
    p.face = np.array(q.face, dtype=float)
    p.face[0] = 1280 - p.face[0]
    p.face[2:5] *= -1
    # V60 按 angle < 0 选择远侧。胸朝左而头恰好正对时仍取画左大簪。
    if p.face[2] == 0:
        p.face[2] = -1e-10
    order = (2, 3, 0, 1)
    p.feet = [(reflect(q.feet[i][0]), q.feet[i][1]) for i in order]
    p.ankles = [q.ankles[i] for i in order]
    line = spine.copy()
    line[:, 0] = 1280 - line[:, 0]
    return p, line


def _pads(rgb, raw, p, point, scale):
    # 取趾垫的珊瑚色内芯。翻腕时前后足会重叠，不能按掌号把同窗的袖绒也还原。
    # V56 掌垫主色 cf4743…ffb38c，近似色 cc8063 在腕绒。先排除绒边，再带回一圈亮色。
    radius = round(72 * scale)
    for i, (foot, _) in enumerate(p.feet):
        reveal = p.ankles[i][3]
        if reveal < 0.07:
            continue
        x, y = point(*foot)
        x0, x1 = max(0, round(x) - radius), min(960, round(x) + radius + 1)
        y0, y1 = max(0, round(y) - radius), min(540, round(y) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        window = np.s_[y0:y1, x0:x1]
        ref = raw[window]
        red, green, blue = cv.split(ref)
        split = cv.subtract(red, green)
        rose = (
            (red > 151) & (split > 84) & (blue > 48) & (cv.subtract(green, blue) < 34)
        )
        seed = cv.morphologyEx(
            rose.astype("uint8"),
            cv.MORPH_OPEN,
            cv.getStructuringElement(cv.MORPH_ELLIPSE, (3, 3)),
        )
        if not cv.countNonZero(seed):
            continue
        cover = cv.dilate(seed, None)
        cover *= (split > 64) & (blue > 43) & (cv.subtract(green, blue) < 39)
        mask = cv.GaussianBlur(cover.astype("f"), (3, 3), 0.55) * smooth(
            reveal, 0.07, 0.23
        )
        dst = rgb[window]
        dst[:] = dst + (ref.astype("f") - dst) * mask[:, :, None] + 0.5


def costume(alpha, q, id):
    """Same in-place RGBA contract as seams.eyes.costume, for shows only."""
    walk = hasattr(q, "swing")
    side = -1 if q.face[2] < 0 else 1
    t = abs(float(q.face[2]))
    black = id == "black"
    if id == "red" or not (walk or 0.27 < q.face[2] < 1 or black):
        return eyes.costume(alpha, q, id)
    original = eyes.embroidery.pin if id == "pink" else stamp
    crown = plate(id, "crown")
    beard = plate(id, "moustache") if black else None
    if black:
        box, mask, ink = _beard(alpha, q)
    scale = float(q.scale)
    front = 1 - smooth(t, 0, 0.88)
    angle = radians(q.face[3])
    c, s = scale * cos(angle), scale * sin(angle)
    lock = plate(id, "lock") if id != "pink" else None
    light = 1
    if walk:
        root, tip = getattr(q, "plume", (q.swing, q.swing))
        light = smooth(abs(root + (tip - root) * 61 / 80), 0.20, 0.66)

    def place(rgb, tex, x, y, w, h, rot, opacity=1.0, curve=0.0, head=None):
        if tex is crown and 0.27 < t < 1:
            if side * w > 0:
                original(rgb, tex, x, y, w, h, rot, opacity)
                _temple(rgb, q, id, tex)
            return
        if black and tex is beard:
            if side * w < 0:
                return
            win = rgb[box]
            win[:] = win + (np.minimum(ink, win) - win) * mask + 0.5
            strokes = win.copy()
            left, top = box[1].start, box[0].start
            k = smooth(t, 1.14, 1.88)
            # 将翘梢沿口鼻伸展，远侧金纹随须根越过鼻后。
            root = np.interp(t, [0, 1, 1.5, 2], [0, 37, 82, 111])
            u = smooth(t, 0, 1)
            a, b = _local(q, side * (root + 70 - 15 * u), 49 - 12 * u)
            shift = 8 * k * q.scale
            correction = 9 * front if side < 0 else 0
            near = (
                x + shift * cos(angle),
                y + shift * sin(angle),
                w + 19 * k * scale,
                rot - 4 * k - correction,
            )
            far = (
                a,
                b,
                -side * (149 - 52 * u) * scale,
                q.face[3] + side * (-3 + 24 * k) - correction,
            )
            # 两卷交接处保持同一根压在上面。
            for ax, ay, width, tilt in (near, far) if side > 0 else (far, near):
                stamp(strokes, tex, ax - left, ay - top, width, h, tilt)
            win[:] = win + (strokes.astype("f") - win) * mask + 0.5
            return
        if tex is lock and h > 45 * scale:
            # 尾结绕切线旋转，不能随胸换向。过背时先藏在披面后。
            w = abs(w)
            opacity *= light
        elif side < 0:
            if tex is plate(id, "mirror") or tex is lock:
                w = abs(w)
                if tex is lock:
                    rot += 26
            elif id != "pink" and tex is plate(id, "brow"):
                direction = 1 if w < 0 else -1
                x += (6 * c - direction * s) * front
                y += (6 * s + direction * c) * front
                w += (4 if black else -2) * scale * front
                h -= direction * 3 * scale * front
            elif id == "pink" and tex is plate(id, "cheek"):
                nx, _, fx, _ = landmarks(t)[8:]
                x, y = _local(
                    q,
                    (-nx + 6 if w < 0 else -fx - 7) + 3 * front,
                    35 if w < 0 else 35 - 17 * smooth(t, 0, 1),
                )
        original(rgb, tex, x, y, w, h, rot, opacity, curve, head)

    def sockets(yaw):
        # 每眼按原画照明。画左的虹膜取色窗略宽，过正面保留这个差别。
        points = landmarks(yaw)
        nx, ny, fx, fy = points[8:]
        points[8:] = fx - 2 * front, fy + 2 * front, nx - 2 * front, ny - 2 * front
        return points

    def flower(rgb, src, x, y, rot, scale, amount, lion):
        plume(rgb, src, x, y, rot, scale, amount * light, lion)

    # 每次调用只替换本地贴花笔。保留两次染瞳、桃花滤采样和旧画笔的其余层次。
    local = dict(paint.__globals__, stamp=place)
    pose = q
    if walk:
        import train61

        pose, line = _mantle(q, train61.spine(q))
        local.update(
            tail=SimpleNamespace(spine=lambda _: line), plume=flower, pad_colour=_pads
        )
    if side < 0:
        local["landmarks"] = sockets
    draw = FunctionType(paint.__code__, local)

    def brush(pixels, light_pose, lion, key):
        local_pose = copy(pose)
        local_pose.lid = light_pose.lid
        return draw(pixels, local_pose, lion, key)

    old = eyes.costume
    run = FunctionType(
        old.__code__,
        dict(old.__globals__, repaint=brush, embroidery=SimpleNamespace(paint=brush)),
    )
    if side < 0 and front:
        # 旧笔按 -44/+49 留出鼻珠，换向后内眼角会错开 5 粒。
        # 只将这个取色窗沿眼线复位，面部各件与瞳光仍用真实姿态。
        glaze = copy(q)
        glaze.face = np.array(q.face, dtype=float)
        glaze.face[:2] += np.array([cos(angle), sin(angle)]) * (5 * front / 0.75)
        return run(alpha, glaze, id)
    return run(alpha, q, id)
