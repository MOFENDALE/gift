"""六场共用的脚印、肩胯、提结和挂饰。屏幕锁足，落地和呼吸分开计时。"""

import json
import sys
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.interpolate import PchipInterpolator

import acts

ROOT = Path(__file__).resolve().parent
sys.path.insert(1, str(ROOT.parent / "v60/motion"))
import atelier60  # isort: skip
import head56, catalog  # isort: skip

C = np.array([640.0, 360.0])
CAST = {
    id: getattr(acts, id.upper()) for id in atelier60.IDS if hasattr(acts, id.upper())
}
PLANKS = {
    100: ((435, 519), (564, 519), (395, 541), (520, 541)),
    157: ((702, 455), (822, 455), (652, 477), (781, 477)),
}


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(keys):
    rows = np.array(keys, float)
    return PchipInterpolator(rows[:, 0], rows[:, 1:], axis=0)


def bell(t, center, a, hold, b):
    return ease(t, center - a, center) * (1 - ease(t, center + hold, center + hold + b))


def natural(body, i):
    x, y, s, d, *_ = body
    k = min(d, 1.0)
    x += s * (
        [39, 103, -151, -86][i] * (1 - k)
        + [101, 81, -21, -8][i] * k
        - (117 + 127 * k + 52 * max(0, d - 1) if i % 2 == 0 else 0) * k
    )
    y -= s * ((64, 8, 33, 0)[i] * (1 - k) + (43, 41, 6, 0)[i] * k)
    return np.array([x, y])


@lru_cache(None)
def build(id):
    a = CAST[id]
    n = a["n"]
    body = path(a["body"])(np.arange(n))
    face = path(a["face"])(np.arange(n))
    sched = [[] for _ in range(4)]
    for first, order, g, duration, height in a["walk"]:
        for j, c in enumerate(order):
            t = first + g * j
            sched[int(c)].append((t, t + duration, "step", None, height))
    for i, t, b, kind, x, y, *h in a["extra"]:
        sched[i].append((t, b, kind, (x, y), h[0] if h else 0))
    for kick, moves, h in a["air"]:
        ledge = PLANKS.get(min(b for _, t, b in moves)) if id == "jade" else None
        for i, t, b in moves:
            sched[i].append((t, b, "air", ledge[i] if ledge else None, h))
    # Each line is the entire support history of a foot. The next landing
    # anticipates the middle of the next bearing interval, never the head.
    soles = np.zeros((n, 4, 8))
    prints = []
    beat = np.zeros((n, 2))
    for i, steps in enumerate(sched):
        steps.sort()
        last = 0
        anchor = natural(body[0], i)
        soles[:, i, :2] = anchor
        for j, (t, b, kind, target, h) in enumerate(steps):
            assert last <= t < b < n, (id, i, t, b, last)
            end = steps[j + 1][0] if j + 1 < len(steps) else n - 1
            stop = min(end, b + 18)
            dest = natural(body[(b + stop) // 2], i)
            if kind == "probe":
                peak = np.array(target)
            elif target:
                dest = np.array(target, float)
            if kind == "air" and not target:
                dest = natural(body[b], i)
            if id == "black" and b <= 82 and i == 1:
                dest[0] = min(dest[0], 697)
            prints.append((b, *dest, i))
            soles[b:, i, :2] = dest
            for f in range(max(t - 4, 0), min(n, b + 5)):
                row = soles[f, i]
                u = (f - t) / (b - t)
                row[4] = max(row[4], bell(f, t, 4, 0, 3))
                row[5] = max(row[5], bell(f, b, 1, 0, 4))
                if not 0 < u < 1:
                    continue
                q = ease(u, 0, 1)
                pt = anchor + (dest - anchor) * q
                arc = np.sin(np.pi * u)
                if kind == "probe":
                    arc = bell(u, 0.46, 0.46, 0.12, 0.42)
                    pt = pt * (1 - arc) + peak * arc
                    pt[0] -= 22 * np.sin(2 * np.pi * u) * arc
                    row[6] = 240
                else:
                    pt[1] -= arc * h
                    pt[0] += (-1 if i % 2 else 1) * arc * 13 * np.cos(np.pi * u)
                    if kind in ("air", "rear"):
                        row[6] = 310 if u < 0.34 else 320
                        if kind == "air" and i % 2:
                            pt[0] += body[f, 2] * 24 * arc
                row[:4] = [*pt, min(1, arc * 1.47), u]
            if kind == "air" and i % 2 == 0:
                soles[max(0, t - 4) : t + 2, i, 6] = 310
            if kind == "step":
                for f in range(max(0, t - 4), min(b + 8, n)):
                    u = (f - t) / (b - t)
                    beat[f, i % 2] += (
                        6 * bell(f, b + 2, 5, 0, 6)
                        - 5
                        * bell(f, t + (b - t) * 0.48, (b - t) * 0.53, 0, (b - t) * 0.58)
                    ) * min(1, h / 27)
            anchor = dest
            last = b
    data = []
    _, catch, drop, _ = a["beats"]
    for f, (bodyline, head) in enumerate(zip(body, face)):
        x, y, s, d, ha, sh, load, tail = bodyline
        k = min(d, 1.0)
        hip = np.array(
            [
                x - s * (117 + 127 * k + 52 * max(0, d - 1)),
                y + s * (-205 + ha + beat[f, 0]),
            ]
        )
        chest = np.array([x, y + s * (-193 + sh + beat[f, 1])])

        def world(pt, s=s):
            return (pt - C) / s + C

        eye = head[:7].copy()
        eye[:2] = world(eye[:2] + [0, s * (beat[max(f - 2, 0), 1] * 0.6)])
        lid = max(bell(f, *v) for v in a["lids"])
        fan = [body[max(0, f - delay), 7] for delay in (0, 2, 4, 7, 10)]
        p = SimpleNamespace(
            f=0,
            t=0,
            hip=world(hip),
            chest=world(chest),
            face=eye,
            turn=d,
            scale=s,
            lid=lid,
            ear=head[7],
            load=load,
            hem=1.4 * fan[2] + 0.2 * (sh - body[max(0, f - 4), 5]),
            wag=tail,
            fan=fan,
            mood="thanks" if f > drop else "blink",
            feet=[(world(v[:2]), v[2]) for v in soles[f]],
            phase=soles[f, :, 3],
            pressure=soles[f, :, 4:6],
            modes=soles[f, :, 6],
            grip=bell(f, catch + 3, 5, drop - catch - 4, 5),
        )
        data.append(p)
    return data, sorted(prints)


def pose(id, f):
    return build(id)[0][f]


def screen(p, v):
    return C + (v - C) * p.scale


def pin(id, f):
    p = pose(id, f)
    return screen(p, np.array(head56.bite(p)))


def info(id, f):
    p = pose(id, f)
    a = CAST[id]
    ap, catch, drop, op = a["beats"]
    x, y = screen(p, p.face[:2])
    w, r = p.face[2:4]
    rad = np.deg2rad(r)
    v = np.interp(w, [0, 1, 1.6, 2], [0, 52, 109, 139]) * p.scale
    release = pin(id, catch)
    knot = None
    scale = pose(id, min(drop, max(f, catch))).scale
    if ap <= f < catch:
        dt = catch - f
        swing = ease(f, ap, ap + 22)
        lean = {
            "red": 94,
            "pink": 122,
            "gold": 88,
            "white": 255,
            "black": 117,
            "jade": 151,
        }[id] * ease(dt, 0, {"black": 20, "white": 51, "jade": 28}.get(id, 38))
        knot = (
            release
            + [lean, 0]
            + np.array(
                [
                    np.sin(dt / 13) * 26 * ease(dt, 0, 25) + 10 * ease(dt, 0, 9),
                    -165 * (1 - swing) + 7 * np.sin(dt / 8) * ease(dt, 0, 17),
                ]
            )
        )
        if id == "white":
            # The bell swings away over the ridge before returning to the muzzle.
            knot[0] += 67 * bell(f, 173, 21, 8, 26)
        if id == "jade":
            knot[0] += 24 * bell(f, 161, 16, 14, 20)
    elif f >= catch:
        knot = pin(id, min(f, drop))
        if f > drop:
            # The toe of the envelope touches down, then the folded paper settles
            # on the paving. The gripping loop has no vertical freedom after that.
            knot[0] += ease(f, drop, drop + 17) * (939 - knot[0])
            knot[1] += ease(f, drop, drop + 17) * (580 - knot[1])
    return {
        "n": a["n"],
        "face": (x, y, w, r),
        "nose": (x + v * np.cos(rad), y + v * np.sin(rad) + 7 * p.scale),
        "feet": [(*screen(p, pt), h) for pt, h in p.feet],
        "knot": knot,
        "grip": p.grip,
        "catch": catch,
        "release": release,
        "drop": drop,
        "appear": ap,
        "scale": scale,
        "open": op,
        "prints": build(id)[1],
    }


def tracks(id):
    a = CAST[id]
    rows = []
    for f, p in enumerate(build(id)[0]):
        row = catalog.track("greet", p)
        # The brooch belongs to the mantle. Don't drag it through the chin
        # when the lion glances sideways. The letter hides the chest setting.
        t = min(1.0, p.turn)
        side = ease(t, 0.48, 0.93)
        cheek = ease(abs(p.face[2]), 0.20, 0.8)
        front = (1 - ease(t, 0.14, 0.42)) * (1 - cheek)
        show = max(side, front * (1 - p.grip))
        if t > 0.45:
            x, y = screen(p, p.hip + [14, -16])
        else:
            r = np.deg2rad(p.face[3])
            x, y = screen(p, p.face[:2] + [-140 * np.sin(r), 169])
        row[4][2] = [round(x), round(y), 0, round(0.82 * p.scale, 3), show]
        if id == "pink" and f < 46:
            for m in row[4]:
                m[4] = round(m[4] * ease(f, 31, 46), 2)
        rows.append(row)
    # Use the occlusion boundary on both sides of a turn. A partial ribbon
    # tucks in on its own side before disappearing behind the mane.
    for j in range(3):
        for order in (rows, reversed(rows)):
            previous = 1.0
            for row in order:
                m = row[4][j]
                previous = m[4] = round(min(previous + 0.21, m[4]), 2)
    return (
        dict(zip(["appear", "catch", "drop", "open"], a["beats"]))
        | {k: a[k] for k in ("n", "title", "keys")}
        # The carrier retracts after the knot comes free. Keep the courtyard
        # line connected through the last frame it touches the top of the film.
        | {
            "endLine": a["beats"][1]
            + {"red": 24, "black": 26, "gold": 26, "white": 25, "jade": 24, "pink": 25}[
                id
            ]
        }
        | {"track": rows}
    )


if __name__ == "__main__":
    shows = {}
    for id in CAST:
        frames, _ = build(id)
        bb = [info(id, i) for i in range(len(frames))]
        print(
            id,
            "release/drop",
            pin(id, bb[0]["catch"]),
            pin(id, bb[0]["drop"]),
            "air",
            sum(all(h for _, h in p.feet) for p in frames),
            "horn",
            round(min(v["face"][1] - p.scale * 259 for v, p in zip(bb, frames))),
        )
        shows[id] = tracks(id)
    if len(shows) == 6:
        (ROOT / "shows.js").write_text(
            "window.Shows61="
            + json.dumps(shows, ensure_ascii=False, separators=(",", ":"))
            + "\n",
            "utf8",
        )
