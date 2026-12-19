"""Verify saved input/output plates, or repeat one edit using V4.2's external weights."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "v42"
BASE = json.loads((PREV / "recipes.json").read_text(encoding="utf8"))
PLATES = json.loads((HERE / "recipes.json").read_text(encoding="utf-8-sig"))
CROPS = {"rib": ("flank", (107, 310, 500, 703)), "box": ("sbare", (80, 379, 589, 888))}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def reference(spec):
    name = spec["reference"]
    src, box = CROPS.get(name, (name, None))
    if src in PLATES:
        path = HERE / "source" / f"{src}.png"
    else:
        info = BASE["plates"][src]
        path = PREV / info["file"]
        if digest(path) != info["sha256"]:
            raise ValueError(path)
    with Image.open(path) as pic:
        im = pic.crop(box) if box else pic.copy()
    im.thumbnail((spec["edge"],) * 2, Image.Resampling.LANCZOS)
    return im


def verify():
    assert {p.stem for p in (HERE / "source").glob("*.png")} == set(PLATES)
    assert digest(HERE.parent / "v41/art/C.png") == BASE["master"]
    for key, spec in PLATES.items():
        file = HERE / "source" / f"{key}.png"
        with Image.open(file) as im:
            im.load()
            assert im.size == (spec["size"],) * 2 and digest(file) == spec["sha256"], (
                file
            )
        assert reference(spec).width <= spec["edge"]
    print("C and", len(PLATES), "lossless plates / source links verified")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name", nargs="?", choices=PLATES)
    cli.add_argument("--exe", type=Path)
    args = cli.parse_args()
    verify()
    if args.name:
        if Path.cwd().is_relative_to(HERE.parents[2]):
            cli.error("Render in a temporary folder outside the checkout")
        if not args.exe or not args.exe.is_file():
            cli.error("Supply --exe path to sd-cli")
        for filename, expected in BASE["weights"].items():
            if digest(Path(filename)) != expected:
                raise ValueError(filename)
        spec = PLATES[args.name]
        ref = Path(args.name + "-input.png")
        dest = Path(args.name + ".png")
        if dest.exists():
            raise FileExistsError(dest)
        with ref.open("xb") as f:
            reference(spec).save(f, format="PNG")
        size = str(spec["size"])
        subprocess.run(
            [
                args.exe,
                *BASE["flags"],
                "-r",
                ref,
                "-p",
                spec["prompt"],
                "-W",
                size,
                "-H",
                size,
                "--steps",
                "4",
                "--cfg-scale",
                "1",
                "--sampling-method",
                "euler",
                "-s",
                str(spec["seed"]),
                "-o",
                dest,
            ],
            check=True,
        )
        print(dest, digest(dest))
