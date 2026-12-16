"""在 pixel/v29 运行 python -B -m mom.export 临时目录。"""

import csv
import sys
from math import dist
from pathlib import Path

from PIL import Image, ImageChops

from .draft import volume
from .paint import actor, link
from .pose import bridge, turn


def row(p):
    record = {"frame": p.frame, "x": p.root[0], "y": p.root[1]}
    for name, z in zip(("far", "near"), p.legs):
        for suffix, coord in [
            ("X", z.foot.x),
            ("Y", z.foot.y),
            ("Lift", z.foot.lift),
            ("Pitch", z.foot.pitch),
            ("Yaw", z.foot.yaw),
        ]:
            record[name + suffix] = coord
    record.update(
        mx=p.legs[0].wrist[0],
        my=p.legs[0].wrist[1],
        stage=p.grip,
        hipYaw=p.hip_angle,
        chestYaw=p.chest_angle,
        faceYaw=p.head_angle,
        tilt=p.pitch,
        mood=p.mood,
        gaze=p.gaze,
        lid=p.lid,
    )
    for key in ("pelvis", "waist", "lower", "upper", "collar", "neck", "skull", "chin"):
        record[key + "X"], record[key + "Y"] = getattr(p, key)
    for name, z in zip(("far", "near"), p.legs):
        for key in (
            "hip",
            "knee",
            "ankle",
            "blade",
            "shoulder",
            "elbow",
            "wrist",
            "tip",
        ):
            record[name + key + "X"], record[name + key + "Y"] = getattr(z, key)
    return record


def verify(p, images, prev):
    a = images.get("mom", images.get("momTurn"))
    left, top, right, bottom = a.getbbox()
    assert min(left, top, a.width - right, a.height - bottom) > 0, p.frame
    assert bottom - 1 == max(z.foot.sole[1] for z in p.legs), p.frame
    assert any(z.foot.lift == 0 for z in p.legs), p.frame
    for i, z in enumerate(p.legs):
        x, y = z.foot.sole
        assert a.crop((x - 17, y, x + 18, y + 1)).getbbox(), (p.frame, i)
        assert (
            26 < dist(z.shoulder, z.elbow) < 47 and 14 < dist(z.elbow, z.wrist) < 46
        ), (p.frame, i)
        if prev:
            old = prev.legs[i]
            if not z.foot.lift and not old.foot.lift:
                assert z.foot.sole == old.foot.sole, (p.frame, i)
            assert dist(z.wrist, old.wrist) < 11, (p.frame, i)
    if "grip" in images:
        g = images["grip"]
        if p.frame < 308:
            from kid.timing import anchors

            x, y = p.legs[0].wrist
            assert (x + 18, y + 16) == tuple(anchors(p.frame)[2:4])
            assert (
                ImageChops.multiply(a.getchannel("A"), g.getchannel("A")).histogram()[
                    255
                ]
                >= 42
            ), p.frame
        else:
            assert g.getbbox() is None


def export(root, only_turn=False):
    for path in ("mom", "baseMom", "momTurn", "grip"):
        (root / path).mkdir(exist_ok=True, parents=True)
    for pose, n, size, filename in [
        (bridge, 510, (960, 540), "exposure"),
        (turn, 240, (480, 360), "turn"),
    ]:
        if only_turn and pose != turn:
            continue
        rows = []
        prev = None
        for f in range(n):
            p = pose(f)
            rows.append(row(p))
            a = actor(p, size)
            images = (
                {"momTurn": a}
                if pose == turn
                else {"mom": a, "baseMom": volume(p, size), "grip": link(p, size)}
            )
            verify(p, images, prev)
            prev = p
            for folder, im in images.items():
                path = root / folder / f"{f:03}.png"
                im.save(path, compress_level=2)
                with Image.open(path) as read:
                    assert (
                        read.size == size
                        and read.mode == "RGBA"
                        and read.tobytes() == im.tobytes()
                    ), path
                    assert not any(read.getchannel("A").histogram()[1:255]), path
        with Path(__file__).with_name(filename + ".csv").open("w", newline="") as file:
            writer = csv.DictWriter(file, rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    export(Path(sys.argv[1]))
