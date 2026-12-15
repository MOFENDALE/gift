from ink import head,Pen,blank
from robe import skirt,legs,coat,collar
from hands import loose,sleeve,point,grip


def body(b,kid,style,x,y,lean,feet,face,trail=0,front=False):
    dx,dy,yaw,exp,look,down,blink,pitch,swing=face
    legs(b,kid,x,y,feet,front)
    if not kid:skirt(b.at(x,y-148),trail,style)
    back=yaw==5
    s=b.at(x+lean,y-(127 if kid else 220))
    drop=14 if style=='A' and not kid else 9 if style=='A' else -4 if style=='C' else 0
    s=s.at(0,drop)
    coat(s.at(0,0,1,1-drop/(84 if kid else 137)),kid,style,back,trail-lean*.65)
    s.p('s',-14,-28,16,-27,15,1,-16,0);s.p('v',0,-27,16,-25,14,0,3,-5)
    h=s.at(dx,dy-drop-(69 if kid else 96))
    collar(s,kid,back)
    head(h,kid,style,yaw,exp,look,down,blink,pitch,swing)



def stand(style='B',width=960):
    im=blank(width);b=Pen(im,0,0,width/960,width/960)
    # 同高提案，B 须逐粒等于 F114
    loose(b.at(369,368),False);sleeve(b,False,(347,250),(363,302),(369,368),style)
    body(b,False,style,319,464,4,[(344,457,'flat'),(300,463,'flat')],(4,0,2,'rest',2,1,0,1,0))
    body(b,True,style,486,464,5,[(467,458,'flat'),(513,463,'flat')],(6,0,2,'call',2,0,0,-1,0))
    dy=12 if style=='A' else 0
    grip(b.at(412,351),1)
    sleeve(b,False,(294,258+dy),(326,319),(388,350),style)
    sleeve(b,True,(475,348+dy),(465,371),(434,353),style)
    point(b.at(580,329),3);sleeve(b,True,(519,350+dy),(550,341+dy//2),(580,329),style)
    return im
