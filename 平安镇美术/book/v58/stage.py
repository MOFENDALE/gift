"""Purpose-drawn turns, independent left lighting and world-space contact shadows."""

import cv2 as cv
import numpy as np

import drive
import head58
from driver import PAPER, body56, shadow, tail


def paw(p, i):
    q = list(body56.action(p, i))
    push, land = p.contact[i]
    q[2] = min(1, q[2] + 2.1 * land * (1 - land))
    q[3] = max(push, q[3])
    q[7] += 0.085 * land - 0.23 * push
    return q


def return_trim(tex, turn):
    # The inward curl is visible first. Turn the embroidered surface around
    # the wrist in a narrow seam; never blend two poses or two limbs.
    if turn == 0:
        return cv.flip(tex, 1)
    h, w = tex.shape[:2]
    y, x = np.ogrid[:h, :w]
    edge = turn * 1.48 - 0.22 + 0.085 * np.cos(5 * y / h)
    m = np.uint8(np.clip((edge - x / w) * 11 + 0.5, 0, 1) * 255)
    old = cv.flip(tex, 1)
    near = cv.merge([m] * 4)
    return cv.add(
        cv.multiply(tex, near, scale=1 / 255),
        cv.multiply(old, 255 - near, scale=1 / 255),
    )


def limb(img, p, i):
    # V56 axes with independent toe pressure and perspective through the centre.
    front, angle, press, fold, extend, flip, lag, theta = paw(p, i)
    foot, lift = p.feet[i]
    left = getattr(p, "sign", 1) < 0
    edge = float(drive.ease((p.turn - 0.06 - 0.04 * i) / 0.63)) if left else 1.0
    other = (i + 2) % 4

    def value(values):
        return values[i] * edge + values[other] * (1 - edge)

    side = min(p.turn, 1)
    near = i >= 2
    phase = p.phase[i]
    size = value((0.84, 0.89, 0.94, 1.0))
    depth = (1 - side) * (0.04 if front else -0.04)
    size += depth
    size += (1 - side) * value((0.04, 0.06, -0.06, -0.05))
    shade = np.ones(3) if near else np.array((0.83, 0.74, 0.74))
    if not near:
        shade += (1 - side) * np.array((0.16, 0.23, 0.22))
    if left:
        opposite = np.ones(3) if not near else np.array((0.99, 0.97, 0.96))
        shade = shade * edge + opposite * (1 - edge)
    if i != 3:
        # The approaching forepaw casts a soft occlusion on crossed feet.
        offset = p.feet[3][0] - np.asarray(foot)
        overlap = np.exp(-((offset[0] / 117) ** 2 + (offset[1] / 119) ** 2))
        shade -= edge * overlap * np.array((0.20, 0.24, 0.20))
    reach = lift * np.sin(phase * np.pi)
    c, s = np.cos(theta), np.sin(theta)
    weight = (1 - lift) * p.load
    w = size * (1 + 0.048 * press - 0.05 * lift)
    h = size * (1 - 0.11 * press - 0.047 * flip)
    tex, tx, ty = body56.paw(front, angle, press, fold, extend, flip, lag)
    if edge < 1:
        tex = return_trim(tex, edge)
    floor = (ty * h * c - tx * w * s).max()
    # Keep the bearing digit on the registered horizontal footprint.
    shift = (22 * angle - 2 - 5 * fold) * w * (1 - lift) ** 2
    shift *= 2 * edge - 1
    origin = foot - np.array((shift, floor - 0.55))
    wrist = (
        origin
        - np.array((s, c)) * h * (79 + 10 * flip)
        - np.array((c, -s)) * w * angle * 10 * (1 - flip)
    )
    # The shoulder blade travels on the rib cage; the two sides open to camera.
    root = np.array(p.chest if front else p.hip, float)
    root[0] += (1 - edge) * (-5 if front else 7)
    root[0] += side * (41, 21, 0, -35)[i] + (1 - side) * (68, 68, -68, -68)[i]
    root[0] += (foot[0] - root[0]) * (0.17 if front else 0.1)
    root[1] -= 12 + 10 * weight + 15 * reach
    # Keep the joint hidden in the chest even when the paw rises above it.
    # Fold the upper limb into the rib cage instead of crushing the gold bands.
    clearance = value((76, 90, 92, 107))
    root[1] -= np.logaddexp(0, (clearance - wrist[1] + root[1]) / 11) * 11
    axis = wrist - root
    length = max(1.0, np.linalg.norm(axis))
    dx, dy = axis / length
    bend = np.clip((188 - length) / 120, 0, 1)
    flex = (bend + 0.4 * lift) * (0.52 + 0.48 * side)

    def arm(a, b):
        along = (a - root[0]) * dx + (b - root[1]) * dy
        t = along / length
        k = np.clip(t, 0, 1)
        cross = (a - root[0]) * dy - (b - root[1]) * dx
        arch = np.sin(k * np.pi)
        if front:
            bow = -(10 + 14 * flex) * arch**2
        else:
            bow = (8 + 9 * flex) * arch**2 + (13 + 4 * flex) * arch * np.sin(
                2 * np.pi * k
            )
        width = size * (1.04 + 0.045 * bend - 0.19 * k)
        return 100 + (cross - bow * (edge * 2 - 1)) / width, 48 + 170 * t

    lo = np.minimum(root, wrist) - 146
    hi = np.maximum(root, wrist) + 146
    sleeve = body56.body53.sleeve(front)
    if edge < 1:
        sleeve = return_trim(sleeve, edge)
    body56.paint.splat(img, sleeve, (*lo, *hi), arm, shade)

    def pad(a, b):
        x, y = a - origin[0], b - origin[1]
        v = (x * s + y * c) / h
        u = (x * c - y * s) / w
        return 112 + u, 152 + v

    body56.paint.splat(img, tex, (*origin - 167, *origin + 167), pad, shade)


def front(img, p, head):
    if p.turn >= 0.98:
        tail.brush(img, p)
    else:
        # Turn the tail in depth behind the pelvis instead of swapping the tip on a front view.
        from types import FunctionType

        fn = tail.brush

        def projected(q):
            line = tail.spine(q)
            angle = (1 - drive.ease(p.turn / 0.98)) * 1.1
            u = line[:, 0] - q.hip[0]
            line[:, 0] = (
                q.hip[0] + u * np.cos(angle) + line[:, 2] * np.sin(angle) * 0.24
            )
            return line

        FunctionType(fn.__code__, dict(fn.__globals__, spine=projected))(img, p)
    for i in (0, 2):
        limb(img, p, i)
    if p.turn > 0.62:
        limb(img, p, 1)
    body56.trunk(img, p)
    if p.turn <= 0.62:
        limb(img, p, 1)
    limb(img, p, 3)
    head(img, p)


def blank(*_):
    pass


def light(img, p, bg):
    # Refresh upper-left key light after changing the camera side. No screen filter on the scene.
    k = img.shape[1] / 1280
    for cx, cy, r in [(*p.face[:2], 276), (*p.hip, 160)]:
        a, b = max(0, int((cx - r) * k)), max(0, int((cy - r) * k))
        patch = img[b : int((cy + r) * k), a : int((cx + r) * k)]
        x = (np.arange(a, a + patch.shape[1], dtype="f") / k - cx) / r
        y = (np.arange(b, b + patch.shape[0], dtype="f") / k - cy) / r
        level = (np.exp(-6 * (x - 0.58) ** 2) - np.exp(-6 * (x + 0.58) ** 2))[
            None, :
        ] * np.exp(-2 * (y[:, None] + 0.26) ** 2)
        # Red fur and gilt, leaving paper, white fringe and eyes intact.
        w = np.clip(cv.subtract(patch[:, :, 0], patch[:, :, 2]).astype("f") / 110, 0, 1)
        patch[:] = np.clip(
            patch + level[:, :, None] * w[:, :, None] * np.float32([8, 20, 11]), 0, 255
        )


def render(p, w=1280, bg=PAPER, lab=False):
    img = np.full((w * 9 // 16, w, 3), bg, np.uint8)
    shadow(
        img,
        (p.hip[0] + p.chest[0]) / 2,
        609,
        308 - 60 * p.airy,
        45 - 12 * p.airy,
        0.17 - 0.07 * p.airy,
    )
    for i, (pt, h) in enumerate(p.feet):
        shadow(img, pt[0], p.ground[i], 72 + 17 * h, 13 + 16 * h, 0.38 - 0.32 * h)
    is_left = p.sign < 0
    if is_left and p.yaw == 0:
        # Canonical front view, including the asymmetry of toes and the crest.
        q = drive.deepcopy(p)
        q.sign = 1
        q.face[0] = 1280 - q.face[0]
        q.face[2:5] *= -1
        q.ear = p.ear
        q.dx = -p.dx
        q.feet = [
            (np.array([1280 - pt[0], pt[1]]), v) for pt, v in p.feet[2:] + p.feet[:2]
        ]
        q.phase = p.phase[2:] + p.phase[:2]
        q.ground = p.ground[2:] + p.ground[:2]
        q.contact = np.roll(p.contact, 2, axis=0)
        q.hip[0] = 636 - (p.hip[0] - 636)
        q.chest[0] = 642 - (p.chest[0] - 642)
        return render(q, w, bg, lab)
    direct = is_left and p.face[2] <= 1
    face = blank if lab or direct else head58.face
    if p.yaw > 2:
        from back58 import back

        back(img, p, face)
    else:
        front(img, p, face)
    if is_left:
        light(img, p, bg)
        img = cv.flip(img, 1)
        if direct and not lab:
            q = drive.deepcopy(p)
            q.face[0] = 1280 - q.face[0]
            q.face[2:5] *= -1
            head58.face(img, q)
    if p.scale != 1 or p.dx or p.dy:
        m = cv.getRotationMatrix2D((w / 2, w * 9 / 32), 0, p.scale)
        m[:, 2] += np.array([p.dx * p.sign, p.dy]) * w / 1280
        img = cv.warpAffine(
            img, m, (w, w * 9 // 16), borderValue=tuple(np.broadcast_to(bg, 3).tolist())
        )
    return img
