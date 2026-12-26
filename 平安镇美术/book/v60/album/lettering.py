"""从 V5.7 已用的霞鹜文楷补齐六狮题签。OFL 见 ../../v57/fonts/Kai.txt。"""

import re
import sys
from hashlib import sha256
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
SOURCE = "F4B8A34D1F838FE411540CB7C97B1C384AC9738A876C4104500BC42508B2312A"


def lettering(original, output):
    if sha256(original.read_bytes()).hexdigest().upper() != SOURCE:
        raise ValueError("请使用 V5.7 的 LXGWWenKai-Medium 原件")
    root = HERE.parent
    pages = [
        "family.js",
        "index.html",
        "app.js",
        "store.js",
        "gifts/index.html",
        "album.html",
        "album/book.js",
        "album/compare.js",
        "../v58/library.js",
    ]
    used = "".join((root / name).read_text("utf8") for name in pages)
    used += "".join(
        script.read_text("utf8") for script in (root / "gifts").glob("*.js")
    )
    wanted = {ord(c) for c in re.findall(r"[\u4e00-\u9fff]", used)}
    base = TTFont(HERE / "../../v57/fonts/Kai.woff2").getBestCmap()
    original_font = TTFont(original, recalcTimestamp=False)
    cutter = subset.Subsetter()
    cutter.populate(unicodes=wanted.difference(base))
    cutter.subset(original_font)
    for item in original_font["name"].names:
        if item.nameID in (1, 3, 4, 6, 16):
            item.string = "PinganTitles".encode(item.getEncoding())
    original_font.flavor = "woff2"
    original_font.save(output)
    extra = TTFont(output).getBestCmap()
    assert wanted.difference(base) == set(extra)
    print(
        len(extra),
        "字",
        output.stat().st_size,
        "B",
        sha256(output.read_bytes()).hexdigest(),
    )


if __name__ == "__main__":
    lettering(
        Path(sys.argv[1]),
        Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "titles.woff2",
    )
