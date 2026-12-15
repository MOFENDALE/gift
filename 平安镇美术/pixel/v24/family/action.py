"""《娘，快看》30 fps。时间码取首格；脚在地上、手在接触面，袖口盖腕。"""
import csv
from hashlib import sha256
import os
import sys
from pathlib import Path
from PIL import Image
from actor import body,stand
from ink import ROOT,blank,Pen,INK
from hands import loose,sleeve,point,grip,midhand,small,wave,folded,return_fist

TEMP=Path(os.environ['TEMP'])/'pingan21'/'v24'


def path(f,*poses):
    for a,b in zip(poses,poses[1:]):
        if f<=a[0]:return a[1:]
        if f<b[0]:
            t=(f-a[0])/(b[0]-a[0]);return tuple(round(i+(j-i)*t) for i,j in zip(a[1:],b[1:]))
    return poses[-1][1:]


def hold(f,*keys):
    return next(s for t,s in reversed(keys) if t<=f)



# 从第一承重格到下一次换脚，另一只脚在第 3 格后才抬起。
M_STEPS=[(-17,95),(0,151),(18,203),(36,249),(54,282),(70,300),(88,344)]
G_STEPS=[(-13,261),(0,298),(13,339),(26,380),(39,422),(52,457),(65,467),(78,513)]


def stride(f,kid):
    seq=G_STEPS if kid else M_STEPS
    stop=seq[-1][0]
    def shoe(i,x,dy=0,state='flat'):return x,(463 if i else (458 if kid else 457))-dy,state
    if f>=stop:
        a,b=seq[-2][1],seq[-1][1]
        if kid:
            # 向左后撤，先松近脚跟，再把藏在后面的脚落到母亲身后
            def retreat(x,y,arcs):
                for start,end,tx,ty in arcs:
                    if f<=start: break
                    if f<end:
                        t=(f-start)/(end-start)
                        px=round(x+(tx-x)*t)
                        py=round(y+(ty-y)*t-4*t*(1-t)*(13 if tx<x else 10))
                        turn=min(f-start,end-f)
                        return px,py,'flat' if turn==1 else 'roll' if turn==2 or end-start<8 else 'toe'
                    x,y=tx,ty
                return x,y,'flat'
            return [retreat(a,458,[(184,189,439,456),(198,205,356,446),(234,245,382,458)]),
                    retreat(b,463,[(189,198,407,451),(205,210,390,451),(220,233,432,463)])]
        else:
            a,ha=path(f,(187,344,0),(190,352,9),(194,365,11),(197,370,0))
            b,hb=path(f,(198,300,0),(201,305,8),(205,325,10),(208,327,0))
            return [shoe(0,a,ha),shoe(1,b,hb)]

    for i in range(1,len(seq)-1):
        start,root=seq[i];end,x1=seq[i+1]
        if start<=f<end:break
    x0=seq[i-1][1];leg=i%2
    t=f-start; span=end-start; peak=15 if kid else 12
    if kid:
        dx=x1-x0
        x,h=path(t,(0,x0,0),(2,x0,0),(3,x0+round(dx*.06),4),(7,x0+round(dx*.54),peak),(10,x0+round(dx*.88),6),(12,x1-1,1),(13,x1,0))
    else:
        x,h=path(t,(0,x0,0),(2,x0,0),(4,x0+5,3),(span//2,round((x0+x1)/2)-5,peak),(span-3,x1-7,6),(span-1,x1-1,2),(span,x1,0))
    phase='flat' if t<2 else 'roll' if t in (2,span//2+1) else 'toe' if t<=span//2 else 'flat' if t<span-3 else 'heel'
    # 接地鞋跟和全掌共一锚
    feet=[None,None];feet[leg]=shoe(leg,root,0,'heel' if t<=1 else 'flat');feet[1-leg]=shoe(1-leg,x,h,phase)
    return feet


def blink(f,*starts):
    for t in starts:
        if 0<=f-t<5:return (1,2,2,1,0)[f-t]
    return 0


def walk(f,kid):
    seq=G_STEPS if kid else M_STEPS
    exposures=[(0,0,0,0)]
    for index,(start,_) in enumerate(seq[1:-1]):
        sign=(1,-1)[index%2];end=seq[index+2][0]
        exposures.extend([(start+2,3,sign*4,-sign*2),((start+end)//2,-3,-sign*2,sign*2),(end-2,0,-sign*5,sign*3)])
    exposures.append((seq[-1][0],0,0,0))
    return path(f,*exposures)


def pose(f):
    mf,gf=stride(f,False),stride(f,True)
    m,=path(f,(0,126),(36,230),(54,282),(60,300),(66,307),(72,315),(80,324),(86,321),(90,319),(186,319),(190,323),
        (197,339),(203,352),(207,355),(211,351),(218,350))
    g,=path(f,(0,278),(26,360),(52,440),(60,466),(66,478),(73,485),(78,489),(82,491),(87,484),(91,486),(184,486),
        (187,479),(191,468),(194,441),(197,416),(201,395),(209,375),(212,372),(218,375),(226,387),(233,399),(239,409),
        (245,411),(250,408))
    mb,sw,pend=walk(f,False);gb,tw,braid=walk(f,True)
    my=464+mb+path(f,(88,0),(90,2),(94,0),(121,0),(127,2),(135,1),(144,0),(170,0),(175,2),(186,1),(190,4),(194,0),(198,4),
        (203,0),(209,3),(213,0),(228,2),(244,0),(286,0),(297,2),(306,0))[0]
    gy=464+gb+path(f,(62,0),(65,-2),(70,0),(78,3),(81,6),(86,1),(94,0),(121,0),(135,1),(146,0),(153,2),(158,0),(179,0),
        (185,-2),(189,3),(193,-2),(196,4),(199,0),(203,5),(206,3),(210,9),(216,7),(223,6),(230,3),(234,5),(239,1),(246,2),
        (253,-1),(257,1),(261,0),(266,1),(271,2),(285,2),(291,0),(295,-3),(301,2),(307,0))[0]
    ml,gl=path(f,(0,3,4),(52,4,4),(64,4,6),(71,3,10),(77,3,8),(82,3,1),(87,4,-4),(95,2,-2),(98,2,-2),(102,5,1),(106,7,4),
        (111,5,6),(114,4,5),(120,4,5),(127,9,6),(133,8,7),(143,4,8),(153,4,6),(159,4,6),(170,8,9),(174,10,9),(182,7,8),
        (187,6,0),(195,1,7),(205,-4,-2),(211,-6,-3),(218,-5,-1),(229,-4,4),(239,0,10),(249,1,7),(262,2,8),(278,3,5),
        (291,5,6),(298,9,8),(306,5,7))
    mx,md,mp,ms=path(f,(0,3,0,0,0),(68,4,0,0,0),(78,3,0,0,0),(84,3,2,1,1),(94,3,1,0,0),(100,4,1,0,-2),(105,6,2,1,-3),
        (109,5,2,1,1),(114,4,0,1,0),(119,4,0,1,0),(125,8,7,5,-2),(129,9,8,6,1),(135,8,6,4,2),(141,7,1,2,0),
        (144,8,-1,0,-2),(150,7,0,1,1),(159,6,1,1,0),(166,5,3,2,2),(174,7,8,5,-2),(182,6,6,3,1),(192,2,4,3,3),
        (200,1,5,5,-3),(210,4,7,5,2),(224,4,6,4,-1),(239,6,3,3,1),(246,6,1,1,0),(270,4,2,1,0),(285,5,4,4,-1),
        (293,6,4,2,1),(299,7,7,5,-1),(306,6,3,2,0))
    gx,gd,gp,gs=path(f,(0,3,0,0,0),(59,4,0,0,0),(64,5,-1,-1,-2),(69,8,-3,-3,-1),(76,7,-2,-2,0),(82,9,1,0,3),
        (89,-2,-3,-4,-2),(94,-4,-4,-5,3),(98,-1,-2,-3,1),(103,5,0,-1,-2),(108,5,-1,-1,-1),(111,6,-1,-1,1),(114,6,0,-1,0),
        (120,6,0,-1,0),(132,8,1,0,0),(147,9,-2,-1,2),(156,7,0,0,0),(161,8,-1,0,1),(169,10,1,0,2),(174,11,2,1,1),
        (180,10,1,0,0),(183,9,1,0,0),(187,2,-1,-1,-2),(190,-2,1,0,-3),(193,-1,2,1,1),(197,5,0,0,3),(204,1,1,2,-3),
        (211,1,6,4,-1),(220,2,4,2,0),(232,8,1,0,2),(239,12,-3,-2,-2),(246,8,-1,0,1),(254,9,-2,-1,0),(265,9,0,-1,0),
        (280,5,1,0,0),(290,6,0,-1,0),(295,8,-2,-2,0),(300,7,1,0,2),(308,7,0,-1,0))
    ma=hold(f,(0,2),(137,3),(142,4),(164,3),(168,2),(201,1),(237,2),(245,3),(279,2))
    ga=hold(f,(0,2),(67,3),(84,2),(86,1),(88,0),(90,-1),(92,-2),(97,-1),(98,0),(100,1),(102,2),(138,3),(186,2),(188,1),(190,0),(192,-1),(194,0),(196,1),
        (199,2),(205,1),(229,2),(242,3),(272,2))
    me=hold(f,(0,'rest'),(120,'watch'),(128,'warm'),(139,'ask'),(150,'smile'),(171,'warm'),(191,'smile'),(202,'warm'),
        (243,'smile'),(285,'warm'),(294,'happy'),(302,'warm'))
    ge=hold(f,(0,'rest'),(53,'smile'),(64,'ask'),(69,'wow'),(83,'ask'),(90,'call'),(98,'wow'),(101,'call'),(124,'smile'),
        (145,'wow'),(157,'ask'),(171,'smile'),(182,'wow'),(190,'shy'),(225,'ask'),(243,'smile'),(269,'shy'),(286,'smile'),
        (290,'happy'),(305,'smile'))
    myeye=hold(f,(0,0),(94,1),(120,2),(136,0),(161,1),(170,2),(239,0),(280,1))
    gye=hold(f,(0,1),(61,3),(83,0),(85,-3),(96,-1),(97,1),(99,2),(157,3),(184,0),(185,-3),(194,0),(196,2),(203,2),(225,3))
    mface=(mx,md,ma,me,2,myeye,blink(f,30,133,193,259),mp,ms+pend)
    gface=(gx,gd,ga,ge,gye,-2 if 85<=f<=96 else -1 if 187<=f<=194 else 0,blink(f,17,80,151,203,247,281),gp,gs+braid)
    trail,skirt=path(f,(0,0,0),(66,-2,-2),(75,-4,0),(82,5,-1),(87,1,0),(96,1,1),(101,-2,-2),(109,-1,-2),(114,0,0),
        (158,-1,0),(169,3,-1),(181,1,0),(192,4,-5),(200,8,-4),(206,5,2),(212,-4,4),(216,1,0),(224,-4,0),(235,-2,0),
        (240,2,0),(249,0,0),(255,-2,0),(263,2,0),(271,0,0),(292,2,-1),(299,-2,1),(305,0,0))
    trail+=tw;skirt+=sw
    # 牵手上提先于晚娘肘与肩；袖先吃掉再让出掌根
    if f<90:
        hx=(m+g)//2+5;hy=361+round((mb+gb)/2)+sw
        ex=m+8+sw;ey=my-135-sw;ax=g-31;ay=gy-86+tw
        if f>=72:
            hx,hy=path(f,(72,407,358),(78,414,355),(83,412,363),(90,404,361))
            ex,ey=path(f,(72,319,329),(80,333,332),(86,324,335),(90,320,334))
            ax,ay=path(f,(72,454,376),(80,462,379),(90,455,377))
    else:
        hx,hy=path(f,(90,404,361),(94,405,356),(96,410,349),(99,419,341),(101,421,340),(105,419,344),(108,416,348),
            (114,412,351),(119,412,351),(126,414,355),(146,414,357),(158,411,357),(173,405,363),(185,406,367),
            (192,395,376),(198,379,382),(210,367,388),(224,367,387),(240,382,383),(261,384,382),(285,382,383),
            (298,385,381),(305,383,383))
        ex,ey=path(f,(94,320,334),(96,321,334),(98,323,329),(101,332,316),(104,336,309),(107,332,312),(112,327,318),
            (114,326,319),(119,326,319),(127,330,323),(145,327,326),(160,325,326),(174,323,334),(188,322,333),
            (197,312,333),(206,314,331),(217,315,332),(238,319,329),(262,320,328),(291,320,330),(298,322,331),(305,321,330))
        ax,ay=path(f,(93,455,377),(96,455,370),(99,457,364),(102,462,361),(106,465,366),(114,465,371),(119,465,371),
            (132,464,377),(150,464,378),(174,456,380),(186,460,383),(193,443,391),(198,427,395),(205,420,395),
            (210,416,396),(224,418,396),(235,431,394),(240,436,391))
    tight=hold(f,(0,0),(79,1),(93,2),(108,1),(186,2),(211,1))
    farx,fary=path(f,(88,364,365),(94,365,365),(102,368,365),(109,370,369),(114,369,368),(180,369,368),(191,362,367),
        (197,342,366),(205,335,369),(235,344,369),(278,341,365))
    farx+=m-319-3*sw;fary+=my-464
    if f<94:
        farx=m+path(f,(0,19),(78,19),(86,25),(90,36),(94,46))[0]
    # 阿禾：垂腕 → 扣拳 → 露拇 → 食指开两节 → 定
    ox,oy,wx,wy=path(f,(0,29,39,25,64),(60,31,38,33,63),(72,30,36,32,61),(79,31,35,37,60),(86,28,38,23,62),
        (94,28,37,23,62),(96,30,37,25,62),(99,37,35,34,61),(101,43,32,49,56),(103,49,27,64,48),(105,53,22,76,35),
        (107,56,16,82,20),(109,58,11,86,6),(112,59,5,89,-5),(114,59,4,89,-8),(117,59,4,89,-8),(120,58,5,89,-7),
        (130,58,7,88,-4),(145,58,8,88,-3),(151,57,9,87,-2),(163,55,13,86,1),(174,54,16,85,4),(182,54,18,84,6),
        (186,52,22,79,13),(187,51,24,77,17),(188,50,27,76,22),(189,49,30,74,24),(190,48,32,71,22),(191,47,36,65,20),
        (192,48,38,62,18),(193,48,40,55,12),(195,46,42,40,13),(197,43,42,27,15),(202,34,41,10,21),(209,32,41,7,21),
        (223,35,40,10,21),(236,39,39,19,22),(244,45,38,39,10),(249,51,31,56,5),(253,54,26,69,0),(257,52,23,56,-6),
        (262,55,24,70,-4),(267,53,25,57,-4),(271,52,27,62,0),(276,46,34,47,9),(282,40,39,25,19),(291,38,38,15,21),
        (300,38,38,18,19),(308,37,39,16,20))
    if f<77:ox+=tw;wx+=tw*3
    h=hold(f,(0,'rest'),(98,'fist'),(101,'turn'),(104,'curl'),(106,'tip'),(108,'half'),(110,'point'),(185,'half'),
        (187,'tip'),(189,'turn'),(190,'slant'),(192,'high'),(193,'tuck'),(245,'wave0'),(249,'wave1'),(252,'wave2'),
        (254,'wave3'),(257,'wave4'),(261,'wave3'),(266,'wave4'),(270,'wave2'),(273,'wave1'),(276,'wave0'),(279,'tuck'))
    return dict(frame=f,m=m,g=g,my=my,gy=gy,ml=ml,gl=gl,mf=mf,gf=gf,mface=mface,gface=gface,trail=trail,skirt=skirt,hx=hx,hy=hy,tight=tight,ex=ex,ey=ey,ax=ax,ay=ay,farx=farx,fary=fary,ox=g+gl+ox,oy=gy-127+oy,wx=g+gl+wx,wy=gy-127+wy,h=h)
def action_hand(b,h):
    if h in ('rest','fist'):loose(b,True,h=='fist')
    elif h=='turn':midhand(b)
    elif h in ('slant','high'):return_fist(b,h=='high')
    elif h=='tuck':folded(b)
    elif h.startswith('wave'):wave(b,int(h[-1]))
    else:
        step=['curl','tip','half','point'].index(h)
        if b.sx<1:small(b,step)
        else:point(b,step)


def paint(width,*,frame,m,g,my,gy,ml,gl,mf,gf,mface,gface,trail,skirt,hx,hy,tight,ex,ey,ax,ay,farx,fary,ox,oy,wx,wy,h):
    im=blank(width);z=width/960;b=Pen(im,0,-.25 if width==480 else 0,z,z)
    loose(b.at(farx,fary),False);sleeve(b,False,(m+ml+24,my-214),(m+44,my-162),(farx,fary),'B')
    def mother():body(b,False,'B',m,my,ml,mf,mface,skirt)
    if frame<187:mother()
    body(b,True,'B',g,gy,gl,gf,gface,trail)
    if frame>=187:mother()
    grip(b.at(hx,hy),tight)
    sleeve(b,False,(m+ml-29,my-206),(ex,ey),(hx-24,hy-1),'B')
    root=g+gl-16 if frame<187 else path(frame,(187,g+gl-16),(194,425),(201,406),(211,395),(225,401),(239,409))[0]
    sleeve(b,True,(root,gy-116),(ax,ay),(hx+22,hy+2),'B')
    action_hand(b.at(wx,wy),h)
    sleeve(b,True,(g+gl+28,gy-114),(ox,oy),(wx,wy),'B')
    return im


def record(data,cel):
    row={'frame':data['frame'],'cel':cel}
    for actor in 'mg':
        for fn,(x,y,step) in zip(('Far','Near'),data[actor+'f']):
            row.update({actor+fn+'X':x,actor+fn+'Y':y,actor+fn:step})
        for name,value in zip(['HeadX','HeadY','Yaw','Expr','LookX','LookY','Blink','Pitch','Swing'],data[actor+'face']):
            row[actor+name]=value
    row.update({k:v for k,v in data.items() if not isinstance(v,(tuple,list))})
    return row


def exposure(rows):
    with (ROOT/'exposure.csv').open('w',newline='',encoding='utf8') as fp:
        sheet=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator='\n');sheet.writeheader();sheet.writerows(rows)


def check_steps(before,now):
    for k in ('mf','gf'):
        delta=[(a[0]-b[0],a[1]-b[1]) for a,b in zip(before[k],now[k])]
        assert (0,0) in delta,(now['frame'],k,delta)
        assert all(abs(dx)<=12 and dx*dx+dy*dy<=225 for dx,dy in delta),(now['frame'],k,delta)
    if 209<=now['frame']<=220:
        assert max(y for _,y,_ in now['gf'])<now['mf'][0][1]
    if 168<=now['frame']<=183:
        assert now['gface'][2]==3 and now['gface'][4]>0


def export(comp):
    for width in (960,720,480):
        folder=TEMP/('family' if width==960 else 'family'+str(width));folder.mkdir(exist_ok=True,parents=True)
        unique={}; rows=[];previous=None
        for f in range(96,120) if comp or width!=960 else range(312):
            data=pose(f);a=paint(width,**data)
            if previous:check_steps(previous,data)
            previous=data
            if f==114:
                assert a.getpixel((round(612*width/960),round(320*width/960)))[3]
                if width==960:assert a.tobytes()==stand().tobytes()
            out=folder/f'{f:03}.png';a.save(out)
            with Image.open(out) as read:assert read.tobytes()==a.tobytes()
            x,y,r,t=a.getbbox();assert x>=0 and y>0 and r-1<=624*width/960 and t<=round(464*width/960),(f,x,y,r,t)
            assert all(c in INK.values() or c==(0,0,0,0) for _,c in a.getcolors())
            if f==114:print(width,'F114',a.getbbox())
            rows.append(record(data,unique.setdefault(sha256(a.tobytes()).digest(),f)))
        if width==960 and not comp:exposure(rows)
        print(folder,len(rows),len(unique))


if __name__=='__main__':export('--compare' in sys.argv)
