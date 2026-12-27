# 六狮的透明舞台

[进小院](../index.html)与[逐帧审片](../review.html)共用 [player.js](../player.js)、[声音控制](voice.js)和[片表](../films.js)。相对 `v61/` 用普通脚本按产品页顺序加载。声音与影片均从本地读取。

```js
const actor = LionPlayer.mount(stage, {
  lion: 'red', scene: 'C', wear: [0, -1, -1], mode: 'home', muted: true,
  onTouch(name) { cue.textContent = name },
  onEnd() { next.hidden = false }
})
```

舞台容器由外层定位成 16∶9，触屏使用 `touch-action:none`。挂载同一容器会自动释放前一只。画布固定为 1280 × 720，挂点由视频帧号取本狮 `LionFilms.get(lion,key).track[f][4]`。挂饰层提示 `willReadFrequently`，降低远侧挂饰首次显露时的画布切换开销。原片及其分辨率不变。

- `home` 进小院先读同狮 90 格 intro，舞台标为 idle。新版[进院短片](../daily/README.md#进院与走跑)单独画了腹毛和尾势，沿用原触区、三槽和接点。没有短片才取该狮完整 idle。F065 开始预读，默认 F085 转到下一段。长待机自然转出在 F246–266，保留望远和回神。
- `trial` 在欢迎页用 [Mind61.trial(true)](../mind61.js) 先看金绣候萤，选狮时用 `trial()` 先看每只自己的招呼，再按性格、场景、历史和体力选动作。跑动、坐卧、背面和翻身均先核回程，最多预读下一条。减弱动效时先静候手动点按。
- 伙伴靠近时才考虑嗅手或依偎。遇蝶时，`sniff`、转身和同向走跑用影片帧号在挂饰画布绘蝶。跑出视线就清掉，手势优先取消尚未出发的动作。预读的副本单独记录历史和时间，按实际交接更新。[小院选路与实测](../daily/routes.md)列有固定起姿验触摸、追蝶以及不限动作看三分钟的命令。
- `react(kind,side)` 可用 tap、nose、stroke、surprise 或 gift，方向默认 centre。头部轻点、按住 310 毫秒或划过 17 个原画单位均按当帧判定。连续相同意图合并，转向与收步在能接续的位置交接。按住长抚时 pet 的 F060 接回 F024。手指命中有短光圈，减弱动效时关闭。实际接到回复动作首帧才触发 `onTouch(动作名)`。
- `gift` 新礼在第 0 槽，F023 才露出。另两槽始终按原佩戴。`still` 只读站姿。两种独立演出 gift、greet 按各自实际长度播放，结束保持末帧，`onEnd()` 仅一次。重播重新挂载。
- `greet` 以 [Shows61](../shows.js) 的 `appear ≤ f ≤ endLine` 控制容器 `data-line="on"`。含收线最后一格，少字段时用 catch+25。沿用视频回调，只在进入和退出写属性，跨过边界时按已呈交的实际帧，销毁时清掉。挂线本身和纸笺由美术与 UI 负责。
- `dress([0,-1,7])` 接三槽整数，-1 空位，其余 0–7。`mute(true)` 关闭专场声音，收信时先选开声能把设备开启音频的等待放到首姿。自动播放被拒静音重试一次，并派发 lionmuted。缺片派发 lionmissing，不会换其他狮的片。
- 弹层用 `pause()` 和 `play()`，切页面或换人用 `destroy()`。销毁会静音、停片、卸载媒体并移除回调和触点。隐藏页面自动停，恢复时仍尊重手动暂停。

## 接点

首姿解码后先展示 F000，视频首帧回调、缓冲和连续四次绘制稳定再起播。暂停时拿不到视频回调的设备，累计 250 毫秒后看缓冲和绘制。低刷新率约一秒后允许浏览器自行起播。绘制间隔每次最多计 40 毫秒，冷启时机器实际等待可能更长。

小院和试养在原动作到达接点后才换片。即使已经预读，也要给新片 F000 和同帧挂饰一次合成机会。试过直接起播，部分接点漏掉 F001，已撤回，见[对照记录](results.md#小院接片的首动间隔)。看人、安静、偷看和打哈欠结束后的自然停留仍可被触摸打断。

触摸优先取自然回正的帧。头心、露出的挂点距离目标首姿至多约 2.24 个工作像素。落脚轴一致。遇到歪头或闭帘时，用 [cuts.js](../cuts.js) 里同一狮的短回程。站姿开始和正面开始的回程各回原朝向，首格取原片对应帧，F010 已回正。候萤、揉垫和打盹另用[九条 17–20 格回正片](../daily/silk.md#触摸回正)，继承尾梢速度。回程不占一次性格选择。跨过指定帧就向后找，缺片则等待原动作的安全出口。

| 原片 | 可直接接出 | 先回正的入口 |
| --- | --- | --- |
| idle | 0–20、79–91、229–276、529–565、724–741、855–899 | 44、112、138、166、194、218 |
| watch | 0–6、14–16、28–30、85–89、170–185 | 55、115、143 |
| quiet | 0–28、37–43、52–62、91–120、154–166、219–242 | 190 |
| chase | 无 | 仅在 F000–023 收到意图时接 F023 |

每条回程只在对应姿态内按需读入。F106 的点按等至 F112 再用 10 格接回站姿，F190 的歪头由 quiet190 回正。穷举日常实际经过的 idle 前 267 格，以及完整 watch、quiet，按谱最长等 37、37、33 格，尚未计本机解码和调度。追尾 F023 仍站稳，允许收尾回望，最早一格触发需等 33 格。错过后要等本段结束。主动招呼时也先让掌落回，密集点击不会让它在半空突然回站。

## 中途开声

专场预选开声时播放视频内的原声。若影片已经静音起跑，首次开声才加载同场 `voice.webm`。主视频保持静音，独立音频按当前画面位置起声。逐格回调检查媒体时间，倍率、暂停、拖动和重新起播均跟随主视频。当前补偿按这台机器重新送音约 75 毫秒设置，不适用于推断其他设备的真实出声延时。浏览器拒播或音轨失效就回到静音，离场卸载。连映切到下一场时已知声音选择，恢复使用下一场原声。

在 `v61` 下执行 `python -B player/voice.py`，从正式专场再封装并逐包核验六份音频、时戳与解码采样。只有在更换母片后才加 `--write` 更新文件。合计 1,515,623 字节、4,606 个 Opus 包、4,416,000 个双声道采样帧，封装时基换算的最大差约 0.333 毫秒。没有再次有损编码。

## 可选的 60 帧专场

[产品预览](../index.html?fps=60)额外载入 [半格轨迹](../tempo/tracks.js)。仅在 `greet` 挂载时读取对应的 `Tempo61[id]`，行数恰为原片两倍才使用 `tempo/{id}.webm`。无对应轨迹时沿用 30 帧，日常、试养、赠礼不变。海报和中途开声的独立声音路径沿用 30 帧版本。

60 帧时 `data-tick` 表示实际样本序号，挂饰按该行绘制，阻尼用相邻序号差除以 60。`data-frame` 保持原片口径，等于 `floor(tick/2)`。例如原 F242 对应样本 484、485，两者均在金绣挂线末拍内。结束时样本 2n−1 对应原 F(n−1)，销毁时一并清空。

原测量命令加 `--fps 60` 即可测本版专场。脚本要求有该狮的完整新轨迹，实查来源、半格佩带、原编号、暂停和双末格。用实际样本记日志，按 30 和 60 分开汇总。无此参数时默认 30。例子使用同一个库外输出根目录，60 帧组名有 `-60fps` 后缀。

```powershell
$z = '平安镇美术/book/v61/player'
$out = 'E:/礼临时工作区/V61/tempo/playback/repeat'
foreach ($fps in 30,60) {
  node "$z/measure.cjs" --final --suite greet --fps $fps --lion black --wear=142 --sound toggle --rounds 1 --hot 1 --out $out
  if ($LASTEXITCODE) { throw $fps }
}
node "$z/report.cjs" $out
```

## 可重复测量

看[实测记录](results.md)。在工程根目录执行，Node 需有 Playwright 和本机 Edge。浏览器只开一个离线页面。每轮新进程、独立本地虚拟样例，热测在同页按「重播」或重新进场。没有清系统缓存，冷启动指新进程首次运行。默认 390 × 844 触屏模拟，`--desktop` 为 1366 × 768 鼠标。两者设备倍率均为 1。

```powershell
$z = "平安镇美术/book/v61/player"
$out = "E:/礼临时工作区/V61/player/repeat"
node "$z/check.cjs" --final
function Measure-LionPlayback {
  node "$z/measure.cjs" --out $out --final --rounds 1 @args
  if ($LASTEXITCODE) { throw "请检查刚才的实测记录" }
}
foreach ($lion in 'white','black','jade','pink','gold','red') {
  Measure-LionPlayback --suite greet --lion $lion --wear=142 --sound on
}
Measure-LionPlayback --suite greet --lion pink --wear=-4- --sound toggle
Measure-LionPlayback --suite greet --lion black --wear=--- --sound toggle --desktop
Measure-LionPlayback --suite greet --lion jade --wear=142 --sound toggle
Measure-LionPlayback --suite greet --lion gold --wear=0-- --sound on --desktop
Measure-LionPlayback --suite greet --lion red --wear=--- --sound off
Measure-LionPlayback --suite greet --lion white --wear=-4- --sound on
Measure-LionPlayback --suite greet --lion jade --wear=--- --sound off --desktop
Measure-LionPlayback --suite path --lion black --wear=142 --loops 2 --hot 0
Measure-LionPlayback --suite touch --lion gold --wear=0--
Measure-LionPlayback --suite touch --lion red --wear=142 --desktop
Measure-LionPlayback --suite switch --loops 2 --wear=142
Measure-LionPlayback --suite exits --lion gold --wear=142 --hot 0
node "$z/report.cjs" $out
python -B "$z/content.py" $out
```

- 上面三条 `--sound toggle` 是暂停边界复测。若要在独立目录重复桃夭三轮，执行 `node "$z/measure.cjs" --out "$out-pink" --final --suite greet --lion pink --wear=-4- --sound toggle --rounds 3`。三轮各测冷、热一次。
- [Node 静检](check.cjs)和[回调推演](lifecycle.cjs)核片源、两组回程首尾、转入姿态、暂停隐藏、迟到事件、自动播放拒绝、送礼时点、挂线和销毁。加 `--final` 核对六场、日常片表和 120 条回正片。
- [实页测量](measure.cjs)默认 2 个独立进程各冷、热一次。上面的脚本每组新进程一次，六场各两种组合。用 `--hot 0` 跳过热播，`--rounds` 加轮。需要对照旧版时用 `--baseline` 替代 `--final`，另取输出目录，汇总时在目录后加 `v60`。同一组重测要换空目录，以免覆盖。
- 三位挂饰参数依次填 0–7 或 `-`，给本人的礼物由两个本机虚拟访客送出，经实际存储接口佩戴后寄信。greet 从收件页进场，on 先选开声，off 保持静音，toggle 播到 F008 后开声、F048 后关、F070 后暂停约 350 毫秒再恢复。记录音轨解码、开关和停帧。独立声音的 `voice` 列表存帧号和音频减视频的毫秒差，`extraVideo` 检查附加元素有无解码第二路视频。末轮打开年信并确认卸载。未测扬声器输出。
- touch 真点小院、连续轻触四次，再按住滑动摸头直至回环，松开后以访客身份挂礼。switch 实点选狮页连续切换。path 按真实接点固定 17 段选择顺序，覆盖转头、左右走跑、刹停、跳跃、坐卧和追尾。exits 定姿后在视频回调触发公开 `react()`，量入口、回正和回应。加 `--final` 还在候萤 F081、踩奶 F035 和打盹 F045 刚错过上个出口时触发，核对下一次落掌、双撑和伏地轻醒的接法。回正片单列，不占主动作序号。两条固定顺序只在独立测试页面内改选择，其余预读、交接和绘制均走产品原逻辑。
- [观察器](probe.cjs)不截屏、不逐帧读像素。每个组名目录下 `轮号-热播号.json` 的 samples 为媒体帧、回调时刻、累计呈交帧数、presentationTime、expectedDisplayTime、累计掉帧。prepared 为换片前读到的首姿。所有时刻用本页同一相对时钟，单位毫秒。挂饰画笔输入与当前片原轨核对，再在同一绘制周期用 rAF 比较已发布的帧号。前者核画笔参数，后者查可能不同步的时点，均不能证明显示器上肉眼看到的合成效果。
- [统计](report.cjs)产出同名 `-stats.json`。按最近秩取 P95、P99。正常播放剔除首姿、主动暂停和抚摸寻回，起播另列按下至首姿、首姿至首动。exceptions 含间隔达到 1.5 格（30 帧为 50 毫秒、60 帧为 25 毫秒）、帧号非连续、呈交计数变化异常、掉帧增量和主动等待。缺号按回调帧号跳过数量计，合并按呈交计数之差减一计，同号是相邻回调重复。掉帧取 getVideoPlaybackQuality，合并和缺号不能与掉帧相加。
- 接片看同次挂载的 `join`。从上段最后一次可见回调到下段首个正帧号，分别量回调间隔和浏览器呈交间隔，`joinSubmit` 汇总后者。提前解码的 F000 不用作起算点。`transition` 只到发布新首姿为止。比较固定路线用 `--suite path`，触摸和自动停留另看各自记录。
- [源片检测](content.py)在计时结束后用 PyAV、OpenCV、NumPy 单线程读取实测过的 WebM。核对透明通道、帧号与帧数，全幅预乘 RGBA 相邻逐像素一致记为 same。与项目 verify61.py 同口径，缩到 320 × 180 后通道均差小于 0.005 且非全同记为 slow。只筛查可能的动作停留，慢呼吸、压掌和眨眼需结合画面判断。结果存到输出目录 content.json，delta 第一个值对应 F000→001。
