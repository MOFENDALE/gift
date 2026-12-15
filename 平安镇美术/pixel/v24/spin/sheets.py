"""原格全身、头稿与标注板。所有印样均为原寸或最近邻整数倍。"""
from pathlib import Path
import sys
from PIL import Image
from head import HERE, face, head, finish
from body import static
from plates import panel, text, paste, GOLD, COOL, SKY


ANGLES=[('正',0,0),('左前',45,0),('左侧',90,0),('俯',17,21),('仰',-21,-19)]
STATES=[('睁  /  挑梢',0,0,0,.36),('半  /  扫过瞳心',.50,.39,0,.26),
        ('闭  /  束尖下伏',1,1,0,.16),('笑  /  中弧上收',1,1,1,.76),('回  /  露瞳迟梢',.32,.56,0,.35)]


def blink():
    raw=Image.new('RGBA',(1680,1680))
    board=panel(2160,2730,'眼缘五面   /   白绒挤压与乌睫回弹','每行锁住一个头位。先看鼻旁远眼如何退入颊后，再看下栏的两次睫尖换向。  ·  头稿原寸 336 × 336')
    for j,(label,*_) in enumerate(STATES):text(board,(206+385*j,190),label,28,GOLD)
    for i,(name,a,pitch) in enumerate(ANGLES):
        text(board,(52,394+358*i),name,28,COOL)
        for j,(_,lid,lash,smile,gap) in enumerate(STATES):
            b=face.Brush()
            head(b,240,240,a,pitch=pitch,lid=lid,lash=lash,smile=smile,gap=gap)
            tile=finish(b.im.crop((72,72,408,408)),False)
            x,y=184+j*385,225+i*358
            board.paste(SKY,(x,y,x+373,y+348))
            paste(board,tile,x+18,y+8)
            raw.paste(tile,(j*336,i*336))
    text(board,(59,2085),'近眶  ·  左前角三倍取样',32,GOLD)
    text(board,(59,2141),'眼眶不随帘缩扁。合帘的长梢压到下缘，笑眼向两颊分开，回弹时帘上提而睫尖未起。',25,COOL)
    for j,(label,*_) in enumerate(STATES):
        sprite=raw.crop((j*336+91,336+72,j*336+228,336+211))
        x=39+417*j
        board.paste(SKY,(x,2190,x+411,2607))
        paste(board,sprite,x,2190,3)
        text(board,(x+30,2653),label,25)
    raw.save(HERE/'blink-raw.png')
    board.save(HERE/'blink.png')


def whole(out):
    static()
    full=Image.open(HERE/'turns.png')
    board=panel(2080,2860,'回灯渡   /   踏雪回身','八向等格  ·  480 × 480   /   地面锚 (240,476)   /   左右按画面方向。下半部为 30 帧每秒试片中的十二个中间角。')
    names=['正','左前','左侧','左后','背','右后','右侧','右前']
    for i,name in enumerate(names):
        x,y=i%4*480,i//4*480
        tile=full.crop((x,y,x+480,y+480))
        u,v=52+i%4*496,160+i//4*510
        board.paste(SKY,(u,v,u+488,v+498));paste(board,tile,u+4,v+10)
        text(board,(u+21,v+39),f'{i*45:03d}°   {name}',25)
    text(board,(60,1240),'换掌与回望   /   四足先移重，头先看下一步',32,GOLD)
    text(board,(60,1294),'侧眨 F005–006   ·   背花 F030   ·   耳前金鼓 F051   ·   压掌 F081   ·   正面笑闭 F106–107   ·   F143 接首姿',23,COOL)
    for i,f in enumerate((6,9,12,21,38,48,51,67,82,96,107,128)):
        u,v=52+i%4*496,1340+i//4*498
        board.paste(SKY,(u,v,u+488,v+489))
        paste(board,Image.open(out/f'{f:03}.png'),u+4,v+3)
        text(board,(u+17,v+33),f'F{f:03}',24)
    board.save(HERE/'board.png')


if __name__=='__main__':
    blink()
    whole(Path(sys.argv[1]))
