"""互动道具，原位叠在 960×540 的直通 RGBA 角色图上。"""

import sys
from pathlib import Path

book = str(Path(__file__).resolve().parents[2])
if book not in sys.path:
    sys.path.append(book)

from .landing import drum, posts  # isort: skip
from .hanging import hanging  # isort: skip
from .peach import pink  # isort: skip
from .winter import trail  # isort: skip


def draw(rgba, lion, f, info):
    if lion == "black":
        drum(rgba, f)
    elif lion == "jade":
        posts(rgba)
    elif lion == "white":
        trail(rgba, f, info["prints"])
    if lion == "pink":
        pink(rgba, f, info)
    else:
        hanging(rgba, lion, f, info)
    return rgba
