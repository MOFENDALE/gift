"""原寸角色设定与底片取样。只在排版时最近邻整数倍放大。"""
from PIL import Image, ImageDraw, ImageFont
from ink import Pen,head,bud,ROOT
from robe import legs,skirt,collar,coat,sprig,knot
from hands import loose,sleeve,wave,folded,point
from actor import stand
from action import TEMP,pose

CREAM='#ffe9c0';GOLD='#ffbe61';BLUE='#99b9c8';BG='#253447';NAVY='#182637';RULE='#496076'


def label(im,x,y,text,size=32,color=CREAM,anchor='lm'):
    font='simkai.ttf' if size>=47 else 'msyh.ttc'
    ImageDraw.Draw(im).text((x,y),text,font=ImageFont.truetype(font,size),fill=color,anchor=anchor)


def page(title,sub,w,h):
    im=Image.new('RGB',(w,h),BG)
    d=ImageDraw.Draw(im);d.rectangle((0,0,w,138),NAVY)
    label(im,64,70,title,62);label(im,w-64,70,sub,32,BLUE,'rm')
    return im


def bar(im,y,title,caption):
    ImageDraw.Draw(im).rectangle((0,y,im.width,y+86),NAVY)
    label(im,64,y+44,title,38,GOLD);label(im,im.width-64,y+44,caption,30,BLUE,'rm')


def paste(im,s,x,y,k=1):
    if k>1:s=s.resize((s.width*k,s.height*k),0)
    im.paste(s,(x-s.width//2,y-s.height),s)


def costume(p,kid,a):
    if a==4:
        # 侧面削肩，前襟折过体侧，腰间绦垂在腹前
        coat(p.at(0,0,.82,1),kid,'B',True,0)
        if kid:
            p.l('C',21,5,25,39,32,75);p.l('E',22,6,26,39,33,75)
            for x,y in ((22,18),(25,36),(28,57)):knot(p,x,y)
        else:
            p.l('D',12,0,29,18,27,53,35,123);p.l('E',14,0,30,18,28,53,36,123)
            for x,y in ((29,24),(28,44),(32,91)):knot(p,x,y)
            p.l('D',26,72,30,93);bud(p,27,73)
    elif a==0:
        coat(p,kid,'B',True,0)
        if kid:
            p.l('M',-2,4,-2,80);p.l('D',0,4,0,80);p.l('E',1,4,1,80)
            for j in range(16,78,16):knot(p,0,j)
        else:
            p.l('1',-25,0,12,27,15,61,15,122);p.l('E',-24,0,13,27,16,61,16,122)
            for j in (29,49,89,110):knot(p,15,j)
            bud(p,1,72);p.l('D',0,75,-4,104);p.p('N',-4,101,-8,115,-3,113,0,117,-2,102)
    else:
        coat(p,kid,'B',a==5,0)
        if a==5:
            p.l('N' if kid else '2',0,10,0,50)
            if not kid:
                p.p('1',0,68,-18,65,-16,81,0,76,16,81,19,65);p.l('5',-18,67,-1,70,16,67)
                p.p('2',-1,74,-10,111,-5,108,2,111,3,76,14,114,16,108,21,108,8,74);p.l('4',2,76,-5,105)
            sprig(p.at(4,30,.8,.8),0,0)


def solo(kid,yaw,act='stand'):
    image=Image.new('RGBA',(260,326));x=126;y=321;a=abs(yaw)
    b=Pen(image,x,y,-1 if yaw<0 else 1)
    ground=127 if kid else 220
    square=a in (0,5);step=act=='step'
    far,near=(15,-17) if square else (10,-6) if a==4 else (20,-14)
    if step:far,near=-26,23
    feet=[(far,-9 if step else -1 if square else -6,'toe' if step else 'flat'),(near,-1,'heel' if step else 'flat')]
    legs(b,kid,0,0,feet,square)
    if square:
        for side in (-1,1):
            q=b.at(16*side,-1,side,.86 if kid else 1)
            edge,base,patch=('M','O','P') if kid else ('1','3','5')
            q.p('#',-16,-3,-15,-13,-12,-19,13,-19,15,-11,16,-3,12,0,-12,0)
            q.p(edge,-14,-4,-13,-15,-10,-18,12,-18,14,-4,11,-2,-11,-2)
            q.p(base,-12,-6,-10,-14,-7,-16,8,-16,12,-13,13,-6)
            q.p(patch,-10,-7,-6,-11,8,-11,11,-7)
            q.l('E',-14,-6,-7,-5,9,-5,13,-6);q.l('d',-14,-3,-9,-2,9,-2,13,-3)
            if a==5:q.l('C',0,-16,0,-6);q.l('D',-11,-13,10,-13)
            else:bud(q.at(1,-11,.8,.7),0,0)
    if not kid:skirt(b.at(0,-148,.8 if a==4 else 1),-6 if step else 0,'B')
    p=b.at(0,-ground)
    elbow=(42,39) if kid else (49,66);wrist=(43,66) if kid else (48,123);shoulder=(28,12) if kid else (35,14)
    if step:wrist=(24,62) if kid else (13,121)
    if act=='raise' or (act=='special' and kid):
        q=p.at(0,0,-1);loose(q.at(*wrist),kid);sleeve(q,kid,shoulder,elbow,wrist,'B')
    elif not square:
        loose(p.at(*wrist),kid);sleeve(p,kid,shoulder,elbow,wrist,'B')
    costume(p,kid,a)
    p.p('s',-14,-31,14,-29,14,0,-14,0);p.p('v',-8,-20,12,-19,12,-4,-6,-7)
    collar(p,kid,a==5)
    dx=0 if square else 5 if a==4 else 3;dy=0;exp='rest';pitch=0;look=1;angle=a
    if act=='turn':angle=-2;dx=-7;look=-2;exp='ask'
    if act=='down':pitch=5;dy=7;dx=7;look=2;exp='warm'
    if act=='up':pitch=-4;dy=-2;dx=0;exp='wow' if kid else 'smile'
    if act=='raise':exp='smile'
    if act=='special':exp='call' if kid else 'warm'
    if step:dx=5
    head(p.at(dx,dy-(69 if kid else 96)),kid,'B',angle,exp,look,2 if act=='down' else -1 if act=='up' else 0,0,pitch,2 if step else 0)
    if square:
        for side in (-1,1):
            q=p.at(0,0,side);loose(q.at(*wrist),kid);sleeve(q,kid,shoulder,elbow,wrist,'B')
    else:
        shoulder=(-4 if a==4 else -19,13) if kid else (-6 if a==4 else -26,15)
        elbow=(-6 if a==4 else -30,40) if kid else (-12 if a==4 else -37,69)
        wrist=(2 if a==4 else -24,68) if kid else (2 if a==4 else -30,123)
        if step:elbow=(-6,42) if kid else (-11,68);wrist=(18,57) if kid else (25,116)
        if act=='loose':elbow=(-38,37) if kid else (-51,62);wrist=(-40,65) if kid else (-46,118)
        if act=='raise':
            shoulder=(22,12) if kid else (27,17)
            elbow=(48,31) if kid else (64,54);wrist=(65,1) if kid else (86,4)
            wave(p.at(*wrist,1 if kid else 1.35,1 if kid else 1.5),3)
        elif act=='special':
            if kid:
                shoulder=(26,13);elbow=(56,4);wrist=(86,-8);point(p.at(*wrist),3)
            else:
                elbow=(-34,56);wrist=(8,27);folded(p.at(*wrist,1.18,1.18))
        else:loose(p.at(*wrist),kid)
        sleeve(p,kid,shoulder,elbow,wrist,'B')
    return image.crop(image.getbbox())


def model():
    im=page('娘，快看   /   林晚娘与阿禾','01   角色原画      ·      平安镇     V2.4',2700,2420)
    d=ImageDraw.Draw(im)
    for n,(k,t,h) in enumerate([('A','圆脸短身','3.5 / 2.6'),('B','疏朗青绫','4.3 / 3.25'),('C','细绣窄肩','4.5 / 3.5')]):
        cx=450+n*900
        if n==1:d.rectangle((903,139,1796,966),'#2d4053')
        label(im,cx-360,222,k+'    '+t,47,GOLD if k=='B' else CREAM)
        label(im,cx+355,220,('主片    ' if k=='B' else '')+h,31,BLUE,'rm')
        s=stand(k)
        if k=='B':s.save(ROOT/'stand.png')
        paste(im,s.crop(s.getbbox()),cx,904,2);d.line((cx-382,907,cx+382,907),RULE,2)
    bar(im,966,'同角度并列    /    B','左斜与右斜对照    ·    侧视收肩，背视露出绦结与双髻')
    for i,(direction,title) in enumerate([(0,'正面'),(-2,'左斜'),(2,'右斜'),(4,'右侧'),(5,'背面')]):
        x=270+i*540; label(im,x,1114,title,32,CREAM,'mm');d.line((x-234,1802,x+234,1802),RULE,2)
        for k in [False,True]:
            s=solo(k,direction);paste(im,s,x+(-98 if not k else 138),1800,2)
    bar(im,1842,'眉眼与口形    /    B','上排晚娘    ·    下排阿禾    /    眨眼取半合格，完整节拍见动作板')
    for n,(e,t) in enumerate(zip(['rest','smile','happy','wow','ask','shy','watch','warm','rest','rest'],'自然 微笑 开心 惊喜 好奇 害羞 关注 温柔回应 闭眼 眨眼'.split())):
        cx=135+n*270;label(im,cx,1986,t,31,GOLD,'mm')
        for kid in (False,True):
            s=Image.new('RGBA',(120,94));dx=2 if e=='shy' else 1
            head(Pen(s,58,1),kid,'B',dx,e,-2 if e=='shy' else 2 if e=='ask' else 0,2 if e in ('watch','warm','shy') else 0,2 if n==8 else 1 if n==9 else 0,3 if e=='shy' else 0)
            paste(im,s,cx,2206+kid*182,2)
    im.save(ROOT/'board.png')


def gestures():
    im=page('台步与身段   /   林晚娘与阿禾','02   独立姿态      ·      侧重身体与手的关系',2520,2490)
    for n,(act,title) in enumerate(zip(['stand','step','turn','down','up','raise','loose','special'],'自然立 迈步 回转 低头 抬头 抬手 松手 拢襟与点指'.split())):
        cx=315+n%4*630;bot=882+n//4*796
        label(im,cx-252,bot-689,'%02d   %s'%(n+1,title),36,GOLD)
        ImageDraw.Draw(im).line((cx-260,bot+2,cx+260,bot+2),RULE,2)
        for kid in (False,True):paste(im,solo(kid,2,act),cx+(-169 if n==7 and not kid else -143 if not kid else 121 if n==7 else 152),bot,2)
    bar(im,1736,'神态的前后    /    原格','晚娘轻眨 F133    ·    阿禾眨眼 F247    /    眉线与瞳孔不随眼睑压扁')
    for y,f0,name in [(2110,133,'晚娘'),(2406,247,'阿禾')]:
        for i in range(6):
            f=f0-1+i;d=pose(f);kid=name=='阿禾';k='g' if kid else 'm';face=d[k+'face']
            x=d[k]+d[k+'l']+face[0];t=d[k+'y']+face[1]-(196 if kid else 316)
            s=frame(f).crop((x-58,t-5,x+58,t+103))
            paste(im,s,210+i*420,y,2);label(im,210+i*420,y+34,f'{name}    F{f:03}',28,BLUE,'mm')
    im.save(ROOT/'poses.png')


def frame(f):
    return Image.open(TEMP/'family'/f'{f:03}.png')


def keys():
    im=page('娘，快看   /   动作原画','03   主片抽帧      ·      312 格     /     30 fps     /     10.4 秒',2580,2830)
    frames=[0,26,52,60,64,78,88,96,101,108,114,125,144,168,174,184,189,192,197,209,223,239,253,257,262,267,278,290,295,311]
    labels='入画 母女错步 前脚先落 小跑赶上 发现 前脚刹住 母亲跟上 牵手上提 让肘 食指半伸 指到 低看 顺指望去 望着狮子 对视 眼先移 收指 换掌 退到身侧 偷看 试探 探出 起掌 回腕 指梢往外 收回 手回襟前 阿禾笑 晚娘回应 留住笑意'.split()
    for i,(f,t) in enumerate(zip(frames,labels)):
        x=215+i%6*430;y=534+i//6*444
        s=frame(f);paste(im,s.crop(s.getbbox()),x,y)
        label(im,x,y-356,f'F{f:03}    '+t,29,GOLD,'mm')
        ImageDraw.Draw(im).line((x-186,y+3,x+186,y+3),RULE,2)
    bar(im,2362,'画面位置    /    未合景','入画 F000    ·    伸指 F114    ·    藏 F209    ·    笑 F295')
    for i,f in enumerate([0,114,209,295]):
        s=frame(f);x=40+i*634
        im.paste(s.crop((40,130,655,483)),(x,2459),s.crop((40,130,655,483)))
    im.save(ROOT/'keys.png')


def detail():
    im=page('一拉，一指，一躲，一招手','04   掌与袖      ·      同一画框连续取样',2880,2400)
    for row,(t,sub,fs,rect,z) in enumerate([
        ('先提腕，再带肘','阿禾反扣，晚娘拇指覆上    /    3×',[90,94,96,99,101,104,107,114],(362,297,472,421),3),
        ('腕背翻过，食指才出','展指、收指用不同路径    /    3×',[99,101,104,106,108,110,114,185],(510,299,620,424),3),
        ('躲回衣边','腕朝襟前折，指尖收进小拳    /    2×',[186,189,190,191,192,193,197,209],None,2),
        ('并指轻招','侧掌、露拇、伸指与两次小摆    /    3×',[246,250,253,254,257,262,267,276],(413,282,523,409),3)]):
        y=148+row*560;bar(im,y,t,sub)
        for i,f in enumerate(fs):
            d=pose(f);x=d['g']+30;src=frame(f).crop(rect or (x-82,268,x+82,456))
            paste(im,src,180+360*i,y+480,z);label(im,180+360*i,y+515,f'F{f:03}',28,BLUE,'mm')
    im.save(ROOT/'detail.png')


if __name__=='__main__':model();gestures();keys();detail()
