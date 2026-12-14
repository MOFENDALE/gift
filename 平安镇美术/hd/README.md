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
