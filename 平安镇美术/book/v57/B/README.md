# B · 岁朝图

[松风衔日](scene.webp) 是 [金绣迎春](../experience.html?style=B&count=1) 的竖幅空景。1170 × 2532，RGB WebP，1,380,792 字节。双鹤迎着绛红日轮，亭下一泉落入云湖，卷尾以金线收潮。借宋画的勾染和绢本岩彩的颗粒层次，[绘图源](paint.cjs) 自绘山脊、云纹、松针、梅瓣和飞羽，二倍落笔后缩回原幅加绢纹与箔粉。无外部图层或字体。

## 合景

坐标以原幅左上为原点，按实际宽、高分别换算。上方中央留象牙色，适配墨青字 `#163E40`。细金边由页面处理，画里没有题签或印章。金绣在中央，脚底约 y=1745，影随角色。下方操作区保持浅金。

- 松枝 (115,362)、梅枝 (1062,310) 附近可悬小饰。密集心意沿两侧外缘下垂，避开飞鹤。
- 日心 (790,623)，半径 119。日晕可缓慢起伏，梅瓣可从 (1084,423) 下落。湖光在 (739,1420) 一带，金绣在场时会遮住部分水面。

## 离线复建

本机 Node 24.13.0 和 `@napi-rs/canvas` 0.1.100。绘制时检查每个像素不透明，WebP 质量 96。在仓根执行下列 PowerShell 即可另目录重画，省略输出目录会写回本目录。

```powershell
. E:/礼临时工作区/V44/start.ps1
$b = '平安镇美术/book/v57/B'
$out = 'E:/礼临时工作区/V57/B/rebuild'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$env:TEMP = $env:TMP = $out
node "$b/paint.cjs" $out
if ($LASTEXITCODE -ne 0) { throw '绘制失败' }
if ((Get-FileHash "$out/scene.webp").Hash -ne (Get-FileHash "$b/scene.webp").Hash) { throw '复建有差异' }
```

同机 SHA256 为 `9B9F1B620673E709770DCC4A1BD91BB1622E0A47C751D265E1A51B236BD4FE84`。Edge 本地打开复看 430×932 零条、390×844 一条、320×568 百条的合景。手机真机色彩仍需实看。
