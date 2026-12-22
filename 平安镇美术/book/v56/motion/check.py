"""Screen-space motion audit. Invoke once per version in a fresh process."""

import argparse
import csv
import json
import os
import subprocess
import sys
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

import cv2 as cv
import numpy as np

BOOK = Path(__file__).resolve().parents[2]
FEET = ("far_hind", "far_fore", "near_hind", "near_fore")
cv.setNumThreads(1)


def norm(x):
    return np.linalg.norm(x, axis=-1)


def peak(title, series, n=4):
    idx = np.argsort(-series)[:n]
    print(title, " ".join(f"F{i:03}={series[i]:.2f}" for i in idx))


def toe_overlap(body, p, img):
    # Visibility against the other foreleg only, before camera scale and chin.
    masks = []
    for i in (1, 3):
        img.fill(0)
        body.legs(img, p, i)
        masks.append(img[:, :, 0] > 40)
    far, near = masks
    far[: round(p.feet[1][0][1]) - 46] = False
    return np.sum(far & ~near), far.sum()


def phases(d):
    for start, end in (
        (302, 312),
        (313, 331),
        (332, 346),
        (483, 500),
        (501, 522),
        (523, 552),
    ):
        print(f"F{start:03}-{end:03}", end=" ")
        for k in ("mid_speed", "head_speed", "hook_speed", "tip_speed", "head_acc"):
            f = start + d[k][start : end + 1].argmax()
            print(f"{k} F{f:03}={d[k][f]:.2f}", end=" ")
        print()
    for k, order in (("mid_x", 1), ("mid_y", 2)):
        t = np.arange(21)
        pts = d[k][312:333]
        fit = np.polyval(np.polyfit(t, pts, order), t)
        print(k, "flight fit max residual", abs(fit - pts).max())
    f = np.nanargmin(d["far_toe_visible"] / d["far_toe_area"])
    print(
        f"least exposed far toe during bow F{f:03}",
        d["far_toe_visible"][f],
        "/",
        d["far_toe_area"][f],
    )


def coat(body, p):
    # Probe the renderer's inverse map instead of approximating the hem with p.hem.
    with patch.object(body.paint, "splat") as draw:
        body.trunk(None, p)
    _, tex, (x0, y0, x1, y1), uv = draw.call_args.args[:4]
    wanted = np.array([[118, 79], [182, 158], [345, 152], [153, 244]], float)
    assert np.all(
        tex[2 * wanted[:, 1].astype(int), 2 * wanted[:, 0].astype(int), 3] > 200
    )
    a, b = np.array([x0, y0])[:, None] + np.array([x1 - x0, y1 - y0])[:, None] * (
        wanted.T / [[476], [316]]
    )
    for _ in range(10):
        src = np.array(uv(a, b))
        error = src - wanted.T
        if norm(error.T).max() < 1e-5:
            return np.stack([a, b], axis=-1)
        du, dv = (np.array(uv(a + 0.01, b)) - src) / 0.01
        eu, ev = (np.array(uv(a, b + 0.01)) - src) / 0.01
        det = du * ev - dv * eu
        assert np.all(det > 0), ("fold", p.t, det)
        a -= (ev * error[0] - eu * error[1]) / det
        b -= (du * error[1] - dv * error[0]) / det
    raise ValueError(f"coat projection F{p.t}")


def tracks(root):
    sys.path.insert(0, str(root))
    import festival  # isort: skip
    import score  # isort: skip
    import tail

    if root.name == "v56":
        import letter56 as envelope
        from festival import body56 as body
        from festival import head56 as head
    else:
        import envelope

        from festival import body55 as body
        from festival import head55 as head
    poses = [festival.sight(f) for f in range(score.N)]
    assert len(poses) == 600
    img = np.zeros((720, 1280, 3), np.uint8)
    rows = []
    for f, p in enumerate(poses):
        assert p.t == f
        x, y, roll = head.anchor(p)
        spine = tail.spine(p)[:, :2]
        assert norm(spine[0] - p.hip - [-29, 22]) < 1e-6, f
        marks = {
            "hip": p.hip,
            "chest": p.chest,
            "mid": (p.hip + p.chest) / 2,
            "head": p.face[:2],
            "bite": head.bite(p),
            "hook": (x, y),
            "root": spine[0],
            "plume": spine[len(spine) // 2],
            "tip": spine[-1],
            **dict(zip(FEET, [pt for pt, _ in p.feet], strict=True)),
            **dict(zip(("cloud", "curl", "flap", "hem"), coat(body, p), strict=True)),
        }
        row = {
            "frame": f,
            "scale": p.scale,
            "yaw": p.face[2],
            "tilt": p.face[3],
            "roll": roll,
            "load": p.load,
        }
        for name, pt in marks.items():
            row[name + "_x"], row[name + "_y"] = score.screen(pt, p.scale)
        for name, (_, lift) in zip(FEET, p.feet, strict=True):
            row[name + "_down"] = int(lift == 0)
        row["far_toe_visible"], row["far_toe_area"] = (
            toe_overlap(body, p, img) if 486 <= f <= 549 else (np.nan, np.nan)
        )
        rows.append(row)
    d = {k: np.array([row[k] for row in rows]) for k in rows[0]}
    points = {}
    for k in marks:
        xy = points[k] = np.column_stack([d[k + "_x"], d[k + "_y"]])
        assert np.isfinite(xy).all(), k
        v = np.diff(xy, axis=0, prepend=xy[:1])
        a = np.diff(v, axis=0, append=v[-1:])
        a[0] = 0
        d[k + "_vx"], d[k + "_vy"] = v.T
        d[k + "_ax"], d[k + "_ay"] = a.T
        d[k + "_speed"], d[k + "_acc"] = norm(v), norm(a)
        peak(k + " speed", norm(v), 2)
        peak(k + " acc", norm(a), 2)
        if k in FEET:
            down = d[k + "_down"].astype(bool)
            drift = norm(v[1:])[down[:-1] & down[1:]].max()
            print(k, "max locked drift", drift)
            assert drift < 1e-6, k
    count = d["supports"] = sum(d[k + "_down"] for k in FEET)
    print("air", np.flatnonzero(count == 0))
    assert np.array_equal(np.flatnonzero(count == 0), np.arange(313, 332))
    d["fore_gap"] = norm(points["far_fore"] - points["near_fore"])
    print("bow min fore distance", d["fore_gap"][497:538].min())
    phases(d)
    # placement already includes the camera transform. Its local origin is (120,16).
    pins, bases, corners = [], [], []
    for f in range(160, score.N):
        pt, tilt, size, fold = envelope.placement(f)
        sn, cs = np.sin(np.radians(tilt)), np.cos(np.radians(tilt))
        pins.append(pt)
        base = pt + np.array([-sn, cs]) * 179 * size * fold
        bases.append(base)
        corners.append(base[1] + 106 * size * abs(sn))

    def series(values):
        return np.r_[np.full(160, np.nan), values]

    d["pin_x"], d["pin_y"] = map(series, np.array(pins).T)
    d["base_x"], d["base_y"] = map(series, np.array(bases).T)
    d["low_corner"] = series(corners)
    d["pin_gap"] = norm(points["bite"] - np.c_[d["pin_x"], d["pin_y"]])
    assert d["pin_gap"][322:479].max() < 1e-4
    print(
        "pin drift",
        d["pin_gap"][322:479].max(),
        "base travel after 478",
        np.ptp(d["base_x"][478:]),
    )
    if (root / "show.js").exists():
        lines = (root / "show.js").read_text("utf8").splitlines()
        for label, expected in (
            ("LionTracks.greet", np.column_stack([points["hook"], d["roll"]])),
            ("GreetScale", d["scale"]),
        ):
            line = next(l for l in lines if label in l)
            saved = json.loads(line.split("=", 1)[1].rstrip("; "))
            residual = np.abs(expected - saved).max()
            print(label, "max residual", residual)
            assert residual <= (0.000501 if "Tracks" in label else 0.000000501), label
    return d, points


def save(path, d):
    with path.open("w", encoding="utf8", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(d)
        writer.writerows(np.round(np.stack(list(d.values()), axis=1), 6))


def boundary(mask, prev):
    # Keep the detached letter too, so contact/split does not toggle its entire area.
    clean = cv.morphologyEx(
        mask, cv.MORPH_OPEN, cv.getStructuringElement(cv.MORPH_ELLIPSE, (7, 7))
    )
    contours = cv.findContours(clean, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)[0]
    c = np.concatenate([part for part in contours if cv.contourArea(part) > 100])
    x, y, w, h = cv.boundingRect(c)
    scale = 1280 / mask.shape[1]
    r = {
        "area": clean.sum() * scale**2,
        "left": x * scale,
        "top": y * scale,
        "right": (x + w) * scale,
        "bottom": (y + h) * scale,
        "edge99": 0,
        "edge_max": 0,
        "edge_x": 0,
        "edge_y": 0,
        "xor": 0,
    }
    if prev is not None:
        old, oc = prev

        # Distances to occupied pixels avoid false spikes where limbs come together.
        def outside(a, pts):
            # The letter enters at the top. Treat pixels beyond the frame as unknown.
            src = 1 - a
            src[0] = 0
            dist = cv.distanceTransform(src, cv.DIST_L2, 5)
            return dist[pts[:, 0, 1], pts[:, 0, 0]]

        values = np.r_[outside(old, c), outside(clean, oc)] * scale
        xx, yy = np.concatenate((c, oc))[values.argmax(), 0] * scale
        r.update(
            edge99=np.percentile(values, 99),
            edge_max=values.max(),
            edge_x=xx,
            edge_y=yy,
            xor=cv.countNonZero(old ^ clean) * scale**2,
        )
    return r, (clean, c)


def picture(path, alpha, points, out, lab):
    cap = cv.VideoCapture(str(path))
    assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 30, path
    stream = nullcontext()
    if alpha:
        cmd = [
            os.getenv("FFMPEG", "ffmpeg"),
            "-v",
            "error",
            "-nostdin",
            "-c:v",
            "libvpx-vp9",
            "-i",
            str(alpha),
            "-vf",
            "alphaextract,scale=960:540",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
        stream = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    rows = []
    prev = None
    last = None
    patches = {}
    sheets = []
    frames = [
        *range(46, 53),
        *range(56, 63),
        *range(100, 107),
        *range(199, 206),
        *range(319, 326),
        *range(532, 539),
    ]
    landmarks = ("tip", "cloud", "curl", "hem", "flap") + (
        () if lab else ("hook", "head")
    )
    with stream as proc:
        for f in range(len(points["head"])):
            ok, frame = cap.read()
            assert ok, f
            img = cv.resize(frame, (960, 540), interpolation=cv.INTER_AREA)
            if lab:
                img[500:] = img[0, 0]
            if proc:
                buf = proc.stdout.read(960 * 540)
                assert len(buf) == 960 * 540, f
                mask = np.uint8(np.frombuffer(buf, np.uint8).reshape(540, 960) > 180)
            else:
                # Exclude the low-chroma floor shadow and the lab's green foot dots.
                mask = cv.subtract(img[:, :, 2], img[:, :, 0]) > 57
                mask |= img[:, :, 2] < 173
                mask = np.uint8(mask & (img[:, :, 1] < img[:, :, 2]))
            row, prev = boundary(mask, prev)
            row["frame"] = f
            row["delta"] = 0 if last is None else cv.absdiff(img, last).mean()
            last = img
            gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
            for name in landmarks:
                center = points[name][f] * 0.75
                tile = cv.getRectSubPix(gray, (59, 59), tuple(center))
                drift = cost = 0.0
                if f:
                    base = patches[name][12:-12, 12:-12]
                    corr = cv.matchTemplate(tile, base, cv.TM_CCOEFF_NORMED)
                    _, best, _, loc = cv.minMaxLoc(corr)
                    cost = 1 - best
                    drift = norm(np.array(loc) - 12) / 0.75
                patches[name] = tile
                row[name + "_slip"] = drift
                row[name + "_loss"] = cost
            rows.append(row)
            if not lab and f in frames:
                patch = cv.getRectSubPix(
                    frame,
                    (180, 180),
                    tuple(points["hook"][f] * (frame.shape[1] / 1280)),
                )
                cv.drawMarker(patch, (90, 90), (30, 255, 90), cv.MARKER_CROSS, 10, 1)
                cv.putText(
                    patch, str(f), (4, 18), 0, 0.55, (100, 255, 100), 1, cv.LINE_AA
                )
                sheets.append(patch)
        assert not cap.read()[0]
        if proc:
            assert not proc.stdout.read(1) and proc.wait() == 0
    cap.release()
    if sheets:
        sheet = np.vstack(
            [np.hstack(sheets[i : i + 7]) for i in range(0, len(sheets), 7)]
        )
        cv.imencode(".jpg", sheet)[1].tofile(str(out / "hook.jpg"))
    d = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    d["area_delta"] = np.diff(d["area"], prepend=d["area"][0])
    for k in (
        "edge99",
        "edge_max",
        "xor",
        "area_delta",
        "delta",
        "tip_loss",
        "hook_loss",
        "hook_slip",
        "curl_loss",
    ):
        if k in d:
            peak(k, np.abs(d[k]), 6)
    save(out / ("lab.csv" if lab else "film.csv"), d)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=["v55", "v56"])
    parser.add_argument("out", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--film",
        type=Path,
        help="Optional warm-paper draft instead of the final MP4 + WebM",
    )
    mode.add_argument("--score-only", action="store_true")
    mode.add_argument(
        "--lab", type=Path, help="Headless body pass, mask the foot legend"
    )
    args = parser.parse_args()
    root = BOOK / args.version
    args.out.mkdir(parents=True, exist_ok=True)
    d, pts = tracks(root)
    save(args.out / "tracks.csv", d)
    if not args.score_only:
        picture(
            args.lab or args.film or root / "greet.mp4",
            None if args.film or args.lab else root / "mobile/greet.webm",
            pts,
            args.out,
            bool(args.lab),
        )


if __name__ == "__main__":
    main()
