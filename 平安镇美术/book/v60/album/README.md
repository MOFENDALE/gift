# 丁未岁朝 · 六狮迎春画册

从[平安镇总画册](../../../平安镇画册.html)进入，或双击 [album.html](../album.html)。保留原目录，页面与播放器都用本地相对路径。审片页不加载身份、年信和试选记录。

## 看画

- [六狮图](../album.html#gallery) 按 [Family](../family.js) 的题签次序和相同比例排图。小像默认用 320 方 WebP，实际排版宽度超过 300 CSS 像素才换原画。高密度手机也按排版宽度判断。桌面页眉可切 390 像素宽。
- [桃夭原画](../album.html#art/pink) 原大状态按源图一粒对一 CSS 像素。点画面放大相应位置，拖动察看，点「全幅」复位。也可直接定位眉眼、耳饰、披绣。全幅状态左右键换狮，Esc 先退出放大，再回六狮图。
- [桃夭四向](../album.html#turn/pink) 按[画稿说明](../art/README.md)左上至右下排正面、右斜前、右侧、正背。原画及四向图的保存链接直接指向源文件。部分浏览器从本地文件点下载会另开原图，长按或右键另存即可，页面不把原图转成截图。

## 看动作

- [日常同赏](../album.html#compare) 默认金绣与桃夭同看「凑过来瞧」。两个选框都能换人，选中另一侧的角色会交换位置。单看保留第一位。动作取自 [V5.8 目录](../../v58/library.js)，通过 [LionFilms](../motion/films.js) 的 has 和 get 按狮查片。46 项包含探掌试演，短待机 intro 不重复入册。
- [同看洗脸](../album.html#compare/red/pink/wash) 的三个参数依次是第一位、第二位、动作。只写 [#compare/jade](../album.html#compare/jade) 可单看。角色按 red、black、gold、white、jade、pink 六个 id 选择。尚无该款对应动作时会在该窗注明，不加载其他款顶替。
- [拜年专场](../album.html#greet) 使用各自专场和声轨。片长不同时共用实际帧号，到短片末格后留在该姿。双窗开声只听第一条可用声轨，换位即可听另一场。按「重看」回 F000，按「上一帧」「下一帧」或拖时间线精查。原速、半速、¼ 速均按片源每秒 30 帧定位。
- 画册与[产品角色](../player/README.md)共用 1280 × 720 轨迹与[挂饰画笔](../gifts/ornaments.js)。逐窗按视频呈现帧贴挂饰。三件为梅开如意、青竹平安、朱砂纳福，谢礼前 23 帧暂不露第一件。停帧重置惯性，不延用另一个窗口的摆幅。
- 片中帧签 F000 起。起播等待各窗首帧，播放时长片主时钟纠偏，逐帧暂停会把两窗定位到同一个帧号。解码、显示调度和声音外放需在目标设备上复核。

## 字体与装帧

纸色、鹤与山取自 [B 岁朝图](../../v57/B/README.md)，沿用 [B 题字](../../v57/marks/B.svg) 和 V5.7 的楷宋字库。小名、题签及产品界面所缺的楷体字来自同源 LXGWWenKai-Medium。按 [OFL 许可](../../v57/fonts/Kai.txt) 仅作网页子集，内部名为 PinganTitles。没有另存完整字体。

[lettering.py](lettering.py) 使用 fonttools 与 brotli，先核 V5.7 楷体原件的 SHA256，再减去已有楷体子集的字，回读新子集验证字表。要核对字库，可从仓根另存一份到指定临时目录。

```powershell
. E:/礼临时工作区/V44/start.ps1
$env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force E:/礼临时工作区/V60/album).FullName
$src = 'E:/礼临时工作区/V57/director'
$env:PYTHONPATH = "$src/lib;$env:PYTHONPATH"
& $py -B 平安镇美术/book/v60/album/lettering.py "$src/Kai.ttf" "$env:TEMP/titles.woff2"
```

## 复验

纯 Node 查封面、尺寸、目录、分款路径、帧数与三槽。分批交付时加 `--partial` 会列出未交项目，已登记缺文件仍报错。全部交齐去掉此参数。浏览器参数和临时目录约定同[播放器检查](../player/README.md)。正式联验按桌面、触屏分开执行。

```powershell
node 平安镇美术/book/v60/album/check.cjs --partial
. E:/礼临时工作区/V44/start.ps1
$env:LION_PROOF = $env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force E:/礼临时工作区/V60/album).FullName
node 平安镇美术/book/v60/album/check.cjs --edge
node 平安镇美术/book/v60/album/check.cjs --edge --touch
node 平安镇美术/gallery.check.cjs
```

[总画册检查](../../../gallery.check.cjs) 按作品地址识别链接。保留 V5.7 和 V5.8 的入口与检查，先点开本册再回到原有 V4.9 及更早版本的回归。
