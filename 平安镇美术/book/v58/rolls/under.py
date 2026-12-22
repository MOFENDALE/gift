"""肘、腕、趾各自投影，维持同一只足的三趾顺序。"""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location

import cv2 as cv
import numpy as np
from PIL import Image

from driver import BOOK
from driver import body56 as b


@cache
def belly():
    # Load only the original independent red-gold abdomen, not the flattened painting.
    spec = spec_from_file_location("belly08", BOOK / "v52/belly/body.py")
    body = module_from_spec(spec)
    spec.loader.exec_module(body)
    d = b.paint.ink(900, 900)
    light = d.light

    def glaze(x, y, w, h, color, alpha, kind="red", tilt=0):
        light(x, y, w, h, color, alpha, "red" if kind == "all" else kind, tilt)

    d.light = glaze
    d.paint(
        "M413 522 C326 424 389 271 483 259 Q556 243 632 304 Q727 359 707 530Z",
        (506, 380, 142, 162, "ff7737", "9c1616"),
        edge=4,
    )
    body.trunk(d, True)
    d.paint(
        "M398 481 Q381 417 408 388 L404 399 Q436 346 487 354 Q477 344 468 346 Q531 307 635 376 C675 391 706 431 709 485 Q686 462 664 460 L672 468 Q614 445 558 478 Q510 520 460 512 L470 507 Q420 506 398 481Z",
        (478, 400, 125, 120, "ef5224", "951318"),
        edge=3.4,
    )
    d.paint(
        "M445 388 Q439 443 494 439 Q523 434 508 415 Q497 411 492 425 Q465 413 492 400 C538 391 556 463 467 451 Q443 450 419 425 L425 440 Q406 432 404 418 Q413 402 445 388Z",
        (466, 414, 95, 45, "fff498", "e48a31"),
    )
    d.paint(
        "M510 368 Q536 372 555 397 C590 447 627 355 586 357 Q609 341 635 372 Q652 392 645 411 Q621 379 613 395 Q588 454 547 413 Q524 373 510 368",
        (567, 397, 76, 39, "ffeb83", "df7125"),
    )
    d.paint(
        "M396 397 Q402 354 438 331 L433 341 C488 287 510 337 556 319 Q668 300 698 392 L681 374 Q700 426 681 451 Q651 403 606 403 L619 398 Q553 397 544 365 Q470 399 415 381 L425 391Z",
        (506, 340, 187, 89, "fffcdd", "cc7b51"),
        edge=3,
    )
    d.paint(
        "M418 372 Q454 330 508 338 L496 332 Q520 338 544 338 Q508 363 449 361 L463 367 Q437 364 418 372 M549 341 Q647 301 670 387 L658 370 L663 388 Q634 350 601 359 L619 365 Q562 354 549 341",
        "fffbe0",
    )
    return b.paint.finish(d, 830, 842)


def ribs(img, p):
    x, y = p.hip
    side = p.fold
    up = p.up
    w = 0.57 + 0.37 * side + 0.19 * up
    h = 0.27 + 0.43 * side + 0.14 * up

    def wrap(a, b):
        u = (a - x - 116) / w
        v = (b - y - 19) / h
        return 520 + v + 0.13 * u, 606 - u + 0.11 * v

    b.paint.splat(img, belly(), (x - 200, y - 274, x + 594, y + 254), wrap)


@cache
def knuckle():
    # On the bent weight-bearing near wrist the top plane of the middle
    # digit rolls out. Pick up the small curved brush highlight from 07.
    with Image.open(BOOK / "v51/art/07.png") as im:
        sample = np.asarray(im.crop((1189, 1393, 1297, 1490)).convert("RGB"))
    return cv.resize(sample, (88, 70), interpolation=cv.INTER_AREA)


def limb(img, p, i):
    x, y, theta, flip, dx, dy = p.ankles[i]
    size = (0.84, 0.89, 0.94, 1)[i]
    front = i % 2 == 1
    hue = np.ones(3) if i >= 2 else np.array([0.83, 0.74, 0.74])
    if i != 3:
        dist = np.array(p.ankles[3][:2]) - [x, y]
        hue -= np.array([0.2, 0.24, 0.2]) * np.exp(-((dist / [117, 119]) ** 2).sum())
    press = p.load * (1 - flip)
    side = 0.55 * (1 - p.up)
    tex, tx, ty = b.paw(front, side, press, 0.0, 0.0, flip, 0.0)
    if i == 3 and p.d:
        tex = tex.copy()
        cx = int(2 * (110 + 22 * side - 7 * side))
        area = tex[193:263, cx - 44 : cx + 44, :3]
        v, u = np.ogrid[-1:1:70j, -1:1:88j]
        mask = (np.clip(1 - u * u - v * v, 0, 1) * p.d * 0.68)[:, :, None]
        area[:] = np.rint(area + (knuckle().astype("f") - area) * mask)
    c, s = np.cos(np.radians(theta)), np.sin(np.radians(theta))
    w = size * (1 + 0.048 * press)
    h = size * (1 - 0.11 * press - 0.047 * flip)
    floor = (ty * h * c - tx * w * s).max()
    shift = (22 * side - 2) * w
    origin = np.array(
        [
            x - shift * (1 - p.up),
            y + 0.55 - floor * (1 - p.up) + p.up * size * 123 * c / 2,
        ]
    )
    origin[0] += p.up * size * 61 * s
    wrist = (
        origin
        - np.array([s, c]) * h * (79 + 10 * flip)
        - np.array([c, -s]) * w * side * 10 * (1 - flip)
    )
    root = (p.chest if front else p.hip).copy()
    root[0] += (41, 21, 0, -35)[i]
    root[0] += (x - root[0]) * (0.17 if front else 0.10)
    root[1] -= 12 + 10 * p.load
    gap = (76, 90, 92, 107)[i]
    root[1] -= np.logaddexp(0, (gap - max(wrist[1], p.hip[1] - 34) + root[1]) / 11) * 11
    root += np.array([dx, dy])
    if p.up:
        # The rolling wrist crosses the shoulder axis in projection. Carry
        # its elbow *around* it rather than drawing through a zero-length arm.
        theta, extent, weight = p.hinges[i]
        phi = np.radians(theta)
        hinge = wrist - extent * np.array([np.sin(phi), np.cos(phi)])
        root += weight * (hinge - root)
    length = max(np.linalg.norm(wrist - root), 1)
    u, v = (wrist - root) / length
    bend = np.clip((188 - length) / 120, 0, 1)

    def arm(a, b):
        t = ((a - root[0]) * u + (b - root[1]) * v) / length
        k = np.clip(t, 0, 1)
        cross = (a - root[0]) * v - (b - root[1]) * u
        arch = np.sin(k * np.pi)
        bow = (
            -(10 + 14 * bend) * arch**2
            if front
            else (8 + 9 * bend) * arch**2
            + (13 + 4 * bend) * arch * np.sin(2 * np.pi * k)
        )
        return 100 + (cross - bow) / (
            size * (1.04 + 0.045 * bend - 0.19 * k)
        ), 48 + 170 * t

    b.paint.splat(
        img,
        b.body53.sleeve(front),
        (*np.minimum(root, wrist) - 146, *np.maximum(root, wrist) + 146),
        arm,
        hue,
    )

    def pad(a, b):
        u, v = a - origin[0], b - origin[1]
        return 112 + (u * c - v * s) / w, 152 + (u * s + v * c) / h

    b.paint.splat(img, tex, (*origin - 167, *origin + 167), pad, hue)


def coat(img, p):
    x, y = p.hip
    c, d = p.chest
    turn = p.up
    side = p.fold
    if turn >= 0.91:
        return
    left = x - 81 + 15 * side
    right = c + 54 - 32 * side
    border = side * 24 + turn * 5

    def wrap(a, b):
        u = (a - left) / (right - left)
        k = np.clip((a - x) / (c - x), 0, 1)
        k += 0.32 * k * (1 - k) * (2 * k - 1)
        depth = b - y - (d - y) * k
        flank = np.sin(np.pi * u)
        height = 1 - 0.23 * side - 0.32 * turn
        arc = border * (1 - flank)
        v = ((depth + 10 * flank + 51 * side + 191 * turn - arc) / height) * (
            1.08 + 0.09 * p.load
        ) + 154
        v += side * 12 * flank
        return 454 * u, v

    # The upper border is occluded at the tangent to the back. Maintain
    # the width of the cloud embroidery as it disappears on the far side.
    scale = img.shape[1] / 1280
    low, high = int((left - 46) * scale), int((right + 50) * scale)
    orig = img[:, low:high].copy() if turn else None
    b.paint.splat(
        img,
        b.body53.mantle(),
        (left - 46, min(y, d) - 266, right + 50, max(y, d) + 163),
        wrap,
    )
    if turn:
        a = np.arange(low, high) / scale
        crest = y - 130 - 10 * turn + 0.0021 * (a - x - 90) ** 2
        crest -= np.maximum(0, 1 - turn / 0.35) * 118
        edge = np.clip(np.arange(len(img))[:, None] - crest * scale, 0, 1)[:, :, None]
        cut = img[:, low:high]
        rim = 4 * edge * (1 - edge) * np.any(orig != cut, axis=2, keepdims=True)
        cut[:] = orig * (1 - edge) + cut * edge * (1 - 0.45 * rim)
