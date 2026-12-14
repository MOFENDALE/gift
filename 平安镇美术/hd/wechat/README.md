# 万家灯火 · V2.2 微信独立试映

**先构建，再用微信开发者工具导入 `平安镇美术/hd/wechat`**（包含 `project.config.json` 的目录）。AppID 留空，基础库目标 3.8.0。不覆盖正式小程序、旧画册或 [网页拆礼](../gift/README.md)。本页为本地模拟，不登录、不分享、不支付、不上传，不存储或回传任何称呼或留言。

仓库根目录 PowerShell，本机 Node 24，可加载 `sharp`，自测另需 `@napi-rs/canvas`。有片或使用 `--fixture` 才需要带 H.264 的 FFmpeg（`FFMPEG` 环境变量或 PATH）。

```powershell
. "$env:TEMP/pingan21/v22/e.ps1"   # 本机已有环境；其他机器自行准备上述依赖
$trial = '平安镇美术/hd/wechat'
node "$trial/build.cjs"            # 只构建；印出当前模式、画质和分包源码字节
node "$trial/check.cjs" --native   # 含重建。真实竖片就位后也只需跑这一行
```

`--native` 用 `WECHAT_DEVTOOLS_CLI` 定位本机 Windows 开发者工具 2.x 的 `wcc.exe`、`wcsc.exe`，不启动或重启 IDE；无该环境可省略，改跑 Node 页面桩。缺片时加 `--fixture`，额外用 FFmpeg 生成并清除 18 秒测试图视频，抽帧结果只在内存测试，不进入试映包。项目基础回归另跑 `node 醒狮拜年小程序/tests/local.cjs`。

## 看什么

1. 首屏只用主包。改称呼、署名（各 12 字）、祝福（40 字），点画面或「拆开年礼」。空白不能提交，取消不改原信。点醒狮或「免费挂彩带」，留空为匿名默认回祝，也能修改、取下。重播或回封面保留；更换任一称呼取下旧彩带，退出本次页面即清空。
2. 点「看演出」才通过 `wx.navigateTo` 进入普通分包 `show`。点播放才创建音频；可静音、暂停、续播、跳过、重看，切后台暂停。分镜按 18 秒原混音的节拍切换；结束保留末幅。文字和彩带在贺信上，不烧进演出。
3. **本机连续试映**：由测试人先把 [portrait.mp4](../reel/portrait.mp4) 原文件存入手机相册，在分镜页主动点「从相册选竖片试映」。只选择一个视频，不使用摄像头。选入后点原生控件播放，也可半速、静音和返回分镜；进入后台暂停。取消和异常不锁死分镜；解码报错退回。只验上报宽高 1080×1920 与时长 18±0.1 秒，不能验证内容或帧率；退出不保存临时路径。**这不是发给亲友时自动送达影片的方案。**
4. 分包无法进入时，原信仍可读、挂带和重试。封面丢图显示重试；分镜报错或加载超过 8 秒回退到主包封面，可重新载入或回看祝福。配乐失败继续无声，重播重试。**资源随包，不请求外部媒体；未取得分包的首次离线进入不保证可播。**

## 输入、降级和恢复

- 主包缩制 `../art/card.png`，以 `vertical.png` 上部、`../shishi/512.png` 组成拆礼画面，独立复用 `../gift/index.html` 的彩带 SVG。分包用 `../music/home.mp3`。素材或剪辑变更后重跑构建。
- 缺 `../reel/portrait.mp4`：标明「竖片未就绪 · 静态原画」，在 0、6、12 秒展示 A、C、独立竖图三幅裁稿（648×1152）。**不是影片截图。**
- 有片：要求 1080×1920、30 fps、540 格。抽 18 幅 432×768 JPEG 分镜，3 张 3×2 图集，明确标为「竖片抽帧 · 非连续视频」。选格以 [build.cjs](build.cjs) 为准，按原帧号切换，末段保留闭门、内景、外婆笑、醒狮回应与烟花。原画、MP4、构建与检查脚本不进包。片源格式不对、残片、超预算时构建失败，不拿测试片替代。
- `miniprogram/runtime/`、`miniprogram/show/runtime/` 是可重建的忽略目录，不提交。缺失、损坏或切换片源后重跑 `check.cjs`，从母稿重新生成并逐文件比对；回到无片模式会清掉多余两张旧图集。若生成中断，重建成功后再导入，无须清 IDE 缓存。

## 微信边界与实测（2026-12-14）

核对微信开放文档：[video.src](https://developers.weixin.qq.com/miniprogram/dev/component/video.html) 列网络地址、本地临时路径、云文件 ID；[文件系统](https://developers.weixin.qq.com/miniprogram/dev/framework/ability/file-system.html) 明确区分代码包文件和本地临时文件。不能把包内 MP4 路径当成受支持的临时视频地址，也不拼接 `wxfile://` 或虚构 CDN。默认分镜用 Canvas 2D + [InnerAudioContext](https://developers.weixin.qq.com/miniprogram/dev/api/media/audio/InnerAudioContext.html)，不是连续视频。单独试片用 [wx.chooseMedia](https://developers.weixin.qq.com/miniprogram/dev/api/media/video/wx.chooseMedia.html) 选择相册原片，将 `tempFilePath` 交给原生 `video`，[VideoContext.playbackRate](https://developers.weixin.qq.com/miniprogram/dev/api/media/video/VideoContext.playbackRate.html) 切换 0.5/1。尚未走真实相册、隐私指引适用性核查、授权或客户端解码。[分包说明](https://developers.weixin.qq.com/miniprogram/dev/framework/subpackages.html) 为主包与单个分包各不超过 2M，总计 30M（服务商代开发 20M）；[普通分包可引用主包资源](https://developers.weixin.qq.com/miniprogram/dev/framework/subpackages/basic.html)。构建保守要求各包源码小于 2,000,000 B，图集加音频小于 1,850,000 B。

- **实片抽帧版**：主包 **280,836 B**，show **1,638,792 B**，合计 **1,919,628 B**（本机文件换行方式、JPEG 质量 84，源码与包内资源字节，不是上传包大小）。约 22 MB 的 MP4 不入包。
- 微信工具自带 `wcc -d ./card/index.wxml ./show/index.wxml`、`wcsc ./app.wxss` 退出 0。Node 执行编译后的模板并检查关键文案、页面逻辑、丢图、超时、后台暂停、回退重试与卸载；实片 18 幅逐格回读与图集对应格做逐像素比对，桩测选片取消、同步失败后重试、规格拒绝、切倍速、解码降级及退出后晚到回调。此前无片阶段另测三幅原画、合成视频 18 幅、短片拒绝。320×504、390×748 以编译模板映射为 HTML 检查布局，小屏缩短卡面，长文可滚动；不是模拟器截图。
- 本机 `wechat-devtools` 0.9.21 状态检测到 CLI、项目、Node 和服务端口。`is_login` 包装层把命令成功当成已登录，但其 stdout 与 CLI `islogin` 原始 JSON 都是 `{"login":false}`，按未登录处理。没有登录、预览二维码、上传或改动 IDE 配置。**尚未验证 IDE 整包启动、真机首次分包、实际内存、音画同步和人眼观感。** 真机需复看门镜与末幅、小屏键盘和长称呼、静音与来电、断网重进、连续重播及返回后的贺信。
