"""Cut local paintings, in source coordinates. Optional; the RGBA pieces are kept."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, PngImagePlugin

cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)


def poly(points):
    return np.array([list(map(int, p.split(","))) for p in points.split()], np.int32)


def cut(rgb, part, points, darkness=144):
    outline = poly(points)
    x, y, w, h = cv.boundingRect(outline)
    r = rgb[y : y + h, x : x + w].copy()
    assert r.shape == (h, w, 3), part
    alpha = cv.fillPoly(np.zeros((h, w), np.uint8), [outline - [x, y]], 255, cv.LINE_AA)
    if darkness:
        # Most paper is warm, even in shadow. The brown contour, not the red
        # channel, is what separates the toes from the background here.
        mask = ((r[:, :, 1] < darkness) & (r[:, :, 2] < 154)).astype("uint8") * 255
        mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        mask = cv.GaussianBlur(mask, (3, 3), 0.55)
        alpha = cv.min(alpha, mask)
        _, labels, stats, _ = cv.connectedComponentsWithStats(
            (alpha > 100).astype("uint8")
        )
        big = 1 + np.argmax(stats[1:, cv.CC_STAT_AREA])
        alpha = cv.min(
            alpha, cv.dilate(np.uint8(labels == big) * 255, np.ones((3, 3), "u1"))
        )
    if part == "arm":
        cv.fillPoly(
            alpha, [poly("458,503 471,507 489,517 484,526 451,526") - [x, y]], 0
        )
    if part == "ivory":
        speck = cv.ellipse(
            np.zeros_like(alpha), (295 - x, 460 - y), (11, 14), 0, 0, 360, 255, -1
        )
        r = cv.inpaint(r, speck, 4, cv.INPAINT_TELEA)
        # Sweeps follow the whorl on the ribs. Preserve the warm dark roots
        # where the cream hair turns away from the light under the knee.
        tufts = [
            (306, 418, -3, 13, -2, 21, 3),
            (308, 397, -8, 16, -7, 23, 4),
            (316, 459, -6, 19, 1, 30, 4),
            (332, 464, -1, 8, 3, 13, 2),
            (370, 405, -11, 10, -15, 27, 5),
            (366, 420, -1, 10, 2, 15, 3),
            (350, 463, 5, 20, 27, 24, 6),
            (346, 475, 5, 8, 12, 10, 3),
            (379, 473, 18, 9, 30, 1, 3),
            (406, 478, 15, -3, 23, -15, 3),
            (434, 461, 5, -3, 7, -10, 2),
            (453, 403, 9, 9, 11, 20, 3),
            (447, 382, 8, 6, 10, 11, 2),
            (435, 518, 15, -3, 22, -17, 5),
            (452, 511, 18, -9, 18, -16, 3),
            (398, 539, 16, 3, 23, -1, 2),
            (370, 526, 13, 8, 29, 7, 4),
            (356, 519, 9, 10, 17, 11, 4),
            (431, 526, 11, -2, 16, -8, 2),
            (298, 493, 4, 14, 18, 26, 3),
        ]
        ink = r.copy()
        t = np.linspace(0, 1, 15)[:, None]
        for px, py, bx, by, dx, dy, w in tufts:
            curve = t * t * [dx, dy] + 2 * t * (1 - t) * [bx, by] + [px - x, py - y]
            v = np.float32([-dy, dx]) / np.hypot(dx, dy)
            polyline = np.vstack((curve, curve[::-1] + v * w * (t * (1 - t) * 4)))
            cv.fillPoly(
                ink, [np.rint(polyline).astype("i")], (210, 144, 87), cv.LINE_AA
            )
        r = cv.addWeighted(r, 0.73, ink, 0.27, 0)
    if part == "sole":
        # Reveal the small toepads as the ankle turns; keep the original knuckle.
        ring = np.zeros_like(alpha)
        for cx, cy, rx, ry in [
            (229, 582, 12, 14),
            (222, 602, 11, 12),
            (219, 622, 10, 12),
            (242, 615, 15, 24),
        ]:
            cv.ellipse(ring, (cx - x, cy - y), (rx, ry), 0, 0, 360, 255, -1, cv.LINE_AA)
        alpha = cv.min(alpha, cv.GaussianBlur(ring, (7, 7), 1.2))
    if part == "curl":
        # The ear covers the elbow in the drawing. Finish the elbow in ink
        # before moving the arm in front of the ear and lifting it.
        elbow = poly(
            "537,394 542,399 551,408 556,413 564,416 561,412 575,418 589,419 582,414 601,416 612,414 623,410 631,405 637,396 639,388"
        ) - [x, y]
        patch = np.vstack((elbow, poly("623,367 570,366 544,379") - [x, y])).astype("i")
        add = cv.fillPoly(np.zeros_like(alpha), [patch], 255, cv.LINE_AA)
        yy, xx = np.indices(alpha.shape)
        # Vary the shadow along the roll of fur under the elbow.
        yy = np.clip(yy - 29, 0, None)
        xx = np.clip(xx - 28, 0, None)
        mix = (
            np.minimum(1, (yy.astype("f") - 55) / 22).clip(0, 1) * add.astype("f") / 255
        )
        r = cv.blendLinear(r, cv.convertScaleAbs(r[yy, xx], alpha=0.86), 1 - mix, mix)
        alpha = cv.max(alpha, add)
        cv.polylines(r, [elbow.astype("i")], False, (54, 10, 6), 2, cv.LINE_AA)
    # A tiny white glint in a red claw is opaque, not a hole to the paper.
    if part in ("arm", "curl", "kick", "thigh"):
        outer = cv.copyMakeBorder(
            (alpha > 127).astype("u1"), 1, 1, 1, 1, cv.BORDER_CONSTANT
        )
        cv.floodFill(outer, None, (0, 0), 2)
        hole = (outer[1:-1, 1:-1] == 0).astype("u1")
        r = cv.inpaint(r, hole, 3, cv.INPAINT_TELEA)
        alpha = cv.max(alpha, hole * 255)
    store(part, r, alpha, x, y)


def store(part, r, alpha, x, y):
    meta = PngImagePlugin.PngInfo()
    meta.add_text("origin", f"{x} {y}")
    # Extend rim colours outside their matte so a turned edge never samples
    # the old paper or the shadow at the next toe.
    _, n = cv.distanceTransformWithLabels(
        (alpha < 125).astype("u1"), cv.DIST_L2, 5, labelType=cv.DIST_LABEL_PIXEL
    )
    outside = alpha < 125
    r[outside] = r[~outside][n[outside] - 1]
    im = Image.fromarray(np.dstack((r, alpha)))
    im.save(PARTS / (part + ".png"), pnginfo=meta)


def open_ink(name):
    return np.asarray(Image.open(INPUT / (name + ".png")).convert("RGB"))


if __name__ == "__main__":
    INPUT = Path(__file__).resolve().parent / "source"
    PARTS = Path(sys.argv[1])
    PARTS.mkdir(exist_ok=True, parents=True)
    a = open_ink("proof")
    b = open_ink("sidely")
    c = open_ink("mid3")
    # Far paw; its wrist disappears under the curve of the back.
    cut(
        a,
        "kick",
        "145,268 237,267 287,353 281,394 270,417 259,455 255,466 235,505 227,559 216,564 170,466 145,362",
    )
    cut(
        a,
        "sole",
        "222,561 233,555 249,554 263,557 273,563 281,579 282,605 282,641 275,657 255,649 222,638 209,627 209,596 216,588 213,584 213,568",
        170,
    )
    cut(a, "tail", "2,570 164,552 207,565 208,628 246,644 234,718 140,747 0,736", 105)
    cut(
        a,
        "curl",
        "439,315 446,313 449,313 455,299 464,296 465,290 471,284 480,283 503,286 525,295 562,310 570,313 600,334 634,370 642,389 642,401 640,407 636,410 622,414 613,400 603,395 594,401 584,399 566,408 556,412 543,401 519,387 508,375 460,387 429,355",
    )
    cut(
        b,
        "thigh",
        "68,354 218,343 253,382 268,402 278,429 279,456 265,495 243,524 202,563 201,575 199,579 228,589 258,601 274,618 286,638 286,666 278,684 196,684 164,657 117,623 107,610 104,597 107,586 112,577 117,569 98,551 87,526 80,504 70,479",
        130,
    )
    cut(
        b,
        "arm",
        "344,318 447,323 465,350 483,366 514,395 536,418 561,448 557,478 559,491 546,512 525,523 484,520 459,505 461,462 409,432 369,413 358,376",
        141,
    )
    cut(
        c,
        "back",
        "199,260 415,239 411,278 396,375 386,438 349,416 309,397 282,386 267,376 251,350 238,343 207,343",
        130,
    )
    cut(
        a,
        "ivory",
        "258,494 269,434 292,394 330,358 364,335 406,321 433,322 439,348 461,379 504,396 515,444 511,477 481,507 476,557 461,570 412,584 359,551 314,539 281,557 262,537",
        0,
    )
