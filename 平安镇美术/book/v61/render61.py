"""绘制独立原画。画布外预留冲顶与侧向余地，景深投影只做一次。"""

import sys
import time
from copy import copy
from pathlib import Path
from types import FunctionType

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw

import stage61 as stage

import festival, body56, tail, head58, envelope  # isort: skip
import embroidery  # isort: skip
from seams.brush import repaint  # isort: skip

cv.setNumThreads(1)


def action(p, i):
    q = copy(p)
    q.t = int(p.modes[i])
    # Supply this foot's pressure envelope to the original wrist brush.
    fn = body56.action
    return FunctionType(
        fn.__code__, dict(fn.__globals__, pressure=lambda t, j: p.pressure[j])
    )(q, i)


leg = FunctionType(body56.legs.__code__, dict(body56.legs.__globals__, action=action))


def lashes(eye, p, h, near):
    """Close the moving lid over the in-between eye, keeping the ear and jaw on the same drawing."""
    brush = head58.head56
    if near:
        x, y, width, height = 1, -24, 126, 152
    else:
        # Foreshortening follows the far socket in head56.far_eye.
        x, y = 6, 1
        width = 18 + 33 * (1 - brush.smooth(h, 0.67, 0.917))
        height = 114
    texture = brush.old.eyes.feather(int(not near), float(p.lid), p.mood)
    transform = np.float32(
        [
            [2 * width / texture.shape[1], 0, 2 * x],
            [0, 2 * height / texture.shape[0], 2 * y],
        ]
    )
    cover = cv.warpAffine(texture, transform, (eye.shape[1], eye.shape[0]))
    # Both drawings carry premultiplied colour. Preserve the socket's outer edge.
    out = eye.copy()
    out[:, :, :3] = np.clip(
        eye[:, :, :3] * (1 - cover[:, :, 3:])
        + cover[:, :, :3] * (eye[:, :, 3:] / 255.0)
        + 0.5,
        0,
        255,
    )
    return out


def raw(id, f, w=1280, lab=False):
    p = stage.pose(id, f)
    q = copy(p)
    r = w / 1280
    off = np.rint(np.array([640 - (p.hip[0] + p.face[0]) / 2, 248]) * r) / r
    q.hip = p.hip + off
    q.chest = p.chest + off
    q.face = p.face.copy()
    q.face[:2] += off
    q.feet = [(v + off, h) for v, h in p.feet]
    bottom = max(v[1] for v, h in q.feet) + 45
    H = max(round(bottom * r), int(980 * r))
    mat = cv.getRotationMatrix2D((w / 2, w * 9 / 32), 0, p.scale)
    mat[:, 2] -= off * r * p.scale
    shadow = festival.shadow

    def flatten(bg):
        a = np.full((H, w, 3), bg, np.uint8)
        for i, (v, h) in enumerate(q.feet):
            if h < 0.94:
                shadow(
                    a,
                    v[0],
                    v[1] + h * 46,
                    66 + 11 * h,
                    11 + 14 * h,
                    0.39 * (1 - h) ** 1.3,
                )
        tail.brush(a, q)
        for i in (0, 1, 2):
            leg(a, q, i)
        body56.trunk(a, q)
        leg(a, q, 3)
        if not lab and q.lid and 1.4 < q.face[2] < 2 and not q.grip:
            head58.head56.face(a, q, lashes=lashes)
        elif not lab:
            head58.face(a, q)
        return cv.warpAffine(a, mat, (w, w * 9 // 16), borderValue=(bg, bg, bg))

    alpha = festival.produce.composite(flatten(0), flatten(255))[1]
    if id != "red" and not lab:
        q = copy(p)
        q.ankles = [(0, 0, 0, action(p, i)[5]) for i in range(4)]
        brush = embroidery.paint if id == "pink" else repaint
        if 1.4 < p.face[2] < 2 and 0 < p.lid < 0.91 and not p.grip:
            # During a blink the pupil's socket also covers some white lashes.
            # Keep their own paint and tint only the darker iris.
            fur = alpha.copy()
            keep = np.clip((alpha[:, :, 2:3].astype("f") - 56) / 80, 0, 1)
            brush(alpha, q, id, "festival")
            q.lid = 1
            brush(fur, q, id, "festival")
            alpha[:, :, :3] = alpha[:, :, :3] * (1 - keep) + fur[:, :, :3] * keep + 0.5
        else:
            brush(alpha, q, id, "festival")
    return alpha


def layer(img, tex, at, tilt, sx, sy, oy):
    m = cv.getRotationMatrix2D((0, 0), -tilt, 1)
    m[:, :2] *= np.array([sx, sy]) * 0.375
    m[:, 2] = 0.75 * np.array(at) - m[:, :2] @ np.array([240, oy * 2])
    box = m @ np.array([[0, 480, 0, 480], [0, 0, 440, 440], [1, 1, 1, 1]])
    x, y = np.maximum(0, np.floor(box.min(axis=1) - 1).astype(int))
    w, h = np.minimum([960, 540], np.ceil(box.max(axis=1) + 1).astype(int)) - [x, y]
    if w <= 0 or h <= 0:
        return
    m[:, 2] -= [x, y]
    fore = cv.warpAffine(tex, m, (w, h))
    bg = img[y : y + h, x : x + w]
    factor = bg[:, :, 3:].astype("f") * (1 - fore[:, :, 3:].astype("f") / 255)
    alpha = factor + fore[:, :, 3:]
    rgb = (fore[:, :, :3].astype("f") * 255 + bg[:, :, :3] * factor) / np.maximum(
        alpha, 1
    )
    np.copyto(
        bg[:, :, :3],
        np.clip(rgb + 0.5, 0, 255).astype("uint8"),
        where=fore[:, :, 3:] > 0,
    )
    bg[:, :, 3:] = alpha + 0.5


def letter(img, id, f, d):
    pos = d["knot"]
    if pos is None:
        return
    c, j, end = d["catch"], d["drop"], d["open"]
    size = d["scale"]
    if f >= end:
        t = stage.ease(f, end, end + 13)
        if t > 0.001:
            layer(img, envelope.leaf(), [pos[0], 635], -3, 1, t * 1.14, 190)
    if f < c:
        tilt = np.sin((c - f) / 11) * 6
        unfold = stage.ease(f, d["appear"], d["appear"] + 14)
        if unfold == 0:
            return
        size *= unfold
    else:
        # A weighted history of horizontal velocity drives only the free end.
        def speed(k):
            return (
                stage.pin(id, max(c, k - 2))[0] - stage.pin(id, max(c, k - 8))[0]
            ) / 6

        tilt = 14 * np.tanh((speed(f) - 0.54 * speed(f - 6)) / 5)
        tilt *= 1 - stage.ease(f, j - 5, j + 5)
    fold = min(1, (652 - pos[1]) / (179 * size))
    layer(img, envelope.silk(), pos, tilt, size, max(0.29, fold) * size, 16)


def render(id, f, w=1280, plain=False):
    a = raw(id, f, w)
    d = stage.info(id, f)
    if not plain:
        import scenery

        a = scenery.draw(a, id, f, d)
    letter(a, id, f, d)
    return a


def sheet(id, where, frames, plain=True, w=960, tile=420, cols=4):
    target = Image.new(
        "RGB",
        (cols * tile, (tile * 9 // 16) * ((len(frames) + cols - 1) // cols)),
        (252, 239, 210),
    )
    draw = ImageDraw.Draw(target)
    t = time.time()
    for j, f in enumerate(frames):
        im = Image.fromarray(render(id, f, w, plain)).resize(
            (tile, tile * 9 // 16), Image.Resampling.LANCZOS
        )
        x, y = j % cols * tile, j // cols * (tile * 9 // 16)
        target.paste(im, (x, y), im)
        draw.text((x + 6, y + 4), str(f), fill=(68, 34, 20))
    target.save(where, quality=96)
    print(str(where), time.time() - t, flush=True)


if __name__ == "__main__":
    for name in sys.argv[2:]:
        sheet(
            name,
            Path(sys.argv[1]) / (name + ".jpg"),
            stage.CAST[name]["keys"],
            plain=False,
        )
