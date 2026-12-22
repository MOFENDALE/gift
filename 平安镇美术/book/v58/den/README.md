# 金绣小憩 · 十段

[动作谱与画法](../rest58.py) 以 1280 × 720 为画布，帧号从 0 起，每秒 30 帧。十段共 906 帧，单播时长合计 30.2 秒。首末帧保留给状态切换。

| 动作 | 帧数 | 起止姿势 | 审看位置 |
|---|---:|---|---|
| [settle](../hd/settle.mp4) | 96 | stand → down | 远掌先送，F045 近掌定，F051 胸降，F073 后掌收齐，F077 下颏压绒 |
| [rise](../hd/rise.mp4) | 78 | down → stand | F005 先抬眼，腕撑开后胸起，F049 后腿跟进，F059 收近掌 |
| [sit](../hd/sit.mp4) | 66 | stand → sit | F022 近后掌落，F024 远后掌再起，F047 臀沉后回弹 |
| [up](../hd/up.mp4) | 54 | sit → stand | 前移换重，F024 下颏先送，F040 后脚补稳 |
| [stretch](../hd/stretch.mp4) | 126 | down → stand | F017–037 前探，F057 臀高肩低，F069 起轮流补步 |
| [wash](../hd/wash.mp4) | 132 | sit → sit | F040 趾抵唇，F059–071、F085–098 两度擦过眼角，F118 放下 |
| [yawn](../hd/yawn.mp4) | 105 | down → down | F056 仰面张口，F078 合口后颏绒回落 |
| [nuzzle](../hd/nuzzle.mp4) | 84 | down → down | F030 向内倚近掌，F039 贴颊，F061 顺掌蹭回 |
| [stroke](../hd/stroke.mp4) | 90 | down → down | 受抚后耳根放松，F023、F056 两次顺势压低，F073 重开眼 |
| [peek](../hd/peek.mp4) | 75 | down → down | F008 先抬瞳，F030 偏头张望，F039 换视线 |

## 衔接与画层

从 v58 导入 `rest58.pose(key, f)`。用 `layer(img, p, lab=False)` 原位绘入 RGB，含接地影。`lab=True` 隐去头部，检查被面和四肢。站姿用 [driver.stand()](../driver.py)。翻身组通过 [roll58](../roll58.py) 从 down 进入侧卧并回到 down。端点直接用 `resting(state)`，保持 `p.t=0`，避免旧脚谱的滚趾时序改变静态脚型。

down 的臀、胸为 (400,505)、(674,509)，头心 (754,438)，顺时针 4°。远后、远前、近后、近前掌分别落在 (523,604)、(920,602)、(418,635)、(655,643)。头部沿用斜前原画。卧时从黑白两底取出头的覆盖率，仅重采样下颏绒。其余部位保留原画。拂脸时肘和转腕分开走弧，上臂在颏后，前臂与掌背在颊前。需要同时查看耳下饰物时，重点看两次掌背与耳侧交叠。

## 复建与检查

使用项目现有的 Python、NumPy、SciPy、OpenCV、Pillow 与 V56 画笔环境，FFmpeg 需含 libx264、libvpx-vp9。下面从仓库根运行，每次只开一个编码任务。正式文件用 [统一烘片脚本](../bake.py) 的默认 LAB 集合，高清 1280 × 720 与透明 960 × 540 各十条，另有 768 × 432 拆身五条，共 498 帧。先出到独立目录，避免覆盖同组锁片。

```powershell
. E:/礼临时工作区/V44/start.ps1
$env:PYTHONPATH = "E:/礼临时工作区/V50/lib;$env:PYTHONPATH"
$q = 'E:/礼临时工作区/V58/den'
New-Item -ItemType Directory -Force -Path $q | Out-Null
$env:TEMP = $env:TMP = $q
$env:MASTER = '1280'
Set-Location -LiteralPath '平安镇美术/book/v58'
& $py -B -m den.check
& $py -B bake.py "$q/out" settle rise sit up stretch wash yawn nuzzle stroke peek
& $py -B -m den.check --film "$q/out"
```

[自检](check.py) 可在末尾追加动作名，已收片用 `--film .`。动作检查覆盖至少两掌支撑、连续支撑轴位置、拂脸掌位和闭眼、三姿首末画面与站姿衔接。片检全解帧数与画幅，核对帧率、透明层四边和主体面积，并将高清首、中、末帧与原画同窗比对。成片有损，接点逐像素比较用编码前的画面。原速、半速与真机观感需另看。
