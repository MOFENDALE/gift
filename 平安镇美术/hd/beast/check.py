"""Reload, evaluate skinned meshes and measure the shot, not just the control curves."""

import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "2"
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from rig import FEET, STEPS, sample, FIRST, LAST, DOOR, BALL_R


def check():
    assert bpy.app.background
    bpy.ops.wm.open_mainfile(filepath=str(HERE / "beast.blend"))
    scene = bpy.context.scene
    rig = next(o for o in scene.objects if o.type == "ARMATURE")
    meshes = [o for o in rig.children if o.type == "MESH"]
    print(
        len(meshes),
        "skin objects,",
        len(rig.data.bones),
        "bones,",
        sum(len(o.data.vertices) for o in meshes),
        "vertices",
    )
    pose = rig.pose.bones
    assert scene.frame_start == FIRST and scene.frame_end == LAST and scene.render.fps == 30
    # Exclude intentionally sewn or nested parts, such as cuffs, tongue and jaw.
    tests = [
        ("Pad", "Chin"),
        ("Pad", "Neck"),
        ("Pad", "Mask"),
        ("Pad", "Mandible"),
        ("Sleeve", "Chin"),
        ("Sleeve", "Sash"),
        ("Pad", "Sash"),
        ("Mantle", "Pad"),
        ("Body", "Pad"),
        ("Pad", "Pad"),
        ("Sleeve", "Sleeve"),
        ("Sash", "Tail"),
    ]
    pairs = [
        (a, b)
        for x, y in tests
        for a in meshes
        if a.name.startswith(x)
        for b in meshes
        if b.name.startswith(y) and (x != y or a.name > b.name)
    ]
    assert all(o.modifiers[0].object == rig for o in meshes)
    assert all(pose["eye" + side].constraints[0].subtarget == "gaze" for side in (".L", ".R"))
    stats = {}
    masks = {}
    prior = {}
    for f in range(FIRST, LAST + 1):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()

        def worst(name, x):
            if name not in stats or x > stats[name][0]:
                stats[name] = (float(x), f)

        def points(o):
            data = o.evaluated_get(dg).data
            pts = np.empty(len(data.vertices) * 3, np.float32)
            data.vertices.foreach_get("co", pts)
            return pts.reshape(-1, 3)

        geo = {o.name: points(o) for o in meshes}
        bounds = {}
        for o in meshes:
            box = o.evaluated_get(dg).bound_box
            bounds[o] = (tuple(box[0]), tuple(box[6]))
        trees = {}
        for left, right in pairs:
            if all(
                bounds[left][0][i] <= bounds[right][1][i] and bounds[right][0][i] <= bounds[left][1][i]
                for i in range(3)
            ):
                for obj in (left, right):
                    if obj not in trees:
                        trees[obj] = BVHTree.FromObject(obj, dg)
                assert not trees[left].overlap(trees[right]), (f, left.name, right.name)
        mask = ""
        for foot in FEET:
            pad = geo["Pad • " + foot]
            planted = sample(STEPS[foot], f)[2] == 0
            mask += str(int(planted))
            worst("IK error", (pose["paw." + foot].head - pose["IK." + foot].head).length)
            worst("below ground " + foot, -pad[:, 2].min())
            worst("low sleeve " + foot, -geo["Sleeve • " + foot][:, 2].min())
            if planted:
                worst("sole gap", abs(pad[:, 2].min()))
                if foot in prior:
                    worst("plant slide", np.max(np.linalg.norm(pad - prior[foot], axis=1)))
                else:
                    prior[foot] = pad
            else:
                prior.pop(foot, None)
        masks[f] = mask
        if 238 <= f <= 245:
            print(f, mask, "shoulder,hip", round(pose["chest"].head.z, 4), round(pose["pelvis"].head.z, 4))
        if f in (180, 225, 233, 238, 243, 245, 334):
            print(f, "LF clearance", geo["Pad • F.L"][:, 2].min(), "gaze", pose["gaze"].head)
        num = 1 if f < 303 else 6 if f < 322 else 8
        cam = next(o for o in scene.objects if o.type == "CAMERA" and o.name.startswith(f"{num:02d} "))
        for side in (".L", ".R"):
            eye = pose["eye" + side]
            to_eye = eye.vector.normalized()
            camera = (cam.location - eye.head).normalized()
            worst("optical ray vs camera " + side, to_eye.dot(camera))
        if f >= 300:
            worst("door target", (pose["gaze"].head - DOOR).length)
        allpts = np.concatenate(list(geo.values()))
        worst("minimum z (inverted)", -allpts[:, 2].min())
        ball = scene.objects["Ball • rolling target"].location
        if f >= 217:
            worst(
                "ball clearance (inverted)",
                BALL_R - np.sqrt(((allpts - np.asarray(ball, dtype=np.float32)) ** 2).sum(1).min()),
            )
        proj = cam.calc_matrix_camera(dg, x=960, y=540) @ cam.matrix_world.inverted()
        matrix = np.asarray(proj, np.float32)
        clip = allpts @ matrix.T[:3, :] + matrix[:, 3]
        worst("abs NDC", np.max(np.abs(clip[:, :2] / clip[:, 3:])))
    print("contact sequence:")
    print(" ".join(f"{f}:{x}" for f, x in masks.items() if masks.get(f - 1) != x))
    for name, (val, f) in stats.items():
        print(f"{name:31s} {val:.8f} at F{f}")
    for name in ("IK error", "sole gap", "plant slide", "minimum z (inverted)", "door target"):
        assert stats[name][0] < 0.0001, (name, stats[name])
    assert stats["abs NDC"][0] < 0.999, stats["abs NDC"]
    assert stats["ball clearance (inverted)"][0] < -0.05
    assert all(stats["optical ray vs camera " + s][0] < 0.998 for s in (".L", ".R"))
    assert [masks[f] for f in (212, 225, 233, 238, 240, 243, 245, 334)] == [
        "0111",
        "1111",
        "0000",
        "1000",
        "1100",
        "1101",
        "1111",
        "0111",
    ]
    assert all(masks[f][0] == "1" for f in range(238, 288))
    print("PASS: evaluated skin,", len(pairs), "non-neighbour pairs,", LAST - FIRST + 1, "frames")
    scene.frame_set(233)
    for foot in FEET:
        ctrl = pose["IK." + foot]
        delta = pose["paw." + foot].head.copy()
        ctrl["IK"] = 0.0
        rig.update_tag()
        bpy.context.view_layer.update()
        assert pose["lower." + foot].constraints[0].influence == 0
        assert pose["paw." + foot].constraints[0].influence == 0
        pose["lower." + foot].rotation_euler.z += 0.17
        bpy.context.view_layer.update()
        assert (pose["paw." + foot].head - delta).length > 0.01
    print("FK / all four disconnected from IK, control test OK")


if __name__ == "__main__":
    check()
