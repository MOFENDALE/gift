"""python -B 平安镇美术/pixel/v26/shen/render.py E:/礼临时工作区/V26/gate"""

from hashlib import sha256
from pathlib import Path
from sys import argv

from paint import CUES, FAR, NEAR, actor, tween
from PIL import Image, ImageDraw
from room import gate


def compose(f):
    edge, root, *_ = tween(CUES, f)
    person = actor(f)
    mask = person.getchannel('A')
    ImageDraw.floodfill(mask, (116, 99), 0)
    assert mask.getbbox() is None, ('disjoint', f)
    gap = root - 120 + person.getbbox()[0] - edge
    # 末拍迎客时掌心朝上探出洞外，已不再是扣门手。
    if f <= 86:
        assert (gap <= 0) == (16 <= f <= 51), ('door contact', f, gap)
    support = [tween(track, f)[1] == 0 for track in (NEAR, FAR)]
    assert any(support), ('no support', f)
    if f in (25, 31, 36, 42):
        assert all(support), ('weight transfer', f)
    im = gate(edge)
    d = ImageDraw.Draw(im)
    for track, x, y in [(FAR, -27, 385), (NEAR, 7, 390)]:
        anchor, lift = tween(track, f)
        if lift == 0:
            d.line((anchor + x - 14, y, anchor + x + 20, y), '#241728', 2)
            d.line((anchor + x - 9, y + 1, anchor + x + 15, y + 1), '#422437')
    im.alpha_composite(person, (root - 120, 151))
    return im


def render(folder):
    folder.mkdir(parents=True, exist_ok=True)
    hashes = set()
    total = sha256()
    hold = None
    for f in range(96):
        im = compose(f)
        assert im.getbbox() == (432, 0, 960, 540), f
        assert im.getchannel('A').histogram()[1:255] == [0] * 254
        path = folder / f'{f:03}.png'
        im.save(path)
        with Image.open(path) as test:
            raw = test.tobytes()
            assert test.mode == 'RGBA' and test.size == (960, 540) and raw == im.tobytes(), f
            total.update(raw)
            digest = sha256(raw).digest()
            if f == 91:
                hold = digest
            if f > 91:
                assert digest == hold, ('final hold', f)
            hashes.add(digest)
    print(len(hashes), 'distinct / 96', total.hexdigest())


if __name__ == '__main__':
    render(Path(argv[1]))
