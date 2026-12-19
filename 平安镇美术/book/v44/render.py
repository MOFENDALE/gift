"""Composite key drawings on a single fixed lens. python render.py film OUT start end width."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import math
import subprocess
import sys
from functools import lru_cache

import cv2 as cv
import numpy as np
import plates as a
from face import face
from paw import paw as flip
from PIL import Image
from score import beat, pose, smooth

paw = lru_cache(3)(flip)


def ease(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def turn(x, y, deg):
    z = deg * (math.pi / 180)
    return np.cos(z) * x + np.sin(z) * y, np.cos(z) * y - np.sin(z) * x


def lobe(x, y, cx, cy, rx, ry):
    return ease(1.3 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)


class Stage:
    def __init__(self, p, width):
        self.p = p
        self.rest = 0 if p.draft else smooth((167 - p.f) / 36)
        # The low edge of the cape and hair tips settle after their attachment.
        self.lag = pose(p.f - 3) if not p.draft and p.f >= 3 else p
        self.w, self.h = width, width * 9 // 16
        self.k = width / 1920
        self.s = p.s * self.k
        self.ox, self.oy = p.x * self.k - 640 * self.s, p.y * self.k - 1200 * self.s
        self.rgb = np.full((self.h, self.w, 3), [255, 249, 239], np.uint8)

    def paint(self, rgb, m, box, warp):
        l, t, r, b = box
        x0 = max(0, int(self.ox + l * self.s))
        y0 = max(0, int(self.oy + t * self.s))
        x1 = min(self.w, math.ceil(self.ox + r * self.s))
        y1 = min(self.h, math.ceil(self.oy + b * self.s))
        w, h = x1 - x0, y1 - y0
        # Uniformly spaced inverse texture coordinates, one resampling of the source ink.
        n, mh = max(8, w // 4), max(8, h // 4)
        y, x = np.mgrid[-1 : mh + 1, -1 : n + 1].astype(np.float32)
        u, v = warp(
            (x0 - 0.5 + (x + 0.5) * w / n - self.ox) / self.s,
            (y0 - 0.5 + (y + 0.5) * h / mh - self.oy) / self.s,
        )
        # exact pixel-centred mapping even when the destination box moves one pixel
        uv = cv.resize(
            cv.merge((u[1:-1, 1:-1], v[1:-1, 1:-1])),
            (w, h),
            interpolation=cv.INTER_LINEAR,
        ).astype(np.float32)
        src = cv.remap(rgb, uv, None, cv.INTER_CUBIC)
        weight = cv.remap(m, uv, None, cv.INTER_LINEAR).astype(np.float32) * (1 / 255.0)
        block = self.rgb[y0:y1, x0:x1]
        cv.blendLinear(src, block, weight, 1 - weight, dst=block)

    def shade(self, x, y, rx, ry, density):
        l = max(0, int(self.ox + (x - rx) * self.s))
        t = max(0, int(self.oy + (y - ry) * self.s))
        b = min(self.h, int(self.oy + (y + ry) * self.s))
        r = min(self.w, int(self.ox + (x + rx) * self.s))
        if l >= r or t >= b:
            return
        iy, ix = np.ogrid[t:b, l:r]
        value = (
            np.maximum(
                0,
                1
                - ((ix - self.ox - x * self.s) / (rx * self.s)) ** 2
                - ((iy - self.oy - y * self.s) / (ry * self.s)) ** 2,
            )
            ** 2
        )
        block = self.rgb[t:b, l:r]
        block[:] = np.rint(
            block * (1 - value[:, :, None] * density * [0.52, 0.8, 0.91])
        )

    def head(self):
        p = self.p
        X, Y = 775 + p.nx, 550 + p.ny - 4 * p.breath

        def uv(x, y):
            u, v = turn(x - X, y - Y, p.roll)
            u += 775
            v += 550
            # Mouth hinges inside the plate; the loose beard follows, not the tooth line.
            v += ease((v - 685) / 227) * (1 - p.smile) ** 1.1 * 126
            near = lobe(u, v, 401, 207, 195, 186) * p.ear
            far = lobe(u, v, 1043, 150, 163, 153) * p.farEar
            u += 38 * near - 31 * far
            v += 13 * near + 10 * far
            w = lobe(u, v, 491, 652, 132, 84) + lobe(u, v, 1143, 630, 135, 99)
            v += w * (
                2 * p.breath + 3 * math.sin(p.f * 0.26) * beat(p.f, 45, 76, 125, 165)
            )
            # The distal tufts travel on for 3 frames; do not drag the nasal ornament.
            tip = ease((v - 820) / 140)
            u += tip * min(9, max(-9, (p.nx - self.lag.nx) * 0.53))
            v += tip * min(10, max(-10, (p.ny - self.lag.ny) * 0.56))
            return u, v

        img = np.asarray(face(p.smile, p.blink, p.gx, p.gy))
        self.paint(img, a.HEAD, (X - 572, Y - 564, X + 547, Y + 532), uv)

    def tail(self):
        p = self.p

        def uv(x, y):
            x -= p.hx + 274
            y -= p.hy + 793
            amt = ease((-y + 30 - x * 0.32) / 227)
            delta = (
                (self.lag.tail - p.tail) * 0.82
                if not p.draft
                else 6 * math.sin((p.f - 4) * 0.22) * beat(p.f, 158, 177, 198, 232)
            )
            u, v = turn(x, y, p.tail + amt * delta)
            return u + 239, v + 761

        self.paint(*a.flare, (-174, 364, 525, 1100), uv)

    def coat(self):
        p = self.p

        def uv(x, y):
            t = ease((x - 233) / 426)
            move = p.hy * (1 - t) + p.cy * t
            corner = ease((y - move - 794) / 204)
            u = x - p.hx * (1 - t) - p.cx * t
            v = y - move + 4 * p.breath + corner * (0.036 * move - 2 * p.breath)
            v += (
                corner
                * ((p.hy - self.lag.hy) * (1 - t) + (p.cy - self.lag.cy) * t)
                * 0.46
            )
            a, b = turn(x - 775 - p.nx, y - 550 - p.ny + 4 * p.breath, p.roll)
            q = ease((u - 170) / 235) * ease((963 - v) / 285)
            if self.rest:
                # The ribs support the embroidery even as the chin sinks onto the paw.
                q *= smooth((p.f - 53) / 31)
                flank = ease((u - 102) / 320)
                arch = self.rest * (46 + 4 * p.breath) * ease((1000 - v) / 330)
                v += arch
                b += arch * ease((480 - u) / 218)
                drape = self.rest * flank * ease((v - 735) / 247)
                u -= 70 * drape
                v -= 6 * drape * flank
            return u + (a + 775 - u) * q, v + (b + 550 - v) * q

        self.paint(a.C, a.CAPE, (12, 337, 868, 1242), uv)

    def trunk(self):
        p = self.p

        def uv(x, y):
            t = ease((x - 240) / 526)
            u = x - 579 - p.hx * (1 - t) - p.cx * t
            v = y - 1034 - p.hy * 0.97 * (1 - t) - p.cy * 0.96 * t
            if self.rest:
                v += self.rest * 36 * ease(abs(u) / 274)
            # Continue the bib up behind the lifting chin, leaving the rump silhouette alone.
            return 416 + u / 8.7, 558 + np.maximum(
                v, -v - 248 - 80 * t
            ) / 1.95 + 0.00035 * u * u + np.maximum(abs(u) - 211, 0) ** 2 * 0.0021

        rgb, matte = a.belly_art
        if self.rest:
            # Roll the underside into contact shadow underneath the embroidered hem.
            rgb = rgb.copy()
            y, x = np.ogrid[490:570, 340:466]
            light = lobe(x, y, 423, 541, 16, 19) - ease((y - 549) / 10)
            ink = rgb[490:570, 340:466]
            ink[:] = np.clip(ink + light[..., None] * self.rest * [30, 10, 5], 0, 255)
        self.paint(rgb, matte, (93, 440, 1120, 1250), uv)

    def leg(self, key):
        p = self.p
        x0, y0, lift, pitch = p.feet[key]
        y0 -= lift
        if key == "far":
            arm = np.asarray(paw(p.offer))
            X, Y = 256, 450
            rgb, m = arm[:, :, :3].copy(), arm[:, :, 3].copy()
        else:
            X, Y = {"near": (762, 1177), "hind": (240, 1199), "back": (497, 1160)}[key]
            rgb, m = getattr(a, key)
        front = key in ["near", "far"]
        shift = p.cx if front else p.hx
        xbase = {"hind": 240, "back": 497, "far": 1005, "near": 762}[key] + shift

        def uv(x, y):
            h = ease((y0 - y - 73) / (238 if front else 165))
            bend = h * (1 - h) * 4
            fold = (-25 if front else 17) * lift / 65
            if not p.draft and 210 <= p.f < 383:
                # Elbow stays behind the toe; knee in front of the hock.
                fold += (pitch / 16) * (-14 if front else 7)
            dx = (xbase - x0) * h + bend * fold
            u, v = turn(x - x0 - dx, y - y0, pitch * (1 - h))
            if not front:
                v -= ease((y0 - y - 98) / 145) * (p.hy * 0.35 + lift * 0.38)
            else:
                v -= ease((y0 - y - 118) / 200) * (p.cy * 0.44)
            if key == "near":
                # Flex a tucked elbow before raising the withers. Wrist stays over the toes.
                u += (
                    54
                    * ease((y0 - y - 65) / 140)
                    * ease((405 - y0 + y) / 142)
                    * ease(p.cy / 130)
                )
            return X + u, Y + v

        self.paint(
            rgb, m, (min(x0, xbase) - 270, y0 - 582, max(x0, xbase) + 263, y0 + 94), uv
        )

    def compose(self):
        p = self.p
        self.shade(584, 1154, 884, 139, 0.22 + 0.001 * p.hy)
        for x, y, lift, _ in p.feet.values():
            self.shade(
                x,
                y - 6,
                175 + lift * 0.25,
                30 + lift * 0.18,
                0.53 * math.exp(-lift / 42),
            )
        self.leg("back")
        self.trunk()
        self.leg("far")
        self.leg("hind")
        self.tail()
        self.leg("near")
        self.coat()
        self.head()
        return self.rgb


def frame(f, width=1920, draft=False):
    if draft:
        return Stage(pose(f, True), width).compose()
    # Filter after compositing so dark ink and pale fringes share coverage.
    full = Stage(pose(f), width * 4 // 3 // 16 * 16).compose()
    return cv.resize(full, (width, width * 9 // 16), interpolation=cv.INTER_AREA)


def sheet(path, frames, width=512, cols=3, draft=False):
    out = Image.new(
        "RGB", (width * cols, width * 9 // 16 * math.ceil(len(frames) / cols))
    )
    for i, f in enumerate(frames):
        im = Image.fromarray(frame(f, width, draft))
        out.paste(im, (i % cols * width, i // cols * im.height))
    out.save(path, quality=96)


def encode(target, start, end, width, draft=False):
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        f"{width}x{width * 9 // 16}",
        "-pix_fmt",
        "rgb24",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-g",
        "15",
        "-sc_threshold",
        "0",
        "-bf",
        "0",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(target),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for f in range(start, end):
            if f % 45 == 0:
                print(f, flush=True)
            im = frame(f, width, draft)
            pipe.stdin.write(im.tobytes())
        pipe.stdin.close()
        assert pipe.wait() == 0


if __name__ == "__main__":
    if sys.argv[1] == "film":
        encode(sys.argv[2], *map(int, sys.argv[3:6]), "--draft" in sys.argv)
    elif sys.argv[1] == "sheet":
        sheet(sys.argv[2], list(map(int, sys.argv[3:])))
    else:
        Image.fromarray(frame(int(sys.argv[1]))).save(sys.argv[2])
