"""原格硬笔。折点只给像素列与行，底稿不做图层变形或图像重采样。"""
from PIL import Image, ImageDraw
from pathlib import Path

ROOT=Path(__file__).parent
# 乌发、花钿与金线、面部、青缎、朱绫、墨紫、羊绒
INK={s[0]:tuple(bytes.fromhex(s[1:]))+(255,) for s in '''
#241a30 i332238 j4a2e45 k67405a l8b586b mba8180 n624540
A7c3934 Bad5230 Cdf8733 Dffbb4a Effdf80 Ffff2bb
r843043 sbb5245 tdf7053
uFA9868 vffb983 wffd197 xffe1ad yfff0ce zff9372
0121e32 11b2b43 2184056 3155967 4167376 51c9489 63fb596 78ed8ae 8c1ebbd
L4c1931 M751d36 N9f2133 Ocb2c32 Pea4530 Qff6a33 Rff9c53
V3b2846 W513753 X76506b Y93637b Zcf8d89
ab37155 bdb9060 cefad70 deac68e effdf9e gfff0c5 hfff9e6'''.split()}

def blank(width=960):return Image.new('RGBA',(width,width*9//16))

class Pen:
    def __init__(self,im,x=0,y=0,sx=1,sy=1):
        self.im=im; self.d=ImageDraw.Draw(im); self.x=x; self.y=y; self.sx=sx; self.sy=sy
    def at(self,x=0,y=0,sx=1,sy=1):
        return Pen(self.im,self.x+x*self.sx,self.y+y*self.sy,self.sx*sx,self.sy*sy)
    def px(self,x,y):return round(self.x+x*self.sx),round(self.y+y*self.sy)
    def path(self,a): return [self.px(x,y) for x,y in zip(a[::2],a[1::2])]
    def p(self,k,*a): self.d.polygon(self.path(a),fill=INK[k])
    def l(self,k,*a): self.d.line(self.path(a),fill=INK[k])
    def dot(self,k,x,y):self.d.point(self.px(x,y),fill=INK[k])
    def stamp(self,x,y,*rows):
        for j,r in enumerate(rows):
            for i,k in enumerate(r):
                if k!='.':self.dot(k,x+i,y+j)


def bud(b,x,y):
    if abs(b.sx)<.7:b.stamp(x-2,y-2,'..E..','.PDP.','EDFED','.PDP.','..E..');return
    b.stamp(x-5,y-5,'....AA.....','...AQPR....','.A.ROO..R..','AQPOPNRQPA.','APNRFEOONA.','.AODFDQAA..','..QPENROQ..','.ARONAPON..','..PA..AA...')


def bun(b,x,y,little=False):
    h=b.at(x,y)
    h.p('#',-9,26,-15,20,-16,10,-12,4,-6,1,-3,0,6,0,12,3,16,9,17,15,14,21,6,28)
    h.p('j',-14,17,-14,10,-11,5,-5,2,4,1,12,5,15,11,12,20,4,26)
    h.p('i',-14,16,-10,10,-9,15,-2,19,7,18,10,16,1,16,-5,12,2,4,9,4,14,9,15,15,9,21,-7,23)
    h.p('k',-13,13,-11,7,-5,3,3,2,-3,5,-7,10,-8,7)
    h.l('l',-13,11,-9,6,-5,4,-4,4);h.l('m',-13,8,-10,5,-7,4)
    h.l('j',0,11,4,7,8,6,10,7);h.l('k',3,12,7,9,10,9,12,13)
    h.l('#',-12,13,-6,20,1,22,10,20)
    h.p('N',-15,15,-1,21,12,18,11,22,-1,26,-13,20);h.l('D',-14,16,-4,21,0,21,9,19)
    if little:
        h.p('O',-11,16,-20,11,-19,16,-15,19,-21,29,-17,27,-16,30,-9,20);h.l('R',-18,13,-9,17,-18,25)
    else:
        h.l('A',-23,10,17,23);h.l('E',-23,9,17,22);h.stamp(-25,7,'.DE.','DFED','DDDA','.AA.')
    bud(h,-11,19);bud(h,0,22)


def eye(b,child,exp,look,look_y,blink,far=False):
    # 眉峰与眼尾，局部坐标从外眼角向里，y=0 为内眼角
    tired=exp in ('shy','warm'); bright=exp in ('wow','ask','call'); half=blink==1
    if bright:b=b.at(0,-1)
    h=b.at(0,(-2 if bright else 1 if tired else 0))
    h.p('j',-1,-9,4,-12,9,-12,14,-10+(1 if exp=='watch' else 0),13,-9,7,-10,4,-10)
    if not child:h.l('r',1,-10,6,-11,9,-11,14,-9)
    b.l('u',1,-4,5,-7,9,-7,13,-5)
    if blink==2 or exp=='happy':
        if exp=='happy':b.p('i',-2,-2,2,-2,6,-5,10,-5,14,0,9,-3,6,-3,3,0,1,0)
        else:b.p('i',-2,-2,3,0,8,1,14,0,10,2,6,3,2,2);b.l('s',3,3,8,4)
        return
    if b.im.width==480:
        n=Pen(b.im,*b.px(6,0))
        if far:n.stamp(-2,-3,'.###.','yi#h#','yy#i#','.yAB.')
        elif child:n.stamp(-4,-3,'..####..','##ih#i#.','.yy##iy.','.yy##iy.','...ABC..')
        else:n.stamp(-4,-2,'..####..','###h#i#.','.yy##iy.','...ABC..')
        return
    top=-3 if half else -7 if child or bright else -5 if not tired else -4
    end=4 if child or bright else 3
    b.p('y',1,-1,5,top+1,10,top+1,14,0,10,end,5,end)
    ix=max(5,min(10,7+look)); e=b.at(ix,0)
    e.p('A',-4,-1,-3,top+1,2,top+1,4,-1,3,end-1,1,end,-2,end,-4,end-2)
    e.p('i',-4,-1,-3,top+1,2,top+1,3,-1,2,end-1,-2,end-1,-4,end-2)
    e.l('B',-2,end-1,1,end-1,2,end-2);e.l('C',0,end-1,1,end-1)
    e.p('#',-2,top+1,2,top+1,2,look_y,0,look_y+1,-2,look_y)
    if not half:e.stamp(-2,top+2,'gh','hF');e.dot('g',2,1)
    else:e.dot('g',-2,-1)
    b.p('#',-3,top,-1,top+2,3,top,8,top-1,11,top,14,-1,10,top+2,6,top+2,2,top+4,2,0,0,top+3)
    if not child:b.l('#',0,top+2,-2,top+2,-3,top+1);b.l('r',2,0,4,end-1)
    b.l('t',5,end+1,9,end+1,11,end);b.l('x',6,end+2,10,end+2)


def mouth(b,exp,child):
    if exp in ('wow','call'):
        b.stamp(-4,-2,'..ssss..','.srrrAs.','srLLLNr.','srLLLNr.','srNOOPr.','.sPQQs..','..stt...','...x....');return
    if exp=='happy':
        b.p('r',-9,-2,-4,0,3,0,8,-2,6,2,2,6,-3,6,-7,3);b.p('y',-7,-1,-4,0,4,0,6,-1,4,1,-4,1);b.p('P',-5,3,1,2,4,3,2,5,-2,5);b.l('R',-3,4,0,3);return
    if exp in ('watch','ask'):
        b.l('s',-4,1,-2,0,2,0,3,1);b.l('x',-1,2,1,2);return
    rise=3 if exp in ('warm','smile') else 1
    b.l('s',-7,-rise,-3,0,2,1,6,-1);b.l('r',-6,1-rise,-3,0,1,0,5,-1);b.l('t',-2,1,2,1);b.l('x',-1,3,2,3)
    if not child:b.l('P',-2,1,2,1)


def head(base,child,style,yaw,exp='rest',look=1,down=0,blink=0,pitch=0,swing=0):
    # 裸头 74 格。髻、鬓、耳、珠、下颌和前额按面转独立换位。
    w,h={'A':((1.32,1.23),(1.1,1.02)),'B':((1,1),(.90,.82)),'C':((.94,.94),(.83,.76))}[style][child]
    direction=1 if yaw>=0 else -1; a=abs(yaw); back=a==5
    b=base.at(sx=w*direction,sy=h)
    off=11 if not child else 7
    b=b.at(0,off); ang=min(4,a); cx=0 if back else ang*5
    if not child:bun(b,-ang*6 if not back else 0,-off)
    else:
        for sign in (1,-1):bun(b.at(sx=-sign),-26+sign*ang*2,-off+(5 if a>=3 and sign>0 else 0),True)
    b.p('#',-28,59,-36,49,-40,37,-40,26,-36,16,-28,7,-16,2,-6,0,9,0,22,3,31,9,37,18,40,27,40,40,37,49,30,58,19,65,2,68,-17,65)
    b.p('j',-37,40,-38,27,-33,16,-25,8,-12,3,6,1,20,4,29,10,35,18,38,30,37,45,27,57,6,64,-17,61)
    b.p('i',-36,44,-38,32,-28,37,-12,31,7,18,22,16,35,27,37,42,30,54,17,61,-9,64,-25,57)
    b.p('k',-38,32,-35,20,-30,15,-24,12,-27,16,-20,10,-11,7,-15,11,-7,8,-16,17,-16,13,-24,20,-23,16,-33,27,-31,22)
    b.l('l',-37,27,-35,21,-30,15,-26,13);b.l('m',-33,18,-30,15)
    b.l('k',-22,7,-14,4,-5,3,-1,4);b.l('k',6,6,14,6,22,9,27,13)
    b.l('#',-35,37,-27,36,-18,32,-12,26);b.l('k',-35,33,-26,31,-19,27)
    b.l('l',36,24,32,15,28,11);b.l('m',35,19,33,16)
    if back:
        b.p('#',-32,46,-15,50,-3,53,13,49,32,40,28,53,18,63,0,68,-13,65,-24,57)
        b.l('j',-35,40,-19,46,-3,47,13,42,28,32);b.l('j',29,40,16,50,-6,57,-18,58)
        b.l('k',-33,37,-24,40,-16,39);b.l('k',14,53,27,45,33,36)
        b.p('i',-19,25,-17,16,-6,5,1,3,12,6,19,19,20,29,15,24,12,14,4,10,-3,10,-13,17)
        if not child:bun(b,0,-off)
        return
    f=b.at(0,pitch)
    chin=round(cx*1.23); left=-32+ang*5; cheek=32+ang
    f.p('#',left,32,left+5,20,20,14,cheek,24,cheek+1,41,cheek,53,cheek-3,62,chin+6,73,chin,74,chin-6,73,left+5,62,left,54)
    f.p('t',left+1,34,left+7,21,19,15,cheek-1,25,cheek,42,cheek-1,54,cheek-4,61,chin+5,72,chin,73,chin-6,72,left+6,61,left+1,54)
    f.p('v',left+4,36,left+10,27,cx+3,19,cheek-4,28,cheek-1,41,cheek-2,54,cheek-5,61,chin+4,71,chin-2,71,left+10,62,left+6,55)
    f.p('w',left+9,37,cx+2,23,cheek-4,30,cheek-1,43,cheek-3,55,cheek-5,59,chin+4,70,chin-3,70,left+12,59,left+10,53)
    f.l('x',cheek-3,34,cheek-2,46,cheek-4,52);f.l('u',left+5,45,left+7,58,chin-6,69)
    if ang==4:
        f.p('r',31,44,35,42,40,50,40,52,34,55);f.p('w',30,44,34,43,39,50,39,51,32,54);f.l('x',35,46,38,50)
    else:
        n=f.at(0 if not ang else (7,15,22)[ang-1],52)
        n.p('v',0,-6,3,-1,3,1,-2,2);n.l('t',-1,1,1,2,3,1);n.l('y',1,-2,2,-1)
    # 颊红放在外眼下；远眼逐列收窄，不压近眼
    eye_y=44 if child else 43
    for side in (1,-1):
        if side==1 and ang==4:continue
        ex=[-24,-18,-11,-5,6][ang] if side<0 else [24,28,32,34][ang]
        scale=1 if side<0 else [1,.89,.7,.43][ang]
        e=f.at(ex,eye_y,-side*scale,1)
        e.p('v',-3,8,0,6,8,6,12,9,9,13,1,14,-3,12)
        e.p('z',-2,9,3,7,8,8,10,11,6,12,0,12)
        e.l('x',1,8,3,8);e.dot('x',6,9)
        if exp=='shy' or child:
            for k in (1,4,7):e.l('t',k,12,k+1,10)
        eye(e,child,exp,-side*direction*look,down,blink,side>0)
    mouth(f.at([0,6,14,20,28][ang],61 if child else 60,.76 if ang>=3 else 1),exp,child)
    # 分缝与齐刘海
    part=cx if child else cx+4
    b.p('i',left-5,38,left,19,2,9,28,12,37,22,39,35,part+7,24,part,18,left+14,31,left+6,33,left+4,46)
    if child:
        b.p('i',left+4,25,part,17,31,23,35,30,part+6,29,part+4,24,part+4,30,part-8,31,part-10,25,part-13,31,left+4,32)
        b.l('j',left+9,27,part-16,20,part-8,16);b.l('k',part-7,20,part-8,24,part-7,27)
        b.l('#',left+8,32,part-13,31,part-9,27);b.l('j',part+4,17,part+9,24,part+14,26)
    else:
        b.p('j',-26,24,-11,13,part,7,part+6,10,part-2,13,-4,21,-13,24,-5,18)
        b.l('k',-11,22,0,16,part,12);b.l('#',left+4,34,part-6,23,part+1,17)
        b.l('k',part+4,14,part+10,22,34,28)
    ear=left-2
    b.p('#',ear-5,41,ear,35,ear+6,37,ear+7,47,ear+5,54,ear,53,ear-4,49)
    b.p('u',ear-4,42,ear-1,37,ear+4,38,ear+6,45,ear+4,52,ear,51,ear-3,48)
    b.l('s',ear-2,45,ear-2,41,ear+1,40,ear+3,43,ear,45,ear+1,47)
    b.l('x',ear-3,43,ear-2,39,ear+1,38)
    b.p('i',ear+2,35,ear+6,29,ear+10,29,ear+7,43,ear+8,48,ear+5,44)
    b.l('#',ear+7,33,ear+6,42,ear+10,50)
    if not child:
        b.l('A',ear+2,51,ear+2+swing,65);b.l('E',ear+3,51,ear+3+swing,65)
        b.stamp(ear+swing-1,62,'..DE...','.A55A..','.5785..','378853.','367653.','.3543..','..3A...','..D....')
        b.stamp(ear,49,'.DED.','DFECA','.CA..')
        bud(b,-31,22);bud(b,-25,17);b.l('D',-39,27,-37,24,-29,20,-18,13);b.dot('F',-36,23)
    else:bud(b,-31,18);b.stamp(ear+1,49,'.D.','DFE','.B.')
    if style=='C':
        for x,y in [(-26,13),(-20,10),(-12,7)]:b.stamp(x,y,'.7.','8F6','.5.')
        b.l('l',-32,28,-23,23,-10,12);b.l('k',-18,6,-8,2,0,2)
