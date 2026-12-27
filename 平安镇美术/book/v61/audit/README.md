# 六狮连续性审查

2026-12-27。这里记录素材、谱和拼接点。播放时是否丢帧要在播放器端另测。动作依据、问题帧和审图意见归入[演出与运动观察](../../../../醒狮拜年交接/V6.1六狮演出与运动观察.md)。

|快照|覆盖范围|
|---|---|
|[v60.csv](v60.csv)|V6.0 六款各 48 条，288 条 32,706 格。含短版入院 90 格，表内实际读取两次，独立动作数不重复计。|
|[daily.csv](daily.csv)|V6.1 六款各 24 条，144 条 14,694 格。包含新增点按与收礼、十一条回正、[接缝补片](../seams/README.md)及关联对照。其他直引旧片见上一行。|
|[shows.csv](shows.csv)|换重及侧转收边后，重新解码六场新 30 帧共 2,760 格。见[迎面](../review.html#stride/gold)、[转面](../review.html#turn/red)、[闭眼前后](eyes.webp)与[腕趾、颈根和信件](../review.html#repair/red)。|
|[contacts.csv](../seams/contacts.csv)|五款各十组首尾或转向交接，另记脸窗像素变化。|

## 原生半拍

[快动作审片](../tempo/index.html#black)在 30 拍刻度下保留半格。运行 [turns.py](turns.py) 时，除画笔边界外，另按六只的实际转头速度取样。把头心、倾角和倍率对齐后，分别量远眼下沿、鼻梁和须根的轮廓，避免微角测试通过，实际一拍仍收掉一整片脸颊。比较三档片源、挂饰轨迹和音频用 [tempo.compare](../tempo/compare.py)，体积、峰值和重建步骤见[同拍复验](../tempo/README.md)。

## 迎面与换重

先点[曜阳](../review.html#stride/gold)或[霜雪](../review.html#stride/white)播放，选「六场连看」。桌面左原右新，手机上原下新。[同拍图](stride.webp)每只分两排，上排保留 `f36ede4`，下排取新片。对照时固定机位，看前爪落下后胸口是否先绕过去，后掌换位置时髋和尾根有没有接上。原步六只的胸口都投在髋右边，朝人走时仍露同一侧。现在用画面上的胸心横坐标减髋心横坐标，过正时差值应接近零，向画左走时应明显为负。

|场次|衔信至放下前一格|胸髋横差最小 / 最大（1280 宽工作像素）|值得停下来看的一拍|
|---|---|---:|---|
|曜阳|168–271|−205 / +205|F192–193 头先看人，F202 肩转过来，F219 露另一侧。放信后 F306、368、442 分向行礼|
|霜雪|232–334|−196 / +197|F243–244 转正，F279 左行，F306 折回。切完整一场看开头向左听铃|
|金绣|218–345|−176 / +233|F301 后趾推离地面，F307 迎面落掌|
|玄雷|226–305|−215 / +242|F252 下鼓，F264 腕口与掌垫，F280 左侧重踏|
|青岚|236–388|−218 / +222|F260 桩上转身，F285–297 先后落地，F353 小跳回身|
|桃夭|267–374|−216 / +225|F301 朝人跑，F320 向左探，F342 回身落下|

[运动检查](../verify61.py)逐场要求胸髋横差跨过 ±140 且经过绝对值小于 20 的正面，头向跨过 ±0.7，衔取后至放信时四掌都换过支撑。全场有 7,463 对连续两格都承重的同一掌，足轴漂移峰值小于 2.28 × 10⁻¹³ 工作像素。口部衔点与信结在谱上相合。脚轴检查不能代替看掌垫和绒毛。正面尾巴会转到披后，信会短时遮内侧前掌，停在换重前后看外侧趾尖、再看内掌是否按步序重现。完整侧向行走另看[小院](../daily/routes.md)。

复查时用下方「如何复查」的环境和库外路径。按顺序看[左斜脸与衔信](faceleft.py)、[尾根到尾尖](plume.py)、[腕趾](wrists.py)、[左右光影与掌垫](ornaments.py)，再用[抽帧脚本](stride.py)重做图板。第一项检查收颌到结的最大偏差为 0.514 像素。尾巴 80 节总长 406，最靠左的玄雷 F178 在 390 宽演出窗约余 9 个 CSS 像素。玄雷 F264 的腕绒曾吃到脚垫橙色。按珊瑚色内芯限制还色后，检查窗内误染从 1,188 像素降到 7，三个趾垫和主垫仍可见。三件挂饰的检查用各版自己的位置和遮挡数据。

~~~powershell
& $py -B "$v/audit/faceleft.py"
& $py -B "$v/audit/plume.py"
& $py -B "$v/audit/wrists.py"
& $py -B "$v/audit/ornaments.py" "$u/orn-round2" --stride
& $py -B "$v/audit/stride.py" "$u/stride.webp"
~~~

## 转面连续性

[转面同帧对照](../review.html#turn/red)的旧窗取自 `3c9cfd7` 的六场原片，未转码，共 68,568,051 字节。两窗同一时码，换步后站位、头向与挂点会不同。先看原速，再点[六场的 43 个定位帧](../review/README.md#转面逐格看)，四倍对准两版各自的五官，检查眉后露出的饰物、远眼的下缘和上下颌之间的空隙。

旧画笔在改变头向时，两稿的瞳光和牙缝没有始终落在同一处。即便跨过一个极小角度时没有突变，按表演实际速度仍会出现两道边或一笔变细。现在[正转](../front61.py)用[标注点](../ink61.py)把两张原画的笔画对准同一处，眼球的对应点随视线移动。侧转另投影[远眼、鼻梁和牙弧](../side61.py)。[远饰与髭须](../ornaments61.py)沿眉弧和须片做遮挡。

- [实际转速复测](turns.py)固定金绣 F025 的视线、口形和身位，逐格读 F021–031 的头向。1280 宽的工作画面内，近眼小高光的最小面积从 33 增至 67 像素，牙列同一截面上相邻墨线的最小间距从 8 增至 23 像素。四点中相邻两帧的最大位移从 2.44 到 2.85 像素。这些数值只检查该姿势有没有丢光点、多一条牙缝或突然跳位。
- [饰件复测](ornaments.py)固定头身稿只换上色笔，分开量玄雷鼻下须毛与下排牙的亮色。另用五款各 74 个角度复验饰件，检查转入眉后的可见面积和外轮廓。输出 `beard.png` 和 `crowns.png` 均为左旧右新。

最后一次放大，发现斜前稿的颊绒延伸到侧稿的鼻尖外面，留下细小的透明尖角。现在远眶和下颊沿同一条弧收到鼻梁后。用玄雷 F043、青岚 F142 的朝向在固定机位重绘，检查外侧纸底和内侧鼻梁两个相邻小窗。外窗着色 22、25 像素，内窗 148、151 像素。对照[六场局部图](turn.webp)看最下一层的牙缝和远眉遮挡，再回到连续回放。

历史局部图每组上排取 `review/turn/<id>.webm`，下排取 `f36ede4` 留在 `review/stride/<id>.webm` 的转面修订稿。复取时用 [read](scan.py) 解带透明度的原帧，按 [paper](windows.py) 合成 RGB (253,235,202) 暖纸，以下列 960 × 540 像素坐标原位裁切并用最近邻放大至每格宽 368。全图使用无损 WebP。三个时点仅供横向对位，不能由拼图判断帧速。

|场次|帧号|左、上、宽、高|实看重点|
|---|---|---|---|
|金绣|024、026、029|287、177、214、158|鼻珠、眼圈和下牙内线|
|玄雷|042、043、044|392、237、164、119|须缘与牙床之间的白色重影|
|曜阳|289、290、291|555、109、165、119|远侧青玉露出白眉的过程|
|霜雪|188、189、190|495、175、235、144|两眼复睁时睫线、额镜和鼻饰|
|青岚|139、142、145|438、145、154、184|远眼在鼻梁后的可见宽度，另留 F138 作转面前的同帧对照|
|桃夭|058、059、060|357、147、116、94|远侧花簪向眉后转去|

## 腕趾、颈根和落信

`before/<id>.webm` 逐字节取自 `b4b604c` 的 `films/<id>/greet.webm`，合计 69,018,295 字节。三组旧窗的可见挂点一致，统一读[原步表](../review/stride/tracks.js)。查旧掌轴须读各自提交的 `shows.js`。新窗按[新谱](../shows.js)佩戴，停帧看结构，连续放看惯性。

|检查|方法与本机结果|
|---|---|
|微小转角|[turns.py](turns.py)另以 V5.6 未接入新画笔的头为参照。在 0.431、0.493、0.765、1.64 两侧各偏 0.0002，脸窗任一通道差超过 40 的像素从 646、1,051、1,319、2,595 减至 3、0、0、0。正面、斜前、侧面三个基准姿的底稿绘制不变。|
|腕趾|[wrists.py](wrists.py)用同一足谱分别调用旧、新画笔。原步检查 342 个起落交界，新步 468 个。新步的腕角变化峰值 24.401° → 5.778°，扣除趾轴移动后腕轴位移峰值 22.205 → 8.547 个成片像素。936 掌画稿的掌底误差至多 1 个工作像素。|
|颈根|[verify61.py](../verify61.py)在无损原身上补颈后测。对 alpha ≥128 的头胸区域做距离变换，只留离边缘超过 16 像素的内部，再查头心与胸心是否连通。[scenery.check](../scenery/check.py) 对正式 VP9 的透明通道复测。此法能拦住断颈和只剩一线相连，轮廓内部的小孔仍需看放大图。|
|落信|从放下前 16 帧至展开前一帧逐格单画信封。960 × 540 内最深纸角不得越过 y488，落定至展开前左右两边固定，防止锚点不动而纸角钻地或信封自行横移。|

## 如何复查

在仓库根目录运行。Node 仅需本地脚本，佩带复现另需 `@napi-rs/canvas`。Python 使用 PyAV、OpenCV 和 NumPy，原谱另需 SciPy、Pillow、aggdraw。下方是本机本轮路径，换机改运行时和临时盘。只读原片，流式解码，单进程。用库外空目录存表与拼图。勿以优化模式禁用 Python 断言。

```powershell
$v="平安镇美术/book/v61"
$u="E:/礼临时工作区/V61/audit"
$py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$env:NODE_PATH="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules"
$env:PYTHONPATH="E:/礼临时工作区/V61/lib"
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMEXPR_NUM_THREADS="1"
New-Item -ItemType Directory -Path $u -Force | Out-Null
$env:TEMP=$env:TMP=$u
& $py -B "$v/audit/turns.py"
& $py -B "$v/audit/ornaments.py" "$u/ornaments"
& $py -B "$v/audit/wrists.py" --csv "$u/wrists.csv"
& $py -B "$v/verify61.py"
Push-Location $v
try { & $py -B -m scenery.check --films } finally { Pop-Location }
node "$v/audit/list.cjs" "$u/v60.json" v60
node "$v/audit/list.cjs" "$u/v61.json" v61
& $py -B "$v/audit/scan.py" "$u/v60.json" "$u/full" --same-show
& $py -B "$v/audit/scan.py" "$u/v61.json" "$u/next" --keys tap gift turn square halt watch chase approach dash exit44 exit112 exit138 exit166 exit194 exit218 watch55 watch115 watch143 quiet190 chase23 idle intro quiet pet
& $py -B "$v/audit/scan.py" "$u/v61.json" "$u/final" --keys greet
& $py -B "$v/audit/focus.py" "$u/v61.json" "$u/final"
node "$v/audit/wear.cjs" "$u/v61.json" "$u/final"
& $py -B "$v/audit/trajectory.py" "$u/v60.json" "$u/full" --daily
& $py -B "$v/audit/trajectory.py" "$u/v61.json" "$u/final" --daily
```

- [list.cjs](list.cjs) 顺序加载片表，逐个调用 `LionFilms.get`，按对应页面解析相对路径。两份 JSON 含本机绝对路径，只存临时目录。V6.1 的自然出口读自 `player.js` 的 `exits`。若改变调度器、回正命名或旧版 `free()`，跟着复核出口。
- [scan.py](scan.py) 也可加 `--lions white --keys greet` 单测，省略两参数扫描整份片表。指定解码器 `libvpx-vp9` 验 960×540、yuva420p、30 fps 时戳误差不超过 1ms、非空和实解长度。每个输出目录都有逐帧 `frames.csv`、每片峰值 `films.csv` 和配对 `joins.csv`。单独扫专场无跨段配对。只给等长旧专场用 `--same-show`，首项必须为红。
- [trajectory.py](trajectory.py) 导出 `centres.csv`、`motion.csv`。从动作谱取未取整的头心、胸和髋，各自算速度、二阶位置差、尾根与梢。按 1280×720 工作纸，正负朝向与摄影机平移、景深在投影时处理。`--daily` 对 V6.0 共谱读一套 46 条，对 V6.1 增读每款点按和收礼。侧翻六条另有颊、背等支点，不以原腕锚推断滑脚。单帧姿态需与解码图交叉看。
- [focus.py](focus.py) 按各场 `keys`、衔取、放下、绳端和三槽首次或再次露出，抽全景。帧差及局部峰、衔放和挂点速度峰各带前后格看五官。输出 `*-show.jpg` 与 `*-face.jpg`。[wear.cjs](wear.cjs) 用固定 30 Hz 重放实际佩带画笔，取青竹、锦鲤、朱砂小扣，生成 `*-worn.jpg`。暖纸底与软件 Canvas 只用于检查，不含页面控件和设备时序。
- [windows.py](windows.py) 查其他时码。例子在库外放 UTF-8 `plan.json`，内容为 `[["white","greet",[195,196,197,208,209,210],[0,0,960,540]]]`。末一项为原幅左、上、宽、高。运行 `& $py -B "$v/audit/windows.py" "$u/v61.json" "$u/plan.json" "$u/white.jpg" 320`，加 `--dark` 查深底边缘。可放多行，按片合并解码。

## 正式专场换片后更新 shows.csv

在仓库根目录沿用上面的变量。普通检查只写临时目录。下面第二行明确指定更新仓内 [shows.csv](shows.csv)，需重读全部六条正式专场，六条均全解成功才替换。日常和旧版两表不改。需要重审实图时重新运行 `focus.py` 和 `wear.cjs`。

```powershell
node "$v/audit/list.cjs" "$u/v61.json" v61
if ($LASTEXITCODE -eq 0) { & $py -B "$v/audit/scan.py" "$u/v61.json" "$u/final" --keys greet --update-shows }
```

## 数值读法

帧号从零起。相邻差记在进入的帧，三帧法记在中间帧。峰值列名末尾 `_f` 表示第一次到峰的帧。峰值只用于找画面。

|列|口径|
|---|---|
|`mad`、`local`|RGBA 先乘透明度再缩至 320×180。四通道绝对差全幅平均、局部 32×18 格内通道平均差的最大值。x/y 指向原幅 30×30 采样块中心。数值范围 0 到 255。|
|`excess`、`bend`、`return`|相邻差超过前后各四个差值中位数的部分、相对前后两帧均像的残差、两步差之和减跨步差再除二。最后一项突出短闪或动作折返。|
|`mask_px`、`xor_px`、`red_iou`|原幅 alpha ≥128 面积、相邻异或面积、与同格金绣的交并比。信、桩、场内绳等也在内。CRC32 只筛同形候选。|
|`head_v/a`、`feet_v/a`|片表取整后头心、四足均值的一二阶向量差长度。升空掌也计入均值。不能据此判胸髋共轨或某掌滑移。|
|`slot_v`、`slot_fade`|三槽中，锚位移乘前后较小可见度的最大值，以及可见度变化最大值。吊穗摆幅另看实画。|
|`prefix`、`loop`、`end`、`interrupt`、`cut-in/out`|短版逐格对长版、抚头 60→24、状态相容首尾、可退出帧到相容目标、指定触发帧入回正片及末格回基姿。穷举含调度器很少或不会采用的路径，不能把组合数写成手机实测次数。|
