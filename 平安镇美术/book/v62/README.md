# 平安镇 · V6.2 自然运动

**12 月 28 日侧身修订**　[左旧右新，原速与半速](portrait/side.mp4) · [右转九姿](portrait/angles.jpg) · [左转九姿](portrait/angles-left.jpg)。先看耳后和肩膀相接的地方，再看侧着身子扭头时，下巴有没有突然收成一条尖线。视频左边是 `91666a1`，小院对照页左窗仍为 V6.1。

[静静陪金绣一会儿](index.html?quiet=red) · [完整年信](index.html) · [新旧同看](review/cat.html#C/red) · [固定镜头](review/cat.html#step/red/right/36) · [曜阳左转](review/cat.html#proof/gold/turn/36)

保留整个仓库的目录关系，桌面 Edge 或 Chrome 直接打开。小院观察入口不需要命名、试选或写信。把地址中的 red 换成 black、gold、white、jade、pink 即可分别看玄雷、曜阳、霜雪、青岚、桃夭。此页保留手势，关闭声音、题签与操作栏。系统若设置“减少动态效果”，自动行为在首姿停住，轻点唤起。

## 从动作看

- 不碰画面，留意垫上落点。蝶飞近时先看向它，可能只目送，也可能跟出几步。停下后再趴卧，垫子和镜头不移动。试养、小院两处都可试。日常选路有随机性，固定动作对照只用于复看指定的片段。
- 正看向另一侧时碰头顶，盯住眼内的光，再看颈部和脚。眼帘合上、前掌擦过脸和两套眼眶交接时，给原画让位。完整回身需要先收掌。在垫上看它刚想撑起胸时摸一下，应该能先把前爪摊回去，再蹭手，不必站起来。
- 查看[左右对照](review/cat.html#step/red/turn/35)和[原画、压片、小院同帧](review/cat.html#proof/gold/turn/36)。先用原速，再查 ½、¼ 和逐格。放大看 F035–036 的眉睫、F041–042 的颏须，再回到小屏。旧新两版共用时钟，较短段抵达末姿后等候。放大镜是审片工具，不会改变产品机位。

## 制作分工与边界

[转面设定和复建方法](portrait/README.md) · [左九姿](portrait/angles-left.jpg) · [右九姿](portrait/angles.jpg) · [旧笔和新笔同姿](portrait/turn.jpg) · [实页对照说明](review/README.md)

[实拍观察](../../../醒狮拜年交接/V6.2自然运动观察.md)中，幼兽移动视线和提髋之间还有改变主意的余地。对应 [撑起又伏](rest/hesitation.py) 的眼、耳、下巴、肘和尾尖分拍，前掌着地后才选择继续支撑或摊回。F021 和 F050 留有手势回正。动作片首末以趴姿衔接。

[地面足谱](steps/README.md)保存脚印、换重与关节顺序。[生产入口](shoot.py)用双底原画还原透明度，头、披面、腰腹和尾部各走自己的姿态，再由同一份无损母稿给六款上色。原地转身不让摄影机追脚。慢步和快步的 96 个工作坐标在动作结束时交给下一镜，范围为中心左右各 96。保留 V5.8 的纵深远行原件，本轮小院不排入这串必须完整走完才能返回的长动作。

[行为选择](mind.js)维护每次挂载的兴趣、体力、与人亲近程度、位置和刚做过的事。预读只用副本，画面切过去才接收其状态。转向前有停看，动作完成后能继续坐、侧卧或趴伏。用预制片承担四掌受力、被毛遮挡与复杂翻身，用[播放器](yard.js)的透明绘层承担即时目光、蝶和挂饰。以视频实际报告的帧号取三槽和眼位。身体的转头、贴手和复杂动作仍受可接姿态限制，不能连续求解任意位置的手指和脚步。原有拜年、收礼演出与收藏场景继续用 V6.1 播放器。

六款共享脚印与头部结构，沿用各自的眉冠、衣纹、色板和日常动作。玄雷在[须毛画笔](beard.py)单独收住口鼻下方串入的暖白。左转刚开始时，远近眼的上色范围过去会随方向对调。现在从同一张原画提取正面虹膜色差，转到约 13.5° 时完全交给侧向笔。桃夭两侧颊花也从正面同一个锚点转出。用 `steps/check.py --ink` 检查六款正脸在转左、转右和收步时能否重合，未经编码的脸窗最大通道差不大于 5。

趴下后会记得前两个动作。若 90 秒内刚用相同的两步引出一次打盹，再次遇上同样情形，会另选接下来的动作。主动起身和手势回应不受此限制。保留 V5.8 的 135°、180° 设定。休息时的耳、颏、肘、尾有各自的时序，[实时目光](gaze/README.md)可以独立改变。耳朵与颈部仍依赖动作原画，无法随手指逐格任意转头。

## 复建与检查

仓库根目录运行。使用本机 Python，依赖 NumPy、OpenCV、SciPy、PyAV、Pillow 和原画画笔环境。浏览器脚本使用 Playwright 和已安装的 Edge。库外目录必须独立，先查空间。14 条金绣母稿合计约 1.60 GiB，另留复建、编码和核图空间。重画后不要跨版本复用母稿。

```powershell
$v = "平安镇美术/book/v62"
$u = "E:/礼临时工作区/V62/rebuild"
Get-PSDrive C,E
New-Item -ItemType Directory -Force -Path $u
$env:TEMP = $env:TMP = $u
python -B "$v/shoot.py" --tracks
python -B "$v/shoot.py" --scratch "$u/raw" --cast red meet home turn right square center glanceL glanceR walk passby run dash halt brake
python -B "$v/shoot.py" --scratch "$u/raw" --reuse --cast other meet home turn right square center glanceL glanceR walk passby run dash halt brake
python -B "$v/steps/check.py" --ink
python -B "$v/portrait/check.py" --films
python -B "$v/rest/hesitation.py"
python -B "$v/rest/colours.py"
python -B "$v/gaze/build.py" --check
node "$v/gaze/check.cjs"
node "$v/test.cjs" --files
node "$v/qa/check.cjs"
node "$v/qa/product.cjs" 390 320 430 1366
node "$v/review/cat.cjs" 320 390 1366
$env:V61_SHOTS = "$u/quiet"
node "$v/qa/life.cjs" 390
```

前三条 shoot 命令会更新正式路径的表、影片和原画。保留原件和提交记录，确认金绣后才扩色。要重新生成趴伏三段，按顺序用两个 rest 脚本分别加 `--out "$u/rest"`，先金绣、再五色，核对后收片。眼神离线自检还用到 @napi-rs/canvas。三分钟截图每 3 秒记一次动作和实际页面，截图测试与[纯计时](qa/ground.md)分开跑，不能用截图间隔估算帧率。
