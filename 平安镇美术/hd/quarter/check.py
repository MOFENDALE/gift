"""Reopen the delivered blend; test actual surfaces, sightlines and camera positions."""

import sys
from pathlib import Path
from math import ceil, hypot
import bpy
from mathutils import Vector

assert bpy.app.background, "请用独立后台进程，不替换正在编辑的场景"
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from shots import shots, route

bpy.ops.wm.open_mainfile(filepath=str(ROOT / "quarter.blend"), load_ui=False, use_scripts=False)
s = bpy.context.scene
O = bpy.data.objects
assert s.render.threads_mode == "FIXED" and 0 < s.render.threads <= 3
assert s.unit_settings.system == "METRIC" and s.unit_settings.scale_length == 1
assert not bpy.data.libraries and not [
    img for img in bpy.data.images if img.source == "FILE" and img.filepath
]
assert s.camera.name == "04-bridge" and s.render.resolution_percentage == 100
for name, (pos, aim, f, w, h, n) in shots.items():
    cam = O[name]
    assert (cam.location - Vector(pos)).length < 0.0001, name
    assert (cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))).dot(
        (Vector(aim) - cam.location).normalized()
    ) > 0.99999, name
    assert abs((cam.data.lens if f > 0 else -cam.data.ortho_scale) - f) < 0.0001, name
for name, h in [("归人 · 1.72", 1.72), ("女孩 · 1.18", 1.18), ("外婆 · 1.55", 1.55), ("狮 · 1.40", 1.4)]:
    assert abs(O[name].dimensions.z - h) < 0.002, name
    print(name, tuple(round(a, 3) for a in O[name].dimensions))


graph = bpy.context.evaluated_depsgraph_get()


def ray(point, direction, distance):
    hit, p, _, _, obj, _ = s.ray_cast(graph, Vector(point), Vector(direction), distance=distance)
    if hit:
        return p, obj.name


for x in (-0.97, 0, 0.97):
    assert not ray((19 + x, 10, 14.9), (0, 1, 0), 15)
assert ray((20.4, 10, 14.9), (0, 1, 0), 15)[1].startswith("主灯")
assert not ray((0, -3, 2.49), (0, 1, 0), 6)
assert ray((0, -3, 2.51), (0, 1, 0), 6)
assert not ray((0, -3.5, 1.25), (0, 1, 0), 14)
# Door, gate, bridge: ray to the standing target at the crown, not to an artist's backdrop.
inside = Vector(shots["10-room"][0])
line = Vector((0, 0, 3.81)) - inside
blocker = ray(inside, line.normalized(), line.length)
assert not blocker, blocker
for x, z in [(0, 3.26), (-9, 1.50), (-13.35, 1.65), (-15, 2.1), (-17.2, 2.1)]:
    p, name = ray((x, 0, 4), (0, 0, -1), 5)
    assert abs(p.z - z) < 0.01, (x, p, name)
for i in range(8):
    p, name = ray((-6.55 + i * 0.32, -6, 1.72), (0, 0, -1), 2)
    assert abs(p.z - (1.5 if i == 0 else 1.48 - i * 0.19)) < 0.005, (i, p, name)


# Trace three strips. The prior surface is the reference, not a second copy of the stair equations.
count = 0
for offset in (-0.53, 0, 0.53):
    z = 4.5
    rises = []
    for (x, y), (u, v) in zip(route, route[1:]):
        d = hypot(u - x, v - y)
        steps = ceil(d / 0.074)
        for j in range(steps):
            t = (j + 0.5) / steps
            X, Y = x + (u - x) * t - (v - y) * offset / d, y + (v - y) * t + (u - x) * offset / d
            floor = ray((X, Y, z + 0.43), (0, 0, -1), 0.81)
            assert floor, (X, Y, z, offset, "断面")
            p, name = floor
            assert abs(p.z - z) < 0.182, (X, Y, z, p.z, offset, name)
            if abs(p.z - z) > 0.1:
                rises.append(p.z - z)
            z = p.z
            collision = ray((X, Y, z + 0.03), (0, 0, 1), 1.77)
            assert not collision, (X, Y, z, offset, collision)
            count += 1
    print(
        "strip",
        offset,
        "up",
        sum(d > 0 for d in rises),
        "down",
        sum(d < 0 for d in rises),
        "max rise",
        max(map(abs, rises)),
    )
    assert abs(z - 2.105) < 0.01
print(
    "OK",
    count,
    "clearance samples",
    len(bpy.data.meshes),
    "meshes",
    sum(len(m.polygons) for m in bpy.data.meshes),
    "faces",
)
