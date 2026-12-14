"""Check the evaluated response in town coordinates; frames are those of the original 30 fps rig."""

from math import degrees
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import home
from rig import FEET
from west import SITE


def check():
    folder = Path(sys.argv[1]).resolve() / "resident"
    eyes = home.targets(folder)
    scene, _ = home.courtyard(folder)
    arm = next(o for o in scene.objects if o.type == "ARMATURE")
    pose = arm.pose.bones
    scene.frame_set(306)
    road = scene.objects["河街 · 纵向错缝 -1"]
    paving = BVHTree.FromObject(road, bpy.context.evaluated_depsgraph_get())
    base = road.matrix_world.inverted()
    marks = []
    locked = {}
    heights = []
    slides = []
    angles = []
    ik = []
    shoulder = {}
    centres = {}
    pairs = []
    # Ignore sewn seams. Only test parts that the new reach could catch.
    for obj in arm.children:
        if obj.type != "MESH" or obj.hide_render:
            continue
        if obj.name.startswith(
            ("Silk", "Chin", "Neck", "Mask", "Body", "Pad • F.R", "Mantle", "Mandible", "Sash")
        ):
            pairs.append((obj, scene.objects["Pad • F.L"]))
        if obj.name.startswith(("Tail", "Sleeve")):
            pairs.append((obj, scene.objects["Sash • split ends"]))
    assert len(pairs) >= 12
    for n in range(612, 719):
        f = n / 2
        scene.frame_set(n // 2, subframe=f % 1)
        dg = bpy.context.evaluated_depsgraph_get()
        mask = ""
        for foot in FEET:
            paw = pose["paw." + foot]
            ik.append((paw.head - pose["IK." + foot].head).length)
            pad = scene.objects["Pad • " + foot].evaluated_get(dg)
            points = np.empty(len(pad.data.vertices) * 3, "f")
            pad.data.vertices.foreach_get("co", points)
            points = points.reshape(-1, 3)
            lo = points[:, 2].min()
            assert lo > -0.0001, (f, foot, lo)
            if lo > 0.0001:
                mask += "0"
                locked.pop(foot, None)
                continue
            mask += "1"
            slides.append(np.linalg.norm(points - locked.setdefault(foot, points), axis=1).max())
            hits = []
            for v in points[points[:, 2] < lo + 0.00045]:
                x = base @ pad.matrix_world @ Vector(v)
                hit = paving.ray_cast(x + Vector((0, 0, 0.17)), (0, 0, -1), 0.31)[0]
                if hit is not None:
                    hits.append(x.z - hit.z)
            assert hits and abs(min(hits)) < 0.0001, (f, foot, hits)
            heights.append(abs(min(hits)))
        if not marks or mask != marks[-1][1]:
            marks.append((f, mask))
        shoulder[f] = pose["chest"].head.z
        centres[f] = SITE @ pose["paw.F.L"].head
        if f >= 317:
            mark = eyes[min(int(f), 331)].lerp(eyes[min(int(f) + 1, 331)], f % 1)
            assert (SITE @ pose["gaze"].head - mark).length < 0.0001
            for side in (".L", ".R"):
                eye = pose["eye" + side]
                angles.append(degrees(eye.vector.angle(pose["gaze"].head - eye.head)))
        if n % 2:
            continue
        trees = {}
        for a, b in pairs:
            for ob in (a, b):
                if ob not in trees:
                    trees[ob] = BVHTree.FromObject(ob, dg)
            assert not trees[a].overlap(trees[b]), (f, a.name, b.name)
    assert marks == [(306, "1001"), (314, "1011"), (315, "1111"), (318.5, "0111"), (346, "1111")], marks
    assert max(ik) < 0.0001 and max(slides) < 0.0001 and max(angles) < 2.4
    assert shoulder[346] > shoulder[348] < shoulder[356]
    stride = centres[318] - centres[346]
    assert 0.42 < stride.x < 0.46 and abs(stride.y) < 0.05
    print("plant changes", marks, "contacts", len(heights), "tested pairs", len(pairs))
    print("max gap / slide / IK (mm)", *[round(float(max(x)) * 1000, 6) for x in (heights, slides, ik)])
    print("stride", stride, "compression (mm)", round((shoulder[346] - shoulder[348]) * 1000, 3))
    print("gaze", eyes[317], eyes[331], "max angle (deg)", round(max(angles), 4))


if __name__ == "__main__":
    check()
