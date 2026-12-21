"""V5.4 纸面母版、双底透明移动片及梅扣轨迹。"""

import json
import os
import subprocess
import sys
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2 as cv
import numpy as np

BASE = Path(__file__).resolve().parent
sys.path.insert(1, str(BASE.parent / "v53"))
import movie  # isort: skip

import body53
import companions
import life
import tail

PAPER = (255, 248, 237)


def pose(name, f):
    p = movie.chase(f) if name == "chase" else life.pose(name, f)
    p.mood = "blink"
    if name == "pet":
        p.mood = "pet"
        p.lid = life.key(
            f, (5, 0), (10, 0.35), (14, 0.92), (17, 1), (69, 1), (74, 0.78), (80, 0)
        )[0]
        dx, dy, ear = life.key(
            f,
            (24, 0, 0, 0),
            (33, 2, -1, -3),
            (41, 0, 1, 0),
            (52, -2, 1, 2),
            (60, 0, 0, 0),
        )
        p.face[0:2] += [dx, dy]
        p.ear += ear
    if name == "gift" and f >= 84:
        p.mood = "thanks"
        p.lid = life.key(f, (84, 0), (88, 1), (97, 1), (104, 0))[0]
    if name == "chase" and 108 <= f <= 125:
        p.mood = "impact"
    return p


def returning(f):
    # Look at the plum knot, lean in, nod once then look back at the sender.
    p = pose("tap", f)
    dx, dy, angle, gx, gy, jaw, ear = life.key(
        f,
        (0, 0, 0, 0, 0, 0, 0.91, 0),
        (6, 0, 0, 0, -0.9, 0.64, 0.78, 5),
        (15, -10, 8, 3, -0.89, 0.96, 0.53, 3),
        (22, -12, 10, 4, -0.75, 0.88, 0.54, 0),
        (28, -8, 7, 1, 0, -0.26, 0.77, 3),
        (36, 3, -8, -5, 0.02, -0.22, 0.97, 6),
        (45, 8, 10, -3, 0, 0, 1, -4),
        (49, 9, 12, -3, 0, 0, 1, -6),
        (60, 6, -2, -2, 0.04, -0.11, 0.96, 2),
        (74, 0, 0, 0, 0, 0, 0.91, 0),
    )
    p.face[:] = (698 + dx, 301 + dy, 1, angle, gx, gy, jaw)
    p.ear = ear
    p.lid = life.key(f, (0, 0), (38, 0), (44, 1), (50, 1), (57, 0))[0]
    p.mood = "thanks"
    return p


def release(poses):
    # Independent seven-frame relaxations. The tuft lags the root.
    end = poses[69]
    for k in range(20, 61, 4):
        src = poses[k]
        for j in range(1, 8):
            p = pose("pet", 69)
            for key in ("face", "hip", "chest", "fan", "wag", "ear", "hem"):
                t = j / 7
                if key == "fan":
                    lag = np.linspace(0, 1.5, 5)
                    t = np.maximum(j - lag, 0) / (7 - lag)
                a, b = getattr(src, key), getattr(end, key)
                setattr(p, key, a + (b - a) * t * t * (3 - 2 * t))
            yield p
        assert np.allclose(companions.features(p), companions.features(end))


def scores(out):
    import greet

    clips = {
        name: [pose(name, i) for i in range(n)]
        for name, n in {**life.counts, "chase": 162}.items()
    }
    starts, bridge = companions.restarts(clips["idle"])
    for p in bridge:
        p.mood = "blink"
    assert len(bridge) == 203
    assert np.allclose(
        companions.features(clips["pet"][24]), companions.features(clips["pet"][60])
    )
    clips["return"] = [returning(i) for i in range(75)]
    clips["release"] = list(release(clips["pet"]))
    clips["greet"] = [greet.pose(i) for i in range(300)]

    def track(seq, fn=life.anchor):
        return np.round([fn(p) for p in seq], 3).tolist()

    tracks = {
        k: track(v, greet.anchor if k == "greet" else life.anchor)
        for k, v in clips.items()
        if k != "chase"
    }
    (out / "tracks.js").write_text(
        "".join(
            "window." + k + "=" + json.dumps(v, separators=(",", ":")) + ";\n"
            for k, v in [
                ("LionTracks", tracks),
                ("GreetScale", [round(p.scale, 5) for p in clips["greet"]]),
                ("LionBridge", {"starts": starts, "track": track(bridge)}),
            ]
        ),
        "utf8",
    )
    clips["bridge"] = bridge
    return clips


def layer(p, width, bg, face):
    img = np.full((width * 9 // 16, width, 3), bg, np.uint8)
    paint = movie.paint
    floor = getattr(p, "ground", (601, 600, 632, 645))
    paint.shadow(img, p.hip[0] + 142, 591, 356, 42, 0.14)
    for i, (pt, h) in enumerate(p.feet):
        paint.shadow(
            img,
            pt[0],
            floor[i] if h else pt[1],
            75 + h * 15,
            13 + 15 * h,
            0.37 * (1 - h * 0.87),
        )
    forward = 58 <= p.f <= 124
    if 54 <= p.f <= 126:
        end = tail.spine(p)[57:, :2]
        weight = np.clip((end[:, 1].max() - 526) / 108, 0, 1)
        paint.shadow(
            img, end[:, 0].mean(), 674, 93, 12 + 24 * (1 - weight), 0.24 * weight**2
        )
    if not forward:
        tail.brush(img, p)
    for i in range(3):
        body53.legs(img, p, i)
    if forward:
        tail.brush(img, p)
    body53.trunk(img, p)
    body53.legs(img, p, 3)
    face(img, p)
    s = getattr(p, "scale", 1)
    if s != 1:
        m = cv.getRotationMatrix2D((width / 2, img.shape[0] / 2), 0, s)
        img = cv.warpAffine(img, m, (width, img.shape[0]), borderValue=(bg,) * 3)
    return img


def render(p, face, width=1920):
    # The red channel of the paper is 255. Its difference from black gives transmittance.
    black = layer(p, width, 0, face)
    white = layer(p, width, 255, face)
    return composite(black, white)


def composite(black, white):
    inv = cv.subtract(cv.extractChannel(white, 0), cv.extractChannel(black, 0))
    paper = cv.add(
        black, cv.merge([cv.convertScaleAbs(inv, alpha=v / 255) for v in PAPER])
    )
    size = (960, 540)
    alpha = 255 - cv.resize(inv, size, interpolation=cv.INTER_AREA)
    premul = cv.resize(black, size, interpolation=cv.INTER_AREA)
    rgb = cv.divide(premul, cv.merge([alpha] * 3), scale=255)
    # Carry edge colour into empty pixels before 4:2:0 conversion.
    near = cv.dilate(alpha, None)
    band = (alpha < 4) & (near >= 4)
    rgb[band] = cv.dilate(rgb, None)[band]
    alpha[alpha < 4] = 0
    return paper, cv.merge([*cv.split(rgb), alpha])


def encoder(path, step=15, width=1920):
    mobile = path.suffix == ".webm"
    w = 960 if mobile else width
    opts = (
        [
            "libvpx-vp9",
            "-row-mt",
            "1",
            "-auto-alt-ref",
            "0",
            "-deadline",
            "good",
            "-cpu-used",
            "5",
            "-crf",
            "23",
            "-b:v",
            "0",
            "-pix_fmt",
            "yuva420p",
        ]
        if mobile
        else [
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "14",
            "-pix_fmt",
            "yuv420p",
            "-bf",
            "0",
            "-sc_threshold",
            "0",
            "-movflags",
            "+faststart",
        ]
    )
    return subprocess.Popen(
        [
            os.getenv("FFMPEG", "ffmpeg"),
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba" if mobile else "rgb24",
            "-s",
            f"{w}x{w * 9 // 16}",
            "-r",
            "30",
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            *opts,
            "-threads",
            "2",
            "-g",
            str(step),
            str(path),
        ],
        stdin=subprocess.PIPE,
    )


def bake(out, name, seq, face, cache=None):
    mobile = out / "mobile"
    mobile.mkdir(exist_ok=True)
    gop = 7 if name in ("bridge", "release") else 15
    if name == "chase":
        hd = encoder(out / "chase.mp4")
        try:
            for frame in stream(lambda p: layer(p, 1920, PAPER, face), seq):
                hd.stdin.write(frame)
        finally:
            hd.stdin.close()
            if hd.wait():
                raise RuntimeError(name)
        return

    def frame(i):
        if cache and seq[i].lid == 0:
            f = cache / f"{i}.npz"
            if f.is_file():
                with np.load(f) as data:
                    return cv.imdecode(data["paper"], -1), cv.imdecode(data["rgba"], -1)
        return render(seq[i], face)

    hd = encoder(out / (name + ".mp4"), gop)
    web = encoder(mobile / (name + ".webm"), gop)
    intro = encoder(mobile / "intro.webm") if name == "idle" else None
    try:
        for i, (paper, rgba) in enumerate(stream(frame, range(len(seq)))):
            hd.stdin.write(paper)
            web.stdin.write(rgba)
            if intro and i < 90:
                intro.stdin.write(rgba)
            if name in ("idle", "greet") and i == 0:
                from PIL import Image

                Image.fromarray(rgba).save(mobile / (name + ".webp"), quality=94)
            if i % 60 == 0:
                print(name, i, flush=True)
    finally:
        for proc in filter(None, (hd, web, intro)):
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(name)


def stream(fn, indices):
    q = deque()
    it = iter(indices)
    yield fn(next(it))
    with ThreadPoolExecutor(max_workers=3) as pool:
        for i in it:
            q.append(pool.submit(fn, i))
            if len(q) >= 5:
                yield q.popleft().result()
        for task in q:
            yield task.result()


if __name__ == "__main__":
    out = Path(sys.argv[1])
    clips = scores(out)
    if sys.argv[2] == "--open":
        # Optional temporary cache for the unchanged, fully open idle poses.
        import face53

        cache = out / "open"
        cache.mkdir(exist_ok=True)

        def prepare(i):
            paper, rgba = render(clips["idle"][i], face53.face)
            np.savez(
                cache / f"{i}.npz",
                paper=cv.imencode(".png", paper)[1],
                rgba=cv.imencode(".png", rgba)[1],
            )
            return i

        for i in stream(
            prepare, [i for i, p in enumerate(clips["idle"]) if p.lid == 0]
        ):
            if i % 60 == 0:
                print(i, flush=True)
    else:
        import eyes

        for name in sys.argv[2:]:
            bake(
                out,
                name,
                clips[name],
                eyes.face,
                out / "open" if name == "idle" else None,
            )
