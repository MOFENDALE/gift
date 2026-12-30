# 平安镇 V8.0 · 真实身份和送福服务

2026-12-30。代码可进行隔离部署验证。本轮只在本机调用 HTTP 处理器和 SQLite，未开启监听、调用真实登录或审核、修改平台配置或购买资源。仍无跨设备实测。**没有可用域名与密钥时，客户端保持 base 为空。**

## 选型与负责人前置事项

现有 SQLite 收件逻辑可直接复用。优先使用已有、具备持久磁盘的单机和 HTTPS 反代。这样避免维护两套审核与权限模型。若现有资源只有微信云开发，可评估[云开发](https://developers.weixin.qq.com/miniprogram/dev/wxcloud/basis/getting-started.html)的云函数身份和云数据库事务，须先确认环境、套餐、配额、存储和外网回调能力。不能把 SQLite 文件放到临时函数目录或多副本容器。未核实任何可用免费额度或价格。主机、域名、证书、流量、日志、备份和云服务可能计费，若无现成资源，须负责人核价授权后另开。

1. 管理员在[微信公众平台](https://mp.weixin.qq.com/)确认本 AppID、开发者权限、主体类目和备案、内容检查权限和调用配额。依[网络要求](https://developers.weixin.qq.com/miniprogram/dev/framework/ability/network.html)将独立的已备案 HTTPS 服务域名加入 request 合法域名，使用有效证书链。服务端允许访问 api.weixin.qq.com。按账号实际要求配置固定出口 IP 白名单。客户端不能直接请求带密钥的微信接口。
2. 从服务端的密钥管理系统注入 WX_APP_SECRET、WX_PUSH_TOKEN、WX_PUSH_AES。分别对应 AppSecret、消息推送 Token、43 字符 EncodingAESKey。不得提交密钥、把密钥发到聊天、复用其他项目的凭据或将其传给客户端。按[消息推送](https://developers.weixin.qq.com/miniprogram/dev/framework/server-ability/message-push.html)配置安全模式、JSON、独立域名下 /push。若已有推送消费者，先协调共用分发，不覆盖原地址。GET 校验后回传 echostr，POST 使用 @wecom/crypto 验证 msg_signature、解密、检查 AppID 及媒体事件字段。该库仅承担消息格式的加解密，需与平台进行真实回调互通验证。
3. 服务器运行 Node 24.13 或同系列维护版本。保留 server 与 ../app/paint.js 相对位置，服务器文件只供进程读，禁止挂静态目录。在 server 目录运行 npm ci，再运行 npm test。配置 PINGAN_DB 为非公开持久盘的绝对文件路径，所在目录事先授权给专用低权限用户。PINGAN_ORIGIN 为 HTTPS 域名含协议，无尾斜杠、端口默认 443、无路径。PORT 可选，默认 8080。授权部署时运行 npm start，单进程只监听 127.0.0.1。公网 HTTPS 由受管反代终止，反代仅转发下面的必要路径，设置每来源和全局限流、请求体上限 256 KiB，禁止请求体、解密内容、鉴权头、回调参数和审核图片路径进入日志、缓存、埋点或 CDN。务必校时。数据库含明文用户资料，需加密磁盘、最小访问权限及加密备份。
4. 服务、消息推送和授权通过后再将 [客户端配置](../app/config.js) 的 base 改为同一域名，不含尾斜杠。不能把测试模式接到生产。回退先停止对外入口、隔离写入、备份数据库，再回退应用与对应数据库快照，确认撤回和删除状态未被恢复。升级旧测试库前先在副本试迁移。不要将本地演示笔迹批量上云。

## 数据和接口边界

- POST JSON。/login 只接收微信临时 code，经 [code2Session](https://developers.weixin.qq.com/miniprogram/dev/server/API/user-login/api_code2session.html) 换取本 AppID 的 OpenID。忽略 session_key，不下发 OpenID。只向客户端返回 90 分钟的随机会话 token。其他业务接口使用 Authorization 请求头，值为 Bearer 加空格及 token。进程重启或过期返回 401，需重新登录。更换设备仍按同一微信身份找回原院。
- /enroll 按身份幂等建院。/sign 仅院主自己的公开木牌署名，先审文本。/yard 不带 invite 查本人，传 invite 则一律访客视角。邀请 ID 是随机小院编号，不是登录凭据。每页 25 个，offset 翻页，若 version 变化须刷新。对未授权他人笔迹仅给位置和占位标识。赠送者可识别自己的礼物。院主除夕前只取到笔迹、署名及元数据。解锁点暂定北京时间 2027-02-05 18:00，按服务端时钟判断，须负责人确认。客户端不得调用模拟时间参数。
- /send 提交 invite、ticket 和 gift。gift 中 strokes 为最多 160 笔共 12000 点，坐标 40–960，半径 1–40，现成福 preset 为真时无原始点，black、publish 为布尔值。from、text 上限 12、100 字符，frame 取 0 至 2，slot 取 0 至 49 或 null。相同院、发送者、ticket 仅一条，原样重试返回同一记录，改内容重用编号被拒绝。仅 pass 代表可见，pending 为等待审核，rejected 不展示。审核通过的事务中才分挂位，冲突自动找下一空位，超过 50 件只入册。
- /move 仅院主可批量置换挂位，items 传 id 和 slot，null 收起，唯一索引避免双占，失败整批回滚。/read 只允许已揭晓后的院主。/report 仅院主可举报已收记录，入 reports 表，处置人员与流程仍需落实。/remove 允许送方撤回或院主删除，清空数据字段，保留去重键与状态防止重试复活。已保存到相册的文件无法回收。现有邀请 ID 不能单独轮换，整院注销、备份删除周期及投诉运营须在开放前补齐。
- 微信 [stable_token](https://developers.weixin.qq.com/miniprogram/dev/server/API/mp-access-token/api_getstableaccesstoken.html) 仅服务端缓存。按 [文本审核](https://developers.weixin.qq.com/miniprogram/dev/server/API/sec-center/sec-check/api_msgseccheck.html) 检查非空内容，通过后将不可改写的笔迹按客户端同款渲染器重画为 PNG，通过 [媒体异步审核](https://developers.weixin.qq.com/miniprogram/dev/server/API/sec-center/sec-check/api_mediacheckasync.html) 提交。GET /proof/随机串 仅在待审状态且临时路径有效的 31 分钟内可访问。临时路径只供微信审核拉取。不得对公网暴露通用读库接口。回调需要匹配已绑定的 trace_id、errcode 为零、result.suggest 为 pass 才可见。错误、超时、待复核均不公开。临时图链接及会话随进程重启失效，超时 31 分钟后可原票重试。两小时内用户访问要求、未上线额度、审核超时重投与人工复核需在测试环境核验。暂无持久任务调度，登记成功后长时间无回调或断网须运营追踪，不能视作已送达。

## 验收证据与上线门槛

Node 24.13.0 中 npm test 等价的 node test.cjs 已通过。离线以临时密钥生成并校验加密回调，微信上游返回值为测试夹具。实跑 HTTP 请求处理器、原迹 PNG、SQLite 临时文件与关库重开。检查伪造身份、失效会话、错误签名、文本拒绝、断网重试、同票并发、不同票争抢挂位、交换回滚、三方隐私、200 件 50 位、解锁前后、已读恢复、撤回与重复回执。没有真实网络请求、两个微信号或公网 TLS 测试。node:sqlite 使用实验 API。

下一步甲乙两台设备登录，甲建院并主动分享，乙无需迎桔完成书写。检查乙送出回执、甲刷新后只见一份、过点前响应体无原话、丙不见未授权笔迹、甲重新登录恢复小院、乙撤回后甲刷新消失。另测审核下载失败、回调延迟及重复、服务重启、拒绝授权、弱网与满树。生产前必须补齐可撤销邀请、审核补偿与投诉人工值班、日志脱敏验证、账号注销、配额告警、备份恢复演练及峰值压测。
