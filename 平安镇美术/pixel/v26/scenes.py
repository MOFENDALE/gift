"""合影与历史对照。子进程隔离旧稿脚本的同名 ink、actor 模块。"""

import subprocess
import sys

from PIL import Image

from acting import bridge
from he import child
from he.board import pose
from he.timing import anchors
from plates import paper, put, root, text
from stage import first, floor, lion, person, tint


def isolated(path, code):
    subprocess.run([sys.executable, "-B", "-c", code, str(root)], cwd=path, check=True)


def sheets():
    for i, k in enumerate(("stand", "stop", "look", "tug", "point", "hide", "peek", "wave")):
        if i:
            pose(k).save(root / f"he/{k}.png")
    isolated(
        root / "shen",
        """from paint import actor,POSES,HERE
for (f,title),key in zip(POSES,'stand hold push lean see wave smile bend'.split()):
 if f: actor(f).save(HERE/(key+'.png'))""",
    )


def history():
    isolated(
        root.parent / "v24/family",
        """from board import solo
import sys
from pathlib import Path
from PIL import Image
out=Image.new('RGBA',(600,330))
for i,p in enumerate((solo(False,2),solo(True,2),Image.open('../granny/stand.png'))):
 p=p.crop(p.getbbox());assert p.width<=200
 out.paste(p,(200*i+100-p.width//2,326-p.height))
out.save(Path(sys.argv[1])/'old.png')""",
    )
    a = paper(
        1980,
        956,
        "从旧画到新装    /    三代人",
        "每对同等可见身高，左为 V2.4 独立站姿，右为 V2.6。只为比较统一身高，不是原格或相同骨架。",
    )
    for i, (key, h) in enumerate([("lin/B", 720), ("he/stand", 462), ("shen/stand", 666)]):
        old = Image.open(root / "old.png").crop((i * 200, 0, i * 200 + 200, 330))
        for j, p in enumerate([old, Image.open(root / (key + ".png"))]):
            p = p.crop(p.getbbox())
            x = i * 660 + j * 322 + 165
            put(a, p.resize((round(p.width * h / p.height), h), 0), x, 862 - h)
            text(a, x - 60, 885, ["旧　2.4", "新　2.6"][j], 25)
    a.save(root / "compare.png")


def door(f, g):
    a = floor(f)
    tint(a, 427, 386, 184, 85, (54, 20, 4))
    lion(a, "up", 311, 397, True)
    a.paste(g, (0, 0), g)
    return a


def scenes(gate):
    first()
    sheets()
    history()
    a = floor(12)
    person(a, pose("point"), 367)
    lion(a, "stand", 560)
    a.save(root / "child.png")
    a = floor(20)
    person(a, Image.open(root / "shen/bend.png"), 577)
    lion(a, "joy", 359, 395, True)
    a.save(root / "elder.png")
    a = floor(32)
    person(a, Image.open(root / "lin/down.png"), 270, 389)
    person(a, pose("wave"), 371, 409)
    person(a, Image.open(root / "shen/bend.png"), 698, 388)
    lion(a, "tilt", 527, 411)
    a.save(root / "world.png")
    k = Image.new("RGBA", a.size)
    x, y, *_ = anchors(104)
    k.paste(child(104), (x - 120, y - 240))
    bridge(104, k).save(root / "bridge.png")
    door(71, Image.open(gate / "071.png")).save(root / "door.png")


if __name__ == "__main__":
    from pathlib import Path

    scenes(Path(sys.argv[1]))
