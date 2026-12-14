// 《雪夜归狮》共用演出钟。所有位图以 800×450 整数像素投影，无 DOM / wx 依赖。
const assets = ['river', 'near', 'tiles', 'boat', 'bridge', 'ball', 'porch', 'hinges', 'spill', 'rim']
  .map((name) => `film/${name}.png`)
  .concat('actor/lion0.png', 'actor/lion1.png', 'people/tug.png')
const { round, sin, cos, PI, floor } = Math
function ease(x, a, b) {
  const t = Math.max(0, Math.min(1, (x - a) / (b - a)))
  return t * t * (3 - 2 * t)
}
function oval(g, x, y, w, h, color) {
  g.fillStyle = color
  for (let i = -h; i <= h; i++) {
    const r = round(w * Math.sqrt(1 - (i * i) / (h + 0.4) ** 2))
    g.fillRect(round(x) - r, round(y) + i, 2 * r + 1, 1)
  }
}
function halo(g, x, y, r, color) {
  const light = g.createRadialGradient(x, y, 1, x, y, r)
  light.addColorStop(0, color)
  light.addColorStop(1, 'rgba(241,89,22,0)')
  g.fillStyle = light
  g.fillRect(x - r, y - r, 2 * r, 2 * r)
}
// 雪线由同一阵风推动，远近层速度不同。落点随帧号确定，可以倒着逐帧查。
function snow(g, f, near) {
  const wind = 13 * sin(f * 0.042),
    k = near ? 1 : 0.47
  g.fillStyle = near ? 'rgba(255,246,229,.77)' : 'rgba(198,231,255,.48)'
  for (let i = 0; i < (near ? 34 : 179); i++) {
    const x =
      round((i * 241.3 + i * i * 1.17 + 30 + k * (wind + 0.65 * f + 12 * sin(i + 0.041 * f))) % 824) - 12
    const y = round((i * i * 13.1 + f * (1.1 + (i % 11) * 0.131) * k) % 478) - 14
    const s = near ? (i % 2) + 2 : 1
    g.fillRect(x, y, s, s)
  }
}
function wake(g, x, y, f, width) {
  g.fillStyle = 'rgba(255,193,102,.48)'
  for (let j = 0; j < 13; j++) {
    const w = round(1 + width * (0.5 + 0.45 * cos(0.1 * f + 1.12 * j)))
    g.fillRect(round(x + 4 * sin(j * 0.72 + f * 0.16) - w / 2), y + 2 * j, w, 1)
  }
}
function river(g, pic, f, layered) {
  const t = layered ? ease(f, -15, 106) : 0.5
  g.drawImage(pic('river'), 0, 0)
  if (layered) {
    // 每条横带只采原底片，避免水域外的桥墩和房屋随波动。
    for (let y = 354; y < 450; y += 3) {
      const d = round(1.8 * sin(y * 0.38 + f * 0.094)),
        x = Math.max(192, 277 - (y - 350))
      g.drawImage(pic('river'), x + d, y, 540 - x, 3, x, y, 540 - x, 3)
    }
    for (const x of [283, 487]) wake(g, x, 358, f + 14 * x, 17)
    for (const [x, y] of [
      [158, 223],
      [557, 172],
      [634, 226],
    ]) {
      for (let j = 0; j < 12; j++) {
        const z = (3 * j + 0.37 * f) % 36
        g.globalAlpha = 0.16 * (1 - z / 36)
        oval(g, x + z * 0.52 + sin(0.22 * z + f * 0.06) * 3, y - z, round(2 + 0.27 * z), 3, '#e1d2cf')
      }
    }
    g.globalAlpha = 1
    halo(g, 505, 145, 45, `rgba(255,168,52,${0.21 + 0.07 * sin(0.1 * f)})`)
  }
  const x = round(288 + f * 1.46),
    y = 396 + round(1.3 * sin(f * 0.18))
  wake(g, x + 21, y + 2, f, 14)
  g.drawImage(pic('boat'), x - 79, y - 62)
  if (layered) {
    g.fillStyle = 'rgba(141,191,210,.56)'
    for (let i = 0; i < 9; i++) g.fillRect(x - 59 - 6 * i, y + 3 + round(sin(f * 0.18 + i) * 2), 5 + i, 1)
  }
  snow(g, f, false)
  g.drawImage(pic('tiles'), round(-110 - 130 * t), round(245 + 92 * t))
  g.save()
  g.translate(800, 0)
  g.scale(-1, 1)
  g.drawImage(pic('tiles'), round(-185 - 52 * t), round(349 + 40 * t))
  g.restore()
  const u = round(50 - 470 * t),
    v = round(-22 - 36 * t + 1.9 * sin(f * 0.06))
  g.drawImage(pic('near'), u, v)
  if (layered)
    for (const [a, b, r] of [
      [70, 114, 124],
      [202, 87, 83],
      [316, 69, 55],
      [417, 50, 42],
    ])
      halo(g, u + a, v + b, r, 'rgba(255,120,31,.42)')
}
function spark(g, f) {
  const dt = f - 331
  if (dt < 0) return
  const t = dt / 30,
    q = 1 - (1 - t) ** 3
  halo(g, 454, 49, 86, `rgba(255,167,75,${0.35 * (1 - t)})`)
  for (let i = 0; i < 53; i++) {
    const a = i * 2.4,
      r = 46 * (0.45 + (0.55 * (i % 9)) / 8)
    g.fillStyle = i % 3 ? '#ffce6b' : '#ff8860'
    for (let j = 0; j < 5; j++) {
      const z = q * (1 - 0.065 * j)
      g.globalAlpha = (1 - t) * (1 - 0.17 * j)
      g.fillRect(round(454 + r * cos(a) * z), round(49 + r * sin(a) * z + 22 * t * t), 2, 2)
    }
  }
  g.globalAlpha = 1
}
function portal(g, pic, f, mode) {
  const open = ease(f, 275, 317),
    n = round(open * 15) + [319, 323, 327, 333].filter((at) => f >= at).length
  if (mode === 'C') {
    if (n) g.drawImage(pic('hinges'), (n % 4) * 168, floor(n / 4) * 256, 168, 256, 116, 27, 168, 256)
  } else {
    const w = round(168 * open)
    if (w) g.drawImage(pic('hinges'), 504 + 84 - floor(w / 2), 1024, w, 256, 200 - floor(w / 2), 27, w, 256)
  }
  if (mode !== 'A') {
    if (mode === 'C') {
      g.globalAlpha = ease(f, 282, 316)
      g.drawImage(pic('spill'), 0, 221)
      g.globalAlpha = 1
    }
    halo(g, 184, 187, 176, `rgba(255,144,46,${open * 0.22})`)
    halo(g, 279, 304, 198, `rgba(255,185,93,${ease(f, 284, 317) * 0.28})`)
    spark(g, f)
  }
}
function ballAt(f) {
  // 从近处斜滚向西，阻力始终减速；扑空不触发二次加速。
  const t = f - 180,
    x = -67 - 1.8 * t + 0.004 * t * t
  return [
    round(702 + 2 * x),
    round(402 - 32 + 99 * (1 - Math.min(1, t / 58)) ** 2 + 40 * ease(f, 239, 326)),
    (round((x + 67) / PI) % 28) + 28,
  ]
}
// 跟拍累计位移不能快过球。用量化后的球心作尺，半速也只会向左走或停一格。
function panAt(f) {
  if (f < 180) return 0
  const d = Math.max(0, ballAt(249)[0] - ballAt(f)[0])
  const follow = d < 12 ? (d * d) / 24 : d < 120 ? d - 6 : d < 132 ? 120 - (132 - d) ** 2 / 24 : 120
  return 96 - round(0.8 * follow)
}
function tumble(g, pic, f) {
  const [x, y, index] = ballAt(f),
    n = index % 28
  oval(g, x + 3, y + 27, 28, 5, 'rgba(17,19,48,.63)')
  g.drawImage(pic('ball'), (n % 7) * 64, floor(n / 7) * 64, 64, 64, x - 32, y - 32, 64, 64)
  for (const [impact, px, py] of [
    [238, 451, 398],
    [240, 527, 380],
    [245, 674, 398],
  ]) {
    const d = f - impact
    if (d < 0 || d >= 15) continue
    g.globalAlpha = (1 - d / 15) * 0.91
    g.fillStyle = '#d1eaff'
    for (let j = 1; j <= 19; j++) {
      const u = (j % 2 ? 1 : -1) * (23 + d * (1 + 0.61 * (j % 7)))
      const v = round(d * (3 + (j % 6)) - 0.54 * d * d)
      if (v > 0) g.fillRect(round(px + u), py - v, (j % 4) + 1, 2)
    }
  }
  g.globalAlpha = 1
}
function draw(g, images, f, motion, tug, mode = 'C') {
  const pic = (name) => images[`film/${name}.png`],
    layered = mode !== 'A'
  const shot = f < 90 ? 1 : f < 180 ? 2 : f < 270 ? 3 : 4
  g.save()
  g.imageSmoothingEnabled = false
  if (shot === 1) river(g, pic, f, layered)
  else {
    const pan = panAt(f)
    g.save()
    g.translate(-pan, 0)
    g.drawImage(pic(shot === 2 ? 'bridge' : 'porch'), 0, 0)
    if (shot === 4) portal(g, pic, f, mode)
    if (shot === 2 && layered) {
      wake(g, 233, 264, f, 14)
      wake(g, 433, 265, f, 19)
      halo(g, 450, 140, 62, `rgba(255,156,40,${0.2 + 0.055 * sin(0.14 * f)})`)
    }
    g.restore()
    snow(g, f, false)
    g.save()
    g.translate(-pan, 0)
    if (shot === 2) {
      const n = tug[f - 90]
      oval(g, 136, 375, 53, 8, 'rgba(14,16,42,.59)')
      oval(g, 198, 376, 29, 6, 'rgba(14,16,42,.62)')
      g.drawImage(images['people/tug.png'], (n % 8) * 160, floor(n / 8) * 192, 160, 192, 90, 186, 160, 192)
    }
    const [page, cell, dx, dy] = motion.frames[f],
      size = motion.size,
      s = shot === 2 ? 1 : 2
    const x = (shot === 2 ? 391 : 702) + s * dx,
      y = (shot === 2 ? 378 : 402) + s * dy
    const u = (cell % motion.cols) * size,
      v = floor(cell / motion.cols) * size
    const target = [x - (s * size) / 2, y - s * size, s * size, s * size]
    const fly = ease(f, 229, 234) - ease(f, 234, 239)
    oval(g, x + 6 * s, y - 6 * s, round((62 - 14 * fly) * s), 9 * s, `rgba(14,17,39,${0.55 - 0.33 * fly})`)
    if (f >= 238 && f < 288) oval(g, x + (-125 - dx) * s, y - 2 * s, 14 * s, 2 * s, '#23273d')
    g.drawImage(images[`actor/lion${page}.png`], u, v, size, size, ...target)
    if (shot >= 3) tumble(g, pic, f)
    g.restore()
    if (layered) {
      g.fillStyle = 'rgba(15,23,72,.112)'
      g.fillRect(0, 0, 800, 450)
      if (shot === 4 && mode === 'C') {
        g.save()
        g.translate(-pan, 0)
        g.globalAlpha = ease(f, 291, 324)
        g.drawImage(pic('rim'), u, v + pic('rim').height - 1920, size, size, ...target)
        g.restore()
      }
    }
  }
  snow(g, f, true)
  g.restore()
}
module.exports = { draw, assets, ballAt, panAt }
