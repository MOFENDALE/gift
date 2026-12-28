"""逐格检查固定地面和接片。--ink 另用金绣画笔抽查紧边与接口。"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import steps  # isort: skip
import drive  # isort: skip


def seam(p):
    """扣除整段位移，左转过正时按 stage.render 的脚序还原。"""
    feet = [xy for xy, _ in p.feet]
    if getattr(p, "sign", 1) < 0 and p.yaw == 0:
        feet = [[1280 - x, y] for x, y in feet[2:] + feet[:2]]
    return np.r_[
        np.ravel(feet), p.hip, p.chest, p.face, p.turn, p.load, p.hem, p.lid, p.ear
    ]


def check():
    reference = {"front": seam(drive.pose("watch", 0)), "stand": seam(drive.BASE)}
    total, contacts, drift, swing = 0, 0, 0, 0
    for key, (n, start, end) in steps.clips.items():
        ps = [steps.pose(key, i) for i in range(n)]
        sign = -1 if key in steps.LEFT else 1
        assert all(p.scale == 1 and p.dy == 0 and p.sign == sign for p in ps), key
        moving = key in ("walk", "passby", "run", "dash")
        distance = 96 if moving else 0
        dx = np.array([p.dx for p in ps])
        assert dx[0] == 0 and dx[-1] == distance and np.all(np.diff(dx) >= 0), key
        floor = np.stack([steps.project(p, p.floors) for p in ps])
        floor[:, :, 0] = 640 + sign * (floor[:, :, 0] - 640)
        y = np.array([[pt[1] for pt, _ in p.feet] for p in ps])
        lift = np.array([[z for _, z in p.feet] for p in ps])
        planted = lift == 0
        assert np.all(lift >= 0) and planted[[0, -1]].all(), key
        assert planted[:, ::2].any(1).all() and planted[:, 1::2].any(1).all(), key
        np.testing.assert_allclose([p.ground for p in ps], floor[:, :, 1])
        assert (y <= floor[:, :, 1]).all() and np.array_equal(
            y == floor[:, :, 1], planted
        ), key
        np.testing.assert_allclose(
            [[pt[0] for pt, _ in p.feet] for p in ps], [p.floors[:, 0] for p in ps]
        )
        changes = np.diff(floor, axis=0)[planted[:-1] & planted[1:]]
        peak = np.abs(changes).max()
        assert peak < 1e-9, (key, peak)
        drift = max(drift, peak)
        total += n
        contacts += int(planted.sum())
        for p, state in ((ps[0], start), (ps[-1], end)):
            assert not p.contact.any() and not any(p.phase), key
            state = {"east": "right", "west": "left"}.get(state, state)
            np.testing.assert_allclose(
                seam(p),
                reference.setdefault(state, seam(p)),
                rtol=0,
                atol=1e-9,
                err_msg=key,
            )
        if key in ("meet", "home"):
            continue
        centre = floor.mean(1)
        np.testing.assert_allclose(
            centre[[0, -1]], [[640, 604.5], [640 + sign * distance, 604.5]]
        )
        if moving:
            np.testing.assert_allclose(floor[-1], floor[0] + [sign * distance, 0])
            assert (sign * np.diff(centre[:, 0]) >= 0).all(), key
            assert min(p.face[2] for p in ps) <= 1.1, key
        elif key.startswith("glance"):
            assert planted.all() and min(p.face[2] for p in ps) < 1, key
        else:
            swing = max(swing, abs(centre[:, 0] - 640).max())
            assert swing < 15, (key, swing)
    print(
        f"{total} frames, {contacts} supports, max drift {drift:.3g}, pivot deviation {swing:.3f}"
    )


def ink():
    import shoot

    # 双向都试。走跑只允许从中心离开一步，或从外侧向中心返回。
    cues = {
        "right": (20, 26, 45, 54, 55),
        "center": (12, 14),
        "brake": (6, 7, 8, 19, 20),
        "walk": (2, 26, 50),
        "run": (7, 19, 29),
        "glanceR": (11, 24),
        "meet": (10,),
        "home": (47,),
    }
    images = {}
    fronts = {}
    for key, (n, start, end) in steps.clips.items():
        poses = shoot.poses(key)
        margin = np.full(4, np.inf)
        for f in (0, *cues[steps.LEFT.get(key, key)], n - 1):
            p = poses[f]
            rgba = shoot.actor(p)
            h, w = rgba.shape[:2]
            y, x = np.nonzero(rgba[:, :, 3] >= 96)
            lo, hi = {"east": (-96, 0), "west": (0, 96)}.get(end, (-96, 96))
            edge = (
                np.array([x.min(), w - 1 - x.max(), y.min(), h - 1 - y.max()])
                * 1280
                / w
            )
            margin = np.minimum(margin, edge + [lo, -hi, 0, 0])
            assert np.all(margin > 0), (key, f, margin)
            if f in (0, n - 1):
                state = start if f == 0 else end
                if state == "front":
                    # 无论从哪侧回正，虹膜边沿与颊花都应接同一张正脸。
                    for lion in shoot.IDS:
                        face = shoot.dress(rgba, p, lion, key)[22:420, 259:701, :3]
                        ref = fronts.setdefault(lion, face.astype(np.int16))
                        diff = np.max(np.abs(ref - face))
                        assert diff <= 5, (key, f, lion, diff)
                if p.dx:
                    # 96 单位正好是透明片的 72 像素。直接对齐实绘末格。
                    rgba = np.roll(rgba, -round(p.sign * p.dx * w / 1280), axis=1)
                    state = {"east": "right", "west": "left"}[state]
                err = np.abs(rgba.astype(np.int16) - images.setdefault(state, rgba))
                assert err.mean() < 0.01, (key, f, err.mean())
        print(key, "L R T B", margin.round(1), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ink", action="store_true")
    args = parser.parse_args()
    check()
    if args.ink:
        ink()
