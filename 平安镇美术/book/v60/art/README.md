# 丁未新春 · 六狮画稿

[画册](../album.html) ｜ [小院](../index.html) ｜ [题签与小名](../family.js)

六只都保留金绣的站位、头身比例和暖纸留白。先在小图认眼神、耳梢和尾焰，放大后看披面中段的绣线、臂侧小纹和耳钱。每张方向板按左上、右上、左下、右下排正面、右斜前、右侧、正背，左右以看画人的视角为准。

| 画稿 | 角、眉和须 | 衣尾呼应 | 方向板 | 选狮图 |
| --- | --- | --- | --- | --- |
| [金绣 · 经典红金·关公狮](../../v51/art/01.png) | 暖琥珀眼、奶白长眉、朱金独角 | 朱红云纹和火焰毛 | [红金](red-turn.jpg) | [red](thumb/red.webp) |
| [玄雷 · 霸气黑金·张飞狮](black.png) | 眉棱上挑，赤珠压鬓，浓颊压一束短须 | 深墨披上折金雷，腕趾挑蓝灰反光 | [黑金](black-turn.jpg) | [black](thumb/black.webp) |
| [曜阳 · 皇家黄金·刘备狮](gold.png) | 火冠、卷眉、玉珠和金须钩 | 双日轮连带，尾焰向上吐光 | [黄金](gold-turn.jpg) | [gold](thumb/gold.webp) |
| [霜雪 · 圣洁白金·马超狮](white.png) | 冰蓝目、雪珠、羽冠，须尖留白 | 霜蓝羽绣，三羽拢向尾珠 | [白金](white-turn.jpg) | [white](thumb/white.webp) |
| [青岚 · 翡翠青绿·赵云狮](jade.png) | 削尖竹叶眉、翠耳坠，颊须沿外缘回弯 | 翠竹沿滚边展开，叶尖挑出尾心 | [青绿](jade-turn.jpg) | [jade](thumb/jade.webp) |
| [桃夭 · 浪漫粉金·桃花狮](pink.png) | 耳上复瓣桃花，瓣眉、珠光额镜、粉坠 | 花枝沿披面起落，粉白尾焰下收一枚花苞 | [粉金](pink-turn.jpg) | [pink](thumb/pink.webp) |

## 底本与取材

- 斜前站姿取自 [V5.1 认可稿](../../v51/art/01.png)，红金直接引用原 PNG。正、侧、背分别取自 V5.2 的[正面](../../v52/art/front.png)、[右侧](../../v52/art/03.png)和[正背](../../v52/art/back.png)。四个方向是分别校过的独立姿稿，眼距、嘴角和腿的遮挡随原稿变化，不能按等角中间帧拼转身。
- 旧稿经历过模型编辑、超分与分区重绘，工序见 [V5.1](../../v51/README.md) 和 [V5.2](../../v52/README.md)。本轮沿用已有图面，不再跑模型。新增眉睫、耳冠、颊须、纹绣、尾束等以贝塞尔曲线、遮罩、分区明暗和遮挡顺序在原画坐标内落笔。输出为 RGB 合并图，可改的笔迹保存在 Python 脚本里。
- 身份和题签延续 [V4.0 六位送信使](../../v40/README.md)。前五款取意不同地区的三国狮头，各地各队的设色和称呼有差异。桃花狮是平安镇的原创花信。详见[南狮与绘本表演观察](../../../../醒狮拜年交接/V4.0南狮与绘本表演观察.md)。本轮不嵌入外部参考图，不重新分发字体。

## 共用画笔

[portraits.py](portraits.py) 的 `paint(lion, view="01")` 返回 2048 方 RGB 的 Pillow 图。斜前用原大坐标，[angles.py](angles.py) 的其余三个方向按 1024 设计、二倍落笔。原画皮毛、绒面、金滚边、纸面和口内分开处理。先压暗绣底，再画每一层的纹饰，最后看衣褶是否遮住针尾。

[brush.py](brush.py) 供静稿和动效共用。从 `v60` 导入 `from art.brush import palette, tint, motif`，参数 `lion` 使用上表英文 ID。

- `palette(lion)` 返回墨线、暗面、面色、亮面、绒、金、宝石、虹膜八个十六进制色值，不带井号。
- `tint(rgb, lion, part="body")` 接收三通道 uint8 RGB，分区可用 `head`、`body`、`tail`。这是染色底层。口舌、鼻下、眼睑需另留暖色和开口深度，纹饰依所在曲面另画。
- `motif(lion, kind, size=256)` 输出方形直通 RGBA 数组，中心为画笔锚点。五款新狮有 `crown`、`ear`、`bib`、`tip`，黑金、黄金、白金、青绿另有 `brow`、`mirror`。黑金另用 `moustache`。红金直接沿用原画，不叠这些图元。缩放、方向、压暗及遮挡在调用处决定。
- [pen.py](pen.py) 负责局部路径与渐变，[silk.py](silk.py) 画桃花、枝叶和花苞，[regalia.py](regalia.py) 画其余四款的冠、耳饰、眉须和绣章。静稿的分件位置随方向重排，动效保留自己的骨架和帧序。

## 复建和复核

在仓根运行 [print.py](print.py)。本机使用 Python 3.12.14、Pillow 13.0.0（含 WebP）、NumPy 2.3.5、OpenCV 5.1.0、aggdraw 1.5.0 和 Windows 楷体 `simkai.ttf`。看已经交付的图片、双击 HTML 无需安装这些依赖。下例复用本项目临时环境，先指定独立临时目录再运行。

```powershell
. E:/礼临时工作区/V44/start.ps1
$art = "平安镇美术/book/v60/art"
$work = "E:/礼临时工作区/V60/art"
New-Item -ItemType Directory -Force -Path $work | Out-Null
$env:TEMP = $env:TMP = $work
$env:PYTHONPATH = "E:/礼临时工作区/V50/lib;$env:PYTHONPATH"
$env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = "1"
& $py -B "$art/print.py" pink --out "$work/proof"
& $py -B "$art/print.py" --only thumb --check
& $py -B "$art/print.py" pink --check
```

不带 ID 时按题签顺序逐款运行。无需写回时务必用 `--out` 或 `--check`。全套输出包含以下三种。

| 选项 | 结果 |
| --- | --- |
| `--only print` | 五张 2048 方暖纸 PNG。red 只核对既有底本，不另存副本。 |
| `--only thumb` | 从对应的已交付 PNG 等比缩印六张 320 方 WebP，Lanczos 采样、质量 90，不增裁切。全套一起复建时用同轮生成的 PNG。 |
| `--only turn` | 每只四向同框，3648 × 3936，单格画面 1728 方，JPEG 质量 95、4:4:4。 |

`--check` 在临时目录单独复画，检查图像模式、尺寸和与交付件的 SHA-256。生成原画或方向板时，另查红金底本、分件尺寸、实色和透明边缘。跨电脑的字体或编码库差异可能影响文件字节。验图时请将正面眉须、侧眼、斜前舌色和正背衣缘放大核对，再看 320 宽的耳钱、眼神和足趾。
