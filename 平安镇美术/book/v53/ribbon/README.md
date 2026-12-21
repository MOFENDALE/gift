# 梅开如意

[彩带绘制源](../ribbon.js) 只画这一条祝福。梅花铜扣的上环接在 01 斜脸的近耳钱下沿，扣下露一颗青珠。先画短带和投影，再画遮在前面的长带，最后用扣座压住两个带根。长带金绣三梅，短带绣单梅，燕尾内侧都有金边。画稿由 Canvas 2D 路径直接绘成，无需打包图集。

## 接线与回放

[页面](../book.js) 清空透明覆层并缩放到 1280 × 720 后，调用 `window.drawRibbon(ctx, name, f, t)`。由页面控制是否穿戴。帧号从零起，按当前片给，`t` 为跨片连续的播放秒数，暂停时保持。重画同帧需传同一秒数。没有对应挂点时跳过绘制。

- `idle / tap / pet / gift` 取 `window.LionTracks[name][f]`。[life.anchor](../life.py) 给出梅扣中心 x、y 与带根相对竖直向下的顺时针角度，原站面为 (517, 366, 9°)。
- `bridge` 取 `window.LionBridge.track[f]`，用整条过渡片的**绝对帧号**。每七格为一次回正，回看历史最多到本组首格，第七格清掉回摆惯性。选择哪一组由页面决定。
- `gift` 的 F000–022 整层留空，F023 出环扣，F026 开始放带，F042 双带展开。收礼后转常驻，持续传递同一时钟。
- 每条绸带沿中线分 20 段，逐段计算折向、宽度和金边。长短带分别回看至多 7 格和 5 格的挂点变化，短带根部限制向须边的回摆。惯性按帧回算，可独立跳播。风摆用 3 秒和 5 秒两个周期。固定时间相位时，抚摸 F024 与 F060 对齐，各片回正格与常驻 F000 对齐。

## 复验

已载入本项目的 Node 与 Playwright 环境并安装 Edge 后，在 `v53` 运行 `node ribbon/check.cjs`，默认读上层同目录的 `v53/tracks.js`。也可用 [companions.py](../companions.py) 只在临时目录生成试验轨迹。以下命令从仓库根目录执行，写入试验目录前请确认没有同名工作稿。

```powershell
. E:/礼临时工作区/V44/start.ps1
$env:PYTHONPATH = 'E:/礼临时工作区/V50/lib;' + $env:PYTHONPATH
$trial = 'E:/礼临时工作区/V53/ribbon'
New-Item -ItemType Directory -Force -Path $trial | Out-Null
$env:TEMP = $env:TMP = $trial
$book = '平安镇美术/book/v53'
& $py -B "$book/companions.py" $trial
node "$book/ribbon/check.cjs" "$trial/tracks.js"
```

[检查脚本](check.cjs) 在独立 Edge 页面逐帧检查扣心、空场、展开后的紫色面积与带长、画布状态和循环接缝。过渡片另将每组抽出单独重播，逐像素比对整片对应帧。输出中 `lowest` 是不透明度至少一半的末行，`cheek` 是颊侧检查区内相对扣心最靠右的距离，已消去头部倾角。

颊须、前腕和后腕检查采用当前站姿的保守区域。换头稿、改变袖形或移动挂点时仍需同帧合看。重点看歪头 F035、抚摸 F048 和送礼 F038–041。上环要接耳钱，短带可覆红袖上段，须边和腕绒要能分开看。
