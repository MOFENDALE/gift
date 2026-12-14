"""临时给骨骼试件上色；从只读灰模取实时变形而非旋转一张正脸。"""

from pathlib import Path
import sys
import bpy

BASE = Path(__file__).resolve().parents[1]


def embroidery(obj, source):
    # Bind the cloud motif to rest coordinates. It deforms with the mantle, not the camera.
    from math import cos, sin
    import numpy as np
    from PIL import Image, ImageDraw

    tile = Image.new("RGB", (512, 512), "#c70d23")
    d = ImageDraw.Draw(tile)
    for x, y in [(123, 163), (381, 343)]:
        for i in (-1, 1):
            for r, c in ((61, "#81102b"), (51, "#feb338"), (37, "#e02816")):
                d.ellipse((x - r, y - r, x + r, y + r), c)
            d.line(
                [
                    (x + i * (t * 5 + 72) * cos(t * 0.035), y + i * (47 + 4 * t) * sin(t * 0.035))
                    for t in range(35)
                ],
                "#ffbf38",
                9,
            )
            d.line(
                [(x + i * t * 0.91 * cos(t * 0.064), y + i * t * 0.91 * sin(t * 0.064)) for t in range(48)],
                "#ffe289",
                7,
            )
    img = bpy.data.images.new("Copper thread", 512, 512)
    img.pixels.foreach_set((np.array(tile.convert("RGBA"), dtype="f") / 255).ravel())
    img.update()
    uv = obj.data.uv_layers.new(name="Warp and weft")
    for j, q in enumerate(obj.data.loops):
        v = obj.data.vertices[q.vertex_index].co
        uv.data[j].uv = (v.x * 2.47, v.z * 2.35 + abs(v.y) * 0.42)
    coat = source.copy()
    nodes = coat.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    coat.node_tree.links.new(tex.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
    obj.data.materials[3] = coat


def pigments(scene):
    # Retain the studio material slots, replace their assignments per mesh.
    colors = {
        "ink": ("210d27", 0.22, 0.04),
        "sea": ("127878", 0.32, 0.12),
        "rouge": ("ae1126", 0.55, 0.02),
        "red": ("ef2915", 0.42, 0.02),
        "gold": ("ffb137", 0.32, 0.47),
        "fur": ("ffe8c7", 0.54, 0.0),
        "glass": ("29bfb0", 0.19, 0.49),
        "cream": ("fff4dc", 0.46, 0.0),
        "mouth": ("610d1c", 0.56, 0),
        "tongue": ("f46762", 0.4, 0),
        "clove": ("832510", 0.48, 0.0),
        "ember": ("ea4923", 0.37, 0.12),
    }
    mats = {}
    for name, (hexcode, rough, metal) in colors.items():
        col = [(v / 255) ** 2.2 for v in bytes.fromhex(hexcode)] + [1]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.diffuse_color = col
        bs = m.node_tree.nodes["Principled BSDF"].inputs
        bs["Base Color"].default_value = col
        bs["Roughness"].default_value = rough
        bs["Metallic"].default_value = metal
        mats[name] = m
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        kind = obj.name.split()[0]
        if len(obj.data.materials) != 7:
            obj.hide_render = True
            continue
        slots = ["ink", "sea", "rouge", "red", "gold", "fur", "glass"]
        if kind == "Mandible":
            slots[:4] = ["mouth", "ink", "tongue", "red"]
        if kind in ("Chin", "Muzzle", "Brow", "Neck"):
            slots[4] = "cream"
        if kind == "Muzzle":
            slots[1] = "red"
            slots[3] = "gold"
        if kind == "Eye" and "pupil" in obj.name:
            slots[1:4] = ["clove", "red", "gold"]
        if kind == "Eye":
            slots[5] = "cream"
        if kind == "Ear":
            slots[2:5] = ["rouge", "ember", "fur"]
        if kind == "Sash":
            slots[2] = "red"
        if kind == "Ball":
            slots[2] = "red"
        if kind == "Tail":
            slots[5] = "red"
        if "tuft" in obj.name:
            slots[5] = "red"
        for i, slot in enumerate(slots):
            obj.data.materials[i] = mats[slot]
        if kind == "Mantle":
            embroidery(obj, mats["red"])
    for ob in scene.objects:
        if ob.type != "LIGHT":
            continue
        ob.data.color = {
            "Key": (1, 0.59, 0.31),
            "Contour": (0.32, 0.6, 1),
            "Cheek": (1, 0.356, 0.12),
            "Fill": (0.38, 0.55, 1),
        }.get(ob.name, (1, 0.76, 0.49))
        ob.data.energy *= 0.79
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.053, 0.088, 0.18, 1)


def snowcourt(scene, portrait):
    import random

    rng = random.Random(118)

    def material(name, color, glow=0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        node = m.node_tree.nodes["Principled BSDF"].inputs
        node["Base Color"].default_value = (*color, 1)
        node["Roughness"].default_value = 0.62
        if glow:
            node["Emission Color"].default_value = (*color, 1)
            node["Emission Strength"].default_value = glow
        return m

    def box(x, y, z, w, d, h, m, bevel=0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
        ob = bpy.context.object
        ob.dimensions = (w, d, h)
        ob.data.materials.append(m)
        if bevel:
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            f = ob.modifiers.new("Worn corner", "BEVEL")
            f.width = bevel
            f.segments = 2

    slate = [
        material("Blue stone", (q * 0.71, q * 0.88, q * 1.21)) for q in (0.099, 0.114, 0.131, 0.148, 0.172)
    ]
    snow = material("Snow", (0.65, 0.78, 0.88))
    wood = material("Vermilion", (0.19, 0.024, 0.023))
    dark = material("Beam", (0.043, 0.019, 0.032))
    amber = material("Silk", (1, 0.325, 0.046), 1.10)
    red = material("Lamp", (1, 0.049, 0.006), 0.87)
    copper = material("Copper", (0.86, 0.33, 0.064), 0.14)
    box(0, 0, -0.12, 22, 19, 0.20, slate[0])
    for j in range(-4, 7):
        for i in range(-6, 5):
            box(i * 1.16 + (j % 2) * 0.58, j * 0.51, -0.051, 1.156, 0.506, 0.102, rng.choice(slate), 0.006)
    for j in range(2):
        box(0, -1.83 - j * 0.31, 0.073 + j * 0.136, 22, 0.45, 0.146, slate[j + 2])
        box(0, -1.83 - j * 0.31, 0.149 + j * 0.136, 22, 0.45, 0.022, snow)
    for i in range(-4, 4):
        x = i * 1.69
        box(x, -2.63, 1.59, 1.7, 0.24, 3, dark)
        box(x, -2.45, 1.52, 1.53, 0.08, 1.68, amber if i % 3 else wood)
        box(x - 0.84, -2.25, 1.5, 0.17, 0.24, 3, wood, 0.012)
        for j in range(9):
            box(x - 0.72 + j * 0.18, -2.37, 1.52, 0.026, 0.045, 1.73, dark)
        for z in (0.64, 0.74, 1.06, 2, 2.17, 2.37):
            box(x, -2.37, z, 1.63, 0.051, 0.044, dark)
        if i % 2 == 0:
            z = 2.26 if portrait else 1.82
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=24, ring_count=12, radius=0.22, location=(x - 0.84, -1.97, z)
            )
            bpy.context.object.data.materials.append(red)
            for j in (-1, 1):
                box(x - 0.84, -1.97, z + j * 0.212, 0.18, 0.18, 0.04, dark)
            box(x - 0.84, -1.97, z - 0.33, 0.024, 0.026, 0.24, wood)
            if portrait:
                for k in (-1, 1):
                    bpy.ops.mesh.primitive_torus_add(
                        major_radius=0.16, minor_radius=0.008, location=(x - 0.84, -1.97, z + k * 0.151)
                    )
                    bpy.context.object.data.materials.append(copper)
                    box(x - 0.84, -1.97, z + k * 0.19, 0.196, 0.196, 0.017, copper)
                for k in range(-3, 4):
                    box(x - 0.84 + k * 0.009, -1.97, z - 0.39, 0.006, 0.006, 0.135, red)
    for j in range(80):
        x = rng.uniform(-4, 4)
        y = rng.uniform(-1.65, -0.79)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(x, y, 0))
        ob = bpy.context.object
        ob.scale = (rng.uniform(0.06, 0.38), rng.uniform(0.015, 0.134), rng.uniform(0.006, 0.024))
        ob.data.materials.append(snow)
    if portrait:
        # The taller gate needs a second storey in frame, not a padded landscape render.
        for i in range(-4, 4):
            x = i * 1.69
            box(x, -2.55, 4.49, 1.7, 0.24, 3, dark)
            box(x, -2.41, 4.13, 1.54, 0.08, 1.41, wood if i % 2 else amber)
            for j in range(6):
                box(x - 0.71 + j * 0.28, -2.32, 4.13, 0.041, 0.092, 1.49, dark)
            for z in (3.52, 3.95, 4.07, 4.71):
                box(x, -2.31, z, 1.7, 0.09, 0.046, dark)
            for y, z, w, h, m in [
                (-2.37, 2.52, 0.26, 0.11, wood),
                (-2.38, 2.66, 0.21, 0.056, amber),
                (-2, 2.96, 1.27, 0.166, dark),
                (-2.05, 3.14, 1.49, 0.16, slate[0]),
                (-2.05, 3.241, 1.51, 0.055, snow),
            ]:
                box(x, y, z, 1.69, w, h, m)
            for j in range(8):
                box(x - 0.76 + 0.211 * j, -1.824, 2.84, 0.071, 1.05, 0.134, wood)
            if i % 2 == 0:
                box(x - 0.84, -1.97, 2.674, 0.021, 0.023, 0.41, wood)
            for j in range(5):
                for sign in (-1, 1):
                    box(x - 0.56 + 0.28 * j, -2.25, 4.285 + sign * 0.071, 0.203, 0.043, 0.018, dark)
                    bpy.context.object.rotation_euler.y = sign * 0.7854
            for j in (-1, 1):
                box(x + j * 0.696, -2.14, 2.7, 0.21, 0.47, 0.19, wood)
                box(x + j * 0.696, -2.14, 2.71, 0.263, 0.5, 0.052, copper)
        for j in range(7, 12):
            for i in range(-6, 5):
                box(
                    i * 1.16 + (j % 2) * 0.58, j * 0.51, -0.051, 1.156, 0.506, 0.102, rng.choice(slate), 0.006
                )
    camera(scene, portrait)
    bounce()


def camera(scene, portrait):
    cam = scene.camera.data
    if portrait:
        for frame, lens, shift in [
            (144, 54, 0.075),
            (187, 46, 0.071),
            (223, 46, 0.066),
            (244, 47, 0.071),
            (277, 49, 0.08),
            (305, 61, 0.065),
        ]:
            cam.lens, cam.shift_y = lens, shift
            cam.keyframe_insert("lens", frame=frame)
            cam.keyframe_insert("shift_y", frame=frame)
    # Focus on the player, keep the street just far enough away to avoid a grid behind its eyes.
    cam.dof.use_dof = True
    cam.dof.focus_distance = 7.90
    cam.dof.aperture_fstop = 1.7
    scene.view_settings.exposure = -0.16


def bounce():
    from mathutils import Vector

    for name, loc, target, power, color in [
        ("Porch", (1, -1.6, 1.65), (1, 0, 0.46), 95, (1, 0.27, 0.046)),
        ("Door", (-1, 3.6, 1.34), (0.71, 0, 0.73), 0, (1, 0.39, 0.085)),
    ]:
        bpy.ops.object.light_add(type="AREA", location=loc)
        ob = bpy.context.object
        ob.name = name
        ob.data.energy = power
        ob.data.color = color
        ob.data.size = 2.7
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        if name == "Door":
            for f, power in ((275, 0), (283, 4), (295, 114), (312, 362)):
                ob.data.energy = power
                ob.data.keyframe_insert("energy", frame=f)


def catch_plane(scene, out):
    # Export the patch beside the planted pad through the animated camera, in image pixels.
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    scene.frame_set(238)
    rig = next(o for o in scene.objects if o.type == "ARMATURE")
    toe = rig.matrix_world @ rig.pose.bones["paw.F.L"].head
    toe.z = 0
    row = []
    for f in range(144, 306):
        scene.frame_set(f)
        line = []
        for dx, dy in ((0.113, 0.153), (0.213, 0.153), (0.113, 0.253)):
            x, y, z = world_to_camera_view(scene, scene.camera, toe + Vector((dx, dy, 0)))
            assert z > 0
            line += [x * scene.render.resolution_x, (1 - y) * scene.render.resolution_y]
        row.append(",".join(f"{n:.3f}" for n in line))
    (out / "catch.csv").write_text("\n".join(row) + "\n", encoding="ascii")
    print("F238 planted edge", row[94])


def render(out, frames, device, portrait=False, finish=None, location=snowcourt):
    assert bpy.app.background
    bpy.ops.wm.open_mainfile(filepath=str(BASE / "beast/beast.blend"), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    pigments(scene)
    location(scene, portrait)
    if device == "CUDA":
        pref = bpy.context.preferences.addons["cycles"].preferences
        pref.compute_device_type = device
        found = pref.get_devices_for_type(device)
        assert any(dev.type == device for dev in found), "Use CPU when CUDA is not available"
        for dev in found:
            dev.use = dev.type == device
        scene.cycles.device = "GPU"
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 18
    scene.render.resolution_x, scene.render.resolution_y = (1080, 1920) if portrait else (1920, 1080)
    scene.render.use_persistent_data = True
    scene.cycles.samples = 20
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    if finish:
        finish(scene)
    out.mkdir(exist_ok=True, parents=True)
    catch_plane(scene, out)
    for f in frames:
        assert 90 <= f <= 359
        scene.frame_set(int(f), subframe=f - int(f))
        scene.render.filepath = str(out / f"{f:03}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    frames = [int(v) for v in sys.argv[3:] if v != "--portrait"]
    assert sys.argv[2] in ("CPU", "CUDA", "MARKS")
    if sys.argv[2] == "MARKS":
        frames = []
    elif not frames:
        frames = range(144, 306)
    render(Path(sys.argv[1]), frames, sys.argv[2], "--portrait" in sys.argv[3:])
