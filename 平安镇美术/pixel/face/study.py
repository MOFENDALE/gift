"""V2.3.1 · 眉睫同动。只读已导出的条带和临时片，生成本目录展示稿。"""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from face import (HERE, OUT, PAPER, GOLD, IVORY, RULE, SWATCH, blank, eye, face, frame)
from lids import strip, upper

STYLES = ('A  传统长挑', 'B  幼兽柔绒', 'C  细束分扇')
NOTES = ('高眉脊，外尖拉长，重心在外眦。','低圆绒，短睫收在近缘，少露根。','冷影分束，外梢错开，闭时顺缘伏下。')
PHASES = '自然 放松 压下 切瞳 过心 余圈 贴合 稳住 起抬 见圈 复瞳 睁开 过冲 回弹 复原'.split()
# 题名、取样下标、每拍毫秒、相序。对照段保留完整压程，眨眼段抽拍。
STATES = [
    ('自然闭',7,80,range(15)), ('笑闭',7,80,range(15)),
    ('困倦',6,100,(0,1,2,3,3,4,4,4,3,2,1,0)),
    ('自然眨',2,40,(0,1,3,5,7,8,9,10,11,12,13,14)),
    ('快眨',2,30,(0,3,5,7,9,11,14)), ('慢眨',10,60,range(15)),
    ('入睡',10,100,(0,1,2,3,4,5,6,7,7,7,7,7)),
    ('惊醒',6,60,(7,7,8,9,10,11,12,12,13,14,14,14)),
    ('好奇抬头看人',7,80,(0,0,0,1,1,0,0,0,0,0,0,0,0)),
    ('低头看球',7,80,(0,0,1,1,2,2,2,2,2,1,1,0,0))]


def pose(i,j,k):
    args = dict(phase=k)
    if i==1:
        args.update(lid=-1,gap=7+min(j,14-j),ear=min(j,14-j))
    if i==2:
        args.update(ear=5*k,tilt=-k,gap=7-k,gaze=(0,k))
    if i==6:
        args.update(ear=3*k,tilt=-k,gap=7-k,rise=round(min(j,12-j)/2))
    if i==7:
        t=(7,7,7,6,4,1,-2,-2,-1,0,0,0)[j]
        args.update(ear=3*t,tilt=-t,gap=7-t+max(0,5-abs(6-j)),rise=round(t/4),size=-max(0,3-abs(6-j)))
    if i in (8,9):
        # 视线先走两拍，头随后归位；中段留拍让两眼落到同一点。
        sign=1 if i==8 else -1
        look=(0,2,4,5,5,5,4,4,4,4,3,1,0)[j]
        head=(0,0,0,1,3,5,7,8,8,7,5,2,0)[j]
        args.update(gaze=(-round(look*.65),-sign*look),tilt=sign*head,
                    gap=7+sign*round(head/2),ear=-sign*head,shine=int(i==8 and look>=4))
    return args


@lru_cache(None)
def font(size):
    return ImageFont.truetype('msyhbd.ttc',size)


def text(im,x,y,s,size,color=IVORY,anchor='mm'):
    d=ImageDraw.Draw(im)
    d.fontmode='1'
    box=d.textbbox((x,y),s,font=font(size),anchor=anchor)
    assert min(box)>=0 and box[2]<=im.width and box[3]<=im.height,(s,box)
    d.text((x,y),s,font=font(size),anchor=anchor,fill=color)


def show(im,a,x,y,scale=1):
    a=a.resize((a.width*scale,a.height*scale),Image.Resampling.NEAREST)
    im.paste(a,(x-a.width//2,y-a.height//2),a)


def verify():
    orb=blank()
    for far in (True,False):
        eye(orb,far,(0,0),0,0)
    for s in 'ABC':
        sheet=Image.open(HERE/f'upper-{s}.png')
        assert sheet.size==(2160,132) and sheet.mode=='RGBA' and sheet.tobytes()==strip(s).tobytes()
        for row in (0,1):
            assert upper(s,0,row).tobytes()==upper(s,14,row).tobytes()
            for k in range(15):
                a=np.array(upper(s,k,row))
                alpha=a[:,:,3]
                assert set(np.unique(alpha))=={0,255} and not alpha[77:].any() and not alpha[73:,:66].any()
                if 6<=k<=8 or (s=='C' and k in (5,9)):
                    assert not ((alpha==0)&(np.array(orb)[:,:,3]>0)).any(),(s,k,row)
                m=(alpha>0)&(a[:,:,0]<100)
                count=sum(np.roll(m.astype(int),(u,v),(0,1)) for u in (-1,0,1) for v in (-1,0,1))
                assert not (m & (count==1)).any(),(s,k,row)


@lru_cache(None)
def head(style,**kwargs):
    return face(style=style,**kwargs)


def structure():
    im=Image.new('RGB',(1920,2470),PAPER)
    text(im,70,70,'红金小狮   /   上眼机关',54,anchor='lm')
    text(im,1840,73,'同一斜脸    ·    同一受光    ·    固定眶底与脸颊',30,GOLD,'rm')
    for i,label in enumerate(STYLES):
        x=320+640*i
        text(im,x,170,label,44,GOLD)
        text(im,x,237,NOTES[i],28)
        for r,(title,k,lid) in enumerate([('睁',0,0),('闭',7,0),('笑',7,-1)]):
            y=426+332*r
            a=head(label[0],phase=k,lid=lid)
            show(im,a.crop((77,27,139,90)),x-78,y,5)
            show(im,upper(label[0],k,lid<0).crop((0,18,59,81)),x+177,y,3)
            text(im,x-273,y,title,32,GOLD)
    text(im,960,1287,'左：近眼合成    /    右：远眼上层    ·    白根贴眶，暖绒遮根，外梢离缘分扇。',32)
    ImageDraw.Draw(im).line((72,1345,1848,1345),RULE,2)
    text(im,70,1408,'C   /   自然闭 · 十五相',44,anchor='lm')
    text(im,1840,1408,'毛与睫共轴下压，外扇不卷。下圈最后隐去，最先重现。',28,GOLD,'rm')
    for k,name in enumerate(PHASES):
        x=208+376*(k%5); y=1589+333*(k//5)
        show(im,head('C',phase=k).crop((77,27,139,90)),x,y,4)
        text(im,x,y+151,f'{k:02}   {name}',30,GOLD)
    im.save(HERE/'structure.png')


def pack(im):
    # 所有帧固定色序，不在相邻帧之间自动换色或抖动。
    ref=Image.new('P',(1,1))
    ref.putpalette(bytes.fromhex(''.join(c[1:] for c in [PAPER,GOLD,RULE,*SWATCH])).ljust(768,b'\0'))
    indexed=im.quantize(palette=ref,dither=Image.Dither.NONE)
    assert indexed.convert('RGB').tobytes()==im.tobytes()
    return indexed


def savegif(name,images,ms):
    path=HERE/name
    images[0].save(path,save_all=True,append_images=images[1:],duration=ms,loop=0,optimize=False,disposal=1)
    with Image.open(path) as gif:
        elapsed=0
        for i in range(gif.n_frames):
            gif.seek(i);gif.load();elapsed+=gif.info['duration']
        assert elapsed==sum(ms)
        print(name,gif.n_frames,elapsed,'ms')


def study():
    raw=Image.new('RGBA',(1600,480))
    images=[];ms=[]
    for i,(title,pick,hold,steps) in enumerate(STATES):
        for j,k in enumerate(steps):
            im=Image.new('RGB',(960,555),PAPER)
            text(im,480,29,f'{i+1:02}   /   {title}',29)
            for col,label in enumerate(STYLES):
                x=160+320*col
                a=head(label[0],**pose(i,j,k))
                if j==pick:
                    raw.paste(a,(160*i,160*col))
                show(im,a,x,217,2)
                show(im,a.crop((17,27,147,90)),x,439,2)
                text(im,x,529,label,23,GOLD)
            images.append(pack(im))
            ms.append(hold+(230 if j==0 else 180 if j==pick and i not in (3,4,5) else 0))
    savegif('compare.gif',images,ms)
    raw.save(HERE/'states-raw.png')
    grid=Image.new('RGB',(2240,2330),PAPER)
    for i,(title,pick,hold,steps) in enumerate(STATES):
        x=320+400*(i%5); y=65+1160*(i//5)
        text(grid,x,y,f'{i+1:02}    {title}',34,GOLD)
        if 3<=i<=5:
            text(grid,x,y+43,f'{len(steps)*hold} ms    /    取相 {steps[pick]:02}',23)
        for r,label in enumerate(STYLES):
            if i%5==0:
                text(grid,75,y+220+337*r,label[0],54,GOLD)
            show(grid,raw.crop((i*160,r*160,(i+1)*160,(r+1)*160)),x,y+220+337*r,2)
    grid.save(HERE/'states.png')


def beat_and_phone():
    images=[];ms=[];bounds=[];unique=set()
    phone=Image.new('RGB',(1170,876),PAPER)
    picks=(0,7,8,9,11,12,25,38,50,51,52,59)
    bg=Image.open(HERE.parents[1]/'film/porch.png').convert('RGBA').crop((96,0,896,450)).resize((480,270),Image.Resampling.BOX)
    bg.alpha_composite(Image.new('RGBA',bg.size,(23,21,49,152)))
    for f in range(60):
        a=Image.open(OUT/f'{f:03}.png')
        assert a.size==(240,240) and a.mode=='RGBA' and a.tobytes()==frame(f).tobytes()
        assert {v for _,v in a.getchannel('A').getcolors()}=={0,255}
        unique.add(a.tobytes());bounds.append(a.getbbox())
        im=Image.new('RGB',(720,278),PAPER)
        for i,label in enumerate(STYLES):
            x=120+i*240
            show(im,a if i==2 else frame(f,label[0]),x,125)
            text(im,x,253,label,22,GOLD)
        images.append(pack(im));ms.append((30,40,30)[f%3])
        if f in picks:
            i=picks.index(f);screen=bg.copy();screen.alpha_composite(a,(120,15))
            screen=screen.resize((390,219),Image.Resampling.NEAREST)
            text(screen,35,19,f'F{f:03}',16)
            phone.paste(screen,(390*(i%3),219*(i//3)))
    print('60 frames:',len(unique),'distinct',np.min(bounds,axis=0)[:2],np.max(bounds,axis=0)[2:])
    savegif('beat.gif',images,ms)
    phone.save(HERE/'phone.png')


if __name__=='__main__':
    verify()
    structure()
    study()
    beat_and_phone()
