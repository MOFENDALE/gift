"""撑起又趴下。金绣从 down 出发，前掌重新找支点，髋将起未起又歇下。"""

import argparse
import json
import sys
from copy import deepcopy
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "v61/daily"))
import doze  # isort: skip
import doze_cuts  # isort: skip
import relax  # isort: skip
import silk  # isort: skip
from atelier60 import LIB, catalog, read  # isort: skip
from chart import key  # isort: skip
from rest58 import resting  # isort: skip

N = 120
NAME = "hesitation"
CUTS = {21: 13, 50: 25}


def step(p, f):
    # 近前腕先收进肩下。放弃起身时向前摊开，弧低而长。
    if f <= 21 or f >= 84:
        return
    if f < 37:
        phase, start, end, height = (f - 21) / 16, 655, 597, 37
    elif f <= 66:
        p.feet[3][0][0] = 597
        return
    else:
        phase, start, end, height = (f - 66) / 18, 597, 655, 24
    lift = (4 * phase * (1 - phase)) ** 1.7
    u = phase**2 * (3 - 2 * phase)
    pos = np.array([start + (end - start) * u, p.ground[3] - height * lift])
    p.feet[3] = pos, lift
    p.phase[3] = phase


def plume(poses):
    # 卧姿仍让绣扣到尖端逐节反卷。将起时尾根另有一次较浅的弓起，
    # 传到中段时胸已接重，伏回则迟至肘弯后才松开。
    beats = ((9, 10, 17), (34, 17, 37), (51, 14, -14), (86, 17, 24))
    doze.bind(silk.prepare, _REST={NAME: beats})("red", NAME, poses)
    phase = np.arange(N)[:, None] - 10 * silk.T
    wave = key(
        phase,
        (0, 0),
        (16, 0),
        (23, -3),
        (36, 9),
        (47, 5),
        (56, -5),
        (72, -2),
        (85, 4),
        (99, -1.2),
        (108, 0),
        (119, 0),
    )[..., 0]
    angles = np.deg2rad(wave * np.sin(np.pi * silk.T))
    for p, a in zip(poses, angles, strict=True):
        if np.any(a):
            xy = p.silk[:, :2]
            x, y = np.diff(xy, axis=0).T
            c, s = np.cos(a), np.sin(a)
            xy[1:] = xy[0] + np.cumsum(np.stack((c * x - s * y, s * x + c * y), 1), 0)


def sequence():
    t = np.arange(N)
    # fmt: off
    # 髋、胸、压掌。收腕时胸朝远掌让，落稳后才向近掌送重量。
    back = key(t, (0,400,505,674,509,.85), (10,399,506,675,507,.81),
               (17,398,508,679,514,.96), (26,397,506,684,495,.71),
               (35,396,505,664,474,.64), (38,397,505,657,473,.73),
               (49,403,501,646,432,.36), (55,411,494,650,429,.34),
               (61,410,496,655,431,.39), (69,400,505,670,451,.58),
               (75,397,508,675,464,.6), (84,399,505,683,487,.76),
               (90,402,506,679,517,1), (96,401,505,673,510,.86),
               (109,398,504,670,506,.8), (119,400,505,674,509,.85))
    # 头心、倾角、颏绒受压量。眼神撤回后，鼻尖绕一个偏向近掌的弧才枕下。
    head = key(t, (0,754,438,4,1), (5,754,437,4,.98), (13,763,417,7,.47),
               (18,764,420,6,.52), (29,756,369,-1,0), (37,730,356,-6,0),
               (47,724,312,-8,0), (53,739,315,-5,0), (59,749,322,1,0),
               (65,746,346,7,0), (75,764,365,9,0), (83,770,386,5,.05),
               (89,749,423,.5,.45), (94,715,449,-5,1.2), (100,711,446,-6,1.13),
               (108,722,443,-3,1.06), (116,751,438,3.4,.99), (119,754,438,4,1))
    eyes = key(t, (0,0,0,0), (3,0,0,0), (8,.52,-.65,0), (19,.56,-.5,.02),
               (32,.35,-.29,0), (44,.44,-.38,0), (51,.47,-.41,0),
               (55,-.22,.35,0), (60,-.24,.5,.1), (64,-.2,.48,.88),
               (67,-.2,.42,.96), (73,-.11,.51,.16), (84,-.15,.47,.25),
               (90,-.23,.25,1), (102,0,0,1), (110,.09,.21,.45),
               (116,.03,.09,.05), (119,0,0,0))
    ear = key(t, (0,-6,-6), (5,10,-5), (9,5,4), (17,2,2), (30,8,3),
              (40,3,1), (48,6,4), (53,5,2), (58,-9,0), (64,-7,-6),
              (76,-3,-4), (95,-14,-10), (102,-11,-11), (112,-4,-7), (119,-6,-6))
    seal = key(t, (0,0), (14,.15), (21,.08), (39,0), (51,0),
               (64,.83), (73,.72), (89,1), (103,1), (117,.04), (119,0))[:,0]
    gain = key(t, (0,0), (19,1), (97,1), (119,0))[:,0]
    # fmt: on
    poses = []
    for f in t:
        p = resting("down")
        p.flow_gain, p.seal, p.far_ear = 0, 0, p.ear
        if 0 < f < N - 1:
            p.hip[:], p.chest[:], p.load = back[f, :2], back[f, 2:4], back[f, 4]
            p.root[:] = p.hip - (25, 12)
            x, y, angle, p.nest = head[f]
            p.face[:4] = x, y, 1, angle
            p.face[4], p.face[5], p.lid = eyes[f]
            p.ear, p.far_ear = ear[f]
            p.flow_gain, p.seal = gain[f], seal[f]
            step(p, f)
        poses.append(p)
    doze.draw.girth61.prepare("red", poses, 1)
    plume(poses)
    return poses


def release(source, at):
    """触摸时从主片原姿接走。先转眼循手，待近掌有了支点再把颊搁回去。"""
    end = CUTS[at] - 1
    down = source[0]
    t = np.arange(1, end)

    def path(values, *beats):
        # 从切口前一拍带入切向。末拍速度归零，随后可接轻蹭或留在垫上。
        rest = values(down)
        return key(
            t,
            (-1, *values(source[at - 1])),
            (0, *values(source[at])),
            *beats,
            (end, *rest),
            (end + 1, *rest),
        )

    def body(p):
        return *p.hip, *p.chest, p.load

    def head(p):
        return *p.face[:2], p.face[3], p.nest

    def look(p):
        return *p.face[4:6], p.lid, p.seal

    def ears(p):
        return p.ear, p.far_ear

    # fmt: off
    if at == 21:
        # 还未卸掌，胸先止住。颏尖顺着来势继续抬，再小幅偏转去迎手。
        back = path(body, (2,397,507,683,505,.81), (8,401,505,673,512,.91))
        skull = path(head, (1,762.8,408.4,4,.35), (3,761,405.5,3,.29),
                     (7,752,426,1,.67), (10,753,439,3,1.02))
        eyes = path(look, (3,.04,-.15,.02,.11), (6,-.12,.16,.09,.12))
        ear = path(ears, (2,6,2.5), (4,3,4), (9,-7,-4))
    else:
        # 已撑高。先向远掌送重，髋先伏，近趾摊稳后才压肘，脸晚两格贴掌。
        back = path(body, (2,406,499,648,430,.34), (7,403,503,662,447,.51),
                    (12,399,506,676,473,.63), (17,400,505,681,503,.81),
                    (19,401,505,679,512,.94))
        skull = path(head, (2,736,315,-5,0), (7,752,342,1,0),
                     (13,767,384,7,.05), (17,762,416,5,.39),
                     (21,752,439,3,1.02))
        eyes = path(look, (2,.23,-.25,0,.02), (6,-.16,.3,.05,.18),
                    (14,-.1,.22,.07,.17), (20,0,.07,.13,.09))
        ear = path(ears, (2,4,3), (6,-7,0), (10,-4,-5), (19,-9,-7))
    # fmt: on
    gain = path(lambda p: (p.flow_gain,), (end // 2, 1))
    poses = [deepcopy(source[at])]
    for i, f in enumerate(t):
        p = deepcopy(down)
        p.hip[:], p.chest[:], p.load = back[i, :2], back[i, 2:4], back[i, 4]
        p.root[:] = p.hip - (25, 12)
        p.face[0], p.face[1], p.face[3], p.nest = skull[i]
        p.face[4], p.face[5], p.lid, p.seal = eyes[i]
        p.ear, p.far_ear = ear[i]
        p.flow_gain = gain[i, 0]
        if at == 50:
            # 借主片摊掌弧。局部 F003 末撑，F017 再落，脚底不平移。
            step(p, 66 + 18 * np.clip((f - 3) / 14, 0, 1))
        poses.append(p)
    poses.append(deepcopy(down))
    doze.draw.girth61.prepare("red", deepcopy(source[at - 9 : at]) + poses, 1)
    poses[0].girth = source[at].girth.copy()
    return relax.prepare(source, at, poses)


def metadata(poses, name=NAME):
    obj = {
        "n": len(poses),
        "from": "down",
        "to": "down",
        "track": [catalog.track(NAME, p) for p in poses],
        "eyes": [
            [round(float(x), 4) for x in (*p.face[2:4], p.lid, *p.face[4:6])] + [1]
            for p in poses
        ],
        "title": "撑起又趴下" if name == NAME else name,
    }
    data = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    init = "window.Rest62=window.Rest62||{};\n" if name == NAME else ""
    return f"{init}window.Rest62.{name}={data};\n"


def check(poses):
    down = resting("down")
    for p in (poses[0], poses[-1]):
        assert (
            catalog.track(NAME, p)
            == LIB["settle"]["track"][-1]
            == LIB["rise"]["track"][0]
        )
        for colour in (0, 255):
            bg = np.full((720, 1280, 3), colour, np.uint8)
            assert np.array_equal(
                doze.layer(bg.copy(), p), doze.draw.original_layer(bg, down)
            )
    for f, p in enumerate(poses):
        for i, (point, lift) in enumerate(p.feet):
            if i == 3 and (21 < f < 37 or 66 < f < 84):
                assert lift > 0 and point[1] < p.ground[i]
            else:
                anchor = (597, 643) if i == 3 and 37 <= f <= 66 else down.feet[i][0]
                assert lift == 0 and np.array_equal(point, anchor), (f, i)
        assert [item[-1] for item in catalog.track(NAME, p)[4]] == [1, 0, 1]
    assert poses[55].chest[1] < 440 and min(p.hip[1] for p in poses) >= 490
    assert poses[51].face[4] > 0 > poses[55].face[4] and poses[94].nest > 1
    tail = np.stack([silk.spine(p) for p in poses])
    np.testing.assert_allclose(
        np.linalg.norm(np.diff(tail, axis=1), axis=2), silk.LENGTH / len(silk.T)
    )
    local = tail[:, :, :2] - tail[:, :1, :2]
    mid, tip = np.argmin(local[:, [56, 80], 1], axis=0)
    stride = np.linalg.norm(np.diff(local[:, -1], axis=0), axis=1).max()
    assert 1 <= tip - mid <= 6 and stride < 9 and np.ptp(local[:, -1, 1]) > 60
    print("tail", mid, tip, "max step", round(stride, 2), flush=True)


def check_contact(film, poses):
    # 在实解的近掌投影里取最后一行实色，略去软影。最易误判的是将落未落的四格。
    peak = 0.0
    for f, (frame, p) in enumerate(zip(read(film), poses, strict=True)):
        x, y = p.feet[3][0] * 0.75
        alpha = frame.to_ndarray(format="rgba")[:, round(x) - 56 : round(x) + 56, 3]
        rows = np.flatnonzero((alpha > 180).any(axis=1))
        assert rows.size and abs(rows[-1] + 0.5 - y) < 1, (f, y, rows[-1:])
        peak = max(peak, abs(rows[-1] + 0.5 - y))
    print("toe error", round(peak, 3))


def check_release(source, at, poses):
    assert len(poses) == CUTS[at]
    for f, p in enumerate(poses):
        for i, (point, lift) in enumerate(p.feet):
            if at == 50 and i == 3 and 3 < f < 17:
                assert lift > 0 and point[1] < p.ground[i]
            else:
                anchor = source[at if f <= 3 else 0].feet[i][0]
                assert lift == 0 and np.array_equal(point, anchor), (at, f, i)
        assert [slot[-1] for slot in catalog.track(NAME, p)[4]] == [1, 0, 1]
    tail = np.stack([silk.spine(p) for p in poses])
    np.testing.assert_allclose(
        np.linalg.norm(np.diff(tail, axis=1), axis=2), silk.LENGTH / len(silk.T)
    )
    # 切入时头和尾延续来势，伏回时不留高速尾帧。
    previous = source[at - 1]
    for before, points in (
        (previous.face[:2], [p.face[:2] for p in poses]),
        (silk.spine(previous)[-1, :2], tail[:, -1, :2]),
    ):
        delta = np.diff(points, axis=0)
        assert np.linalg.norm(delta[0] - (points[0] - before)) < 1
        speed = np.linalg.norm(delta, axis=1)
        assert speed.max() < 10 and speed[-1] < 1.5, (at, speed)


def render(film, poses, marks, write):
    refs = {}

    def frames():
        for f, p in enumerate(poses):
            rgba = doze.master(p)
            if f in marks:
                refs[f] = rgba
            yield rgba

    if write:
        doze.encode(film, frames(), 20)
    else:
        refs = {f: doze.master(poses[f]) for f in marks}
    return refs


def run(out, cuts_only=False):
    poses = sequence()
    check(poses)
    target = out or ROOT
    film = (ROOT if cuts_only else target) / "films/red/hesitation.webm"
    marks = (0, 13, 21, 29, 37, 44, 50, 55, 62, 75, 84, 94, 110, N - 1)
    refs = render(film, poses, marks, write=bool(out) and not cuts_only)
    doze.bind(doze.verify, N=N)(film, refs)
    check_contact(film, poses)
    joins = {
        f: frame.to_ndarray(format="rgba")
        for f, frame in enumerate(read(film))
        if f == 0 or f in CUTS
    }
    data = metadata(poses)
    for at, n in CUTS.items():
        name = f"{NAME}{at}"
        short = release(poses, at)
        check_release(poses, at, short)
        path = target / "films/red" / (name + ".webm")
        marks = (0, 3, 7, 10, 12) if at == 21 else (0, 3, 10, 16, 17, 19, 21, 24)
        raw = render(path, short, marks, write=bool(out))
        assert np.array_equal(raw[0], refs[at]) and np.array_equal(raw[n - 1], refs[0])
        ends = {0: joins[at], n - 1: joins[0]}
        err = doze.bind(doze_cuts.verify, N=n)(path, raw, ends)
        print(name, n, "max error", round(err, 3), flush=True)
        check_contact(path, short)
        data += metadata(short, name)
    table = target / "rest/data.js"
    if out:
        table.parent.mkdir(parents=True, exist_ok=True)
        table.write_text(data, encoding="utf8", newline="\n")
    assert table.read_text("utf8") == data


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, help="库外重建目录，省略则校验正式片")
    ap.add_argument(
        "--cuts-only", action="store_true", help="沿用库内主片，只重建两条回正片与共表"
    )
    args = ap.parse_args()
    if args.out and args.out.resolve().is_relative_to(ROOT.parents[2]):
        ap.error("请使用库外目录重建")
    run(args.out, args.cuts_only)
