"""Replay a model pass in a new folder. Originals and weights are never written."""

import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path

from PIL import Image

BOOK = Path(__file__).resolve().parents[1]


def main():
    data = json.loads((BOOK / "process/recipes.json").read_text(encoding="utf8"))
    model = json.loads((BOOK.parent / "v42/recipes.json").read_text(encoding="utf8"))
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name", choices=data["edits"])
    cli.add_argument("--work", required=True, type=Path)
    cli.add_argument(
        "--tools", required=True, type=Path, help="External parent of V33 and V42"
    )
    cli.add_argument("--run", action="store_true")
    opt = cli.parse_args()
    work = opt.work.resolve()
    if work.is_relative_to(BOOK.parents[2]):
        cli.error("Choose a new folder outside the project")
    work.mkdir(parents=True, exist_ok=False)
    tools = opt.tools.resolve()

    def image(key):
        path, digest = data["images"][key]
        f = BOOK / path
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(f)
        return f

    entry = data["edits"][opt.name]
    args = [str(tools / "V33/vk/sd-cli.exe")]
    if "-i" in entry:
        args += entry[1:]
        args[2] = os.path.relpath(tools / "V33/art.safetensors", work)
        n = args.index("-i") + 1
        (work / args[n]).write_bytes(image(Path(args[n]).stem).read_bytes())
    else:
        name, refs, text, seed, size, edge = entry
        args += [
            os.path.relpath(tools / "V42" / f, work) if f in model["weights"] else f
            for f in model["flags"]
        ]
        for spec in refs.split("+"):
            key, _, length = spec.partition(":")
            width = int(length or edge)
            with Image.open(image(key)) as pic:
                pic.thumbnail((width, width), Image.Resampling.LANCZOS)
                target = f"{key}-{width}.png"
                pic.save(work / target)
            args += ["-r", target]
        args += [
            "-p",
            text,
            "-W",
            str(size),
            "-H",
            str(size),
            "--steps",
            "4",
            "--cfg-scale",
            "1",
            "--sampling-method",
            "euler",
            "-s",
            str(seed),
            "-o",
            name + ".png",
        ]
    assert args[args.index("-o") + 1] == opt.name + ".png"
    (work / "argv.json").write_text(json.dumps(args, indent=2), encoding="utf8")
    if opt.run:
        subprocess.run(args, cwd=work, check=True)
        fresh = work / (opt.name + ".png")
        with Image.open(fresh) as im, Image.open(image(opt.name)) as original:
            # PNG parameters can contain different local filenames.
            matches = (
                im.size == original.size
                and im.convert("RGB").tobytes() == original.convert("RGB").tobytes()
            )
        print(
            opt.name,
            hashlib.sha256(fresh.read_bytes()).hexdigest(),
            "matches archive RGB" if matches else "review new sample",
        )


if __name__ == "__main__":
    main()
