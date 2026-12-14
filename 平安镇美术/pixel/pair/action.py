"""娘，快看 — 30 fps. Numeric marks: frame, then whole pixel coordinates.
A heel or toe held at y=231 never advances while bearing weight.
"""
import csv
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw
from pixels import rows, Pen, page, SWATCH
from pair import person,grip
from board import HERE, panel, label, show, GOLD, SLATE

OUT=Path(tempfile.gettempdir())/'pingan21/v231/pair'

# (frame, hip X, rise on Y, shoulder shift, head drop, [skirt drag])
MOTHER=[(0,88,0,2,0,-3),(3,94,1,2,0,-4),(9,106,-2,1,0,-1),
        (17,122,0,1,0,-3),(20,128,1,2,0,-4),(26,140,-2,2,0,0),
        (34,156,0,2,0,-3),(37,161,1,4,0,-4),(41,165,0,4,0,1),
        (45,166,-1,2,0,2),(50,164,0,0,0,0),(56,164,0,0,0,0),
        (61,165,0,2,0,0),(64,166,0,3,1,-1),(70,167,1,6,4,-1),
        (73,167,1,7,5,0),(78,167,1,6,4,1),(85,166,0,5,3,0),
        (98,166,0,4,3,0),(105,167,0,5,3,0),(110,167,0,5,1,0),
        (115,166,-1,3,-1,0),(121,165,0,2,0,0),(130,165,0,2,0,0)]
GIRL=[(0,171,0,2,0),(2,175,1,2,0),(6,184,-2,1,0),(12,196,0,2,0),
      (14,200,1,2,0),(18,209,-2,1,0),(24,221,0,2,0),(26,225,1,3,-1),
      (30,234,-2,3,-1),(35,245,0,3,-1),(38,248,2,3,0),(42,246,0,0,0),
      (46,245,0,-1,0),(52,244,-1,-3,-1),(58,243,-1,-4,-2),(64,244,0,-3,-1),
      (70,245,0,-2,0),(76,245,0,-2,-1),(82,245,1,-1,0),(89,246,0,1,-1),
      (95,247,1,2,0),(100,248,0,4,-1),(105,249,-1,5,-2),(111,248,0,4,-1),
      (117,248,0,2,-1),(123,247,1,2,0),(132,247,0,1,0)]
# Shared clasp, independent of either sleeve.
CLASP=[(0,128,181),(6,140,179),(13,156,183),(18,165,180),(24,177,182),
       (30,191,178),(35,201,179),(38,205,181),(43,204,184),(48,203,184),
       (52,202,183),(55,204,180),(59,208,173),(61,209,171),(64,208,172),
       (69,205,176),(74,204,177),(81,205,178),(88,206,181),(94,205,182),
       (100,207,180),(105,209,179),(112,208,182),(121,206,184),(130,205,184)]
# The cuff starts the pull. The elbow trails the wrist, catches up, then settles.
CLENCH={0:'rest',34:'curl',37:'pull',41:'yield',45:'rest',53:'curl',58:'pull',
        66:'curl',69:'yield',77:'settle',89:'rest',98:'curl',111:'yield',120:'rest'}
DROP=[(0,0),(54,0),(58,3),(61,6),(63,6),(67,3),(73,0)]
LAG=[(0,0),(52,0),(55,2),(59,4),(62,2),(65,-1),(69,-2),(73,1),(76,0)]
# Actual contacts plus in-flight drawings. Tracks stay constant between marked steps.
M_NEAR=[(0,71,231),(2,71,231),(5,80,227),(9,102,223),(13,128,226),
        (16,138,230),(17,139,231),(36,139,231),(39,141,229),(42,146,227),
        (45,151,230),(46,151,231)]
M_FAR=[(0,105,231),(19,105,231),(22,114,227),(26,136,223),(30,162,226),
       (33,174,230),(34,175,231)]
G_NEAR=[(0,159,231),(1,159,231),(4,171,227),(6,181,224),(9,201,226),
        (11,208,229),(12,209,231),(25,209,231),(28,221,227),(30,231,224),
        (33,251,226),(35,256,229),(36,257,231)]
G_FAR=[(0,184,231),(13,184,231),(16,196,227),(18,206,224),(21,226,226),
       (23,233,229),(24,234,231)]
# Frame, elbow x/y, wrist x/y relative to the shoulder. Lead with the elbow.
SLEEVE=[(0,3,10,8,21),(6,1,11,3,22),(12,-2,10,-4,21),(18,0,11,3,22),
        (24,4,10,9,21),(30,1,10,4,22),(36,-1,11,0,22),(40,2,10,7,20),
        (45,1,11,5,22),(51,0,11,4,22),(59,2,10,7,20),(66,1,11,5,22),
        (76,1,11,4,22),(85,1,11,4,22),(90,3,10,5,22),(93,7,9,8,21),
        (95,10,9,12,19),(97,12,9,17,16),(99,13,8,22,11),(101,14,6,26,5),
        (103,15,3,29,-2),(106,15,0,31,-10),(108,14,1,31,-9),
        (113,13,2,30,-7),(119,13,2,30,-7),(124,13,4,27,-1),
        (127,13,6,25,6),(130,11,8,20,13),(134,8,10,12,19)]
CUFF={0:'bend',94:'slant',96:'roll',98:'tip',99:'side',102:'point',126:'side',130:'tip',131:'roll',133:'slant',134:'bend'}
HAND={0:'bend',94:'knuckle',96:'thumb',98:'pad',100:'half',102:'reach',106:'set',114:'ease',125:'reach',127:'half',129:'pad',131:'thumb',133:'knuckle',134:'bend'}
M_FACE={0:'soft',15:'blink',18:'soft',40:'oh',45:'soft',59:'down',65:'blink',67:'down',
        72:'answer',78:'down',102:'follow',108:'soft',114:'oh',120:'soft',128:'laugh',132:'soft'}
G_FACE={0:'soft',21:'blink',23:'oh',39:'soft',45:'blink',47:'soft',50:'oh',53:'up',
        61:'wait',66:'up',69:'wait',76:'laugh',81:'blink',83:'glance',85:'soft',89:'oh',96:'call',
        106:'soft',110:'call',117:'soft',120:'blink',122:'soft',130:'laugh'}
SHOULDER=[(0,0),(41,0),(44,-1),(47,-2),(51,-3),(80,-3),(84,-2),(87,-1),(89,0)]
G_TURN={0:'turn',43:'half',45:'front',48:'halfL',50:'left',81:'halfL',83:'front',85:'half',87:'turn'}
M_TURN={0:'turn',67:'incline',110:'narrow',112:'nose',113:'side'}


def at(track,f):
    if f>=track[-1][0]: return track[-1][1:]
    for a,b in zip(track,track[1:]):
        if a[0]<=f<b[0]:
            return tuple(next(x for i,x in rows((a,b)) if i==f))


def cel(track,f):
    return next(v for i,v in reversed(track.items()) if i<=f)


def frame(f):
    im=page(); p=Pen(im,0,0)
    mx,my,ml,mn,sway=at(MOTHER,f)
    gx,gy,gl,gn=at(GIRL,f)
    retreat,=at(SHOULDER,f)
    hold=at(CLASP,f)
    phase=cel(CLENCH,f)
    lag,=at(LAG,f)
    drop,=at(DROP,f)
    raised=59<=f<=65
    tight=phase in ('curl','pull')
    ms=((*at(M_NEAR,f),'toe' if 0<=f<9 or 35<=f<41 else 'heel' if 13<=f<17 else 'flat'),
        (*at(M_FAR,f),'toe' if 18<=f<26 else 'heel' if 30<=f<34 else 'flat'))
    gs=((*at(G_NEAR,f),'toe' if 0<=f<6 or 25<=f<30 else 'heel' if 9<=f<12 or 33<=f<36 else 'flat'),
        (*at(G_FAR,f),'toe' if 13<=f<18 else 'heel' if 21<=f<24 else 'flat'))
    hand=cel(HAND,f)
    arm=(*at(SLEEVE,f),hand,cel(CUFF,f))
    person(p,False,mx,hold=hold,view=cel(M_TURN,f),mood=cel(M_FACE,f),
        bob=my,lean=ml,nod=mn,steps=ms,sway=sway,lag=lag)
    person(p,True,gx,hold=hold,view=cel(G_TURN,f),mood=cel(G_FACE,f),
        bob=gy,lean=gl,nod=gn,steps=gs,arm=arm,retreat=retreat,drop=drop,raised=raised)
    grip(p.at(*hold),phase,drop,raised=raised)
    return im, (mx,my,ml,mn,sway,cel(M_TURN,f),cel(M_FACE,f),*ms[0],*ms[1],
        gx,gy,gl,gn,cel(G_TURN,f),cel(G_FACE,f),*gs[0],*gs[1],*hold,int(tight),*arm,retreat,phase,lag,drop)


FIELDS=('frame cel mHip mBob mLean mNod skirt mView mMood mNearX mNearY mNearShoe mFarX mFarY mFarShoe '
        'gHip gBob gLean gNod gView gMood gNearX gNearY gNearShoe gFarX gFarY gFarShoe '
        'holdX holdY tight elbowX elbowY wristX wristY hand cuff gShoulder grip elbowLag cuffDrop').split()


def verify(pic,f):
    assert pic.mode=='RGBA' and pic.size==(480,270)
    x,y,r,b=pic.getbbox()
    assert x>0 and y>0 and r<=335 and b==232, (f,x,y,r,b)
    mask=pic.getchannel('A')
    if f==61:
        # Leave air under the chin, above the child's raised sleeve.
        assert not mask.crop((223,167,225,171)).getbbox()
    if 98<=f<=102:
        # Exposed wrist between the dark cuff lining and the unfolding palm.
        gx,gy,gl,_=at(GIRL,f)
        _,_,dx,dy=at(SLEEVE,f)
        wx,wy=gx+gl+11+dx,176+gy+dy
        skin={(*bytes.fromhex(SWATCH[k]),255) for k in 'Dasbpo'}
        assert all(c in skin for _,c in pic.crop((wx-1,wy-2,wx+3,wy+3)).getcolors()), f
    if 109<=f<=113:
        # Read the turquoise earring, not the interpolated head position.
        bx=(160,164,164,167,171)[f-109]
        by=(117,117,117,116,115)[f-109]
        assert pic.getpixel((bx,by))==(*bytes.fromhex(SWATCH['c']),255), f
    # Loaded foot centres must still show opaque soles in the exported image.
    for sx in ((105 if f<17 else 139 if f<34 else 175),
               (184 if f<12 else 209 if f<24 else 234)):
        assert all(mask.getpixel((sx+i,231))==255 for i in range(-3,4)), (f,sx)
    if f>=36: assert mask.getpixel((257,231))==255
    if f>=46: assert mask.getpixel((151,231))==255
    # Neither the fingers nor a whole actor may detach from the clasp.
    ImageDraw.floodfill(mask,at(CLASP,f),0)
    assert not mask.getbbox(), (f,mask.getbbox())


def keys():
    im=panel(2290,'娘，快看   /   动作原寸取样','V2.3.1    ·    135 格    /    30 fps    /    4.5 秒')
    draw=ImageDraw.Draw(im)
    for i,(f,what) in enumerate([(0,'牵手走'),(12,'阿禾换脚'),(23,'看见了'),(36,'脚先停'),
        (46,'娘跟上'),(53,'仰脸喊娘'),(61,'轻拉'),(73,'娘低头应声'),
        (87,'转回去'),(95,'送肘'),(106,'指给娘看'),(115,'松指一起看')]):
        x,y=55+520*(i%4),175+410*(i//4)
        label(im,x,y,f'F{f:03}',29,GOLD)
        label(im,x+112,y,what,30)
        draw.line((x,y+380,x+470,y+380),'#596d80',2)
        with Image.open(OUT/f'{f:03}.png') as pic:
            show(im,pic.crop((45,62,280,232) if i<4 else (103,62,338,232)),x,y+40,2)
    draw.rectangle((0,1383,2160,2290),'#1c2b3d')
    label(im,64,1434,'一处落手  /  牵住、扣紧、回落',32,GOLD)
    label(im,2096,1434,'牵手与翻腕    ·    6 倍取样',27,SLATE,'rm')
    for i,f in enumerate((48,55,61,74,87)):
        x=64+414*i
        with Image.open(OUT/f'{f:03}.png') as pic:
            show(im,pic.crop((174,152,241,204)),x,1470,6)
        label(im,x+160,1801,f'F{f:03}',25,SLATE)
    label(im,64,1859,'肘先送出  /  拇指压根、转腕、展指',32,GOLD)
    for i,f in enumerate((93,94,96,98,100,102,106)):
        x=64+296*i
        with Image.open(OUT/f'{f:03}.png') as pic:
            left=253 if f<=96 else 257 if f==98 else 267
            show(im,pic.crop((left,153,left+46,207)),x,1895,6)
        label(im,x+140,2240,f'F{f:03}',25,SLATE,'mm')
    im.save(HERE/'keys.png')


def bake():
    OUT.mkdir(parents=True,exist_ok=True)
    drawing={}
    log=[]
    colors=set()
    for f in range(135):
        im,data=frame(f)
        path=OUT/f'{f:03}.png'
        rgba=im.convert('RGBA')
        rgba.save(path)
        with Image.open(path) as pic:
            assert pic.tobytes()==rgba.tobytes()
            verify(pic,f)
            colors.update(c for _,c in pic.getcolors(36))
        log.append((f,drawing.setdefault(im.tobytes(),f),*data))
    assert colors=={(0,0,0,0)}|{(*bytes.fromhex(c),255) for c in SWATCH.values()}
    with (HERE/'exposure.csv').open('w',encoding='utf8',newline='') as fp:
        out=csv.writer(fp,lineterminator='\n')
        out.writerow(FIELDS)
        out.writerows(log)
    print(f'{len(log)} frames / {len(drawing)} drawings / {len(colors)-1} opaque colours')
    keys()


if __name__=='__main__': bake()
