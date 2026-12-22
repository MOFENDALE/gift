# 金绣 · 背向换步与追尾回站

## 分层

[back58.py](../back58.py) 的 `back(img, p, head)` 在 1280 × 720 本地坐标中绘制。镜头位移、远近缩放、负向翻面、地影与头部回调由 [stage.py](../stage.py) 统一控制。去头片使用同一身体和空回调。

- 纯侧面直接复用 `stage.front`。从侧转到背，先沿髋转动尾杆与尾梢，再以四脚各自的支点绘制腕绒、袖褶和脚跟。正背不交换足号。
- 斜后仍露出侧身云纹，背披从髋侧展开，带弧的绒领压住后脑下缘。上、中、下三层披面与柔腹分笔绘制，团花与卷云复用 [V5.2 背纹](../../v52/behind/mantle.py) 的路径。转到正背时看画左尾梢与两只后掌的净隙。
- [drive.py](../drive.py) 提供 `away`、`back`、`lantern` 的位姿与足谱。三镜经同一投影验支撑，不能把本地坐标的变化直接算作滑步。

## 追尾

[hunt58.py](../hunt58.py) 提供 `clips`、`pose("chase", f)` 和 `layer(img, p, lab=False)`。全片 252 格，30 fps，共 8.4 秒。零基时码。

| 帧 | 审看重点 |
| --- | --- |
| 000–161 | 沿用 [V5.4](../../v54/produce.py) 追尾的身体、四足、眼耳与头向，改接 [V5.6 足掌](../../v56/body56.py) 与 V5.8 的趾压。F058–124 尾巴越过后腿，藏在近前掌之后。 |
| 094–110 | 高侧耳尖在原轨迹顶峰会碰到画边。头心向下收一段正弦平方弧，F102 最大 18 个本地单位，保持腾空、落掌和视线。 |
| 161–178 | 先移眼、回头，再由骨盆引步。尾杆从 F161 的实曲线接出，梢端比尾根迟四格。 |
| 171–226 | 近后与远前先退，远后与近前跟上，重复一轮。四脚各走独立弧线，每格至少两脚着地。 |
| 227–251 | 收重、眨眼，耳与尾端收势，回到站姿。 |

## 复建与检查

从仓库根运行 PowerShell，沿用已装好 NumPy、SciPy、Pillow、OpenCV 与 FFmpeg 的制片环境。透明通道验证需要 FFmpeg 的 libvpx-vp9 解码器。旧版源码和画稿保留原相对位置，[driver.py](../driver.py) 装入依赖。输出使用独立目录，避免覆盖工作中的母版。

```powershell
. E:/礼临时工作区/V44/start.ps1
$u = 'E:/礼临时工作区/V58/behind'
New-Item -ItemType Directory -Force -Path $u | Out-Null
$env:TEMP = $env:TMP = $u
$env:PYTHONPATH = "E:/礼临时工作区/V50/lib;$env:PYTHONPATH"
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = '1'
Set-Location '平安镇美术/book/v58'
& $py -B behind/check.py
& $py -B bake.py "$u/out" chase
& $py -B behind/check.py --out "$u/out"
```

如需复建三条背向镜头，单独串行运行 `& $py -B bake.py "$u/out" away back lantern`。由 [bake.py](../bake.py) 统一写入 hd、mobile、lab。追尾两版对照可在相同目录运行下列命令，左为 V5.4，右为 V5.8。左窗播至 F161 后保留末姿。

```powershell
& $env:FFMPEG -v error -y -threads 1 -i ../v54/chase.mp4 -threads 1 -i "$u/out/hd/chase.mp4" -filter_complex_threads 1 -filter_complex "[0:v]scale=640:360,tpad=stop_mode=clone:stop=90[a];[1:v]scale=640:360[b];[a][b]hstack=shortest=1" -an -c:v libx264 -threads 1 -crf 16 -pix_fmt yuv420p "$u/compare.mp4"
```

[自检](check.py) 逐格核足点、相位、追尾原谱和回撤支撑，以 512 宽对照含头及去头的接点，另以 512 与 1280 宽核对 V5.6 常驻首姿和追尾两端。指定 `--out` 另解三条追尾片，核帧数、首尾和透明边界。在 v58 目录执行 `& $py -B behind/check.py --out .` 可直接验库内成片。编码后的色差与投影轴误差分开检查。步态轻重、斜后绣纹收展与回望节奏仍需结合成片观看。
