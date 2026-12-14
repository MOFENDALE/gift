"""Read-only colour negative; all face edits happen on the rest skin in memory."""

import argparse
import sys
from pathlib import Path
from math import cos, sin, radians, pi
import bpy
import bmesh
from mathutils import Vector as V, Matrix

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("beast", "reel")]
import rouge
from rig import HEAD, X, Y, Z, SIDES, eye_frame
from sculpt import Mesh, span, smooth, TAU


def finish(mesh, arm, colors):
    ob = mesh.finish(arm.users_collection[0], [bpy.data.materials[k] for k in colors.split()], arm)
    assert all(abs(sum(g.weight for g in v.groups) - 1) < 1e-5 for v in ob.data.vertices)
    return ob


def eyes(arm, s, side):
    c, n, u = eye_frame(s)
    objects = bpy.data.objects
    objects["Eye • pupil" + side].hide_render = True
    iris = Mesh("Lacquer" + side, "eye" + side, c)
    for lo, hi, mat in [(0.04, 43, 0), (43, 45, 1), (45, 52, 2), (52, 57, 0)]:
        iris.grid(
            [
                [0.163 * (cos(t) * n + sin(t) * (cos(a) * u + sin(a) * Z)) for a in span(0, TAU, 64)[:-1]]
                for t in span(radians(lo), radians(hi), max(2, int((hi - lo) / 4)))
            ],
            mat,
            caps=False,
        )
    # Weight the light spots toward the head so they travel less than the pupil.
    iris.bone = {"eye" + side: 0.65, "head": 0.35}
    for a, b, r in [(-0.017, 0.054, 0.024), (0.014, 0.027, 0.009), (0.051, -0.047, 0.007)]:
        d = (n * 0.146 + u * a + Z * b).normalized()
        iris.oval(
            0.163 * d,
            (0.004, r, 0.97 * r),
            3,
            (d, Z.cross(d).normalized(), d.cross(Z.cross(d)).normalized()),
            20,
        )
    iris.bone = "eye" + side
    for i in range(27):
        a = pi + 0.14 + i * 0.109
        d = cos(a) * u + sin(a) * Z
        iris.tube(
            [0.163 * (cos(t) * n + sin(t) * d) for t in span(0.79, 0.89 + 0.015 * sin(5 * i), 3)],
            0.0016,
            4,
            5,
        )
    pupil = finish(iris, arm, "plum clove gold gleam cream")
    scale = Matrix.Translation(c) @ Matrix.Scale(0.928, 4) @ Matrix.Translation(-c)
    pupil.data.transform(scale)
    socket = objects["Eye • socket" + side]
    socket.data.transform(scale)
    for v in socket.data.vertices:
        # Bring the outer trim forward without shifting the white sphere.
        if (v.co - c).length > 0.154:
            v.co += 0.016 * n
    for prefix in ("Blink • lid and lashes", "Lash ? fan"):
        ob = objects[prefix + side]
        if prefix.startswith("Lash"):
            for v in ob.data.vertices:
                d = v.co - c
                if d.length > 0.192:
                    v.co = c + d.normalized() * (0.192 + 0.54 * (d.length - 0.192))
        ob.data.transform(
            scale @ Matrix.Translation(c) @ Matrix.Rotation(radians(10), 4, u) @ Matrix.Translation(-c)
        )


def muzzle(arm):
    ob = bpy.data.objects["Muzzle • nostrils and moustache"]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    # The only ivory parts on this object are the moustache and upper teeth.
    old = {v for f in bm.faces if f.material_index in (4, 5) for v in f.verts}
    assert len(old) == 2 * 180 + 5 * 144 + 2 * (13 * 14 + 10 * 10)
    bmesh.ops.delete(bm, geom=list(old), context="VERTS")
    ob.data.materials.append(bpy.data.materials["mouth"])
    for f in bm.faces:
        if f.material_index == 2 and f.calc_center_median().z < HEAD.z - 0.145:
            f.material_index = 7
    bm.to_mesh(ob.data)
    bm.free()
    smile = Mesh("Smile", "head", HEAD)
    for s, _ in SIDES:
        lock(
            smile,
            [
                (0.512, 0, -0.136, 0.035),
                (0.502, s * 0.099, -0.143, 0.047),
                (0.45, s * 0.202, -0.161, 0.058),
                (0.379, s * 0.311, -0.14, 0.063),
                (0.353, s * 0.362, -0.109, 0.042),
                (0.347, s * 0.396, -0.052, 0.003),
            ],
            X + Y * s * 0.5,
            1,
        )
        lock(
            smile,
            [
                (0.459, s * 0.153, -0.163, 0.024),
                (0.39, s * 0.267, -0.195, 0.033),
                (0.34, s * 0.34, -0.18, 0.036),
                (0.279, s * 0.415, -0.127, 0.004),
            ],
            X + Y * s * 0.8,
            0,
        )
        smile.curl(
            [
                (0.52, 0.0, -0.175, 0.008),
                (0.508, s * 0.098, -0.191, 0.012),
                (0.443, s * 0.188, -0.219, 0.01),
                (0.354, s * 0.263, -0.192, 0.003),
            ],
            2,
        )
    finish(smile, arm, "fur cream mouth honey")


def ornaments(arm):
    brass = Mesh("Hammered brass", "head", HEAD)
    n, v = X * 0.816 + Z * 0.578, Z * 0.816 - X * 0.578
    for a in span(0, TAU, 24)[:-1]:
        q = V((0.298, 0, 0.277)) + n * 0.07 + 0.116 * (Y * cos(a) + v * sin(a))
        brass.oval(q, (0.007, 0.007, 0.007), 1, n=8)
    for s, side in SIDES:
        bro = Mesh("Cloud" + side, "brow" + side, HEAD)
        bpy.data.objects["Brow • sweep" + side].hide_render = True
        lock(
            bro,
            [
                (0.45, s * 0.091, 0.182, 0.012),
                (0.432, s * 0.147, 0.223, 0.045),
                (0.382, s * 0.244, 0.263, 0.059),
                (0.312, s * 0.345, 0.253, 0.067),
                (0.278, s * 0.443, 0.276, 0.045),
                (0.244, s * 0.502, 0.342, 0.004),
            ],
            X + Z * 0.25,
            1,
        )
        lock(
            bro,
            [
                (0.38, s * 0.164, 0.23, 0.031),
                (0.346, s * 0.246, 0.311, 0.037),
                (0.297, s * 0.344, 0.326, 0.023),
                (0.272, s * 0.4, 0.365, 0.003),
            ],
            X + Z * 0.8,
            0,
        )
        lock(
            bro,
            [
                (0.341, s * 0.28, 0.222, 0.025),
                (0.309, s * 0.373, 0.214, 0.036),
                (0.26, s * 0.462, 0.213, 0.023),
                (0.23, s * 0.513, 0.245, 0.004),
            ],
            X + Y * s * 0.25,
            0,
        )
        finish(bro, arm, "fur cream mouth honey")
        p = V((0.156, s * 0.522, -0.075))
        for a in span(0, TAU, 8)[:-1]:
            d = cos(a) * X + sin(a) * Z
            brass.oval(p + 0.031 * d - Y * s * 0.003, (0.018, 0.009, 0.009), 0, (d, Y, d.cross(Y)), 12)
        brass.oval(p, (0.018, 0.012, 0.018), 2, n=16)
    finish(brass, arm, "gold cream red")


def lock(m, keys, normal, color):
    pts = smooth(keys, 4)
    path = [V(k[:3]) for k in pts]
    radii = [max(0.001, k[3]) for k in pts]
    m.tube(path, radii, color, 16)
    for j in range(-5, 6):
        line = []
        for i, p in enumerate(path):
            tangent = (path[min(i + 1, len(pts) - 1)] - path[max(0, i - 1)]).normalized()
            side = tangent.cross(normal).normalized()
            a = 0.231 * j + 0.23 * sin(0.29 * i + j * 0.46) + 0.048 * sin(0.46 * i + 2 * j)
            line.append(p + (0.999 * radii[i]) * (cos(a) * side.cross(tangent) + sin(a) * side))
        m.tube(
            line,
            [
                0.00021 + (0.00135 + 0.00042 * cos(j * 2)) * sin(pi * i / (len(line) - 1))
                for i in range(len(line))
            ],
            3 if j in (-4, -2, 1, 4) else 1,
            6,
        )


def fringe(arm):
    for name in ("Chin • fan", "Neck • ruff"):
        bpy.data.objects[name].hide_render = True
    bib = Mesh("Ruff", "neck")
    bib.oval((0.383, 0, 0.778), (0.369, 0.335, 0.342), 2)
    for i in range(-5, 6):
        a = i * 0.34
        x, y = 0.373 + 0.297 * cos(a), 0.333 * sin(a)
        z = 0.494 + 0.098 * abs(sin(a)) + 0.019 * sin(4 * i)
        sign = 1 if i >= 0 else -1
        out = X * cos(a) + Y * sin(a)
        lock(
            bib,
            [
                (x, y, 0.91, 0.043),
                (x + 0.045, y, 0.791, 0.089),
                (x + 0.051, y + sign * 0.017, z + 0.133, 0.08),
                (x + 0.012, y + sign * 0.064, z + 0.047, 0.057),
                (x - 0.039, y + sign * 0.105, z + 0.029, 0.028),
                (x - 0.087, y + sign * 0.139, z + 0.048, 0.004),
            ],
            out,
            i % 2,
        )
        lock(
            bib,
            [
                (x + 0.048, y, 0.814, 0.038),
                (x + 0.098, y, 0.717 + 0.02 * sin(i), 0.049),
                (x + 0.088, y + sign * 0.03, z + 0.098, 0.031),
                (x + 0.044, y + sign * 0.098, z + 0.083, 0.006),
            ],
            out,
            1,
        )
    finish(bib, arm, "fur cream red honey")
    fan = Mesh("Silk", "beard", HEAD)
    for i in range(-5, 6):
        a = i / 5
        x, y = 0.437 - 0.14 * a * a, 0.24 * a
        z = -0.491 + 0.112 * abs(a) + 0.009 * sin(i * 4)
        lock(
            fan,
            [
                (x, y, -0.298, 0.028),
                (x - 0.008, y, -0.351 + 0.035 * abs(a), 0.04),
                (x + 0.005, y * 1.04, z + 0.048, 0.034),
                (x - 0.017, y * 1.19, z + 0.011, 0.022),
                (x - 0.057, y * 1.33, z + 0.021, 0.003),
            ],
            X + Y * a,
            i % 2,
        )
    finish(fan, arm, "fur cream mouth honey")


def retouch(scene):
    arm = next(o for o in scene.objects if o.type == "ARMATURE")
    thread = bpy.data.materials["fur"].copy()
    thread.name = "honey"
    thread.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.79, 0.52, 0.41, 1)
    for source, name in [("ink", "plum"), ("cream", "gleam")]:
        mat = bpy.data.materials[source].copy()
        mat.name = name
        bs = mat.node_tree.nodes["Principled BSDF"].inputs
        if name == "plum":
            bs["Specular IOR Level"].default_value = 0.14
            bs["Roughness"].default_value = 0.29
        else:
            bs["Emission Color"].default_value = (1, 0.92, 0.7, 1)
            bs["Emission Strength"].default_value = 2.2
    for sign, side in SIDES:
        eyes(arm, sign, side)
    muzzle(arm)
    ornaments(arm)
    fringe(arm)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=int, nargs="*")
    parser.add_argument("--range", type=int, nargs=2, metavar=("START", "END"))
    parser.add_argument("--portrait", action="store_true")
    args = parser.parse_args()
    if args.range and args.frames:
        parser.error("use individual frames or an inclusive range, not both")
    frames = range(args.range[0], args.range[1] + 1) if args.range else args.frames or [305, 301, 238, 185]
    if not frames or min(frames) < 90 or max(frames) > 359:
        parser.error("expected 90 <= first <= last <= 359 (source frames, not edit frames)")
    rouge.render(HERE / "tall" if args.portrait else HERE, frames, "CUDA", args.portrait, retouch)
