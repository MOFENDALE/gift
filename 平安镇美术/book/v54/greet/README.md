# 金绣向收信人行礼

[动作谱](../greet.py) 共 300 格，30 fps，10 秒。站在稍远处的金绣听见人来，眼先找人，走近、站稳、行一礼。抬头时先和人对望，随后才闭眼笑。最后收回 01 站姿，给读信人留一段安静时间。

## 动作和观察窗

| 片内帧 | 看哪里 |
| --- | --- |
| F000–030 | 耳先抬，F007 视线从画右下收回，F015 短眨，F018 抬头。换重后才迈步。 |
| F031–112 | 远后、远前、近后、近前两轮落掌，第一轮落在 F045、055、064、075，第二轮 F083、094、102、112。远前掌多送一点，末步近前掌低提轻落。 |
| F113–140 | 前掌停稳后肩仍下沉，头迟两格停。F117 短眨，F134 亮首，先让收信人看清目光。 |
| F141–189 | 胸口前送，后胯收低。肩髋在 F167 最低，颏和额镜在 F169 到低点，停一拍，后躯先撑起。低首 F165–174 用普通合睑，F186 已复眼。 |
| F190–231 | F198 抬头展口，尾梢比根部晚到。F211–231 用答礼表情，F217–224 合笑。 |
| F232–299 | 头回中，呼吸、轻眨、耳动错开。F299 接常驻 F000。 |

节奏参考[南狮观察里的鞋尖与头部](../../../../醒狮拜年交接/V4.0南狮与绘本表演观察.md)。试排时复看《佛山醒狮十八式》先导片 F2314–2330 的落脚与狮头下沉。这里将停步、行礼、回望分开，只给这封年信安排一次致礼。

## 坐标约定

在 v54 中调用 `from greet import pose, anchor`。帧号从零开始，`pose(f)` 返回带 [V5.3 常驻字段](../../v53/life.py) 的独立姿态，始终用 `p.f=0` 和 01 斜前脸。眉睫由 [eyes.py](../eyes.py) 读取 `p.mood`、`p.lid`；[披面和四掌](../../v53/body53.py) 读取 `p.hem`、`p.feet`，尾部五个控制点迟 0、1、2、3、5 格。

- [合片器](../produce.py) 先画角色和脚影，再绕工作框中心 (640, 360) 乘 `p.scale`。F000 比例 0.84，F112 起为 1。最终脚线与常驻相同，四掌各有远近，近前掌底 y643。
- 足谱先定屏幕上的支撑位置。落地期间锁住该点，反推每一格缩放前的掌轴，避免画面放大时趾底滑走。腾空时 `p.feet[i][0]` 是已抬起的掌底点，`p.ground[i]` 是未抬起的地面 y，两者均为缩放前坐标。`p.feet[i][1]` 控制折腕与影子，值为零才接地。
- `anchor(p)` 返回画左耳钱下的梅扣中心 x、y 和相对竖直向下的顺时针角度。位置已换算到最终 1280×720 画面，直接写入轨迹。末格为 `[517, 366, 9]`。前端绘带与文案另行合成。

## 复核

沿用 [V5.3 的绘制环境](../../v53/README.md)，在仓库根目录执行。第一条 Python 命令检查全谱落掌次序、承重、缩放后足轴、尾幅与回常驻的字段。下面的短脚本可选择另做 640 宽白底预演，输出到临时目录，不改正式片与轨迹。

```powershell
. E:/礼临时工作区/V44/start.ps1
$env:PYTHONPATH = 'E:/礼临时工作区/V50/lib;' + $env:PYTHONPATH
$z = '平安镇美术/book/v54'
$env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force E:/礼临时工作区/V54/greet).FullName
& $py -B "$z/greet.py"
@"
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, sys.argv[1])
import eyes, greet, produce

def draw(p):
    return produce.layer(p, 640, 255, eyes.face)

last = draw(greet.pose(299))
np.testing.assert_array_equal(last, draw(produce.pose("idle", 0)))
with produce.encoder(Path(sys.argv[2]), width=640) as proc:
    for f in range(greet.COUNT):
        proc.stdin.write(memoryview(draw(greet.pose(f))))
if proc.returncode:
    raise SystemExit(proc.returncode)
"@ | & $py -B - $z "$env:TEMP/preview.mp4"
```

自检的 1093 次承重采样指每帧各脚的落地计数。连续承重轴的误差小于 1e−9 工作像素；轮廓抗锯齿仍会随大小和关节角度改变。640 宽试片里 F169 的颏绒已高于近前掌底，低头时远前掌会被须绒部分遮住。正式母版、透明片和前端挂带仍需同窗看。
