"""平安镇 / 醒狮转面与体姿。坐标为成品像素，块件局部原画见小程序。"""
from pathlib import Path
from math import atan2, degrees

import numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageFilter

HERE = Path(__file__).resolve().parent
MP = HERE.parents[2] / '醒狮拜年小程序'
ASSETS = MP / 'miniprogram/assets'
ORIG = MP / 'tools/poses/original'
NEAR = Image.Resampling.NEAREST
# 乌梅墨 / 朱砂 / 杏金 / 桃绒 / 霜白 / 镜银 / 松石
PENS = '''321923 4b2227 65252a 84302c 994936 ad6952 713d37
7b171e 9c2019 b52b1b c7391e de4022 f05a32 ff8051 ffab72
8a3918 a65424 c56d30 e28b35 f5a747 ffc464 ffdb89 ffedaf fff8ce
894443 a95953 bf7568 d48a78 e4a08c f8b59e ffcdb5
ab7e7a ca988b dcae9e f1c5b5 ffddc8 ffead7 fff6e6 fffff6
614947 856962 a89788 bcb6a7 d7d9cd edf5ec
372439 074047 0b665c 128779 20a898 59ddba'''.split()
palette = Image.new('P',(1,1))
palette.putpalette(bytes.fromhex(''.join(PENS)))


def sheet(path):
    im = Image.open(path).convert('RGBA')
    im.putalpha(im.getchannel('A').point(lambda a: 255 if a>=128 else 0))
    return im


def trim(im):
    return im.crop(im.getbbox())


def grid(name):
    im = sheet(name)
    return [trim(im.crop((x,y,x+168,y+186))) for y in range(0,im.height,186) for x in range(0,504,168)]


head = grid(ORIG/'turns.png')
coat = grid(ORIG/'body.png')
front = grid(ASSETS/'front.png')
parts = sheet(ASSETS/'parts.png')
knot = trim(sheet(ASSETS/'festival.png').crop((0,932,60,1006)))
plume, link, cuff = [trim(parts.crop(rect)) for rect in [(410,222,434,255),(442,225,460,248),(465,225,483,248)]]
sleeve = trim(parts.crop((338,256,372,291)))
paws = {k:trim(parts.crop(b)) for k,b in dict(toe=(381,188,421,220),rear=(370,224,404,250),
        flat=(464,188,503,216),pad=(424,188,464,219),roll=(407,257,447,289)).items()}


def heel():
    pad = Image.new('RGBA',(29,23))
    d = ImageDraw.Draw(pad)
    for y,ink in [(4,'#632634'),(2,'#c56d30'),(0,'#ffc464')]:
        d.rounded_rectangle((2,y,26,y+18),5,ink)
    d.polygon([(1,0),(27,0),(28,11),(23,10),(21,12),(13,11),(9,14),(6,11),(1,12)],'#994936')
    d.polygon([(1,0),(27,0),(27,8),(24,7),(21,10),(13,9),(10,12),(5,9),(2,10)],'#ffddc8')
    d.polygon([(1,0),(26,0),(25,5),(22,4),(20,8),(15,6),(10,9),(6,7),(1,7)],'#fff6e6')
    d.line((5,14,7,13,9,14),'#ffedaf',2)
    d.line((19,14,21,13,24,14),'#e28b35')
    return pad


paws['heel'] = heel()
for k in ('toe','rear','flat'):
    pad=paws[k]
    d=ImageDraw.Draw(pad)
    if k!='rear':
        d.rectangle((0,16,2 if k=='flat' else 1,16),0)
    else:
        d.point((0,18),0)
    d.line((3,pad.height-1,pad.width-5,pad.height-1),'#642126')
    d.line((4,pad.height-2,pad.width-6,pad.height-2),'#ae5522')
    for x in [pad.width//3,2*pad.width//3]:
        d.line((x,pad.height-4,x-1,pad.height-2),'#8a3918')


def put(im, piece, x, y, size=None, tilt=0, flip=False, shade=0):
    if flip:
        piece = ImageOps.mirror(piece)
    if size:
        piece = piece.resize(size, NEAR)
    if tilt:
        piece = piece.rotate(tilt, NEAR, expand=True)
    if shade:
        a = piece.getchannel('A')
        piece = Image.blend(piece,Image.new('RGBA',piece.size,'#3b1429'),shade)
        piece.putalpha(a)
    im.paste(piece,(round(x)-piece.width//2,round(y)-piece.height//2),piece)


def tail(im, nodes):
    # 金箍追不上甩尾时露出的红绳芯。
    d=ImageDraw.Draw(im)
    d.line(nodes, '#632634', width=10, joint='curve')
    d.line(nodes, '#c7391e', width=7, joint='curve')
    for i, ((x,y),(u,v)) in enumerate(zip(nodes,nodes[1:])):
        angle = degrees(atan2(x-u,y-v))
        put(im, cuff if i==2 else link,(x+u)/2,(y+v)/2,(16,21),angle)
    put(im,plume,u,v-8,tilt=angle*.65,flip=angle>0)


def leg(im, shoulder, elbow, palm, kind='toe', shadow=0, flip=False, tilt=0):
    x,y = palm
    tip = paws[kind]
    wx,wy = x + (-5 if flip else 5), y-14
    if kind=='heel':
        wx = x
    if kind in ('pad','roll'):
        wx,wy = x+10,y-21
    for (a,b),(c,d) in [(shoulder,elbow),(elbow,(wx,wy))]:
        length = round(((a-c)**2+(b-d)**2)**.5)
        put(im,sleeve,(a+c)/2,(b+d)/2,(31 if kind in ('rear','heel') else 35,length+18),degrees(atan2(c-a,d-b)),shade=shadow)
    put(im,tip,x,y-(tip.height+1)//2,tilt=tilt,flip=flip,shade=shadow)


# 侧转时嘴角退入白须下，另勾鼻梁、鼻珠、唇线和颌底，不挤扁正面牙弓。
def profile(source, away=False):
    im = Image.new('RGBA',(148,145))
    im.paste(head[source],(14,0))
    d = ImageDraw.Draw(im)
    def fill(code,*pts):
        d.polygon(pts,'#'+code)
    if away:
        d.polygon([(0,54),(29,63),(45,79),(63,87),(60,99),(49,100),(48,143),(0,143)],0)
        # 眉骨和颊鼓越过眼角
        fill('673336',23,58,27,46,35,36,36,54,31,67,24,68)
        fill('eab19d',24,56,26,46,37,35,37,52,32,62,31,56,28,59)
        fill('fff6e6',23,54,27,45,37,34,34,44,31,45,32,50,29,49,28,56)
        fill('3a1923',27,57,30,49,31,54,34,51,32,59,30,63)
        fill('842820',19,45,22,55,26,60,32,63,36,78,12,79,11,63)
        fill('fc6131',17,52,21,55,23,62,13,66)
        fill('4b2227',11,64,17,61,24,65,28,78,20,84,10,80)
        fill('128779',15,67,23,66,25,76,18,80,13,78)
        fill('ffcb69',19,67,23,69,22,74,17,74,16,70)
        chin, end = 34,65
    else:
        d.polygon([(0,68),(20,75),(37,77),(66,87),(77,94),(79,107),(89,145),(0,145)],0)
        fill('632634',17,47,22,52,20,63,28,72,12,77,5,68)
        fill('c43826',17,46,21,53,19,61,22,67,9,71,13,59)
        fill('ff8051',17,48,18,56,14,62,10,66,14,55)
        fill('ffddc8',18,51,17,56,13,60)
        chin, end = 45,83
    x = 8 if away else 1
    y = 67 if away else 68
    # 毛下的颌与斜后朝里的胡尖
    c = chin
    fill('642126',x+7,78,c+26,88,c+17,106,c+8,110,c+7,117,c+3,115,c-6,124,c-7,120,c-11,122,c-18,111,c-22,111,x+11,98)
    fill('c7391e',x+9,79,c+25,88,c+15,105,c+1,117,c-10,119,c-19,108,x+12,97)
    fill('d48a78',x+11,91,c+21,94,c+15,105,c+6,109,c+5,115,c+1,112,c-5,121,c-6,115,c-10,120,c-16,109,c-20,109)
    fill('ffddc8',x+12,92,c+16,97,c+9,104,c+6,104,c+4,110,c+1,108,c-6,117,c-6,112,c-10,117,c-16,106,c-19,107)
    fill('fff6e6',c-19,99,c+13,97,c+6,102,c+1,102,c-4,109,c-5,106,c-10,113,c-14,104,c-16,106)
    fill('ffcdb5',c-12,111,c-10,105,c-9,111)
    fill('852629',x+9,85,c+19,86,c+12,97,c+4,101,c-11,103,c-20,101,x+12,96)
    fill('de4022',x+10,86,c+14,89,c+8,96,c-4,101,c-17,100,x+13,96)
    fill('401924',x+11,85,c+14,86,c+10,94,c-6,99,c-17,98,x+14,94)
    if not away:
        fill('df6255',18,93,35,91,45,94,37,97,28,97)
        fill('ffab99',20,94,33,92,39,93,36,95,25,95)
        fill('fff6e6',15,86,22,87,21,92,19,94)
    # 金鼻探出额镜，不能把另一半鼻翼画在轮廓外
    d.ellipse((x,y-8,x+17,y+10),'#71332b')
    d.ellipse((x+1,y-7,x+15,y+8),'#e28b35')
    d.ellipse((x+2,y-6,x+13,y+3),'#ffc464')
    fill('fff8ce',x+2,y,x+4,y-5,x+10,y-5,x+6,y-2,x+5,y+1)
    fill('994936',x,y+7,x+8,71,x+16,73,x+21,71,x+31,76,x+42,82,end-14,86,end-8,85,end-9,89,end+1,90,end-4,95,end-2,97,end-14,100,end-26,98,x+26,90,x+15,87,x+7,91,x+2,87)
    fill('e4a08c',x+1,76,x+9,72,x+16,74,x+21,72,x+33,78,end-22,87,end-9,87,end-11,90,end,91,end-6,94,end-4,96,end-14,99,end-26,97,x+24,88,x+14,86,x+7,90,x+3,86)
    fill('ffddc8',x+2,76,x+10,73,x+17,75,x+21,73,x+36,81,end-24,87,end-11,88,end-15,92,end-3,91,end-10,95,end-10,97,end-23,96,x+20,86,x+14,85,x+7,88,x+3,85)
    fill('fff6e6',x+3,76,x+8,74,x+13,77,x+20,74,x+31,78,end-27,87,end-16,90,end-22,91,end-17,94,end-25,93,x+23,85,x+16,81,x+6,85)
    fill('ffffff',x+4,77,x+8,76,x+7,81,x+5,80)
    fill('ffffff',x+15,78,x+21,75,x+31,79,x+23,78,x+25,80)
    if away:
        fill('e4a08c',26,55,38,39,43,48,37,64,38,72,28,70)
        fill('fff6e6',26,52,32,43,39,39,36,46,32,47,29,55)
        fill('a72a1e',40,68,50,65,72,81,54,96,40,95)
        # 后斜：嘴收至鼻尖之后，仅见一小截下唇和贴颊须。
        d.rectangle((0,90,57,125),0)
        fill('67232b',x+9,83,66,86,63,98,50,101,40,110,38,108,30,116,30,112,26,113,21,101,19,102)
        fill('d48a78',x+10,87,66,87,62,97,51,99,40,108,39,105,32,114,31,109,27,111,22,99,20,100)
        fill('ffddc8',x+11,87,63,91,59,96,44,98,37,103,31,110,31,104,26,107)
        fill('fff6e6',x+11,88,55,94,38,98,31,105,32,101,27,102)
        fill('842820',14,83,44,92,33,96,20,95)
        fill('4b2227',16,83,39,93,28,94,19,92)
        fill('d48a78',10,78,37,74,51,81,61,80,60,84,75,87,69,94,52,98,38,96,23,88,16,91)
        fill('ffddc8',11,77,32,75,44,81,56,82,54,85,72,87,61,94,47,95,30,88,23,86,15,89)
        fill('fff6e6',10,77,24,74,40,82,59,87,54,89,63,90,52,93,40,90,23,83,14,87)
        d.ellipse((30,58,50,82),'#82322d')
        d.ellipse((31,59,48,80),'#db7e31')
        d.ellipse((32,60,45,76),'#ffc464')
        d.ellipse((33,62,38,69),'#fff8ce')
        fill('b86b5a',28,58,34,49,31,56,40,47,36,55,42,50,40,59)
        fill('fff6e6',24,54,30,43,37,39,30,51,31,46)
        fill('4b2227',24,60,25,51,27,53,31,48,30,53,34,51,29,59,27,66)
        fill('fff6e6',25,56,27,54,27,57)
        fill('ffb59e',15,80,19,78,26,79,29,82,20,80,15,84)
        fill('ffddc8',42,90,50,91,55,88,52,92,46,93)
        fill('d48a78',39,95,46,97,50,95,47,99,41,99)
        fill('ffeccc',22,99,29,101,32,106,29,104,27,107)
        d.line((22,94,27,95,32,95),'#f05a32',2)
    else:
        fill('a95953',20,52,29,53,22,68,18,70,13,62)
        fill('f05a32',19,53,26,54,18,62,15,60)
        fill('ffddc8',17,57,20,54,22,54,17,60)
        fill('fff6e6',21,75,27,74,43,77,56,82,68,85,52,90)
        fill('ca988b',66,97,79,96,71,102,64,101,57,108)
        fill('fff6e6',65,97,76,96,67,100,65,99,61,103)
        fill('e4a08c',34,108,39,111,39,117,36,115)
        fill('d48a78',54,103,51,112,47,116,48,111)
        fill('fff6e6',34,105,48,106,43,117,40,112,39,109)
        fill('fff6e6',36,77,54,83,63,88,72,88,69,92,65,90,68,93,55,91)
        fill('994936',15,58,18,44,24,42,23,55)
        fill('de4022',15,58,18,45,23,44,23,54)
        fill('ff8051',16,59,19,49,22,52)
        fill('ffe9d3',16,60,17,55,20,55)
        fill('ffe9d3',23,78,29,75,41,79,40,82,37,80,32,80,33,78)
        fill('ffddc8',16,79,24,79,18,81,15,85)
        fill('ffddc8',55,88,63,90,60,92,54,90,52,85)
        fill('d48a78',62,94,70,93,65,96,56,95)
        fill('d48a78',36,100,44,97,50,97,54,94,49,99,42,100)
        fill('fff6e6',34,104,43,103,40,107,42,111,37,106)
        d.polygon([(78,99),(82,103),(81,114),(76,114)],0)
    return trim(im)


def quarter(source):
    # 留 2/3 远眼，近侧露出披毛；接缝在耳根与眉尾后面。
    im = Image.new('RGBA',(132,145))
    im.paste(head[9].crop((87,24,119,108)), (96,24))
    ImageDraw.Draw(im).polygon([(80,41),(104,59),(100,98),(78,111)],'#842327')
    ImageDraw.Draw(im).polygon([(92,88),(98,87),(98,104),(87,108)],'#76161d')
    im.paste(head[source].crop((0,0,36,145)).resize((25,145),NEAR),(0,0))
    near = head[source].crop((36,0,head[source].width,145))
    im.paste(near,(25,0),near)
    d = ImageDraw.Draw(im)
    d.polygon([(96,24),(104,24),(108,27),(105,33),(103,31)],'#ffe9d3')
    return trim(im)


heads = dict(enumerate(head))
# 正背母稿的顶球座下漏了 5、5、3 像素；只补角座，不封尾绦与四肢的留空。
for i in (0,8):
    crown=heads[i]=head[i].copy()
    crown.paste('#67232b',(69,19,74,22),ImageOps.invert(crown.getchannel('A').crop((69,19,74,22))))
heads.update({11:quarter(11), 10:quarter(4), 9:profile(9), 13:profile(13), 12:profile(12,True)})


def face(im, idx, x, y, tilt=0, flip=False):
    put(im,heads[idx],x,y,tilt=tilt,flip=flip)


def axial(back):
    im = Image.new('RGBA',(240,240))
    for sign in (1,-1):
        leg(im,(120+sign*20,152),(120+sign*24,184),(120+sign*20,212),'rear',.35,sign>0)
    if back:
        face(im,0,120,94)
        put(im,front[3],120,156)
        for s in (-1,1):
            leg(im,(120+s*29,169),(120+s*34,198),(120+s*35,237),'heel',0,s>0)
        put(im,head[3],120,164)
        tail(im,[(120,177),(129,169),(134,158),(131,145)])
        put(im,knot,75,179,(31,44),-11)
    else:
        tail(im,[(154,164),(168,159),(178,149),(182,137)])
        put(im,head[3],120,153,(101,85))
        put(im,front[3],120,187)
        put(im,knot,166,178,(33,46),-12)
        for n,x in [(4,85),(5,155)]:
            leg(im,(x,166),(x,195),(x,237),'flat',flip=n==5)
            put(im,front[n].crop((4,0,43,41)),x,192)
        face(im,8,120,104)
    return im


def fore(right):
    im = Image.new('RGBA',(240,240))
    leg(im,(137,162),(134,189),(126,216),'rear',.34)
    leg(im,(95,165),(86,191),(73,220),'flat',.26)
    tail(im, ([(173,164),(187,160),(200,151),(207,140)] if right else [(172,166),(186,161),(195,151),(197,138)]))
    leg(im,(166,170),(165,199),(178 if right else 174,233),'rear')
    put(im,coat[0],143,167,(109,80))
    put(im,front[3],100,183,(76,59),-6)
    leg(im,(111,169),(113,198),(103 if right else 99,237),'flat')
    put(im,knot,164 if right else 167,180,(42,51),-9 if right else 6)
    face(im,10 if right else 11,89 if right else 87,106)
    return ImageOps.mirror(im) if right else im


def side(right):
    im = Image.new('RGBA',(240,240))
    leg(im,(152,172),(148,199),(147,225),'rear',.36)
    leg(im,(102,169),(101,189),(88,225),'toe',.28)
    tail(im,([(179,168),(193,163),(204,153),(207,141)] if right else [(178,166),(192,162),(204,153),(210,142)]))
    leg(im,(173,173),(169,199),(179 if right else 183,237),'rear')
    put(im,front[3],98,150,(68,68),-7,shade=.16)
    put(im,coat[3 if right else 7],134,166,(139,83))
    leg(im,(85,170),(86,196),(65 if right else 59,237))
    put(im,knot,172,179,(43,52),-5 if right else 7)
    face(im,13 if right else 9,79,96)
    return ImageOps.mirror(im) if right else im


def aft(right):
    im = Image.new('RGBA',(240,240))
    put(im,front[3],101,149,(71,68),shade=.16)
    face(im,12,92 if right else 90,92, -3 if right else 0)
    leg(im,(79,145),(68,171),(65,206),'rear',.35)
    leg(im,(132,166),(126,190),(116,224),'rear',.26)
    leg(im,(89,157),(93,183),(89,218),'flat')
    leg(im,(166,176),(161,204),(171 if right else 174,237),'heel')
    put(im,head[14],131,165,(132,95))
    tail(im,([(166,177),(179,170),(187,159),(188,147)] if right else [(167,176),(181,171),(192,163),(199,151)]))
    put(im,knot,139,176,(40,51),-12 if right else 4)
    return ImageOps.mirror(im) if right else im


def inks(im):
    a = im.getchannel('A')
    # 消掉接缝孤孔；保留须间、绦带内侧与腿间的大块留空。
    holes = ImageOps.invert(a)
    ImageDraw.floodfill(holes,(0,0),0)
    small = np.array(holes)
    small[np.asarray(holes.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5)))>0]=0
    im=im.copy()
    im.paste('#67232b',(0,0,*im.size),Image.fromarray(small))
    a=im.getchannel('A')
    # 母稿边缘偶有 1px 挂色；整狮只能有一片连通剪影，零件断开要报错。
    y,x=np.nonzero(np.asarray(a))
    specks=a.copy()
    ImageDraw.floodfill(specks,(int(x[len(x)//2]),int(y[len(y)//2])),0)
    assert np.count_nonzero(specks)<=8, specks.getbbox()
    a.paste(0,(0,0,*im.size),specks)
    p = im.convert('RGB').quantize(palette=palette, dither=Image.Dither.NONE).convert('RGBA')
    p.putalpha(a)
    p.paste(0,(0,0,*im.size),ImageOps.invert(a))
    return p


def export(name, cells, cols):
    out = Image.new('RGBA',(240*cols,240*(len(cells)//cols)))
    for i,im in enumerate(cells):
        out.paste(im,(240*(i%cols),240*(i//cols)))
        l,t,r,b=im.getbbox()
        assert im.size==(240,240) and 0<l<r<240 and 0<t<b==237, (name,i,im.getbbox())
        assert set(a for _,a in im.getchannel('A').getcolors())=={0,255}
    assert len(cells)%cols==0 and out.getcolors(len(PENS)+1)
    out.save(HERE/name)
    print(name,out.size,len(out.getcolors())-1,'inks')


if __name__=='__main__':
    turns = [inks(im) for im in [axial(False),fore(False),side(False),aft(False),axial(True),aft(True),side(True),fore(True)]]
    export('turns.png',turns,8)
