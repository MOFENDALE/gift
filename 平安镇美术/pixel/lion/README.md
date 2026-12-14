# 小狮子与绣球｜240 格放映，逐姿清稿

[原速](../film/lion.mp4) · [半速](../film/lion-half.mp4) · [关键姿势](../film/lion-keys.png) · [动作底稿](rough.png) · [返修](revision.png) · [透明演员](cels.png) · [曝光表](exposure.csv)

`cels.png` 每格 240×240，十列，按 CSV 的 `cell` 从 0 数。`frame` 是首播格，`hold` 是曝光长度，`offset` 是纸心相对舞台 x344 的横移，格顶 y1。余列为四个世界脚点及离地量，脚点横向基准同为 x344。不要按每格包围框重新居中。`listen.png` 是门外回应，6 列，末格留白；`up.png` 为单独仰头稿。

第一轮用 `layout.cjs` 从原项目头、被、爪和尾的原始层取垫稿，改写动作与足印表；3D 不上色、不入镜。`ink.py` 用分档色表、簇稿与关键格修形，整格落成后才交给片场。B 与 C 不是 A 图格的插值版；同姿是为辨认，不能据此声称整只狮子已逐像素手画。曝光表与 PNG 可独立修订，`stage.py` 只读。重建命令见[总说明](../README.md)。
