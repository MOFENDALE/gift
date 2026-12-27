"""One material coordinate for each line of the front and three-quarter drawings."""

from functools import lru_cache

import cv2 as cv
import numpy as np
from head55 import clamp, eyes
from ink61 import MARKS
from scipy.interpolate import RBFInterpolator
from turn61 import mix, smooth

# Projection samples are lookup grids in drawing space, independent of frame rate.
# Interpolating the displacement (rather than two complete poses) keeps both
# endpoints exact. The same field drives both sides of each stroke.
STEPS = 16
GRID = 4


@lru_cache(STEPS + 1)
def relief(step):
    front = MARKS[:, :2] + (58, 0)
    change = MARKS[:, 2:] - front
    path = front + (step / STEPS) * change
    # Give each iris highlight, lip seam and enamel boss a hard target.
    x, y = MARKS.T[:2]
    iris = (
        np.isin(x, [300, 325, 524, 546, 293, 330, 516, 517, 532])
        & (y > 270)
        & (y < 325)
    )
    stiffness = np.where(
        iris, 0.1, np.where((y > 420) & (y < 504) & (x >= 344) & (x <= 494), 12, 42)
    )
    field = RBFInterpolator(path, change, smoothing=stiffness)
    v, u = np.mgrid[0:740:GRID, 0:844:GRID]
    return np.float32(field(np.c_[u.flatten(), v.flatten()]).reshape(*v.shape, 2))


def uv(u, v, w, jaw, ear):
    """Project once, using a common moving hinge under the two upper whiskers."""
    top = 400 + 2 * w
    j = np.clip((u - (475 + w * 75)) / (117 - w * 3), -1, 1)
    top += (42 - 7 * w) * abs(j) ** (1.50 + 0.05 * w) - 12 * w * j
    lower = 485 - 9 * w * j
    lift = np.clip((v - top) / np.maximum(11, lower - top - 45 * (1 - jaw)), 0, 1)
    y = v + (1 - jaw) * 53 * lift * (1 - 0.24 * j * j)
    y -= np.sin(w * np.pi) * np.clip((v - 250) / 46, 0, 1) * 3
    sway = np.clip((228 - v) / 133, 0, 1) * np.clip((abs(u - 475) - 87) / 77, 0, 1)
    x = u + ear * sway * (475 - u) / 205
    y += ear * sway
    k = w * STEPS
    i = min(int(k), STEPS - 1)
    d = cv.addWeighted(relief(i), 1 - (k - i), relief(i + 1), k - i, 0)
    return x, y, d


def rim(first, last, weight):
    # Subpixel alpha on the outline. The normals need a continuous distance
    # field at the tufts. Only the sample coordinates move, never blur the ink.
    def distance(a):
        matte = np.uint8(a[:, :, 3] > 127)
        return (
            cv.distanceTransform(matte, cv.DIST_L2, 5)
            - cv.distanceTransform(1 - matte, cv.DIST_L2, 5)
            + np.float32(a[:, :, 3]) / 255
            - 0.5
            - (matte.astype("f") * 2 - 1)
        )

    def normals(z):
        return cv.Sobel(z, cv.CV_32F, 1, 0, scale=0.125), cv.Sobel(
            z, cv.CV_32F, 0, 1, scale=0.125
        )

    a, b = distance(first), distance(last)
    goal = a + weight * (b - a)
    du, dv = normals(cv.GaussianBlur(goal, (0, 0), 2.3))
    shift = cv.GaussianBlur(b - a, (0, 0), 1.32) * (1 - smooth(abs(goal), 4, 21))
    shift /= np.maximum(0.56, cv.magnitude(du, dv))
    yy, xx = np.indices(a.shape, dtype="f")

    def sample(image, s):
        return cv.remap(
            image, xx + du * shift * s, yy + dv * shift * s, cv.INTER_LINEAR
        )

    out = mix(sample(first, weight), sample(last, weight - 1), weight)
    # One outside line shared by the two fur contours. Do not double the
    # under-chin tufts or turn the receding ear ornament translucent.
    e = np.abs(goal) < 3.5
    h = goal[e]
    a = np.clip(h + 0.5, 0, 1)[:, None]
    w = weight[e, None]
    k = 4 * w * (1 - w)
    solid = out[e].astype("f")
    edge = np.float32([94, 24, 22, 255]) * a
    edge += smooth(h, 0.9, 3.4)[:, None] * (solid - edge)
    out[e] = np.uint8(solid + k * (edge - solid) + 0.5)
    return out


def project(img, p):
    x, y, w, angle, gx, gy, jaw = map(float, p.face)
    grip = getattr(p, "grip", 0)
    jaw += (0.17 - jaw) * grip
    ratio = img.shape[1] / 1280
    x0, y0 = np.maximum((0, 0), np.int32([(x - 390) * ratio, (y - 360) * ratio]))
    x1, y1 = np.minimum(
        img.shape[1::-1], np.int32([(x + 390) * ratio, (y + 375) * ratio])
    )
    width, height = x1 - x0, y1 - y0
    if min(height, width) <= 0:
        return None
    a, b = np.meshgrid(
        (np.arange(1, width + 3, 3, dtype="f") + float(x0)) / ratio - x,
        (np.arange(1, height + 3, 3, dtype="f") + float(y0)) / ratio - y,
    )
    c, s = np.float32(
        [np.cos(np.radians(angle)) / 0.86, np.sin(np.radians(angle)) / 0.86]
    )
    u, v = 475 + a * c + b * s, 325 + b * c - a * s
    U, V, field = uv(u, v, w, jaw, float(p.ear))

    def full(arr):
        return cv.resize(np.float32(arr), (3 * u.shape[1], 3 * u.shape[0]))[
            :height, :width
        ]

    # pupils follow live gaze. Move the correspondence with them.
    def lens(x, y):
        return cv.remap(
            field,
            np.float32(x / GRID),
            np.float32(y / GRID),
            cv.INTER_CUBIC,
            borderMode=cv.BORDER_REPLICATE,
        )

    # one gaze offset for each globe. Only the smaller eye recedes on the turn.
    d = lens(U, V)
    x = U - w * d[:, :, 0] - 58
    far = smooth(x, 390, 473)
    centre = 310 + 219 * far
    area = (1 - smooth(abs(V + 18 * w * far - 298), 25, 55)) * (
        1 - smooth(abs(x - centre), 28, 47)
    )
    shifted = lens(U - gx * (17 - 2 * w * far), V - gy * (10 - w * far))
    shifted[:, :, 0] -= 2 * gx * far
    shifted[:, :, 1] -= gy * far
    d += area[..., None] * (shifted - d)

    def layer(n, f, off):
        src = eyes.expression(n, gx, gy, float(p.lid))
        xx = U + f * d[:, :, 0] - off
        yy = V + f * d[:, :, 1]
        if n == "front":
            xx += (
                smooth(w, 0.04, 0.53)
                * smooth(xx, 594, 637)
                * (1 - smooth(abs(yy - 313), 32, 58))
                * 47
            )
        m = full(np.stack([xx, yy], axis=2) * 2)
        return cv.remap(src, m, None, cv.INTER_LINEAR)

    token = eyes._mode.set(p.mood)
    try:
        if w <= 0.27:
            ink = layer("front", -w, 58)
        elif w >= 0.67:
            ink = layer("01", 1 - w, 0)
        else:
            front = layer("front", -w, 58)
            side = layer("01", 1 - w, 0)
            depth = smooth(x, 320, 575)
            phase = 0.38 + 0.14 * depth
            phase += (0.56 - phase) * smooth(V, 361, 435)
            sockets = (1 - smooth(abs(x - centre), 40, 65)) * (
                1 - smooth(abs(V - 285), 50, 70)
            )
            band = 0.11 - 0.069 * sockets
            weight = full(smooth(w, phase - band, phase + band))
            ink = rim(front, side, weight)
    finally:
        eyes._mode.reset(token)
    return y0, x0, ink


def draw(img, p, plate=None):
    if plate is None:
        plate = project(img, p)
    if plate is None:
        return
    y0, x0, ink = plate
    dst = img[y0 : y0 + ink.shape[0], x0 : x0 + ink.shape[1]]
    dst[:] = np.minimum(
        255, ink[:, :, :3] + dst * np.float32(255 - ink[:, :, 3:]) / 255
    )
    if getattr(p, "grip", 0):
        clamp(img, p, p.grip)
    return plate
