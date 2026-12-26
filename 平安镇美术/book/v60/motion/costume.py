"""Reproject the artist's separated brushwork using V5.8's head and body poses."""

from functools import lru_cache
from math import atan2, cos, degrees, radians, sin
from types import FunctionType

import cv2 as cv
import numpy as np
from PIL import Image

import atelier60  # noqa: F401  # isort: skip
from art.brush import motif, palette, tint
from art.pen import Pen
from art.portraits import drop, embroider, petal_brow
from art.regalia import blade, flash, pinion, sun
from art.silk import bloom, leaf
from driver import tail


def smooth(t, a, b):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


@lru_cache(None)
def plate(lion, kind):
    if (
        kind in ("crown", "bib", "ear", "tip")
        or lion != "pink"
        and kind in ("brow", "mirror", "moustache")
    ):
        a = motif(lion, kind)
    else:
        image = Image.new("RGBA", (256, 256))
        p = Pen(image).at(128, 128)
        if kind == "sprig":
            # The branch is sewn inside the middle gold register.
            q = p.at(-304, -911, 0.596, 0, 0.676)
            q.path(
                "M344 1289 Q428 1340 517 1279 Q600 1351 706 1280 L710 1358 Q575 1416 528 1348 Q414 1412 332 1370Z",
                (428, 1326, 268, 88, "FE8B99", "D94873", "9E254C"),
            )
            embroider(q)
        elif kind == "leaves":
            leaf(p.at(7, 46, 1.35, -66))
            leaf(p.at(7, 46, 1.35, 8), True)
            p.bead(6, 46, 17)
        elif kind == "brow":
            petal_brow(p.at(0, 0, 0.92))
        elif kind == "bloom":
            bloom(p.at(0, 0, 1.47), False)
        elif kind == "drop":
            drop(
                p.at(0, -104, 1.34),
                {"white": "2F8ADB", "jade": "0C946B"}.get(lion, "DF3764"),
            )
        elif kind == "lock":
            if lion == "black":
                flash(p.at(-1, 5, 1.37, 32))
            elif lion == "gold":
                sun(p.at(0, 0, 1.13))
            else:
                fn = pinion if lion == "white" else blade
                fn(p.at(-10, 80, 1.77, -26))
                fn(p.at(-10, 80, 1.46, 24))
                p.bead(-8, 76, 14, palette(lion)["gem"])
        elif kind == "mirror":
            p.oval(
                0,
                0,
                112,
                109,
                (-35, -47, 152, 168, "FFFFF6", "FFE2D1", "F29490"),
                6,
                "A34B37",
            )
            p.path(
                "M-97 22 Q0 115 98 11 Q81 109 -6 106 Q-75 98 -97 22",
                "F16D78",
                alpha=0.64,
            )
            p.oval(-37, -40, 35, 23, "FFFEED")
            p.oval(34, -44, 11, 13, "FFF9DD")
        elif kind == "cheek":
            p.path("M-108 -14 Q-35 55 108 -14 Q37 60 -19 53 Q-82 44 -108 -14", "CF3A66")
            p.path(
                "M-5 27 Q-36 -22 -78 -13 Q-58 23 -5 27 M1 22 Q-17 -26 9 -53 Q24 -38 1 22 M13 29 Q29 -10 79 0 Q50 32 13 29",
                "FFF4DD",
            )
        else:
            raise ValueError(kind)
        a = np.array(image)
    return np.asarray(Image.fromarray(a).convert("RGBa"))


def stamp(rgb, tex, x, y, w, h, rot, opacity=1.0, curve=0.0, head=None):
    """Fine edges are premultiplied before projection. Motifs stay inside the actor."""
    if opacity < 0.015 or abs(w) < 1 or abs(h) < 1:
        return
    a = radians(rot)
    c, s = cos(a), sin(a)
    rx = (abs(w * c) + abs(h * s)) * 0.5 + abs(curve) + 1
    ry = (abs(w * s) + abs(h * c)) * 0.5 + abs(curve) + 1
    l, t = max(0, int(x - rx)), max(0, int(y - ry))
    r, b = min(rgb.shape[1], int(x + rx) + 1), min(rgb.shape[0], int(y + ry) + 1)
    if l >= r or t >= b:
        return
    scale = tex.shape[0]
    if curve:
        v, u = np.ogrid[t:b, l:r]
        ax = ((u - x) * c + (v - y) * s) / w
        ay = ((v - y) * c - (u - x) * s - curve * np.cos(ax * 9.5)) / h
        part = cv.remap(
            tex,
            np.float32((ax + 0.5) * scale),
            np.float32((ay + 0.5) * scale),
            cv.INTER_LINEAR,
        )
    else:
        mat = cv.getRotationMatrix2D((0, 0), -rot, 1)
        mat[:, :2] *= np.array([w, h]) / scale
        mat[:, 2] = [x - l, y - t] - mat[:, :2] @ [scale / 2, scale / 2]
        part = cv.warpAffine(tex, mat, (r - l, b - t))
    if opacity < 0.999:
        part = cv.convertScaleAbs(part, alpha=opacity)
    if head is not None:
        # The nose crosses the mantle in the low pounce. Tuck the last
        # stitches behind the rolling cheek, not through its white curl.
        xx, yy, scale = head
        v, u = np.ogrid[t:b, l:r]
        k = np.clip((np.hypot(u - xx, v - yy) / scale - 161) / 12, 0, 1)
        part = np.uint8(part * k[:, :, None] + 0.5)
    roi = rgb[t:b, l:r]
    red, green, blue, alpha = cv.split(part)
    roi[:] = cv.add(
        cv.merge((red, green, blue)),
        cv.multiply(roi, cv.cvtColor(255 - alpha, cv.COLOR_GRAY2RGB), scale=1 / 255),
    )


# Neutral skull in the 960-wide camera, measured from its centre. Each column
# follows its own arc, including the forehead pearl moving behind the far eye.
# yaw, temple x/y, coin x/y, mirror x/y, horn x/y, near iris x/y, far iris x/y
LANDMARKS = np.array(
    [
        [0, -113, -94, -135, -3, 0, -63, 6, -151, -70, -15, 72, -17],
        [0.45, -116, -94, -136, -1, 16, -65, 12, -155, -58, -14, 81, -18],
        [0.75, -121, -95, -137, 1, 27, -66, 23, -163, -52, -12, 92, -20],
        [1, -124, -103, -136, 4, 33, -68, 25, -164, -43, -15, 100, -25],
        [1.13, -118, -107, -130, 5, 42, -69, 30, -167, -32, -17, 107, -29],
        [1.43, -101, -107, -117, 4, 65, -68, 42, -168, -1, -18, 121, -29],
        [1.59, -84, -109, -97, 0, 75, -71, 45, -168, 18, -20, 128, -23],
        [1.69, -76, -111, -87, 0, 82, -69, 49, -168, 29, -20, 132, -19],
        [1.78, -69, -111, -85, 0, 89, -67, 50, -163, 35, -20, 132, -17],
        [2, -65, -110, -77, -1, 94, -67, 52, -162, 40, -21, 132, -16],
        [2.44, 11, -90, 16, -6, 136, -64, 96, -161, 106, -19, 142, -18],
        [2.75, 65, -85, 68, -4, 151, -56, 100, -151, 135, -17, 143, -18],
        [3, 99, -80, 112, 0, 153, -54, 88, -150, 144, -17, 143, -18],
        [3.23, 111, -77, 123, 7, 154, -53, 64, -149, 145, -17, 143, -18],
        [3.54, 119, -81, 135, 13, 157, -52, 41, -144, 146, -16, 143, -18],
        [4, 120, -83, 145, 19, 161, -50, 8, -141, 147, -16, 143, -18],
    ]
)


def landmarks(t):
    i = min(np.searchsorted(LANDMARKS[:, 0], t, side="right"), len(LANDMARKS) - 1)
    a, b = LANDMARKS[i - 1 : i + 1]
    return a[1:] + (b[1:] - a[1:]) * ((t - a[0]) / (b[0] - a[0]))


def plume(rgb, original, tx, ty, heading, scale, opacity, lion):
    """Dye the original tuft inside its ink outline, with no second silhouette."""
    if opacity < 0.02:
        return
    radius = int(scale * 90)
    l, r = max(0, int(tx - radius)), min(960, int(tx + radius))
    a, b = max(0, int(ty - radius)), min(540, int(ty + radius))
    if l >= r or a >= b:
        return
    v, u = np.ogrid[a:b, l:r]
    c, s = cos(radians(heading)), sin(radians(heading))
    x = ((u - tx) * c + (v - ty) * s) / scale
    y = ((v - ty) * c - (u - tx) * s) / scale
    target = rgb[a:b, l:r]
    src = original[a:b, l:r]
    glow = np.clip((src[:, :, 0].astype("f") - 116.0) / 112.0, 0, 1)
    feather = np.clip(1.5 - (x / 52) ** 2 - ((y + 15) / 61) ** 2, 0, 1)
    edge = np.clip((50 - y + 0.27 * x + 4 * np.sin(x * 0.32)) / 79.0, 0, 1)
    weight = (opacity * glow * feather * edge)[:, :, None]
    target[:] = target + (np.float32([255, 246, 236]) - target) * weight
    stamp(
        rgb,
        plate(lion, "leaves"),
        tx - s * 32 * scale,
        ty + c * 32 * scale,
        74 * scale,
        74 * scale,
        heading,
        opacity,
    )


def back_stitch(rgb, p, lion):
    """Take the same folded panel surface as the rear painter, inside its gold welts."""
    import back58

    sign = p.sign
    scale = p.scale
    tex = plate(lion, "sprig" if lion == "pink" else "bib")

    def overlay(_, sample, box, uv):
        a, b, c, d = box
        xs = [480 + sign * 0.75 * (p.dx + (x - 640) * scale) for x in (a, c)]
        x = np.arange(max(0, int(min(xs))), min(960, int(max(xs))), dtype="f")
        y = np.arange(
            max(0, int(270 + 0.75 * (p.dy + (b - 360) * scale))),
            min(540, int(270 + 0.75 * (p.dy + (d - 360) * scale))),
            dtype="f",
        )
        if not len(x) or not len(y):
            return
        u, v = uv(
            640 + ((x - 480) * sign / 0.75 - p.dx) / scale,
            360 + ((y[:, None] - 270) / 0.75 - p.dy) / scale,
        )
        # The fabric dips below the centre fold on both sides.
        vertical = v - 123 + 5 * np.cos((u - 210) * 0.033)
        h = 154 if lion == "pink" else 72
        panel = cv.remap(
            sample,
            np.float32(128 + (u - 210) * 0.93),
            np.float32(128 + vertical * (256 / h)),
            cv.INTER_LINEAR,
        )
        r, g, b, alpha = cv.split(panel)
        patch = rgb[int(y[0]) : int(y[-1]) + 1, int(x[0]) : int(x[-1]) + 1]
        patch[:] = cv.add(
            cv.merge((r, g, b)),
            cv.multiply(
                patch, cv.cvtColor(255 - alpha, cv.COLOR_GRAY2RGB), scale=1 / 255
            ),
        )

    fn = back58.rear
    # Local substitution only, as in v58/stage.py. Never edit the original painter.
    FunctionType(fn.__code__, dict(fn.__globals__, splat=overlay, drape=lambda: tex))(
        None, p, p.yaw - 2
    )


def chase_lift(p):
    # V53 face53.face lifts the portrait off the neck during the pounce.
    # V58 also lowers the ear at the apex. That correction is already in p.face.
    from chart import key

    return key(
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


def wash_masks(p):
    """Split the exact V58 groom projection at the head draw, retaining cuff over cheek."""
    from rest58 import groom

    masks = []

    def coverage(bg):
        canvas = np.full((540, 960, 3), bg, np.uint8)

        def cut(img, p):
            masks.append(cv.extractChannel(img, 0))
            img.fill(bg)

        FunctionType(groom.__code__, dict(groom.__globals__, head=cut))(
            canvas, p, False
        )
        return cv.extractChannel(canvas, 0)

    lower = 255 - cv.subtract(coverage(255), coverage(0))
    upper = 255 - cv.subtract(masks[0], masks[1])
    return cv.max(upper, lower), lower


def stationery(p):
    """Mask only the letter, tassel and cord using their own V56 perspective."""
    import letter56

    h, w = 540, 960
    blank = np.zeros((h, w, 3), np.uint8)
    if 154 <= p.t <= 339:
        pad = 165
        cord = np.zeros((h + pad, w, 3), np.uint8)
        letter56.cord(cord, p.t, p.scale, pad)
        mat = cv.getRotationMatrix2D((480, 270), 0, p.scale)
        mat[1, 2] -= p.scale * pad
        blank = cv.warpAffine(cord, mat, (w, h))

    # Skip the ground shadow. Recover the original silk, knot and 福 panel.
    def paper(canvas, tex, *args):
        a = cv.extractChannel(tex, 3)
        letter56.patch(canvas, cv.merge((a, a, a, a)), *args)

    FunctionType(letter56.draw.__code__, dict(letter56.draw.__globals__, patch=paper))(
        blank, p
    )
    return cv.dilate(
        cv.threshold(cv.extractChannel(blank, 0), 15, 255, cv.THRESH_BINARY)[1],
        np.ones((3, 3), np.uint8),
    )


def shade_fur(rgb, dyed, lion):
    """Read the original shaded fur, leaving gilding and bright rim light intact."""
    r, g, b = cv.split(rgb)
    levels = np.arange(256)
    high = cv.subtract(b, cv.LUT(g, np.uint8(0.42 * levels)))
    weight = cv.min(
        cv.LUT(high, np.uint8(np.clip((levels - 12) * 7, 0, 255))),
        cv.LUT(r, np.uint8(np.clip((levels - 135) * 8, 0, 255))),
    )
    weight = cv.min(
        weight, cv.LUT(cv.subtract(g, b), np.uint8(np.clip((66 - levels) * 10, 0, 255)))
    )
    if lion == "black":
        lum = cv.transform(rgb, np.float32([[0.17, 0.56, 0.27]]))
        palette = np.uint8(
            [
                [41, 35, 58],
                [53, 50, 74],
                [86, 83, 114],
                [119, 124, 154],
                [165, 168, 196],
                [227, 220, 218],
            ]
        )
        ramp = np.uint8(
            np.stack(
                [np.interp(levels, [0, 135, 184, 220, 238, 255], c) for c in palette.T],
                axis=1,
            )
        )
        layer = ramp[lum]
        weight = cv.convertScaleAbs(weight, alpha=0.93)
    else:
        layer = cv.add(rgb, (-15, -4, 28, 0) if lion == "white" else (-6, 5, 7, 0))
    mask = cv.cvtColor(weight, cv.COLOR_GRAY2RGB)
    return cv.add(
        cv.multiply(layer, mask, scale=1 / 255),
        cv.multiply(dyed, 255 - mask, scale=1 / 255),
    )


def pad_colour(rgb, raw, p, point, scale):
    """Leave the fleshy pads warm through a paw roll. Do not dye the highlights."""
    for i, (axis, lift) in enumerate(p.feet):
        if hasattr(p, "ankles"):
            reveal = p.ankles[i][3]
        elif lift > 0 and hasattr(p, "phase") and hasattr(p, "turn"):
            from body56 import action

            reveal = action(p, i)[5]
        else:
            continue
        if reveal < 0.065:
            continue
        x, y = point(*axis)
        r = round(89 * scale)
        l, t = max(0, int(x) - r), max(0, int(y) - r)
        patch = rgb[t : int(y) + r, l : int(x) + r]
        if not patch.size:
            continue
        ref = raw[t : int(y) + r, l : int(x) + r]
        red, g, b = cv.split(ref)
        # Flesh is rosy, with a much narrower green–blue interval than gilt or orange fur.
        v, u = np.ogrid[t : t + red.shape[0], l : l + red.shape[1]]
        fall = np.clip(
            (1 - ((u - x) / r) ** 2 - ((v - y + 14 * scale) / r) ** 2) * 3.5, 0, 1
        )
        pink = np.clip((b.astype("f") - (44 if i < 2 else 54)) / 12, 0, 1)
        pink *= np.clip((cv.subtract(red, g).astype("f") - 34) / 26, 0, 1)
        pink *= np.clip((55.0 - cv.subtract(g, b)) / 15, 0, 1)
        weight = (fall * pink * smooth(reveal, 0.065, 0.22))[:, :, None]
        patch[:] = patch + (ref.astype("f") - patch) * weight


def paint(raw, p, lion, key):
    image = raw[:, :, :3]
    cx, cy, angle, roll, gx, gy = map(float, p.face[:6])
    sign = getattr(p, "sign", 1)
    scale = float(getattr(p, "scale", 1.0))
    left = -1 if angle < 0 else 1
    flip = left * sign
    t = abs(angle)
    dx, dy = getattr(p, "dx", 0), getattr(p, "dy", 0)

    def point(x, y):
        return 480 + sign * 0.75 * (dx + (x - 640) * scale), 270 + 0.75 * (
            dy + (y - 360) * scale
        )

    ox, oy = point(cx, cy - (chase_lift(p) if key == "chase" else 0))
    rotation = sign * roll
    c = cos(radians(rotation)) * scale
    s = sin(radians(rotation)) * scale

    def at(x, y):
        return ox + x * flip * c - y * s, oy + x * flip * s + y * c

    A = cv.extractChannel(raw, 3)
    x0, y0, bw, bh = cv.boundingRect(cv.threshold(A, 90, 255, cv.THRESH_BINARY)[1])
    l, r = max(x0 - 6, 0), min(x0 + bw + 6, 960)
    top, bt = max(y0 - 6, 0), min(y0 + bh + 6, 540)
    rgb = np.ascontiguousarray(image)
    roi = image[top:bt, l:r]
    dyed = tint(roi, lion, "body")
    if lion in ("black", "white", "jade"):
        dyed = shade_fur(roi, dyed, lion)
    rgb[top:bt, l:r] = dyed

    def put(kind, x, y, w, h=None, a=0, amount=1):
        if amount > 0.01:
            stamp(
                rgb,
                plate(lion, kind),
                *at(x, y),
                w * scale * flip,
                (w if h is None else h) * scale,
                rotation + a * flip,
                amount,
            )

    hx, hy = p.hip
    px, py = p.chest
    # The waist recedes behind the foreleg and cheek. Compress the scroll
    # across the foreshortened mantle and bend the branch with the folds.
    turn = getattr(p, "yaw", getattr(p, "turn", t))
    side = (
        smooth(px - hx, 73, 181)
        * (1 - smooth(getattr(p, "d", 0), 0.07, 0.68))
        * (1 - smooth(turn, 2.12, 2.96))
    )
    if side:
        mx, my = point(
            hx + 0.19 * (px - hx),
            hy - 10 + 0.24 * (py - hy) + 0.6 * getattr(p, "hem", 0),
        )
        span = min(1.18, max(0.65, (px - hx) / 248))
        room = smooth(np.hypot((mx - ox) / scale, (my - oy) / scale), 143, 191)
        angle_body = sign * degrees(atan2(py - hy, px - hx)) * 0.62
        hood = (ox, oy, scale) if key == "chase" else None
        if lion == "pink":
            # Work inside the cape, leaving its two gold hems visible.
            stamp(
                rgb,
                plate(lion, "sprig"),
                mx,
                my,
                sign * 121 * span * scale,
                105 * scale,
                angle_body,
                room * side,
                scale * 2,
                hood,
            )
        else:
            stamp(
                rgb,
                plate(lion, "bib"),
                mx,
                my,
                sign * 117 * span * scale,
                72 * scale,
                angle_body,
                room * side,
                scale * 4,
                hood,
            )
    if turn > 2:
        back_stitch(rgb, p, lion)
        from back58 import plume as behind

        q = tail.spine(behind(p, turn - 2))
    else:
        q = tail.spine(p)
    if turn < 0.98 and hasattr(p, "dx"):
        a = (1 - smooth(turn, 0, 0.98)) * 1.1
        q[:, 0] = hx + (q[:, 0] - hx) * cos(a) + q[:, 2] * sin(a) * 0.24
    tx, ty = q[61, :2]
    tail_angle = degrees(atan2(*(q[73, :2] - q[51, :2])[::-1])) + 90
    tx, ty = point(tx, ty)
    room = smooth(np.hypot(tx - ox, ty - oy) / scale, 182, 245)
    visible = room * smooth(np.linalg.norm(q[61, :2] - p.hip), 96, 143)
    if key == "chase":
        visible *= 1 - smooth(p.frame, 160, 163) + smooth(p.frame, 177, 181)
    if lion == "pink":
        plume(rgb, image, tx, ty, sign * tail_angle, scale, visible, lion)
    elif visible:
        stamp(
            rgb,
            plate(lion, "lock"),
            tx,
            ty,
            sign * 74 * scale,
            72 * scale,
            sign * tail_angle,
            visible,
        )
    wipe = key == "wash" and p.wipe > 0
    if wipe:
        sleeve, cuff = wash_masks(p)
        cv.copyTo(dyed, sleeve[top:bt, l:r], rgb[top:bt, l:r])
    x, y, ex, ey, mx, my, hx, hy, nx, ny, fx, fy = landmarks(t)
    face = 1 - smooth(t, 2.45, 2.89)
    # Preserve warm tongue, gum and nose on cool coats. Work inside the jaw.
    if t < 2.76:
        jawx = np.interp(t, [0, 1, 1.5, 1.8, 2, 2.5], [0, 47, 78, 87, 96, 121])
        jx, jy = at(jawx, 80 - 11 * (1 - p.face[6]))
        rad = int(scale * 85)
        x1, x2, y1, y2 = (
            max(0, int(jx - rad)),
            min(960, int(jx + rad)),
            max(0, int(jy - rad)),
            min(540, int(jy + rad)),
        )
        yy, xx = np.ogrid[y1:y2, x1:x2]
        du = ((xx - jx) * c + (yy - jy) * s) / (scale**2)
        dv = ((yy - jy) * c - (xx - jx) * s) / (scale**2)
        a = (
            np.clip(
                (1 - (du / (66 - t * 6)) ** 2 - (dv / (25 + 22 * p.face[6])) ** 2)
                * 4.5,
                0,
                1,
            )
            * face
        )
        roi = rgb[y1:y2, x1:x2]
        roi[:] = roi + (image[y1:y2, x1:x2].astype("f") - roi) * a[:, :, None] * (
            0.32 if lion == "pink" else 1.0
        )
        if lion != "pink":
            # Keep the nose in its own socket even in a tilt or a closed grin.
            bx, by = at(np.interp(t, [0, 1, 1.6, 2], [0, 38, 82, 104]), 4)
            rr = round(scale * 32)
            a0, a1 = max(0, int(by) - rr), min(540, int(by) + rr)
            b0, b1 = max(0, int(bx) - rr), min(960, int(bx) + rr)
            v, u = np.ogrid[a0:a1, b0:b1]
            mask = (
                np.clip(
                    (
                        1
                        - ((u - bx) / (23 * scale)) ** 2
                        - ((v - by) / (21 * scale)) ** 2
                    )
                    * 4,
                    0,
                    1,
                )
                * face
            )[:, :, None]
            patch = rgb[a0:a1, b0:b1]
            patch[:] = patch + (image[a0:a1, b0:b1].astype("f") - patch) * mask
    mirror = 1 - smooth(t, 2.21, 2.50)
    far = 1 - smooth(t, 1.17, 1.65)
    if lion != "pink":
        # Work beneath the eyelid. Follow the existing glints instead of stamping a new pupil.
        color = np.array(tuple(bytes.fromhex(palette(lion)["iris"])), dtype="f")
        for ux, uy, w, alpha in [(nx, ny, 32, face), (fx, fy, 23, far)]:
            if not alpha or p.lid > 0.91:
                continue
            bx, by = at(ux + left * gx * 8, uy + gy * 5)
            rad = round(scale * 43)
            i, j = round(bx) - rad, round(by) - rad
            patch = rgb[j : j + 2 * rad, i : i + 2 * rad]
            if patch.shape[:2] != (2 * rad, 2 * rad):
                continue
            v, u = np.ogrid[-rad:rad, -rad:rad]
            d = np.clip(
                (1.14 - (u / (w * scale)) ** 2 - (v / (36 * scale)) ** 2) * 5, 0, 1
            )
            opacity = (alpha * d * (1 - smooth(p.lid, 0.17, 0.91)))[:, :, None]
            source = image[j : j + 2 * rad, i : i + 2 * rad].astype("f")
            level = source[:, :, :1]
            sat = np.clip((level - source[:, :, 1:2] - 4) / 47, 0, 1)
            iris = (color - [38, 18, 29]) * np.clip(((level - 40) / 177), 0, 1) + [
                38,
                18,
                29,
            ]
            iris = source + (iris - source) * sat
            patch[:] = np.clip(patch + (iris - patch) * opacity, 0, 255)
        u = smooth(t, 0, 1)
        # The near eyebrow follows the brow ridge to the narrow side view.
        put(
            "brow",
            x + 43 + 28 * smooth(t, 1, 2),
            y + 26,
            115 if lion == "black" else 109,
            93,
            -4,
            face,
        )
        put("brow", 76 + 32 * u, -67 - 23 * u, -(111 - 37 * u) * far, 90, 4, far)
        if lion == "black":
            root = np.interp(t, [0, 1, 1.5, 2], [0, 37, 82, 111])
            put("moustache", root - 70 + 5 * u, 49, 149 - 9 * u, 103, -6, face)
            put(
                "moustache",
                root + 70 - 15 * u,
                49 - 12 * u,
                -(149 - 52 * u) * far,
                103,
                -3,
                far,
            )
        put(
            "mirror",
            mx,
            my,
            55 * (1 - 0.44 * smooth(t, 1, 2)),
            55,
            -8 * smooth(t, 1, 2),
            mirror,
        )
        put(
            "lock",
            hx * smooth(t, 0, 0.32),
            hy + 6,
            32,
            34,
            13,
            1 - smooth(t, 2.28, 2.75),
        )
    if lion == "pink":
        # Socket and upper lashes stay on the existing blink and gaze. Colour
        # changes follow the iris, including its lower gold reflected light.
        for ux, uy, w, alpha in [(nx, ny, 31, face), (fx, fy, 23, far)]:
            if not alpha or p.lid > 0.9:
                continue
            bx, by = at(ux + left * gx * 8, uy + gy * 5)
            rad = round(scale * 39)
            i, j = round(bx) - rad, round(by) - rad
            patch = rgb[j : j + 2 * rad, i : i + 2 * rad]
            if patch.shape[:2] != (2 * rad, 2 * rad):
                continue
            v, u = np.ogrid[-rad:rad, -rad:rad]
            d = np.clip(
                (1.04 - (u / (w * scale)) ** 2 - (v / (34 * scale)) ** 2) * 6, 0, 1
            )
            f = (d * alpha * (1 - smooth(p.lid, 0.28, 0.9)))[:, :, None]
            source = image[j : j + 2 * rad, i : i + 2 * rad]
            core = np.clip((210.0 - source[:, :, 1:2]) / 117, 0, 1)
            patch[:] = np.clip(
                patch * (1 - 0.60 * f * core)
                + source * (0.60 * f * core)
                + f * core * [-4, -4, 20],
                0,
                255,
            )
        put("brow", x + 36, y + 26, 87, 73, -9, face)
        u = smooth(t, 0, 1)
        put(
            "brow",
            77 + 45 * u,
            -68 - 31 * u,
            -(87 - 31 * u) * far,
            73 - 12 * u,
            9 - u,
            far,
        )
        put("cheek", nx - 6, 35, 47, 39, -7, face)
        put("cheek", fx + 7, 35 - 17 * u, -(47 - 12 * u) * far, 39 - 4 * u, 7, far)
        put(
            "mirror",
            mx,
            my,
            41 * (1 - 0.53 * smooth(t, 1, 2)),
            41,
            -12 * smooth(t, 1, 2),
            mirror,
        )
        stamp(
            rgb,
            plate(lion, "bloom"),
            *at(hx * smooth(t, 0, 0.32), hy + 6),
            31 * scale,
            30 * scale,
            rotation + 12,
            1 - smooth(t, 2.28, 2.75),
        )
        coin = smooth(t, 0.24, 0.85) * (1 - smooth(t, 3, 3.48))
        for off, angle in ((-5, 29), (5, 12)):
            put(
                "drop",
                ex + off - 8,
                ey + 34,
                32,
                45,
                angle - rotation * flip * 0.8,
                coin,
            )
    else:
        coin = smooth(t, 0.24, 0.85) * (1 - smooth(t, 3, 3.48))
    if lion in ("white", "jade"):
        put("drop", ex - 5, ey + 34, 32, 44, 18 - rotation * flip * 0.77, coin)
    put("ear", ex, ey, 32 + 10 * smooth(t, 1, 2), 45, 0, coin)
    # Symmetric in front. The far spray folds behind the ear during the turn.
    lift = getattr(p, "ear", 0)
    near = 1 - smooth(t, 2.18, 2.93)
    factor = 1 if flip > 0 else 0.72
    put(
        "crown",
        x + 9 + 5 * smooth(t, 0.16, 0.74),
        y - 0.18 * lift,
        93 * near * factor,
        94 * factor,
        -7 - 0.38 * lift,
        near,
    )
    other = 1 - smooth(t, 0.27, 0.91)
    factor = 0.72 if flip > 0 else 1
    # Preserve the physical side of the larger spray at zero yaw.
    put(
        "crown",
        104 - 8 * t,
        -94 - 6 * t - 0.18 * lift,
        -93 * other * factor,
        94 * factor * (0.4 + 0.6 * other),
        7 + 0.38 * lift,
        smooth(other, 0, 0.33),
    )
    if wipe:
        cv.copyTo(dyed, cuff[top:bt, l:r], rgb[top:bt, l:r])
    if lion != "pink":
        pad_colour(rgb, image, p, point, scale)
    protect = cv.inRange(A, 0, 80)
    if key in ("probe", "greet") and p.t >= 154:
        protect = cv.max(protect, stationery(p))
    for y in range(0, 540, 60):
        strip = slice(y, y + 60)
        cv.copyTo(np.ascontiguousarray(image[strip]), protect[strip], rgb[strip])
    raw[:, :, :3] = rgb
    return raw
