"""同一机位抽五拍。上排原步，下排当前成片。"""

import json
import sys
from pathlib import Path

from windows import grid

ROOT = Path(__file__).resolve().parents[1]
POSES = {
    "gold": [168, 192, 219, 272, 368],
    "white": [232, 247, 279, 307, 335],
    "red": [246, 269, 289, 305, 326],
    "black": [226, 264, 280, 306, 339],
    "jade": [260, 282, 315, 351, 361],
    "pink": [274, 301, 320, 339, 358],
}


def plate(out):
    library, plan = {}, []
    for label, path in (("f36ede4", "review/stride/tracks.js"), ("new", "shows.js")):
        shows = json.loads((ROOT / path).read_text("utf8").split("=", 1)[1])
        for lion in POSES:
            film = (
                ROOT / "films" / lion / "greet.webm"
                if label == "new"
                else ROOT / "review/stride" / f"{lion}.webm"
            )
            shot = {"src": film, "n": shows[lion]["n"]}
            library.setdefault(lion, {})[label] = shot
    for lion, frames in POSES.items():
        old, new = library[lion].values()
        assert old["n"] == new["n"] and frames[-1] < new["n"]
        for label in library[lion]:
            plan.append([lion, label, frames, (0, 0, 960, 540)])
    grid(library, plan, out, 448, (255, 242, 212))


if __name__ == "__main__":
    plate(Path(sys.argv[1]))
