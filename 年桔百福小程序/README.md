# 平安镇 · 年桔百福小程序 V7.4

**2026-12-29 状态：可独立导入的三页原生源码。尚未跑通微信整包与真机。** [配置](project.config.json)保留游客标识，无业务账号和密钥。请负责人在[微信公众平台](https://mp.weixin.qq.com/)确认本项目 AppID、测试成员与开发权限，在独立测试副本选择该 AppID。旧醒狮工程未更改。

## 如何验收

开发者工具导入本目录。迎桔 → 模拟邀请写福 → 写一个福 → 金字、黑墨、描红、撤销、现成福 → 可选署名、留言和笔迹公开许可 → 免费挂上树。访客可以撤回刚送的福，返回主人页重进刷新。模拟除夕逐件阅读或删除，百福图默认仅公开授权字，可切私人收藏，25 件一页，逐页生成 1536 × 2048 PNG，再主动保存到相册。没有公共留言或署名导出。只移植花窗暖阳与一款免费排版。

[小院](app/pages/yard.js)实现 onShareAppMessage、指定小院参数及安全封面。当前只用同一小程序中的 navigateTo 验证同一路径，主动隐藏转发入口，外部设备无对应小院将提示不可用。访客笔迹仅经允许才实绘，其他挂位用标准福遮挡。使用[本机存储](app/store.js)逐件存储和独立目录，数据明文、模拟时钟，不要用真实个人信息。微信端 stroke 点为 1000 格内的 x、y、半径，40–960 为安全范围，去掉连续重复点。**网页和原生端的数据格式及存储不通用**，暂无导入或自动上云。目录只存编号与公开许可。200 件时首次打开及切换范围各读取 25 份原稿，逐字复核公开许可。原稿缺失或许可不一致时清空画面与下载入口。

## 本机实测

微信开发者工具 2.02.2612020 已安装，官方 CLI islogin 返回 true，服务端口工作。库外新副本用 CLI auto 开启独立空闲端口时返回 APPID_ERROR，提示不存在此 AppID，无自动化监听。已只关闭该新副本。未更换账号、预览、上传或发布。随 IDE 提供的 wcc.exe 对三份 WXML、wcsc.exe 对三份页面和一份全局 WXSS 逐份编译均退出 0。app 目录 19 个文件共 738,181 字节，不能视为编译包体或微信冷启动结果。

在本目录使用 Node 24 和已有 @napi-rs/canvas 运行 `node tests/local.cjs`。复用正式 Page 逻辑，模拟微信生命周期、触点和存储，用软件画布实绘。检查 300 次移动的去重与边缘笔宽、邀请、重复提交、重开、隐私投影、拆阅、200 份中 50 挂位与 8 页私藏、公开过滤、末页 PNG 尺寸及删除。通过。未验证手机手指、拒绝授权、存相册和真实分享。资源复建运行 `node tools/assets.cjs`，用 sharp 处理项目原画及提取挂位。

## 两台手机之前

[SQLite 实验模块](server/ledger.cjs)独立于客户端且未部署。测试用内存库，传文件名可落盘。分离服务器可信身份和客户端载荷，收件时记录服务器时间。双审未通过不可见，同人同院同请求号防重复，非主人不能看正文。北京时间 2027-02-05 18:00 暂为揭晓假设，未由负责人确定。模拟双身份、客户端时间不采信、重复提交、审核拒绝、越权、举报入库、发送者撤回均通过。不存在真实审核回调、完整投诉处置或账号注销链路。

1. 用 [wx.login](https://developers.weixin.qq.com/miniprogram/dev/framework/open-ability/login.html) 的服务端会话填充 user。仅发布窄接口，严禁客户端指定 user、时钟或调用审核方法。先配置测试域名、数据保留与删除规则、投诉处理人、可撤销的邀请及幂等重试回执。撤回已清空数据字段，保留去重键和状态标记。生产前还需核准标记留存期限及备份删除策略。
2. 本地 inspection 已将校验过的笔迹重画为 1000 方形 PNG。联调时分别送[文本审核](https://developers.weixin.qq.com/miniprogram/dev/server/API/sec-center/sec-check/api_msgseccheck.html)和[图片异步审核](https://developers.weixin.qq.com/miniprogram/dev/server/API/sec-center/sec-check/api_mediacheckasync.html)，媒体类型 2，短期受控 URL。以 trace_id 绑定不可变记录，可信回调匹配两项后才放行。已在内存库验证 trace 绑定、下载错误、待复核、驳回和延迟回执，实际推送来源校验与平台联调尚未完成。未回复或待复核不得对外展示。
3. 替换本机存储为服务端调用。甲分享固定 5:4 净封面，乙只凭邀请进入，乙提交后重试，甲只看到一份。除夕前检查响应中无正文，过点后甲可读，乙撤回后甲重进不可见。再验低端机帧间隔、首屏与保存失败恢复。

本轮直连核对微信官方正文：[Canvas 2D](https://developers.weixin.qq.com/miniprogram/dev/component/canvas.html)、[导出节点参数](https://developers.weixin.qq.com/miniprogram/dev/api/canvas/wx.canvasToTempFilePath.html)、[相册权限](https://developers.weixin.qq.com/miniprogram/dev/api/media/image/wx.saveImageToPhotosAlbum.html)、[分享路径与封面比例](https://developers.weixin.qq.com/miniprogram/dev/reference/api/Page.html)、[本机单键 1 MB 和总计 10 MB 限制](https://developers.weixin.qq.com/miniprogram/dev/api/storage/wx.setStorageSync.html)、上列媒体审核页。
