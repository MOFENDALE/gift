"""Decode each alpha WebM once. All differences refer to the frame entered, starting at F001."""

import argparse
import csv
import json
import zlib
from pathlib import Path

import av
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
THUMB = (320, 180)
CELLS = (32, 18)


def read(path, count):
    dec = av.CodecContext.create("libvpx-vp9", "r")
    dec.thread_count = 1
    n = 0
    with av.open(str(path)) as src:
        for packet in src.demux(video=0):
            for frame in dec.decode(packet):
                if frame.format.name != "yuva420p" or (frame.width, frame.height) != (
                    960,
                    540,
                ):
                    raise ValueError(
                        (path, frame.format.name, frame.width, frame.height)
                    )
                if abs(frame.time - n / 30) > 0.001:
                    raise ValueError((path, n, frame.time))
                yield frame.to_ndarray(format="rgba")
                n += 1
    if n != count:
        raise ValueError((path, n, count))


def thumb(rgba):
    # Filter the premultiplied pixels, never the invisible color behind alpha=0.
    return cv.resize(
        cv.cvtColor(rgba, cv.COLOR_RGBA2mRGBA), THUMB, interpolation=cv.INTER_AREA
    )


def peak(delta):
    cells = cv.resize(delta, CELLS, interpolation=cv.INTER_AREA)
    gray = np.max(cells, axis=2)
    _, value, _, (x, y) = cv.minMaxLoc(gray)
    return int(value), x * 30 + 15, y * 30 + 15


def mean(a):
    return round(cv.norm(a, cv.NORM_L1) / a.size, 5)


def difference(a, b):
    delta = cv.absdiff(a, b)
    return (mean(delta), *peak(delta))


def crest(values, start=1):
    i = start + int(np.argmax(values[start:]))
    return i, values[i]


def norm(v):
    return np.sqrt((v * v).sum(axis=-1))


def slot_change(x, y):
    # Hidden handles can legitimately move to the other side.
    d = norm(y[:, :2] - x[:, :2])
    w = np.minimum(x[:, 4], y[:, 4])
    return round(max(d * w), 3), round(max(abs(x[:, 4] - y[:, 4])), 3)


def scan(id_, key, spec, snapshots, reference):
    path = Path(spec["src"])
    n = spec["n"]
    track = spec["track"]
    if len(track) != n or n < 3:
        raise ValueError((path, n, len(track)))
    pts = np.array([r[:4] for r in track], float).reshape(-1, 2, 2)
    slots = np.array([r[4] for r in track], float)
    vel = np.diff(pts, axis=0, prepend=pts[:1])
    acc = np.diff(vel, axis=0, prepend=vel[:1])
    acc[1] = 0
    rows = []
    older = prev = oldmask = None
    targets = {0, n - 1, *spec.get("free", []), *spec.get("references", [])}
    if key == "pet" and n > 60:
        targets.update([24, 60])
    if key in ("idle", "intro"):
        targets.update(range(min(90, n)))
    for f, rgba in enumerate(read(path, n)):
        a = cv.extractChannel(rgba, 3)
        _, mask = cv.threshold(a, 127, 255, cv.THRESH_BINARY)
        x, y, w, h = cv.boundingRect(mask)
        if not w:
            raise ValueError((path, "empty", f))
        pic = thumb(rgba)
        iou = ""
        if reference is not None and key == "greet":
            if id_ == "red":
                reference[f] = np.packbits(mask)
            other = np.unpackbits(reference[f]).reshape(mask.shape)
            common = cv.countNonZero(cv.bitwise_and(mask, other))
            iou = round(common / cv.countNonZero(cv.bitwise_or(mask, other)), 7)
        if f in targets:
            snapshots[key, f] = pic
        if f:
            mad, local, lx, ly = difference(pic, prev)
            motion = cv.countNonZero(cv.absdiff(mask, oldmask))
            step, fade = slot_change(slots[f - 1], slots[f])
        else:
            mad = local = lx = ly = motion = step = fade = 0
        if f > 1:
            # A frame unlike both neighbours with similar neighbours is a flash candidate.
            gap = mean(cv.absdiff(pic, older))
            rows[-1]["return"] = round(0.5 * (rows[-1]["mad"] + mad - gap), 4)
            residual = cv.absdiff(prev, cv.addWeighted(pic, 0.5, older, 0.5, 0))
            rows[-1]["bend"] = mean(residual)
        rows.append(
            dict(
                lion=id_,
                key=key,
                f=f,
                mad=mad,
                local=local,
                x=lx,
                y=ly,
                mask_px=cv.countNonZero(mask),
                xor_px=motion,
                red_iou=iou,
                mask_crc=f"{zlib.crc32(mask):08x}",
                left=x,
                top=y,
                right=x + w - 1,
                bottom=y + h - 1,
                head_v=round(norm(vel[f, 0]), 3),
                head_a=round(norm(acc[f, 0]), 3),
                feet_v=round(norm(vel[f, 1]), 3),
                feet_a=round(norm(acc[f, 1]), 3),
                slot_v=step,
                slot_fade=fade,
                bend=0,
                **{"return": 0},
            )
        )
        older, prev, oldmask = prev, pic, mask
    diffs = [r["mad"] for r in rows]
    for i, r in enumerate(rows):
        neighbours = diffs[max(1, i - 4) : i] + diffs[i + 1 : i + 5]
        r["excess"] = round(max(0.0, r["mad"] - np.median(neighbours)), 4)
    summary = {"lion": id_, "key": key, "n": n}
    for field in (
        "mad",
        "excess",
        "local",
        "xor_px",
        "bend",
        "return",
        "head_v",
        "head_a",
        "feet_v",
        "feet_a",
        "slot_v",
        "slot_fade",
    ):
        j, value = crest([r[field] for r in rows])
        summary[field + "_f"], summary[field] = j, value
    return rows, summary


def joins(lion, films, snapshots):
    def pair(kind, k, f, other, g):
        d, peak_, x, y = difference(snapshots[k, f], snapshots[other, g])
        t1, t2 = films[k]["track"][f], films[other]["track"][g]
        step, fade = slot_change(np.array(t1[4], float), np.array(t2[4], float))
        return {
            "lion": lion,
            "kind": kind,
            "src": k,
            "f": f,
            "dst": other,
            "g": g,
            "mad": d,
            "local": peak_,
            "x": x,
            "y": y,
            "head": round(norm(np.subtract(t1[:2], t2[:2])), 2),
            "slot": step,
            "fade": fade,
        }

    if "idle" in films and "intro" in films:
        for f in range(films["intro"]["n"]):
            yield pair("prefix", "intro", f, "idle", f)
    if "pet" in films and films["pet"]["n"] > 60:
        yield pair("loop", "pet", 60, "pet", 24)
    # Every compatible seam. Includes possible responses even if the scheduler rarely uses them.
    for k, spec in films.items():
        if k in ("probe", "greet"):
            continue
        if "cut" in spec:
            source, trigger = spec["cut"]
            if source in films:
                yield pair("cut-in", source, trigger, k, 0)
                yield pair("cut-out", k, spec["n"] - 1, source, 0)
            if source == "idle" and "intro" in films and trigger < films["intro"]["n"]:
                yield pair("cut-in", "intro", trigger, k, 0)
        cuts = set(spec.get("free", []))
        if k == "intro" and "idle" in films:
            cuts = {f for f in films["idle"].get("free", []) if f < spec["n"]}
        for other, dst in films.items():
            if (
                "cut" in dst
                or other in ("probe", "greet", "intro")
                or spec["to"] != dst["from"]
            ):
                continue
            yield pair("end", k, spec["n"] - 1, other, 0)
            for f in sorted(cuts):
                yield pair("interrupt", k, f, other, 0)


def write(file, header, rows):
    writer = csv.DictWriter(file, list(rows[0]), lineterminator="\n")
    if header:
        writer.writeheader()
    writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("library", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--keys", nargs="+")
    p.add_argument("--lions", nargs="+")
    p.add_argument(
        "--update-shows",
        action="store_true",
        help="Replace audit/shows.csv only after all six final V61 greetings decode",
    )
    p.add_argument(
        "--same-show",
        action="store_true",
        help="V60 only: compare identical timestamps against red",
    )
    args = p.parse_args()
    lib = json.loads(args.library.read_text("utf8"))
    names = args.lions or list(lib)
    if args.update_shows and (
        args.keys != ["greet"]
        or args.lions
        or list(lib) != ["red", "black", "gold", "white", "jade", "pink"]
        or any("cues" not in shots["greet"] for shots in lib.values())
    ):
        p.error("--update-shows needs a full v61 list and --keys greet")
    reference = {} if args.same_show else None
    if args.same_show and (
        names[0] != "red" or len({lib[i]["greet"]["n"] for i in names}) != 1
    ):
        raise ValueError("greet needs red first and equal lengths")
    args.out.mkdir(exist_ok=True, parents=True)
    first = True
    seams = 0
    with (
        (args.out / "frames.csv").open("w", newline="") as frames,
        (args.out / "films.csv").open("w", newline="") as films,
        (args.out / "joins.csv").open("w", newline="") as edges,
    ):
        for lion in names:
            selected = {k: lib[lion][k] for k in args.keys or lib[lion]}
            snapshots = {}
            total = 0
            for k, spec in selected.items():
                rows, summary = scan(lion, k, spec, snapshots, reference)
                write(frames, first, rows)
                write(films, first, [summary])
                first = False
                total += len(rows)
            for row in joins(lion, selected, snapshots):
                if not seams:
                    writer = csv.DictWriter(edges, list(row))
                    writer.writeheader()
                writer.writerow(row)
                seams += 1
            frames.flush()
            films.flush()
            edges.flush()
            print(lion, len(selected), total, flush=True)
    print("pairs", seams)
    if args.update_shows:
        Path(__file__).with_name("shows.csv").write_bytes(
            (args.out / "films.csv").read_bytes()
        )


if __name__ == "__main__":
    main()
