"""西院 · 闩响。只读 quarter.blend；必须独立后台 bpy 进程。"""

from math import pi, radians, sin
from pathlib import Path
from random import Random
import os
import shutil
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
OUTPUT = Path(os.environ.get("PINGAN_FRAMES") or Path(os.environ["TEMP"]) / "pingan21/v22")
CAMERAS = {
    "gate": ((-12.04, -1.73, 3.34), (-16.50, -0.10, 3.26), 19.7, 1920, 1080),
    "gate-v": ((-12.10, -1.50, 3.59), (-16.54, -0.13, 3.04), 24.7, 1080, 1920),
}


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def scene():
    assert bpy.app.background, "不能在交互窗口运行"
    bpy.ops.wm.open_mainfile(
        filepath=str(ROOT.parent / "quarter/quarter.blend"), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    # The reverse shot looks into the hall; leave the town out of the light tree.
    for c in s.collection.children:
        c.hide_render = c.name[:2] not in ("01", "02", "05", "08", "09", "12")
    s.collection.objects.link(s.objects["冬梅与竹影"])
    for ob in s.objects:
        if ob.name.startswith("灯脚") and ob.location.x > -13:
            ob.hide_render = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    devices = prefs.get_devices_for_type("CUDA")
    assert any(d.type == "CUDA" for d in devices), "需要 CUDA 显卡"
    for d in devices:
        d.use = d.type == "CUDA"
    s.cycles.device = "GPU"
    s.cycles.samples = 28
    s.cycles.use_denoising = s.cycles.use_animated_seed = False
    # Uniform sampling keeps the small indoor spot from being starved at the steps.
    s.cycles.use_light_tree = False
    s.cycles.max_bounces = 0
    s.cycles.use_adaptive_sampling = False
    s.world.cycles.sampling_method = "NONE"
    s.render.use_compositing = False
    s.render.use_persistent_data = True
    s.render.resolution_percentage = 100
    s.render.fps = 30
    s.render.image_settings.compression = 12
    s.camera = s.objects["12-yard"]
    return s


def lighting(s):
    o = s.objects
    for name in ("灯脚.044", "灯脚.046"):
        o[name].data.energy = 13
    o["门内常明"].data.energy = 165
    o["桌上暖返"].data.energy = 146
    o["堂内漫射"].data.energy = 284
    fill = o["门台暖返"]
    fill.data.energy, fill.data.size, fill.data.color = 90, 3, (0.18, 0.31, 1)
    fill.location = (-13.53, 2.04, 4.25)
    aim(fill, (-16.2, 1.04, 2.6))
    key = o["院内冷返"]
    key.location = (-13.2, -1.62, 5.04)
    key.data.energy, key.data.size, key.data.color = 122, 2.6, (0.18, 0.39, 1)
    aim(key, (-16.1, 0.16, 2.44))
    # One stationary practical, occluded by the actual leaves, never a dissolve.
    lamp = bpy.data.lights.new("穿门灯", "SPOT")
    lamp.energy, lamp.color = 700, (1, 0.38, 0.085)
    lamp.shadow_soft_size, lamp.spot_size, lamp.spot_blend = 0.028, radians(68), 0.80
    beam = bpy.data.objects.new(lamp.name, lamp)
    s.collection.objects.link(beam)
    beam.location = (-18.36, 0.18, 3.78)
    aim(beam, (-15.38, -0.15, 2.12))


def block(name, pos, size, material, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name, o.parent, o.location, o.scale = name, parent, pos, size
    o.data.materials.append(bpy.data.materials[material])
    return o


def dress(s):
    block("青石槛", (-16.479, 0, 2.133), (0.126, 2.01, 0.076), "青石 · 挑白")
    snow = bpy.data.materials.new("阶边薄雪")
    snow.use_nodes = True
    snow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.69, 0.80, 0.94, 1)
    rng = Random(402)
    # An uneven layer on the stone, receding toward a swept central path.
    for side in (-1, 1):
        pts, faces = [], []
        for i in range(49):
            x = -16.34 + i * 0.04
            width = max(
                0.018,
                (i / 48) ** 1.3 * 0.77 + 0.245 + 0.126 * sin(0.38 * i + side) + rng.uniform(-0.115, 0.115),
            )
            for j, (depth, high) in enumerate(
                ((0, -0.004), (0.026, 0.014), (0.19, 0.023), (0.52, 0.026), (0.91, 0.014), (1, -0.003))
            ):
                y = side * (1.513 - width * depth)
                if i in (0, 48):
                    high = -0.005
                pts.append((x, y, 2.10 + high * (1.06 + 0.32 * sin(0.43 * i) + rng.random() * 0.33)))
                if i and j:
                    n = len(pts) - 1
                    faces.append((n - 7, n - 1, n, n - 6)[::-side])
        mesh = bpy.data.meshes.new("扫雪")
        mesh.from_pydata(pts, [], faces)
        mesh.materials.append(snow)
        drift = bpy.data.objects.new(mesh.name, mesh)
        s.collection.objects.link(drift)
        drift.modifiers.new("雪脊", "SUBSURF").render_levels = 2
        for i in range(32):
            x = rng.uniform(-16.03, -14.51)
            y = side * rng.uniform(0.46 + (-14.4 - x) * 0.40, 1.48)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(x, y, 2.097))
            o = bpy.context.object
            r = rng.uniform(0.014, 0.075)
            o.scale = (r, 0.70 * r, 0.01)
            o.data.materials.append(snow)
        for i in range(3):
            for j in range(13):
                x, y = -13.35 - i * 0.30 + rng.uniform(-0.058, 0.058), side * (0.52 + 0.073 * j)
                bpy.ops.mesh.primitive_ico_sphere_add(
                    subdivisions=2, radius=1, location=(x, y, 1.646 + i * 0.15)
                )
                o = bpy.context.object
                o.scale = (0.098, 0.103, rng.uniform(0.016, 0.034))
                o.data.materials.append(snow)

    # The quarter uses world grain. Keep the wood on each moving plank.
    wood = bpy.data.materials["木"].copy()
    nodes = wood.node_tree.nodes
    uv = nodes.new("ShaderNodeTexCoord")
    grain = next(n for n in nodes if n.type == "VECT_MATH")
    wood.node_tree.links.new(uv.outputs["Object"], grain.inputs[0])
    for a in (-1, 1):
        panel = s.objects[f"门扇 {a}"]
        panel.data.materials[0] = wood
        # Pivot at the inner arris of the 91 mm slab, not through the post.
        panel.location.x -= 0.0455
        for v in panel.data.vertices:
            v.co.x += 0.0455
            if abs(v.co.y) > 0.998:
                v.co.y = -a * (0.995 if v.co.x > 0.09 else 1.0)
            elif abs(v.co.y) > 0.99:
                v.co.y = -a * 0.989
        s.objects[f"门扇背面 {a}"].location.x += 0.0455
        for d in (0.051, 0.954):
            block("门边", (0.097, -a * d, 1.21), (0.022, 0.046, 2.414), "刨花 · 榉木", panel)
        for d in (0.069, 0.50, 0.933):
            for z in (0.217, 1.078, 2.27):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.021)
                stud = bpy.context.object
                stud.parent, stud.location = panel, (0.135, -a * d, z)
                stud.data.materials.append(bpy.data.materials["泥金"])
        bpy.ops.mesh.primitive_torus_add(major_radius=0.071, minor_radius=0.011)
        ring = bpy.context.object
        ring.parent, ring.location = panel, (0.197, -a * 0.85, 1.115)
        ring.rotation_euler.y = pi / 2
        ring.data.materials.append(bpy.data.materials["泥金"])
        block("闩座", (-0.106, -a * 0.89, 1.50), (0.024, 0.057, 0.12), "中庭 · 铜金", panel)
        for z in (1.45, 1.55):
            block("闩耳", (-0.054, -a * 0.89, z), (0.11, 0.057, 0.02), "中庭 · 铜金", panel)
    return block("栓", (-0.071, 1, 1.50), (0.039, 0.43, 0.065), "刨花 · 榉木", s.objects["门扇 -1"])


def pose(s, bolt, f):
    assert 0 <= f < 30
    bolt.location.y = 1 - 0.246 * min(1, f / 3)
    for a in (-1, 1):
        t = min(1, max(0, (f - 3 - (a + 1) * 0.22) / (21 + a)))
        angle = (85 - 3 * a) * sin(t * pi / 2)
        s.objects[f"门扇 {a}"].rotation_euler.z = -a * radians(angle)


def render(frames):
    s = scene()
    lighting(s)
    bolt = dress(s)
    for name, (pos, target, lens, width, height) in CAMERAS.items():
        dest = OUTPUT / name
        dest.mkdir(parents=True, exist_ok=True)
        s.camera.location, s.camera.data.lens = pos, lens
        aim(s.camera, target)
        s.render.resolution_x, s.render.resolution_y = width, height
        seen = {}
        for f in frames:
            path = dest / f"{f:03}.png"
            pose(s, bolt, f)
            # The bolt is behind the closed leaves; the exterior holds at both ends.
            key = max(3, min(26, f))
            if key in seen:
                shutil.copyfile(seen[key], path)
                continue
            seen[key] = path
            print(name, f, flush=True)
            s.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render([int(n) for n in sys.argv[1:]] or range(30))
