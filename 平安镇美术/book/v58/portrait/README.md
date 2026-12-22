# 金绣转面

入口为 [head58.face(img, p)](../head58.py)。[舞台](../stage.py) 接收 1280 × 720 布局坐标，按实际画布宽度绘制。先载入 [driver](../driver.py) 或 [drive](../drive.py)，以便从原版本读取画笔和原画。头心、倾角、视线、耳动和左右朝向均来自原动作谱。

## 侧前与斜后

- 正面至纯侧沿用 [V5.6](../../v56/head56.py)。仅在 `p.t == 0`、`p.yaw < 2`、`1.51 < p.face[2] < 1.855`、睁眼且未咬信时，[angle.py](angle.py) 在原头稿上分区重画转侧。远耳收进冠后，眉弧和虹膜随眼裂收窄，鼻珠、须峰、舌根和齿弧分时绕向近侧。纯侧沿用原接点。
- 从纯侧到正背，[parts.py](parts.py) 拆取 [V5.2 后脑和耳背](../../v52/behind/mane.py)，另取侧稿金箍和耳钱。头旋展开时将侧脸按额、眶、鼻、须、颏分别收进轮廓，近耳转出耳背，钱环转到边缘。正背下缘交给 [后身](../back58.py) 遮挡。
- 本次近侧增补按零基帧影响 turn、right 的 F036–043，square、center、seek 的 F010–016，brake、halt 的 F012–018。七段合计 51 格。away、back、lantern 不进此分支。

## 复建与检查

从仓根用本机现有的 Python 和 FFmpeg 环境运行。输出只写库外，单线程生成局部对照，无需重烘主片。

```powershell
. 'E:/礼临时工作区/V44/start.ps1'
$u = 'E:/礼临时工作区/V58/portrait'
New-Item -ItemType Directory -Force -Path $u | Out-Null
$env:TEMP = $env:TMP = $u
$env:PYTHONPATH = "E:/礼临时工作区/V50/lib;$env:PYTHONPATH"
Set-Location '平安镇美术/book/v58'
& $py -B -m portrait.check $u
```

[check.py](check.py) 不带输出参数时只验 36 姿，含暖纸、黑白底剪影、边界、角尖高度、正背占幅与沿用区逐像素比对。给出库外目录将另存 `36.jpg` 和 `angle.mp4`，并解码核帧数。视频按七段实际谱取头向 1.37–1.97，左为 V5.6 画笔，右为本次画笔，固定头心、保留倾角、按 15 fps 半速看局部。画左方向只在取窗后翻回，灯光和身体遮挡仍需在合成片检查。

本次局部片共 95 格，其中 51 格与原画笔有差异。复看时先看 turn、right F038→039 远眼、鼻珠和嘴的相对位置，再看 F035→036 切入手绘须梢与 F041→042 露出侧齿。前者须毛分束变简，后者齿线厚度仍有笔触差异。剪影和沿用区的一致性只能验证几何与接点，审美以实际合片为准。
