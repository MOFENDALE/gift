"""Far foreleg. Coordinates: 1280 C drawing units, local sole pin (256,450)."""

from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator as Spline

# Keep the ink and the remapping grids in the same registration as the plates.
_ROW, _COL = np.mgrid[80:456, 4:392].astype(np.float32)


def _ink(x, y, scale, name):
    with Image.open(Path(__file__).resolve().parents[1] / name) as original:
        affine = 1 / scale, 0, x - 256 / scale, 0, 1 / scale, y - 450 / scale
        return np.array(
            original.convert("RGB").transform((512, 512), Image.Transform.AFFINE, affine, Image.Resampling.BICUBIC)
        )


def _curve(start, *segments):
    pts = [start]
    t = np.linspace(0, 1, 24)[1:, None]
    for x1, y1, x2, y2, x3, y3 in segments:
        pts.extend(
            (1 - t) ** 3 * np.array(pts[-1])
            + 3 * t * (1 - t) ** 2 * [x1, y1]
            + 3 * t * t * (1 - t) * [x2, y2]
            + t**3 * [x3, y3]
        )
    return np.int32(np.rint(pts))


@lru_cache(1)
def _plates():
    c = _ink(1100, 1041, 1, "v41/art/C.png")
    foot = _ink(602, 767, 1280 / 832, "v42/art/stand.png")
    # The stand drawing ends at the near paw. Continue the heel behind it.
    y, x = np.indices(c.shape[:2])
    # The far toe is darker under the fringe and rounds away at the heel.
    joint = np.clip((x - 156) / 54, 0, 1) * np.clip((y - 380 + (x - 150) * 0.2) / 20, 0, 1)
    joint = np.minimum(joint, np.clip((y - 357) / 12, 0, 1))
    heel = np.clip(1 - ((x - 230) / 126) ** 2 - ((y - 402) / 69) ** 2, 0, 1)[..., None]
    wash = [120, 22, 21] + heel * [61, 21, 14]
    foot = np.uint8(foot * joint[..., None] + wash * (1 - joint[..., None]))
    # Covered shoulder, red seam and interior fold under the beard. Original C cuff on top.
    shape = _curve(
        (29, 218),
        (34, 130, 88, 102, 147, 144),
        (175, 162, 193, 212, 219, 235),
        (236, 247, 242, 251, 246, 266),
        (212, 303, 195, 366, 146, 400),
        (128, 414, 111, 405, 90, 384),
        (53, 384, 17, 336, 29, 218),
    )
    mask = cv.fillPoly(np.zeros((512, 512), np.uint8), [shape], 255, cv.LINE_AA)
    red = np.clip(0.22 + 0.005 * (y - 220) + 0.003 * (x - 116), 0, 1)
    sleeve = np.uint8([116, 22, 21] + red[..., None] * [56, 17, 8])
    cv.polylines(sleeve, [shape], True, (98, 20, 17), 7, cv.LINE_AA)
    # Turn the piping behind the elbow onto the part hidden by the beard in C.
    welt = _curve(
        (40, 311),
        (70, 324, 107, 311, 137, 278),
        (165, 244, 171, 230, 204, 222),
        (208, 227, 211, 232, 217, 237),
        (189, 240, 174, 271, 150, 296),
        (124, 324, 82, 349, 40, 327),
        (40, 324, 39, 316, 40, 311),
    )
    cv.fillPoly(sleeve, [welt], (200, 110, 55), cv.LINE_AA)
    cv.polylines(sleeve, [welt], True, (89, 20, 15), 4, cv.LINE_AA)
    cv.polylines(sleeve, [_curve((75, 323), (106, 318, 130, 297, 144, 279))], False, (234, 154, 76), 3, cv.LINE_AA)
    cv.polylines(
        sleeve,
        [
            _curve(
                (67, 238),
                (100, 294, 150, 259, 134, 228),
                (116, 202, 89, 243, 115, 247),
                (127, 249, 129, 233, 117, 235),
            )
        ],
        False,
        (218, 118, 55),
        5,
        cv.LINE_AA,
    )
    cv.polylines(sleeve, [_curve((89, 243), (78, 231, 84, 212, 97, 207))], False, (224, 134, 54), 3, cv.LINE_AA)
    edge = [
        (122, 380),
        (120, 353),
        (122, 333),
        (130, 323),
        (149, 315),
        (169, 288),
        (178, 271),
        (204, 260),
        (225, 251),
        (234, 248),
        (249, 245),
        (263, 265),
        (277, 266),
        (312, 278),
        (317, 303),
        (306, 309),
        (301, 308),
        (262, 310),
        (239, 315),
        (216, 326),
        (205, 347),
        (194, 359),
        (191, 376),
        (182, 386),
        (179, 411),
        (180, 433),
        (164, 447),
        (132, 435),
        (130, 414),
        (122, 398),
    ]
    matte = cv.fillPoly(np.zeros_like(mask), [np.int32(edge)], 255, cv.LINE_AA)
    bg = np.uint8(c[:, :, 1] > 117)
    cv.floodFill(bg, None, (431, 424), 2)
    matte[bg == 2] = 0
    # Rejoin the return of the gold hem with the original. The inner wool
    # layer is in shadow; individual tips overlap the back of the paw.
    fur = _curve(
        (124, 343),
        (134, 388, 130, 426, 168, 431),
        (174, 436, 183, 433, 185, 423),
        (197, 423, 206, 403, 205, 396),
        (218, 397, 231, 369, 231, 358),
        (237, 370, 251, 351, 255, 337),
        (266, 345, 277, 333, 278, 325),
        (283, 330, 297, 320, 301, 313),
        (272, 290, 216, 292, 189, 304),
    )
    # Back ring of fleece. It recedes behind the light tufts as the arm supinates.
    fuzz = np.clip(1 - ((x - 225) / 110) ** 2 - ((y - 335) / 126) ** 2, 0, 1)[..., None]
    wool = np.uint8([176, 121, 104] + fuzz * [58, 78, 73])
    cv.fillPoly(
        wool,
        [
            _curve(
                (163, 407),
                (197, 395, 190, 365, 215, 353),
                (205, 368, 216, 374, 206, 387),
                (190, 402, 177, 403, 163, 407),
            )
        ],
        (233, 192, 165),
        cv.LINE_AA,
    )
    cv.fillPoly(
        wool,
        [
            _curve(
                (213, 359),
                (235, 327, 251, 323, 274, 320),
                (252, 328, 252, 341, 240, 343),
                (248, 337, 235, 342, 213, 359),
            )
        ],
        (255, 229, 196),
        cv.LINE_AA,
    )
    cv.polylines(wool, [fur], True, (100, 27, 20), 4, cv.LINE_AA)
    inside = cv.fillPoly(np.zeros_like(mask), [fur], 255, cv.LINE_AA)
    sleeve[matte > 0] = c[matte > 0]
    return foot, c, sleeve, cv.max(mask, matte), wool, inside


def _key(*keys):
    data = np.array(keys)
    return Spline(data[:, 0], data[:, 1:])


# Shoulder, cuff twist; near toe, centre toe, far toe, outer wall, backs of toes,
# visible sole depth and direction of the contact tangent.
_WRIST = _key(
    (0, 0, 6, 0.59),
    (0.21, -3, 6, 0.65),
    (0.34, -5, 4, 0.70),
    (0.52, -4, 1, 0.74),
    (0.67, -3, -6, 0.86),
    (0.85, 5, 1, 0.96),
    (1, 0, 0, 1),
)
_PADS = _key(
    (0, 296, 329, 348, 0, 0),
    (0.19, 300, 336, 355, 0, -5),
    (0.32, 306, 341, 360, 0, -11),
    (0.43, 310, 344, 365, 0.055, -17),
    (0.54, 305, 341, 366, 0.25, -18),
    (0.63, 299, 336, 363, 0.52, -16),
    (0.76, 289, 329, 360, 0.93, -9),
    (0.89, 281, 323, 355, 1, -3),
    (1, 275, 318, 351, 1, 0),
)


def _map(a, u, v):
    return cv.remap(a, np.float32(u), np.float32(v), cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)


def _arm(t):
    _, _, paint, mask, wool, inside = _plates()
    X, Y = _COL, _ROW
    dx, dy, s = map(float, _WRIST(t))
    q = np.clip((Y - 166) / 131, 0, 1)
    q = q * q * (3 - 2 * q)
    u = X - dx * q + (1 - s) * (Y - 327) * q * 0.4
    v = Y - dy * q + q * (1 - s) * ((X - 191) * (-1.19) + (Y - 330) * 0.42)
    m = _map(mask, u, v)
    # The inner row disappears as the wrist turns palm out.
    r = np.clip((t - 0.38) / 0.5, 0, 1)
    r = r * r * (3 - 2 * r)
    fore = _map(paint, u, v)
    # Tuck the inner tufts into the seam before they can read as isolated white dots.
    a, b = u + 30 * r, v + 36 * r + 14 * np.clip((t - 0.55) / 0.115, 0, 1)
    f = _map(inside, a, b)
    weight = np.where(f == 0, 1.0, m.astype(np.float32) / 255)
    lining = _map(wool, a, b)
    # Occlusion shadow inside the crease before the last tuft tucks under.
    shadow = np.clip((t-.53)/.125,0,1)
    if shadow:
        lining = np.uint8(lining * (1-shadow * np.array([.44,.80,.84])))
    fore = cv.blendLinear(fore, lining, weight, 1 - weight)
    return fore, cv.max(m, f)


_TOES = np.s_[195:, 100:372]


def _toes(t):
    foot, c, *_ = _plates()
    near, mid, right, show, tip = _PADS(t)
    X, Y = _COL[_TOES], _ROW[_TOES]
    # Each section follows a different axis; the two outer creases travel
    # on different arcs. The toe pads turn out before the heel.
    across = np.array([0, 131, 256, near, mid, right, right + 30])
    x = X[0]
    back = Spline(across, [0, 131, 256, 296, 329, 348, 378])(x)
    sole = Spline(across, [0, 144, 256, 275, 318, 351, 381])(x)
    bs = Spline(
        [92, 128, 158, 173, 202, 227, 247, 256, 270, 280, 289, 300, 311, 320, 325, 333, 340, 345, 348, 350, 390],
        [389, 407, 432, 437, 444, 448, 450, 450, 449, 446, 441, 442, 440, 436, 431, 430, 423, 415, 404, 394, 394],
    )(back)
    cs = Spline(
        [95, 155, 175, 189, 205, 224, 242, 256, 272, 289, 303, 311, 325, 338, 347, 351, 353, 390],
        [388, 420, 432, 442, 448, 450, 449, 447, 439, 430, 421, 412, 405, 396, 382, 371, 361, 361],
    )(sole)
    # C pin is a little to the right of the lowest point of the painted heel.
    contact_arc = Spline(
        [94, 160, 176, 187, 205, 224, 244, 256, 270, 289, 306, 314, 335, 348, 351, 390],
        [395, 416, 430, 437, 445, 449, 449.9, 450, 448, 442, 431, 419, 407, 391, 371, 361],
    )(sole)
    floor = bs + show * (contact_arc - bs)
    floor += tip * np.clip((x - 256) / 90, 0, 1) ** 2
    floor = np.minimum(floor, 450)
    top = Spline(
        [110, 159, 195, 223, 245, 278, 297, 310, 322, 335, 344, 350, 354, 390],
        [397, 377, 347, 320, 314, 309, 307, 308, 314, 325, 337, 350, 360, 360],
    )(sole)
    # Dorsal and plantar footprints each have their own toe spacing.
    top_back = Spline(
        [60, 150, 185, 235, 265, 281, 295, 314, 326, 338, 345, 350, 391],
        [367, 360, 336, 330, 335, 340, 349, 355, 360, 371, 383, 397, 397],
    )(back)
    depth = np.maximum(0, cs - top) * show
    # The big cushion comes around the heel after the distal pads.
    line = Spline(
        [120, 180, 198, 226, 249, 275, 296, 317, 336, 352, 390],
        [425, 414, 378, 346, 332, 343, 322, 332, 338, 360, 360],
    )(sole)
    seam = floor - depth
    crown = (1 - show) * top_back + show * top + tip * np.clip((x - 254) / 100, 0, 1) ** 2
    # Draw under the returned cuff only, never above the outside of the wrist.
    crown -= np.interp(t, [0, 0.37, 0.61, 0.68, 0.8, 1], [0, 0, 11, 11, 3, 0]) * np.exp(-(((x - 258) / 45) ** 2))
    crown -= np.clip((t - 0.48) / 0.4, 0, 1) * np.interp(x, [0, 174, 214, 231, 250, 264, 440], [0, 0, 12, 14, 8, 0, 0])
    crown -= np.exp(-(((x - 289) / 16) ** 2)) * np.exp(-(((t - 0.23) / 0.17) ** 2)) * 12
    crown -= 8 * np.exp(-(((x - 289) / 18) ** 2)) * np.exp(-(((t - .5) / .1) ** 2))
    # After the last toe clears the rim no strip of the dorsal drawing can
    # survive between the sleeve and the pad, even on the foreshortened side.
    seam += (crown - seam) * np.clip((show - 0.74) / 0.17, 0, 1)
    depth = floor - seam
    h = np.maximum(0.25, seam - crown)
    # The underside rolls out from the toe ridge. Cut away the
    # folded lower shadows rather than bringing their outlines up the shank.
    end = np.interp(back, [90, 224, 271, 296, 330, 348, 390], [390, 412, 408, 407, 403, 399, 390])
    cap = np.minimum(end, bs - 3)
    peak = np.minimum(bs, bs - (bs - cap) * np.clip(show * 4, 0, 1) ** 0.5)
    peak -= np.clip((t - 0.65) / 0.18, 0, 1) ** 1.8 * 27
    yb = peak - (seam - Y) * np.clip((peak - top_back) / np.maximum(1, h), 0.75, 1.45)
    yb -= np.clip((Y - seam + 32) / 32, 0, 1) * np.exp(-(((back - 290) / 65) ** 2)) * np.sin(show * np.pi) * 2
    yb = np.maximum(
        yb,
        np.interp(
            back,
            [126, 169, 185, 212, 237, 248, 274, 281, 300, 314, 331, 349],
            [351, 354, 356, 350, 350, 353, 356, 361, 360, 361, 370, 390],
        ),
    )
    yb = np.minimum(yb, bs - 1)
    contact = np.clip(1 - (Y - seam) / np.maximum(depth, 1), 0, 1)
    # The toe pad edge is a tangent, not the centre of the stretch.
    # Bring the field of view around before opening the heel, so the pads
    # do not slide back down while the last bit of dorsal fur is occluded.
    land = top + (line - top) * np.clip((0.97 - show) / 0.19, 0, 1)
    support = (cs - land) * np.clip(np.sin(show * 1.58) ** 0.73, 0, 1)
    # On the steepest part of the arc the newly exposed surface is foreshortened.
    # Reduce its vertical pitch so the pads stay on a single upward track.
    curl = np.interp(show, [0, 0.62, 0.74, 0.83, 0.91, 0.97, 1], [0, 0, 0.05, 0.55, 0.51, 0.20, 0])
    ys = land + support * (1 - contact) * (1 - curl * contact)
    ys = np.maximum(
        ys,
        np.interp(
            sole,
            [130, 168, 180, 195, 218, 245, 290, 306, 321, 334, 347, 351],
            [387, 423, 401, 361, 334, 316, 310, 311, 317, 328, 344, 361],
        ),
    )
    ys = np.minimum(ys, cs - 4 + show * 2)
    back_ink = _map(foot, np.broadcast_to(back, Y.shape), yb)
    sole_ink = _map(c, np.broadcast_to(sole, Y.shape), ys)
    shade = np.clip(1 - ((sole - 222) / 63) ** 2 - ((ys - 378) / 76) ** 2, 0, 1)[..., None]
    patch = sole < np.interp(ys, [300, 341, 360, 379, 389, 425, 450, 480], [260, 209, 195, 190, 181, 179, 200, 200])
    sole_ink[patch] = ([128, 29, 25] + shade * [57, 28, 11])[patch]
    # The patch of direct light on the stand toes moves off as they turn
    # away from the window. Keep the dark arcs between toes.
    dark = np.clip((back_ink[:, :, 0].astype(np.float32) - 99) / 96, 0, 1)
    slip = np.clip((Y - seam + 42) / 42, 0, 1) * np.sin(np.pi * show) ** 0.65
    back_ink = np.uint8(back_ink * (1 - (slip * dark)[..., None] * [0.22, 0.18, 0.13]))
    # The turning line is a depth cut, never an opacity interpolation.
    ink = np.where((Y > seam)[..., None], sole_ink, back_ink)
    inner = 128 + 33 * show + 0.018 * np.maximum(Y - 391, 0) ** 2
    d = np.minimum.reduce([floor - Y, Y - crown, right - X, X - inner])
    ink[d < 3] = np.minimum(ink[d < 3], [99, 22, 16])
    # Trace the two creases through their over-centre foreshortening, then
    # let the original lines on C carry the remainder of the gesture.
    span = np.interp(t, [0, 0.37, 0.48, 0.59, 0.70, 0.77, 1], [0, 0, 8, 11, 7, 0, 0])
    if span:
        for j, bias in ((near, -1.2), (mid, -1.0)):
            local = Y - np.interp(j, x, seam)
            stroke = (X - j - bias + 0.08 * local + 0.009 * local**2) / 2.2
            weight = np.clip(1.5 - stroke**2, 0, 1) * np.clip(1 - (local / span) ** 2, 0, 1)
            ink = np.minimum(ink, np.uint8(ink * (1 - weight[..., None]) + [104, 22, 18] * weight[..., None]))
    # Red reflected light on the turning ridge (the two skins never crossfade).
    # Rise separately over the three knuckles, preserving the inter-digital ink.
    bulb = Spline(
        [100, 165, 209, 248, near, mid - 14, mid, right, 398],
        [0, 0.04, 0.49, 0.98, 0.41, 0.97, 0.46, 0.7, 0.7],
    )(x)
    ridge = np.array([146, 32, 23]) + bulb[:, None] * [58, 30, 24]
    pressure = np.clip(np.sin(np.pi * show) * 4, 0, 1)
    stamp = np.clip((ink[:, :, 0].astype(np.float32) - 103) / 50, 0, 1)
    strength = pressure * stamp * np.exp(-(((Y - seam) / 16) ** 2))
    ink = np.uint8(ink + (ridge - ink) * strength[..., None])
    return ink, np.uint8(np.clip(d + 1, 0, 1) * 255)


@lru_cache(3)
def _draw(t):
    rgb, a = _arm(t)
    foot, n = _toes(t)
    m = a[_TOES]
    weight = np.where(n == 0, 1.0, m.astype(np.float32) / 255)
    rgb[_TOES] = cv.blendLinear(rgb[_TOES], foot, weight, 1 - weight)
    a[_TOES] = cv.max(m, n)
    # The outstretched forearm bends in the scene. Lead with the toe ridge,
    # leaving the shoulder and heel pinned rather than shearing the sole to a point.
    if t > 0.42:
        twist = np.interp(t,[.42,.53,.65,.78,1],[0,.17,.72,.97,1])
        arch = Spline([80,165,220,259,298,321,353,387,440,455],
                      [0,0,8,33,43,33,10,0,0,0])(_ROW[:,0])
        bulge = np.exp(-((_ROW-391)/31)**2)*np.clip((_COL-253)/75,0,1)
        u = _COL - twist * (arch[:,None] * np.clip((_COL-73)/124,0,1) + 9 * bulge)
        rgb = _map(rgb,u-4,_ROW-80)
        a = _map(a,u-4,_ROW-80)
    # At grazing angles opposing antialiased edges can meet diagonally.
    closed = cv.morphologyEx(a, cv.MORPH_CLOSE, cv.getStructuringElement(cv.MORPH_ELLIPSE, (5, 5)))
    rgb[(a == 0) & (closed > 0)] = [101, 24, 17]
    out = np.zeros((512, 512, 4), np.uint8)
    out[80:456, 4:392, :3] = rgb
    out[80:456, 4:392, 3] = closed
    return Image.fromarray(out)


def paw(roll):
    """Right-of-frame foreleg on transparent 512², 0 planted to 1 pads up.

    Pin (256, 450) maps to (1100, 1041) on C and (602, 767) on stand.
    Use 0–0.32 to walk without exposing pads; translate the pin to lift the leg.
    """
    return _draw(float(np.clip(roll, 0, 1))).copy()


if __name__ == "__main__":
    for r in np.linspace(0, 1, 101):
        plate = paw(r)
        assert plate.size == (512, 512) and plate.mode == "RGBA"
        alpha = np.asarray(plate)[:, :, 3]
        assert alpha[450, 256] == 255 and not alpha[451:].any(), r
        for region in (alpha > 0, alpha == 0):
            assert cv.connectedComponents(region.astype(np.uint8), connectivity=4)[0] == 2, r
