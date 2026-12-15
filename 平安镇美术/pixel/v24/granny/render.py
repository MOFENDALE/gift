"""导出 30fps PNG 和逐格曝光记录；不改原档。"""
import csv
import hashlib
from pathlib import Path
from tempfile import gettempdir
from PIL import Image,ImageDraw,ImageChops
from ink import HERE
from act import actor,timing
from room import room,frame

ROOT=Path(gettempdir())/'pingan21'/'v24'
MAIN=ROOT/'granny'


def check(im):
    mask=im.getchannel('A');crop=mask.crop(mask.getbbox())
    ImageDraw.floodfill(crop,(crop.getbbox()[0],next(y for y in range(crop.height) if crop.getpixel((0,y)))),128)
    return crop.histogram()[255]


def save(im,path):
    im.save(path,compress_level=2)
    with Image.open(path) as direct:
        assert im.mode==direct.mode=='RGBA' and direct.size==im.size and im.tobytes()==direct.tobytes()
        assert not sum(direct.getchannel('A').histogram()[1:255])
    return hashlib.sha256(im.tobytes()).hexdigest()


def render():
    for d in (MAIN/'actor',ROOT/'granny480',ROOT/'granny720'):d.mkdir(parents=True,exist_ok=True)
    base=room();rows=[];cels={};frames=set();loose=[]
    for f in range(180):
        r=timing(f);name=f'{f:03}.png'
        im=actor(r);art=frame(base,r,im)
        assert im.getbbox()[0]>=434 and art.getbbox()[0]==434
        assert im.getbbox()[3]==max(464-r['liftN'],458-r['liftF'])
        assert not (r['liftN'] and r['liftF'])
        if 20<=f<=62:
            assert r['nx']==r['edge']+24 and r['ny']==305
            assert im.getpixel((r['edge']-2,305))[3]
        if f>=56:
            assert r['edge']==552
            assert not ImageChops.difference(im.crop((448,0,552,458)),art.crop((448,0,552,458))).getbbox(alpha_only=False)
        if 85<=f<=107:assert not im.crop((550,189,554,237)).getbbox()
        for w in [480,720,960] if 96<=f<=119 else [960]:
            dst=MAIN/'actor' if w==960 else ROOT/f'granny{w}'
            pic=im if w==960 else actor(r.copy(),w)
            assert pic.size==(w,w*9//16) and (w==960 or pic.getbbox()[3]==464*w//960)
            left=check(pic)
            if left:loose.append((f,w,left))
            sha=save(pic,dst/name)
        r['cel']=cels.setdefault(sha,len(cels));rows.append(r)
        frames.add(save(art,MAIN/name))
    assert not loose,loose
    print('actor',len(cels),'room',len(frames),'loose',loose)
    with (HERE/'exposure.csv').open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)

if __name__=='__main__':render()
