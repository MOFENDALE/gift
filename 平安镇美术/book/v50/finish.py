"""Render the proof prints from archived whole-image paintings outside the checkout."""

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

BOOK = Path(__file__).resolve().parent


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def grade(pic, strength):
    # Vermilion proof curve. Preserve paper and highlights, reduce digital red clipping.
    rgb = np.array(pic.convert("RGB"), dtype=np.float32)
    r, g, b = rgb.transpose(2, 0, 1)
    red = np.clip((r - g - 34) / 120, 0, 1) * np.clip((r - b - 25) / 90, 0, 1)
    hot = np.clip((r - 140) / 108, 0, 1) * red
    rgb[:, :, 0] += (13 - r * 0.047 - 26 * hot) * strength
    rgb[:, :, 1] += (7 - g * 0.038 + 24 * hot + 5 * red) * strength
    rgb[:, :, 2] += (8 - b * 0.048 + 11 * hot + 6 * red) * strength
    return Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"))


def print_art(source, target, exe, strength):
    with tempfile.TemporaryDirectory(dir=target.parent) as working:
        folder = Path(working)
        (folder / "in.png").write_bytes(source.read_bytes())
        with (folder / "proof.log").open("wb") as log:
            subprocess.run(
                [
                    exe,
                    "-i",
                    "in.png",
                    "-o",
                    "proof.png",
                    "-s",
                    "4",
                    "-t",
                    "128",
                    "-n",
                    "realesrgan-x4plus-anime",
                    "-j",
                    "1:1:1",
                ],
                cwd=folder,
                stderr=log,
                check=True,
            )
        with Image.open(folder / "proof.png") as proof:
            im = proof.resize((2048, 2048), Image.Resampling.LANCZOS)
            grade(im, strength).save(target)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--exe", type=Path)
    cli.add_argument("--out", type=Path)
    cli.add_argument("names", nargs="*")
    args = cli.parse_args()
    data = json.loads((BOOK / "prints.json").read_text(encoding="utf8"))
    if args.exe:
        if not args.out or BOOK.parents[2] in [
            args.out.resolve(),
            *args.out.resolve().parents,
        ]:
            cli.error("Render to an external folder")
        args.out.mkdir(exist_ok=True, parents=True)
        if sha(args.exe.parent / "models/realesrgan-x4plus-anime.bin") != data["model"]:
            raise ValueError("Unexpected model")
    for name in args.names or data["prints"]:
        rec = data["prints"][name]
        source = BOOK / "source" / (name + ".png")
        target = (args.out if args.exe else BOOK / "art") / (name + ".png")
        if sha(source) != rec["input"]:
            raise ValueError(source)
        if args.exe:
            if target.exists():
                raise FileExistsError(target)
            print_art(source, target, args.exe.resolve(), rec["grade"])
        with Image.open(target) as result:
            assert result.size == (2048, 2048)
            result.load()
        if sha(target) != rec["output"]:
            raise ValueError(target)
        print(name, "OK")


if __name__ == "__main__":
    main()
