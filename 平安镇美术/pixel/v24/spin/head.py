"""回灯渡 · 头部转绘。以两眼平线中点为原点，0 正面，90 左侧，180 背。"""
from pathlib import Path
import sys
from math import sin, cos, radians

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'cub'))
from PIL import Image, ImageDraw, ImageChops, ImageOps
import face


def sat(v): return max(0,min(1,v))


def along(t,keys):
    for (a,*p),(c,*q) in zip(keys,keys[1:]):
        if t<=c:
            f=sat((t-a)/(c-a))
            return tuple(x+(y-x)*f for x,y in zip(p,q))
    return keys[-1][1:]


# 角度：近眶、远眶、鼻心、额镜、下颌中线。绒口的侧投影比鼻收得晚。
PLAN=[(0,63,1,-63,1,0,0,1,0,1),
      (10,51,1.04,-75,.91,-24,-19,.98,-22,.99),
      (25,27,1.06,-94,.74,-54,-48,.93,-48,.94),
      (40,1,1.04,-108,.54,-82,-73,.82,-70,.84),
      (55,-25,1.01,-114,.28,-106,-94,.68,-86,.76),
      (68,-46,.98,-116,0,-118,-104,.51,-94,.68),
      (80,-65,.91,-116,0,-126,-110,.36,-97,.6),
      (90,-77,.82,-116,0,-131,-112,.22,-99,.55),
      (94,-79,.8,-116,0,-131,-112,0,-99,.55)]


def nape(b,angle):
    """背绒的弧口从耳后绕至后脑，轮廓被面颊和耳根压住。"""
    p,l,o=b.p,b.l,b.o
    left=cos(radians(angle))
    width=(1-left)*58
    if width<6:return
    cx=111-width*.96
    for y,j in [(42,1),(11,0),(-19,1),(-48,0)]:
        span=width*(1-.18*(abs(y)/49)**2)
        x=cx*(1-.17*(abs(y)/49)**2)
        def band(c,w,dy):
            l(c,w,x-span,y+dy-13,x-.76*span,y+dy-8,x-.56*span,y+dy+2,
              x-.4*span,y+dy+4,x-.16*span,y+dy-10,x,y+dy-13,
              x+.16*span,y+dy-10,x+.4*span,y+dy+4,x+.56*span,y+dy+2,
              x+.76*span,y+dy-8,x+span,y+dy-13)
        band(3,24,8);band(19 if j else 12,18,9);band(24 if j else 15,12,6)
        band(27 if j else 16,6,3);band(5,12,-5);band(7,5,-9)
        if span>19:
            for s in [-1,1]:
                for u,v in [(.24,-2),(.31,2),(.39,4),(.52,3),(.64,-1),(.71,-5)]:
                    z=x+span*s*u
                    p(23 if j else 13,z-4,y+v+7,z+3,y+v+8,z+s*2,y+v+16)
                    p(26 if j else 16,z-3,y+v+3,z+3,y+v+3,z+s*2,y+v+11)
    # 背花为铜钱绣球，不给后脑再嵌一枚银镜。
    if angle>101:
        w=sat((angle-99)/59)
        x=104*sin(radians(angle))
        for i,r in [(2,42),(12,40),(16,38),(14,35),(5,32),(7,28),(3,24),(15,21),(6,17)]:o(i,x,-5,r*w,r)
        for a in range(0,360,45):
            u,v=cos(radians(a)),sin(radians(a))
            o(16,x+30*w*u,-5+30*v,2*w,2)
            o(15,x+10*w*u,-5+10*v,4*w,4)
        o(17,x,-5,7*w,7)


def outer_ear(b,a,rise):
    face.ear(b,rise)
    if a<=92:return
    p,l=b.p,b.l
    k=sat((a-92)/35)
    y=-61-rise
    p(20,-15,-10,7,-30,10+24*k,y+5,15+27*k,y+11,14+34*k,y+27,
      7+39*k,-10,5+33*k,3,3+21*k,16,8,18)
    p(25,-9,-10,5,-25,12+22*k,y+7,14+26*k,y+14,12+33*k,y+26,
      5+36*k,-11,5+29*k,-1,14,10)
    p(27,3,-22,12+21*k,y+8,12+23*k,y+14,10+25*k,y+26,7+16*k,y+21,6+9*k,-20)
    l(23,3,6,-10,14+17*k,-16,11+26*k,y+28)


def skull(b,a):
    o=b.o
    o(1,0,-5,121,104);o(4,0,-5,119,102);o(5,0,-14,117,90)
    o(7,-4,-50,98,55);o(6,-2,-39,100,58)
    # 侧颊暗绒托住金鼓，后颈的火云从肩上折回。
    l=b.l
    o(3,0,45,93,60);o(5,0,38,92,57)
    for s in [-1,1]:
        for i,v in [(3,9),(12,5),(16,2),(5,-2)]:
            l(i,6,0,74+v,s*22,67+v,s*42,69+v,s*60,74+v,s*78,66+v,s*89,57+v)
    nape(b,a)
    for s in (-1,1):
        x=66*s*cos(radians(a))-28*sin(radians(a))
        y=-82+4*s*sin(radians(a))
        o(3,x,y,23,13);o(12,x,y-3,18,11);o(15,x,y-4,15,9)
        o(7,x,y-6,13,8);o(9,x-4,y-9,6,3)
        s*=cos(radians(a))
        b.l(13,4,x-s*37,y+11,x-s*26,y,x-s*11,y-3)
        b.l(16,2,x-s*37,y+10,x-s*29,y+1,x-s*15,y-4)


def head(b,x,y,yaw,pitch=0,tilt=0,lid=0,lash=0,smile=0,gap=.38,rise=0,look=0):
    angle=yaw%360
    side=1 if angle<=180 else -1
    a=min(angle,360-angle)
    sn,cs=sin(radians(a)),cos(radians(a))
    b.set(x,y,tilt,side)
    root=b.m
    def part(u,v,sx=1,sy=1,r=0):
        b.m=root
        b.set(*b.at(u,v),tilt+side*r,side*sx,sy)
    p,o,l=b.p,b.o,b.l
    nx,nw,fx,fw,nose,disc,sc,jaw,jw=along(a,PLAN)
    # 离镜耳移至头盔背后，只透轮廓；转背时再从后脑另一边翻出。
    part(-88*cs-12*sn,-53-6*sn+21*sat((sn-.77)/.23),-cs,.99,-6*cs)
    if abs(cs)>.04:outer_ear(b,a,rise*.6)
    def near_ear():
        if a>=149:
            # 背过来只见耳背，左右外翻，耳根先隐入头壳。
            part(88*cs+6*sn,-53,cs,.99,-cs*6-rise*.52)
            outer_ear(b,a,rise)
        elif a<=104:
            part(88*cs+6*sn,-52+3*sn,.78+.22*abs(cs),1,cs*6+rise*.52)
            outer_ear(b,a,rise)
        else:
            k=sat((a-104)/45)
            part(88*cs+6*sn,-52+3*sn,1,1,cs*6+rise*.52)
            y=-61-rise
            t=28-62*k
            p(2,-17,-5,t-24,y+32,t-15,y+12,t,y,t+11,y+7,t+23,y+26,23,-7,12,8,-8,16)
            p(20,-15,-6,t-21,y+31,t-13,y+15,t,y+2,t+9,y+8,t+17,y+26,21,-8,11,5,-8,14)
            p(24,-11,-7,t-18,y+30,t-11,y+16,t,y+4,t+8,y+10,t+15,y+26,17,-10,4,1,-5,7)
            p(26,-7,-12,t-9,y+20,t,y+4,t+8,y+14,t+7,y+29,t,y+22,t-2,y+35)
            p(23,-7,-10,t+9,y+36,t+12,y+28,14,-10,1,2,3,-7)
            l(27,3,t-6,y+18,t,y+9,t+5,y+15)
            # 耳背掩到最后才合住耳窝，粉红内折逐渐退成一线。
            if a<116:
                q=(116-a)/12
                left=t-4-14*q
                p(3,t+1,y+17,t+5*q,y+27,t-2,-11,t-6-7*q,0,left,-10)
                p(38,t+1,y+21,t+3*q,y+28,t-4,-11,t-5-5*q,-4,left+4*q,-12)
                l(40,2,t,-16,t+1,y+26)
    b.m=root
    skull(b,a)
    shell=b.im.copy() if a>=120 else None
    near_ear()
    if shell:
        # 先掩耳垂，再掩耳根，最后只剩上缘。
        b.m=root
        v=along(a,[(120,-20),(130,-43),(142,-71),(152,-104),(161,-140)])[0]
        mask=Image.new('L',b.im.size)
        ImageDraw.Draw(mask).polygon(b.pts([-200,v+29,-116,v+12,-67,v,-25,v-6,80,v-7,80,200,-200,200]),255)
        b.im.paste(shell,(0,0),ImageChops.multiply(mask,shell.getchannel('A')))
    part(-16*sn,-90+pitch*.36,side,1,-21*sn+6*(1-sn))
    face.horn(b)
    if sc>.06:
        for s in [-1,1]:
            if s<0 and a>48:continue
            part(disc,-50+pitch,sc*s,1-abs(pitch)*.008)
            l(4,7,35,-18,41,-16,43,-9,38,-4,29,-3,22,3,20,14,14,23,5,28,1,31)
            l(13,4,32,-19,40,-17,42,-12,39,-7,28,-5,21,2,19,13,13,21,4,25,0,31)
            l(16,2,33,-20,39,-18,41,-13,38,-9,27,-7,20,2)
            p(8,0,43,5,35,12,33,8,39)
    # 金鼓、面颊与瞳分设轴线，退转时收远眶和远鼓而不挤压眼珠。
    for s in [-1,1]:
        k=sat((74-a)/50) if s<0 else sat((165-a)/42)
        if k<=0:continue
        u=110*s*cs-15*sn
        part(u,14+pitch*.2,s*k*(.88+.3*sn),1,4*s)
        o(18,0,0,22,31);o(23,0,0,20,29);o(25,1,-4,18,23)
        b.gild(6,0,15);o(12,9,0,9,12);o(15,10,-2,7,10);o(17,9,-6,4,4)
    if a>=128:return
    # 斜后看到的是面鼓压住的半眼与下巴边缘，不让五官在头侧收成一个迷你正脸。
    if a>93:
        before=b.im.copy()
        u=along(a,[(93,8),(103,-47),(112,-75),(115,-93),(129,-127),(142,-161)])[0]
        mask=Image.new('L',b.im.size)
        b.m=root
        ImageDraw.Draw(mask).polygon(b.pts([u-24,-180,u-15,-75,u+4,-50,u+9,-43,u+6,-34,u+8,-14,u+9,4,u+6,18,u-1,32,u-10,34,u-6,40,u-12,47,u-4,46,u-12,56,u-19,68,u-38,81,u-56,118,u-60,150,240,150,240,-180]),255)
        k=sat((a-95)/39)
        nx,nw,nose,jaw,jw=-79-9*k,.8,-131+58*k*k,-99+90*k*k,.55
        mask=ImageChops.multiply(mask,before.getchannel('A'))
    # 鼻梁与口绒同托于面骨，斜看远侧也留厚度。
    part(nose,18+pitch,1,1)
    p(2,-8,-3,41,-6,45,36,6,43,-9,35)
    p(5,-7,1,39,-4,42,33,5,41,-7,33)
    for s,u,w in [(-1,fx,fw),(1,nx,nw)]:
        if w<.12:continue
        part(u,pitch*.88+2*s*sn,s*w,(1 if s>0 else 1-.16*sn)*(1-abs(pitch)*.004),s*3)
        o(2,0,38,37,20);o(6,0,36,36,21);o(38,0,40,28,15);o(39,-2,39,25,12)
        for i in range(3):l(37,2,-14+i*10,41,-10+i*10,36)
        face.eye(b,lid,lash,(-6*sn+side*look)*s-1,pitch*.32,smile,3*lid-rise*.35)
        if 105<a<115 and .2<lid<.65:
            # 半帘转入金鼓背后时，近根两束先收窄再翻起。
            e=-35+58*lid
            if lash>.55:
                p(0,-5,e,1,e+1,8,e+8,1,e+5)
                p(0,5,e-1,11,e,18,e+5,10,e+4)
            else:
                p(0,-8,e,-4,e-7,0,e-10,-2,e,-5,e+1)
                p(0,1,e,7,e-8,12,e-10,7,e,4,e+1)
    if sc>.02:
        part(disc,-50+pitch,sc,1-abs(pitch)*.008)
        face.mirror(b)
    profile=sat((a-66)/22)
    turn=sat((a-98)/40)
    if a>55:
        part(jaw,58+pitch,jw,1-.23*sn-.69*turn)
        o(2,7,18,73,34);o(19,8,18,70,32);o(24,8,13,67,29)
    part(jaw+4*profile,53+pitch-10*turn,jw,1-.22*sn-.7*turn,-6*sn)
    face.jaw(b,gap*(1-.65*sn),0)
    # 口绒外梢接住颊底；侧面露出前端隆起的厚度。
    if a>51:
        part(nose,42+pitch,sat((a-51)/18),1-turn*.6)
        p(2,21,-14,-9,-4,-13,12,-9,24,21,17)
        p(23,8,-12,-7,-1,-11,11,-7,21,10,15)
        p(26,2,-4,-7,6,-6,15,4,16)
    for s in [-1,1]:
        w=1-.20*sn if s==1 else sat((74-a)/74)
        if w<.03:continue
        part(nose,42+pitch,s*w,1-.15*sn-.63*turn,-4*sn)
        face.whisker(b)
    if a<=30:
        part(nose,18+pitch)
        face.nose(b)
    else:
        q=sat((a-30)/45)
        k=1-.31*q
        part(nose,18+pitch,k)
        for s in (-1,1):
            w=1-q if s<0 else 1
            if w<.04:continue
            for u,v,r in ((25,-13,11),(38,12,13)):
                x=s*u*w
                o(2,x,v,r+2);o(29,x,v,r+1);o(32,x,v,r);o(34,x-2,v-2,r-3)
                b.gild(x,v-4,r-3);o(7,x,v-6,r-6);o(17,x-2,v-8,2)
        part(nose,18+pitch)
        o(2,0,4,26-5*q,16);o(4,0,2,24-5*q,15);o(7,0,0,23-5*q,13)
        o(2,16,6,6,5);o(20,15,3,4,2)
        b.gild(-4*q,0,15);p(17,-11,-3,-7,-10,1,-10,-6,-3)
    if a>93:
        b.im.paste(before,(0,0),mask)
    # 颊白绒压住口角之后才藏到耳鼓下。
    k=sat((a-63)/29)*sat((124-a)/18)
    if k>.04:
        part(110*cs-15*sn,14+pitch*.2,k,.44+.4*k)
        p(18,-6,22,-26,14,-35,9,-33,17,-43,14,-39,25,-46,23,-42,39,-33,44,-36,47,-18,52,4,49,16,42,14,45,22,33,29,27,25,17,15,26)
        p(22,-19,23,-31,15,-28,22,-38,18,-34,29,-42,26,-37,37,-26,43,-30,45,-13,49,3,46,12,40,12,42,24,30,24,23,12,29)
        p(25,-17,26,-27,21,-25,27,-35,24,-28,33,-37,31,-21,42,-23,39,-6,45,3,40,2,43,16,35,20,29,4,34)
        l(27,2,-24,32,-15,35,-8,39,6,37)


def finish(im,standing=True):
    # 取整后的外梢可能只斜接一两格；若脱离的是整件饰物，必须停下重画。
    w,h=im.size
    l,t,r,d=im.getbbox()
    assert 0<l<r<w and 0<t<d<h,(l,t,r,d)
    if standing:assert d==476
    alpha=im.getchannel('A')
    assert {a for _,a in alpha.getcolors()}=={0,255}
    ImageDraw.floodfill(alpha,(w//2,340 if standing else h//2),0)
    assert alpha.histogram()[255]<=10,(alpha.histogram()[255],alpha.getbbox())
    im.paste((0,0,0,0),(0,0,w,h),alpha)
    # 冠座到耳根，检查闭合的针孔；只补眉根和角座压边，保留轮廓外负形。
    cap=ImageOps.invert(im.getchannel('A').crop((0,t-1,w,t+94)))
    ImageDraw.floodfill(cap,(0,0),0)
    assert cap.histogram()[255]<=10,cap.getbbox()
    im.paste((*face.C[2],255),(0,t-1,w,t+94),cap)
    return im
