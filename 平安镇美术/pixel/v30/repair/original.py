"""单独复烘基线，锁住旧手与旧衣的同窗对照。"""

import sys
from hashlib import sha256
from pathlib import Path

from v29.kid import acting, paint


def render(work):
    dest = work / "kidOld"
    dest.mkdir(exist_ok=True)
    h = sha256()
    targets = acting.cheeks()
    for f in range(510):
        p = acting.pose(f, targets)
        im = paint.frame(p, paint.draw(p)[0])
        h.update(im.tobytes())
        im.save(dest / f"{f:03}.png", compress_level=2)
    assert (
        h.hexdigest()
        == "74012e13c49a869641bcc3ab79c80afc802f7449e281128c8bdd7fb5f00068ed"
    )
    print("Old", h.hexdigest())


if __name__ == "__main__":
    render(Path(sys.argv[1]))
