# 金绣 · 动作审片册

浏览器直接打开[审片入口](../review.html)。[回到陪伴](../index.html)进入产品页。审片页只读同目录的 [library.js](../library.js) 和 [ribbons.js](../ribbons.js)，不写陪伴页的互动记录，不需要本地服务或构建步骤。

- 动作目录与下拉框使用 Library 的键、中文标题、帧数与出片标志。可直达[向左转身](../review.html#turn)、[向右转身](../review.html#right)、[单掌对照](../review.html#compare)、[方向与步法图板](../review.html#boards)。动作链接以 `#动作键` 定位，默认显示透明片。
- 透明片使用每格的三个挂点，按原装、一件、两件、三件叠画。领侧转远时挂饰可被身体遮住。播放按画面提交的帧差驱动带尾，跳帧定位按该姿势静置。切至高清或去头可查原片，不叠挂饰。某项没有对应片源时该选项置灰。
- 拖动时间条即暂停。左右方向键逐格，空格播放或暂停。可单次重播或循环，速度为原速、半速、四分之一速。2×、4× 放大后按住画面拖移。跟头部、跟足部使用 1280×720 的动作轨迹。手动拖动解除跟随，全幅复位。
- 单掌对照将旧迎狮 F224–261 与新试探 F000–037 对位。桌面左旧右新，手机上旧下新。高清与去头均可双窗联拖。按“新版独看”保留当前格。两路各自解码，播放中由新版校时，繁忙时可能短暂错帧。检查足点、腕尖或须边宜暂停逐格看。

## 回归

在仓库根目录使用 Node、Playwright 和已安装的 Edge。脚本不在仓库里落图，设置 REVIEW_DIR 指向库外现有目录可留存截图。

```powershell
. E:/礼临时工作区/V44/start.ps1
$env:REVIEW_DIR = 'E:/礼临时工作区/V58/review'
New-Item -ItemType Directory -Force -Path $env:REVIEW_DIR | Out-Null
$env:TEMP = $env:TMP = $env:REVIEW_DIR
node 平安镇美术/book/v58/review.cjs
```

默认要求动作谱列出的透明、高清、去头素材与 directions.jpg、steps.jpg 全部到位。制作中可加 `--partial` 打印缺项并检查已有片，仍需 watch、turn、probe 和两路旧片。检查逐格轨迹字段、透明片首末、高清与去头末帧、三挂叠加差异、三速、逐帧、跟随、局部联拖和双窗重播。通过 requestVideoFrameCallback 的 mediaTime 复核停帧。桌面与手机触控模拟在同一浏览器串行执行，触屏模拟不能替代微信真机验收。
