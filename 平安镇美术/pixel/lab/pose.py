"""Read V2.2 only. Sample a side-view pose guide into a separate GP data block."""
from pathlib import Path
import bpy

assert bpy.app.background
rig_file = Path(__file__).resolve().parents[2] / 'hd/beast/beast.blend'
bpy.ops.wm.open_mainfile(filepath=str(rig_file), load_ui=False, use_scripts=False)
scene = bpy.context.scene
rig = next(o for o in scene.objects if o.type == 'ARMATURE')
gp = bpy.data.grease_pencils_v3.new('Press')
layer = gp.layers.new('Near foreleg and head')
layer.use_onion_skinning = True
gp.onion_mode, gp.onion_factor = 'RELATIVE', 0.4
gp.ghost_before_range = gp.ghost_after_range = 1
for f in range(237,246):
    scene.frame_set(f)
    drawing = layer.frames.new(f).drawing
    bones = ['paw.F.L', 'lower.F.L', 'upper.F.L', 'chest', 'head']
    drawing.add_strokes([len(bones)])
    for p, name in zip(drawing.strokes[0].points, bones):
        pos = rig.matrix_world @ rig.pose.bones[name].head
        p.position = (pos.x, 0, pos.z)
    drawing.tag_positions_changed()

points = [f.drawing.strokes[0].points for f in layer.frames]
assert len(points) == 9 and all(len(p) == 5 for p in points)
assert all((p[0].position-points[1][0].position).length < 1e-5 for p in points[2:])
assert points[6][-1].position.z < points[1][-1].position.z
for i,p in enumerate(points):
    print(i+237, 'paw XZ', *[round(c,5) for c in p[0].position.xz], 'head Z', round(p[-1].position.z,5))
