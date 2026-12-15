from math import sin, pi
from pathlib import Path
from PIL import Image
import csv
import sys
from body import body, HERE
from head import sat, along

# 首印之后，每次为起、落、掌心 x、掌底 y、提起量。先迈离镜的前脚，后脚跟入。
TRACKS={
'LF':[(168,476),(20,27,148,439,31),(36,45,253,443,24),(54,63,356,451,22),
      (76,84,351,458,22),(96,105,299,476,28),(113,120,245,476,21),(129,136,168,476,18)],
'RF':[(124,451),(5,16,225,438,30),(27,35,335,438,23),(45,54,327,476,32),
      (64,76,247,476,34),(87,96,214,476,26),(105,113,167,476,21),(120,129,124,451,29)],
'LH':[(367,476),(10,20,247,476,21),(29,37,158,476,21),(46,54,157,451,23),
      (64,72,203,422,24),(90,99,258,424,21),(107,114,333,448,17),(121,130,367,476,24)],
'RH':[(323,451),(20,29,315,476,27),(37,46,226,476,31),(54,63,113,476,20),
      (75,83,108,476,24),(99,107,181,432,26),(114,121,267,440,27),(130,138,323,451,22)]}

# 格、胯向、面向。听前方、让出后脑、右前稍停，正面笑过绕回左侧。
TURN=[(0,90,90),(3,90,91),(6,92,98),(10,102,117),(14,119,135),
      (19,136,147),(23,149,162),(28,167,178),(30,175,180),(33,180,180),(36,183,182),
      (40,193,196),(45,211,220),(49,230,237),(54,249,256),(59,265,270),(62,270,273),
      (67,278,286),(70,289,300),(75,302,315),(79,312,321),(83,315,318),(89,315,315),
      (93,317,322),(98,327,338),(103,345,355),(106,356,360),(110,360,360),
      (113,362,364),(117,372,383),(122,394,407),(126,411,424),(132,434,447),
      (136,446,452),(140,450,450),(143,450,450)]
# 格、侧移、沉肩、头偏、头落、歪、俯仰、尾、带。回收末格向首格落。
POSE=[(0,0,0,0,0,0,0,0,0),(5,6,9,0,6,-3,6,6,-6),(11,2,-3,0,-5,4,-4,-7,3),
      (17,-5,6,6,7,1,3,8,-6),(21,-9,9,4,3,-4,5,16,-8),(26,0,-6,4,-4,-2,-2,19,-12),
      (31,6,5,1,3,2,3,11,-7),(35,0,8,0,4,1,4,2,5),(40,-6,-4,6,-4,-4,-6,9,-7),
      (46,5,6,5,3,-5,4,15,-11),(49,7,8,4,4,2,6,9,-6),(54,3,-5,0,-5,4,-5,3,4),
      (59,-4,0,0,0,0,0,-7,8),(63,-7,8,3,6,2,6,-6,2),(67,-1,-3,0,-3,-3,-4,4,-8),
      (72,6,-6,3,0,-4,-5,8,-11),(77,5,8,1,2,2,4,-1,-5),(82,1,10,0,6,5,8,-8,7),
      (88,-4,-2,1,-3,-3,-5,1,2),(93,3,4,0,2,1,4,7,-4),(99,7,-4,-4,-3,4,-3,-5,4),
      (106,-1,7,-1,5,0,7,-14,11),(110,-4,4,1,1,0,0,-17,7),(114,-2,-5,-3,-5,-4,-7,-14,9),
      (121,-6,8,-4,5,-5,5,-17,13),(126,0,-5,-3,-5,1,-4,-11,10),(131,6,5,0,1,2,3,-5,8),
      (136,4,7,0,5,1,6,2,-6),(140,0,-1,0,-2,-1,-1,4,-2),(143,0,0,0,0,0,0,0,0)]


def contact(label,f):
    (x,y),*steps=TRACKS[label]
    for a,c,u,v,height in steps:
        if f<=a:break
        if f<c:
            t=(f-a)/(c-a)
            k=sat((t-.07)/.86)
            k=k*k*(3-2*k)
            h=round(height*sin(t*pi))
            return round(x+(u-x)*k),round(y+(v-y)*k)-h,h
        x,y=u,v
    return x,y,0


def acting(f):
    lid=lash=smile=0
    for first in (2,78,103):
        i=f-first
        if 0<=i<=8:
            lid=[.22,.52,.84,1,1,.84,.55,.27,0][i]
            lash=[.1,.42,.7,.96,1,.93,.71,.42,.1][i]
            if first==103:smile=[0,0,.35,.92,1,.83,.47,.19,0][i]
    gap,rise,look=along(f,[(0,.38,0,0),(4,.15,4,-1),(11,.3,6,0),(22,.12,-4,0),
      (31,.23,2,0),(37,.32,7,1),(52,.29,-4,3),(61,.46,5,1),(75,.61,2,-4),
      (82,.2,-6,-4),(89,.39,3,-5),(99,.3,3,-4),(107,.73,-3,0),(112,.57,5,-4),
      (122,.17,1,-2),(132,.24,-3,0),(143,.38,0,0)])
    return dict(lid=lid,lash=lash,smile=smile,gap=gap,rise=rise,look=look)


def bake(out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[]
    first=None
    for f in range(144):
        a,yaw=along(f,TURN)
        dx,drop,hx,hy,t,pitch,swish,drag=along(f,POSE)
        feet={k:contact(k,f) for k in TRACKS}
        # 在两掌同深落地处留出金趾间的负形，不能靠覆绘换前后。
        for left,right,width in [('LF','RF',74),('LH','RH',66)]:
            x,y,h=feet[left]; u,v,j=feet[right]
            if h==j==0 and abs(y-v)<5:assert abs(x-u)>=width,(f,left,right)
        act=acting(f)
        im=body(a,feet,dx,drop,drag,swish,hx,hy,yaw,tilt=t,pitch=pitch,**act)
        if f==0:first=im.tobytes()
        if f==143:assert first==im.tobytes(), '首尾对位'
        for pair in [('LF','RF'),('LH','RH')]:
            assert any(feet[name][2]==0 for name in pair),(pair,f)
        for u,v,h in feet.values():
            if v==476:
                assert h==0 and im.getpixel((u,475))[3]==255,(f,u)
        path=out/f'{f:03}.png'
        im.save(path)
        with Image.open(path) as check:assert check.tobytes()==im.tobytes()
        rows.append([f,round(a,2),round(yaw,2),round(drop,1),round(t,1),round(pitch,1),round(swish,1),round(drag,1),
                     *[round(v,2) for v in act.values()],*[x for foot in feet.values() for x in foot]])
    with (HERE/'exposure.csv').open('w',newline='') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow(['frame','body','head','sink','roll','pitch_px','tail','silk',*act,*[k+'_'+i for k in TRACKS for i in ('x','y','lift')]])
        w.writerows(rows)

if __name__=='__main__':bake(Path(sys.argv[1]))
