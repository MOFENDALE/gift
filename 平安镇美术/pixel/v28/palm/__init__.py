"""林晚娘手稿；原生 80 方，腕根 (40,40)，儿童回握时 (58,56)。"""
from PIL import Image

from .contact import INK, child_wrist, grip, stamp
from .dots import POSES

__all__ = ['INK', 'child_wrist', 'grip', 'hand']


def hand(key='relax'):
    if key == 'offer':
        return grip(7, 'mother')
    if key == 'hold':
        return grip(1, 'mother')
    if key == 'held':
        a = Image.new('RGBA', (80, 80))
        a.paste(grip(1, 'child'), (-18, -16))
        return a
    return stamp(Image.new('RGBA', (80, 80)), *POSES[key])
