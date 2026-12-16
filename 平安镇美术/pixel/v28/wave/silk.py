"""冬青衫。沿肩峰、肘尖、袖口两面分列勾边；不整袖旋转。"""
from math import hypot

import numpy as np
from acting import grid, pt
from gesture import cell
from PIL import Image, ImageDraw
from v27.mom.face import COLORS
from v27.wave.step import boot
from v28.mom import ink, render

# 肘褶 / 袖内露出 / 绣花绕到内侧 / 坠布。回摆时绣花慢两格，腕根先走。
SILK=[(0,1,0,0,0),(19,2,0,1,0),(31,1,0,-2,1),(42,2,0,1,0),(50,1,0,0,0),
      (58,2,0,0,1),(65,1,1,1,2),(71,0,2,1,3),(76,2,3,1,4),(81,3,4,2,3),
      (85,4,4,5,2),(92,3,4,6,1),(98,3,4,4,2),(104,4,4,5,1),(110,4,3,5,2),
      (115,4,3,4,3),(121,3,3,1,2),(126,2,1,-2,3),(133,1,0,-1,0),(138,1,0,1,-1),(146,1,0,0,0)]


def sleeve(im, r, near):
    side='near_' if near else 'far_'
    sh,el,wr=[pt(r,side+q) for q in ('shoulder','elbow','wrist')]
    crease,lift,scroll,sag=grid(r['frame'],SILK)
    if near: crease,lift,scroll,sag=1+int(r['near_hand']=='half'),0,-r['bank'],0
    hand=cell(r[side+'hand'])
    im.alpha_composite(hand,(wr[0]-40,wr[1]-40))
    d=ImageDraw.Draw(im)
    # 依照重力加深下缘。提臂时从前臂外侧看到内侧，臂窝的一面仍暗。
    def make(a,b,lower):
        dx,dy=b[0]-a[0],b[1]-a[1];length=hypot(dx,dy)
        vx,vy=dx/length,dy/length
        def at(t,w):
            down=0
            if lower:
                # 腕下的垂布不跟着衣袖转向；腕桌处回缩，露手背与袖内一层阴影。
                down=sag*max(0,1-abs(t-19)/22)
                t=t-(34-length)*max(0,t)/34
            return round(a[0]+vx*t+vy*w),round(a[1]+vy*t-vx*w+down)
        return at
    def path(c,*points,n=1):d.line([p(*z) for z in points],ink[c],width=n,joint='curve')
    def block(c,*points):d.polygon([p(*z) for z in points],ink[c])
    p=make(sh,el,False)
    # 随肩起伏，袖山外侧收进、肘外侧积布。
    edge=10 if near else 9
    cap=[(-8,-3),(-7,-6),(-4,-9),(2,-10),(11,-edge),(20,-10),(26,-9),(31,-11),(36,-10),(40,-7),(42,-3),(42,3),(40,6),(36,8),(29,9),(23,8),(17,10),(4,10),(-3,8),(-7,5),(-8,2)]
    block('C',*cap)
    block('D',(-6,-5),(0,-9),(11,-8),(19,-6),(21,-3),(17,3),(12,5),(7,8),(-2,7),(-6,3))
    block('E',(-5,-3),(1,-7),(9,-6),(16,-3),(19,1),(13,1),(12,4),(6,5),(-2,4))
    block('F',(-5,-1),(0,-6),(5,-6),(8,-4),(4,-4),(0,-2),(-2,3))
    path('G',(-4,-2),(-2,-4),(3,-6),(5,-5))
    path('B',(5,8),(9,7),(15,4),(19,6),(22,6),(26,2))
    path('D',(19,-5),(24,-3),(27,3),(30,5),(34,3),n=2)
    path('E',(10,-6),(20,-7),(22,-4),(25,0),(26,4))
    path('F',(17,-7),(21,-6),(23,-3))
    path('B',(24,-6),(27,-7),(29,-6),(33,0),(34,4),(36,6))
    path('A',(27,-8),(30,-7),(33,-4),(36,2))
    path('O',*cap,cap[0]);path('B',(-7,-4),(-4,-7),(1,-9))
    # 肩峰高光只落在丝脊，褶根随屈臂挤进斜襟，外缝向肘延伸。
    path('G',(-2,-4),(2,-7),(8,-7),(12,-6))
    path('F',(-2,-1),(3,-4),(7,-3),(10,-4))
    path('D',(1,4),(3,3),(9,2),(13,0),(15,-2))
    path('F',(1,5),(6,3),(10,3))
    path('C',(12,5),(14,4),(17,2),(20,1))
    path('B',(15,8),(17,6),(20,6),(23,4))
    path('D',(8,8),(10,7),(17,5),(20,2))
    path('F',(9,-8),(14,-7),(16,-5),(19,-5))
    path('E',(18,-4),(21,-5),(24,-5),(26,-4))
    path('D',(22,-2),(24,-3),(28,-2),(32,-4))
    path('F',(20,-1),(23,0),(25,0),(29,-2))
    path('G',(24,0),(26,0),(27,-1))
    if crease>=2:
        path('B',(18,7),(22,5),(24,2),(26,1))
        path('E',(20,6),(23,4),(25,3),(29,2))
        path('A',(24,6),(27,4),(33,3))
    # 小臂的宽厚随翻腕而变；左手举高露小指侧，垂下时袖口朝鞋。
    p=make(el,wr,True)
    rim=12 if lift<3 else 11;inner=8-crease//2
    lines=[(-6,-3),(-4,-7),(0,-9),(4,-10),(9,-9),(16,-11),(23,-rim),(29,-rim),
           (30,rim),(20,rim-1),(14,10),(9,inner+1),(4,inner),(1,inner),(-3,6),(-6,3)]
    block('C',*lines)
    block('D',(-5,-2),(0,-8),(7,-7),(10,-6),(15,-9),(21,-10),(25,8),(15,9),(8,6),(6,2),(1,4))
    block('E',(-3,-2),(-1,-6),(4,-7),(8,-5),(14,-6),(18,-8),(17,-3),(10,2),(9,4),(3,3))
    path('A',(0,inner),(6,inner-1),(9,5-crease),(11,1-crease),(14,-3))
    path('C',(1,inner-2),(5,inner-3),(9,2-crease),(12,-2-crease))
    path('G',(3,4),(6,2),(9,-1-crease));path('F',(-2,-4),(2,-6),(5,-5))
    path('B',(-1,-7),(2,-4),(4,-1),(5,1))
    path('E',(12,6),(15,2),(17,0),(18,-3))
    if crease>1:
        path('B',(3,inner),(3,1),(0,-3),(-2,-3))
        path('D',(1,inner),(1,1),(-2,-2))
        path('B',(6,inner),(7,3),(6,-2),(8,-6))
        path('F',(10,-4),(9,0),(12,3))
    path('O',*lines[2:8]);path('O',*lines[8:14])
    path('B',(-3,-6),(-1,-8),(1,-8),(3,-7))
    path('A',(1,inner),(0,inner-2),(-3,5))
    # 不封死肘窝：同色的量从上臂延续到前臂。
    path('D',(-5,-4),(-4,-1),(-2,1),(1,2));path('E',(-4,-2),(-1,0),(1,0))
    path('E',(-5,-3),(-1,-2),(1,-2),(3,0));path('F',(-3,-4),(0,-4),(2,-3))
    path('C',(-1,2),(3,3),(6,3-crease));path('G',(1,-1),(4,-2),(6,-3))
    path('D',(6,-8),(9,-7),(13,-9),(16,-9));path('F',(11,4),(14,3),(18,2))
    path('B',(13,8),(16,7),(18,3));path('E',(16,-8),(19,-7),(20,-6))
    # 暗里衬绕过腕根，留亮腕在上，不以亮金直接截掌。
    path('O',(31,-rim+1),(33,-6),(33,-3),(34,0),(33,3),(33,7),(31,rim-1),n=2)
    path('A',(31,-rim+1),(32,-6),(33,-1),(32,7),(31,rim-1))
    # 袖贴两道包金，中间折枝与小花。弧边在掌心展开时压窄，不平切腕。
    def arc(t,w):
        k=1-(w/rim)**2
        return (t+round((2+lift/2)*k)-lift//2,w)
    band='OcbgABCCBAebO'
    for j,c in enumerate(band):
        t=19+j;w=rim-1+int(j>=2)
        if j==0: block('B',arc(18,-rim),arc(18,rim),arc(31,rim),arc(31,-rim))
        path(c,*(arc(t,i) for i in range(-w,w+1)))
    for sidew in [-rim,rim]:
        path('O',arc(20,sidew),arc(29,sidew),arc(31,sidew))
    for m in range(-2,3):
        v=scroll-2+6*m
        if abs(v)>rim-2:continue
        path('c',arc(24,v-2),arc(26,v),arc(24,v+2))
        d.point(p(*arc(26,v)),ink['g']);d.point(p(*arc(24,v)),ink['e'])
    path('e',arc(21,-8),arc(21,-4),arc(21,2));path('g',arc(29,-6),arc(29,1))
    for cx,cy in ((11,-5+scroll//2),(15,-2+scroll//2)):
        path('c',(cx-1,cy),(cx+1,cy));path('e',(cx,cy-1),(cx,cy+1));d.point(p(cx,cy),ink['g'])


def legs(im,r):
    d=ImageDraw.Draw(im)
    for s in ('far_','near_'):
        ax,ay=pt(r,s+'ankle'); kx,ky=pt(r,s+'knee')
        # 裙是闭合的，裤管只画金边内侧起的下截，不能从膝轴平切一块露在裙外。
        for j in range(max(ky,219),ay+3):
            t=(j-ky)/(ay-ky); x=round(kx+(ax-kx)*t); w=round(9-2*t)+(ay-6<=j<ay-3)
            d.line((x-w,j,x+w,j),ink['0']);d.line((x-w+1,j,x+w-1,j),ink['2' if s=='near_' else '1']);d.line((x-4,j,x-2,j),ink['3'])
        d.line((ax-6,ay-8,ax-2,ay-6,ax+5,ay-8),ink['0'])
        name=r[s+'boot'];img=boot(name.removeprefix('r_'),name.startswith('r_'),s=='near_');im.alpha_composite(img,(ax-24,r[s+'soleY']-19))


# 由半侧转正：先见到近侧细绺，再露远侧耳钉与坠珠，远鬓最后才垂出。
# 原头稿坐标，点号沿用母稿，减号让出珠后负形。
TEMPLE = {
    24: [
        (36, 47, 'kax/kad/kbad/kbad/kkad/.kkax'),
        (65, 44, 'ag/gyg/cfg/ygc/gc/gy/gy/gc/gg/tv/tj/te/tt'),
        (63, 50, '.k/.k/kb/.k/.k'),
    ],
    25: [
        (30, 44, ('dgcdd/gyygad/cyffya/gyygckbax/.cyckkbax/.kgkbkbax/.kyykbkax/.kkgbbkkad/'
                 '..ktbkbka/..tvtpkka/.tvjjtbkk/.tejjvpkk/.tvjvtkbk/.ktvtkbkk/.kktkbkk')),
        (62, 44, ('...ag/...gyyg/..cyfy/..gygc/..kcyc/..kbg/..kbg/.kkby/.kpkgy/.kbktvt/..kbtjt/'
                 '..kbtet/..kbtvt/..kk.t/.kbk/.kk')),
    ],
    26: [
        (35, 47, 'kbaxh/kbkax/bkbax/bkbkax/bkbkad/pbkkad/pbkkad/kbkka'),
        (64, 46, 'cyfy-/gygc-/.cyc/..g/..y/..g/..t/.tvt/tvjt-/tejj-/tvjt-/.tvt/..t'),
    ],
}


def reveal(clothes, r):
    patch=Image.new('RGBA',(96,86))
    mask=Image.new('L',patch.size)
    for x,y,pattern in TEMPLE[r['frame']]:
        for j,row in enumerate(pattern.split('/'), y):
            for i,c in enumerate(row,x):
                if c!='.':
                    mask.putpixel((i,j),255)
                    if c!='-':
                        patch.putpixel((i,j),COLORS[c])
    # 与 B 头稿同一颏下支点；不能直接在已点头的成片上盖一张正向耳坠。
    def nod(a):
        return a.rotate(-r['nod'],center=(48,56))
    clothes.paste(nod(patch),(72+r['lean'],r['drop']),nod(mask))


def body(r):
    # 角色共用头、袄、鞋型和裥裙。单独收放胸高、两个腰点和前摆，再叠双袖。
    keys=['view', 'mood', 'chest', 'lean', 'drop', 'hem', 'blink', 'gaze', 'swing', 'nod', 'turn', 'lock', 'hip', 'stride']
    def blank(b):pass
    clothes=render(**{k:r[k] for k in keys},near=blank,far=blank,feet=False)
    if r['frame'] in TEMPLE:
        reveal(clothes,r)
    src=np.asarray(clothes);y,x=np.indices(src.shape[:2]);x=x-120
    dy=y-r['drop']; bank=r['bank']; air=r['breath']
    # 领与胸先吸气，松回后腰带才逆向压到支撑侧。肩缝随双肩差走。
    tilt=r['far_shoulderY']-r['near_shoulderY']
    fall=np.interp(dy,[0,44,73,101,121,145,178],[0,0,tilt/2,tilt/4,bank,bank,0])
    lift=np.interp(dy,[0,50,76,104,122,146],[0.5,0.5,1,1,0.35,0])*air-np.clip(x/22,-1,1)*fall
    # 两膝先后顶起，脚落后裥边仍有一拍垂坠；由侧到正面时展开背面的裥。
    a,b,c=grid(r['frame'],[(0,0,0,0),(18,1,0,0),(26,7,0,1),(32,2,0,0),(36,-1,0,2),(44,0,3,0),(51,0,7,-1),(56,1,2,1),(60,0,-1,1),(67,0,0,0),(90,2,0,0),(98,0,1,-1),(105,0,0,0),(123,0,2,0),(131,1,0,0),(141,0,0,0)])
    spread=np.clip((dy-158)/61,0,1);u=x-r['hem'];rise=np.interp(u,[-54,-35,-22,-8,0,12,22,34,54],[0,a*.5,a,a*.5,c,b*.5,b,b*.6,0]);lift+=spread**2*rise
    # 过膝轮廓：摆布向外撑，落跟时褶根偏向反面。
    flare=np.sign(u)*(.28*rise+abs(bank)*.4)*spread
    # 追步膝峰先顶开右裥；膝开始收时下摆仍向外，落脚再垂回。
    if 34 < r['frame'] < 59:
        push,trail=grid(r['frame'],[(34,0,0),(38,4,1),(43,10,4),(47,13,7),
                        (49,13,8),(51,10,7),(54,4,4),(57,1,1),(59,0,0)])
        ky=r['far_kneeY']-15
        swell=np.interp(y-ky,[-39,-27,-14,-5,5,15,26,41,54],
                         [0,.11*push,.5*push,.87*push,push,.92*push,.69*push+.27*trail,trail,.9*trail])
        # 只动迈步侧，从褶根向外加宽，褶间花随膝走，腰线不动。
        outer=np.clip((x-9)/(25+swell),0,1)
        flare+=swell*outer
    sx=(120+x-np.rint(flare)).clip(0,239).astype(int);sy=(y+np.rint(lift)).clip(0,255).astype(int)
    return Image.fromarray(src[sy,sx])
