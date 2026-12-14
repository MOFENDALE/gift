// The boards read the delivered cutouts; only the four exposure samples call the moving portrait.
const { createCanvas, loadImage } = require('@napi-rs/canvas')
const { drawGranny } = require('./draw.cjs')
const fs = require('node:fs'),
  path = require('node:path')
const file = (name) => path.join(__dirname, name + '.png')
const paper = '#ffe6b3',
  gold = '#edb773',
  mist = '#a6bec4',
  line = '#8e816c',
  silk = '#213348'
let c
function rect(x, y, w, h, color) {
  c.fillStyle = color
  c.fillRect(x, y, w, h)
}
function text(label, x, y, size, color = paper, face = 'Noto Serif SC', weight = 600, align = 'left') {
  c.font = `${weight} ${size}px "${face}"`
  c.textAlign = align
  c.fillStyle = color
  c.fillText(label, x, y)
}
function note(str, x, y, color = mist, size = 36, align) {
  text(str, x, y, size, color, 'Noto Sans SC', 400, align)
}
function glint(x, y, r) {
  c.save()
  c.translate(x, y)
  c.rotate(Math.PI / 4)
  rect(-r, -r, r * 2, r * 2, gold)
  rect(-r * 0.53, -r * 0.53, r * 1.06, r * 1.06, '#a84332')
  c.restore()
}
function start(w, h, title) {
  const canvas = createCanvas(w, h)
  c = canvas.getContext('2d')
  c.imageSmoothingEnabled = true
  c.imageSmoothingQuality = 'high'
  const bg = c.createLinearGradient(0, 0, w, h)
  bg.addColorStop(0, '#20344c')
  bg.addColorStop(0.48, '#142538')
  bg.addColorStop(1, '#211d31')
  rect(0, 0, w, h, bg)
  glint(137, 91, 16)
  text('平 安 镇    /    回 灯 渡', 190, 110, 46, gold)
  note(title, w - 120, 105, mist, 40, 'right')
  rect(116, 153, w - 232, 2, line)
  return canvas
}
function jamb(x, y, w, h) {
  rect(x, y, w, h, '#5b292e')
  rect(x + 18, y, 15, h, '#8d3d32')
  rect(x + 38, y, 4, h, '#bc6a3a')
  rect(x + w - 38, y, 8, h, '#421d2e')
  rect(x + w - 14, y, 14, h, '#ea9450')
  for (let yy = y + 101; yy < y + h; yy += 282) glint(x + w * 0.52, yy, 18)
}
function details(pair, granny) {
  const canvas = start(4320, 2736, '人物原画    /    桥头与门内                                     V2.2')
  text('娘，快看！', 116, 319, 116)
  note('桥头母女     /     四至五头身', 794, 311, gold, 45)
  c.drawImage(pair, 116, 411)
  rect(116, 2313, 1608, 2, line)
  const colors = [
    ['#17675c', '松青'],
    ['#20566a', '黛蓝'],
    ['#ea3d21', '柿朱'],
    ['#ffce7c', '杏糖'],
    ['#92263b', '绛红'],
    ['#95818e', '灰紫'],
  ]
  colors.forEach(([color, label], i) => {
    let x = 120 + i * 272
    rect(x, 2424, 105, 68, color)
    rect(x + 5, 2492, 95, 4, '#e6b575')
    text(label, x + 124, 2475, 42, paper)
  })
  rect(1803, 217, 2, 2300, '#556274')
  rect(2654, 217, 2, 2300, '#556274')
  text('目光与牵手', 1894, 311, 66)
  const samples = [
    [118, 0, 666, 549, 388, '母亲低下眼，手还扣在领边。'],
    [655, 664, 666, 514, 1075, '女孩仰起脸，先喊出了声。'],
    [291, 1023, 666, 671, 1730, '红绳绕过袖口，空出手来牵。'],
  ]
  for (const [x, y, w, h, dy, label] of samples) {
    rect(1894, dy, w, h, silk)
    c.drawImage(pair, x, y, w, h, 1894, dy, w, h)
    note(label, 1894, dy + h + 66, paper, 36)
  }
  text('回来啦！', 2766, 319, 108)
  note('门内外婆     /     扶门招手', 3330, 309, gold, 44)
  const left = 2770,
    top = 393,
    scale = 0.86,
    bottom = Math.round(top + 1694 * scale)
  const fade = c.createRadialGradient(3316, 1050, 96, 3450, 1070, 792)
  fade.addColorStop(0, '#623332')
  fade.addColorStop(1, '#38253600')
  rect(left, top, 1450, bottom - top, fade)
  jamb(left - 8, top, 8 + 180 * scale, bottom - top)
  c.drawImage(granny, left, top, 1598 * scale, 1694 * scale)
  rect(left - 8, bottom, 1443, 2, line)
  text('认出小狮子', 2766, 1974, 55, gold)
  note('目光先落，笑开才招第二下手。', 3124, 1974, paper, 36)
  const tile = createCanvas(1800, 1824),
    ctx = tile.getContext('2d')
  ;[
    [0, '听见'],
    [16, '眨眼'],
    [31, '低头'],
    [65, '再招手'],
  ].forEach(([frame, label], i) => {
    const x = 2764 + i * 366
    rect(x, 2032, 338, 351, silk)
    ctx.clearRect(0, 0, 1800, 1824)
    drawGranny(ctx, frame / 30)
    c.drawImage(tile, 399, 78, 1275, 1324, x, 2032, 338, 351)
    note(label, x, 2454, paper, 37)
    note((frame / 30).toFixed(2) + ' s', x + 338, 2454, mist, 32, 'right')
  })
  rect(116, 2589, 4088, 2, line)
  note('梅花从外婆的簪头，开到母亲的袖口，又扎进了女孩的双髻。', 116, 2675, paper, 40)
  note('人物设定    /    01', 4204, 2675, gold, 35, 'right')
  fs.writeFileSync(file('sheet'), canvas.toBuffer('image/png'))
}
function proportions(images) {
  const canvas = start(4050, 2060, '人物比例    /    同姿势、同落地线                                V2.2')
  const names = ['A   /   三头身', 'B   /   四至五头身', 'C   /   五至六头身']
  const heights = [3, 4.6, 5.5]
  for (let i = 0; i < 3; i++) {
    const left = 117 + i * 1297,
      im = images[i],
      h = 1430,
      w = Math.round((im.width * h) / im.height)
    text(names[i], left, 300, 76, i === 1 ? gold : paper)
    if (i === 1) note('主画面', left + 1142, 300, gold, 39, 'right')
    const guide = left + 16
    rect(guide, 392, 2, h, '#6c777c')
    for (let n = 0; n <= heights[i]; n++)
      rect(guide - 10, Math.round(392 + (n * h) / heights[i]), n === 0 ? 300 : 48, 2, line)
    c.drawImage(im, left + 54, 392, w, h)
  }
  rect(116, 1824, 3818, 2, line)
  note('以母亲的头身划分三案。女孩保留更圆的脸和更短的身段。', 116, 1952, paper, 42)
  note('人物设定    /    02', 3934, 1952, gold, 35, 'right')
  fs.writeFileSync(file('proportions'), canvas.toBuffer('image/png'))
}
function board(name, title, items, paint, caption) {
  const canvas = start(4050, 2990, title + '                                V2.2    /    试稿')
  for (let i = 0; i < items.length; i++) {
    const x = 118 + (i % 4) * 974,
      y = 213 + Math.floor(i / 4) * 866
    const bg = c.createLinearGradient(x, y, x + 900, y + 720)
    bg.addColorStop(0, '#2b4059')
    bg.addColorStop(1, '#19283f')
    rect(x, y, 900, 720, bg)
    c.save()
    c.translate(x, y)
    c.scale(3, 3)
    c.beginPath()
    c.rect(0, 0, 300, 240)
    c.clip()
    paint(c, i + 1)
    c.restore()
    const [label, description] = items[i]
    text(String(i + 1).padStart(2, '0'), x, y + 801, 44, gold)
    text(label, x + 90, y + 803, 50, paper)
    note(description, x + 900, y + 798, mist, 37, 'right')
  }
  rect(118, 2821, 3819, 2, line)
  note(caption, 118, 2917, gold, 40)
  fs.writeFileSync(file(name), canvas.toBuffer('image/png'))
}
module.exports = { board }
if (require.main === module)
  (async () => {
    const [a, b, d, granny] = await Promise.all(
      ['pair-A', 'pair', 'pair-C', 'granny'].map((n) => loadImage(file(n))),
    )
    details(b, granny)
    proportions([a, b, d])
  })()
