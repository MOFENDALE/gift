"""The west courtyard and the performer in the same exposure, no screen-space relighting."""

from pathlib import Path
import argparse
import json
import sys
from math import radians
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "reel")]
import gate
import west
from separate import flat
from west import rouge
from rig import leg, sample, STEPS, DOOR

CAMS = {
    "yard": ((-8.04, 1.38, 4.16), (-12.21, 0.26, 2.09), 17.25),
    "yard-v": ((-8.12, 1.05, 4.02), (-12.27, 0.43, 2.65), 16.65),
    "answer": ((-13.21, 0.690, 3.11), (-10.82, 0.33, 2.36), 19.25),
    "answer-v": ((-13.22, 0.725, 3.10), (-10.85, 0.345, 2.53), 19.85),
}

# The 3000 px canvas has headroom. The initial, visible 2838 px figure measures 1.605 m.
UNIT, DEPTH, LEFT = 1.605 / 2838, -17.82, -0.504
HEIGHT = 3000 * UNIT


def targets(folder):
    coords = json.loads((folder / "eyes.json").read_text(encoding="utf-8"))
    out = {}
    for f in range(306, 332):
        x, y = coords[str(f)]
        assert 100 < x < 700 and 300 < y < 870 and (folder / f"{f}.png").is_file()
        out[f] = Vector((DEPTH, LEFT + x * UNIT, 2.1 + (3000 - y) * UNIT))
    return out


def resident(s, root, folder):
    art = bpy.data.images.load(str(folder / "306.png"))
    assert tuple(art.size) == (1200, 3000)
    w = UNIT * art.size[0]
    mesh = bpy.data.meshes.new("外婆 · 堂前")
    mesh.from_pydata([(0, 0, 0), (0, w, 0), (0, w, HEIGHT), (0, 0, HEIGHT)], [], [(0, 1, 2, 3)])
    uv = mesh.uv_layers.new()
    for i, pt in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = pt
    ob = bpy.data.objects.new(mesh.name, mesh)
    s.collection.objects.link(ob)
    ob.parent = root
    ob.location = (DEPTH, LEFT, 2.1)
    mat = bpy.data.materials.new("外婆 · 纸偶")
    mesh.materials.append(mat)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = art
    tex.name = "应门"
    bs = nodes["Principled BSDF"].inputs
    link(tex.outputs["Color"], bs["Base Color"])
    link(tex.outputs["Alpha"], bs["Alpha"])
    link(tex.outputs["Color"], bs["Emission Color"])
    bs["Emission Strength"].default_value = 0.52
    bs["Roughness"].default_value = 0.92
    bs["Specular IOR Level"].default_value = 0.03


def tuck(mesh):
    # Tuck the leading edge under the ruff, including the raised green cord. Keep the back pleats.
    for v in mesh.vertices:
        x, y, z = v.co
        t = max(0, min(1, (x - 0.030) / 0.43))
        t = t * t * (3 - 2 * t)
        v.co = (x - 0.12 * t, y * (1 - 0.20 * t), 0.67 + (z - 0.67) * (1 - 0.27 * t))
    mesh.update()


def courtyard(folder):
    assert bpy.app.background
    bpy.ops.wm.open_mainfile(
        filepath=str(HERE.parent / "beast/beast.blend"), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    rouge.pigments(s)
    west.street(s, False)
    west.finish(s)
    tuck(s.objects["Mantle • scalloped drape"].data)
    root = s.objects["回灯渡 · 西堍定位"]
    for c in s.collection.children:
        if c.name.startswith(("05 · 桥西", "08 · 西院")):
            for o in c.objects:
                o.hide_render = False

    s.objects["冬梅与竹影"].hide_render = False
    for o in s.objects:
        if o.name.startswith("灯脚") and o.location.x > -13:
            o.hide_render = True
    before = set(s.objects)
    gate.lighting(s)
    bolt = gate.dress(s)
    for o in set(s.objects) - before:
        if not o.parent:
            o.parent = root
    # The room and courtyard practicals stay fixed throughout.
    for name, w in [("Key", 38), ("Fill", 39), ("Contour", 148), ("Cheek", 0), ("穿门灯", 1500)]:
        s.objects[name].data.energy = w
    key = s.objects["穿门灯"]
    key.location.y = 0.315
    gate.aim(key, (-12.8, 0.15, 2.19))
    key.data.shadow_soft_size = 0.115
    resident(s, root, folder)
    data = bpy.data.cameras.new("听见有人")
    cam = bpy.data.objects.new(data.name, data)
    s.collection.objects.link(cam)
    cam.parent = root
    s.camera = cam
    pref = bpy.context.preferences.addons["cycles"].preferences
    pref.compute_device_type = "CUDA"
    gpu = pref.get_devices_for_type("CUDA")
    assert any(d.type == "CUDA" for d in gpu)
    for d in gpu:
        d.use = d.type == "CUDA"
    s.cycles.device = "GPU"
    s.cycles.samples = 7
    s.render.use_persistent_data = True
    s.render.image_settings.compression = 15
    s.render.resolution_x, s.render.resolution_y = 1920, 1080
    s.objects["穿门灯"].data.color = (1, 0.45, 0.135)
    step(s, targets(folder))
    return s, bolt


def camera(s, shot, f):
    portrait = shot.endswith("-v")
    c = s.camera
    pos, target, lens = CAMS[shot]
    c.location = pos
    c.data.lens = lens
    # Keep the tail inside the vertical gate. The reverse settles before the light arrives.
    c.data.shift_x = -0.034 if shot == "yard-v" else 0
    if shot == "answer-v":
        c.data.shift_x = sample([(306, 0.039), (316, 0)], f)[0]
    gate.aim(c, target)
    s.render.resolution_x, s.render.resolution_y = (1080, 1920) if portrait else (1920, 1080)
    c.data.dof.use_dof = shot.startswith("answer")
    c.data.dof.aperture_fstop = 0.85
    c.data.dof.focus_distance = (c.location - Vector((-11.14, 0.63, 2.6))).length


def expose(s, bolt, shot, f, door, path, plates=False):
    camera(s, shot, f)
    if plates:
        s.camera.data.dof.use_dof = False
    if not plates:
        art = bpy.data.materials["外婆 · 纸偶"].node_tree.nodes["应门"].image
        frame = Path(art.filepath).with_name(f"{min(f, 331)}.png")
        if str(frame) != art.filepath:
            art.filepath = str(frame)
            art.reload()
            assert tuple(art.size) == (1200, 3000)
    s.frame_set(f)
    gate.pose(s, bolt, door)
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def step(s, marks):
    # Start from the raised paw, but finish a real step rather than waving at the camera.
    arm = next(o for o in s.objects if o.type == "ARMATURE")
    bones = arm.pose.bones
    action = arm.animation_data.action

    def offset(name, channel, axis, keys):
        curve = action.fcurves.find(bones[name].path_from_id(channel), index=axis)
        values = [(f, curve.evaluate(f) + sample(keys, f)[0]) for f in range(keys[0][0], 360)]
        for f, v in values:
            curve.keyframe_points.insert(f, v, options={"FAST"}).interpolation = "LINEAR"
        curve.update()

    for axis, weight in [(0, -0.085), (1, 0.23)]:
        offset(
            "travel",
            "location",
            axis,
            [(324, 0), (333, weight * 0.13), (345, weight * 0.91), (351, weight), (359, weight * 0.94)],
        )
    offset(
        "chest",
        "location",
        2,
        [(332, 0), (340, 0.002), (345, -0.035), (348, -0.061), (356, -0.012), (359, -0.01)],
    )
    offset("pelvis", "location", 2, [(337, 0), (351, -0.025), (359, -0.01)])
    offset(
        "jaw",
        "rotation_euler",
        1,
        [(324, 0), (334, radians(-4)), (342, radians(-2.5)), (351, radians(-0.5)), (359, 0)],
    )
    offset(
        "head",
        "rotation_euler",
        2,
        [(309, 0), (317, radians(6)), (333, radians(5)), (344, radians(7)), (359, radians(6))],
    )
    anchor = leg("F.L")[2]
    guide = STEPS["F.L"]
    follow = [
        next(row for row in guide if row[0] == 324),
        (331, 0.955, 0.782, 0.362, 77, -23),
        (335, 0.922, 0.83, 0.355, 88, -18),
        (340, 0.893, 0.844, 0.206, 99, 4),
        (344, 0.884, 0.831, 0.031, 104, 4),
        (346, 0.884, 0.831, 0, 104, 0),
    ]
    foot = bones["IK.F.L"]
    for f in range(324, 360):
        x, y, z, yaw, pitch = sample(follow, f)
        foot.location = Vector((x, y, z + 0.105)) - anchor
        foot.rotation_euler = (0, radians(pitch), radians(yaw))
        for attr in ("location", "rotation_euler"):
            foot.keyframe_insert(attr, frame=f, group="IK.F.L")
    gaze = bones["gaze"]
    for f in (306, *range(316, 332), 359):
        pos = DOOR if f == 306 else west.SITE.inverted() @ marks[min(f, 331)]
        gaze.location = pos - gaze.bone.head_local
        gaze.keyframe_insert("location", frame=f, group="gaze")
    for i in range(3):
        for pt in action.fcurves.find(gaze.path_from_id("location"), index=i).keyframe_points:
            if pt.co.x >= 316:
                pt.interpolation = "LINEAR"
    for side in (".L", ".R"):
        eye = bones["eye" + side].constraints["Follow gaze"]
        for f, strength in [(306, 0.59), (317, 0.94)]:
            eye.influence = strength
            eye.keyframe_insert("influence", frame=f)


def frames(shot):
    return range(306, 332 if shot.startswith("yard") else 360)


def render(output, shots, selected, plates):
    s, bolt = courtyard(output / "resident")
    if plates:
        flat(s)
        arm = next(o for o in s.objects if o.type == "ARMATURE")
        for o in s.objects:
            if o.type == "MESH" and o.parent != arm:
                o.hide_render = True
    for shot in shots:
        if plates:
            # The post hides part of the ball in reverse. Keep that ball on its original plate.
            s.objects["Ball • rolling target"].hide_render = shot.startswith("answer")
        folder = output / ("masks" if plates else "shot") / shot
        folder.mkdir(parents=True, exist_ok=True)
        for f in selected or frames(shot):
            assert f in frames(shot)
            expose(s, bolt, shot, f, min(29, f - 306), folder / f"{f}.png", plates)
        if not selected and not plates and shot.startswith("answer"):
            # Hold rig, camera and exposure constant to isolate light admitted by the moving doors.
            for d in (0, 29):
                expose(s, bolt, shot, 320, d, folder / f"hold{d}.png")


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("out", type=Path)
    cmd.add_argument("--shots", choices=CAMS, nargs="+", default=list(CAMS))
    cmd.add_argument("--frames", type=int, nargs="+")
    cmd.add_argument("--plates", action="store_true")
    args = cmd.parse_args()
    render(args.out.resolve(), args.shots, args.frames, args.plates)
