from pixels import face, Pen, page
from coat import leg, skirt, jacket, collar, rest_arm
from gesture import mum_arm, girl_arm, grip, point


def person(root,kid,x,style='B',view='turn',mood='soft',hold=None,arm=(13,1,31,-8,'set'),
           bob=0,lean=0,nod=0,steps=None,sway=0,retreat=0,lag=0,drop=0,raised=False):
    delta=({'A':3,'B':0,'C':-2} if kid else {'A':4,'B':0,'C':-3})[style]
    waist=(197 if kid else 168)+bob
    p=root.at(x,waist)
    study=not hold
    mid=view in ('front','back') and study
    if steps is None:
        length=(8 if kid else 10) if mid else (10 if kid else 12)
        shoe=view if mid else 'flat'
        steps=((x-length,231,shoe),(x+length,231,shoe))
    for n in (1,0):
        fx,fy,stance=steps[n]
        leg(p,kid,(fx-x,fy-waist,stance),2*n-1,n==1)
    if not kid: skirt(p,sway)
    y=(-21 if kid else -37)+delta*2
    cx=lean+(0 if mid else 1)
    if study:
        if mid: rest_arm(p.at(cx+(17 if kid else 21),y),kid)
    elif kid:
        point(p.at(cx+10+retreat,y),*arm)
    else:
        a=p.at(cx+16,y)
        a.fill('Bnej',(-4,-5,0,2,3,5),(6,-8,0,4,7,10),(16,-5,1,6,9,11),(22,-6,-2,3,6,8),edge='#')

    seam=None if view=='back' else 0 if mid else (13 if kid else 16) if view=='side' and study else (6 if kid else 9)
    if retreat: seam-=1
    jacket(p,kid,seam,lean+retreat)
    if not study and not kid:
        hand=p.at(cx+12,y)
        hand.stamp(-1,-9,'...##','..#po##','.#pbppo#','#spsbpso#','#bpsaspop#','#ssbsaspb#',
            '.#aspbsba#','..#bsbsas#','..#asbpbs#','..#Qasbba#','..#NQassQ#','..#ooNQQNo#','..#jFowwooy#',
            '..#kejggggg#','..#Bjjeeejk#','..#nnjkkkj#','...#Bnnjjk#','....#Beej#','.....#BBn#')
    if study:
        rest_arm(p.at(cx-((17 if kid else 21) if mid else 3),y,-1 if mid else 1),kid)
    elif kid:
        ux,uy=hold
        girl_arm(root.at(ux,waist+y),x+cx-9+retreat-ux,uy-waist-y,drop,raised)
    else:
        ux,uy=hold
        mx,my=x+cx-10,waist+y
        mum_arm(root.at(mx,my),ux-mx,uy-my,lag)
    eye_y=(158 if kid else 107)+delta+bob+nod
    collar(root.at(x+cx+retreat//2,eye_y+(12 if kid else 17)+delta-nod//2),kid,view=='back')
    head_x=0 if mid or view=='front' else -2 if view=='left' else -1 if view=='halfL' else 1 if view=='half' else 2
    face(root.at(x+cx+head_x+max(nod,0)//2,eye_y),kid,style,view,mood)


def pair(style='B'):
    im=page(); p=Pen(im,0,0)
    hold=(203,184)
    person(p,False,164,style,hold=hold,steps=((151,231,"flat"),(179,231,"flat")))
    person(p,True,246,style,hold=hold,mood="call",lean=1,steps=((235,231,"toe"),(255,231,"flat")))
    grip(p.at(*hold))
    return im
