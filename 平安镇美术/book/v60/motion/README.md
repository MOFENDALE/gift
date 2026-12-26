# 六狮迎春 · 动画与演出

在 [播放器](../player.js) 前依次加载 [V5.8 动作库](../../v58/library.js) 和 [films.js](films.js)。页面只读本地相对路径。金绣从 V5.8 取 46 段，常驻和开场短片实际在 V5.6，拜年沿用 [金狮迎岁](../../v56/mobile/greet.webm)。其他狮用各自的 films 子目录。角色名和传统题签以画册为准，桃花狮是平安镇原创。

`LionFilms.has(id,key)` 检查已经出片的条目。`LionFilms.get(id,key)` 提供 src、n、title、from、to、track，idle、intro、greet 另有 poster。帧号从 0 起，每秒 30 格。三槽轨迹始终以 1280 × 720 为单位，`track[f][4]` 供佩带画笔消费。追尾先应用 V5.3 画笔内部的抬颏曲线，再推导额镜、花簪和耳扣。首屏 intro 是 idle 的前六个完整 GOP，90 格，不计入动作数。

## 画笔与镜头

- [日常](make.py) 复用 V5.8 原片和姿谱，逐帧从 [画师分件](../art/brush.py) 取绣样。[服饰](costume.py) 在头部局部坐标内分别转动眉、额镜、耳饰和垂珠，正面保留两侧物理大小。绣片沿背披曲面变形，尾火保留原外缘。洗脸由原肘腕画笔分出袖和遮脸掌，福信由原信笺画笔分出纸、字和绳。
- 透明 VP9 的附加通道逐包保留。检查同时比对关键帧、解码时戳、接点和 [三处遮挡](overlaps.py)。不能用忽略 BlockAdditional 的解码器判断透明度。
- [演出](dance.py) 每款 600 格，分角色排开场、步幅、迎客、试探、预备和收礼。新排片段由 [原画重绘](perform.py) 输出为单条临时无损片，取信起落和走近沿用原片同格。新增 [道具](omens.py) 写入透明度，在 [合片](greeting.py) 时复封工程自有的 V5.6 原声并沿用等距时标。每段都有独立的三槽挂点和开场海报。

## 排演看点

| 角色 | 开场 | 取信预备 | 送达 |
| --- | --- | --- | --- |
| 桃夭 | 眼追飞瓣，伸掌轻嗅 | 再探落英，抬耳找信 | 偏首含礼，花落笺角 |
| 玄雷 | 两掌击节，震肩 | 顿肩两次，探掌起跳 | 错掌压腕，抖鬃答鼓 |
| 曜阳 | 认客低首 | 端详印记，沉胸蓄力 | 分三次揖礼答客 |
| 霜雪 | 循铃抬耳，腕悬半拍 | 远掌先提，听铃转颏 | 雪中探爪回望 |
| 青岚 | 转颈逐叶，侧步追风 | 探身逆风再回旋 | 轻扭腰身，依次收掌 |

F243 试掌，F312 末蹬，F313–331 腾空，F322 衔结，F332/335/339/342 依次着地。F478 纸边落定，F483 松口，F522 低拜，F553 后翻起福笺。上缘吊绳接点与 V5.6 相同，产品页可在 F171–338 从舞台宽度的 78.9% 接续上绳。花影最后落在信笺右下，留出福字。

五款各自编排 F000–052、066–107、129–195、225–319、485–598 共 371 格。头、肩、髋、四掌、耳尾和目线在投影前单独取姿。其余 229 格采用 V5.6 同帧，包括咬合、前后掌着地和衔信回身。整段重算衣纹、佩戴投影与各款道具。末格定在同一位置便于读信。音乐与音效沿用项目已有录音，声轨不重采样。

## 离线复建

从仓库根目录运行。依赖原工程 V5.1、V5.2 的原画和 V5.3 至 V5.8 的绘制模块、完整 V5.8 透明库、V5.6 专场与 V6.0 画笔。此机使用 Python 3.12.14、NumPy 2.3.5、Pillow 13.0.0、aggdraw 1.5.0、opencv-python-headless 5.1.0.95、SciPy 1.18.1、PyAV 19.1.0。PyAV 需要 libvpx-vp9、PNG、WebP、Opus、libx264 支持。浏览器播放只读成品，既不运行 Python，也不访问外部服务。

下面是本机离线环境。换机时让 `$py` 指向具备相同库的解释器，`$out` 指向独立可写目录即可。只跑一个进程，每个命令返回后再跑下一个。每狮临时留约 600 MiB，另为正式输出留约 100 MiB。每次换画笔或姿谱后重启解释器。

```powershell
$py = "$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$unit = 'E:/礼临时工作区/V60/motion'
$out = "$unit/rebuild"
New-Item -ItemType Directory -Force -Path $out | Out-Null
$env:TEMP = $env:TMP = $out
$env:PYTHONPATH = "$unit/lib;E:/礼临时工作区/V50/lib;E:/礼临时工作区/V44/lib"
$env:PYTHONDONTWRITEBYTECODE = $env:PYTHONUTF8 = '1'
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = '1'
$env:NUMEXPR_NUM_THREADS = $env:BLIS_NUM_THREADS = $env:RAYON_NUM_THREADS = '1'
$env:OPENCV_FOR_THREADS_NUM = $env:OMP_THREAD_LIMIT = '1'
Set-Location -LiteralPath '平安镇美术/book/v60/motion'
function Invoke-LionMotion {
    & $py -B @args
    if ($LASTEXITCODE -ne 0) { throw "重建失败 $args" }
}
Invoke-LionMotion dance.py
```

以下示例重建桃夭。改 `$lion` 为 `black`、`gold`、`white`、`jade` 即可逐款复跑。金绣不进入重编队列。演出先画有改动的姿势，随后与未改的实片合并成单条无损 RGBA 中间片，再以单独进程运行 [pack.py](pack.py)。这让双路 VP9 编码时不必保留整套画笔和原画缓存。两条 MOV 不对外播放。

```powershell
$lion = 'pink'
$batch = "$out/batch"
Invoke-LionMotion make.py $batch $lion turn right square center away back seek lantern
Invoke-LionMotion make.py $batch $lion walk run dash passby halt brake approach
Invoke-LionMotion make.py $batch $lion meet home quiet watch sniff hello nose petface hop
Invoke-LionMotion make.py $batch $lion tap pet gift probe idle
Invoke-LionMotion make.py $batch $lion sit up wash settle rise stretch
Invoke-LionMotion make.py $batch $lion yawn nuzzle stroke peek chase
Invoke-LionMotion make.py $batch $lion snuggle bellyup curlback lieback siderub bellyrub
Invoke-LionMotion intro.py $lion --root $batch
Invoke-LionMotion perform.py $out $lion
Invoke-LionMotion greeting.py $out $lion
Invoke-LionMotion pack.py $out $lion
Invoke-LionMotion overlaps.py $lion --folder "$batch/$lion"
Invoke-LionMotion check.py $out $lion --root $batch
Invoke-LionMotion projection.py $out $lion --root $batch
Invoke-LionMotion identity.py $out $lion --root $batch
```

如需先评表演，可依次给 `perform.py` 和 `greeting.py` 加 `--sample`，只看 23 姿。低内存时可在空白输出目录依次运行 `perform.py $out $lion --part first` 与 `--part last`，两段分别保留 95 和 276 个原片时刻。存在同名整段 MOV 时合片会优先使用整段。

桃夭最初直接将画笔生成的 RGBA 送入编码器。分进程后，PNG 解码会额外携带全范围 RGB 标签，影响转入 VP9 的色值。为复现首版，`pack.py` 对桃夭从解码像素恢复原 RGBA 输入。其余四款自首版就使用 PNG 解码帧，保留原标签。本机从桃夭两段留档姿势重新合色、封装，专场 WebM 与海报均和正式件逐字节一致。

检查通过后，以 `$batch/$lion` 的 48 个 WebM 和两张 WebP 对照 `../films/$lion/`。已审定的版本只需读回。换版时在对应目录放好 50 件正式文件后，在本目录执行 `Invoke-LionMotion atelier60.py` 刷新 [普通脚本片表](films.js)，再执行 `node catalog.cjs` 核实六个角色的片名、海报、全部文件、帧数和三槽数据。分批交付时可先运行 `node catalog.cjs red pink`。同机同库复建可用 `Get-FileHash` 核对。跨编码器版本应以解码和同镜检查为准。

## 复检位置

- [足谱和贴信](dance.py) 把掌轴投影到屏幕，检查相邻两格连续承重时位移小于 10⁻⁸，唯一全悬窗是 F313–331。F322–478 每一格对比 `head56.bite` 与 `letter56.placement` 的屏幕坐标，确保衔结时固定咬角，纸身继续摆。对 229 个复用时刻逐项检查脸、耳尾、肩髋、衣摆和足点。
- [全解](check.py) 检查日常 4761 格的透明包、时长和首尾接点。用 [intro.py](intro.py) 复核开头 90 格的 VP9、alpha、时间戳和逐平面 YUVA。专场另查 600 格、15 格关键帧间隔、边界、[等时间刻度](../../v56/clock56.py)、Opus 包以及 48 kHz 双声道的 960000 个解码采样帧。
- [遮挡复画](overlaps.py) 共 25 窗。追尾看 F093 的额镜和眉眼，洗脸看 F055–060、088 的腕绒遮住耳坠，试探看信封、金字、绳结原色。若本地另存旧版三条片，可加 `--before 旧片目录` 输出原稿、旧片、现片三列比较。
- [同镜对照](projection.py) 输出 `$out/$lion/compare.mp4`，左为金绣、右为本款，含声原速。另有 `show.jpg` 选看深底、浅底与灯桥夜色。[身份对照](identity.py) 输出 `identity.jpg`，先比同狮画稿、日常站姿、演出开场与末格，再看侧转、眼睫、掌垫和衔信。`door.jpg` 以 390 × 844 的舞台位置叠三景，供人工复看试掌、跃起、压肩和末格。叠景板不含交互、佩戴和浏览器合成，播放流畅度和外放须另在产品页验。

## 青岚的青金交界

衣纹和眉脊的青绿、金黄紧挨，RGB 转成 4:2:0 时，两行两列像素共用一组色度。只做这个往返，追尾 11 窗内已有约 4.72% 的实色像素至少一个通道绝对误差大于 32。沿用原判据，每镜各窗平均通道误差须低于 10，这类像素的平均占比须低于 5.5%。[日常画笔的编码入口](make.py) 仅提高了青岚这两镜的编码质量，原画、时码和透明包不变。

| 画面 | CRF | 平均通道误差 | 大差像素占比 | 文件字节数 |
| --- | --- | --- | --- | --- |
| 追尾 11 窗 | 29 → 9 | 7.9082 → 5.9991 | 7.59% → 5.07% | 6,616,830 → 14,078,811 |
| 洗脸 10 窗 | 29 → 20 | 6.3980 → 5.6400 | 5.64% → 4.64% | 3,069,121 → 4,321,876 |
| 试信 4 窗 | 29 | 4.1175 | 约 0.045% | 756,606 |
