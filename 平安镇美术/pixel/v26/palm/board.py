"""在 v26 目录下运行 python -m palm.board，验原格并重出看板。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import CELLS, INK, hand

STAND = [(n, key) for n in (16, 24, 32) for key in ('relax', 'far')]
TURN = [(24, 'lift'), (24, 'lift2')] + [(24, f'wave{i}') for i in range(9)]
TOUCH = [(24, key) for key in ('rest', 'waist', 'offer', 'grip0', 'grip1', 'grip2')]


def check():
    assert set(CELLS) == set(STAND + TURN + TOUCH)
    for n, key in CELLS:
        im = hand(key, n)
        assert im.size == (80, 80) and im.mode == 'RGBA'
        mask = im.getchannel('A')
        assert mask.getextrema() == (0, 255) and len(mask.getcolors()) == 2
        assert mask.getpixel((40, 40)), key
        if key.startswith('grip'):
            assert all(mask.getpixel((x, 56)) for x in range(56, 61))
        if (n, key) in STAND:
            assert im.getbbox()[1::2] == (36, 40 + n)
        if key.startswith('wave'):
            assert im.getbbox()[1] == (18, 17, 16, 16, 16, 17, 19, 22, 24)[int(key[-1])]
        # 从腕根和外底各灌一次，查孤粒和不该封口的指缝。
        ImageDraw.floodfill(mask, (40, 40), 128)
        ImageDraw.floodfill(mask, (0, 0), 128)
        assert mask.getextrema() == (128, 128), (n, key)


def board():
    page = Image.new('RGB', (2160, 2030), '#182635')
    draw = ImageDraw.Draw(page)
    paper, gold, pale = '#ffead0', '#ffbd72', '#b4d5d7'

    def label(x, y, text, size, color=paper, anchor='lm', face='msyh.ttc'):
        font = ImageFont.truetype(face, size)
        draw.text((x, y), text, font=font, anchor=anchor, fill=color)

    def pose(item, x, y, scale):
        n, key = item
        im = hand(key, n)
        box = im.getbbox()
        ink = im.crop(box)
        if scale > 1:
            ink = ink.resize((ink.width * scale, ink.height * scale), Image.Resampling.NEAREST)
        page.paste(ink, (x + (box[0] - 40) * scale, y + (box[1] - 40) * scale), ink)

    def section(y, number, title, note):
        label(72, y, number, 28, gold, face='georgia.ttf')
        label(142, y, title, 44, face='simkai.ttf')
        label(2088, y, note, 28, pale, 'rm')

    label(70, 85, '林晚娘   /   牵与招', 74, face='simkai.ttf')
    label(2088, 60, '平 安 镇     ·     人 物 原 画      /      V 2.6', 26, gold, 'rm')
    label(2088, 111, '身高 240    ·    头高 35    ·    基准手长 24', 28, paper, 'rm')
    draw.line((72, 167, 2088, 167), '#566271', 2)
    section(230, '01', '垂手，近背远侧', '三档独绘    /    每组左为近手，右为远手    /    ×10')
    for i, item in enumerate(STAND):
        n, key = item
        x = 240 + i * 336
        pose(item, x - 30, 353, 10)
        label(x, 724, f'{key}  ·  {n}', 29, pale, 'mm', 'consola.ttf')

    draw.rectangle((0, 785, 2159, 1305), '#203a43')
    section(847, '02', '掌先翻，指再收', '同一腕线    /    先抬臂，再露掌。拇指留在外侧，指腹回勾。   ×8')
    for i, item in enumerate(TURN):
        x = 158 + i * 184
        pose(item, x - (36 if i < 2 else 0), 1100, 8)
        label(x, 1267, item[1], 27, gold if i == 6 else pale, 'mm', 'consola.ttf')

    section(1372, '03', '阿禾，把手给娘', '左三式为单手    /    右三式为母女同格，两个腕点固定    /    ×9')
    for i, (item, text) in enumerate(zip(TOUCH, ('松指', '搭腰', '递手', '斜入', '压拇', '回扣'))):
        x = 240 + i * 336
        pose(item, x - (20 if not i else 71), 1510, 9)
        label(x, 1738, text, 33, paper, 'mm')
        label(x, 1784, item[1], 26, pale, 'mm', 'consola.ttf')

    draw.line((72, 1841, 2088, 1841), '#566271', 2)
    label(72, 1905, '原寸   /   ×1', 28, gold)
    for i, item in enumerate(STAND + TURN + TOUCH):
        pose(item, 315 + i * 79, 1905, 1)
    label(72, 1983, '母腕 (40, 40)    ·    阿禾腕 (58, 56)    ·    80 × 80 透明原格，未加袖口', 26, pale)
    for i, color in enumerate(INK.values()):
        x = 1788 + 51 * i
        draw.rectangle((x, 1968, x + 44, 1997), color)
    page.save(Path(__file__).with_name('board.png'))


if __name__ == '__main__':
    check()
    board()
