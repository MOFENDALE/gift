"""从本轮演员序列原幅取格，逐粒对照源稿后用最近邻排关键板。"""

from pathlib import Path
from sys import argv

from PIL import Image, ImageDraw, ImageFont

from acting import actor
from paint27 import HERE

KEYS = [
    (0, '应门'),
    (20, '搭棱'),
    (25, '扣紧'),
    (31, '近脚让门'),
    (41, '远脚跟上'),
    (64, '门停'),
    (70, '认出'),
    (85, '笑迎'),
    (110, '开口招手'),
    (128, '再迎'),
    (185, '欠身还礼'),
    (200, '含笑等候'),
]
WRISTS = [
    (14, '收指'),
    (15, '露拇'),
    (18, '斜压'),
    (20, '初触'),
    (22, '绕棱'),
    (25, '收紧'),
    (75, '松开'),
    (79, '侧退'),
    (95, '起势'),
    (97, '翻平'),
    (102, '转腕'),
    (105, '叠指'),
    (110, '展掌'),
    (119, '内招'),
    (137, '再招'),
    (164, '托迎'),
]


def build(folder):
    board = Image.new('RGB', (2320, 3236), '#211e30')
    d = ImageDraw.Draw(board)

    def text(x, y, s, size=30, color='#f3debd', face='msyh.ttc'):
        d.text((x, y), s, font=ImageFont.truetype(face, size), anchor='lm', fill=color)

    text(72, 80, '沈阿婆', 80, face='simkai.ttf')
    text(366, 86, '冬日应门　 /　 七十二岁 · 绣娘', 36)
    text(1630, 86, '平 安 镇     V2.7      /      30 fps   ·   7 s', 30, '#e0ae77')
    d.line((72, 154, 2248, 154), '#a9704f', 3)
    for j, (f, name) in enumerate(KEYS):
        x = 72 + j % 4 * 550
        y = 190 + j // 4 * 795
        im, r = actor(f)
        with Image.open(folder / 'actor' / f'{f:03}.png') as src:
            a = r['hip'] - 120
            assert src.crop((a, 152, a + 240, 408)).tobytes() == im.tobytes()
        crop = im.crop((6, 8, 180, 248)).resize((522, 720), 0)
        d.rectangle((x, y, x + 521, y + 719), '#4b4559')
        d.line((x, y + 696, x + 521, y + 696), '#847387', 2)
        board.paste(crop, (x, y), crop)
        text(x + 25, y + 48, f'F{f:03}', 30, '#ebc28d')
        text(x + 5, y + 754, name, 34)
        support = {'both': '双撑', 'near': '近脚撑', 'far': '远脚撑'}[r['support']]
        text(x + 292, y + 754, '门缘 ' + str(r['edge']) + '　' + support, 24, '#d4a181')
    text(72, 2612, '扣门与招手', 44, face='simkai.ttf')
    text(380, 2612, '按手腕对齐　/　实景原格取样 4×', 26, '#deaf80')
    text(1608, 2612, '近脚落地  035 · 055　　　 远脚  045 · 064', 25, '#deaf80')
    for i, (f, name) in enumerate(WRISTS):
        _, r = actor(f)
        a, b = r['wristX'], r['wristY']
        with Image.open(folder / f'{f:03}.png') as src:
            patch = src.crop((a - 25, b - 25, a + 39, b + 27)).resize((256, 208), 0)
        x = 72 + (i % 8) * 274
        y = 2660 + (i // 8) * 270
        d.rectangle((x, y, x + 255, y + 207), '#4b4559')
        board.paste(patch, (x, y), patch)
        text(x + 21, y + 235, f'F{f:03}　{name}', 26)
    board.save(HERE / 'board.png')


if __name__ == '__main__':
    build(Path(argv[1]))
