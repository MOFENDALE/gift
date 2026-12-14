"""Place the animated animal at the west end of the actual bridge, facing the inner door."""

import argparse
from math import sin, radians
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "facepass")]
import rouge
from reprise import retouch
from rig import DOOR, sample
from sculpt import Mesh
import threadwork

# The performance keeps its original metres; bring the town to the rig, not vice versa.
TURN = Matrix.Rotation(radians(71.5), 4, "Z")
PAVERS = 1.49 + 0.029  # quarter.box uses the bottom, not the centre.
SITE = Matrix.Translation(Vector((-16.5, 0, PAVERS + DOOR.z)) - TURN @ DOOR) @ TURN


def street(scene, portrait):
    rouge.camera(scene, portrait)
    root = bpy.data.objects.new("回灯渡 · 西堍定位", None)
    scene.collection.objects.link(root)
    root.matrix_world = SITE.inverted()
    with bpy.data.libraries.load(str(HERE.parent / "quarter/quarter.blend"), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if not c.startswith(("06 · 尺度", "12 · 镜位"))]
        dst.worlds = ["薄暮 · 天水相接"]
    scene.world = dst.worlds[0]
    for coll in dst.collections:
        scene.collection.children.link(coll)
        for ob in coll.objects:
            if not ob.parent:
                ob.parent = root
            # Like removing a set wall for a reverse shot. Keep the practical lights, not an invisible black wall across the pavers.
            if ob.type == "MESH" and (
                coll.name.startswith(("05 · 桥西", "08 · 西院"))
                or ob.name in ("桂与冬青", "桂与冬青.001", "冬梅与竹影")
            ):
                ob.hide_render = True
    # Recalculate the winding of the closed, tapered slabs where the path meets the bridge.
    import bmesh

    road = scene.objects["河街 · 纵向错缝 -1"].data
    bm = bmesh.new()
    bm.from_mesh(road)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(road)
    bm.free()
    scene.camera.data.clip_start = 3.65
    scene.camera.data.dof.aperture_fstop = 1.4
    print("West mark", SITE @ Vector((0, 0, 0)), "Door", SITE @ DOOR, flush=True)


def dust(scene):
    # Sweep the middle of the bridge but leave irregular banks on the steps and in the kerb.
    rng = Random(1005)
    q = rng.uniform
    m = Mesh("西堍 · 残雪", None)

    def tuft(x, y, z, w, d, h):
        m.oval((x, y, z), (w, d, h), 0, n=8)

    for side in (-1, 1):
        for i in range(370):
            x = q(-12.9, -7.95)
            y = side * (2.05 + q(-0.24, 0.55) + 0.14 * sin(x * 4))
            r = 0.02 + 0.24 * rng.random() ** 2
            tuft(x, y, PAVERS - 0.004, r, r * q(0.47, 1), r * 0.154)
        for i in range(7):
            x = -8 * (1 - i / 11) ** 0.5 + 0.2
            z = 1.54 + i * 0.16
            for j in range(21):
                tuft(
                    x + q(-0.145, 0.155),
                    side * q(0.98, 1.88),
                    z,
                    q(0.031, 0.113),
                    q(0.035, 0.23),
                    q(0.009, 0.033),
                )
    for i in range(600):
        x = q(-12.9, -8.18)
        y = q(-1.9, 1.9)
        if -11.46 < x < -10.04 and y > -0.98:
            continue
        r = 0.007 + 0.10 * rng.random() ** 3
        tuft(x, y, PAVERS, r, r * q(0.17, 0.72), r * 0.138)
    for i in range(960):
        x = q(-12.08, -8.0)
        y = rng.choice([-1, 1]) * q(1.49, 2.47)
        if -10.66 < x < -10.04 and y > 0:
            continue
        r = 0.008 + 0.102 * rng.random() ** 2
        tuft(x, y, PAVERS, r, r * q(0.2, 0.63), q(0.004, 0.014))
    snow = bpy.data.materials["米白 · 抹灰"].copy()
    bs = snow.node_tree.nodes["Principled BSDF"].inputs
    snow.node_tree.links.remove(bs["Base Color"].links[0])
    bs["Base Color"].default_value = (0.76, 0.87, 1, 1)
    item = m.finish(scene.collection, [snow])
    item.parent = scene.objects["回灯渡 · 西堍定位"]


def soften(scene):
    # Keep the head/eye targets and foot locks. Let the tail clear the gaze, then ease the jaw.
    arm = next(o for o in scene.objects if o.type == "ARMATURE")
    curves = arm.animation_data.action.fcurves

    def bend(bone, axis, keys):
        curve = curves.find(f'pose.bones["{bone}"].rotation_euler', index=axis)
        points = [
            (f, curve.evaluate(f) + radians(sample(keys, f)[0])) for f in range(keys[0][0], keys[-1][0] + 1)
        ]
        for f, angle in points:
            curve.keyframe_points.insert(f, angle, options={"FAST"}).interpolation = "LINEAR"
        curve.update()

    for bone, weight, delay in [("tail.01", 0.64, 0), ("tail.02", 0.36, 2)]:
        for axis, angle in enumerate((-18, -13, -27)):
            bend(bone, axis, [(287 + delay, 0), (303 + delay, weight * angle), (324 + delay, 0)])
    bend("jaw", 1, [(295, 0), (301, -4.2), (305, -4.9), (314, 0)])
    for side in (".L", ".R"):
        for bone, angle in [("lid", 8), ("lash", 5)]:
            bend(bone + side, 1, [(296, 0), (303, angle), (306, angle), (311, 0)])


def finish(scene):
    retouch(scene)
    soften(scene)
    threadwork.mantle(scene.objects["Mantle • scalloped drape"].data)
    threadwork.brocade(scene.objects["Ball • rolling target"])
    dust(scene)
    # Back the bridge lamps off so that their reflection does not blow out behind an ear.
    for name, power in [("乌篷 · 棚肋与橹", 0.029), ("莲瓣望柱 · 回纹透栏", 0.27)]:
        mesh = scene.objects[name].data
        for mat in ["灯纸", "灯腹", "绛纱"]:
            if mat in mesh.materials:
                k = mesh.materials.find(mat)
                m = mesh.materials[k] = mesh.materials[k].copy()
                m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value *= power
    # The boat is moored behind the tail. Its lamp is banked for this reverse shot.
    for o in scene.objects:
        if o.type == "LIGHT" and abs(o.location.x + 3.32) < 0.03 and abs(o.location.y + 10) < 0.03:
            o.data.energy = 0.7
    scene.objects["Key"].data.energy = 117
    scene.objects["Fill"].data.energy = 62
    scene.objects["Contour"].data.energy = 465
    scene.objects["Contour"].data.color = (0.22, 0.45, 1)
    scene.objects["西北 · 冷边"].data.energy = 1.34
    ob = scene.objects["Cheek"]
    ob.location = (-1.22, 2.51, 2.06)
    ob.rotation_euler = (Vector((0.82, 0.11, 0.86)) - ob.location).to_track_quat("-Z", "Y").to_euler()
    ob.data.energy = 124
    ob.data.color = (1, 0.374, 0.085)
    ob.data.size = 1.6
    scene.cycles.samples = 7
    scene.cycles.max_bounces = 1
    scene.cycles.use_denoising = True
    scene.cycles.denoising_use_gpu = False
    scene.cycles.denoising_prefilter = "NONE"
    scene.cycles.denoising_quality = "FAST"
    scene.cycles.use_animated_seed = False
    scene.cycles.sample_clamp_indirect = 3
    scene.render.threads = 4


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("frames", type=int, nargs="*")
    parser.add_argument("--portrait", action="store_true")
    parser.add_argument("--sixty", action="store_true", help="shoot the 1.5-second turn at 60 fps")
    args = parser.parse_intermixed_args()
    frames = args.frames
    if bool(frames) == args.sixty or any(not 90 <= f <= 359 for f in frames):
        parser.error("choose --sixty or a list of skeleton frames (90 to 359)")
    if args.sixty:
        frames = [n / 2 if n % 2 else n // 2 for n in range(522, 612)]
    rouge.render(args.out, frames, "CUDA", args.portrait, finish, street)
