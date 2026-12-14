"""Render the saved scene; never recreate the rig to make review frames."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "2"
import bpy
from PIL import Image, ImageDraw, ImageFont
from rig import FIRST, LAST


def frame(scene, cam, f, path):
    scene.frame_set(f)
    scene.camera = next(c for c in scene.objects if c.type == "CAMERA" and c.name.startswith(f"{cam:02d} "))
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def workbench(scene):
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.color_type = "MATERIAL"
    sh.show_shadows = True
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    sh.studio_light = "paint.sl"
    sh.shadow_intensity = 0.35
    scene.display.render_aa = "8"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.55


def clip(scene):
    workbench(scene)
    ff = os.environ.get("FFMPEG", "ffmpeg")
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        dest = Path(tmp)
        for f in range(FIRST, LAST + 1):
            camera = 1 if f < 303 else 6 if f < 322 else 8
            frame(scene, camera, f, dest / f"{f:04d}.png")
        subprocess.run(
            [
                ff,
                "-v",
                "error",
                "-framerate",
                "30",
                "-threads",
                "2",
                "-start_number",
                str(FIRST),
                "-i",
                str(dest / "%04d.png"),
                "-filter_threads",
                "2",
                "-an",
                "-c:v",
                "libx264",
                "-threads",
                "2",
                "-crf",
                "16",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(dest / "motion.mp4"),
            ],
            check=True,
        )
        (dest / "motion.mp4").replace(HERE / "motion.mp4")


def alpha(scene, cam, start, end, dest):
    if not FIRST <= start <= end <= LAST:
        raise ValueError(f"Use frames {FIRST}–{LAST}")
    dest.mkdir(parents=True, exist_ok=True)
    paths = {f: dest / f"lion-{cam:02d}-{f:04d}.png" for f in range(start, end + 1)}
    for p in paths.values():
        if p.exists():
            raise FileExistsError(p)
    scene.render.engine = "CYCLES"
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    for ob in scene.objects:
        if ob.type == "MESH" and ob.parent is None:
            if ob.name.startswith("Floor"):
                ob.is_shadow_catcher = True
            else:
                ob.hide_render = True
    for f, p in paths.items():
        frame(scene, cam, f, p)


def stills(scene):
    workbench(scene)
    rows = [(212, (7, 1, 5)), (233, (1, 2, 4)), (243, (3, 2, 5)), (334, (1, 8, 6))]
    labels = ["", "TRACK", "SIDE", "FRONT", "REAR", "TOP", "DOOR", "PORTRAIT", "GREETING"]
    w, h = 624, 351
    board = Image.new("RGB", (w * 3 + 32, (h + 8) * len(rows) + 8), "#131a21")
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=17)
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        for row, (f, views) in enumerate(rows):
            for i, cam in enumerate(views):
                scene.objects["Ball • rolling target"].hide_render = cam in (3, 4, 5, 7)
                file = Path(tmp) / "frame.png"
                frame(scene, cam, f, file)
                x, y = 8 + i * (w + 8), 8 + row * (h + 8)
                with Image.open(file) as image:
                    board.paste(image.resize((w, h), Image.Resampling.LANCZOS), (x, y))
                draw.text((x + 13, y + 12), f"F{f}   /   {labels[cam]}", font=font, fill="#e7e0d2")
    board.save(HERE / "angles.png")


def main():
    assert bpy.app.background, "Use standalone bpy, not an interactive Blender window"
    parser = argparse.ArgumentParser()
    options = parser.add_subparsers(required=True, dest="mode")
    options.add_parser("clip")
    options.add_parser("stills")
    a = options.add_parser("alpha")
    a.add_argument("start", type=int)
    a.add_argument("end", type=int)
    a.add_argument("directory", type=Path)
    a.add_argument("--cam", type=int, default=1, choices=range(1, 9))
    args = parser.parse_args()
    bpy.ops.wm.open_mainfile(filepath=str(HERE / "beast.blend"))
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.use_persistent_data = True
    if args.mode == "clip":
        clip(scene)
    elif args.mode == "alpha":
        alpha(scene, args.cam, args.start, args.end, args.directory.resolve())
    else:
        stills(scene)


if __name__ == "__main__":
    main()
