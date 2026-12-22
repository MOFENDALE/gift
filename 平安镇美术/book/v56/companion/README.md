# 常驻同掌回接

演出末帧 F599 退去年信后，角色接 [短首段和常驻](../stage.js)。四脚轴和头心在 V5.4 已与演出对齐，换镜时的差别主要来自掌形、腕绒、披面和脚影。沿用 [V5.4 表演谱与透明合成](../../v54/produce.py)，改为 [本轮四肢](../body56.py) 和演出末姿的披面投影。保留原斜脸、眉睫、呼吸、耳朵、尾焰以及各段的下摆错时。

[脚本](../companion.py) 从 [动作谱](../score.py) 取末帧的朝向、承重、四脚相位和下摆基准，把原下摆起伏叠在这个基准上。常驻始终四掌承重，`t=0` 用来避开演出的起落脚时序。掌心阴影和腹下投影按 [演出](../festival.py) 的地面位置画。原梅扣和回正索引在临时目录复建，并与 [现用轨迹](../../v54/tracks.js) 比对，网页可以继续沿用同一份轨迹。

## 输出与接点

| WebM | 帧数 | 切换 |
| --- | ---: | --- |
| idle | 900 | F899 接 F000，另存首帧 idle.webp |
| intro | 90 | 与 idle 共用 F000–089 的 RGBA，接 idle F090 |
| bridge | 203 | 29 组独立七帧回正，接触发动作 |
| tap | 75 | 轻点回应 |
| pet | 90 | 持续抚摸循环 F024–059，F060 与 F024 同姿 |
| release | 77 | 11 组七帧松手，组尾同 pet F069，接 F070 |
| gift | 120 | 初收梅带 |
| return | 75 | 再次回赠 |

## 复建和验证

沿用 V5.4 的 Python、OpenCV、NumPy、SciPy、Pillow、绘图及 FFmpeg 环境。FFmpeg 要带 libvpx-vp9。由仓根运行，工作目录可替换。无路径参数的检查不输出视频。

~~~powershell
. E:/礼临时工作区/V44/start.ps1
$env:PYTHONPATH = 'E:/礼临时工作区/V50/lib;' + $env:PYTHONPATH
$z = '平安镇美术/book/v56'
$q = (New-Item -ItemType Directory -Force 'E:/礼临时工作区/V56/companion').FullName
$env:TEMP = $env:TMP = $q
& $py -B "$z/companion/check.py"
& $py -B "$z/companion.py" "$q/mobile"
& $py -B "$z/companion/check.py" "$q/mobile"
~~~

只需重制个别片时，在输出目录后追加片名，例如 `idle bridge`。intro 与封面随 idle 生成。输出目录就是放置 WebM 的目录，不会再生成一层 mobile。脚本不会改写演出、声轨、轨迹或网页。

工作层在 1920×1080 黑白底各渲一次，经预乘色缩小后输出 960×540、30 fps 无声 VP9 透明片。bridge 和 release 每 7 帧一组，其余片关键帧间隔 15。前后段同位应看编码前双底，VP9 与 WebP 都允许有损偏差。

[检查](check.py) 核对全谱帧数、支撑轴、回正和松手组尾、抚摸循环，以及 F599 去信与 idle F000 的黑白底逐像素相等。指定成片目录后，另用 libvpx 解完每帧，核对透明背景、投影与实色区域，回贴暖纸比对封面和各片首中末帧的腕趾窗，通道均差须小于 9。看动态时重点看前腕白绒、后趾与脚影，另看抚摸松手后肩胸回升和尾梢迟收。
