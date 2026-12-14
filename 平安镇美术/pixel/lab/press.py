"""V2.1 F234–245. Run with Python + Pillow + NumPy and Node on PATH."""
from io import BytesIO
import json
import sys
from pathlib import Path
import subprocess
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
ACTOR = HERE.parents[1] / 'actor'
SIZE = (240, 192)
FRAMES = range(234, 246)
# Ink, vermilion, fur, brass and jade. The same ramps throughout the action.
COLORS = '311f30 652c34 92373a c43732 ef523b ff8862 a8655c cd9180 f0caba fff6df 99472b d97638 f5b24d ffdb84 15404a 157973 39c5ae aad1c6'.split()
RGB = [tuple(bytes.fromhex(c)) for c in COLORS]
PAL = Image.new('P', (1, 1))
PAL.putpalette(bytes.fromhex(''.join(COLORS)))


def frames():
    motion = json.loads(subprocess.check_output(['node', '-p',
        "JSON.stringify(require('./motion.js'))"], cwd=ACTOR))
    assert (motion['size'], motion['cols']) == (192, 10)
    atlas = Image.open(ACTOR / 'lion1.png').convert('RGBA')
    for f in FRAMES:
        page, cell, dx, dy = motion['frames'][f]
        assert page == 1 and dy == 0 and 0 <= 80+dx <= 48
        u, v = cell % 10 * 192, cell // 10 * 192
        im = Image.new('RGBA', SIZE)
        im.paste(atlas.crop((u,v,u+192,v+192)), (80+dx,0))
        yield f, im


def limit(im):
    indexed = im.convert('RGB').quantize(palette=PAL, dither=Image.Dither.NONE)
    result = indexed.convert('RGBA')
    result.putalpha(im.getchannel('A'))
    return result


# Recut three toes as connected clusters. The sole holds while light recedes.
TOES = '''
......hhhhhggggg..........
.....hwwwhhhhhgggg........
....hwwwhhhhhhhhgggg......
...ghhhhhhggghhhhhggg.....
..ghhhddgggghhhhhhgggg....
..ghhddggggghhgddgggggg...
..ggddggggggggddgggggggd..
..ggddgggggggddgggggggdd..
..gddggggggggddgggggggdd..
.ddbggggggggddgggggggddb..
.dbbggggggggddggggggddbb..
.bbbddddddddbddgggdddbb...
.bbbbbbbbbbbbbbbbbbbbbbb..
'''.split()


def fix(f, im):
    base, patch = im.copy(), Image.new('RGBA', SIZE)
    if f == 236:
        assert im.getpixel((39,171))[3] == np.asarray(im)[170:173,38:41,3].sum() == 255
        base.putpixel((39,171), (0,0,0,0))
    if f >= 238:
        base.paste((0,0,0,0), (36,183,38,184))
        ink = dict(zip('bdghw', [RGB[i] for i in (1,11,12,13,9)]))
        for y, row in enumerate(TOES,177):
            for x, key in enumerate(row,36):
                if key == '.':
                    continue
                assert base.getpixel((x,y))[3] == 255
                if f >= 239 and y == 178 and key == 'w':
                    key = 'h'
                if 241 <= f <= 244 and y == 187 and key == 'g':
                    key = 'd'
                patch.putpixel((x,y), (*ink[key],255))
    return base, patch


def singles(im):
    # Same-color four-neighbour test: a warning, never a removal rule.
    a = np.array(im).view('<u4').reshape(SIZE[::-1])
    p = np.pad(a, 1)
    return int(((a >> 24 != 0) & (a != p[:-2,1:-1]) & (a != p[2:,1:-1])
                & (a != p[1:-1,:-2]) & (a != p[1:-1,2:])).sum())


def png(im):
    buf = BytesIO()
    im.save(buf, 'PNG')
    return buf.getvalue()


def onion(layers):
    # OpenRaster layers are top first. A new export must not replace artist edits.
    root = ET.Element('image', w='240', h='192', version='0.0.3')
    stack = ET.SubElement(root,'stack')
    merged = Image.new('RGBA', SIZE)
    path = OUT / 'press.ora'
    with ZipFile(path, 'x') as z:
        z.writestr('mimetype', 'image/openraster')
        for i,(name, im, opacity, visible) in enumerate(layers):
            src = f'data/{i}.png'
            z.writestr(src, png(im))
            ET.SubElement(stack,'layer',name=name,src=src,x='0',y='0',opacity=str(opacity),
                          visibility='visible' if visible else 'hidden')
        for _, im, opacity, visible in reversed(layers):
            if visible:
                top = im.copy()
                top.putalpha(top.getchannel('A').point(lambda a: round(a*opacity)))
                merged.alpha_composite(top)
        z.writestr('stack.xml',ET.tostring(root,encoding='utf-8'))
        z.writestr('mergedimage.png', png(merged))
        z.writestr('Thumbnails/thumbnail.png',png(merged))
    with ZipFile(path) as z:
        check = Image.new('RGBA', SIZE)
        for el in reversed(ET.fromstring(z.read('stack.xml')).findall('stack/layer')):
            with Image.open(BytesIO(z.read(el.get('src')))) as im:
                im.load()
                if el.get('visibility') == 'visible':
                    im.putalpha(im.getchannel('A').point(lambda a: round(a*float(el.get('opacity')))))
                    check.alpha_composite(im)
        assert png(check) == z.read('mergedimage.png') and z.testzip() is None
    return merged


def ghost(img, color):
    im = Image.new('RGBA', SIZE, color)
    a = img.getchannel('A')
    im.putalpha(ImageChops.subtract(a,a.filter(ImageFilter.MinFilter(3))))
    return im


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    raw = dict(frames())
    low = {f:limit(im) for f,im in raw.items()}
    art = {}
    for f in FRAMES:
        base, patch = fix(f,low[f])
        im = art[f] = Image.alpha_composite(base,patch)
        assert all(rgb[:3] in RGB and rgb[3]==255 for n,rgb in im.getcolors(512) if rgb[3])
        delta = np.asarray(im.getchannel('A')) != np.asarray(raw[f].getchannel('A'))
        assert delta.sum() == (2 if f>=238 else int(f==236))
        if f >= 238:
            assert np.array_equal(np.where(np.asarray(im)[189,:80,3])[0],np.arange(37,60))
        print(f,*[singles(seq[f]) for seq in (raw,low,art)])
    base, patch = fix(238,low[238])
    merged = onion([('F237 • 前 / 青',ghost(art[237],'#4cdce7'),0.8,True),
                    ('F239 • 后 / 朱',ghost(art[239],'#ff674e'),0.8,True),
                    ('F238 • 掌趾修形',patch,1,True),('F238 • 收尖底色',base,1,True),
                    ('F238 • 仅限色',low[238],1,False),('F238 • 原格',raw[238],1,False)]
                    + [(f'F{f} • 修稿',art[f],1,False) for f in FRAMES if f!=238])
    motion = []
    for f in FRAMES:
        pair = Image.new('RGBA',(480,192))
        pair.alpha_composite(raw[f])
        pair.alpha_composite(art[f],(240,0))
        motion.append(pair)
    motion[0].save(OUT/'motion.png',save_all=True,append_images=motion[1:],loop=0,duration=[33,34,33]*4)
    with Image.open(OUT/'motion.png') as replay:
        assert replay.n_frames == 12
        for i,im in enumerate(motion):
            replay.seek(i)
            assert replay.tobytes() == im.tobytes() and replay.info['duration'] == (33,34,33)[i%3]

    bg, ink, mint, gold = '#151c2b','#ffefda','#6edaCE','#ffba61'
    board = Image.new('RGB',(1496,1192),bg)
    pen = ImageDraw.Draw(board)
    def label(x,y,text,color=ink,size=22):
        pen.text((x,y),text,fill=color,font=ImageFont.truetype('msyh.ttc',size))
    def show(x,y,im,k):
        w,h=im.size
        pen.rectangle((x,y,x+w*k-1,y+h*k-1),'#273247')
        tile = im.resize((w*k,h*k),Image.Resampling.NEAREST)
        board.paste(tile,(x,y),tile)

    label(32,16,'回灯渡   /   掌定，肩沉',ink,34)
    label(35,72,'F238     触地     /     全身 ×2      掌尖 ×10',gold)
    for i,c in enumerate(RGB):
        pen.rectangle((750+i*39,48,784+i*39,82),c)
    for i,(im,caption) in enumerate([(raw[238],'原格'),(low[238],'共用 18 色 · 无抖动'),(art[238],'另修三趾与掌尖')]):
        x=20+i*488
        show(x,116,im,2)
        label(x+18,130,caption)
        show(x,504,im.crop((30,166,78,192)),10)
        pen.line((x+70,745,x+299,745),mint,2)
        label(x+10,777,f'全身同色四邻孤点   {singles(im)}',gold)
    label(30,842,'青   F237',mint)
    label(154,842,'朱   F239','#ff8e72')
    label(288,842,'夹看 F238')
    show(20,886,merged.crop((0,46,240,192)),2)
    for i,f in enumerate((236,237,238,243)):
        x=508+244*i
        label(x+10,842,f'F{f}    '+('腾空','将落','触地','接重')[i],mint if f>=238 else ink)
        show(x,886,art[f].crop((30,134,78,192)),5)
        pen.line((x+35,1166,x+149,1166),mint,2)
    board.save(OUT/'proof.png')
