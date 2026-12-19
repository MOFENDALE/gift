# 05 · 翻身露肚皮

[成片](../05.mp4) 为 1920×1080、30 fps、165 格（5.5 秒），全程暖纸底 `#fff9ef`，无音轨。三幅设定来自同次合成中编码前的 RGB 画面，不是视频截帧，也不是相互淡化的全身素材。

| 零基帧 | 无损设定 | 看哪里 |
| --- | --- | --- |
| F000 | [flank](../art/flank.png) | 侧颊枕地，一条后腿被遮，先动耳、回看。 |
| F055 | [mid](../art/mid.png) | 肩先翻、前掌收，远后掌从背后探出，近膝仍未离开。 |
| F164 | [up](../art/up.png) | 四掌蜷起，高低错开，腹毛露出；停在仰卧，不接回开头。 |

## 要保留什么

**复建不读临时 `gen/`。** 保留本目录、[暖调函数](../tone.py)和下表所列库内依赖。动画直接读 `parts/` 的八块 RGBA；PNG 的 `origin` 文字块记原画左上角，别用去元数据工具压图。`source/` 还保留重切这八块所需的全部 RGB 取样窗，按原坐标存放，窗外留白。只有将来要另取窗外内容，才需要回找完整候选稿。

| 原料 | 取用部位及补画 |
| --- | --- |
| [sidely](source/sidely.png) | `arm` 是起姿上方的前臂和趾，`thigh` 是近侧屈后腿；另取红毛纹理补肩、肘与髋接合处。 |
| [proof](source/proof.png) | `kick` 是远后举腿，`sole` 是近后掌转出时的肉垫，`tail` 是尾，`curl` 是近前蜷掌，`ivory` 是腹毛。补足被挡的肘弧、清腹部杂点并加回毛旋。 |
| [mid3](source/mid3.png) | `back` 只取红背毛。**没有用这张的眼、口、脸**，也没有使用 `flank3`。 |
| [V4.1 C](../../v41/art/C.png) | 头、耳、额镜、颊须与眼口原色；[V4.4 脸](../../v44/face.py) 另读 [V4.2 闭帘](../../v42/art/bliss3.png)。头遮罩取 [plates](../../v44/plates.py) 的 `HEAD`，轨迹函数复用 [score](../../v44/score.py)。 |

[切片](cut.py)不做全局暖调。[分层动作](roll.py)只对生成稿局部校色，暖粉掌垫和腹毛另调，C 脸不套 `warm`。背、腹绕胸廓换面，肩髋分时受压，近膝在 F058–061 蓄力，F064 后脚垫才逐渐转出。上臂在颊后，腕掌压到须前。[局部逆向变形](paint.py)分开解算各部件的控制点；头从 60° 回到 46°，翻至 94° 后落在 83°，耳尖受地面约束。没有整图旋转或两张全景溶解。

[局部原料的试绘参数](recipes.json)沿用上级编辑模型和采样设置。`bare` 来自 V4.2 站姿，`sidely` 参考本轮 `sbare`，`proof` 是 `up1` 去掉多余后腿的修稿，`mid3` 取其为参考。以上配方仅留创作线索，不足以复刻人工修稿；应以保留的无损裁窗为准。

## 离线复建与检查

依赖 Python、Pillow、NumPy、SciPy、OpenCV 和带 libx264 的 FFmpeg（环境变量 `FFMPEG` 或命令 `ffmpeg`）。本次 Python 3.12.14，Pillow 13.0.0，NumPy 2.3.5，SciPy 1.18.1，OpenCV 5.1.0，FFmpeg 9.0.2。只用 CPU，单线程渲染与单线程编码并行。工程根执行下例，输出到独立目录；不用本机启动脚本时将 `$py`、`$z`、`$u` 分别设为解释器、`book/v45` 的实际路径和外部临时目录，并限制 BLAS/OMP 各一线程。

```powershell
. E:/礼临时工作区/V45/start.ps1
$env:TEMP = $env:TMP = "$u/roll"
New-Item -ItemType Directory -Force -Path "$u/roll" | Out-Null
& $py -B "$z/roll/export.py" "$u/roll/rebuild"
& $py -B "$z/roll/check.py" "$u/roll/rebuild"
& $py -B "$z/roll/check.py" $z
# 可选：单独重切。此命令不覆盖正式 parts/。
& $py -B "$z/roll/cut.py" "$u/roll/recut"
```

[导出](export.py)使用 H.264、CRF 14、yuv420p、GOP 15、无 B 帧、faststart。[检查](check.py)全解码核帧型、时间、暗色边距和相邻画面变化，逐像素核三张设定与源码，再和有损视频同帧比对。定稿在同机另目录复建，八块切片、三图及 MP4 均逐字节一致，视频 SHA256 前 12 位 `6E716DB43433`。不同编码器版本不保证文件哈希一致。

实看解码后全景、头眼、F042–081 臂根与 F049–088 膝掌连续局部。机械检查不代替真机观看和节奏验收。
