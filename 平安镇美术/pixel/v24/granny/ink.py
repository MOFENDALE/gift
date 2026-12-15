"""沈阿婆 · 原生栅格。以站姿鞋底为 (0,304)，不做成图缩放。"""
from pathlib import Path
from PIL import Image,ImageDraw

HERE=Path(__file__).resolve().parent
PAL='''#241929 d362136 b653345 raa4d48 sdb7356 tef9768 pffba80 hffda98 wfff1c5
I29223c J413450 K635374 L847695 Ma596a5 Hcec4c2 Qede1cd Wffefcb
D481833 R721939 Ca4223c Ecd3239 Fe55335 Zff8f47
n16253e T1c414e V176162 X299080 U65c0a0 uade2bb
i592541 j8a2037 kbb3445 ldd5450 fff7652 Oe87e41 B7873a0 zffe296
A753440 m9f4935 oca6537 eff944a Gc88240 Yf0ac49 yffd576'''
C={c[0]:'#'+c[1:] for c in PAL.split() if len(c)>1}

def blank(width=960):return Image.new('RGBA',(width,width*9//16))

class Pen:
    def __init__(self,im,x=0,y=0,dx=1,dy=1):
        self.im=im;self.g=ImageDraw.Draw(im);self.x=x;self.y=y;self.s=im.width/960;self.dx=dx;self.dy=dy
    def at(self,x,y,dx=1,dy=1):return Pen(self.im,self.x+x*self.dx,self.y+y*self.dy,self.dx*dx,self.dy*dy)
    def pt(self,x,y):return (int((self.x+x*self.dx)*self.s),int((self.y+y*self.dy)*self.s))
    def pts(self,coords):return [self.pt(x,y) for x,y in zip(*[iter(coords)]*2,strict=True)]
    def p(self,k,*xy):self.g.polygon(self.pts(xy),C[k])
    def l(self,k,*xy,w=1):self.g.line(self.pts(xy),C[k],width=max(1,round(w*self.s)))
    def e(self,k,x,y,rx,ry):
        a,b=self.pt(x-rx,y-ry);c,d=self.pt(x+rx,y+ry)
        self.g.ellipse((min(a,c),min(b,d),max(a,c),max(b,d)),C[k])
    def dot(self,k,x,y):self.g.point(self.pt(x,y),C[k])
    def stamp(self,x,y,rows):
        u,v=self.pt(x,y)
        for j,row in enumerate(rows.split()):
            for i,k in enumerate(row):
                if k!='.':self.g.point((u+i*(1 if self.dx>0 else -1),v+j),C[k])

def flower(g,x,y,gold=False):
    if g.s<.7:
        g.stamp(x-3,y-3,'.F. FwE .C.' if not gold else '.Y. ywy .G.');return
    if g.s<1:
        g.stamp(x-3,y-3,'.CC. EFFZ FEyE .CCF' if not gold else '.GG. Yyyy GywY .GGY');return
    g.stamp(x-4,y-4,'...DD... .DDEED.D DFEZFDEC DEFyEFFE .CEwyEC. .DFEFFE. .CEFDEC. ..D..D..' if not gold else '..YG.. .wyy.G GYywyy .ywwYG .Yy.y. ..G...')

def eye(g,width,lid,brow,gaze,far,down):
    g0=g.at(0,0,width/14);p,l,e=g0.p,g0.l,g0.e
    # 眉头留低，眉尾抬起；近眼的鱼尾纹不对称。
    k=g0.at(0,brow)
    k.l('s',-1,-5,4,-7,9,-7,14,-6)
    k.p('K',-1,-6,2,-9,9,-10,13,-8,15,-5,10,-7,4,-7,0,-5)
    k.l('Q',1,-8,5,-10,9,-10,12,-8);k.l('M',3,-8,10,-8)
    if not far:
        l('r',15,2,18,0);l('s',15,4,20,5);l('s',14,6,17,8)
    l('s',0,5,3,7,8,8,12,6);l('h',3,8,7,9,11,8)
    if lid==4:
        p('b',-1,4,3,1,7,0,11,1,15,4,11,4,8,3,4,3,1,5)
        l('#',0,4,4,2,9,2,14,4);l('r',2,5,8,4,11,5);return
    if lid==3:
        l('b',-1,2,3,4,9,5,14,3,w=2);l('#',0,2,4,4,10,4,14,2);return
    l('s',1,-1+lid,5,-3+lid,10,-3+lid,15,0+lid)
    p('b',0,3,2,0,6,-1,11,0,14,2,12,5,7,6,3,5)
    p('w',1,3,4,0,10,0,13,3,10,5,5,5)
    px=5+gaze
    e('d',px,2.5+down,3.4,3.5-down*.5);e('#',px,2+down,2.6,2.6)
    l('m',px-1,5,px+1,5);g0.dot('Y',px+2,4)
    if down==2:
        l('w',3,1,7,0,10,1);l('s',0,6,6,6,12,5,w=2);l('r',1,5,7,6,12,5)
        e('#',px,3.8,2.5,2.1);l('m',px-1,5,px,5)
    a=lid*2
    if lid:p('p',-1,-1,13,-1,14,3+a,10,a-1,5,a-1,0,3+a)
    l('b',-1,3,2,a,6,a-1,11,a-1,14,2,15,1,w=2)
    l('#',0,3,3,a,7,a-1,11,a,14,2,16,1)
    # Separate, full-pixel eye lights at all three densities.
    if lid<2:
        g0.stamp(px-1,1+lid+down,'ww wh' if g.s==1 else 'w');g0.dot('w',px+2,3)

# 眼、眉、口、视线，目光 -1 向外找，+2 向门口移。
MOOD={'自然':(0,0,0,0),'微笑':(0,0,1,0),'开心':(4,-1,3,1),'惊喜':(0,-4,4,-1),'好奇':(0,-2,5,-1),'害羞':(3,2,1,2),'关注':(1,0,0,-1),'温柔回应':(0,0,2,1),'闭眼':(3,1,1,0),'自然眨':(1,0,0,0),'笑开':(0,-1,3,0),'招呼':(0,-2,2,-1),'笑眨':(2,-1,2,0),'轻合':(3,0,0,0),'应声':(4,-1,2,0),'吸气':(0,-1,6,-1)}

def head(g,style='B',view=1,mood='微笑',tilt=0,gaze=0,swing=0,down=0):
    # 正、左前、侧、背；反向时只转结构坐标，发饰按远近重排。
    right=view<0;v=abs(view);a=style=='A';detail=style=='C'
    g=g.at(0,0,(-1 if right else 1)*(1.18 if a else 1.04 if detail else 1),1.16 if a else 1)
    p,l,e=g.p,g.l,g.e
    hx=[5,22,29,0][v]
    for k,rx,ry in [('#',17,12),('J',15,11),('L',13,9),('M',9,7)]:e(k,hx,12,rx,ry)
    l('H',hx-13,10,hx-7,4,hx,3,hx+7,5,hx+9,9,w=2);l('W',hx-10,7,hx-5,4,hx+2,4)
    l('K',hx-8,12,hx-3,8,hx+6,7,hx+11,10)
    l('Q',hx-7,10,hx-2,7,hx+4,7)
    e('#',0,39,36,32);e('J',0,39,35,31);e('K',-1,35,34,26)
    if v==3:
        for d in (-1,1):
            k=g.at(0,0,d);k.p('M',1,10,12,10,22,15,30,23,34,34,27,29,26,34,20,27,11,22,13,30,3,25)
            k.l('Q',1,11,13,12,22,17,29,24);k.l('H',15,18,22,21,29,28)
            k.l('J',34,42,28,53,21,59,7,64);k.l('L',32,43,23,53,10,57)
            k.l('L',23,42,16,53,6,59);k.l('I',29,56,15,65,7,66)
            k.l('K',5,51,0,61)
        e('#',0,35,23,19);e('J',0,34,22,18);e('L',0,32,20,16);e('K',1,34,16,12)
        l('H',-18,27,-10,21,1,19,13,23,19,32,w=2);l('Q',-14,25,-6,21,1,21)
        l('J',-14,40,-10,29,0,25,9,28,8,36,1,38,-5,36,-1,32)
        l('H',-9,45,0,48,12,45,16,38);l('Y',-26,25,29,31,w=2)
        for x,y in [(17,29),(23,35),(24,26)]:flower(g,x,y)
        return
    # 下巴偏向视线。侧脸另勾鼻尖及收向耳后的下颌。
    u=g.at(-tilt*.20,tilt);cx=[0,-10,-15][v]
    if v==2:
        u.p('#',-33,27,-37,37,-36,47,-41,53,-41,56,-36,57,-36,63,-33,66,-32,72,-28,75,-18,75,0,68,12,57,13,30)
        u.p('t',-32,27,-36,37,-35,48,-40,54,-39,56,-35,56,-35,63,-31,66,-31,71,-27,74,-18,74,-1,66,10,57,10,30)
        u.p('p',-32,31,-35,39,-34,49,-39,54,-35,54,-34,63,-28,71,-22,72,-9,63,-7,52,-16,32)
        u.l('w',-34,38,-35,46,-34,48,-38,53);u.l('s',-39,55,-33,55,-32,57)
    else:
        for k,x,y,rx,ry in [('#',cx*.45,47,32,26),('#',cx,58,23,17),('b',cx*.45,47,31,25),('s',cx,57,23,17),('t',cx*.6-1,47,29,24),('t',cx,57,21,16),('p',cx-1,46,25,23),('p',cx-1,57,19,14)]:u.e(k,x,y,rx,ry)
        u.l('h',cx-19,35,cx-13,31,cx-5,30,cx+5,31);u.l('w',cx-21,36,cx-16,33,cx-11,32)
    lid,brow,mouth,look=MOOD[mood];look+=gaze
    face=u.at([0,-14,-33][v],0)
    for x in ([-19,18] if v==0 else [-10,18] if v==1 else [15]):
        y=54-(lid==4)*2;face.e('t',x,y,7,4);face.e('s',x,y,6,3)
        face.l('t',x-4,y,x-2,y-1);face.l('t',x+1,y,x+3,y-1)
        if g.s==1:face.dot('r',x+3,y+2);face.dot('r',x+5,y);face.dot('r',x+2,y+3)
    face.l('s',-4,33,2,32,9,33);face.l('h',-3,34,4,33,9,34)
    for x,w0,far in [[(-22,14,False),(7,14,False)],[(-15,11,True),(5,14,False)],[(1,10,False)]][v]:
        eye(face.at(x,45),w0,lid,brow+(1 if mood=='好奇' and far else 0),look+(2 if not v else 0),far,down)
    if v<2:
        face.l('t',1,45,0,50,-3,53);face.e('t',0,53,4,2);face.l('h',-2,52,1,52)
        face.l('r',-3,54,-1,55,2,55);face.l('s',7,55,11,58,12,62);face.l('h',12,58,14,61)
        face.l('s',-6,56,-9,59,-9,61)
    else:face.l('s',6,56,9,58,9,61)
    f=face.at(0 if v<2 else 1,0,1 if v<2 else .69);left=-7 if not v else -6 if v<2 else -3
    if mouth in (2,3):
        bot=67 if mouth==3 else 65
        f.p('b',left,60,-1,61,5,60,10,58,8,62,4,bot,0,bot,left+2,63)
        f.p('D',left+2,61,3,61,8,60,5,bot-2,0,bot-1);f.l('w',left+3,61,4,61,7,60)
        f.l('F',0,bot-1,2,bot-2,5,bot-2)
    elif mouth==6:
        f.l('r',-3,62,0,61,3,62,w=2);f.l('D',-2,62,2,62);f.l('h',-2,64,2,64)
    elif mouth>=4:
        f.e('b',0,62,4 if mouth==4 else 2,4 if mouth==4 else 2);f.l('F',-1,64,2,64)
    else:
        f.l('r',left,62,1,63,7,62);f.l('b',left,61-mouth,0,62,4,62,9,61-2*mouth);f.l('h',-1,64,3,64)
    f.l('s',0,68,3,68,6,67);f.l('h',0,69,2,69)
    if v==2:
        u.l('b',-35,57,-35,61,-33,65,-31,67,-31,70);u.l('r',-25,58,-22,62)
    if v==1:
        u.p('J',-35,37,-32,39,-34,47,-35,51,-36,48)
        u.l('b',-34,43,-35,51,-34,56,-31,61,-30,63)
        if detail and g.s==1:
            u.l('h',-33,49,-33,51);u.l('s',-28,63,-24,67,-20,69)
            u.l('r',9,62,14,57,17,51);u.l('s',8,64,15,57,18,52)

    # 发旋、冷光和灯下暖挑丝分开铺色。
    part=[-3,-12,-25][v]
    for sign in [-1,1]:
        w0=35-part*sign;k=g.at(part,0,sign*w0/42)
        k.p('J',0,16,9,11,20,13,32,18,38,26,42,38,41,46,35,51,31,42,21,35,8,30,1,26,-2,24)
        k.p('L',0,14,12,11,24,15,34,21,40,32,40,40,34,37,37,42,25,34,18,32,8,28,1,24)
        k.p('M',0,13,11,10,21,13,32,19,38,27,27,23,32,28,17,25,23,29,10,26,3,22)
        k.p('H',1,13,10,10,19,12,27,16,34,23,22,18,25,22,13,19,15,22,6,19)
        k.l('Q',2,13,10,11,20,13,29,18,w=2);k.l('W',4,14,13,13,20,15)
        k.l('K',0,19,8,25,18,29,29,32,37,37);k.l('Q',4,17,14,21,21,22)
        k.l('M',10,26,18,31,26,33,32,38);k.l('H',27,30,35,32,40,38)
        if detail:
            k.l('W',17,16,21,17,28,21);k.l('H',14,25,23,27,28,29);k.l('K',38,32,40,37,40,42)
    l('J',part,13,part-1,19,part+1,23);l('M',part,21,part+4,26,part+7,30)
    for x in ([-31,31] if not v else [26 if v==1 else 8]):
        k=g.at(x,46+tilt*.35,-1 if x<0 else 1);k.e('b',3,2,5,8);k.e('t',3,2,4,6);k.l('h',1,0,2,-3,5,-3,6,-1);k.l('r',2,3,4,0,5,1)
        k.e('A',3,8,3,3);k.e('y',3,8,2,2);k.dot('w',2,7);k.l('Y',3,10,3+swing,14)
        k.e('n',3+swing,15,3,4);k.e('V',3+swing,15,2,3);k.l('U',2+swing,14,3+swing,13,4+swing,14);k.dot('w',2+swing,14)
    if g.s==.5:
        g.l('L',25,22,34,24,36,29,w=4)
    if not right or not v:
        k=g.at(26 if v!=2 else 21,24);k.l('A',-9,4,14,-13,w=3);k.l('Y',-8,3,14,-14,w=2);k.l('w',9,-11,14,-14)
        k.e('V',13,-13,3,2);k.dot('u',12,-14);k.l('X',-7,5,3,4,10,0,w=2)
        for x,y in [(-7,1),(2,-3),(2,5)]:flower(k,x,y)
        if detail and g.s>.5:
            k.l('Y',8,3,10,7,11,13,w=2);k.e('G',11,14,2,3);k.e('w',11,13,1,1)
    else:flower(g,-27,24)
