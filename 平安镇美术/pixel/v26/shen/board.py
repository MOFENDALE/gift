"""八姿取演员原格，放大只用整倍最近邻。"""

from paint import HERE, POSES, actor
from PIL import Image, ImageDraw, ImageFont


def build():
    sheet = Image.new('RGB', (2016, 2048), '#201e30')
    draw = ImageDraw.Draw(sheet)

    def label(x, y, value, size, color='#f1dcc0', face='msyh.ttc'):
        draw.text((x, y), value, font=ImageFont.truetype(face, size), fill=color, anchor='lm')

    label(72, 82, '沈阿婆', 76, face='simkai.ttf')
    label(348, 88, '七十二岁　／　绣娘　　·　　冬日应门　　按姿态排列，非连续帧', 32)
    label(1518, 85, '平 安 镇     ·     沈 阿 婆', 28, '#dcac74')
    draw.line((72, 152, 1944, 152), '#906351', 3)
    for i, (f, name) in enumerate(POSES):
        x, y = 72 + 472 * (i % 4), 196 + 804 * (i // 4)
        im = actor(f)
        crop = im.crop((18, 8, 168, 248)).resize((450, 720), 0)
        draw.rectangle((x, y, x + 449, y + 719), '#615867')
        draw.line((x, y + 696, x + 449, y + 696), '#94808a', 2)
        sheet.paste(crop, (x, y), crop)
        label(x + 20, y + 43, f'{i + 1:02d}', 28, '#fed69a')
        label(x + 20, y + 754, name, 32)
        label(x + 306, y + 754, 'F 091–095' if f == 95 else f'F {f:03d}', 24, '#c99974')
    for j, (f, name) in enumerate(
        ((16, '搭'), (19, '扣'), (62, '并'), (63, '根'), (71, '展'), (79, '招'), (89, '翻'), (91, '迎'))
    ):
        x, y = 151 + 229 * j, 1816
        im = actor(f)
        a, b = [(52, 99), (51, 100), (62, 100), (61, 93), (65, 70), (70, 74), (46, 101), (42, 105)][j]
        patch = im.crop((a - 18, b - 18, a + 18, b + 18)).resize((180, 180), 0)
        draw.rectangle((x, y, x + 179, y + 179), '#504958')
        sheet.paste(patch, (x, y), patch)
        label(x - 38, y + 90, name, 26, '#ffdc9e')
    sheet.save(HERE / 'board.png')


if __name__ == '__main__':
    actor().save(HERE / 'stand.png')
    build()
