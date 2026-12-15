"""从锁定的 V2.1 图集取完整原格，包括透明区 RGB；默认只校验。"""

from pathlib import Path
import sys
from PIL import Image

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from reference.board import old

poses = dict(stand=180, tilt=300, ball=217, joy=339, up=324)


def verify(write=False):
    for name, frame in poses.items():
        src = old(frame)
        dest = root / "O" / f"{name}.png"
        if write:
            dest.parent.mkdir(exist_ok=True)
            src.save(dest)
        with Image.open(dest) as saved:
            assert saved.mode == "RGBA" and saved.size == (192, 192)
            assert src.tobytes() == saved.tobytes(), name
        print(name, frame, src.getbbox())


if __name__ == "__main__":
    verify(sys.argv[1:] == ["--extract"])
