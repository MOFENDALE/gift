# 等它靠近｜V3.2 人物生活化表演实验

直接双击[平安镇画册](../../平安镇画册.html)或[本次试映](index.html)。默认打开第三镜 **B**，先按原速看纯底，再点“同步对照”。单看一栏或换回灯渡时保留本镜时点；三段不是一条连续剧情。窄屏建议先单看，横屏再比较。独立打开 MP4 时按画面从左到右认 A、B、C，不烧字幕、不配声。

|镜头 · 30 fps|纯底|回灯渡|看什么|
|---|---|---|---|
|一 · 6 秒，两栏|[走停](film/walk.mp4)|[夜景](film/walk-night.mp4)|A 是原走停招手，画外有目标；B 走近、减步，停下看画右的狮子，不接招手。|
|二 · 3 秒，三栏|[招手](film/wave.mp4)|[夜景](film/wave-night.mp4)|都是对画外招呼。A 取旧第一镜 F090–179；B 轻摆一次；C 只拢一下指腹。|
|三 · 6 秒，三栏|[摸狮](film/touch.mp4)|[夜景](film/touch-night.mp4)|A 上步探身；B 站稳微探，顺颊轻抚；C 不探身，稍晚才笑。B、C 用同一只主动低头的狮子。|

A 来自 [V3.1](../v31/index.html) `e5309fa` 最终原画重绘，不是屏录或对 MP4 再缩放。世界画幅 960×540；同镜各栏同机位、同帧率和同一整数裁窗，分别是 592×288、256×224、474×276，整幅一起放大两倍编码。[播放器](player.js)从同一视频取栏，切版不靠多路播放器追时钟。换景则是一次新解码。第一镜不设 C，也不把无狮的 A 说成同一布置；第三镜的 A 与 B/C 刻意改变了初始站距、探身和狮子头的高度，比较的是双方如何够到彼此，不是单一变量试验。

## 为什么不再抬肩跟着蹭

[生活化表演与动作减法](../../../醒狮拜年交接/V3.2生活化表演与动作减法.md)列出专业讲义、真人和商业作品的具体动作与取舍，文末六片快照在最后一次走停和摸狮返修之前。另参考 Ferdinand Engländer 的[动作意图提示](https://www.animatorisland.com/intention-cues/)和[延后反应](https://www.animatorisland.com/studying-the-masters-the-non-reaction/)，以及 J.K. Riki 的[触碰](https://www.animatorisland.com/studying-the-masters-the-touch/)：目光可以先指明目的，不一定要反向蓄力；等对方时可以真停；接触要留给观众辨认。这是对本镜的应用，不是作者给出的通用时长。

旧版停步以后两袖打开，招手再转正、摆手、眯笑；另一镜握手侧的腕和肩几乎同高同落，空臂长时间往后撑。节拍来自编排好的姿势，不是删掉一段像素抖动就能好。下表是各动作表指定区间内 **最大值减最小值**，单位为原画像素，方便复查是否真删了动作，不给自然度打分。

|动作与窗口|测点（纵向，末项另注）|A|B|C|
|---|---|---|---|---|
|走 F000–063|髋 / 胸 / 颏|6 / 5 / 6|2 / 2 / 1|—|
|招手全段|髋 / 胸 / 颏 / 招手肩 / 空腕横移|5 / 4 / 5 / 8 / 6|0 / 0 / 1 / 3 / 0|0 / 0 / 1 / 1 / 0|
|贴颊 F090–146|髋 / 胸 / 颈 / 肩 / 肘 / 腕|9 / 9 / 9 / 11 / 12 / 12|0 / 1 / 1 / 1 / 2 / 6|0 / 0 / 0 / 1 / 2 / 4|

- [走停](walk/README.md)：第一遍几乎把摆臂消掉，反而像捏着袄摆走。保留落跟与蹬趾，肘先回，腕稍迟，改衣摆和手背之间的亮暗；停下后只是偏脸，没有向镜头亮相。
- [招手](wave/README.md)：把肩、下睑、指腹各自的变化错开。第一遍 C 像握拳，B 的掌快碰上脸；重画侧掌厚度与虎口，让 B 落手从内侧回，不倒放抬臂。两版保留眼神，没再用闭眼笑强调第二摆。
- [摸狮](touch/README.md)和[狮子](lion/README.md)：重新安排站位，不要求阿禾跨步才够到。狮先踩实、再主动低头。B 试稿一度只碰着等闭眼，离掌后小拳举到肩旁；终稿让腕先让力、沿白绒抚过一次，肘收、指松，手留腰前。C 的收指更轻。三栏只在 F090–146 连续 57 格相贴，F147 分开；[接触表](contact.csv)记可见掌与狮体合成前的交叠、回盖毛束和非掌碰撞。A 每一行对[旧表](../v31/contact.csv)回归，非掌交叠三栏均为 0。投影交叠不等于触感已过关。

[同帧局部](study.png) · [审片与未解决项](../../../醒狮拜年交接/动画品质验收记录.md)。不把任一栏变成全镇居民、日常神兽或节庆舞狮的统一动作标准。

## 复建与回读

实测 Windows，Python 3.12、Pillow 13、NumPy 2.3、Node 24、`sharp`、`@napi-rs/canvas`、带 libx264 的 FFmpeg（放 PATH 或设 `FFMPEG`），画板需微软雅黑，浏览器测试需 Playwright 及 Chrome。保留相邻历史目录；下面命令在仓库外写工作帧，会刷新本目录的表、板和成片。不要用 `python -O`。`scratch` 让旧画台把旧狮动作表也写入临时目录。可先单独开工作树再复建。

```powershell
Set-Location 平安镇美术/pixel/v32
$u = 'E:/礼临时工作区/V32/rebuild'
New-Item -Force -ItemType Directory $u | Out-Null
$env:TEMP = $env:TMP = $u
node ../v31/lion/bake.cjs "$u/ref" scratch
python -B reel.py $u ref
node lion/bake.cjs $u
python -B -m walk $u
python -B wave/paint.py $u
python -B -m touch.export $u
python -B -m walk $u --check
python -B wave/check.py $u
python -B -m touch.check $u --lion
python -B lion/check.py $u --touch
python -B reel.py $u walk wave touch walk-night wave-night touch-night study cover
node proof.cjs $u --play
```

[合成](reel.py)复用旧版脚影、毛束回盖、场景和编码，导出 `touch` 时校验并写表；[本地播放器回归](proof.cjs)从中文画册走进来，不需开服务。实际双击播放不要求安装上述生产工具。
