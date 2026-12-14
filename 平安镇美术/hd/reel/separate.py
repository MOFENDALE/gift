"""One material plate per pose. The same rig and camera as west.py, no screen-space tracking."""

import argparse
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import west
from west import rouge


def flat(s):
    s.render.engine = "BLENDER_WORKBENCH"
    s.render.film_transparent = True
    s.render.image_settings.color_mode = "RGBA"
    s.render.resolution_percentage = 100
    s.render.image_settings.compression = 12
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    s.view_settings.exposure = 0
    s.display.render_aa = "5"
    s.camera.data.dof.use_dof = False
    shading = s.display.shading
    shading.color_type, shading.light = "MATERIAL", "FLAT"
    shading.show_shadows = shading.show_cavity = shading.show_object_outline = False
    shading.show_specular_highlight = False
    for name, color in [("honey", (0.66, 0.50, 0.44)), ("gleam", (1, 1, 1)), ("plum", (0.004, 0.007, 0.017))]:
        bpy.data.materials[name].diffuse_color = (*color, 1)


def plates(out, portrait):
    assert bpy.app.background
    bpy.ops.wm.open_mainfile(filepath=str(rouge.BASE / "beast/beast.blend"), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    rouge.pigments(s)
    rouge.camera(s, portrait)
    west.retouch(s)
    west.soften(s)
    flat(s)
    s.render.resolution_x, s.render.resolution_y = (1080, 1920) if portrait else (1920, 1080)
    out.mkdir(parents=True, exist_ok=True)
    for f in [185, 238, 261, 285, 301, 305] if portrait else [185, 238, *range(261, 306)]:
        s.frame_set(f)
        s.render.filepath = str(out / f"{f}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--portrait", action="store_true")
    args = parser.parse_args()
    plates(args.out.resolve(), args.portrait)
