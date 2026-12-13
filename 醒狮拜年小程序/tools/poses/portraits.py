"""人物色稿。前三列复用镜头的脸稿；末两列只用于选型，不编入小程序。"""
from pathlib import Path
from PIL import Image, ImageDraw
from supper import portrait, ink, peach, honey, gold, cream, lip
from reunion import PALETTE, head


def workshop(cook, pose):
    face = Image.new('RGBA', (100,100))
    d = ImageDraw.Draw(face)
    e, p, l = d.ellipse, d.polygon, d.line
    hair, glint, copper, teal = '#302535','#614354','#cd6a3c','#286665'
    if cook:
        # 盘发向后掠，姜黄头巾外露一撮弯发；面颊要比下巴宽。
        e((9,8,45,39),ink); e((12,10,41,37),hair)
        d.arc((13,12,39,30),176,319,glint,3)
        p([(25,30),(13,17),(6,16),(9,24),(18,30),(6,34),(19,37)],copper,ink,2)
        e((14,17,85,81),ink);e((16,19,83,78),hair)
        for k in (0,4,9): l([(20+k,39),(24+k,31),(34+k,24),(44+k,22)],glint,2)
        p([(20,25),(35,15),(57,15),(73,20),(81,28),(67,24),(49,24),(22,41)],ink)
        p([(22,26),(35,17),(57,17),(71,21),(76,25),(49,22),(23,38)],gold)
        l([(26,28),(39,19),(56,19)],cream,2)
        l([(24,34),(39,24),(51,21)],copper,2)
        e((24,28,88,84),ink); e((26,30,86,82),honey); e((31,30,86,79),peach)
        p([(21,47),(27,26),(47,23),(61,23),(78,29),(84,40),(76,35),(73,38),(64,31),
           (66,39),(57,35),(54,31),(45,39),(36,42),(33,53),(29,62)],hair)
        l([(36,37),(43,33),(48,27),(50,27)],glint,2)
        e((20,51,33,66),ink);e((22,53,33,64),honey);e((23,54,32,61),peach)
        l([(25,59),(27,56),(30,58),(29,61)],copper,2)
        e((21,64,29,72),ink);e((23,65,28,70),teal);d.point((25,66),cream)
        # 小雀斑、笑窝和肉桂色唇线。
        for x in (46,78):
            e((x-6,59,x+5,65),'#f78d65');l((x-4,60,x,60),'#ffe9ae')
            for u,v in [(0,0),(2,1),(-3,2)]:d.point((x+u,62+v),copper)
        l([(60,58),(61,60),(64,60)],'#d47b4c',2)
        l([(55,68),(58,69+pose),(63,69+pose),(68,67 if pose==2 else 68)],lip,2)
        if pose==2: l([(68,66),(70,68)],copper);l((57,73,62,73),'#e68962')
    else:
        # 稳重的灯匠：包头布、方颌、灰鬓、两撮须，眼睛眯起才露笑纹。
        navy, blue, grey = '#26344b','#3e5a69','#ae8581'
        p([(18,47),(22,30),(74,28),(84,43),(83,68),(77,81),(65,87),(39,84),(25,72)],ink)
        p([(21,46),(28,32),(73,32),(82,44),(81,68),(75,79),(65,84),(40,82),(26,70)],'#cf6944')
        p([(28,42),(77,39),(82,50),(81,67),(75,77),(66,81),(44,77),(36,69)],'#f6b377')
        p([(37,43),(74,40),(81,48),(80,57),(73,61),(64,56),(49,59),(39,56)],'#ffd594')
        p([(17,46),(33,38),(36,54),(31,62),(37,75),(26,67)],hair)
        l((25,46,28,60),grey,3);l((29,46,32,56),'#e3b59b')
        e((16,52,29,68),ink);e((18,54,29,66),honey);l([(21,60),(23,57),(26,61),(24,63)],copper,2)
        p([(11,46),(13,30),(23,17),(38,13),(65,14),(80,24),(85,41),(69,39),(36,42),(22,48)],ink)
        p([(14,43),(16,30),(25,19),(38,15),(65,16),(78,25),(82,39),(69,37),(36,40),(22,45)],navy)
        p([(19,33),(25,21),(36,17),(61,17),(43,20),(36,29),(34,24),(28,26)],blue)
        l([(37,30),(43,21),(56,18),(68,21)],'#719391',2)
        l([(15,40),(34,35),(63,33),(81,34)],gold,3)
        l([(16,38),(34,33),(53,32)],cream)
        e((54,27,66,39),ink);e((56,29,64,37),gold);e((58,30,63,35),teal);l((59,31,60,31),cream)
        l([(60,55),(64,61),(60,62)],copper,2)
        for k in (0,3):l([(36,57+k),(40,56+k)],'#bc623a')
        p([(61,64),(55,62),(48,66),(43,66),(46,70),(53,70),(61,66),(67,70),(75,69),(78,65),(72,66),(67,62)],hair)
        l([(47,67),(53,66),(56,64)],grey);l([(65,64),(71,68)],grey)
        l([(55,72),(60,73+pose),(64,73+pose),(69,71)],'#873436',2)
        p([(46,76),(55,80),(62,79),(69,80),(76,76),(73,84),(62,90),(52,86)],hair)
        l([(55,81),(60,85),(61,85)],grey);l([(68,81),(65,85)],grey)
    for i,x in enumerate((48,73)):
        y = (52 if cook else 54) + (2 if pose==1 else 0)
        span = 5-i
        l([(x-span-1,y-6),(x-2,y-9),(x+2,y-9),(x+span,y-7)],hair if not cook else '#713b32',2 if cook else 3)
        if pose==2:
            l([(x-span,y+1),(x-2,y-2),(x+2,y-2),(x+span,y+1)],ink,2)
        else:
            l([(x-span,y),(x-2,y-3),(x+3,y-3),(x+span,y-1)],ink,2)
            e((x-2,y-3,x+4,y+(4 if cook else 3)),ink)
            l((x,y-2,x+1,y-2),cream);l((x+1,y+2,x+3,y+1),'#874836')
    return face.rotate((0,-7,4)[pose],Image.Resampling.NEAREST)


def sample(col,row):
    if col==0:
        return portrait(*[(4,0,'calm'),(1,3,'lift'),(0,1,'joy')][row])
    if col>=3:
        return workshop(col==4,row)
    img=Image.new('P',(100,100))
    img.putpalette(bytes.fromhex(''.join(PALETTE)))
    img.info['transparency']=0
    head(img,41,60,[0,-9,-4][row],1.10,[.3,1,.75][row],row==2,kid=col==2,glance=.7)
    return img.convert('RGBA')


def main():
    sheet=Image.new('RGB',(600,358),'#fff0d2')
    pen=ImageDraw.Draw(sheet)
    for i,colors in enumerate(['655061 882d45 efaa51 56b198','302535 195257 28807b ffda77','302535 772032 ed5026 fff1be',
                               '26344b 3e5a69 ae8581 efaa51','302535 cd6a3c efaa51 286665']):
        for j in range(3):
            face=sample(i,j)
            a,b,c,d=face.getbbox()
            assert a>0 and b>0 and c<100 and d<100
            x,y=120*i+10,108*j+6
            pen.ellipse((x+5,y+4,x+94,y+95),'#f9dba6')
            sheet.paste(face,(x,y),face)
        for k,color in enumerate(colors.split()):
            x=i*120+18+k*21
            pen.rectangle((x,331,x+18,342),'#'+color)
    sheet.save(Path(__file__).with_name('portraits.png'),optimize=True)


if __name__=='__main__':
    main()
