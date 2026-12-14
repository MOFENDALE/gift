// 旧常驻与新镜头只比同一动作意图，不伪造同一时码。另做相同画面降采样检查。
const path = require('node:path'),
  fs = require('node:fs'),
  assert = require('node:assert/strict')
const { createCanvas, loadImage } = require('@napi-rs/canvas')
const root = path.resolve(__dirname, '..'),
  mp = path.join(root, '../醒狮拜年小程序/miniprogram')
const base = require(path.join(mp, 'pages/bainian/scene')),
  film = require('./show')
const old = {},
  images = {},
  motion = require('../actor/motion'),
  tug = require('../people/tug')
const frame = createCanvas(800, 450),
  ctx = frame.getContext('2d')
function save(canvas, file) {
  fs.writeFileSync(path.join(root, 'views', file + '.png'), canvas.toBuffer('image/png'))
}
function plate(w, h) {
  const c = createCanvas(w, h),
    g = c.getContext('2d')
  g.fillStyle = '#101b2a'
  g.fillRect(0, 0, w, h)
  return c
}
function title(g, x, y, str) {
  g.fillStyle = '#fee3b6'
  g.font = '21px "Microsoft YaHei"'
  g.fillText(str, x, y)
}
async function main() {
  for (const file of film.assets) images[file] = await loadImage(path.join(root, file))
  for (const name of base.ART) old[name] = await loadImage(path.join(mp, 'assets', name + '.png'))
  const sheet = plate(1368, 3 * 388 + 87),
    g = sheet.getContext('2d')
  title(g, 36, 47, '原版   /   初一常驻 · 2a5bc92')
  title(g, 515, 47, '雪夜归狮   /   回灯渡 · 同一动作意图，非同一时钟')
  for (const [i, [stamp, f]] of [
    [1750, 212],
    [2350, 233],
    [2700, 243],
  ].entries()) {
    const before = createCanvas(1, 1),
      b = base.prepareCanvas(before)
    base.render(b, old, stamp, { day: 1, playing: false, count: 0 })
    film.draw(ctx, images, f, motion, tug)
    const y = 75 + i * 388
    g.drawImage(before, 36, y, 422, 360)
    g.drawImage(frame, 515, y, 640, 360)
    title(g, 1183, y + 159, ['试探', '离地', '压肩'][i])
    title(g, 1183, y + 191, stamp + ' ms')
    title(g, 1183, y + 222, 'F' + f)
  }
  save(sheet, 'before')
  const scales = plate(1250, 1098),
    q = scales.getContext('2d')
  q.imageSmoothingEnabled = false
  for (const [j, w] of [400, 600, 800].entries()) {
    const small = createCanvas(w, Math.round((w * 9) / 16)),
      s = small.getContext('2d'),
      r = w / 800
    const top = 42 + j * 353
    title(q, 28, top, `${w} × ${small.height}   /   800 底版等构图取样，原像素回放`)
    for (const [i, [f, x, y]] of [
      [46, 403, 42],
      [130, 87, 205],
      [238, 248, 287],
      [324, 429, 93],
    ].entries()) {
      film.draw(ctx, images, f, motion, tug)
      s.drawImage(frame, 0, 0, w, small.height)
      q.drawImage(
        s,
        Math.round(x * r),
        Math.round(y * r),
        Math.round(150 * r),
        Math.round(144 * r),
        24 + i * 303,
        top + 18,
        300,
        288,
      )
    }
  }
  save(scales, 'density')
  const contact = plate(1320, 4 * 245),
    c = contact.getContext('2d')
  c.imageSmoothingEnabled = false
  const keys = [90, 114, 130, 162, 180, 195, 212, 225, 233, 238, 243, 258, 264, 275, 292, 324, 338, 359]
  for (const [i, f] of keys.entries()) {
    const [page, k] = motion.frames[f],
      x = (i % 6) * 220 + 14,
      y = Math.floor(i / 6) * 245
    c.drawImage(
      images[`actor/lion${page}.png`],
      (k % 10) * 192,
      Math.floor(k / 10) * 192,
      192,
      192,
      x,
      y,
      192,
      192,
    )
    title(c, x + 22, y + 225, 'F' + f + '   ' + (f / 30).toFixed(2) + ' s')
  }
  const poses = [230, 233, 236, 238, 240, 243]
  for (const [i, f] of poses.entries()) {
    film.draw(ctx, images, f, motion, tug)
    assert.equal(film.panAt(f), 96)
    c.drawImage(frame, 229, 266, 186, 153, i * 220 + 17, 766, 186, 153)
    title(c, i * 220 + 30, 954, 'F' + f + '   /   掌尖')
  }
  save(contact, 'action')
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
