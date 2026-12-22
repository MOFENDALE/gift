"""Check paths, stand seams, support points and optional chase encodes from v58."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bake  # isort: skip
import back58
import drive
import hunt58
import stage
from driver import PAPER, produce


def verify():
    for name in ("away", "back", "lantern", "chase"):
        frames = [bake.pose(name, f) for f in range(bake.meta(name)[0])]
        drift = 0.0
        for f, p in enumerate(frames):
            if name == "chase":
                if f < 162:
                    old = produce.pose(name, f)
                    assert np.array_equal(
                        p.face[[0, 2, 3, 4, 5, 6]], old.face[[0, 2, 3, 4, 5, 6]]
                    )
                    assert 0 <= p.face[1] - old.face[1] <= (18 if 93 < f < 111 else 0)
                    for attr in ("hip", "chest", "lid", "ear"):
                        assert np.array_equal(getattr(p, attr), getattr(old, attr))
                    for i, (xy, z) in enumerate(old.feet):
                        assert np.array_equal(xy, p.feet[i][0]) and z == p.feet[i][1]
                else:
                    assert sum(h == 0 for _, h in p.feet) >= 2
            for i, (xy, z) in enumerate(p.feet):
                if z:
                    assert xy[1] < p.ground[i] and 0 < p.phase[i] < 1
                    continue
                assert xy[1] == p.ground[i]
                if f and not frames[f - 1].feet[i][1]:

                    def point(q, i=i, name=name):
                        pt = q.feet[i][0]
                        return pt if name == "chase" else drive.project(q, pt)

                    drift = max(drift, np.linalg.norm(point(p) - point(frames[f - 1])))
        print(name, len(frames), "max bearing drift", drift, flush=True)
        assert drift < 1e-6

    for lab in (False, True):

        def frame(name, f, lab=lab):
            return bake.frame(name, bake.pose(name, f), 512, PAPER, lab)

        for n, f, m, g in (
            ("chase", 0, "meet", 0),
            ("chase", 251, "meet", 0),
            ("chase", 0, "settle", 0),
            ("chase", 251, "rise", 77),
            ("right", 68, "away", 0),
            ("away", 119, "back", 0),
            ("back", 95, "seek", 0),
        ):
            assert np.array_equal(frame(n, f), frame(m, g)), (n, f, m, g)
        p = drive.pose("away", 0)
        a = np.zeros((288, 512, 3), np.uint8)
        b = a.copy()
        face = stage.blank if lab else stage.head58.face
        stage.front(a, p, face)
        back58.back(b, p, face)
        assert np.array_equal(a, b)
    for width in (512, 1280):
        idle = bake.frame("idle", bake.pose("idle", 0), width, PAPER)
        for f in (0, 251):
            assert np.array_equal(
                idle, bake.frame("chase", bake.pose("chase", f), width, PAPER)
            )


def decode(out):
    for mode in ("hd", "lab", "mobile"):
        mobile = mode == "mobile"
        fn = out / mode / ("chase.webm" if mobile else "chase.mp4")
        # Decode with libvpx so the separate alpha bitstream is actually read.
        args = [
            os.getenv("FFMPEG", "ffmpeg"),
            "-v",
            "error",
            "-xerror",
            "-threads",
            "1",
        ]
        if mobile:
            args += ["-c:v", "libvpx-vp9"]
        args += [
            "-i",
            str(fn),
            "-threads",
            "1",
            "-vf",
            ("alphaextract," if mobile else "") + "scale=320:180:flags=area",
            "-pix_fmt",
            "gray",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "pipe:1",
        ]
        raw = subprocess.check_output(args)
        a = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320)
        assert len(a) == hunt58.clips["chase"][0]
        if mobile:
            assert a[:, (0, -1)].max() < 8 and a[:, :, (0, -1)].max() < 8
            assert a.max((1, 2)).min() > 245
        assert np.mean(np.abs(a[0].astype(float) - a[-1])) < 2
        print(fn, len(a), "decoded", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    opts = ap.parse_args()
    verify()
    if opts.out:
        decode(opts.out)
