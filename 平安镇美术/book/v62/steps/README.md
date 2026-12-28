# 金绣的固定地面足谱

[steps.py](../steps.py) 沿用 [V5.8 的姿态接口](../../v58/drive.py)。用 `steps.clips[key]` 读格数、起姿和终姿，用 `steps.pose(key, f)` 取独立姿态，30 fps，首格为 F000。[shoot.py](../shoot.py) 在整段姿态上加入绒腹、尾焰和转面。

| 动作键 | 状态 | 帧数 | 看动作的时点 |
| --- | --- | ---: | --- |
| meet | stand → front | 51 | 从斜站换成正面，F016 第一对掌落地 |
| home | front → stand | 54 | F040 前掌归位，F048 后掌收住 |
| right / turn | front → right / left | 69 | F004 起转头，F008 开肩，F012 起转髋，F060 后掌收稳 |
| center / square | right / left → front | 63 | F019 近前掌先向内，F057 最后落掌 |
| glanceR / glanceL | right / left → 原侧 | 72 | 四掌留在原地，F030 扭头看人，F038 眨眼 |
| walk / passby | right / left → east / west | 54 | F015、027、036、047 依次落远后、远前、近后、近前掌，F028 回看 |
| run / dash | right / left → east / west | 33 | 远前和近后在 F014、015 接重，远后和近前在 F024、025 接重 |
| brake / halt | east / west → front | 70 | F005 沉肩，F007 压鼻，F008 髋跟上，F063 落稳 |

## 接片与足点

- 1280 × 720 工作坐标。全程 `p.scale=1`、`p.dy=0`。姿态按向右行进建立，镜头按 `p.sign` 处理左右。取落掌的画面坐标时，先用 `steps.project(p, xy)` 投影，向左再取 `x = 1280 - x`。
- `p.feet` 依次是远后、远前、近后、近前掌的 `(xy, lift)`。地上承重点锁定，空中的掌沿水平缓入缓出曲线摆到下一印。地面投影在 `p.floors`，地线纵坐标在 `p.ground`。`p.contact[i]` 两项分别控制起步抬跟和落地受压。
- 正面与两侧定姿的四掌均点都是 (640, 604.5)。转身会短暂换重。斜站沿用旧站姿，均点 (586, 619.75)，只在 meet、home 两段与正面衔接。
- 只有走、跑的 `p.dx` 从 0 走到 96。片内已经画出这段路，切到下段时由[播放器](../yard.js) 接手 [Mind62](../mind.js) 累计的位移。向右加 96，向左减 96。急停和回正保持已经走到的位置。例子为 right → walk → brake，停在 x736，再接 turn → dash → halt，回到 x640。

## 复核

在仓库根目录用项目 Python 执行 [check.py](check.py)，加 `--ink` 会另画金绣样本到内存中。两条命令均不写成片。

```powershell
$env:PYTHONPATH = 'E:/礼临时工作区/V61/lib'
$env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = '1'
$py = 'C:/Users/46572/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
& $py -B 平安镇美术/book/v62/steps/check.py
& $py -B 平安镇美术/book/v62/steps/check.py --ink
```

金绣首轮逐格核 14 段共 827 格，2,522 次单掌支撑。每格至少一前一后着地，连续承重的掌轴最大位移为 0。转身和刹停时，四掌地面投影均点横向最多偏开 13.673。

按金绣 960 × 540 透明样本中 α ≥ 96 的像素计算，换算回工作坐标并纳入容许的外部位移。左右转抽帧的尾焰侧约留 189，鼻须侧约留 99。急停 F006–008 鼻须侧约余 85，快跑 F019 冠顶约余 45。走跑末格平移 72 个样本像素后再比侧姿接点。

另看 [柔尾](../../v61/daily/silk.py) 经过[转身投影](../../v58/stage.py) 的独立图层。1280 宽黑底，取任一通道大于 4 的毛缘。右转、左转 F045 尾骨尖横坐标分别约 358、922，F055 最外绒线分别到 284、995。计入最不利的 96 偏移，尾侧仍留 188。数值针对本次金绣样板，换取景、毛缘或佩饰后需另查实际可见区域。
