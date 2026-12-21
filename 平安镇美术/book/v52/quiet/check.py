"""Read back complete proofs and check matched details against clothed poses."""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
S = 2048 / 750


def crop(a, x, y, r, b):
    return a[round(y * S) : round(b * S), round(x * S) : round(r * S)]


def load(path):
    with Image.open(path) as im:
        assert im.format == "PNG" and im.size == (2048, 2048) and im.mode == "RGB", path
        a = np.array(im)
    assert min(a[:15].min(), a[-15:].min(), a[:, :15].min(), a[:, -15:].min()) > 175, (
        path
    )
    return a


def foot(a, left, right):
    return int(np.where(crop(a, left, 0, right, 750)[:, :, 1] < 100)[0].max())


def gold(a, boxes):
    total = 0
    for box in boxes:
        r, g, b = crop(a, *box).astype("i").transpose(2, 0, 1)
        total += np.count_nonzero((r > 200) & (g > 155) & (g - b > 74))
    return total


def check(folder):
    # Crop limits exclude the head, including the cream tips of the whiskers.
    for pose, eyes, toes, body in [
        (
            "01",
            (292, 215, 625, 311),
            [(100, 170), (270, 346), (390, 486), (512, 562)],
            [(80, 442, 344, 711), (325, 570, 503, 677), (441, 586, 560, 679)],
        ),
        (
            "02",
            (242, 264, 571, 402),
            [(237, 360), (473, 610)],
            [(40, 396, 189, 562), (192, 528, 635, 654), (630, 425, 711, 566)],
        ),
        (
            "07",
            (478, 381, 633, 454),
            [(260, 355), (418, 506), (636, 685)],
            [(75, 222, 383, 605), (315, 464, 447, 591)],
        ),
    ]:
        clothed = load(
            (folder if pose == "02" else ROOT.parent / "v51/art") / (pose + ".png")
        )
        bare = load(folder / ("off" + pose[-1] + ".png"))
        assert np.array_equal(crop(clothed, *eyes), crop(bare, *eyes)), pose
        assert gold(clothed, body) > 1000 and gold(bare, body) == 0, pose
        base = [foot(clothed, *span) for span in toes]
        out = [foot(bare, *span) for span in toes]
        assert max(abs(x - y) for x, y in zip(base, out, strict=True)) <= 2, pose
        if pose == "02":
            assert base == out and 40 <= out[0] - out[1] <= 50
            assert np.array_equal(
                crop(clothed, 379, 548, 447, 591), crop(bare, 379, 548, 447, 591)
            )
        print(pose, base, out)
    for name in ("02", "off1", "off2", "off7"):
        path = folder / (name + ".png")
        raw = path.read_bytes()
        assert raw == (ROOT / "art" / path.name).read_bytes(), path
        print(name, sha256(raw).hexdigest()[:12])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "art")
    check(parser.parse_args().out)
