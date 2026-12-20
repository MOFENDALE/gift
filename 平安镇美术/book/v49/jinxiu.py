"""金绣的转面。独立取景，以颅心为轴，正角向画右。"""

from functools import lru_cache
from math import cos, radians, sin

import cv2 as cv
import face
import ink49 as ink
import numpy as np
from scipy.interpolate import PchipInterpolator

cv.setNumThreads(1)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


@lru_cache(None)
def spline(values):
    return PchipInterpolator([0, 22, 45, 68, 90, 112, 135, 158, 180], values)


class View:
    def __init__(self, rgb, p):
        self.rgb = rgb
        self.p = p
        self.r = radians(p.roll)
        self.c, self.s = cos(self.r), sin(self.r)
        self.zoom = p.s * 0.839
        self.yaw = (p.yaw + 180) % 360 - 180
        self.a = abs(self.yaw)
        self.dir = 1 if self.yaw >= 0 else -1

    def arc(self, *a):
        return float(spline(a)(self.a))

    def put(self, piece, x, y, sx=1, sy=1, twist=0, skew=0, bend=None, inside=False):
        tex, ma, (cx, cy) = piece
        if abs(sx) < 0.02 or sy < 0.02:
            return
        h, w = ma.shape
        ang = self.r + radians(twist)
        c, s = cos(ang), sin(ang)
        ox = self.p.x + (self.c * x - self.s * y) * self.zoom
        oy = self.p.y + (self.s * x + self.c * y) * self.zoom
        # Sample each pencil stroke once at output resolution.
        xs, ys = np.meshgrid([-cx, w - cx], [-cy, h - cy])
        vx = xs * sx
        vy = ys * sy + vx * skew
        dx = ox + self.zoom * (c * vx - s * vy)
        dy = oy + self.zoom * (s * vx + c * vy)
        extra = 3 if bend is None else (135 if piece is ink.horn else 48)
        l = max(0, int(dx.min()) - extra)
        r = min(self.rgb.shape[1], int(dx.max()) + extra)
        t = max(0, int(dy.min()) - extra)
        b = min(self.rgb.shape[0], int(dy.max()) + extra)
        if l >= r or t >= b:
            return
        xx = (np.arange(l, r, dtype="f")[None, :] - ox) / self.zoom
        yy = (np.arange(t, b, dtype="f")[:, None] - oy) / self.zoom
        v = c * xx + s * yy
        u = (-s * xx + c * yy - v * skew) / sy
        v = v / sx
        if bend is not None:
            v, u = bend(v, u)
        v += cx
        u += cy
        a = cv.remap(ma, v, u, cv.INTER_LINEAR).astype("f") / 255
        if inside:
            h = self.c * xx + self.s * yy + x
            k = -self.s * xx + self.c * yy + y
            a *= np.clip((0.938 - (h / 338) ** 2 - (k / 266) ** 2) * 78, 0, 1)
        pic = cv.remap(tex, v, u, cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)
        bg = self.rgb[t:b, l:r]
        cv.blendLinear(pic, bg, a, 1 - a, dst=bg)

    def eye(self, k):
        d, a = self.dir, self.arc
        near = k == -d
        p = self.p
        # Near and far eyes share their lower rim. Their arcs cross the
        # silhouette at different times, behind the temple and the nose.
        if near:
            x = a(-177, -129, -52, 37, 117, 212, 277, 225, 208)
            w = a(0.966, 1.035, 1.04, 1, 0.88, 0.51, 0.18, 0.16, 0.15)
            y = a(0, 4, 7, 6, 0, -5, 12, 46, 48)
        else:
            x = a(177, 247, 290, 320, 220, 120, 0, 0, 0)
            w = a(0.966, 0.83, 0.484, 0.123, 0.08, 0, 0, 0, 0)
            y = a(0, -7, -14, -18, -19, -25, -25, -25, 0)
        if w < 0.03 or (not near and self.a >= 77):
            return
        image, matte, pivot = ink.brow
        if not near:
            # Hide the nasal corner first. Only the outside contour of
            # the far lid clears the cranium as the muzzle turns past it.
            ym, xm = np.indices(matte.shape, dtype="f")
            path = 216 - 430 * ease((self.a - 44) / 26)
            rim = path - (xm - pivot[0]) - 0.002 * (ym - pivot[1] + 29) ** 2
            matte = cv.min(matte, np.uint8(255 * np.clip(rim / 6, 0, 1)))
        image = image.copy()
        e = face._eyes[0]
        eye = e.draw(
            p.blink, -k * (p.gx * 18 + sin(radians(self.yaw)) * 11) - 4, p.gy * 14
        )
        x0, y0 = pivot[0] - 137, pivot[1] - 110
        image[y0 : y0 + eye.shape[0], x0 : x0 + eye.shape[1]] = eye
        bend = ease((self.a - 34) / 28) if not near else 0

        def orbit(u, v):
            if bend:
                u -= bend * 0.00215 * (v + y) ** 2 / w
            u += k * d * 0.00016 * v * v * min(1, self.a / 52)
            return u, v

        self.put(
            (image, matte, pivot),
            x * d,
            y,
            -k * w,
            1.0 if near else 1 - 0.10 * ease(self.a / 65),
            k * (3 + 5 * p.blink - 2 * ease((self.a - 12) / 70)),
            bend=orbit,
        )

    def drum(self, k, upper=False):
        d, a = self.dir, self.arc
        if k == -d:
            x = a(-338, -320, -269, -202, -100, 33, 164, 277, 338)
            width = a(0.69, 1.13, 1.46, 1.76, 1.86, 1.70, 1.43, 1.02, 0.69)
            y = a(74, 82, 88, 91, 91, 90, 87, 79, 74)
        else:
            x = a(338, 289, 180, 54, -100, -224, -279, -320, -338)
            width = a(0.69, 1.05, 1.43, 1.69, 1.75, 1.62, 1.38, 1.04, 0.69)
            y = 74
        piece = ink.money if k == -1 else ink.money2
        if upper:
            # The lower rim turns around the temple with the upper rim.
            tex, ma, pivot = piece
            edge = max(0, 1 - min(self.a, 180 - self.a) / 23)
            if edge:
                v, u = np.indices(ma.shape, dtype="f")
                out = k if self.a < 90 else -k
                lateral = (u - pivot[0]) * out + 0.004 * (v - pivot[1]) ** 2
                cut = 123 * ease(edge) - 60
                piece = (
                    tex,
                    cv.min(ma, np.uint8(np.clip((lateral - cut) * 100, 0, 255))),
                    pivot,
                )
        self.put(piece, x * d, y, width, 1.57)

    def outer(self, piece):
        tex, ma, pivot = piece
        exposure = min(ease(self.a / 26), ease((180 - self.a) / 23))
        if exposure > 0.999:
            return piece
        y, x = np.indices(ma.shape, dtype="f")
        rim = (len(ma) + 35) * exposure - y - 0.005 * (x - pivot[0]) ** 2
        return tex, np.uint8(ma * np.clip(rim / 4, 0, 1)), pivot

    def pinna(self, k, upper=False):
        p, d, a = self.p, self.dir, self.arc
        near = k == -d
        if near:
            x = a(-256, -243, -205, -161, -102, -19, 90, 201, 255)
            y = a(-181, -175, -161, -147, -131, -128, -131, -144, -149)
            size = a(1.41, 1.52, 1.59, 1.59, 1.56, 1.38, 1.38, 1.49, 1.41)
        else:
            x = a(256, 229, 171, 72, -15, -144, -198, -230, -255)
            y = a(-181, -183, -174, -166, -154, -147, -144, -143, -149)
            size = a(1.41, 1.44, 1.48, 1.40, 1.37, 1.35, 1.44, 1.41, 1.41)
        angle = -k * (getattr(p, "ear", 0) + 3)
        # The back of the ear rolls round the concha.
        t = ease((self.a - (89 if near else 40)) / 39)
        if t > 0 and (near or t > 0.15):
            self.put(
                self.outer(ink.ear2) if upper else ink.ear2,
                d * x - 6 * k,
                y,
                k * size * 0.99 * (0.27 + 0.73 * t),
                1.58 * min(1, 1.65 * t),
                angle,
            )
        if t < 0.96:
            self.put(
                self.outer(ink.ear) if upper else ink.ear,
                d * x - 9 * k * t,
                y,
                -k * size * (1 - t),
                1.57 * (1 - t * t),
                angle,
            )

    def jaw(self):
        d, a = self.dir, self.arc
        amt = self.p.smile
        x = a(0, 94, 168, 218, 244, 225, 185, 177, 0)
        y = a(302, 302, 302, 292, 273, 193, 54, 55, 55)
        w = a(1, 0.97, 0.889, 0.765, 0.645, 0.509, 0.4, 0.32, 0.2)

        # Jaw recedes toward the hinge when it closes; the tongue and
        # tooth row pass under the upper fringe with no independent scale.
        def hinge(u, v):
            return u + (v * 0.16 + u * u * 0.00058) * sin(
                radians(self.yaw)
            ), v + np.maximum(0, v) * 0.35 * (1 - amt)

        tex, ma, center = ink.beard
        tex = tex.copy()
        # Move the rows under the felt, allowing room for the chin to hang.
        tongue = face._mouth(0.30 + 0.70 * amt**1.24)
        _y0, x0 = np.indices((368, 410), dtype="f")
        boundary = np.minimum(x0, 409 - x0)
        mix = np.clip(boundary / 18, 0, 1)
        cv.blendLinear(
            tongue[2:], tex[:368, 25:435], mix, 1 - mix, dst=tex[:368, 25:435]
        )
        self.put(
            (tex, ma, center),
            x * d,
            y - 49 * (1 - amt),
            w,
            0.925 - 0.225 * ease((self.a - 64) / 60),
            skew=-0.045 * sin(radians(self.yaw)),
            bend=hinge,
        )

    def muzzle(self):
        d, a = self.dir, self.arc
        x = a(0, 120, 233, 310, 344, 308, 230, 154, 0)
        k = a(1, 0.993, 0.926, 0.855, 0.78, 0.7, 0.599, 0.4, 0.3)
        for side in [d, -d]:
            near = side == -d
            width = (
                a(1, 1, 0.99, 0.91, 0.86, 0.774, 0.66, 0.58, 0.5)
                if near
                else a(1, 0.81, 0.64, 0.34, 0.2, 0.18, 0.18, 0.18, 0.18)
            )
            if not near:
                width *= 1 - ease((self.a - 46) / 19)
            tx = (
                x - 118 * width + 36 * ease((self.a - 74) / 40)
                if near
                else x + 122 - 183 * ease((self.a - 5) / 60)
            )
            self.put(ink.curl, d * tx, 87, width if side < 0 else -width, 0.98)
            sx = (
                x - 90 * width + 48 * ease((self.a - 75) / 43)
                if near
                else x + 91 - 136 * ease((self.a - 4) / 63)
            )
            self.put(
                ink.dot,
                d * sx,
                13
                - 1 * side * d * sin(radians(self.a))
                + (60 * ease((self.a - 28) / 37) if not near else 0),
                width * -side,
                0.985 - 0.45 * ease((self.a - 90) / 24),
            )
        self.put(ink.nostril, x * d, 68, k, 1.0, skew=-0.035 * sin(radians(self.yaw)))
        span = 1.8
        u0 = a(0, 120, 227, 305, 334, 331, 267, 181, 0)
        # Fur below the nose has different vanishing lines on the two cheeks.
        left = (
            a(364, 411, 430, 430, 435, 421, 383, 310, 270)
            if d > 0
            else a(364, 280, 171, 108, 66, 54, 49, 47, 44)
        )
        right = (
            a(364, 280, 171, 108, 66, 54, 49, 47, 44)
            if d > 0
            else a(364, 411, 430, 430, 435, 421, 383, 310, 270)
        )
        foreshorten = ease((self.a - 35) / 56)
        # Collapse the far curl into the shaded underside of the whisker.
        lift = ease((self.a - 85) / 60)

        def fur(u, v):
            world = u * span
            rate = np.clip((world + 30) / 60, 0, 1)
            u = world * ((1 - rate) * 215 / max(left, 3) + rate * 220 / max(right, 3))
            near = np.clip((-d * u + 5) / 75, 0, 1)
            outer = np.clip((u * d - 4) / 157, 0, 1)
            return u, (v + 3 * outer * foreshorten) / (
                1 - 0.55 * outer * foreshorten
            ) + 0.00013 * u * u * near

        self.put(
            ink.whisk,
            d * (u0 - 71 * lift),
            119 - 70 * lift,
            span,
            1.71 - 0.59 * lift,
            skew=-0.054 * sin(radians(self.yaw)),
            bend=fur,
        )

    def crown(self, behind, piece=ink.horn):
        a, d = self.arc, self.dir
        t = sin(radians(self.yaw))
        if not behind:
            x = a(0, 86, 175, 230, 270, 289, 272, 251, 0)
            self.put(
                ink.mirror,
                d * x,
                -121,
                a(1, 0.988, 0.856, 0.68, 0.47, 0.39, 0.30, 0.2, 0.16),
                1.01,
                skew=0.096 * t,
            )
        if not behind:
            return
        x = a(0, 39, 72, 104, 114, 108, 84, 43, 0)
        y = a(-236, -236, -238, -244, -256, -269, -270, -270, -270)

        def tip(u, v):
            return u - np.minimum(0, v) * (0.46 - 0.49 * t), v

        self.put(piece, x * d, y, 1.0, 0.97, bend=tip)

    def draw(self):
        d = self.dir
        a = self.arc
        if self.a > 94:
            for k in (-1, 1):
                raised = ease((self.a - (94 if k == d else 132)) / 46)
                self.put(ink.ruff, k * (157 + raised * 109), 112, k * 1.59, 1.5)
        for k in (-1, 1):
            self.pinna(k)
            self.drum(k)
        self.crown(True)
        # The far brow recedes behind the bridge, leaving the outer lid.
        self.put(ink.shell, 0, 0)
        if self.a < 112:
            tex, ma, pivot = ink.horn
            cap = np.uint8(
                ma
                * np.clip(
                    (
                        pivot[1]
                        - np.arange(len(ma))[:, None]
                        + 52
                        - 99 * ease((self.a - 36) / 76)
                    )
                    / 3,
                    0,
                    1,
                )
            )
            self.crown(True, (tex, cap, pivot))
        if self.a > 0:
            self.pinna(-d, True)
            self.drum(-d, True)
        if self.a < 155:
            self.jaw()
            x = a(0, 73, 118, 162, 172, 201, 201, 125, 0)
            self.put(
                ink.crown,
                d * x,
                -160,
                a(1.55, 1.43, 1.06, 0.76, 0.45, 0.34, 0.25, 0.21, 0.18),
                1.48,
                inside=True,
            )
            self.eye(d)
            self.crown(False)

            self.put(
                ink.smudge,
                d * a(0, 110, 208, 273, 306, 313, 255, 200, 0),
                -26,
                1.45 * (1 - ease((self.a - 35) / 48)),
                1.35,
                inside=True,
            )
            self.put(
                ink.cheek,
                d * a(-230, -177, -91, 16, 107, 190, 263, 240, 240),
                138,
                d * 2,
                1.8,
                inside=True,
            )
            self.put(
                ink.cheek,
                d * a(230, 257, 301, 279, 222, 180, 130, 120, 120),
                115,
                -d * 1.7 * (1 - ease(self.a / 55)),
                1.55,
                inside=True,
            )
            self.put(
                ink.bridge,
                d * a(0, 101, 205, 270, 314, 289, 217, 145, 0),
                80,
                0.95 - 0.44 * ease((self.a - 57) / 55),
                0.8,
            )
            self.eye(-d)
            self.muzzle()
        if 75 < self.a < 158:
            tex, ma, pivot = ink.shell
            y, x = np.indices(ma.shape, dtype="f")
            u = (x - pivot[0]) * d
            v = y - pivot[1]
            seam = -380 + 756 * ease((self.a - 75) / 60) - 0.0025 * v * v
            occ = np.uint8(ma * np.clip((seam - u) / 3, 0, 1))
            self.put((tex, occ, pivot), 0, 0)
            self.pinna(-d, True)
            self.drum(-d, True)


def head(rgb, p):
    View(rgb, p).draw()
    return rgb
