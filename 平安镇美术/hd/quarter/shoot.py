"""Build, validate and render exclusively in a fresh bpy Python process."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quarter import ROOT, bpy, obj, look, group, s, shots


group("12 · 镜位")
for name, (pos, aim, f, w, h, n) in shots.items():
    c = obj(name, bpy.data.cameras.new(name), pos)
    look(c, aim)
    if f < 0:
        c.data.type, c.data.ortho_scale = "ORTHO", -f
    else:
        c.data.lens = f
    c.data.clip_end = 400
    c.data.display_size = 0.7


args = sys.argv[1:]
draft = "draft" in args
out = (ROOT / "_draft") if draft else ROOT
out.mkdir(exist_ok=True)


def select(name):
    w, h, n = shots[name][3:]
    s.camera = bpy.data.objects[name]
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = round(62000 / max(w, h)) if draft else 100
    s.cycles.samples = 2 if draft else n
    s.render.filepath = "//" + name + ".png"
    bpy.context.view_layer.update()


select("04-bridge")
print("MESHES", len(bpy.data.meshes), "FACES", sum(len(m.polygons) for m in bpy.data.meshes), flush=True)
if "save" in args:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "quarter.blend"), compress=True)
if "CUDA" in args:
    args.remove("CUDA")
    pref = bpy.context.preferences.addons["cycles"].preferences
    pref.compute_device_type = "CUDA"
    devices = pref.get_devices_for_type("CUDA")
    assert any(d.type == "CUDA" for d in devices), "omit CUDA to render on CPU"
    for d in devices:
        d.use = d.type == "CUDA"
    s.cycles.device = "GPU"
for name in shots if "all" in args else args:
    if name in ("save", "draft", "check"):
        continue
    select(name)
    s.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)
