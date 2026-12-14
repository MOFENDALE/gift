"""Check the evaluated paws against the actual west-bank stones, not an assumed ground plane."""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import west
from rig import STEPS, sample, FEET


def check():
    assert bpy.app.background
    bpy.ops.wm.open_mainfile(
        filepath=str(west.HERE.parent / "beast/beast.blend"), load_ui=False, use_scripts=False
    )
    scene = bpy.context.scene
    west.rouge.pigments(scene)
    west.street(scene, False)
    west.finish(scene)
    scene.frame_set(144)
    arm = next(o for o in scene.objects if o.type == "ARMATURE")
    road = scene.objects["河街 · 纵向错缝 -1"]
    base = road.matrix_world.inverted()
    paving = BVHTree.FromObject(road, bpy.context.evaluated_depsgraph_get())
    locked, errors, slips = {}, [], []
    for n in range(288, 612):
        f = n / 2
        scene.frame_set(n // 2, subframe=f % 1)
        dg = bpy.context.evaluated_depsgraph_get()
        for foot in FEET:
            if sample(STEPS[foot], f)[2] != 0:
                locked.pop(foot, None)
                continue
            pad = scene.objects["Pad • " + foot].evaluated_get(dg)
            points = np.empty(3 * len(pad.data.vertices), dtype="f")
            pad.data.vertices.foreach_get("co", points)
            points = points.reshape(-1, 3)
            slips.append(np.linalg.norm(points - locked.setdefault(foot, points), axis=1).max())
            # A seam may pass under some vertices. Require support on at least one stone, not the grout.
            offsets = []
            for v in points[points[:, 2] < points[:, 2].min() + 0.00045]:
                x = base @ pad.matrix_world @ Vector(v)
                hit = paving.ray_cast(x + Vector((0, 0, 0.17)), (0, 0, -1), 0.31)[0]
                if hit is not None:
                    offsets.append(x.z - hit.z)
            assert offsets and abs(min(offsets)) < 0.0001, (foot, f, offsets)
            errors.append(abs(min(offsets)))
        if f >= 287:
            sash = BVHTree.FromObject(scene.objects["Sash • split ends"], dg)
            for name in ("Tail • tuft", "Tail • crest"):
                assert not sash.overlap(BVHTree.FromObject(scene.objects[name], dg)), (name, f)
        if f >= 300:
            gaze = west.SITE @ arm.pose.bones["gaze"].head
            assert (gaze - Vector((-16.5, 0, 2.909))).length < 0.0001, (f, gaze)
    assert len(errors) == 931 and max(slips) < 0.0001
    print(len(errors), "contacts | max error / slip (mm)", max(errors) * 1000, float(max(slips)) * 1000)


if __name__ == "__main__":
    check()
