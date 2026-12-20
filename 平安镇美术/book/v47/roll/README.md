# 05 · 金绣翻肚子

[穿戴片](../05.mp4) 与 [V4.5](../../v45/05.mp4) 同机位、同时间轴。1920×1080，30 fps，165 格，5.5 秒，H.264 CRF 14，GOP 15，无 B 帧，无声。视频 SHA256 前 12 位为 `B0C9A7F53931`。

| 姿势 | 穿 | 脱 |
| --- | --- | --- |
| F000 侧卧 | [flank-on](../art/flank-on.png) | [flank-off](../art/flank-off.png) |
| F164 仰卧 | [up-on](../art/up-on.png) | [up-off](../art/up-off.png) |

四图按 [V4.6 仰卧镜位](../../v46/studio.py) 在 2880×2160 画纸合成，缩至 2160×1620 RGB。头、耳、眼、尾及四掌沿用 [V4.5 分层动作](../../v45/roll/README.md)。[turn.py](turn.py) 独绘朱红短绒，F056–084 左腰收进、胯下缘压平。绣被沿肩先转，髋稍后，复用 [菱花扣与双卷侧片](../robe.py) 并使下缘再滞后一点。脱衣跳过两层服饰。看 F055–080 时注意前掌与后膝会先后遮住扣边，翻定后腹心留红。

## 复建

仓根 PowerShell，默认输出到本分项临时区。依赖 V4.4–4.6 的原目录、Python、NumPy、Pillow、SciPy、OpenCV 和带 libx264 的 FFmpeg。

```powershell
. E:/礼临时工作区/V45/start.ps1
$env:TEMP = $env:TMP = 'E:/礼临时工作区/V47/roll'
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null
$src = '平安镇美术/book/v47/roll'
$out = "$env:TEMP/rebuild"
& $py -B "$src/turn.py" $out
& $py -B "$src/verify.py" $out
```

[检查](verify.py) 重画四图，核对穿脱差异范围、视频时间戳与帧型，逐格解码查画框、前掌过颏和膝后衔接，抽六帧比对原稿。新白滚边经过旧版 F074 的取样窗，红绒检查窗随之向下移 15 像素。
