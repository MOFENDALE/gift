"""Five original deliveries. Keep the recorded steps, bell and latch in sync."""

import math

import numpy as np

from atelier60 import catalog  # isort: skip
import festival
from score import key

RETAKES = tuple(
    f
    for a, b in [(0, 52), (66, 107), (129, 195), (225, 319), (485, 598)]
    for f in range(a, b + 1)
)

TITLES = {
    "red": "金狮迎岁",
    "pink": "衔花报春",
    "black": "雷鼓开门",
    "gold": "三揖呈祥",
    "white": "踏雪听铃",
    "jade": "逐风衔翠",
}


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def bell(f, a, b, c):
    return ease((f - a) / (b - a)) * ease((c - f) / (c - b))


def paw(p, i, a, b, dx, dy, peak=0.5):
    """Additional step returning to the print. Never displace a supporting toe."""
    if not a < p.t < b:
        return
    xy, h = p.feet[i]
    assert h == 0, (i, p.t, h)
    t = (p.t - a) / (b - a)
    k = bell(t, 0, peak, 1)
    p.feet[i] = (
        xy + [dx * k, -dy * k],
        min(1.0, k * dy / 76 + 0.15 * math.sin(math.pi * t)),
    )
    p.phase[i] = t


def dip(p, amount, roll=0, reach=0, smile=False):
    """The chest folds before the muzzle settles. The hind feet take the weight."""
    p.chest += [reach * 0.45, amount * 0.55]
    p.hip += [-reach * 0.18, amount * 0.14]
    p.face[[0, 1, 3]] += (reach, amount, roll)
    p.ear -= amount * 0.16
    p.hem -= amount * 0.09
    p.load = np.clip(p.load + amount / 110, 0, 1)
    if smile:
        p.mood = "thanks"


def petals(p):
    f = p.t
    if f <= 52:
        # Watch one descending petal, try to cup it and smell it on the paw.
        p.face[:] = key(
            f,
            (0, *festival.sight(0).face),
            (5, 544, 293, 1.04, -9, 0.42, -0.91, 0.65),
            (13, 535, 278, 0.73, -14, 0.53, -0.42, 0.71),
            (19, 529, 306, 0.61, -7, 0.44, 0.30, 0.44),
            (28, 537, 377, 0.65, 12, 0.22, 0.96, 0.13),
            (32, 534, 368, 0.61, 14, 0.32, 0.65, 0.16),
            (38, 540, 325, 0.71, 5, 0.92, -0.45, 0.69),
            (46, 524, 319, 1.15, -7, 0.97, -0.76, 0.83),
            (52, *festival.sight(52).face),
        )
        paw(p, 3, 7, 27, 118, 119, 0.72)
        sniff = bell(f, 13, 29, 41)
        p.chest += [21 * sniff, 30 * sniff]
        p.hip[1] += 9 * sniff
        p.ear += 17 * bell(f, 3, 10, 16) - 10 * sniff
        p.lid = bell(f, 23, 29, 36)
        p.mood = "pet"
    if 132 < f < 193:
        # Catch the echo with the other forepaw, then open the chest on the gong.
        paw(p, 1, 165, 179, -39, 73)
        k = bell(f, 134, 150, 166)
        dip(p, 20 * k, -19 * k, -12 * k)
        p.face[3] += 18 * bell(f, 156, 166, 181)
        p.ear += 8 * bell(f, 175, 180, 190)
    if 224 < f < 261:
        k = bell(f, 225, 241, 255)
        p.feet[3][0][:] += (-12 * k, -18 * k)
        dip(p, -9 * k, -7 * k, -8 * k)
        p.face[6] -= 0.13 * k
    if f > 485:
        # A curtsy, a glance at the blossom, then an answering tilt.
        k = bell(f, 486, 515, 543)
        p.feet[3][0][0] -= 34 * bell(f, 498, 505, 514)
        p.feet[3][0][1] -= 40 * bell(f, 498, 506, 514)
        dip(p, -8 * k, -19 * k, -16 * k, True)
        paw(p, 1, 514, 527, -48, 42)
        p.face[3] += 11 * bell(f, 536, 556, 573) - 14 * bell(f, 564, 578, 598)
        p.face[4:6] += np.array([0.62, 0.28]) * bell(f, 568, 578, 597)
        p.ear += 14 * bell(f, 537, 547, 556)
        p.lid = max(p.lid, bell(f, 519, 523, 536))


def drums(p):
    f = p.t
    # Answer the call with alternating beats, shoulders driving the head.
    if f < 52:
        paw(p, 3, 2, 12, -25, 104)
        paw(p, 1, 12, 23, 18, 81)
        k = bell(f, 1, 9, 21)
        dip(p, -40 * k, 10 * k, -21 * k)
        p.face[6] += 0.32 * k
        for t, d in ((12, 1), (18, -1), (23, 1)):
            k = bell(f, t - 2, t + 1, t + 6)
            dip(p, 28 * k, d * 12 * k, 12 * k)
    if 130 < f < 192:
        k = bell(f, 132, 149, 165)
        p.feet[3][0][1] -= 46 * bell(f, 147, 156, 165)
        dip(p, 47 * k, 5 * k, -22 * k)
        p.face[3] += 14 * math.sin((f - 154) * 0.67) * bell(f, 153, 165, 180)
        p.ear += 16 * bell(f, 161, 165, 180)
    if 224 < f < 261:
        k = bell(f, 224, 236, 259)
        p.feet[3][0][:] += [-45 * k, -35 * k]
        dip(p, 18 * bell(f, 225, 247, 260), -9 * bell(f, 229, 239, 254))
    if f > 484:
        paw(p, 1, 521, 535, -24, 62)
        k = bell(f, 486, 506, 521)
        dip(p, -32 * k, 11 * k, -19 * k)
        p.feet[3][0][1] -= 66 * bell(f, 497, 507, 514)
        dip(p, 24 * bell(f, 510, 517, 522), -10 * bell(f, 499, 522, 542))
        for t, d in ((551, 1), (557, -1), (565, 1)):
            k = bell(f, t - 5, t, t + 7)
            dip(p, 22 * k, d * 12 * k, 11 * k)
            p.face[6] = min(1.0, p.face[6] + 0.26 * k)
        paw(p, 3, 560, 574, 17, 84)


def salute(p):
    f = p.t
    if f < 55:
        k = bell(f, 1, 24, 52)
        dip(p, 50 * k, -3 * k, 28 * k)
        p.face[3] *= 1 - 0.7 * k
        p.lid = max(p.lid, bell(f, 18, 25, 33))
        p.face[6] *= 1 - 0.46 * k
    if 128 < f < 196:
        k = bell(f, 132, 154, 176)
        dip(p, 35 * k, -7 * k, 23 * k)
        p.face[3] *= 1 - 0.8 * k
        p.ear -= 10 * k
        p.lid = max(p.lid, bell(f, 146, 154, 166))
    if 224 < f < 261:
        k = bell(f, 228, 245, 260)
        p.feet[3][0][:] += [-38 * k, -16 * k]
        dip(p, 18 * k, 6 * k, 18 * k)
    if f > 484:
        # Three greetings: acknowledge the guest, present the letter, see them off.
        for i, (a, b, c) in enumerate(
            ((486, 498, 508), (509, 525, 549), (553, 575, 595))
        ):
            k = bell(f, a, b, c)
            dip(p, (45, -7, 59)[i] * k, (-6, -10, 4)[i] * k, (22, -8, 27)[i] * k, True)
            p.face[6] *= 1 - 0.45 * k
            p.lid = max(p.lid, bell(f, a + 3, b, c - 4))
        paw(p, 1, 514, 526, -43, 52)
        paw(p, 3, 560, 574, -21, 61)


def snow(p):
    f = p.t
    if f < 49:
        # Hear a bell behind the wall before moving either foot.
        k = bell(f, 0, 18, 45)
        p.ear += 23 * bell(f, 0, 6, 15) - 16 * bell(f, 9, 18, 30)
        dip(p, -18 * k, 18 * k, -30 * k)
        p.face[4:6] += np.array([-0.8, -0.44]) * k
        paw(p, 3, 10, 27, -30, 85, 0.27)
    if 134 < f < 192:
        k = bell(f, 135, 155, 180)
        dip(p, -28 * k, 12 * k, 21 * k)
        p.lid *= 1 - k
        p.feet[3][0][:] += [0, -27 * bell(f, 147, 153, 165)]
        paw(p, 1, 166, 182, 31, 54)
    if 224 < f < 261:
        k = bell(f, 225, 239, 259)
        p.feet[3][0][:] += [-62 * k, -34 * k]
        dip(p, 17 * k, 15 * k, -6 * k)
    if f > 486:
        k = bell(f, 487, 509, 539)
        dip(p, -10 * k, 9 * k, 17 * k)
        p.ear += 20 * bell(f, 534, 544, 553)
        k = bell(f, 540, 562, 591)
        dip(p, 18 * k, -13 * k, -16 * k, True)
        p.face[4:6] += np.array([0.53, -0.7]) * k
        paw(p, 1, 550, 574, -72, 91, 0.4)
        dip(p, 18 * bell(f, 573, 583, 597))


def breeze(p):
    f = p.t
    if f < 53:
        # A glance to each side, a sideways pair of springy prints.
        for a, b, c, d in ((0, 10, 22, 1), (11, 25, 43, -1), (28, 41, 52, 1)):
            k = bell(f, a, b, c)
            dip(p, -22 * k, 11 * d * k, 33 * d * k)
            p.ear += d * 12 * k
        paw(p, 1, 4, 15, -35, 67)
        paw(p, 3, 15, 27, 65, 84)
        paw(p, 2, 21, 35, -33, 46)
    if 130 < f < 192:
        k = bell(f, 135, 147, 165)
        dip(p, 30 * k, -19 * k, 40 * k)
        paw(p, 1, 165, 178, 45, 79)
        paw(p, 2, 168, 179, -47, 57)
        dip(p, 3 * k, 15 * bell(f, 159, 171, 188))
    if 224 < f < 261:
        k = bell(f, 225, 243, 261)
        dip(p, -13 * k, 6 * k, 21 * k)
        p.feet[3][0][:] += [20 * k, -5 * k]
    if f > 486:
        k = bell(f, 490, 505, 523)
        dip(p, -25 * k, 13 * k, -42 * k)
        p.feet[3][0][0] -= 36 * bell(f, 497, 506, 514)
        dip(p, 7 * k, -13 * bell(f, 508, 525, 541), 8 * k)
        dip(p, 23 * bell(f, 548, 558, 572), 15 * bell(f, 538, 554, 575))
        paw(p, 3, 561, 574, 30, 76)
        paw(p, 1, 575, 588, -49, 42)


SCORES = {"pink": petals, "black": drums, "white": snow, "jade": breeze, "gold": salute}


def run_and_take(p, lion):
    """Let the different gaits follow the same drum. Only change airborne paws."""
    f = p.t
    if 65 <= f <= 108:
        # Reach of each advancing wrist and height of each rear hock.
        reach, front, hind, nod = {
            "pink": (19, 18, 27, -13),
            "black": (40, 45, 4, 22),
            "gold": (-14, -9, -12, 10),
            "white": (-15, 37, 25, -20),
            "jade": (43, 4, 35, -6),
        }[lion]
        amp = bell(f, 65, 86, 108)
        for i, (xy, h) in enumerate(p.feet):
            if h > 0:
                t = p.phase[i]
                xy[:] += (
                    amp
                    * h
                    * np.array(
                        [
                            reach * math.sin(math.pi * (t - 0.32)),
                            -(front if i % 2 else hind),
                        ]
                    )
                )
        k = amp * math.sin((f - 65) * math.pi / 9)
        dip(p, nod * k, 3 * k, reach * amp * 0.3)
        p.ear += 10 * k
    if not 262 < f < 321:
        return
    # Keep the distance to the knot until the final beat. The teeth and
    # hanging cord share one physical pin from the instant of contact.
    if lion == "pink":
        # Follow the scented petal, look back up, crouch with ears held high.
        k = bell(f, 263, 276, 289)
        dip(p, 25 * k, 14 * k, 35 * k)
        p.face[4:6] += np.array([-0.32, 1.32]) * k
        p.ear += 15 * bell(f, 272, 285, 300)
        p.face[3] -= 7 * bell(f, 287, 302, 317)
        paw(p, 3, 265, 277, 62, 62, 0.64)
    elif lion == "black":
        # Two checks of the shoulders, gather, then snap the chin up.
        for t in (270, 284):
            k = bell(f, t - 7, t, t + 5)
            dip(p, 44 * k, 7 * k, -16 * k)
            p.face[6] *= 1 - 0.61 * k
        paw(p, 3, 279, 292, -33, 96, 0.36)
        dip(p, -26 * bell(f, 298, 310, 318))
    elif lion == "gold":
        # Regard the seal before lowering the whole chest. Lift only once.
        k = bell(f, 264, 284, 301)
        dip(p, 33 * k, 6 * k, 40 * k)
        p.lid = max(p.lid, bell(f, 268, 277, 283))
        p.face[6] *= 1 - 0.55 * k
        p.ear -= 12 * bell(f, 282, 297, 313)
    elif lion == "white":
        # Listen for the falling chime, the far wrist hovering in anticipation.
        k = bell(f, 265, 280, 299)
        dip(p, -24 * k, -10 * k, -17 * k)
        p.ear += 21 * bell(f, 278, 286, 294)
        paw(p, 1, 280, 300, -47, 61, 0.28)
        p.face[3] += 11 * bell(f, 296, 308, 319)
    else:
        # A wind-up away from the knot then a sweep back into the jump.
        k = bell(f, 263, 279, 295)
        dip(p, 13 * k, 21 * k, -48 * k)
        p.face[2] -= 0.44 * k
        p.face[4] -= 1.13 * k
        paw(p, 3, 264, 279, -60, 86)
        dip(
            p,
            -11 * bell(f, 296, 305, 320),
            -4 * bell(f, 288, 299, 309),
            22 * bell(f, 293, 306, 317),
        )


def pose(lion, f):
    p = festival.sight(f)
    if lion != "red":
        SCORES[lion](p)
        run_and_take(p, lion)
        p.root[:] = p.hip + [-25, -12]
        if not 320 <= f <= 484:
            festival.tail55.setup(p)
        p.face[4:6] = np.clip(p.face[4:6], -1.0, 1.0)
        p.face[6] = float(np.clip(p.face[6], 0.0, 1.0))
    return p


def tracks(lion):
    return [catalog.track("greet", pose(lion, f)) for f in range(600)]


def test(lion):
    from head56 import bite
    from letter56 import placement
    from score import screen

    seq = [pose(lion, f) for f in range(600)]
    supports = np.array([[h == 0 for _, h in p.feet] for p in seq])
    axes = np.array([[screen(pt, p.scale) for pt, h in p.feet] for p in seq])
    locked = supports[:-1] & supports[1:]
    drift = np.linalg.norm(np.diff(axes, axis=0), axis=-1)[locked].max()
    assert drift < 1e-8, (lion, drift)
    assert np.array_equal(np.flatnonzero(~supports.any(1)), np.arange(313, 332))
    assert supports[124:305, ::2].any(1).all() and supports[343:, ::2].any(1).all()
    for f, p in enumerate(seq):
        if f not in RETAKES:
            src = festival.sight(f)
            for prop in ("face", "lid", "hip", "chest", "fan", "ear", "load", "hem"):
                assert np.allclose(getattr(p, prop), getattr(src, prop)), (f, prop)
            for a, b in zip(p.feet, src.feet):
                assert np.allclose(a[0], b[0]) and a[1] == b[1], (f, a, b)
        if 322 <= f <= 478:
            assert np.allclose(screen(bite(p), p.scale), placement(f)[0]), f
        assert np.isfinite(np.r_[p.hip, p.chest, p.face]).all()
    print(lion, "supports", supports.sum(), "drift", round(drift, 12), "catch 322-478")


if __name__ == "__main__":
    for name in SCORES:
        test(name)
