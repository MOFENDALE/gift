"""Repaint one plate outside the checkout, using local sd-cli and archived lossless inputs."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image

BOOK = Path(__file__).resolve().parent
MASTER = BOOK.parent / "v41/art/C.png"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for buf in iter(lambda: src.read(2**20), b""):
            h.update(buf)
    return h.hexdigest()


def paper_cleanup(info):
    # Only remove a spurious foot or ear; all remaining ink comes from the source.
    mask = BOOK / info["mask"]
    if digest(mask) != info["mask_sha256"]:
        raise ValueError(mask)
    src = info["inputs"][0][0]
    with Image.open(BOOK / "art" / f"{src}.png") as source, Image.open(mask) as matte:
        clean = source.copy()
        x, y, end_x, end_y = info["area"]
        a, b = info["paper"]
        paper = source.crop((a, b, a + end_x - x, b + end_y - y))
        clean.paste(paper, (x, y), matte.crop(info["area"]))
    return clean


def main():
    data = json.loads((BOOK / "recipes.json").read_text(encoding="utf8"))
    plates = data["plates"]
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name", nargs="?", choices=plates)
    cli.add_argument("--exe", type=Path)
    args = cli.parse_args()
    if digest(MASTER) != data["master"]:
        raise ValueError("Unexpected master")
    if {p.stem for p in (BOOK / "art").glob("*.png")} != set(plates):
        raise ValueError("Missing or unlisted artwork")
    seen = {"master"}
    for key, info in plates.items():
        if info["file"] != f"art/{key}.png" or not info["inputs"]:
            raise ValueError(key)
        if any(src not in seen for src, _ in info["inputs"]):
            raise ValueError(f"Invalid reference chain: {key}")
        seen.add(key)
        path = BOOK / info["file"]
        with Image.open(path) as pic:
            pic.load()
            assert pic.size == (info["size"],) * 2 and pic.format == "PNG"
            if "mask" in info and paper_cleanup(info).tobytes() != pic.tobytes():
                raise ValueError("Paper repair differs from the saved image")
        if digest(path) != info["sha256"]:
            raise ValueError(path)
    print(f"C + {len(plates)} originals verified")
    if not args.name:
        return
    if BOOK.parents[2] in [Path.cwd(), *Path.cwd().parents]:
        cli.error("Use an external working directory for rendering")
    info = plates[args.name]
    if "mask" in info:
        with Path(f"{args.name}.png").open("xb") as destination:
            paper_cleanup(info).save(destination, format="PNG")
        return
    if not args.exe or not args.exe.is_file():
        cli.error("Specify the path to sd-cli with --exe")
    for model, sha in data["weights"].items():
        if digest(Path(model)) != sha:
            raise ValueError(model)
    inputs = []
    output = f"{args.name}.png"
    if Path(output).exists():
        raise FileExistsError(output)
    for src, edge in info["inputs"]:
        im = Image.open(MASTER if src == "master" else BOOK / plates[src]["file"])
        im.thumbnail((edge, edge), Image.Resampling.LANCZOS)
        ref = f"{src}-{edge}.png"
        if Path(ref).exists():
            if Image.open(ref).tobytes() != im.tobytes():
                raise ValueError(ref)
        else:
            im.save(ref)
        inputs.extend(["-r", ref])
    size = str(info["size"])
    subprocess.run(
        [
            args.exe,
            *data["flags"],
            *inputs,
            "-p",
            info["prompt"],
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
            str(info["seed"]),
            "-o",
            output,
        ],
        check=True,
    )
    print(output, digest(Path(output)))


if __name__ == "__main__":
    main()
