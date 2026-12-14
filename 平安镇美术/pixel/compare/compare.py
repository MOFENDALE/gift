"""Source plates only. Run from this file; do not overwrite other artists' boards."""
import csv
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
P = OUT.parent
ART = P.parent
HD = ART / 'hd'
sys.path[:0] = [str(P), str(P/'reference'), str(P/'pair'), str(HD/'reel')]
from pair import pair
from door.paint import stand
from board import old
from proof import sample

INK, SKY, GOLD, PAPER = '#152134', '#a0c7d2', '#ffc474', '#ffeed0'
SLAB, LINE = '#223246', '#466278'


def text(page,x,y,s,n=26,c=PAPER,anchor='mm'):
    font = 'simkai.ttf' if n>=48 else 'msyh.ttc'
    ImageDraw.Draw(page).text((x,y),s,fill=c,font=ImageFont.truetype(font,n),anchor=anchor)


def sheet(w,h,title,caption):
    page=Image.new('RGB',(w,h),INK)
    text(page,48,68,title,56,PAPER,'lm')
    text(page,w-48,70,caption,28,SKY,'rm')
    page.paste(GOLD,(48,128,168,132))
    page.paste(LINE,(168,128,w-48,130))
    return page


def read(file):
    with Image.open(file) as im:
        return im.convert('RGBA')


def cell(im,n,w,h,cols):
    assert im.width==w*cols and im.height%h==0 and 0<=n<cols*im.height//h
    x,y = n%cols*w, n//cols*h
    part=im.crop((x,y,x+w,y+h))
    assert part.getbbox()
    return part


def place(page,im,x,y,k):
    mode = Image.Resampling.NEAREST if k>=1 else Image.Resampling.LANCZOS
    assert k<=1 or int(k)==k
    w,h = round(im.width*k), round(im.height*k)
    im=im.resize((w,h),mode)
    page.paste(im,(x-w//2,y-h//2),im if im.mode=='RGBA' else None)


def detail(page,im,x,y,pos,scale):
    a,b = pos
    r = round(120/scale)
    box = (a-r,b-r,a+r,b+r)
    # Preserve the original scale where the crop extends into a transparent margin.
    place(page,im.crop(box),x,y,scale)


def people():
    tug=read(ART/'people/tug.png')
    child=cell(tug,39,160,192,8)
    pull=cell(tug,26,160,192,8)
    gate=cell(read(ART/'film/hinges.png'),19,168,256,4).crop((22,73,112,218))
    high=read(HD/'family/pair.png')
    data=[('V2.1     /     桥头','牵衣角，再指路',child,gate),
          ('V2.2     /     高清 B','母亲约四至五头身',high,read(HD/'grandmother/stand.png'))]
    for s,e,m,g in zip('ABC',[3,0,-2],['3','3.5','4'],['2.5','3.0','3.4']):
        art=pair(s).convert('RGBA')
        data.append((f'V2.3.1   /     {s}',f'母亲 {m}   ·   女孩 {g}   ·   外婆 {m}',art,stand('front',e)))
    assert data[3][2].crop(data[3][2].getbbox()) == read(P/'pair/stand.png')
    page=sheet(2856,1940,'14.2    娘，快看    /    三代人','先看母女的身量，再看谁牵住了谁。     右三列换头身，不换站位。')
    for y,t in [(530,'母女'),(974,'外婆'),(1282,'眉眼'),(1544,'手势'),(1762,'落脚')]:
        text(page,77,y,t,29,SKY)
    for i,(title,sub,im,granny) in enumerate(data):
        x=402+540*i
        text(page,x,184,title,35,GOLD if i in (0,3) else PAPER)
        text(page,x,237,sub,24,SKY)
        page.paste(SLAB,(x-265,264,x+265,801))
        body=im.crop(im.getbbox())
        k=480/body.height if i==1 else 3
        place(page,body,x,788-round(body.height*k)//2,k)
        page.paste(LINE,(x-250,789,x+250,791))
        k=300/granny.height if i==1 else 2
        place(page,granny,x-134,1138-round(granny.height*k)//2,k)
        detail(page,granny,x+120,985,[(53,32),(576,370),(29,31),(29,31),(29,31)][i],[4,.28,4,4,4][i])
        page.paste(SLAB,(x-265,1155,x+265,1409))
        page.paste(SLAB,(x-265,1683,x+265,1841))
        if i==0:
            spots=[(52,55),(108,108),(81,132),(143,125)]; scales=[4,4,6,6]
            feet=(78,161,139,192); z=5
        elif i==1:
            spots=[(454,292),(980,902),(724,1215),(1486,947)]; scales=[.37,.43,.69,.69]
            feet=(744,1597,1314,1897); z=.48
        else:
            spots=[(167,104),(249,155),(203,184),(293,173-5*(i-2))]; scales=[4,4,6,6]
            feet=(211,205,281,233); z=5
        for j,(where,k) in enumerate(zip(spots,scales)):
            detail(page,pull if i==0 and j==2 else im,x-130+260*(j%2),1282+262*(j//2),where,k)
        place(page,im.crop(feet),x,1762,z)
    text(page,140,1888,'旧片母女取指认格 #39，左下接触取 #26；外婆取门内第 19 号格。高清列是原画缩览；像素稿只放整数倍。',26,SKY,'lm')
    page.save(OUT/'people.png')


def cubs():
    with (P/'lion/exposure.csv').open(encoding='utf-8-sig') as f:
        rows=csv.reader(f)
        next(rows)
        keys=[(int(start),int(n)) for start,n,*_ in rows]
    assert keys and keys[0][0]==0 and keys[-1][0]<240 and all(a[0]<b[0] for a,b in zip(keys,keys[1:]))
    atlas=read(P/'lion/cels.png')
    assert all(0<=n<atlas.height//240*10 for _,n in keys)
    for f in (54,84,12,146,201):
        n=next(n for start,n in reversed(keys) if start<=f)
        yield cell(atlas,n,240,240,10),f'F{f:03}   /   格 {n}'


def lion():
    frames=[192,217,243,238,286,301,334]
    grey=sample(HD/'beast/motion.mp4',[f-90 for f in frames],(960,540),270)
    color=sample(HD/'reel/landscape.mp4',[f+96 for f in frames[:-1]]+[497,522],(1920,1080),540)
    home=sample(HD/'threshold/light.mp4',[28],(1920,1080),54)
    from turn.step import frame
    turns=read(P/'turn/turns.png')
    latest=list(cubs())+[(frame(35),'转身短段   /   F035'),(read(P/'lion/up.png'),'望左上   /   单格 up')]
    original=[(old(f),f'F{f:03}') for f in (192,217,338,238,260)]+[(None,'缺全身转步'),(old(324),'F324   /   望门')]
    drafts=[(grey[f-90],f'骨架 {f:03}') for f in frames]
    movie=[(color[f+96],f'横片 F{f+96:03}') for f in frames[:-1]]+[(home[28],'西院 F028   /   骨架 334')]
    for entries in (drafts,movie):
        for i,(im,label) in enumerate(entries):
            w=im.width//480
            left=[50,50,30,30,35,48,40][i]*w
            entries[i]=(im.crop((left,0,left+360*w,im.height)),label)
    page=sheet(3860,2296,'14.1    回灯渡的小狮子    /    动作','按表演节点并排，不按秒数硬配。    像素格只放大两倍；灰模、试剪保留原机位。')
    tags=['看球','抬爪','眨眼','扑球接地','转正脸','转身','望外婆']
    for j,t in enumerate(tags):
        text(page,422+526*j,188,t,34,GOLD)
    for i,(heading,seq) in enumerate(zip([('V2.1','原片'),('V2.2','灰模'),('V2.2','上色'),('V2.3.1','像素')],[original,drafts,movie,latest])):
        y=236+i*476
        text(page,86,y+176,heading[0],29,GOLD)
        text(page,86,y+221,heading[1],29)
        for j,(a,label) in enumerate(seq):
            x=422+526*j
            page.paste(SLAB,(x-257,y,x+257,y+414))
            if a is None:
                text(page,x,y+197,'缺镜',44,SKY)
            elif i in (0,3):
                assert a.size==((192,192) if i==0 else (240,240))
                body=a.crop(a.getbbox())
                assert body.height<=206 and body.width<=240
                place(page,body,x,y+412-body.height,2)
            else:
                place(page,a,x,y+207,514/a.width)
            text(page,x,y+441,label,25,SKY)
    text(page,52,2176,'F260 与新版 F201 都是脸转正，肩胯仍斜。灰模 301 和横片 397 是转向门口；新版另取整身转步中段，不是同一角度。',29,PAPER,'lm')
    text(page,52,2232,'原版与新版的球在场景层；上色末格取西院反拍，原画方向不反转。三向与片尾插画另见转面板。',26,SKY,'lm')
    page.save(OUT/'lion.png')

    page=sheet(2850,2790,'14.1    正面、斜前与侧面','只把正式三向稿算作设定。    旧镜列出最接近的视角，不补画。')
    for j,t in enumerate(['正面','斜前 45°','侧面','补看   /   望门']):
        text(page,588+j*628,193,t,34,GOLD)
    angle=read(HD/'beast/angles.png')
    def take(row,col):
        x=8+632*col; y=8+359*row
        return angle.crop((x,y,x+624,y+351))
    lines=[('V2.1','原片',[(old(264),'缺标准正面 · F264 正脸'),(old(180),'缺定角 · F180 斜身'),(None,'缺侧面'),(old(324),'F324')]),
           ('V2.2','灰模',[(take(2,0),'正机位 · 接重'),(take(0,0),'缺 45° · 斜前肖像机'),(take(1,1),'侧机位 · 扑出'),(take(3,1),'应门机位')]),
           ('V2.2','上色',[(movie[4][0],'缺标准正面 · 横片 F382'),(movie[5][0],'缺定角 · 横片 F397'),(movie[3][0],'缺正侧 · 横片 F334 斜侧'),(movie[6][0],'西院 F028')]),
           ('V2.3.1','像素',[(cell(turns,j,240,240,8),f'转面稿   /   格 {j}') for j in range(3)]+[latest[-1]])]
    for i,(version,kind,items) in enumerate(lines):
        y=249+485*i
        text(page,142,y+164,version,36,GOLD)
        text(page,142,y+220,kind,33)
        for j,(im,tag) in enumerate(items):
            x=588+628*j
            if im is None:
                text(page,x,y+187,'缺镜',42,SKY)
            elif i in (0,3):
                assert im.height<=240
                body=im.crop(im.getbbox())
                place(page,body,x,y+194,2)
            else:
                place(page,im,x,y+194,610/im.width if i==1 else 510/im.width)
            text(page,x,y+430,tag,26,SKY)
    text(page,52,2220,'灰模姿势取自旧机位表。只有新版三向来自独立站姿；不要把斜脸镜像当成侧面。',29,PAPER,'lm')
    page.paste(LINE,(48,2280,2802,2282))
    text(page,54,2352,'片尾另稿',39,GOLD,'lm')
    text(page,54,2440,'V2.2 横片在 F480 改用插画。',26,PAPER,'lm')
    text(page,54,2490,'只有抬掌定姿、眨眼和回望。',26,PAPER,'lm')
    text(page,54,2540,'缺三向、观球、扑球与转身。',26,SKY,'lm')
    text(page,54,2590,'原稿看左上，入片时翻向右。',26,SKY,'lm')
    for j,(im,note) in enumerate([(read(HD/'shishi/hero.png'),'原稿   /   hero'),(color[497],'闭眼   /   横片 F497'),(color[522],'回望   /   横片 F522')]):
        x=840+748*j
        place(page,im,x,2498,380/im.height)
        text(page,x,2732,note,26,SKY)
    page.save(OUT/'angles.png')


if __name__=='__main__':
    people()
    lion()
