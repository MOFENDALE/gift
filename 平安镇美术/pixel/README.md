# 回灯渡 · 像素原画与试映

先看 [V3.3 百灵过年](v33/index.html) · [全神兽原格与场景复建](v33/README.md)。旧人物试演见[归档说明](../../醒狮拜年交接/项目交接.md#历史试演归档)。

存档 [V2.5 醒狮原画室](v25/index.html) · [原格、场景与复建](v25/README.md)。V2.1 是身份基线，V2.4 醒狮造型已撤选。**V2.1 原版醒狮已正式定稿（V2.5 盲选 02 号 O），A、B、C 不采用。**

## V2.4 试演存档

双击 [index.html](index.html)，首屏从挥手定格进入《娘，快看》。[本轮制作、测量与复建](v24/README.md) · [三代同框](v24/world.png) · [原狮对照](v24/identity.png)。无服务端、无需微信登录。首屏对照按事件匹配，不把不同片长换算成相同帧号。

## V2.3.1 存档

以下仅适用于 [存档放映台](index.html#player)。按「播放」从松弛站立看起；每部片独立停尾，不把尾帧硬接回第一帧。下方可切镜位对照、三档原格和人物设定。建议先关掉时间提示看懂动作，再跳关键格。所有片均为默片试演，无音乐或配音。

|镜头|原速 / 半速|演员不同画面 / 电影格|查验|
|---|---|---:|---|
|小狮子与绣球|[8 秒](film/lion.mp4) / [16 秒](film/lion-half.mp4)|160 / 240|[草稿与清稿](lion/README.md)，[接触表](film/lion-keys.png)|
|外婆开门|[4 秒](film/door.mp4) / [8 秒](film/door-half.mp4)|79 / 120|[门棱与退步](door/README.md)，[接触表](film/door-keys.png)|
|娘，快看|[4.5 秒](film/pair.mp4) / [9 秒](film/pair-half.mp4)|132 / 135|[牵手与停步](pair/README.md)，[接触表](film/pair-keys.png)|
|换脚转身|[3.2 秒](film/turn.mp4) / [6.4 秒](film/turn-half.mp4)|95 / 96|[八向与体姿](turn/README.md)，[接触表](film/turn-keys.png)|
|眉眼与叩口|[2 秒](film/face.mp4) / [4 秒](film/face-half.mp4)|54 / 60|[眼睑与口型](face/README.md)，[接触表](film/face-keys.png)|

**三段局部**和全景用同一时间轴。下表是母片帧号（含首尾）与固定窗口 `(x,y,宽,高)`，不是新增表演。特写可按「同帧看全身」核对眼神和肘位。

|局部|原速 / 半速|母片 · 帧数|原格与分解|
|---|---|---|---|
|翻掌招手|[1.6 秒](film/wave.mp4) / [3.2 秒](film/wave-half.mp4)|开门 F072–119 · 48|[208,95,160,90](film/wave-keys.png)|
|母女牵手|[1.8 秒](film/grip.mp4) / [3.6 秒](film/grip-half.mp4)|母女 F036–089 · 54|[159,145,96,54](film/grip-keys.png)|
|阿禾指向|[1.6 秒](film/point.mp4) / [3.2 秒](film/point-half.mp4)|母女 F087–134 · 48|[224,155,96,54](film/point-keys.png)|

**同帧比较。** 打开[睫根与指尖](index.html#detail)，跳转动作，切换「原稿 2.3 / 精修 2.3.1」。全景与特写按母片绝对格取样，切稿不改当前播放位置，MP4 链接始终指新版。`film/v23/map.js` 和十张无损层锁定 `b073fe8`；旧版母女用同版本的 `turn.png` 桥底，与原 `pair.png` 字节相同。新版撤去指尖后的雪柱并降低横栏亮度。其他四片静底未变。[八组同帧](focus.png) · [十五相](face/structure.png) · [三案同步](face/compare.gif) · [六向](turn/blink.png) · [手部三档同拍](hands/motion.mp4) · [实拍依据](../../醒狮拜年交接/醒狮眼缘与手势观察.md)。

**尺寸与限制。** 480×270 为近景检查台，1× 是画布原寸，2× 至 4× 可横向滚动。390 是 CSS 宽度，在窄窗口仍可滚动；[手机版面](phone.png) 是 390×219 缩览，不是真机截图。局部先按 3× 或 5× 最近邻填满 480×270，再和全景一样四倍投至 1920×1080，H.264、4:2:0，红金相邻处请以无损图集为准。半速只翻倍显示时间，不生成中间画；四分之一速在台上选。画册使用大图集作离线审片，不是小程序上线包，尤其不承诺低内存手机可解码全部图集。

## 改稿顺序

- [四个旧格](reference/board.png)、[三档效果](lion/density.png)、[版本抽样依据](compare/README.md)。[同框](world.png) 里孩子指向狮子，沈阿婆站在对岸方向；不是游戏内固定身高。三档的场景共用旧底图，只比较演员。人物选择约三头半的 B 组，狮子先用 240 档，均未定稿。
- 狮子逐格改 `lion/cels.png` 或改 `lion/ink.py` 后重导到**临时目录**比较。重新运行排版不会改原格。门、母女、表情、换脚的原画与曝光在各自目录；手部另有[点阵稿](hands/clusters.txt)。`door/cuff.png`、`door/shift.png`、`pair/turn.png` 是返修时摘出的记录，非运行依赖。
- 片场用 `film/片名.png` 做静底，`-scene.webp` 为含对手、道具和地影的透明层，`-actor.webp` 是独立演员。均十列，480×270 一格。`film/片名.js` 中 `layers[0/1][电影帧]` 给两层各自的零基格号；格内放置已完成，两张**不能叠加**。可以照表取任一透明关键帧，不用解码有损视频。演员不同画面数量按 RGBA 去重，不把它叫作手绘张数。

## 重建与验证

观看无需下列环境。制作在 Windows，Python 3.12（Pillow、NumPy）、微软雅黑/楷体、Node 24（能解析 `sharp`、`@napi-rs/canvas`、`playwright`）、Chrome、含 libx264 和 setts 的 FFmpeg。FFmpeg 放 PATH 或把 `FFMPEG` 设为可执行文件；V2.2 的比对脚本也读取该变量。工作目录仓库根。先在干净副本执行，重跑会更新同名文件。不要将旧版演员生成器当作新版入口。

```powershell
$pix='平安镇美术/pixel'; $work="$env:TEMP/pingan21/v231"
$env:PYTHONUTF8=1; $env:PYTHONDONTWRITEBYTECODE=1
# 可直接用库中 face/upper-C.png；重画眼缘时先运行 face/face.py 和 face/study.py。
node "$pix/lion/layout.cjs" "$work/pencil"
python "$pix/lion/ink.py" "$work/pencil" --first
python "$pix/lion/ink.py" "$work/pencil"
# 仅在确认要用脚本稿替换库中手修版时，逐个核对 $work/ink 后复制相应 PNG、CSV。
python "$pix/door/door.py"
python "$pix/pair/action.py"
python "$pix/turn/step.py" "$work/turn"
python "$pix/face/face.py" --frames
python "$pix/stage.py" $work
python "$pix/plates.py" $work
python "$pix/pair/revision.py"
python "$pix/compare/compare.py"
python "$pix/verify.py"
node "$pix/check.cjs" --play
node 醒狮拜年小程序/tests/local.cjs
```

`stage.py` 可在工作目录参数后指定 `lion door pair turn face` 的子集；`door` 和 `pair` 自动导出相关局部。改了狮子还需更新两段人物的对手戏。`plates.py` 依赖上述垫稿、初稿和最新接触表。`verify.py`、`check.cjs` **只依赖入库成果**，前者逐格比对无损层与两档解码视频，后者用本机 Chrome 模拟操作和截图；不传 `--play` 只试三速操作，传入才按真实时间逐片播完。
