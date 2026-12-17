"""One stage unit per character pixel. A single clock for both acting tests."""

import csv
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "v29"))
import shoot as s

sys.path.pop(0)

WINDOW = (192, 106, 768, 430)
NAMES = ("step", "lion", "invite")


def row(key, f):
    return s.table(
        ROOT
        / ("capture" if key == "volume" else "lion" if key == "nuzzle" else key)
        / (key + ".csv")
    )[f]


def raw(u, key, f):
    a = s.load(u / key, f)
    assert a.mode == "RGBA"
    return a


def stage(u, key, f, plain=True, log=None):
    animal = {"invite": "nuzzle", "lion": "lion"}.get(key)
    palm = "invitePalm" if key == "invite" else None
    return compose(u, f, plain, log, row, key, animal, palm)


def compose(u, f, plain, log, track, key, animal, hand, offset=0):
    bg = Image.new("RGB", (960, 540), "#303849") if plain else s.scenery(f + offset + 9)

    if not plain and hand:
        # Reframe the distant lantern for this take, without moving the ground or tracking the lion.
        bg.paste(bg.crop((96, 0, 960, 346)), (0, 0))

    def feet(side, radius, beast=False):
        for k in ("near", "far", "hind", "back") if beast else ("near", "far"):
            s.spot(
                bg,
                int(side[k + "X"]) + (0 if beast else 2),
                int(side[k + "Y"]) + int(not beast),
                radius,
                float(side[k + "Lift"]),
            )

    if key != "lion":
        feet(track(key, f), 10)
    if animal:
        r = track(animal, f)
        feet(r, 16, True)
        l = raw(u, animal, f)
        assert l.size == (192, 192)
        pix = np.asarray(l)[s.PARENT[:, None], s.PARENT]
        small = Image.fromarray(pix[::2, ::2])
        x, y = int(r["x"]) - 125, int(r["y"]) - 247
        bg.paste(small, (x, y), small)
    if key != "lion":
        actor = raw(u, key, f)
        bg.paste(actor, mask=actor)
    if hand:
        palm = raw(u, hand, f)
        box = x, y, x + 250, y + 250
        hit = (np.asarray(actor.crop(box))[:, :, 3] > 0) & (pix[::2, ::2, 3] > 0)
        skin = np.asarray(palm.crop(box))[:, :, 3] > 0
        n = int((hit & skin).sum())
        other = int((hit & ~skin).sum())
        tuft = 0
        if n:
            # Return two broken locks across the fingers. Work in a small patch at the old compositor's 2x resolution.
            cx, cy = int(r["cheekX"]), int(r["cheekY"])
            box = cx - 12, cy - 12, cx + 15, cy + 13
            patch = bg.crop(box).resize((54, 50), 0)
            local = {
                "x": x + 125 - box[0],
                "y": y + 247 - box[1],
                "cheekX": 12,
                "cheekY": 12,
            }
            window, tuft = s.fringe(patch, palm.crop(box), Image.fromarray(pix), local)
            assert window == n, (f, n, window)
            bg.paste(patch.resize((27, 25), 0), box)
        if log is not None:
            a = track(key, f)
            log.append(
                [
                    f,
                    a["wristX"],
                    a["wristY"],
                    a["elbowX"],
                    a["elbowY"],
                    a["shoulderX"],
                    a["shoulderY"],
                    r["cheekX"],
                    r["cheekY"],
                    n,
                    tuft,
                    other,
                ]
            )
            assert not other and (n > 0) == (90 <= f <= 146), (f, n, other)
    return bg


def compare(u, f, base):
    strip = Image.new("RGB", (768, 228), "#273145")
    d = ImageDraw.Draw(strip)
    for i, name in enumerate(["step", "volume"]):
        p = raw(u, name + ("Base" if base else ""), f).crop((198, 177, 582, 405))
        strip.paste(p, (384 * i, 0), p)
    d.line((0, 195, 767, 195), "#65738a")
    d.line((384, 0, 384, 227), "#59687b")
    return strip


def before(u):
    # V3.0 has no walk-to-wave take. Only that old panel has a cut at F066.
    old = ROOT.parent / "v30/film/play.mp4"
    night = ROOT / "film/night.mp4"
    rows = []
    for i, (a, b, x, y) in enumerate(
        [
            (170, 236, 64, 151),
            (32, 146, 64, 151),
            (265, 445, 384, 144),
            (309, 489, 352, 161),
        ]
    ):
        rows.append(
            f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,crop=1024:576:{2 * x}:{2 * y}[l{i}]"
        )
    for i, x in enumerate([0, 32, 60]):
        rows.append(
            f"[1:v]trim=start_frame={180 * i}:end_frame={180 * (i + 1)},setpts=PTS-STARTPTS,crop=1024:576:{2 * x}:26[r{i}]"
        )
    rows.extend(
        [
            "[l0][l1][l2][l3]concat=n=4:v=1:a=0[left]",
            "[r0][r1][r2]concat=n=3:v=1:a=0[right]",
            "[left][right]hstack=inputs=2,drawbox=x=1023:y=0:w=2:h=ih:c=black:t=fill",
        ]
    )
    dst = u / "before.mp4"
    subprocess.run(
        [
            s.prev.ff,
            "-y",
            "-v",
            "error",
            "-i",
            str(old),
            "-i",
            str(night),
            "-filter_complex",
            ";".join(rows),
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-preset",
            "fast",
            "-crf",
            "15",
            "-g",
            "10",
            "-bf",
            "0",
            "-movflags",
            "+faststart",
            str(dst),
        ],
        check=True,
    )
    info = subprocess.check_output(
        [s.prev.ff, "-v", "error", "-xerror", "-i", str(dst), "-f", "framemd5", "-"]
    )
    assert sum(line.startswith(b"0,") for line in info.splitlines()) == 540
    shutil.copyfile(dst, night.with_name(dst.name))


def export(u, key):
    if key == "before":
        return before(u)
    if key == "proof":
        board = Image.new("RGB", (3 * 896, 4 * 484), "#192232")
        d = ImageDraw.Draw(board)
        for i, f in enumerate([55, 61, 89, 90, 102, 108, 120, 134, 146, 147, 153, 165]):
            x, y = i % 3 * 896, i // 3 * 484
            img = stage(u, "invite", f)
            window = img.crop((308, 146, 752, 398))
            board.paste(window, (x, y))
            bw = Image.fromarray(
                np.where(
                    np.any(np.asarray(window) != [48, 56, 73], axis=2), 16, 216
                ).astype("uint8")
            )
            board.paste(bw, (x + 444, y))
            board.paste(
                img.crop((356, 240, 578, 295)).resize((888, 220), 0), (x, y + 252)
            )
            d.text((x + 6, y + 5), f"F{f:03}", fill="white")
        board.save(ROOT / "touch.png")
        return
    if key == "cover":
        stage(u, "invite", 136, False).crop(WINDOW).resize((1152, 648), 0).save(
            ROOT / "cover.png"
        )
        return
    n = 180
    log = []
    if key in ("routes", "body"):

        def render(f):
            return compare(u, f, key == "body")
    elif key == "close":

        def render(f):
            return (
                stage(u, "invite", f, log=log)
                .crop((338, 187, 610, 340))
                .resize((1088, 612), 0)
            )
    elif key in ("plain", "night"):
        n = 540

        def render(f):
            return stage(u, NAMES[f // 180], f % 180, key == "plain").crop(WINDOW)
    else:
        raise ValueError(key)
    s.prev.root = ROOT
    s.prev.encode(u, key, n, render, 1 if key == "close" else 2)
    if log:
        with (ROOT / "contact.csv").open("w", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(
                [
                    "frame",
                    "wristX",
                    "wristY",
                    "elbowX",
                    "elbowY",
                    "shoulderX",
                    "shoulderY",
                    "cheekX",
                    "cheekY",
                    "overlap",
                    "hair",
                    "other",
                ]
            )
            writer.writerows(log)


if __name__ == "__main__":
    u = Path(sys.argv[1]).resolve()
    assert u.is_dir() and not u.is_relative_to(ROOT.parents[2])
    for name in sys.argv[2:]:
        export(u, name)
