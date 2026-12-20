"""Decode all pairs. Optionally write comparison strips outside the repo."""

import sys
from pathlib import Path

from robe import HERE, cv, film, np

LENGTH = {
    **film.LENGTH,
    "03": 180,
    "04": 180,
    "05": 165,
    "06": 210,
    "07": 240,
    "08": 195,
}
STUDY = {
    "home": [
        0,
        52,
        97,
        118,
        127,
        138,
        145,
        152,
        166,
        205,
        212,
        246,
        310,
        348,
        374,
        382,
        431,
        455,
        482,
        539,
    ],
    "05": [0, 22, 42, 55, 65, 70, 77, 85, 97, 108, 129, 164],
    "03": [0, 43, 55, 63, 79, 91, 107, 146],
    "04": [0, 43, 69, 94, 114, 128, 152, 179],
    "06": [0, 50, 74, 90, 120, 128, 132, 145, 152, 161, 190, 209],
    "07": [2, 58, 94, 144, 167, 185, 202, 239],
    "08": [0, 44, 74, 88, 95, 107, 135, 194],
}


def check(folder=None):
    from deliver import read

    for name, n in LENGTH.items():
        strip = []
        seam = []
        samples = STUDY.get(name, [0, n // 3, 2 * n // 3, n - 1])
        path = name + ".mp4"
        margins = []
        for f, (old, new) in enumerate(
            zip(
                read(HERE.parent / "v45" / path, n, 1920),
                read(HERE / path, n, 1920),
                strict=True,
            )
        ):
            x, y, w, h = cv.boundingRect(cv.inRange(new, (0, 0, 0), (180, 160, 255)))
            assert w > 450 and h > 320, (name, f)
            margins.append(min(x, y, 1920 - x - w, 1080 - y - h))
            if name == "idle" and f == 0:
                rest = new
            if (f == n - 1 and name in ("idle", "01", "02")) or (
                name == "02" and f == 0
            ):
                seam.append(round(cv.absdiff(new, rest).mean(), 3))
                assert seam[-1] < 1, (name, seam)
            if f in samples:
                assert cv.absdiff(old, new).max() > 45, (name, f, "unchanged")
                if folder:
                    tile = cv.resize(new, (424, 239), interpolation=cv.INTER_AREA)
                    cv.putText(
                        tile,
                        str(f),
                        (4, 19),
                        cv.FONT_HERSHEY_SIMPLEX,
                        0.48,
                        (40, 53, 119),
                    )
                    strip.append(tile)
        if name != "07":
            assert min(margins) > 2, (name, min(margins))
        if strip:
            board = np.vstack(
                [np.hstack(strip[j : j + 4]) for j in range(0, len(strip), 4)]
            )
            (folder / (name + ".jpg")).write_bytes(
                cv.imencode(".jpg", board, [cv.IMWRITE_JPEG_QUALITY, 95])[1].tobytes()
            )
        print(name, n, min(margins), seam, flush=True)
    print("frames per edition", sum(LENGTH.values()))


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
