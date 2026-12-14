"""俯仰、支撑、行止。按镜头单独绘制披毛、手脚和头的前后关系。"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paint import (NEAR, ASSETS, face, front, put, head, heads, coat, paws,
                   leg, tail, knot, sheet, inks, export)


def blank():
    return Image.new('RGBA',(240,240))


def pitch(up=False, sleepy=False):
    # 平视不动，俯拍多见顶冠少见颌底，仰拍把下巴撑开。
    # 俯视另有后冠垫底，保留原纹样；其他姿势用修过角座的正面。
    p = (heads[8] if up or sleepy else head[8]).copy()
    if sleepy:
        lids=sheet(ASSETS/'eyes.png').crop((864,132,1008,198))
        p.paste(lids,(-6,18),lids)
    im=Image.new('RGBA',(151,160))
    if up:
        bands = [(0,31,21,135),(31,79,45,141),(79,101,24,151),(101,145,55,145)]
    elif sleepy:
        bands = [(0,31,32,143),(31,76,45,143),(76,99,24,141),(112,145,26,128)]
    else:
        bands = [(0,31,36,143),(31,76,46,143),(76,99,21,141),(99,145,27,129)]
    y=0 if up or sleepy else 6
    if y:
        put(im,head[0].crop((20,20,125,65)),75,36,(98,55))
    for a,b,h,w in bands:
        strip=p.crop((0,a,p.width,b)).resize((w,h),NEAR)
        im.paste(strip,((151-w)//2,y),strip)
        y+=h
    if sleepy:
        d=ImageDraw.Draw(im)
        d.polygon([(53,94),(75,87),(98,94),(106,103),(88,106),(65,106),(50,102)],'#ffddc8')
        d.polygon([(55,93),(75,89),(97,93),(88,98),(75,99),(60,98)],'#fff6e6')
        d.line((51,98,63,101,75,102,87,101,99,98),'#642126',2)
        d.line((61,103,75,105,90,103),'#de4022',2)
    return im.crop(im.getbbox())


def look(down):
    im=blank()
    leg(im,(149,166),(133,191),(129,221),'rear',.32)
    leg(im,(86,173),(89,197),(74,224),'flat',.27)
    tail(im,[(170,165),(184,164),(198,156),(207,144)] if down else [(169,163),(183,160),(196,149),(200,135)])
    leg(im,(167,173),(165,200),(182,237),'rear')
    put(im,coat[1 if down else 2],140,173 if down else 161,(133,69 if down else 89),12 if down else -5)
    leg(im,(115,184 if down else 149),(120,197),(104 if down else 94,237),'toe')
    put(im,front[3],108,177 if down else 149,(71,57),8)
    put(im,knot,173,172 if down else 182,(40,51),9 if down else -8)
    if down:
        face(im,11,90,134,26)
    else:
        face(im,4,89,85,-24)
    return im


def curious():
    im=blank()
    tail(im,[(147,173),(161,163),(174,151),(178,137)])
    for s in (-1,1):
        leg(im,(128+24*s,162),(134+27*s,194),(137+30*s,221),'rear',.28,s>0)
    put(im,head[3],135,167,(106,75))
    put(im,knot,168,182,(29,44),-14)
    put(im,front[3],109,184,(94,60),-7)
    leg(im,(88,171),(76,198),(64,237),'flat')
    leg(im,(135,171),(145,192),(141,232),'flat',flip=True)
    face(im,7,103,112,-24)
    return im


def behind():
    im=blank()
    tail(im,[(70,160),(54,159),(37,154),(26,142)])
    leg(im,(144,143),(152,181),(160,212),'rear',.33,True)
    leg(im,(105,169),(116,190),(115,223),'heel',.22,True)
    leg(im,(146,158),(143,185),(140,226),'flat',flip=True)
    leg(im,(76,175),(73,199),(68,237),'heel',flip=True)
    put(im,head[14],111,164,(126,94),flip=True)
    put(im,knot,84,182,(40,51),7)
    face(im,6,153,102,9)
    return im


def overhead():
    im=blank()
    tail(im,[(148,73),(164,64),(177,52),(183,39)])
    leg(im,(126,112),(92,117),(89,145),'rear',.27)
    leg(im,(177,91),(190,114),(196,137),'rear')
    put(im,head[3],143,100,(113,98),-20)
    put(im,front[3],127,110,(100,55),-21)
    put(im,knot,186,102,(40,49),-17)
    leg(im,(81,163),(61,192),(45,220),'toe',.18)
    leg(im,(135,165),(147,193),(152,237),'flat',flip=True)
    put(im,front[3],102,179,(102,70),-10)
    put(im,pitch(),102,157,tilt=8)
    return im


def below():
    im=blank()
    tail(im,[(158,189),(171,188),(186,180),(195,165)])
    leg(im,(151,176),(163,199),(170,230),'rear',.15)
    put(im,coat[0],143,174,(107,77))
    put(im,knot,170,183,(31,44),-10)
    leg(im,(126,169),(135,189),(138,221),'rear',.38)
    put(im,front[3],106,167,(101,81),shade=.23)
    leg(im,(80,159),(71,191),(59,237),'flat')
    leg(im,(132,155),(144,195),(136,237),'flat',flip=True)
    for x in (59,136):
        put(im,paws['flat'],x,223,(43,28),flip=x==136)
    put(im,pitch(up=True),103,87,tilt=-4)
    return im


def bow():
    im=blank()
    leg(im,(151,156),(143,189),(149,222),'rear',.32)
    leg(im,(91,184),(76,202),(51,224),'flat',.2)
    tail(im,[(175,155),(187,149),(194,135),(196,121)])
    leg(im,(175,159),(173,194),(186,237),'rear')
    put(im,coat[1],145,173,(140,76),23)
    leg(im,(115,184),(108,202),(72,237),'toe')
    put(im,knot,169,164,(42,52),19)
    face(im,4,80,146,13)
    return im


def sitting():
    im=blank()
    tail(im,[(161,211),(177,211),(192,206),(204,197)])
    put(im,front[2],127,174,(100,100),10)
    leg(im,(150,196),(173,199),(175,237),'flat',flip=True)
    put(im,coat[4],144,188,(101,68),-9)
    put(im,knot,173,192,(36,46),-16)
    put(im,front[3],105,179,(93,65))
    for x in [69,133]:
        leg(im,(x+8,178),(x+4,198),(x,237),'flat',flip=x==133)
    face(im,5,100,125,-5)
    return im


def rest():
    im=blank()
    tail(im,[(179,204),(192,207),(206,205),(217,196)])
    leg(im,(155,199),(172,210),(186,234),'rear')
    put(im,coat[5],134,201,(148,57),4)
    put(im,knot,174,199,(35,44),-27)
    leg(im,(80,201),(61,202),(45,237),'flat')
    leg(im,(123,206),(132,205),(142,237),'flat',flip=True)
    put(im,pitch(sleepy=True),94,166,tilt=-4)
    return im


def stand():
    im=blank()
    tail(im,[(161,162),(177,157),(190,144),(193,130)])
    leg(im,(152,168),(142,192),(135,221),'rear',.24)
    leg(im,(90,155),(85,190),(74,220),'flat',.24)
    leg(im,(168,168),(164,198),(175,237),'rear')
    put(im,coat[2],132,153,(123,89),-1)
    put(im,front[3],104,158,(81,72))
    put(im,knot,165,167,(41,56),-5)
    leg(im,(102,157),(109,192),(105,237),'flat')
    face(im,15,92,90,-6)
    return im


def offer(both=False):
    im=blank()
    if both:
        tail(im,[(154,185),(171,180),(184,166),(188,151)])
        leg(im,(93,176),(91,200),(88,237),'flat')
        leg(im,(148,176),(149,200),(152,237),'flat',flip=True)
        put(im,front[2],122,157,(96,125))
        put(im,knot,165,182,(34,48),-10)
        put(im,front[3],120,165,(106,60))
        face(im,8,119,84)
        leg(im,(83,157),(83,179),(112,185),'roll',flip=True,tilt=-17)
        leg(im,(152,157),(155,174),(128,179),'toe',tilt=11)
    else:
        tail(im,[(177,172),(191,170),(202,160),(210,146)])
        leg(im,(154,170),(143,191),(136,222),'rear',.32)
        leg(im,(90,158),(89,191),(70,237),'flat',.17)
        leg(im,(176,173),(171,201),(182,237),'rear')
        put(im,coat[3],142,165,(135,82),-6)
        put(im,knot,174,179,(41,50),-8)
        face(im,11,92,100,4)
        leg(im,(116,167),(93,188),(58,184),'pad',tilt=-9)
    return im


def stride(n):
    # 紧缩、蹬出、伸掌、接重。远侧脚先过腹线，前掌接重时后掌还未收拢。
    im=blank()
    shoulder,hip,foot,back,far,farback,headpose,cloth,tailpath = [
        ((112,184),(165,182),(83,237),(154,237),(98,220),(131,224),(11,92,138,13),4,[(173,179),(185,179),(198,176),(209,168)]),
        ((104,149),(157,163),(69,186),(204,237),(118,204),(166,217),(4,89,96,-14),3,[(173,160),(187,152),(201,141),(205,127)]),
        ((96,166),(153,141),(38,237),(202,194),(102,218),(154,191),(11,85,114,7),1,[(170,138),(185,128),(193,116),(197,102)]),
        ((103,193),(164,168),(44,237),(193,230),(90,218),(159,218),(4,86,150,14),5,[(178,165),(192,163),(207,156),(216,144)]),
    ][n]
    ax,ay=shoulder; bx,by=hip
    leg(im,(ax,ay),(ax+7,ay+24),far,'flat',.31)
    leg(im,(bx-11,by),(bx-12,by+23),farback,'rear',.33)
    tail(im,tailpath)
    leg(im,hip,(bx+6,by+23),back,'rear',flip=n in (1,2))
    put(im,coat[cloth],139,(ay+by)//2+4,(131,75 if n!=3 else 58),[2,-9,17,15][n])
    put(im,knot,bx+10,by+4,(42,50),[4,26,30,14][n])
    leg(im,shoulder,(ax-(17 if n else -4),ay+(10 if n==3 else 24)),foot,'roll' if n==1 else 'toe')
    face(im,*headpose)
    return im


titles = '低头 仰头 歪头 回头 俯视 微仰视 伏地 坐 趴 站 抬前爪 作揖 蓄力 蹬出 探掌 接重'.split()


def poses():
    return [inks(p) for p in [look(True),look(False),curious(),behind(),overhead(),below(),bow(),sitting(),
                              rest(),stand(),offer(),offer(True),*(stride(n) for n in range(4))]]


if __name__=='__main__':
    cells=poses()
    export('poses.png',cells,4)
