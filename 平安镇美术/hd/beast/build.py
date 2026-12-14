"""Build the editable lion in an isolated Python + bpy 4.5 process."""

import os
from pathlib import Path
import sys
from math import cos, sin, pi, radians as rad

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "2"
import bpy
from mathutils import Vector as V
import rig
from rig import X, Y, Z, DOOR, FIRST, LAST, BALL_R
from sculpt import Mesh, head, body, limbs, palette, span, DARK, CLAY, LIGHT, FUR, COAL


def group(name):
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection


def studio(scene):
    scene.unit_settings.system = "METRIC"
    scene.frame_start, scene.frame_end, scene.render.fps = FIRST, LAST, 30
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.cycles.samples = 8
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = False
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Soft bounce")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.177, 0.197, 0.227, 1)
    scene.render.filepath = "//renders/"
    lights = group("07 • 灯 Studio")
    for name, pos, power, size, tint in [
        ("Key", (3, 2.8, 5), 490, 3.4, (1.0, 0.932, 0.839)),
        ("Fill", (-3.6, 4, 3.8), 252, 4, (0.694, 0.815, 1.0)),
        ("Contour", (-2.7, -3.9, 4.2), 707, 2.7, (0.827, 0.904, 1.0)),
        ("Cheek", (3.8, -2.1, 2), 137, 2.5, (1.0, 0.948, 0.844)),
    ]:
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.shape, data.size, data.color = power, "DISK", size, tint
        ob = bpy.data.objects.new(name, data)
        lights.objects.link(ob)
        ob.location = pos
        ob.rotation_euler = (V((0, 0, 0.66)) - V(pos)).to_track_quat("-Z", "Y").to_euler()


def block(collection, name, location, dims, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    ob = bpy.context.object
    ob.name = name
    bpy.context.collection.objects.unlink(ob)
    collection.objects.link(ob)
    ob.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(material)
    if bevel:
        mod = ob.modifiers.new("Edge", "BEVEL")
        mod.segments, mod.width = 3, bevel
    return ob


def stage(mats):
    floor = group("05 • 试台 Stage")
    ground = mats[COAL].copy()
    ground.name = "Floor • smoked blue"
    ground.diffuse_color = (0.046, 0.066, 0.087, 1)
    ground.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = ground.diffuse_color
    block(floor, "Floor • Z = 0", (0, 0, -0.061), (400, 400, 0.122), ground)
    for i in range(-6, 7):
        block(floor, "Inlay • 0.5 m", (i * 0.5, 0, 0.00013), (0.0042, 5, 0.00018), mats[COAL])
        for j in (-1, 1):
            block(floor, "Witness mark", (i * 0.5, j * 0.795, 0.00062), (0.011, 0.114, 0.0002), mats[DARK])
    for j in (-1, 1):
        block(floor, "Lane", (0, j * 0.795, 0.0005), (6.5, 0.0049, 0.00021), mats[DARK])
    # The opening is visible from the reverse angle; it never follows the camera.
    frame = group("06 • 门标 Door")

    def piece(name, p, dims, shade=DARK, b=0.01):
        return block(frame, name, V((DOOR.x, DOOR.y, 0)) + V(p), dims, mats[shade], b)

    piece("Sill", (0, 0, 0.075), (1.86, 0.53, 0.15), CLAY, 0.033)
    piece("Lintel", (0, 0, 2.303), (1.865, 0.187, 0.153))
    piece("Eave", (0, 0, 2.437), (2.063, 0.551, 0.118), COAL)
    for s in (-1, 1):
        piece("Jamb", (0.797 * s, 0, 1.19), (0.124, 0.163, 2.25))
        piece("Screen", (0.593 * s, 0.025, 1.19), (0.301, 0.073, 2.048), LIGHT)
        for k in range(3):
            piece("Mullion", ((0.447 + 0.151 * k) * s, -0.035, 1.19), (0.028, 0.052, 2.056), COAL, 0.004)
        for k in range(7):
            piece("Lattice", (0.594 * s, -0.041, 0.181 + k * 0.331), (0.327, 0.036, 0.032), COAL, 0.004)
    q = Mesh("Ball • rolling target", None)
    q.oval((0, 0, 0), (BALL_R - 0.0014,) * 3, DARK, n=40)
    for i in range(4):
        theta = i * pi / 4
        q.ring((0, 0, 0), X * 0.151, (Y * cos(theta) + Z * sin(theta)) * 0.151, 0.007, LIGHT)
    for s in (-1, 1):
        q.oval((0.147 * s, 0, 0), (0.013, 0.054, 0.054), COAL)
        q.ring((0.155 * s, 0, 0), Y * 0.046, Z * 0.046, 0.005, FUR)
    prop = q.finish(floor, mats)
    for f in range(FIRST, LAST + 1):
        prop.location = rig.ball(f)
        prop.rotation_euler.y = (prop.location.x - rig.ball(FIRST).x) / BALL_R
        prop.keyframe_insert("location", frame=f)
        prop.keyframe_insert("rotation_euler", frame=f, index=1)


def cameras(scene):
    shots = group("08 • 机位 Cameras")

    def lens(name, axis, point, width, ortho=True):
        data = bpy.data.cameras.new(name)
        c = bpy.data.objects.new(name, data)
        shots.objects.link(c)
        c.rotation_euler = (-V(axis)).to_track_quat("-Z", "Y").to_euler()
        c.location = V(point) + V(axis).normalized() * (4 if ortho else 8)
        if ortho:
            data.type = "ORTHO"
            data.ortho_scale = width
        else:
            data.lens = 8 * 36 / width
        return c

    main = lens("01 • Track", (0.51, 1, 0.263), (0, 0, 0.94), 4.52, False)
    for f, pt, angle, tilt in [
        (90, (-1.87, -1.158, 0.916), 69, 0.238),
        (118, (-1.25, -0.626, 0.914), 66, 0.226),
        (154, (-0.3, -0.051, 0.913), 61, 0.209),
        (185, (0.287, 0, 0.909), 62, 0.192),
        (221, (0.408, 0, 0.816), 65, 0.184),
        (235, (0.472, 0, 0.932), 67, 0.18),
        (247, (0.642, 0, 0.826), 67, 0.188),
        (278, (0.722, 0, 0.831), 66, 0.201),
        (301, (0.792, 0.021, 0.948), 57, 0.219),
        (334, (0.773, 0, 0.884), 55, 0.217),
        (359, (0.766, 0, 0.896), 55, 0.216),
    ]:
        v = V((cos(rad(angle)), sin(rad(angle)), tilt)).normalized()
        main.location = V(pt) + 8 * v
        main.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
        for k in ("location", "rotation_euler"):
            main.keyframe_insert(k, frame=f)
    scene.camera = main
    lens("02 • Profile", (0, 1, 0.112), (0.743, 0, 0.948), 3.98)
    lens("03 • Front", (1, 0, 0.096), (0.633, 0, 0.976), 4.05)
    lens("04 • Back", (-1, -0.623, 0.416), (0.624, 0, 1.009), 4.51)
    lens("05 • Overhead", (0.024, 0.029, 1), (0.732, 0.061, 0.431), 4.01)
    lens("06 • Door reverse", (-0.243, -1, 0.143), (-0.012, 2.719, 1.198), 6.884)
    lens("07 • Portrait", (1, 0.47, 0.17), (0.075, 0, 0.927), 3.998)
    lens("08 • Greeting", (0.239, 1, 0.184), (0.842, 0.147, 0.933), 4.05)


def build():
    assert bpy.app.background, "Never reset an interactive session"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    studio(scene)
    mats = palette()
    root = rig.build(group("01 • 骨架 Rig"))
    for label, parts in [("02 • 狮头 Mask", head()), ("03 • 狮被 Body", body()), ("04 • 四足 Paws", limbs())]:
        coll = group(label)
        for part in parts:
            part.finish(coll, mats, root)
    rig.animate(root)
    stage(mats)
    cameras(scene)
    scene.frame_set(210)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = root
    for ob in bpy.data.objects:
        if ob.type in ("CAMERA", "LIGHT"):
            ob.hide_set(True)
    root.show_in_front = False
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.clip_end = 200
                space.overlay.show_overlays = False
                space.region_3d.view_perspective = "CAMERA"
                space.shading.color_type = "MATERIAL"
                space.shading.show_cavity = True
                space.shading.cavity_type = "WORLD"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "beast.blend"), compress=True)


if __name__ == "__main__":
    build()
