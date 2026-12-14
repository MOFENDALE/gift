"""3.2 s / 30 fps. 时间为首格零起，足谱始终按狮子自身左右标记。"""
from pathlib import Path
from math import sin, pi
import sys

from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paint import face, front, coat, head, heads, inks, NEAR, knot, leg, put, tail

# 首掌印，随后每拍：起、落、新掌印 x/y、提起高度。掌印不随肩/胯插值。
tracks = {
    'LF': [(59,237), (24,33,94,208,18), (43,52,144,202,12), (61,70,167,220,14)],
    'RF': [(88,225), (6,17,127,204,17), (33,43,168,221,16),
           (52,61,175,237,11), (70,82,137,237,22)],
    'LH': [(183,237), (11,23,94,237,16), (35,42,82,237,13), (56,66,93,225,10), (72,80,114,216,8)],
    'RH': [(147,225), (23,31,154,237,16), (43,55,57,237,18), (82,89,62,233,8)],
}


def ease(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)


def foot(label,f):
    (x,y),*steps=tracks[label]
    for a,b,u,v,h in steps:
        if f<=a:
            break
        if f<b:
            t=(f-a)/(b-a)
            k=ease((t-.08)/.84)
            return round(x+(u-x)*k),round(y+(v-y)*k-h*sin(pi*t)),sin(pi*t)
        x,y=u,v
    return x,y,0


def keys(f, rows):
    for (a,*p),(b,*q) in zip(rows,rows[1:]):
        if f<=b:
            t=ease((f-a)/(b-a))
            return [round(x+(y-x)*t) for x,y in zip(p,q)]
    return rows[-1][1:]


# 头先觅向，肩胛压进落脚侧。第 35 格静一下，尾端追回。
# 格、头心、头倾、肩、腰、臀、重心下坠。
spine = [
 (0,79,96,0,89,134,172,0), (5,75,101,-4,86,133,173,4),
 (10,80,92,4,91,133,170,-2), (15,85,93,5,94,132,165,1),
 (19,92,103,-3,100,131,157,6), (23,100,97,-6,105,128,144,2),
 (27,110,88,-2,110,124,131,-3), (32,119,97,1,118,121,121,5),
 (36,122,93,2,120,120,120,1), (42,131,89,-4,130,119,111,-3),
 (46,142,96,-6,139,114,103,3), (50,149,100,1,146,109,85,6),
 (55,157,91,6,151,106,72,-2), (58,162,94,4,156,106,68,2),
 (63,165,102,1,155,105,65,5), (67,163,94,-3,153,104,68,0),
 (72,157,100,-4,145,101,69,4), (77,150,98,1,137,98,71,0),
 (82,148,109,5,133,97,73,6), (88,154,102,-3,134,97,75,-1), (95,151,106,0,129,97,74,0)]
# 逐格记录换头，不将平面背图横向拉伸。
expose = [(0,9),(9,13),(14,12),(20,21),(24,22),(29,0),(38,22),(42,21),(46,12),(53,13),(59,9),(67,2),(70,19),(74,10)]


# 过后脑：面鼓、绒带与背镜错开，耳尖在披毛之后先露头；远侧牙弓不再露出。
heads[21] = Image.new('RGBA',(141,121))
heads[21].paste(head[1].crop((109,0,143,70)),(107,0))
for x1,x2,u,v in [(0,44,0,29),(44,80,29,71),(80,136,71,141)]:
    strip=heads[12].crop((x1,0,x2,117)).resize((v-u,117),NEAR)
    heads[21].paste(strip,(u,0),strip)
heads[22]=head[1].copy()
heads[22].paste(0,(0,68,22,116))
cheek=heads[12].crop((1,51,61,117)).resize((24,56),NEAR)
heads[22].paste(cheek,(0,54),cheek)
ImageDraw.Draw(heads[22]).polygon([(22,92),(28,102),(28,112),(21,112)],0)


def frame(f):
    im=Image.new('RGBA',(240,240))
    hx,hy,tilt,sx,cx,rx,dy=keys(f,spine)
    idx=next(i for a,i in reversed(expose) if a<=f)
    right=f>=38
    def draw_head():
        face(im,idx,hx,hy,tilt,right)
    def draw_leg(name):
        x,y,lift=foot(name,f)
        near = name[0]==('R' if f>=34 else 'L')
        fore = name[1]=='F'
        spread = max(0,1-abs(f-34)/19)
        root = sx if fore else rx
        shift = 10 if fore else 7
        spreadx = (1-spread)*shift*(-1 if f<34 else 1)+spread*(22 if fore else 30)
        root += round(spreadx if name[0]=='R' else -spreadx)
        bend = 7 if fore else -7
        bend *= 1 if f<34 else -1
        ex=round(.45*root+.55*x+bend*(1-spread))
        ey=round(.55*(y-13)+.45*(164+dy)-8*lift)
        flip=(f>=33) if fore else (f>=30)
        if fore:
            toe = (f<11 or 56<=f<75) if name=='RF' else f<29
            kind = 'toe' if toe else 'flat'
        else:
            heel = 16<=f<62 if name=='LH' else 27<=f<49
            kind = 'heel' if heel else 'rear'
        shadow=(.28 if not near else 0)*(1-spread)+(.32 if fore else .02)*spread
        if not fore and y==237:
            shadow=0
        leg(im,(root,164+dy),(ex,ey),(x,y),kind,shadow,flip,round((17 if flip else -17)*lift))
    # 近掌迈过衣摆时遮住远掌，转背后两后跟都在狮被之前落下。
    if f<34:
        far,near='R','L'
    else:
        far,near='L','R'
    draw_leg(far+'F')
    draw_leg(far+'H')
    if f>=14 and f<54:
        draw_leg(near+'F')
    draw_leg(near+'H')
    put(im,front[3],sx,153+dy,(78,73),shade=.16)
    if f>=71:
        put(im,front[3],140,183+dy,(76,59),6,flip=True)
    if 14<=f<54:
        draw_head()
    # 甩尾有独立轨迹，转到背面压在披毛上。
    tx,ty,angle=keys(f,[(0,210,142,2),(6,215,146,4),(12,204,128,1),(20,201,157,6),
       (25,183,142,5),(32,149,145,1),(37,132,136,-3),(44,74,144,-4),(49,42,158,-5),
       (57,28,127,-2),(64,40,147,3),(71,30,135,-1),(80,38,131,1),(85,28,145,-5),(95,33,140,-2)])
    def brush():
        x,y=rx,173+dy
        tail(im,[(x,y),(round(.62*x+.38*tx)+angle,round(.8*y+.2*ty)),
                 (round(.25*x+.75*tx)+angle,round(.5*y+.5*ty)),(tx,ty)])
    if f<14 or f>=54:
        brush()
    if 14<=f<54:
        if 26<=f<42:
            put(im,head[3],cx,164+dy,(114,82))
        else:
            w,h=keys(f,[(14,135,89),(21,131,91),(25,119,86),(42,118,84),(47,130,90),(53,135,84)])
            put(im,head[14],cx,162+dy,(w,h),flip=right)
        brush()
    else:
        cloth=coat[7] if f<14 else coat[3] if f<71 else coat[0]
        w,h=keys(f,[(64,139,83),(74,109,80)])
        put(im,cloth,cx,166+dy,(w,h),flip=right)
        draw_leg(near+'F')
    bx,by,swing=keys(f,[(0,172,179,7),(18,143,173,14),(27,96,170,-12),(35,75,179,-11),
       (44,63,180,-16),(53,66,175,9),(62,68,182,7),(75,72,177,-10),(83,75,185,4),(95,76,180,9)])
    put(im,knot,bx,by,(36 if 27<=f<42 else 42,49),swing)
    if f<14 or f>=54:
        draw_head()
    return inks(im)


if __name__=='__main__':
    folder=Path(sys.argv[1]); folder.mkdir(parents=True,exist_ok=True)
    for f in range(96):
        im=frame(f)
        x,y,r,b=im.getbbox()
        assert b==237 and x>0 and r<240, (f,im.getbbox())
        for pair in [('LF','RF'),('LH','RH')]:
            assert any(foot(k,f)[2]==0 for k in pair), (f,pair)
        for k in tracks:
            x,y,lift=foot(k,f)
            if not lift and y==237:
                assert im.getpixel((x,236))[3], (k,f,x)
        im.save(folder/f'{f:03}.png')
