# 灯火平安镇 · 雪落长桥

[竖幅空景](scene.webp) 为 1170 × 2532 的不透明 RGB 图。桥洞里露一艘乌篷船，桥券、台柱与檐灯共用五瓣梅纹。两岸灯火落在水面两侧，石台中央只留暖光。题签、金绣、脚影和悬信由[体验页](../experience.html?style=A&count=1)叠加。

## 合景

坐标以左上角为原点，页面按实际宽高分别换算。左檐灯心 (113, 350)，右鱼灯心 (1063, 389)，鱼腹穗扣约 (1045, 433)。水灯亮点在 (72, 1207) 和 (1092, 1264) 附近。品牌落在上部靛蓝天幕，脚底暖光中心约 (513, 1749)。

灯面借鉴[苏州灯彩](https://www.ihchina.cn/project_details/14065.html)的绢面花饰和[硖石灯彩](https://www.ihchina.cn/project_details/14057.html)的针孔透光。楼阁参考[香山帮传统建筑营造技艺](https://www.ihchina.cn/project_details/14306.html)和[周庄](https://www.zhouzhuang.net/)水巷。图形、配色和纹理均在 [paint.cjs](paint.cjs) 中绘制，无外部图片或字体依赖。

## 复建

仓根运行，实测 Node.js 24.13.0、`@napi-rs/canvas` 0.1.100。省略输出目录会写回本目录。

```powershell
. E:/礼临时工作区/V44/start.ps1
$out = 'E:/礼临时工作区/V57/A/check'
node 平安镇美术/book/v57/A/paint.cjs $out
Get-FileHash "$out/scene.webp", '平安镇美术/book/v57/A/scene.webp'
```

脚本用固定随机种子在双倍尺寸绘制，缩至原幅后处理纸纹，逐点检查不透明度并抽查天色和台面冷暖。交付图 SHA256 为 `0F48F4AFE28B3FDE94883E00FEB6CAB6FE7805439A6D5AF3FBB0EF179B626A71`。
