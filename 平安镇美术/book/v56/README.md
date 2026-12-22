# 金狮迎岁 · 从腕到趾

[庭院年信](index.html)　[直接看演出](index.html#show)　[同拍慢放](review.html#compare)　[遮头看脚步](review.html#lab)　[原格板](review.html#boards)　[播放测量](performance.md)

用新版 Edge 或 Chrome 本地打开，保留相邻版本目录。想判断动作是否自然，先静音看完整的二十秒，再把同一段切到去头片。按左右键逐格，放大后可拖动双窗。移动端请横过来看两版，或在竖屏单看。庭院页可以随时换纸景、开关锣鼓。年信只在当前浏览器模拟，换文件路径可能读不到旧信，试写请用虚构信息。

## 看哪些地方

| 零基帧 | 建议先看 | 最容易看错的地方 |
|---|---|---|
| 056–118 | 近后跟掀起、前掌收趾再探出，耳钱随脸转过来 | 前后掌交错有短遮挡，别只追一块红色。用[转面板](turn.jpg)另看远眉、鼻饰与颏须 |
| 224–261 | 肘先提、趾仍垂，腕翻后才见主垫和趾垫，F243 探到最远处附近 | 缩到手机宽时重点看整掌剪影 |
| 302–346 | F312 仍由趾端推地，F313–331 全悬，F332、335、339、342 四掌依次接重 | 首触和 F346 胸髋压低之间应有余势 |
| 368–454 | 衔住提结后换撑转向，尾和披面跟随 | 信盖住部分前趾，切去头版看 F401–418 |
| 485–552 | 回望、错前掌、屈腕再抬起 | 连同 F478 一起看纸角落定与嘴离开纸封 |

[观察依据](../../../醒狮拜年交接/V5.6足掌结构与运动观察.md) · [掌型](paws.jpg) · [足窗](detail.jpg) · [逐格诊断](motion/README.md)

### 画法与复用

- [实际画笔](body56.py)和[分掌方法](paws/README.md)以腕轴为局部坐标，按足谱分配各趾的曲线、掌背厚度、露垫次序和腕毛。后掌在蹬地末段抬跟，主趾保留地面接触。绿点、绿线表示谱面支撑，橙线表示摆动，另以实画末行核实。沿用原角色夸张的三瓣趾形与绣被。新的[常驻片](companion/README.md)共用支撑形和末姿投影。
- [中间角与复核](head/README.md)只在开场转侧和转回时补画。以手动标点安排远耳、眉睫、瞳光、鼻珠、口颏遮挡，衔信沿用 V5.5 原咬点和梅扣定义。沿用原生 30 fps 和原锣鼓。此次优先处理相邻画稿本身和浏览器呈现间隔。
- [送信谱](score.py)在原有鼓点和落脚时刻上重新安排胸、髋、颈与步距。F478 前让身体主动送到落点。[信封](letter56.py)绕下沿回落，纸尖回弹。旧稿松口后横挪纸封来让开趾尖，现改成脚步主动让开。回望、起拜二次修订把颈的回收分配到更多帧，保留胸髋原动势。
- 暖纸 [1920 × 1080](greet.mp4)、[960 × 540 透明片](mobile/greet.webm)来自同一组高分辨率黑白底画稿。复用[上版配乐](../v55/music/README.md)的 AAC、Opus 两轨，均直接复封装。透明片按[本片专用时间刻度](clock56.py)重排时间戳，图像、透明度和原始音频包不变。保留原[庭院](../v54/court/README.md)、[梅开如意](../v53/ribbon.js)、[写信与回礼](../v54/app.js)。旧版本从 main 的 19d517a 或当前树的 v55 入口可回看。

## 同机复建

沿用 [V5.5 环境](../v55/README.md)。仓根运行，解释器、依赖、字体和 FFmpeg 位置按本机调整。不要关闭 Python 断言。黑白底按帧流式编码，输出放库外，先核磁盘，复核后再替换正式片。先做测试板和去头片，再合成。

~~~powershell
. E:/礼临时工作区/V44/start.ps1
$z = '平安镇美术/book/v56'
$u = (New-Item -ItemType Directory -Force E:/礼临时工作区/V56/rebuild).FullName
$env:TEMP = $env:TMP = $u
$env:PYTHONPATH = "E:/礼临时工作区/V50/lib;$env:PYTHONPATH"
Get-PSDrive C,E
& $py -B "$z/score.py"
& $py -B "$z/paws/check.py"
& $py -B "$z/head/check.py"
& $py -B "$z/festival.py" "$u/lab.mp4" lab 1280
& $py -B "$z/master.py" $u
& $py -B "$z/companion.py" "$u/mobile"
& $py -B "$z/companion/check.py" "$u/mobile"
~~~

master.py 末尾自动调整 WebM 刻度，仅使用一次。复核旧版毫秒刻度可从 `1239d14` 提取 mobile/greet.webm 到单独的工作目录。若需从这份原封装复建交付片，在仓根运行下例，路径指向该副本。

~~~powershell
& $py -B -c "import sys; sys.path.insert(0,r'$z'); from pathlib import Path; from clock56 import refine; refine(Path(r'$u/mobile/greet.webm'))"
~~~

正式资源为 lab.mp4、greet.mp4、show.js 及 mobile 内九条 WebM 和两张 WebP。paper.mp4、actor.webm 是临时无声中间件。不要混用不同稿的画面和挂点表。替换正式资源后，从仓根执行以下检查和局部图板复建。

~~~powershell
& $py -B "$z/verify56.py"
& $py -B "$z/motion/check.py" v56 "$u/final"
& $py -B "$z/paws/board.py"
& $py -B "$z/boards.py"
node "$z/review.cjs"
$env:EVE_VERSION = '56'
node 平安镇美术/book/v54/check.cjs 390 1366 320
Remove-Item Env:EVE_VERSION
node 平安镇美术/book/v54/letters.cjs
node 醒狮拜年小程序/tests/local.cjs
~~~

成片、静态图板与各版交接记录保存的是工程和审片依据。审美由负责人看片判断。
