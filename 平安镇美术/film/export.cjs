// node 平安镇美术/film/export.cjs [--check]。先逐格校验，再经 FFmpeg 输出两份本地观看片。
const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict')
const { spawn } = require('node:child_process'),
  { once } = require('node:events')
const { pipeline } = require('node:stream/promises')
const { createCanvas, loadImage } = require('@napi-rs/canvas')
const show = require('./show'),
  motion = require('../actor/motion'),
  tug = require('../people/tug')
const root = path.resolve(__dirname, '..'),
  out = path.join(root, '../醒狮拜年交接')
const shots = [0, 46, 83, 92, 130, 158, 180, 212, 225, 233, 238, 243, 256, 275, 295, 314, 330, 356]
const images = {},
  canvas = createCanvas(800, 450),
  ctx = canvas.getContext('2d')
function frame(f, mode = 'C') {
  show.draw(ctx, images, f, motion, tug, mode)
}
function contact() {
  assert.equal(tug.length, 90)
  assert.equal(motion.frames.length, 360)
  const tile = createCanvas(192, 192).getContext('2d')
  let gap = Infinity,
    at
  for (let f = 181; f < 360; f++) {
    const screenX = (f) => show.ballAt(f)[0] - show.panAt(f)
    assert(screenX(f) <= screenX(f - 1), `F${f} 跟拍造成倒滚`)
  }
  for (let f = 90; f < 360; f++) {
    const [page, cell, dx, dy] = motion.frames[f],
      img = images[`actor/lion${page}.png`]
    const u = (cell % 10) * 192,
      v = Math.floor(cell / 10) * 192
    assert.ok(u + 192 <= img.width && v + 192 <= img.height && dy === 0)
    if (f < 180 || f >= 288) continue
    tile.clearRect(0, 0, 192, 192)
    tile.drawImage(img, u, v, 192, 192, 0, 0, 192, 192)
    const data = tile.getImageData(0, 0, 192, 192).data
    if (f >= 238) {
      const pads = []
      for (let x = 0; x < 192; x++) if (data[(189 * 192 + x) * 4 + 3] >= 128) pads.push(dx - 96 + x)
      assert.ok(pads[0] === -139 && pads[22] === -117, `F${f} 近掌离开落点`)
    }
    if (f >= 270) continue
    const [bx, by] = show.ballAt(f)
    if (f > 180) assert.ok(bx < show.ballAt(f - 1)[0])
    for (let y = 118; y < 192; y++)
      for (let x = 0; x < 110; x++) {
        if (data[(y * 192 + x) * 4 + 3] < 96) continue
        const d = Math.hypot(702 + (dx - 96 + x) * 2 - bx, 402 + (y - 192) * 2 - by) - 28
        if (d < gap) {
          gap = d
          at = f
        }
      }
  }
  assert(gap >= 4, `F${at} 爪球净距 ${gap}`)
  console.log('近掌锁定 F238–287，球心至轮廓减半径的最小距离', gap.toFixed(2), 'px @ F' + at)
}
async function main() {
  let bytes = 0,
    pixels = 0
  const before = performance.now()
  await Promise.all(
    show.assets.map(async (file) => {
      const full = path.join(root, file),
        img = await loadImage(full)
      images[file] = img
      bytes += fs.statSync(full).size
      pixels += img.width * img.height
    }),
  )
  frame(0)
  console.log(
    'PNG bytes',
    bytes,
    'RGBA bytes',
    pixels * 4,
    'decode+首帧 ms',
    (performance.now() - before).toFixed(1),
  )
  contact()
  const grid = createCanvas(1440, 1620),
    g = grid.getContext('2d'),
    compare = createCanvas(1440, 810),
    h = compare.getContext('2d')
  for (const [row, mode] of ['A', 'B', 'C'].entries()) {
    const timings = []
    for (let f = 0; f < 360; f++) {
      const t = performance.now()
      frame(f, mode)
      canvas.data()
      timings.push(performance.now() - t)
      const i = shots.indexOf(f),
        j = [40, 238, 324].indexOf(f)
      if (i >= 0 && mode === 'C') g.drawImage(canvas, 480 * (i % 3), 270 * Math.floor(i / 3), 480, 270)
      if (j >= 0) h.drawImage(canvas, 480 * j, 270 * row, 480, 270)
    }
    timings.sort((a, b) => a - b)
    console.log(mode, '提交+读回每帧 ms 中位/P95/最大', ...[180, 341, 359].map((i) => timings[i].toFixed(2)))
  }
  if (process.argv.includes('--check')) return
  const dump = (name, c) => fs.writeFileSync(path.join(root, 'views', name + '.png'), c.toBuffer('image/png'))
  dump('frames', grid)
  dump('routes', compare)
  const movie = (name) => path.join(out, '平安镇·雪夜归狮' + name + '.mp4')
  const encode = [
    '-vcodec',
    'libx264',
    '-threads',
    '4',
    '-preset',
    'veryfast',
    '-crf',
    '15',
    '-pix_fmt',
    'yuv420p',
    '-movflags',
    '+faststart',
  ]
  // 编码中断或 FFmpeg 缺失时保留上次可看片；两条视频都成功后才换文件。
  const movies = [movie(''), movie('·半速静音')]
  const temp = movies.map((file) => file + '.' + process.pid + '.tmp.mp4')
  async function* frames() {
    for (let f = 0; f < 360; f++) {
      frame(f)
      yield Buffer.from(canvas.data())
    }
  }
  const child = spawn(
    process.env.FFMPEG || 'ffmpeg',
    [
      '-hide_banner',
      '-loglevel',
      'error',
      '-y',
      '-f',
      'rawvideo',
      '-pixel_format',
      'rgba',
      '-s',
      '800x450',
      '-framerate',
      '30',
      '-i',
      'pipe:0',
      '-i',
      path.join(root, 'sound/home.mp3'),
      '-filter_complex',
      '[0:v]scale=1600:900:flags=neighbor,split[v][slow];[slow]setpts=2*PTS,fps=30[half]',
      '-map',
      '[v]',
      '-map',
      '1:a',
      ...encode,
      '-c:a',
      'aac',
      '-b:a',
      '192k',
      temp[0],
      '-map',
      '[half]',
      '-an',
      ...encode,
      temp[1],
    ],
    { stdio: ['pipe', 'inherit', 'inherit'] },
  )
  try {
    const [exit, feed] = await Promise.allSettled([once(child, 'close'), pipeline(frames(), child.stdin)])
    if (exit.status === 'rejected') throw exit.reason
    assert.equal(exit.value[0], 0, 'FFmpeg 编码失败')
    if (feed.status === 'rejected') throw feed.reason
    temp.forEach((file, i) => fs.renameSync(file, movies[i]))
  } finally {
    for (const file of temp) if (fs.existsSync(file)) fs.unlinkSync(file)
  }
}
main().catch((err) => {
  console.error(err)
  process.exitCode = 1
})
