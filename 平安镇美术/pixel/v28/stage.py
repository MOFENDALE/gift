"""回灯渡 30fps。所有坐标均为原格；研究用片和正式演出分开。"""

import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "v27"))
from film import ball, ff, load, night, spot, sprite, table, tint
from film import scene as previous

sys.path.pop(0)


def crowd(work, f):
    m, k = [load(work / name, f) for name in ("mom", "kid")]
    g = load(work / "mom/grip", f) if f < 170 else Image.new("RGBA", m.size)
    for p in (k, m) if 185 <= f < 260 else (m, k):
        g.alpha_composite(p)
    return g


def encounter(work, f, plain=False, empty=False):
    frame = Image.new("RGB", (960, 540), "#3a3b50") if plain else night(f)
    if not empty:
        for key, radius in [("mom", 16), ("kid", 12)]:
            row = table(root / key / "exposure.csv")[f]
            for foot in ["near", "far"]:
                spot(
                    frame,
                    int(row[foot + "X"]) + 3,
                    int(row[foot + "Y"]) + 1,
                    radius,
                    float(row[foot + "Lift"]),
                )
        pair = crowd(work, f)
        rgb = pair.convert("RGB")
        if not plain:
            tint(rgb, 146, 235, 161, 204, (17, 8, 2))
        frame.paste(rgb, (0, 0), pair)
    folder = work / "lion/encounter"
    r = table(folder / "track.csv")[f]
    x, y = 678, 394
    lion = sprite(load(folder, f))
    s = lion.width / 192
    for foot, dy in [("near", 0), ("far", -9), ("hind", 0), ("back", -8)]:
        spot(frame, x + float(r[foot + "X"]) * s, y + dy * s, 18, float(r[foot + "Lift"]))
    frame.paste(lion, (x + round(float(r["root"]) * s) - 125, y - round(190 * s)), lion)
    dx = round(float(r["ballX"]) * s)
    by = y + round(float(r["ballY"]) * s)
    b = ball(round(dx * 0.25) % 28)
    spot(frame, x + dx, by + 17, 17)
    frame.paste(b, (x + dx - 19, by - 19), b)
    return frame


def compose(work, key, f):
    if key in ("bridge", "core", "plain", "pair"):
        p = encounter(work, f, key in ("pair", "plain"))
        return p.crop((108, 116, 556, 412)) if key == "pair" else p
    if key == "gate":
        scene = previous(work, "gate", f)
        # 只压门外的窗，恢复前景的原色手指与门棱。
        tint(scene, 518, 211, 49, 36, (-65, -43, -21))
        door = load(work / "elder", f)
        scene.paste(door, (0, 0), door)
        return scene
    p = load(work / key, f)
    if p.mode == "RGB":
        return p
    a = Image.new("RGB", p.size, "#35364a")
    if key == "wave":
        r = table(root / "wave/exposure.csv")[f]
        for side in ("near_", "far_"):
            spot(
                a,
                int(r[side + "ankleX"]) + 3,
                int(r[side + "footY"] or 254) + 1,
                16,
                0 if int(r[side + "plant"]) else 13,
            )
    if key == "walk":
        r = table(root / "mom/walk.csv")[f]
        for side in ("near", "far"):
            spot(
                a,
                243 + int(r[side + "X"]) - int(r["x"]),
                16 + int(r[side + "Y"]),
                16,
                int(r[side + "Lift"]),
            )
    a.paste(p, (0, 0), p)
    return a


def encode(work, key, n, render, scale=2):
    dst = work / (key + ".mp4")
    target = root / "film"
    target.mkdir(exist_ok=True)
    first = render(0)
    w, h = first.size
    assert first.mode == "RGB" and not w % 2 and not h % 2
    cmd = [
        ff,
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        f"{w}x{h}",
        "-pix_fmt",
        "rgb24",
        "-r",
        "30",
        "-i",
        "-",
        "-vf",
        f"scale=iw*{scale}:ih*{scale}:flags=neighbor",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "veryfast",
        "-crf",
        "14",
        "-g",
        "10",
        "-bf",
        "0",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(dst),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        try:
            for f in range(n):
                a = render(f) if f else first
                assert a.size == (w, h) and a.mode == "RGB"
                proc.stdin.write(a.tobytes())
        finally:
            proc.stdin.close()
    assert not proc.returncode
    info = subprocess.check_output([ff, "-v", "error", "-xerror", "-i", str(dst), "-f", "framemd5", "-"])
    assert sum(line.startswith(b"0,") for line in info.splitlines()) == n
    shutil.copyfile(dst, target / dst.name)
    print(key, n, w, h, dst.stat().st_size, flush=True)


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert work.is_dir() and not work.is_relative_to(root.parents[2])
    lengths = {"core": 150, "bridge": 360, "plain": 360, "pair": 150, "gate": 210, "wave": 150, "body": 576, "walk": 32}
    for key in sys.argv[2:]:
        n = lengths[key]
        assert n > 0
        encode(
            work,
            key,
            n,
            lambda f, key=key: compose(work, key, f),
            1 if key == "body" and load(work / key, 0).width >= 960 else 2,
        )
