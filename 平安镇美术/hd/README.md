# 万家灯火 · 原画与可编辑工程

直接打开 [高清画册](index.html)。[收礼原型](gift/index.html) 与 [V2.1 冬卷](../平安镇画册.html) 都走本地文件。无需账号或服务；制作工具不是小程序依赖。[验收、问题与恢复](../../醒狮拜年交接/V2.2高清美术升级计划.md)。以下命令以仓库根为工作目录，输出同名文件会更新；重建请先用独立副本。中间帧不进库。

## 原画与表演

本轮原画、模型、纹样、旋律和合成拟音以自制源生成。建筑、摄影与工具依据见 [生产流程](../../醒狮拜年交接/高清像素美术生产流程.md)。没有借用游戏资产、下载模型、导入付费素材或调用外部生图。设定表用本机 Noto Serif / Sans SC 和微软雅黑（只输出栅格图，不分发字体文件）；没有字体时不要用替换方块锁稿。

使用 Node 24（可解析 `@napi-rs/canvas`、`sharp`；浏览器回归需要 Playwright 和 Chrome）、Python 3.12（Pillow、NumPy）、FFmpeg，独立的 Python 3.11 + `bpy==4.5.3`、Pillow、NumPy。`$bl` 指向后者的解释器，须独立后台进程，避免替换交互会话；切换时不要混入其他 Python 路径。图像输出与测试入口：

```powershell
$h='平安镇美术/hd'
$tmp=Join-Path $env:TEMP 'pingan-hd'
node "$h/family/draw.cjs"
node "$h/family/sheet.cjs"
node "$h/family/faces.cjs"
node "$h/family/hands.cjs"
node "$h/turn/turn.cjs"         # 女孩六向和 390 宽排样
node "$h/mother/mother.cjs"     # 母亲六向和手机排样
node "$h/grandmother/draw.cjs"  # 外婆六向及门内立姿
node "$h/shishi/paint.cjs"
node "$h/shops/shops.cjs"
python "$h/lanterns.py" "$h/art"  # 末尾可另给 A B C V，V 同时导出两种手机画幅
python "$h/plates.py"              # 读取已渲染的街区和原图；另传 $tmp/track 可重建上色九格
node "$h/gift/pack.cjs"           # 更新保存年画用的离线卡面
python "$h/music/home.py" --stems # FFmpeg 在 PATH 或 FFMPEG 变量；分轨位置由命令打印
node "$h/check.cjs" --shots       # 390 宽画册截图；省略 --shots 时仅检查
node "$h/gift/check.cjs" --shots
```

- `ink → timber → ferry → river → snowbank → evening → lanterns`：从空画布出山雾、瓦檐、楼桥、倒影、船队、街堤，最后放入左右铺及人物。坐标与随机种子直接在各稿中。`evening.SHOTS` 分别排楼基、桥脚、船尾。`plates.py` 才读旧图用于比较，画稿本身不读旧底。`art/landmarks.jpg` 重新绘独立立面，不是三维工程图。
- [母女及外婆](family/README.md)、[母女事件](family/event.md)。两扇铺面由 `shops/{shops,counter,people}.cjs` 重建，每扇 1920×2160。左铺动态区域先无蒙版替换 `(0,1000,816,2020)`，再用合并后的透明度一次上景。右铺全幅锚 `(1920,0)`。
- `shishi/paint.cjs` 在同一 1887×1603 原画上绘昂首、低头和收口。三脚触地点约 `(807,1599) (1509,1550) (1149,1472)`；`(502,1452)` 的掌悬空。384、512、768 指输出宽度，保留比例，并非三套等边图集。`face.png` 是原稿裁面，不冒充新视角。外婆下沿为半身截面，扶门柱右缘 x=212。

```powershell
node "$h/shops/shops.cjs" "$tmp/shops"                     # 000…119
node "$h/family/event.cjs" "$tmp/pair"                    # 000…119
node "$h/family/draw.cjs" --wave "$tmp/granny"             # 000…107
node "$h/shishi/paint.cjs" --frames 0 59 "$tmp/shishi"    # 000…059
```

## 两个三维工程

```powershell
& $bl "$h/quarter/shoot.py" save all   # 可在 all 前加 CUDA；或只渲 04-bridge 等指定镜位
& $bl "$h/quarter/check.py"
& $bl "$h/beast/build.py"
& $bl "$h/beast/check.py"
& $bl "$h/beast/render.py" stills
& $bl "$h/beast/render.py" clip        # 需要可用的 Workbench 后台图形上下文和 FFmpeg
& $bl "$h/beast/render.py" alpha 238 238 "$tmp/contact"
& $bl "$h/reel/rouge.py" "$tmp/track" CUDA              # 无 NVIDIA 设备时改为 CPU
& $bl "$h/reel/rouge.py" "$tmp/tall" CUDA --portrait   # 复拍，1 帧 1080×1920
python "$h/plates.py" "$tmp/track"
```

街区从 `../space/ferry.blend` 只读取材，不外链。`quarter/shots.py` 是相机和路线权威表。画面调整后先 `save` 再查通行、孔洞、视线与相机；`draft` 只用于预审。模型 `beast.blend` 为可编辑的蒙皮动作底稿，`rig.py`（目标、姿势与节拍）、`sculpt.py`（头身和四肢）、`build.py`（装配与机位）。`render.py` 的 90–359 是灰模时钟；上色分镜取 144–305。`rouge.py` 通过只读加载另建云纹 UV、灯与雪地，默认 20 采样、AgX，不回写灰模。命令末尾可给帧号列表只渲指定帧。监测脚底与预选非相邻件不是全身布料碰撞求解。切换 IK/FK 前需匹配姿势。

## 18 秒横竖试剪

[横片](reel/landscape.mp4) · [竖片](reel/portrait.mp4) · [逐帧试映](index.html#film) · [独立微信工程](wechat/README.md) · [分镜时钟与审片结果](../../醒狮拜年交接/动画品质验收记录.md)。两种原声试剪随库，网页半速读同一文件。高码率母版和 15 fps 半速静音副本只在本地交接目录，避免四份重复媒体入库。

在上面四套角色序列和 `track`、`tall` 都完成后，**先结束渲染再校验，关闭占用目标影片的播放器**。同一 `$tmp` 下保留 `clean`、`track`、`tall`、`gate`、`gate-v`、`shops`、`pair`、`granny` 和 `shishi`，不得混用两版序列。`rouge.py` 随镜输出 `catch.csv`；仅旧帧没有投影表时才需两条 `MARKS` 命令。

```powershell
$env:PINGAN_FRAMES=$tmp
& $bl -X utf8 "$h/threshold/gate.py"  # 需 CUDA；两组各 30 帧
python "$h/threshold/check.py"
& $bl -X utf8 "$h/reel/rouge.py" "$tmp/track" MARKS
& $bl -X utf8 "$h/reel/rouge.py" "$tmp/tall" MARKS --portrait
python "$h/reel/stage.py" "$tmp"       # 分开绘 A、V、C 无演员底片
$d='醒狮拜年交接'
python "$h/reel/cut.py" "$tmp" landscape "$d"
python "$h/reel/cut.py" "$tmp" portrait "$d"
python "$h/reel/proof.py"              # 只用库内试剪重建 story.jpg 和 contact.jpg
python "$h/reel/proof.py" "$d" "$tmp"   # 另需本机旧片、横竖母版及半速副本；见下
node "$h/check.cjs"                    # 离线切图、换幅、步进和缺片重试
node "$h/check.cjs" --screen           # 依次原速及半速完整播放，不与其它播放任务并行
node "$h/gift/check.cjs" --shots        # 拆礼、改信、回礼、下载、实片六格与丢片回退
node "$h/wechat/check.cjs" --native     # 依赖 WECHAT_DEVTOOLS_CLI；重建试映资源，不登录
```

`cut.py` 在输出目录后追加帧号（如 `334 339`）只出该画幅子目录中的 PNG，帧号从 0 算。正常构建由原生 RGB 帧流生成 BT.709 / H.264 母版，三维镜 F240–431 轻降噪，母版转随库试剪及静音半速，各次成功后再替换目标。若系统占用阻止替换，关播放器，重跑对应画幅并校验，不能仅看时长。

`proof.py` 带 `$d` 时读当地 `平安镇·雪夜归狮.mp4`、两幅 `平安镇·雪夜归狮V2·横/竖.mp4` 及对应 `·半速静音.mp4`。重建 [跨版对照](reel/match.jpg)，核六片画序及 AAC 声点。再带 `$tmp` 时从合成原像素重建 [压缩对照](reel/detail.png)；如另存有 `$tmp/firstcut/{landscape,portrait}.mp4` 才重出 [两剪对照](reel/revision.jpg)。历史初剪只留本机，不是重建当前版的输入。

## 西院试镜 · 灯下那一步

[横竖切镜](index.html#answer) · [四条片和重建步骤](threshold/README.md) · [三代人物](index.html#people) · [母亲](mother/README.md) · [外婆与招手近景](grandmother/README.md)。承接下节的桥头回望，直接从两份模型与人物源稿重建；不需要旧片中间帧。望门版 F331 后切反打，迎光版全程反打。两版从骨架 306 起，不是全片时间码，也没写回 18 秒试剪。

## 桥西回望 · 可逆的候选镜头

[画册试镜](index.html#listen) · [朱墨与三维](reel/carmine.jpg) · [原窗景与街区](reel/west.jpg) · [狮头同灯对照](facepass/README.md) · [女孩 B 六向](turn/README.md)。本节只读两个 `.blend`，不改 18 秒试剪、收礼页或微信样机。以下目录均为新建的中间目录，需在同一版本下生成；不要拿旧底片混用。`$bl` 需 CUDA 和 Workbench 图形上下文，`python` 指前述普通 Python。已有试剪原底 `track` / `tall` 时略过前两行。

```powershell
& $bl "$h/reel/rouge.py" "$tmp/track" CUDA 185 238 285 301 305
& $bl "$h/reel/rouge.py" "$tmp/tall" CUDA --portrait 185 238 285 305
& $bl "$h/reel/footing.py"                   # 不渲图，验半格支撑、尾带及门标
& $bl "$h/reel/west.py" "$tmp/west" 185 238
& $bl "$h/reel/west.py" "$tmp/west" --sixty  # 261、261.5…305.5，90 张
& $bl "$h/reel/west.py" "$tmp/west-v" --portrait 185 238 261 285 301 305
& $bl "$h/reel/separate.py" "$tmp/plates"
& $bl "$h/reel/separate.py" "$tmp/plates-v" --portrait
python "$h/reel/carmine.py" "$tmp/west" "$tmp/plates" "$tmp/print"
python "$h/reel/carmine.py" "$tmp/west-v" "$tmp/plates-v" "$tmp/print-v"
python "$h/reel/listen.py" "$tmp/track" "$tmp/tall" "$tmp/west" "$tmp/west-v" "$tmp/print" "$tmp/print-v"
node "$h/check.cjs"
```

`west.py` 按三维街区的铺路石顶定位，继承原相机与脚步，重做披被、球面、颊花、末段收颌和尾尖。桥头三维横片从同一批时间采样分出 30 / 60 fps；`separate.py` 按同一骨架再出材质分色，`carmine.py` 在原生大小套固定色阶与轮廓。朱墨版只做整格 30 fps；竖镜只做六个时点，不是竖版连续片。`listen.py` 核对相机投影、全帧回读，生成视频与看板。命令末尾可另给本地第五次试拍目录，重建 [落掌与收口](reel/refit.jpg)；[睫线细修](reel/lashes.png) 是另存的原片、首版与当前版历史裁片（骨架 298、301、305，左上 795,306，420×315）。历史中间帧不入库，不影响新镜头重建。
