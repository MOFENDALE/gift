"""Walk and run on the original four V5.8 tracks. Paint both mattes once per pose."""

import argparse
import sys
from pathlib import Path
from types import FunctionType, SimpleNamespace

import av
import cv2 as cv
import numpy as np
from encode import encode
from scipy.ndimage import gaussian_filter1d

sys.path.insert(1, str(Path(__file__).resolve().parents[2] / "v60/motion"))
sys.path.insert(2, str(Path(__file__).resolve().parents[1]))
from atelier60 import IDS, LIB, catalog, read  # isort: skip
import drive  # isort: skip
import girth61  # isort: skip
import stage  # isort: skip
from costume import paint  # isort: skip
from driver import produce, tail  # isort: skip

KEYS = ("run", "dash", "walk", "passby")

# The original limb clocks, lighting on the return journey and the
# left/right ordering of the sleeve and cheek stay intact.
front = FunctionType(
    stage.front.__code__,
    dict(stage.front.__globals__, body56=SimpleNamespace(trunk=girth61.trunk)),
)


def lined_front(img, p, head):
    # Under the ear and the shoulder, before the camera turn and both mattes.
    # Draw the fold back into the sleeve for the unmodified arrival poses.
    if p.collar:
        roll = np.deg2rad(p.face[3])
        cheek = p.face[:2] + [-88 * np.cos(roll), 32 - 88 * np.sin(roll)]
        root = p.chest + [-10, -112]
        anchor = 0.65 * root + 0.35 * (cheek - [31, 0])
        anchor += (1 - p.collar) * np.array([31, 36])

        def tuft(color, *points):
            xy = np.rint((anchor + points) * (img.shape[1] / 1280) * 16)
            cv.fillPoly(img, [xy.astype(np.int32)], color, lineType=cv.LINE_AA, shift=4)

        tuft((74, 20, 24), (-32, 4), (-5, 0), (10, -1), (40, -8), (73, 53), (16, 65))
        tuft((119, 28, 27), (-24, 6), (-2, 3), (13, 2), (48, 49), (28, 36), (36, 51))
        tuft((152, 40, 29), (-18, 8), (4, 6), (22, 24), (7, 14), (26, 35))
    front(img, p, head)


render = FunctionType(
    stage.render.__code__,
    dict(stage.render.__globals__, front=lined_front),
    argdefs=stage.render.__defaults__,
)


def sequence(key):
    n = LIB[key]["n"]
    poses = [drive.pose(key, f) for f in range(n)]
    girth61.prepare("red", poses, 1)
    # drive.project is in the local direction of travel for both cameras.
    # Include the crossing of the courtyard, not just the small hip bob.
    hip = np.array([drive.project(p, p.hip) for p in poses])
    speed = np.gradient(gaussian_filter1d(hip, 1.4, axis=0, mode="nearest"), axis=0)
    force = np.tanh((0.38 * speed[:, 0] - speed[:, 1]) / 5.5)
    t = np.arange(n)[:, None] - [0, 1, 2, 3, 5]
    drag = force[np.maximum(t, 0)] - 0.8 * force[np.maximum(t - 5, 0)]
    push = gaussian_filter1d(drag, 1.2, axis=0, mode="nearest")
    for f, p in enumerate(poses):
        edge = min(f, n - 1 - f)
        p.collar = float(drive.ease(edge / 5))
        p.flow_gain = float(drive.ease(edge / 9))
        if p.flow_gain:
            p.fan += p.flow_gain * push[f] * [0.19, 0.29, 0.31, 0.43, 0.55]
            p.wag -= 0.78 * p.flow_gain * push[f, 2]
            # The tip catches up after the hips have stopped travelling.
            p.fan += drive.bell(f, n - 10, n - 5, n - 1) * np.array(
                [0, 0, 0.02, 0.08, 0.18]
            )
    return poses


def base(p):
    black, white = (render(p, 1280, bg) for bg in (0, 255))
    return produce.composite(black, white)[1]


def dress(lion, key, p, rgba):
    # The costume painter works in-place. Never tint another lion's source.
    return rgba if lion == "red" else paint(rgba.copy(), p, lion, key)


def build(out, key):
    poses = sequence(key)
    assert [catalog.track(key, p) for p in poses] == LIB[key]["track"]
    # At most 82 raw frames (162 MiB). Only one VP9 encoder is live at a time.
    bases = [base(p) for p in poses]
    for lion in IDS:
        path = out / lion / (key + ".webm")
        frames = (dress(lion, key, p, a) for p, a in zip(poses, bases, strict=True))
        encode(path, frames, 17 if lion == "jade" else 23)
        print(lion, key, len(poses), path.stat().st_size, flush=True)


def check_motion(key, poses):
    assert [catalog.track(key, p) for p in poses] == LIB[key]["track"]
    planted = {}
    peak = 0
    for f, p in enumerate(poses):
        old = drive.pose(key, f)
        assert np.array_equal(p.face, old.face) and p.ear == old.ear
        current = {}
        for i, ((xy, lift), (ref, height)) in enumerate(
            zip(p.feet, old.feet, strict=True)
        ):
            assert np.array_equal(xy, ref) and lift == height
            if not lift:
                current[i] = drive.project(p, xy)
                if i in planted:
                    peak = max(peak, np.linalg.norm(current[i] - planted[i]))
        planted = current
    assert peak < 1e-6, (key, peak)
    chain = np.stack([tail.spine(p) for p in poses])
    assert np.allclose(chain[:, 0, :2], [p.hip + [-29, 22] for p in poses])
    assert np.allclose(
        np.linalg.norm(np.diff(chain, axis=1), axis=2), tail.LENGTH / len(tail.T)
    )
    tip = chain[:, -1, :2] - chain[:, 0, :2]
    step = np.linalg.norm(np.diff(tip, axis=0), axis=1).max()
    assert step < 24, (key, step)
    print(
        key,
        "support drift / tip travel xy / peak step",
        peak,
        np.ptp(tip, axis=0),
        step,
    )

    # Compare the two physical seams before compression, including the left lighting.
    before, after = ("turn", "halt") if key in drive.LEFT else ("right", "brake")
    for p, adjacent in (
        (poses[0], drive.pose(before, LIB[before]["n"] - 1)),
        (poses[-1], drive.pose(after, 0)),
    ):
        assert p.flow_gain == 0
        for bg in (0, 255):
            assert np.array_equal(
                render(p, 1280, bg), stage.render(adjacent, 1280, bg)
            ), (key, bg, "join")


def check_collar(alpha, p, path, f):
    # A low-alpha island under the ear is a hole, even on matching paper.
    # Also catch an open slit reaching the centre from the outer silhouette.
    x, y = np.rint(drive.project(p, p.chest) * 0.75).astype(int)
    if p.sign < 0:
        x = 959 - x
    window = alpha[y - 105 : y - 21, x - 54 : x + 54]
    _, _, stats, _ = cv.connectedComponentsWithStats(np.uint8(window < 80))
    for a, b, w, h, size in stats[1:]:
        assert not (a > 0 and b > 0 and a + w < 108 and b + h < 84), (
            path,
            f,
            "collar hole",
            size,
        )
    assert window[45:64, 32:76].min() > 220, (path, f, "collar slit")


def check(out, key):
    poses = sequence(key)
    check_motion(key, poses)
    n = len(poses)
    cues = (8, 24, 39) if n == 45 else (22, 52, 71)
    refs = {f: base(poses[f]) for f in (0, *cues, n - 1)}
    for lion in IDS:
        path = out / lion / (key + ".webm")
        with av.open(path) as src:
            v = src.streams.video[0]
            assert len(src.streams) == 1 and v.name == "vp9" and v.average_rate == 30
            assert [i for i, p in enumerate(src.demux(v)) if p.is_keyframe] == list(
                range(0, n, 15)
            )
        prev = None
        worst = np.zeros(2)
        for f, (raw, p) in enumerate(zip(read(path), poses, strict=True)):
            assert (
                raw.width == 960
                and raw.height == 540
                and abs(raw.time * 30 - f) < 0.016
            )
            rgba = raw.to_ndarray(format="rgba")
            assert not np.array_equal(rgba, prev), (path, f, "duplicate")
            prev = rgba
            alpha = rgba[:, :, 3]
            assert max(alpha[[0, -1]].max(), alpha[:, [0, -1]].max()) <= 12
            assert np.sum(alpha > 224) > 65_000, (path, f, "empty")
            if p.collar == 1:
                check_collar(alpha, p, path, f)
            if f in refs:
                ref = dress(lion, key, p, refs[f])
                a = cv.absdiff(alpha, ref[:, :, 3]).mean()
                ink = ref[:, :, 3] > 224
                err = cv.absdiff(rgba[ink, :3], ref[ink, :3]).mean()
                assert a < 1 and err < 10, (path, f, a, err)
                worst = np.maximum(worst, [a, err])
        print(lion, key, n, "max alpha / ink mean error", worst, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not set(args.keys) <= set(KEYS):
        parser.error("Unknown gait")
    for key in args.keys or KEYS:
        (check if args.check else build)(args.out, key)
