"""斜脸绒睑。坐标同旧 head.png，原生整像素，无眼球、颊红和耳。"""
from PIL import Image, ImageDraw

# 同一根轴带动毛和睫。压程百分比、前束下垂、睫梢迟到、后束回摆。
STEPS = [(0,0,0,0),(8,0,-1,0),(23,-1,-2,0),(44,-1,-3,1),
         (68,-2,-4,1),(90,-1,-3,2),(100,1,-1,2),(100,0,1,3),
         (97,1,2,3),(81,2,3,2),(56,2,4,2),(21,1,3,1),
         (-6,1,2,0),(3,0,-1,-1),(0,0,0,0)]
# 根横位、梢横位、上挑、根宽。三套共用一根轴，不共用末梢的剪影。
FANS = {
    'A': [(16,19,6,2),(20,26,11,3),(23,35,10,3),(26,39,6,2)],
    'B': [(16,19,3,1),(20,24,5,2),(24,31,4,2)],
    'C': [(11,13,4,1),(16,20,9,2),(21,30,12,2),(25,36,5,2)]}
DARK,BROWN = '#341823','#56212b'
RIM,BASE,PEARL,WARM,CREAM,LIT = '#b66659','#e09a8e','#efd6cd','#fbd3b8','#fff4dc','#fffefa'


def _lid(im,far,style,phase,smile,slope):
    travel,drag,lag,tuft = STEPS[phase]
    d = ImageDraw.Draw(im)

    def xy(p):
        x,y = p
        if far:
            return 44-round(.76*x),round(y)-4
        return 80+round(x),round(y)

    def shape(color,*pts):
        d.polygon([xy(p) for p in pts],color)

    def stroke(color,*pts):
        d.line([xy(p) for p in pts],color)

    # 由鼻侧到外眦。上沿压下，笑闭时在眶内露出固定绒底，不使颊肉随动。
    xs = (0,3,7,12,17,22,26,30,34)
    up = (60,55,51,49,49,51,54,55,52)
    shut = (68,72,74,74,74,73,70,67,62)
    happy = (67,65,64,63,63,65,64,61,58)
    # 笑时先合上，最后三相才收拢前绒，张开时先松绒再露瞳。
    gather = {5:.6,6:.94,7:1,8:.9,9:.45}.get(phase,0) if smile else 0
    rim = [round(y+(z-y)*travel/100+(v-z)*gather+slope*(x-15)/60*(1-travel/100))
           for x,y,z,v in zip(xs,up,shut,happy)]

    def y(x):
        for i,r in enumerate(xs[1:]):
            if x <= r:
                return round(rim[i]+(rim[i+1]-rim[i])*(x-xs[i])/(r-xs[i]))
        return rim[-1]

    # 压下和起抬时用内绒挡瞳，眶底最后消失、最先重现。
    closed = style=='C' and 5<=phase<=9
    if not smile and phase in (5,9):
        if far:
            if closed:
                d.point((37,69),PEARL)
            d.polygon([(25,58),(43,57),(44,64),(40,68),(36,69),(35,70),(34,69),(31,69),(27,67),(25,64)],PEARL)
        else:
            d.polygon([(80,61),(105,61),(105,68),(101,72),(97,74),(89,74),(83,72),(80,68)],PEARL)
    elif travel >= 90 or (smile and phase == 9):
        if far:
            d.polygon([(24,54),(40,50),(44,56),(44,66),(40,69),(36,71),(30,71),(26,68),(24,64)],CREAM)
        shape(CREAM,(0,60),(3,54),(13,51),(26,56),(29,63),(27,70),(23,74),(18,76),(9,76),(3,73),(0,68))
        shape(WARM,(1,67),(7,69),(16,68),(24,66),(27,64),(24,69),(17,70),(10,70),(6,71))
        shape(LIT,(8,72),(17,70),(13,72),(19,71),(16,73),(11,73))
    # 底层绒片抵住整段眶缘。先以连贯暖影吞旧睫，不能用零散墨点补接。
    cap = {'A':-3,'B':3,'C':0}[style]
    # 外眶扇毛固定；仅中层受牵引。
    if style=='B':
        rear=[(15,33),(24,34),(30,33),(33,32),(32,37),(38,36),
              (37,40),(33,44),(38,43),(35,49),(31,51)]
    else:
        rear=[(16,33),(25,32),(32,29+cap),(36,26+cap),(35,33+cap),(30,38+cap),
              (36,35+cap),(41,31+cap),(40,36+cap),(34,43+cap),(42,39+cap),
              (39,44+cap),(31,51)]
    edge=[(x,y(x)) for x in range(30,-1,-1)]
    shape(RIM,(-4,54),(-3,47),(2,41),(8,36),*rear,(30,y(30)-1),*edge,(-2,57))
    shape(PEARL,(-3,52),(3,42),(9,37),(19,34),(27,33),(34,29+cap),
          (32,35+cap),(26,40+cap),(38,35+cap),(32,42+cap),(28,45+cap),
          (37,42+cap),(30,50),(28,y(28)-1),*[(x,y(x)-1) for x in range(26,0,-1)])
    shape(BASE,(24,47),(34,43),(30,48),(34,47),
          (32,52),(28,y(28)-1),(22,y(22)-2))
    # 后排亮脊。压下时拉开中层，厚度在绒根里吃掉，不缩放整团毛。
    bend=round(travel*.09)
    shape(CREAM,(-4,52),(-1,45),(7,38),(15,35),(24,34),(32,31+cap),
          (27,36+cap),(21,38),(31,38+cap),(25,42),
          (25,y(25)-5),(8,y(8)-1),(1,y(1)-1),(-2,56))
    shape(LIT,(-2,49),(3,42),(11,37),(21,35),(13,38),(24,37),(16,40),(10,40),(4,44))
    if style=='A':
        shape(LIT,(8,39),(18,35),(27,33),(34,27),(30,33),(23,37+tuft))
        shape(LIT,(14,43),(26,40+cap),(38,34+cap),(32,40+cap),(23,43+cap))
        shape(BASE,(5,47+bend),(16,42+bend),(25,42+bend),(32,39+bend),(25,45+bend),(14,45+bend))
        shape(WARM,(8,46+bend),(15,43+bend),(26,43+bend),(19,45+bend))
    if style=='B':
        shape(WARM,(2,51+bend),(7,45+bend),(13,43+bend),(21,45+bend),(27,44+bend),
              (24,48+bend),(18,49+bend),(10,48+bend))
        shape(CREAM,(6,46+bend),(11,42+bend),(24,44+bend),(20,46+bend),(13,45+bend))
    if style=='C':
        shape('#bacbcb',(16,38),(25,35+tuft),(32,32+tuft),(28,36+tuft),(23,38+tuft))
        shape(LIT,(9,42),(17,38),(24,37+tuft),(33,34+tuft),(27,38+tuft),(17,40))
        shape(BASE,(10,46),(18,42),(25,42+tuft),(34,39+tuft),(29,43+tuft),(18,44+tuft))
        shape(LIT,(10,45),(17,41),(28,41+tuft),(36,37+tuft),(33,41+tuft),(27,43+tuft),(17,43))
        if bend>=2:
            shape('#bacbcb',(10,46+bend),(19,43+bend),(28,43+bend),(32,41+bend),(27,46+bend),(18,46+bend))
            shape(LIT,(5,49+bend),(11,44+bend),(22,41+bend),(29,40+bend),(24,43+bend),(16,44+bend),(12,46+bend))
            stroke('#efa893',(0,47+bend),(5,43+bend),(10,42+bend))
    # 受光前绒从根上盖出，只露扇尖，不把眼眶画成粗黑圈。
    shape(WARM,(-1,y(1)-5),(5,y(5)-6),(10,y(10)-5),(16,y(16)-5),(20,y(20)-6),
          (17,y(17)-2),(13,y(13)-2),(7,y(7)-1),(1,y(1)-1))
    shape(CREAM,(0,y(1)-4),(6,y(6)-8),(11,y(11)-7),(7,y(7)-4),(15,y(15)-6),
          (12,y(12)-3),(7,y(7)-2),(2,y(2)-2))
    shift = (drag>0) - (drag<0)
    shape(CREAM,(7,y(7)-4),(13,y(13)-6),(20,y(20)-7),(17,y(17)-4),(21,y(21)-5),
          (18,y(18)-2+shift),(14,y(14)-1),(12,y(12)-2),(8,y(8)-2))
    if style=='C':
        stroke(BASE,(3,y(3)-6),(8,y(8)-7),(13,y(13)-7))
        shape(LIT,(3,y(3)-4),(8,y(8)-8),(16,y(16)-9),(12,y(12)-7),(7,y(7)-6))
        shape('#efa893',(10,y(10)-4),(15,y(15)-5),(19,y(19)-5),(16,y(16)-4))
        shape(LIT,(10,y(10)-3),(16,y(16)-4),(22,y(22)-6),(19,y(19)-3+shift),(14,y(14)-2))
        shape(PEARL,(19,y(19)-2),(25,y(25)-6),(21,y(21)-2+shift))
        shape(LIT,(20,y(20)-4),(28,y(28)-7),(24,y(24)-4+shift))
    if style=='B':
        shape(LIT,(6,y(6)-4),(10,y(10)-6),(17,y(17)-5),(12,y(12)-4),(9,y(9)-3))
        shape(CREAM,(15,y(15)-4),(20,y(20)-5),(22,y(22)-4),(20,y(20)-2+shift),(16,y(16)-1))

    # 露在前缕外的梢。尖端固定一格，中段在梢前削细。
    shape(WARM,(5,y(5)-2),(9,y(9)-3),(14,y(14)-2),(17,y(17)-2),
          (15,y(15)-1),(12,y(12)-1),(8,y(8)-1))
    shape(CREAM,(7,y(7)-3),(12,y(12)-4),(16,y(16)-2),(12,y(12)-2))
    stroke('#99483f',*[(x,y(x)) for x in range(3,17)])
    if style=='C':
        shape(LIT,(5,y(5)-3),(11,y(11)-5),(8,y(8)-3))
        shape('#f4b9a2',(14,y(14)-1),(19,y(19)-2),(16,y(16)-1))
        stroke(PEARL,(20,y(20)-1),(23,y(23)-3))
        shape(LIT,(9,y(9)-3),(12,y(12)-6),(16,y(16)-5),(12,y(12)-3))
        shape(WARM,(14,y(14)-1),(19,y(19)-4),(17,y(17)-2))
    if closed:
        # 闭稳时前绒由斜转平，毛尖在根带前垂下，束间留暖色负形。
        drop=1 if phase in (6,7,8) else 0
        shape('#f4b9a2',(2,y(2)-5),(9,y(9)-7),(18,y(18)-7),(16,y(16)-4),(7,y(7)-4))
        shape(LIT,(1,y(1)-5),(6,y(6)-7),(10,y(10)-7),(6,y(6)-5),(5,y(5)-3+drop))
        shape(LIT,(6,y(6)-4),(11,y(11)-6),(16,y(16)-6),(13,y(13)-4),(10,y(10)-2+drop),(10,y(10)-4))
        shape(LIT,(13,y(13)-3),(19,y(19)-5),(17,y(17)-3),(15,y(15)-2+drop))
        if not smile:
            shape(PEARL,(3,63),(8,59),(16,58),(11,60),(18,59),(14,62),(10,62),(7,64))
            shape(LIT,(2,63),(9,57),(13,57),(9,59),(14,58),(9,61),(6,61))
            shape('#bacbcb',(13,64),(19,60),(26,58),(21,62),(18,62),(17,64))
            shape(CREAM,(15,65),(20,61),(22,61),(19,65))
    for u,v,h,t in FANS[style]:
        if far and (u<15 or (style=='B' and u==16)):
            continue
        base=y(u)
        tip=min(base-h,y(min(v,30))-max(2,h-4))+round(lag*(v-u)/17)
        if far:
            tip+=1
        if closed:
            # 合到位后根带近横，尖端顺帘缘外伏，远眼收短。
            settle={5:.73,6:.94,7:1,8:.96,9:.67}[phase]
            v += 1 if u<17 else -round(3*settle)
            level=base+{11:1,16:2,21:3,25:2}[u]
            tip=min(76,round(tip+(level-tip)*settle))
        col=DARK if u>15 else BROWN
        mx,my=round((u+v)/2)+1,round((base+tip)/2)
        if closed:
            if smile and u>=16:
                # 笑时绒前收，睫尖错开露在绒下；外束横扫，内束先垂。
                r=round(settle*3)
                if u==16:
                    shape(col,(u-1,base),(u+1,base),(u+2,base+2),(u+4,base+r),(u,base+1))
                elif u==21:
                    shape(col,(u-2,base),(u+2,base-1),(u+5,base+1),(u+8,base+r+1),(u+4,base+3),(u+1,base+1))
                    stroke(col,(u+2,base+1),(u+7,base+r+1))
                else:
                    shape(col,(u-2,base),(u+2,base-2),(u+7,base-2),(u+11,base-3),(u+8,base),(u+3,base+1))
                stroke(WARM,(u-1,base-2),(u,base-1))
                continue
            stroke(col,(u,base),(mx,base),(v,tip))
            if t>1:
                stroke(col,(u-1,base),(mx-1,base+1))
            continue
        if t>1:
            shape(col,(u-t,base-1),(mx-1,my-1),(v,tip),
                  (mx+t-2,my+1),(u+t,base-1),(u,base))
        stroke(col,(u,base),(mx,my),(v,tip))
        stroke(col,(u,base-1),(mx,my))
        if t>1:
            stroke(RIM,(u-2,y(u-2)-1),(u-1,base-1))
        stroke(col,(u,base),(u+1,base-1),(mx,my))
        if t>1:
            # 最前的暖白短绒包着根点；绒尖与同一相的根带一起收放。
            stroke(WARM,(u-2,y(u-2)-2),(u-1,base-2))
    stroke(BROWN,*[(x,y(x)) for x in range(12,28)])
    if closed:
        for u in (5,9,14,19,23):
            stroke(BROWN,(u,y(u)),(u+2,y(u+2)+1))
            stroke(WARM,(u-1,y(u)-2),(u,y(u)-1))



def upper(style,phase,smile=False,*,slope=0):
    im=Image.new('RGBA',(144,160))
    for far in [True,False]:
        _lid(im,far,style,phase,smile,slope)
    return im


def strip(style):
    a=Image.new('RGBA',(2160,132))
    for row in range(2):
        for phase in range(15):
            im=upper(style,phase,bool(row))
            x,y,r,b=im.getbbox()
            assert x>=6 and y>=18 and r<=150 and b<=84
            a.paste(im.crop((6,18,150,84)),(phase*144,row*66))
    return a
