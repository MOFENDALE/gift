"""门边握点、松手、招人。腕为原点。"""
from math import radians,sin,cos
from ink import Pen,C


def finger(g,a,b,c,r,lit=True):
    x,y=a;u,v=b;m,n=c
    for k,r0 in [('b',r),('p' if lit else 't',r-1)]:
        g.l(k,x,y,u,v,m,n,w=2*r0+1)
        for px,py in (a,b,c):g.e(k,px,py,r0,r0)
    if g.s==1:
        g.l('s',u-1,v+1,u+1,v+1);g.l('h' if lit else 'p',m-1,n-1,m,n-1)
    else:g.dot('h',m,n)


def grip(g,kind):
    # 门扇厚边在 x=-24，四指绕左棱，拇指留在屋内面。
    p,l=g.p,g.l
    if kind in ('扶','推','探','离'):
        for i in range(4):
            y=-9+i*5;x=[-30,-32,-31,-27][i]+(4 if kind=='离' else 0)
            finger(g,(-14,y),(-22,y-1),(x,y-2+(i if kind=='探' else 0)),3,i<3)
        p('b',4,-8,-10,-11,-20,-10,-22,3,-18,9,-8,10,4,8)
        p('t',4,-7,-9,-10,-19,-10,-21,2,-17,8,-6,8,4,6)
        p('p',2,-7,-11,-10,-19,-9,-20,-1,-16,3,-1,3)
        l('s',-16,-5,-14,-4,-16,3,-13,5)
        tx,ty=(-19,-18) if kind=='推' else (-16,-17) if kind=='扶' else (-17,-14)
        finger(g,(-5,-4),(-10,-10),(tx,ty),4)
        l('t',-13,-6,-9,-3,-6,-2,w=3);l('h',-6,-7,-12,-12)
        return
    p('b',4,-7,-8,-11,-20,-13,-25,-9,-25,7,-21,11,-12,12,-5,8,4,8)
    p('s',4,-6,-8,-10,-20,-12,-24,-9,-24,6,-19,9,-13,10,-5,6,4,7)
    p('t',1,-6,-8,-9,-20,-10,-23,-8,-22,4,-17,6,-12,6,-9,3)
    p('p',1,-6,-11,-8,-21,-8,-19,0,-13,3,-8,0)
    l('r',-18,3,-13,5,-7,5);l('s',-18,-7,-12,-4,-15,-2);l('h',-10,-6,-3,-5)
    pull=kind=='拉';free=kind=='松'
    for i in [3,2,1,0]:
        y=i*5-9;x=-28+(1,0,0,2)[i]-int(free)*2
        finger(g,(-21,y),(-25,y-1),(x,y+int(pull)),3,i<2)
        l('r',-23,y+2,-26,y+2,x,y+2);l('h',-24,y-2,-26,y-2)
        if pull:l('t',x,y,x+1,y)
    press=kind=='斜压'
    finger(g,(-7,-3),(-12,-10),(-18 if press else -20,-14 if free or press else -11),4)
    if press:l('h',-19,-16,-16,-14,-12,-11)
    else:l('h',-21,-13,-17,-12,-13,-11)
    l('p',-12,-9,-11,-9);l('t',-9,-6,-10,-9,-13,-8,w=3)
    l('s',-14,-6,-11,-4,-7,-3);l('t',-5,-4,-3,-2,1,-2,w=2)
    g.dot('b',-10,-2)


class Turn(Pen):
    """腕的局部坐标；仅换原稿控制点。"""
    def __init__(self,g,angle):
        super().__init__(g.im,g.x,g.y)
        self.c=cos(radians(angle));self.b=sin(radians(angle))
    def pt(self,x,y):return super().pt(self.c*x-self.b*y,self.b*x+self.c*y)
    def e(self,k,x,y,rx,ry):
        # 圆头关节在斜方格时也保持厚度。
        if rx==ry:
            u,v=self.pt(x,y);r=max(1,round(rx*self.s))
            self.g.ellipse((u-r,v-r,u+r,v+r),C[k]);return
        super().e(k,x,y,rx,ry)


def drop(g,angle,relax):
    k=Turn(g,angle);l,p=k.l,k.p
    p('b',-7,-6,7,-6,10,7,8,16,-7,15,-10,6)
    p('t',-6,-4,6,-4,8,8,7,14,-6,14,-9,6)
    p('p',-5,1,3,1,5,12,-5,12)
    for i in range(4):
        x=6-i*4;y=(24,28,27,24)[i]-relax
        finger(k,(x,11),(x-1,17),(x-1-relax*.5,y),2,i<3)
    finger(k,(-5,5),(-10,10),(-11,16-relax),3)
    l('t',-5,9,3,10,7,11,w=2);l('h',-6,4,-4,7)


def invite(g,angle,spread,curl):
    """画左小指、画右拇指。侧掌开始时食中指有遮挡，卷指后才盖住掌纹。"""
    k=Turn(g,angle);l,p=k.l,k.p;w=7+spread*4
    p('b',-6,6,-7,-1,-w,-11,-w+1,-18,-5,-21,5,-21,w-1,-16,w,-10,7,-1,6,6)
    p('t',-5,4,-6,-2,1-w,-12,2-w,-18,-4,-20,4,-20,w-2,-16,w-1,-10,5,-1,5,4)
    p('p',-5,0,1-w,-12,2-w,-17,3,-19,4,-12,1,-6,-3,-3)
    l('h',2-w,-8,2-w,-13,3-w,-17);l('s',-4,-1,2,-2,6,-5)
    if spread>.35:
        l('s',3-w,-14,-1,-12,3,-14,5,-16);l('s',-5,-7,-2,-9,2,-9,5,-12)
        l('r',4,-13,2,-10,2,-7,5,-5)
    if spread>.1:
        tx=6+spread*12;ty=-11-spread*4-curl
        finger(k,(6,-8),(tx-4,ty+4),(tx,ty),4)
        p('t',3,-4,3,-9,8,-14,11,-10,7,-5)
        l('p',4,-7,6,-10,10,-12,w=2);l('h',tx,ty-2,tx+1,ty-1)
    else:l('h',3,-17,4,-12,3,-6)
    for i in range(4):
        x=(i-1.5)*(2.15+2.8*spread)
        tip=[30,35,38,35][i]-round(5*(1-spread));end=x+(i-1.7)*spread*(1.4-curl)
        mid=-(tip-7)+curl*(tip-[27,30,31,30][i]);z=-tip+curl*(tip-[14,13,13,15][i])
        finger(k,(x,-17),(x,mid),(end,min(mid,z)),3,i!=0)
        if curl>.32:
            finger(k,(x,mid),(end,mid+2),(end,min(-12,z)),3,True)
            l('t',end-1,min(-12,z),end+1,min(-12,z))
            if g.s==1 and curl>.68:
                l('s',end-1,z-2,end+1,z-2);l('h',end-1,z-1,end+1,z-1)
                l('r',end-1,z+2,end+1,z+2)
        if i>0 and spread>.45:
            if g.s==1:
                l('s',x-2,mid,x-2,mid+3);l('t',x-1,mid+4,x+1,mid+4)
                l('h',end-1,min(mid,z)-2,end+1,min(mid,z)-2)
                l('s',x-2,mid-1,x-2,-19)
            else:
                l('r',end-2,min(mid,z)+1,x-2,mid,x-2,-19)
                l('p',end,min(mid,z),x,mid,x,-18,w=2)
                if curl>.62:l('s',end-1,z,end+1,z)
                k.dot('h',end,min(z,mid)-1)

    if curl<.7:
        l('t',-w+2,-16,-3,-15,3,-16,w=2)
        l('p',-w+2,-17,0,-16,4,-17,w=2)
    if spread<.3:
        p('p',-4,-17,4,-17,4,-9,-2,-7,-5,-11)
        l('s',-3,-11,0,-9,2,-9)

    if spread<.25:l('h',3,-26,3,-24,3,-20)
    if g.s==1:
        l('s',-3,0,1,-1,4,-1)
        if spread>.65:
            l('r',6,-12,8,-15,11,-16);l('s',4,-10,6,-12)
    else:
        l('t',-3,-3,0,-3,2,-5);l('s',-4,-1,1,-1)




def edge_hand(g,angle,step):
    # 宽掌 → 贴拇 → 叠指 → 只露拇根；回程用同样的三档厚度。
    k=Turn(g,angle);p,l=k.p,k.l
    n=10-step
    p('b',-7,-5,6,-5,n,7,n,15,-n,16,-n,7)
    p('t',-6,0,5,0,n-1,8,n-1,15,1-n,15,1-n,6)
    p('p',-6,1,3,1,n-3,9,n-2,15,3-n,15,2-n,6)
    if step==1:p('s',-8,11,-8,22,-5,24,5,24,7,11)
    for i in range(4 if step==1 else 3):
        x=[[],[6,2,-2,-6],[4,0,-4],[3,0,-3]][step][i]
        tip=[[],[25,29,30,27],[29,31,29],[30,33,31]][step][i]
        finger(k,(x,12),(x,18),(x-1,tip),2 if step==1 else 3,i>0)
    if step<3:
        finger(k,(-5,5),(-n,11),(-n,20 if step==1 else 16),3)
        l('s',-n+1,11,-5,9,-4,7);l('h',-n,12,-n,16)
    else:
        k.e('s',-6,12,2,2);l('p',-7,11,-7,13,-3,14,w=2);k.dot('h',-8,12)
    l('t',-4,11,3,10,5,13,w=2);l('s',-6,6,-2,4,2,4)
