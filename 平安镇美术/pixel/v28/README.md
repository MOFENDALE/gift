# 桥上遇见你 · 平安镇 V2.8

双击[本地试映](index.html)，无需服务器。先看[十二秒无声片](film/bridge.mp4)，再用[五秒核心段](film/core.mp4)、[母女近窗](film/pair.mp4)逐格查手。开场静图取 F101，点播放从 F000 开始。全部片子按 30 fps 编号；手机点「放大」后可在画面内滑动。若系统不支持 H.264，点单开影片，用本地播放器打开。**原狮 A 仍为唯一正式身份，人物和高清试稿待负责人审美确认。**

## 审片顺序

|镜头|看点|
|---|---|
|[旧新并排](film/compare.mp4) · [V2.7 原片](../v27/film/bridge.mp4)|左边 16 秒按 [15 个事件点](screen.py)重排，右边 12 秒原速。只用并排片看姿态与相互回应，判断节奏请分看两支原速片。|
|[结构稿](film/body.mp4) · [走步](film/walk.mp4) · [重心与剪影](weight.png)|18 道各 32 格。看肩胯反向与着地后的缓冲；走步为单周期跟拍，勾循环。金点是加权投影，不是真实测力。|
|[纯色](film/plain.mp4) · [脸](expressions.png) · [袖、腕、握](palm/contact.png)|F038 阿禾注意到球，057 停稳，062 腕下压，070 提握，076 晚娘收步，077 俯身。101 指向，116 回头确认；狮 108 先动耳，139 歪头，晚娘 141 才笑。|
|[桥上](film/bridge.mp4) · [原格](meeting.png)|F165–169 松手，185 换层，216 藏，239 狮耳应，241 探出，260 换回前景，281 展掌，290 起拜，319 低头，尾段母亲转回看孩子。|
|[转身](film/wave.mp4) · [十五手姿](palm/board.png) · [承重](wave/body.png)|先动眼、再转胸、跨步接重、追步。看 F075 腕过平、086 左掌露拇、094 勾指、122 曲臂收腕。|
|[应门](film/gate.mp4) · [阿婆手路](elder/wrist.png)|四指沿门棱走，F064 门停；先看清再笑，110 伸掌、119 内收，128 / 137 再请一次，最后向狮子欠身。|
|[高清三栏](film/precision.mp4) · [同景](same.png) · [采样](sampling.png)|左 A、中 B、右 C。四个连续镜段合计 402 格，片内标号为原谱，播放器从 0 计。|

## 画法与验证边界

[原作、制作过程和实拍观察](../../../醒狮拜年交接/V2.8人物动作参考.md) → 世界足印和共握 → 体积与遮挡 → 衣片原画、袖褶和手势 → 原格合景 → [独立审查与返修](../../../醒狮拜年交接/动画品质验收记录.md)。没有直接使用外部角色、画面或骨架。研究不是同一对母女的一镜到底，错拍与腕路由本片设计。

- [晚娘](mom/README.md)、[阿禾](kid/README.md)、[沈阿婆](elder/README.md)分别约 5、3.5、4.3 头身。每段按足印、服装和实际姿势调整，不是把同一条成人轨迹按身高缩放。牵手用[独立共握](palm/README.md)，[招手](wave/README.md)用另一套分阶段的转身、换撑和掌背原画。复用 V26/27 的点阵、脸和衣料；仍有曲线补间、投影解肘膝、按区重新采样、转头和袖片变换，并非每格从零手绘或全角度模型。
- [桥镜谱](encounter.cjs)调用 V27 画台：原 192 方，统一采样至 250 方，足线 (96,190) 只换算一次；场景 960×540，狮锚 (678,394)。[合成](stage.py)复用水面、船灯、门与投影；足影按每只鞋和掌的离地量画，人物进灯区才染暖色。试片编码多数原幅整数 2×，并排片和体积稿保留原幅，不能据视频尺寸称原画变细。
- [检查数据](review.json)：`stats` 依次为去重画面、连续曝光段、最长连续段 [格数,首,尾]、最小/最大实粒面积、最大相邻面积变化 [比例,帧]、无损页总字节。去重含世界位置，**不是**独立手绘张数。`jointPixels` 为两袖各自压住合握的范围；`armProjection`、`maxStep` 为母亲牵手侧两臂段及肩肘腕的投影指标；`ballContact` 是绣球与狮剪影交叠，不是三维接触力。自动检测只能定位可疑帧。

## 同源高清实验

[五姿](fine/board.png) · [眼口](fine/face.png) · [局部](fine/zoom.png) · [390 宽](fine/phone.png)。A 来自 [V2.5 O](../v25/O/)，逐粒对回 V2.1 F180、300、217、324、339。上游有分层与超采样，SS3 不是现成的 384 原格。B/C 以 2× 原格为底，用[局部定位与禁画区](fine/__init__.py)把[细格笔画](fine/stitch.py)落在对应母色里。B 补白绒、尾簇、额镜、菱扣、爪腕与布绣，C 增加耳钱、青绦和卷云等。轮廓还原为 A 的 2× alpha；眼帘、瞳与口区独立回投检查。五姿 B 有 935–979、C 有 1504–1563 个母格的 2×2 子粒不再全同，非换色放大。新姿势和新色表需重新确认套准，不能套在任意狮图上。

四段原谱 F000–134、226–315、447–542、700–780（片内起点 0、135、225、321）。三栏固定镜位，不随透明框跳。实看合帘、探爪、落地与摆尾，B 在放大时能读结面和绒束，C 金线更抢；缩至手机档收益小。`loupe.py --audit` 对 402 格 H.264 解码缩回 1536×448 与无损合成比较，每栏取含背景的 510×368 区域，RGB 平均绝对差 A/B/C 为 1.554/1.637/1.697（0–255），不等于原画无损。排除切镜，在 A 两格同色的点上统计 B/C 任一通道变化 ≥32 的像素，398 对中位 119/248.5，P95 为 502.6/750，峰值 885/1368 均在 F032。放大 F030–034 见结翼和绣线随身变位；该指标含正常纹理运动，不能证明闪烁或零闪烁。**建议 A 用于正片，B 留作近景候选，C 仅比较**。非整数显示、细线爬动和色度抽样仍须在目标屏复核。

## 播放和分片

[桌面 Chrome 实测](proof.json) · [手机排版](phone.png)。`viewports` 是 CSS 宽、DPR、导航至首帧可用的毫秒数；`timing` 为本地选片至可读、实际播放耗时、rAF 间隔中位和 P95、浏览器视频总帧/掉帧。rAF 是界面回调，不是有效姿势帧率。页面用视频实际时间更新刻度；隐藏页暂停，返回手动继续，已模拟隐藏事件。手机图是 360/390/430 宽浏览器截图，不是设备报告。

同一桥镜取母、童、合握、狮四层，按 30 格一页、6 列，母童裁空白但记录原点，狮固定全格。临时无损 WebP 全段 A/B/C 各约 10.20/12.66/13.59 MiB；每层仅持当前和下一页，跨全片求和的 RGBA 理论峰值分别 19.39/44.70/44.70 MiB。`pages` 实测 `Image.decode()` 同时读首两页（每档 8 张，顺序测试、会命中缓存），`rgbaBytes` 是解码尺寸折算，不包含背景、缓存、GPU 或视频缓冲。A 最大宽 1152；高清狮宽 2304，若目标限 2048，应先减列或切页。后续按共同时间轴、同一锚在页界切档，先加载再交接，换场释放旧页。未做微信运行时热切换；浏览器画册用视频，不用这些页。检测到本机有开发者工具 CLI，当前项目 appid 为空，无已连接的 IDE 调试会话。未做微信预览、真机功耗或长期内存验证。试片不进小程序包。

## 复建与检查

在 `平安镇美术/pixel/v28` 下，用 Python 3.12、Pillow 13、NumPy、Windows 微软雅黑/楷体、Node（可解析 sharp、@napi-rs/canvas、playwright）、本机 Chrome、FFmpeg（PATH 或 `FFMPEG`）。沿用仓库既有美术目录，不能单拷 v28 源码重建。先检查两盘空间。下列命令会覆盖同名导出，临时路径必须在仓库外，保留 Python 断言。只看作品不用运行命令。

```powershell
$u='E:/礼临时工作区/V28'
New-Item -ItemType Directory -Force $u | Out-Null
$env:TEMP=$env:TMP=$u
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
python -m kid.timing
python -m mom.body "$u/body"
python -m mom.action $u
python -m kid.export "$u/kid"
python -m kid.board
python -m kid.check "$u/kid"
python wave/body.py
python wave/act.py $u
python wave/act.py $u --check
python palm/board.py $u
python elder/body.py
python elder/render.py "$u/elder"
python elder/board.py "$u/elder"
node ../v27/lion/bake.cjs $u
node encounter.cjs $u
python fine/board.py
python fine/check.py "$u/lion/encounter" "$u/lion/garden" "$u/lion/bridge" "$u/lion/gate"
python stage.py $u core bridge plain pair body walk wave gate
python screen.py $u
python loupe.py $u
python loupe.py $u --audit
python review.py $u
node proof.cjs $u --full
```

`review.py $u --check` 不打包。普通 `node proof.cjs $u` 仅验页面与手机图；完整模式需要上一条无损页和本机 Chrome。性能文件随机器变化。最后回仓库根执行 `node 醒狮拜年小程序/tests/local.cjs`。本轮无线上图层改动。恢复 V2.7 可从 `0983735` 在仓库外另建 worktree，不强推、不覆盖当前文件。
