# 金绣两姿试衣 · V4.8

[趴卧 A](../art/rest-A.png) · [B](../art/rest-B.png) · [C](../art/rest-C.png) · [卸装](../art/rest-off.png)

[站立 A](../art/stand-A.png) · [B](../art/stand-B.png) · [C](../art/stand-C.png) · [卸装](../art/stand-off.png)

八张暖纸原画均为 2160 × 1620。斜前趴卧取 [V4.7 向你走来](../../v47/home.mp4) F052，站立取 F205。卸装沿用 [fitting.py](../../v47/fitting.py) 的同姿短绒和足点，头饰不卸。

[动态 A](../rest-A.mp4) · [动态 B](../rest-B.mp4) · [动态 C](../rest-C.mp4)

三片均为原机位 F000–119，1920 × 1080，30 fps，4 秒。F000–052 看呼吸时的卧腹、白绒与系点。F076–090 看抬颏后披片与前肘。F119 远掌正在收起，沿用原段落的截点，不做循环。

- [投影](draw.py) 取 [三款衣片](../stitch.py) 原色与独立透明度，通过 [原披面](../../v47/robe.py) 的肩、髋、呼吸和三帧滞后坐标采样。每次更改衣片后用新进程重建。
- A 的多瓣下摆短于 C，露出更多朱红腹绒。两款顶沿藏在原波浪金边下，靠近上层的针脚和折回腹底处压暗。B 的窄袢用两枚小金钉固定，保留盘花扣与完整钱心，底尖沿两姿各自的腹弧转到背面。低头时须缘会靠近右钉。
- 微调近前袖根弧线，后膝补暗衬，收去母版白绒下方带入的纸色。衣料投影和压地弧只为上述镜位拟合。用到侧身、翻身或后续迈步要另核遮挡。

## 离线复建

在仓库根目录沿用 [V4.7 环境](../../v47/README.md)。输出到工作盘空目录。每次只烘一款，编码沿用 [film.encode](../../v45/film.py) 的 H.264、CRF 14、GOP 15、无 B 帧。

```powershell
. E:/礼临时工作区/V45/start.ps1
$book = (Resolve-Path '平安镇美术/book').Path
$v = "$book/v48"
$out = "E:/礼临时工作区/V48/dress/rebuild"
New-Item -ItemType Directory -Force $out | Out-Null
$env:TEMP = $env:TMP = $out
$env:PYTHONPATH = "$v;$book/v47;$book/v46;$env:PYTHONPATH"
& $py -B "$v/dress/draw.py" $out art A B C
& $py -B "$v/dress/check.py" $out
```

只核验正式输出时跳过制作，改用 `& $py -B "$v/dress/check.py" $v`。[检查](check.py) 比对八张原画与源码，全解三片，核时间戳、帧型、脸与后掌同帧差、接地位置。在 F000、052、090、119 重绘腹窗，比较新旧片与新图的差距。金线在手机上的辨识度和穿戴偏好留待观者判断。
