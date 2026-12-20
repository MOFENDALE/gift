# 金绣翻身 · V4.8

[旧片](../../v47/05.mp4)和三条新片采用同一机位和时间轴。每条 165 格，30 fps，5.5 秒。1920×1080，H.264，CRF 14，GOP 15，无 B 帧，无声。

| 动作 | 卸衣 | [A · 多瓣叠片](../roll-A.mp4) | [B · 窄绳肚兜](../roll-B.mp4) | [C · 侧襟连兜](../roll-C.mp4) |
| --- | --- | --- | --- | --- |
| F000 侧卧 | [红绒](../art/flank-off.png) | [A](../art/flank-A.png) | [B](../art/flank-B.png) | [C](../art/flank-C.png) |
| F070 翻腹 | [红绒](../art/mid-off.png) | [A](../art/mid-A.png) | [B](../art/mid-B.png) | [C](../art/mid-C.png) |
| F164 仰卧 | [红绒](../art/up-off.png) | [A](../art/up-A.png) | [B](../art/up-B.png) | [C](../art/up-C.png) |

画稿以 2880×2160 暖纸绘制，缩至 2160×1620 RGB。三姿的视角和关节与片内同帧一致，画纸比影片多留上下边。

[翻身](turn48.py)沿用 [V4.7](../../v47/roll/turn.py) 的红腹底色及 [V4.5](../../v45/roll/roll.py) 的头、尾与起势。重新画出弧形背线、下腹落地的短毛和压影。肩先翻，髋随后。共用[衣片](../stitch.py)按胸腹曲面取样，A、C 的顶沿压进白毛内，B 的绳端扣在两侧滚边上。侧卧时 B 的下尖卷入腹底，仰卧松开，露出钱纹和两个凹边。卸衣图跳过披面与衣片，保留红色短绒。

[四肢](limbs.py)沿旧运动稿的各自局部坐标重画轮廓和受光。审看 F060–067 前臂经过下颏，F069–086 近后掌由侧面翻向镜头，三枚趾垫随脚踝展开。对照 F070 与 F164，膝盖和手腕依次让出衣片。该投影只适用于此镜。

## 复建与检查

从仓根运行 PowerShell。环境沿用 V4.5 的 Python、NumPy、OpenCV、SciPy、Pillow 和 FFmpeg。保留 V4.4 至 V4.7 源目录。一次只渲一片。默认先出 12 图，再依次出 B、A、C。可在输出目录参数后另指定单个版本，如 `B`。

```powershell
. E:/礼临时工作区/V45/start.ps1
$env:TEMP = $env:TMP = 'E:/礼临时工作区/V48/roll'
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null
$book = (Resolve-Path '平安镇美术/book').Path
$env:PYTHONPATH = "$book/v48;$book/v47;$book/v46;$env:PYTHONPATH"
$out = "$env:TEMP/rebuild"
& $py -B "$book/v48/roll/turn48.py" $out
& $py -B "$book/v48/roll/verify.py" $out
```

[检查脚本](verify.py)也可直接以 `"$book/v48"` 作输入，或追加 `art`、`A`、`B`、`C` 做分项验证。核对 12 图重绘一致、穿脱差异范围、叠片长度、三片逐帧解码和帧型时间戳、四边留白、前掌与下颏的遮挡、末帧的掌垫与三枚趾垫。每片另抽七格核对原稿和刺绣局部。
