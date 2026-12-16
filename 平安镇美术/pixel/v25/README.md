# 回灯渡 · 醒狮原画室 V2.5

**V2.1 原版醒狮已正式定稿（V2.5 盲选 02 号 O），A、B、C 不采用。** 双击 [index.html](index.html)，不用服务器。先在同一底色上挑一个号码，再切换五姿，最后揭晓。点候选后可看原生、2×、3×、手机宽度、透明 PNG 和三处实景；下方图板可单独打开。只保留当前页选择，不上传或计票。

## 原格与试选

[盲选](blind.png)和[实景](scenes.png)依次为 B、O、C、A；[五姿](poses.png)、[眼与帘](eyes.png)、[口与须](mouth.png)按 O、A、B、C 排列。[原版与试选](best.png)并看亲近感与年味，非定稿。[历史](history.png)是不同片子的探球动作，不是同一时钟或同一幅画的分辨率对比。

|姿势|旧帧（从 0 计）|原版|忠实精修|软团|雪里簪梅|
|---|---:|---|---|---|---|
|站定|180|[O](O/stand.png)|[A](A/stand.png)|[B](B/stand.png)|[C](C/stand.png)|
|侧耳|300|[O](O/tilt.png)|[A](A/tilt.png)|[B](B/tilt.png)|[C](C/tilt.png)|
|探球|217|[O](O/ball.png)|[A](A/ball.png)|[B](B/ball.png)|[C](C/ball.png)|
|合帘|339|[O](O/joy.png)|[A](A/joy.png)|[B](B/joy.png)|[C](C/joy.png)|
|仰望|324|[O](O/up.png)|[A](A/up.png)|[B](B/up.png)|[C](C/up.png)|

- **O**：由 [original.py](original.py) 读回 V2.1 图集，不从影片或截图抠图。原片 F300 不是专门的歪头表演，F339 是闭帘相，不把原格改成新表情。O、A、B 格底中点 (96,192)，接地末行 189，F217 前掌抬起。保留金鼻、单角、额镜、青结和矮身大头的错落剪影。
- **A**：[brush.txt](A/brush.txt) 每字符一粒，空格和点保留底色；[paint.py](A/paint.py) 归并近色、按姿势在原轮廓内套绘眉睫、深棕瞳、须口、掌趾、尾绒和绣面。另有[侧看](A/side.png)、[轻眯](A/squint.png)、[轻合](A/shut.png)、[低头放松](A/rest.png)。原格套准最方便，保留动画支点不等于通过了动态检查。口缝曾过暗，返修后须下只留一小段浅色口板；侧耳时嘴角仍略委屈。
- **[B](B/README.md)**：重新画两团奶色口垫、栗瞳与长睫，侧耳时头和肩分开处理。修薄睫根、缩小亮点，收住探球时的嘴，仍有浓睫和偏猫脸的风险。保留旧身、角球与青结，优先比较它的侧耳与望人。
- **[C](C/README.md)**：旧轮廓铺双格底，眼、口、绒帘、漆镜、梅钿、颊云和绣结另起细点阵，按姿势换颌口。收弱瞳底和扣结亮边后仍要辨别珠光、尖颏和远处花纹是否抢眼。格底 (192,384)，末行 379。[密度板](density.png) 将独绘的 [192 简绣](C/light.png) 放至 2× 与 384 主稿 1× 同宽看；不是把任一张缩放成另一档。

只比较原生 192 和 384 两档。图板尺寸和浏览器显示宽度都不是新增的绘画精度。原格无影；[boards.py](boards.py) 复用 V2.1 街市生成器，跳过旧狮，保留母女；夜桥、球、门扇与灯光取自平安镇 film。每个场景固定格位、同色温、同影位，不写回原格。街上看轮廓，桥头看眼与掌是否指向球，门前看暖光下须和颌能否分开。[手机板](phone.png) 是 Chrome 窄视口截图折回 CSS 尺寸，不是真机或微信验证。

## 复建（仓库根目录）

本轮用 Pillow 做透明像素读写与合成，字符点阵、分层重描和逐姿修形决定新五官。已读 imagegen 技能，但本会话没有可调生图接口或已配置的密钥；没有上传、付费、用生成图冒充像素稿，也不使用 V2.4 的几何五官。依赖 Python 3.10+、Pillow、NumPy、微软雅黑；浏览器复验需 Node、Playwright 与 Chrome。编辑源稿后重出同名 PNG，先保存手边修改。

```powershell
$v = '平安镇美术/pixel/v25'
$work = 'E:\礼临时工作区\V25-复验'
Get-PSDrive C,E
New-Item -ItemType Directory -Force $work | Out-Null
$env:TEMP = $env:TMP = $work
python -B "$v/original.py"   # 默认只比对，明确要重取 O 时才加 --extract
python -B "$v/A/paint.py"
python -B "$v/B/paint.py"
python -B "$v/C/craft.py"
python -B "$v/boards.py"
node "$v/proof.cjs" "$work/web" --capture
python -B "$v/boards.py" --phone "$work/web"
node "$v/proof.cjs" "$work/web"
```

`--capture` 不检查尚未生成的手机板；末行普通复验必须包含手机板。核完输出后只清本次可重建的检查截图。V2.1 `7635861`、V2.3.1 `a5313dc`、V2.4 `312fcf8` 均可追溯；`e67c3d0` 固定 O 与身份尺，`0305bee` 保存三案原稿和可编辑源。V2.4 外形撤选，不删导演、时码、分片与播放技术。详见[身份与比例](../../../醒狮拜年交接/醒狮角色设定与比例规范.md)、[参考观察](../../../醒狮拜年交接/醒狮原画参考观察.md)、[验收与分歧](../../../醒狮拜年交接/动画品质验收记录.md)。
