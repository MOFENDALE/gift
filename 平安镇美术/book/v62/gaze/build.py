"""Extract the original iris ink, eye motion and local projections. Never re-encode a film."""

import argparse
import base64
import io
import json
import sys
from pathlib import Path
from types import FunctionType

import cv2 as cv
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
V61 = HERE.parents[1] / "v61"
sys.path.insert(0, str(V61.parent))
sys.path.insert(0, str(V61 / "daily"))
sys.path.insert(1, str(V61))
import draw  # isort: skip
import costume
import cuts
import doze
import doze_cuts
import face53
import front61
import head55
import knead
import knead_cuts
import listen
import listen_cuts
import rest58
import scent
from atelier60 import IDS, LIB, bake
from seams.eyes import daily
from v62.portrait import profile

cv.setNumThreads(1)
# Measured on the double-size paintings. The two small crescents under the
# brass nose bead need extra ink behind it when the far iris looks out.
RINGS = (
    "M39 76 C39 50 61 29 83 29 C106 29 124 50 124 83 C124 108 106 126 84 126 C59 126 39 107 39 76Z",
    "M20 76 C20 50 33 31 51 31 C69 31 81 54 81 79 C81 102 68 118 49 118 C32 118 20 99 20 76Z",
    "M41 80 C41 54 58 35 80 35 C103 35 114 56 114 82 C114 106 98 118 77 118 C58 118 41 104 41 80Z",
    "M26 79 C26 54 41 35 65 35 C88 35 101 55 101 79 C101 103 84 117 64 117 C42 117 26 103 26 79Z",
    "M33 65 C33 38 49 24 69 24 C91 24 105 45 105 79 C105 100 91 107 72 107 C48 107 33 91 33 65Z",
)
ORIGINS = np.array([eye[:2] for eye in face53.EYES] + [(500, 220)])


def b64(raw):
    return base64.b64encode(raw).decode("ascii")


def separate(rgb, a):
    # Only the two cool corneal highlights travel with the glass. The lower
    # gold specks belong to the iris painting and follow the pupil.
    y = np.arange(rgb.shape[0])[:, None]
    glints = (
        (rgb[:, :, 2] > 72)
        & (y > 70)
        & (y < 158)
        & (cv.erode(a, np.ones((13, 13), np.uint8)) > 200)
    )
    # Constrain the restore to the two islands inside the pupil. A warm edge
    # cut from the sclera is never a third glint.
    n, labels, stat, _ = cv.connectedComponentsWithStats(np.uint8(glints))
    islands = [
        j
        for j in range(1, n)
        if stat[j, cv.CC_STAT_AREA] > 80 and stat[j, cv.CC_STAT_TOP] < 130
    ]
    assert len(islands) == 2, stat
    mask = np.uint8(np.isin(labels, islands))
    under = cv.inpaint(
        rgb, cv.dilate(mask, np.ones((7, 7), np.uint8)), 5, cv.INPAINT_NS
    )
    value = under[:, :, 2].astype("f")
    alpha = np.clip((rgb[:, :, 2] - value) / np.maximum(1, 245 - value), 0, 1)
    light = np.zeros_like(rgb)
    light[:] = (255, 250, 247)
    return (under, a), (light, np.uint8(255 * alpha))


def tint(i, rgb, lion, lid):
    """Place a single eye under the daily camera at the artwork's native scale."""
    angle = (1, 1, 0, 0, 2)[i]
    p = rest58.resting("stand")
    p.face[:6] = 640, 360, angle, 0, 0, 0
    p.lid = lid
    p.scale = 2 / (0.75 * (0.91 if i == 4 else 0.86))
    x, y = ORIGINS[i] - ((475, 325), (417, 325), (498, 317))[(0, 0, 1, 1, 2)[i]]
    x, y = 480 + x * 2, 270 + y * 2
    rgba = np.zeros((540, 960, 4), np.uint8)
    tile = rgba[y : y + rgb.shape[0], x : x + rgb.shape[1]]
    tile[:, :, :3] = rgb
    tile[:, :, 3] = 255
    # The film already carries the enamel and brow. Disable stamping on
    # this local brush only. The open and shaded iris use different inks.
    paint = costume.paint
    palette = FunctionType(
        paint.__code__,
        dict(paint.__globals__, stamp=lambda *a, **kw: None, plate=lambda *a: None),
    )
    daily(rgba, p, lion, "idle", palette)
    return tile[:, :, :3].copy()


def atlas():
    tiles = np.zeros((2 * len(IDS) * 144, 5 * 144, 4), np.uint8)
    for i, ring in enumerate(RINGS):
        if i == 4:
            rgb = head55.side_plate()[440:680, 1000:1240, :3].copy()
        else:
            rgb = face53.eye_layers(i)[0].copy()
        if i == 1:
            rgb[119:201, 38:53] = rgb[119:201, 53:54]
        mask = face53.desk(np.zeros_like(rgb))
        mask.paint(ring, "ffffff")
        a = np.asarray(mask.image)[:, :, 0]
        (under, a), light = separate(rgb, a)
        layers = [light, (under, a)]
        for lion in IDS[1:]:
            for lid in (0, 0.5):
                layers.append((tint(i, under, lion, lid), a))
        for row, (image, mask) in enumerate(layers):
            patch = Image.fromarray(np.dstack([image, mask]))
            # Match the sampling of the 960-pixel camera, including the soft rim.
            size = patch.width // 2, patch.height // 2
            patch = patch.resize(
                (round(size[0] * 0.72), round(size[1] * 0.72)), Image.Resampling.LANCZOS
            )
            patch = patch.resize(size, Image.Resampling.BICUBIC)
            y, x = row * 144, i * 144
            tiles[y : y + patch.height, x : x + patch.width] = np.asarray(patch)
    file = io.BytesIO()
    Image.fromarray(tiles).save(file, "WEBP", quality=92, method=6)
    return b64(file.getvalue())


def clips():
    # Pose is shared by all six for these shots. Only tap/gift are per animal.
    for key in [
        "idle",
        "quiet",
        "watch",
        "sniff",
        "petface",
        "pet",
        "stroke",
        "nuzzle",
        "peek",
        "settle",
        "rise",
        "sit",
        "up",
        "hello",
        "nose",
        "hop",
        "stretch",
        "wash",
        "yawn",
        "approach",
        "walk",
        "passby",
        "run",
        "dash",
    ]:
        source = [bake.pose(key, i) for i in range(LIB[key]["n"])]
        yield key, source
        for f in cuts.STOPS.get(key, []):
            name = ("exit" if key == "idle" else key) + str(f)
            yield name, [cuts.tween(source[f], source[0], j, key) for j in range(11)]
    for key in ("snuggle", "lieback", "siderub", "bellyup", "curlback", "bellyrub"):
        yield key, [bake.pose(key, i) for i in range(LIB[key]["n"])]
    for key, fn, stops, cut in (
        ("listen", listen.sequence, listen_cuts.STOPS, listen_cuts.sequence),
        ("knead", knead.sequence, knead_cuts.STEPS, knead_cuts.sequence),
        ("doze", doze.sequence, doze_cuts.STOPS, doze_cuts.release),
    ):
        poses = fn()
        yield key, poses
        for f in stops:
            yield key + str(f), cut(poses, f)
    yield "scent", scent.sequence()
    for lion in IDS:
        for key in ("tap", "gift"):
            yield lion + "/" + key, draw.sequence(lion, key)


def rows(key, poses):
    fields = []
    for p in poses:
        sign = getattr(p, "sign", 1)
        w, roll, x, y = p.face[2:6]
        # Side rolls always keep the same three-quarter view. Allow for
        # their 90-degree lean without losing precision on the small nods.
        tilt = (
            1.25
            if key
            in ("snuggle", "lieback", "siderub", "bellyup", "curlback", "bellyrub")
            else 5
        )
        lid = p.lid * 120
        if getattr(p, "mood", "blink") in ("pet", "thanks"):
            lid = -1 - lid
        row = [sign * w * 60, sign * roll * tilt, lid, sign * x * 96, y * 96]
        if key.startswith("listen"):
            row.extend(getattr(p, "focus", p.face[4:6]) * 96)
        if key in ("walk", "passby", "run", "dash", "approach"):
            row.append(p.scale * 120)
        fields.append(row)
    a = np.rint(fields)
    assert a.min() >= -128 and a.max() <= 127, key
    return b64(a.astype("i1").tobytes())


def affine(sheet, eye, h):
    """Fit only the inner globe, in the head's unrolled 1280-pixel coordinates."""
    y, x = np.mgrid[200:377:3, 237:705:3].astype("f")
    if sheet in ("front", "oblique"):
        u, v, field = front61.uv(x, y, h, 1, 0)
        delta = cv.remap(field, u / 4, v / 4, cv.INTER_CUBIC)
        k = -abs(h) if sheet == "front" else 1 - abs(h)
        a, b = u + delta[:, :, 0] * k, v + delta[:, :, 1] * k
        if sheet == "front":
            a -= 58
        elif h < 0:
            a = 950 - a
    else:
        j = 2 if eye == 4 else 0
        t = h - 1
        if 1.4 < h < 2:
            dx, dy = (x - 475) * 0.86 + 265, (y - 325) * 0.86 + 268
            # One tenth of yaw equals two grid steps in the V62 pose table.
            shift = cv.remap(
                profile.grid(round(20 * (h - 1.4))),
                (dx + 40) / 6,
                (dy + 40) / 6,
                cv.INTER_CUBIC,
            )
            u = x + shift[:, :, j] / 0.86
            v = y + shift[:, :, j + 1] / 0.86
            t = 1 if eye == 4 else 0.4
        else:
            u, v = x, y
        delta = cv.remap(head55.grid(t), u / 6, v / 6, cv.INTER_LINEAR)
        a, b = u + delta[:, :, j], v + delta[:, :, j + 1]
    ox, oy = ORIGINS[eye]
    centre = [(76, 76), (55, 76), (73, 75), (70, 75), (65, 67)][eye]
    inner = ((a - ox - centre[0]) / (28 if eye == 1 else 40)) ** 2 + (
        (b - oy - centre[1]) / 41
    ) ** 2 <= 1
    local = np.stack([a - ox, b - oy, np.ones_like(a)], axis=2)[inner]
    world = np.stack([x - 475, y - 325], axis=2)[inner] * 0.86
    transform = np.linalg.lstsq(local, world, rcond=None)[0]
    return np.round(transform.flatten().astype(float), 4).tolist()


def geometry():
    views = {}
    for side in (1, -1):
        for i, kind in enumerate(("oblique", "oblique", "front", "front")):
            interval = range(5, 11) if i < 2 else range(6)
            views[str((i + 1) * side)] = [
                affine(kind, i, side * n / 10) for n in interval
            ]
    for i in (0, 1, 4):
        interval = {0: range(10, 18), 1: range(10, 15), 4: range(16, 21)}[i]
        views[str(10 + i)] = [affine("side", i, n / 10) for n in interval]
    return views


def build():
    packed = {key: rows(key, seq) for key, seq in clips()}
    compact = {"ensure_ascii": False, "separators": (",", ":")}
    return (
        "  const lions = " + json.dumps(IDS, **compact) + "\n"
        "  const film = " + json.dumps(packed, indent=2).replace("\n", "\n  ") + "\n"
        "  const view = " + json.dumps(geometry(), **compact) + "\n"
        "  const texture = 'data:image/webp;base64," + atlas() + "'\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    dest = HERE / "gaze.js"
    code = dest.read_text("utf-8")
    start = code.index("\n", code.index("// @ink")) + 1
    end = code.index("  // @end")
    out = code[:start] + build() + code[end:]
    if args.check:
        assert out == code, "gaze.js requires a rebuild"
    else:
        dest.write_text(out, "utf-8", newline="\n")
    print("gaze.js", len(out.encode("utf-8")), "bytes")
