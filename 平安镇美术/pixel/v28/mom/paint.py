"""把襟、肩线、袄摆和中裥分别穿回胸、肩、胯、膝。保留手画织纹，不转整件衣服。"""

import sys
from functools import lru_cache
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np
from lin.dress import arm, shoe
from palm import hand
from PIL import Image, ImageDraw
from portrait import stamp
from v27.mom.face import MARKS

from . import Paper, dress, face, ink
from .rig import point

sys.path.append(str(Path(__file__).resolve().parents[2] / "v27/wave"))
from v27.wave.step import boot


@lru_cache(None)
def shoes(far, pitch, reverse):
    # 鞋底压平时露白沿，蹬离时绣面围着前掌折弯；不转鞋袜一整片。
    b = Paper(54, 36)
    shoe(b, 0, 20, far)
    q = b.im.crop((20, 6, 46, 21))
    a = Image.new("RGBA", (26, 28))
    for i in range(26):
        t = min(1, max(0, (i - 3) / 18))
        h = round(max(pitch, 0) * t + max(-pitch, 0) * (1 - t))
        a.paste(q.crop((i, 0, i + 1, 15)), (i, 13 - h))
    if far:
        tint = {ink[a]: ink[b] for a, b in zip("GEDCecyx", "DBBAbauv")}
        a.putdata([tint.get(c, c) for c in a.get_flattened_data()])
        # 远足的鞋尖透视较短。
        a = a.resize((22, 28), 0)
    # 补齐承重面的底边；着跟窄，蹬离收至趾列，落稳后整个前掌贴地。
    x1, x2 = (1, 5) if pitch > 0 else (a.width - 7, a.width - 4) if pitch < 0 else (2, a.width - 4)
    bottom = a.getbbox()[3] - 1
    ImageDraw.Draw(a).line((x1, bottom, x2, bottom), fill=ink["#"])
    if reverse:
        a = a.transpose(0)
    return a


def legs(b, r, bones):
    for i, (_, _, _, hip, k, ank) in enumerate(bones):
        foot = [r.far, r.near][i]
        reverse = foot.direction < 0
        # 绸裤顺屈膝，内踝收窄。
        _, ay = ank
        for y in range(hip[1], ay + 4):
            first = y < k[1]
            p, q = (hip, k) if first else (k, ank)
            t = min(1, (y - p[1]) / max(1, q[1] - p[1]))
            x = point(p, q, t)[0]
            w = 11 if first else round(10 - 4 * t)
            for l, j, c in [
                (-w, w, "#"),
                (1 - w, w - 1, "0"),
                (3 - w, 2, "1"),
                (-2, 1, "2" if i else "1"),
                (3, w - 1, "1"),
            ]:
                b.stitch(c, x + l, y, x + j, y)
        if foot.direction != 1:
            kind = (
                "face"
                if abs(foot.direction) < 0.35
                else "outside"
                if abs(foot.direction) < 0.85
                else "left"
            )
            a = boot(kind, foot.direction > 0, bool(i))
            b.paste(a, foot.x - 24, foot.y - foot.lift - 19)
            continue
        a = shoes(not i, foot.pitch, reverse)
        b.paste(a, foot.x - (18 if reverse else 7), foot.y - foot.lift - a.getbbox()[3] + 1)


def sleeve(b, points, near, handkey):
    # 上下袖在肘窝以中间切线过渡，内侧褶收紧，滚边沿腕根的法向包住手。
    sh, el, wr = points[:3]
    x0, y0 = [min(v) - 19 for v in zip(sh, el, wr)]
    x1, y1 = [max(v) + 20 for v in zip(sh, el, wr)]
    yy, xx = np.mgrid[y0:y1, x0:x1]

    def along(p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = hypot(dx, dy)
        return ((xx - p[0]) * dx + (yy - p[1]) * dy) / n**2, ((xx - p[0]) * dy - (yy - p[1]) * dx) / n

    u, a = along(sh, el)
    v, c = along(el, wr)
    blend = np.clip((u - 1 + v) * 1.8 + 0.5, 0, 1)
    row = 7 + 33 * u * (1 - blend) + (33 + 39 * v) * blend
    col = 15 + a * (1 - blend) + c * blend
    # 缝头在弯肘处挤压出的褶，不沿整条袖身延伸。
    col += np.clip((row - 32) / 12, 0, 1) * np.clip((54 - row) / 10, 0, 1) * np.sin((row - 32) * 0.53)
    frame = np.asarray(arm(near))
    iy = np.rint(row).astype(int)
    ix = np.rint(col).astype(int)
    out = frame[iy.clip(0, 84), ix.clip(0, 30)].copy()
    out[(iy < 0) | (iy >= 85) | (ix < 0) | (ix >= 31)] = 0
    if handkey:
        a = hand(handkey)
        if handkey != "offer":
            angle = degrees(atan2(wr[0] - el[0], wr[1] - el[1]))
            a = a.rotate(round(max(-35, min(39, 0.68 * angle))), center=(40, 40))
        b.paste(a, wr[0] - 40, wr[1] - 40)
    b.paste(Image.fromarray(out), x0, y0)


Y, X = np.mgrid[31:235, -81:82]


def robe(b, r, cloth, body, bones):
    pelvis, waist, chest, nape, _ = body
    # 先按脊柱弯曲走中心，再让肩坡和盆坡在腰际反转。
    levels = [54, 67, 88, 114, 136, 175, 219]
    ks = [k[4][0] for k in bones]
    swing = r.near.x - r.far.x
    front = max(ks)
    back = min(ks)
    mid = (front + back) * 0.5
    dx = np.interp(
        Y[:, 0] - r.drop,
        levels,
        [
            nape[0],
            nape[0],
            chest[0],
            waist[0],
            pelvis[0],
            0.55 * pelvis[0] + 0.45 * mid,
            0.26 * mid - r.swing * 1.4,
        ],
    )[:, None]
    rel = X - dx
    shoulder = np.exp(-(((Y - 75) / 21) ** 2))
    hip = np.exp(-(((Y - 134) / 32) ** 2))
    hem = np.clip((Y - 140) / 78, 0, 1) ** 1.6
    y = Y - r.drop + shoulder * (r.breath - r.shoulder * rel / 23) - hip * r.roll * rel / 25
    # 膝盖顶起的位置来自当前腿，过脚与跨步时前裥压在不同位置。
    tuck = 0
    for foot, k in zip([r.far, r.near], ks):
        tuck = np.maximum(
            tuck, (foot.lift * 0.63 + max(0, -foot.pitch) * 0.24) * np.clip(1 - abs(X - k) / 35, 0, 1)
        )
    y = y + hem * (
        tuck + min(10, abs(swing) * 0.19) + max(0, r.drop) * 0.68 + np.maximum(0, rel * front * 0.0038)
    )
    width = (
        1
        + hem * (min(0.21, abs(swing) * 0.004) - 0.04)
        + shoulder * (r.breath * 0.025 - abs(r.yaw) * 0.006)
    )
    x = rel / width
    x -= np.clip(1 - abs(x) / 29, 0, 1) * (r.twist * shoulder + hem * (swing * 0.18 + r.swing))
    # 转左时斜襟绕到远侧，裙裥比锁骨晚过中线；绣花不能镜翻。
    if r.yaw < 0:
        wind = min(4, -r.yaw)
        x += wind * (1.7 * shoulder + 0.9 * hip + 0.65 * hem) * np.clip((38 - abs(rel)) / 17, 0, 1)
    j = np.rint(y).astype(int)
    i = np.rint(x + 54).astype(int)
    a = cloth[j.clip(0, 221), i.clip(0, 107)].copy()
    a[(j > 221) | (i < 0) | (i >= 108)] = 0
    b.paste(Image.fromarray(a), -81, 31)


def actor(r, view, chest, mood, blink, gaze, lock, swing, offer=False):
    b = Paper()
    body, bones = r.joints()
    # 松垂时肘沿身体后侧走，手在腰侧叠向镜头时缩短上臂的投影。
    s, e, w, *rest = bones[1]
    tuck = min(0.54, max(0, (s[0] - w[0] - 11) / 35, 0.5 * (136 - w[1]) / 17))
    bones[1] = (s, point(e, point(s, w, 0.5), tuck), w, *rest)
    legs(b, r, bones)
    sleeve(
        b, bones[0], False, None if r.grip else "offer" if offer else "far" if chest == "side" else "half"
    )
    robe(b, r, dress("B", chest), body, bones)
    sleeve(b, bones[1], True, "relax")
    mirror = view.startswith("left-")
    name = view.removeprefix("left-")
    # 视线在眉下而非眼正中。转到孩子那一侧时，近瞳向外下压，远眼只留内缝。
    a = face("B", view, mood, blink, gaze, -swing if mirror else swing, 0, -lock if mirror else lock).copy()
    if gaze == 2 and not blink and name in ("three", "down", "between"):
        left, right, _, m, _ = MARKS[name]
        y = 40 if name == "down" else 37
        stamp(a, left, y, "..hxxxaah/abkkkkkkax/.akWWWIIIax/..dWWWkFWk/..hhWWkiid/...hhdxxd")
        if name != "between":
            stamp(a, left + 1, y - 5, "hhhhlhlllh/hhhxaaaxll/hxaahhldxl/xhhhhhhhlh")
        if name != "between":
            stamp(a, right, y + int(name == "down"), "..lxaxx/..akkkkb/.aWWIIka/.LWWkFi/..hkiid/...hdh")
        if mood == "curious":
            stamp(a, m, 50 + 2 * (name == "down"), "..nooo/.xcccax/..dooF")
    if r.nod:
        a = a.rotate(-r.nod, center=(48, 56))
    if mirror:
        a = a.transpose(0)
    b.paste(a, body[-1][0] - 48, body[-2][1] - 67)
    alpha = b.im.getchannel("A")
    ImageDraw.floodfill(alpha, (120, 100), 127)
    tiny = alpha.point([0] * 255 + [255])
    n = tiny.histogram()[255]
    assert n < 55, (n, r)
    if n:
        b.im.paste((0, 0, 0, 0), mask=tiny)
    return b.im
