# 六狮连续性审查

2026-12-27。这里记录素材、谱和拼接点。播放时是否丢帧要在播放器端另测。动作依据、问题帧和审图意见归入[演出与运动观察](../../../../醒狮拜年交接/V6.1六狮演出与运动观察.md)。

|快照|覆盖范围|
|---|---|
|[v60.csv](v60.csv)|V6.0 六款各 48 条，288 条 32,706 格。含短版入院 90 格，表内实际读取两次，独立动作数不重复计。|
|[daily.csv](daily.csv)|V6.1 六款各 24 条，144 条 14,694 格。包含新增点按与收礼、十一条回正、[接缝补片](../seams/README.md)及关联对照。其他直引旧片见上一行。|
|[shows.csv](shows.csv)|六场逐帧返修后的 2,760 格透明片。旧侧眼样张见[闭眼前后](eyes.webp)，六场同格比较见[返修前后](../review.html#repair/red)。|
|[contacts.csv](../seams/contacts.csv)|五款各十组首尾或转向交接，另记脸窗像素变化。|

## 六场逐帧返修

`before/<id>.webm` 逐字节取自 `b4b604c` 的 `films/<id>/greet.webm`，合计 69,018,295 字节。两版时长、头心和可见挂点逐格一致，允许共用当前挂饰轨迹。脚位已修，查旧掌轴时须读旧提交的 `shows.js`。新旧双窗都取同一版挂件画笔，停帧看结构，连续放看惯性。

|检查|方法与本机结果|
|---|---|
|转面|[turns.py](turns.py)固定其余参数，只把偏转值从阈值下 0.0002 改到阈值上 0.0002。0.431、0.493、0.765、1.64 四处，脸窗任一通道差超过 40 的像素依次由 646、1,051、1,319、2,595 减至 0、0、0、2。正面、斜前、侧面三个基准姿绘制不变。|
|腕趾|[wrists.py](wrists.py)用同一足谱分别调用旧、新画笔。342 个起落交界的腕角变化峰值 24.401° → 5.778°，扣除趾轴移动后腕轴位移峰值 22.205 → 8.547 个成片像素。684 掌画稿的掌底误差至多 1 个工作像素。|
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
