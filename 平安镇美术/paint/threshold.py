"""从可编辑白模烘焙门扇转轴与暖光，独立 bpy 4.5 进程；不覆盖源场景。"""

import bpy, math
from pathlib import Path
from PIL import Image

assert bpy.app.background, '请用单独的后台进程，不重置交互式场景'
base = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base / 'space/ferry.blend'))
s = bpy.context.scene
s.camera = s.objects['open']
s.world.node_tree.nodes.get('Background').inputs[1].default_value = 0.087
s.objects['午后 · 西南'].data.energy = 0.082
s.objects['狮 · 1.40'].hide_render = True
s.objects['门前落点'].hide_render = True
s.render.resolution_x, s.render.resolution_y = 480, 320
s.cycles.samples = 6
s.render.filepath = str(base / 'paint/_hinge.png')
strip = Image.new('RGB', (4 * 480, 4 * 320))
for i in range(16):
    for sign in (-1, 1):
        s.objects['门扇 ' + str(sign)].rotation_euler.z = -sign * math.radians(89 * i / 15)
    bpy.ops.render.render(write_still=True)
    with Image.open(s.render.filepath) as image:
        assert image.size == (480, 320)
        strip.paste(image, ((i % 4) * 480, i // 4 * 320))
strip.save(base / 'paint/hinge.png')
Path(s.render.filepath).unlink()
